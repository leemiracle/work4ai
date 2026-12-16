# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/_static/custom.css](docs/source/_static/custom.css)
- [docs/source/_static/custom.js](docs/source/_static/custom.js)
- [docs/source/docs/index.rst](docs/source/docs/index.rst)
- [docs/source/examples/auto-failover.rst](docs/source/examples/auto-failover.rst)
- [docs/source/getting-started/installation.rst](docs/source/getting-started/installation.rst)
- [docs/source/getting-started/quickstart.rst](docs/source/getting-started/quickstart.rst)
- [docs/source/getting-started/skill.rst](docs/source/getting-started/skill.rst)
- [docs/source/getting-started/tutorial.rst](docs/source/getting-started/tutorial.rst)
- [docs/source/images/cloud-logos-dark.png](docs/source/images/cloud-logos-dark.png)
- [docs/source/images/cloud-logos-light.png](docs/source/images/cloud-logos-light.png)
- [docs/source/images/sky-above-clouds-gen.jpg](docs/source/images/sky-above-clouds-gen.jpg)
- [docs/source/images/skypilot-abstractions-long-2-dark.png](docs/source/images/skypilot-abstractions-long-2-dark.png)
- [docs/source/images/skypilot-abstractions-long-2.png](docs/source/images/skypilot-abstractions-long-2.png)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/llms.txt.template](docs/source/llms.txt.template)
- [docs/source/overview.rst](docs/source/overview.rst)
- [docs/source/reference/job-queue.rst](docs/source/reference/job-queue.rst)
- [docs/source/running-jobs/distributed-jobs.rst](docs/source/running-jobs/distributed-jobs.rst)
- [docs/source/sky-computing.rst](docs/source/sky-computing.rst)
- [sky/__init__.py](sky/__init__.py)
- [sky/catalog/data_fetchers/fetch_nebius.py](sky/catalog/data_fetchers/fetch_nebius.py)
- [sky/clouds/__init__.py](sky/clouds/__init__.py)
- [sky/provision/__init__.py](sky/provision/__init__.py)
- [sky/provision/aws/__init__.py](sky/provision/aws/__init__.py)
- [sky/provision/aws/config.py](sky/provision/aws/config.py)
- [sky/provision/aws/instance.py](sky/provision/aws/instance.py)
- [sky/setup_files/dependencies.py](sky/setup_files/dependencies.py)
- [sky/setup_files/setup.py](sky/setup_files/setup.py)
- [sky/utils/db/db_utils.py](sky/utils/db/db_utils.py)
- [tests/unit_tests/test_aws.py](tests/unit_tests/test_aws.py)
- [tests/unit_tests/test_sky/utils/test_db_utils.py](tests/unit_tests/test_sky/utils/test_db_utils.py)

</details>



SkyPilot is a unified framework for running AI workloads on any infrastructure—Kubernetes, Slurm, AWS, GCP, Azure, and 20+ specialized GPU providers. It provides a single interface to define, optimize, execute, and manage workloads across heterogeneous infrastructure.

**What SkyPilot does:**
- **Unified API**: Write once, run anywhere—YAML or Python API works across all clouds and clusters [sky/task.py:20-150]().
- **Cost optimization**: Automatically finds the cheapest available resources via `sky.optimizer.Optimizer` [sky/optimizer.py:71-142]().
- **Automatic failover**: Retries across regions/zones/clouds when capacity is unavailable using `RetryingVmProvisioner` [sky/backends/cloud_vm_ray_backend.py:728-850]().
- **Managed execution**: Fault-tolerant jobs with automatic recovery and auto-scaling model serving via `sky.jobs` [sky/jobs/__init__.py:1-50]().
- **Multi-cloud storage**: Transparent data movement with FUSE mounting via `sky.data.Storage` [sky/data/storage.py:120-309]().

**System components:**
- **Client layer**: `sky` CLI entry point [sky/setup_files/setup.py:173-173](), Python SDK [sky/__init__.py:93-149](), and API server for team deployments.
- **Execution engine**: Stage-based pipeline orchestrating optimize → provision → sync → setup → execute [sky/execution.py:41-53]().
- **Backend**: `CloudVmRayBackend` manages cluster lifecycle using Ray as the cluster manager [sky/backends/cloud_vm_ray_backend.py:272-350]().
- **Cloud abstraction**: `clouds.Cloud` interface with implementations for each provider (e.g., `AWS` [sky/clouds/aws.py:1-100](), `GCP` [sky/clouds/gcp.py:1-100](), `Kubernetes` [sky/clouds/kubernetes.py:1-100]()).
- **State management**: SQLite databases track clusters, jobs, and storage in `global_user_state`.

This document provides a high-level architectural overview. For detailed topics, see:
- System Architecture: [System Architecture](#1.1)
- Installation and Setup: [Installation and Setup](#1.2)

---

## System Architecture

SkyPilot uses a layered architecture that separates user interfaces from cloud-specific implementations. The system supports both **local execution** (CLI/SDK directly invoking code) and **remote execution** (API server handling multi-user requests via `sky api login` [docs/source/getting-started/installation.rst:191-201]()).

### Seven-Layer Architecture

```mermaid
graph TB
    subgraph "1._User_Interface_Layer"
        CLI["sky CLI<br/>sky.cli:cli"]
        SDK["Python SDK<br/>sky.Task / sky.launch"]
        WebUI["Web Dashboard<br/>sky/dashboard/"]
    end
    
    subgraph "2._API_&_Orchestration_Layer"
        APIServer["API Server<br/>sky.server.server:app"]
        RequestExecutor["RequestExecutor<br/>sky/server/requests/executor.py"]
        Optimizer["Optimizer<br/>sky.optimizer:Optimizer"]
    end
    
    subgraph "3._Backend_Layer"
        CloudVmBackend["CloudVmRayBackend<br/>sky.backends:CloudVmRayBackend"]
        BackendUtils["backend_utils<br/>sky/backends/backend_utils.py"]
        RetryingProvisioner["RetryingVmProvisioner<br/>sky/backends/cloud_vm_ray_backend.py"]
    end
    
    subgraph "4._Cloud_Abstraction_Layer"
        CloudInterface["clouds.Cloud<br/>sky.clouds:Cloud"]
        AWS["clouds.AWS<br/>sky/clouds/aws.py"]
        GCP["clouds.GCP<br/>sky/clouds/gcp.py"]
        K8s["clouds.Kubernetes<br/>sky/clouds/kubernetes.py"]
        Others["20+ clouds total"]
    end
    
    subgraph "5._Persistent_State"
        GlobalStateDB[("global_user_state<br/>cluster_table, job_table")]
        RequestDB[("Request DB<br/>sky/utils/db/db_utils.py")]
    end
    
    subgraph "6._Remote_Execution"
        RayCluster["Ray Cluster<br/>sky/templates/aws-ray.yml.j2"]
        Skylet["Skylet Agent<br/>sky/skylet/"]
        CloudStorage["Cloud Storage<br/>sky.data:Storage"]
    end
    
    subgraph "7._Specialized_Systems"
        ManagedJobs["Managed Jobs<br/>sky.jobs.controller:JobController"]
        SkyServe["SkyServe<br/>sky/serve/controller.py"]
    end
    
    CLI --> SDK
    WebUI --> APIServer
    SDK --> RequestExecutor
    APIServer --> RequestExecutor
    
    RequestExecutor --> Optimizer
    RequestExecutor --> CloudVmBackend
    RequestExecutor --> ManagedJobs
    
    CloudVmBackend --> BackendUtils
    CloudVmBackend --> RetryingProvisioner
    
    RetryingProvisioner --> CloudInterface
    Optimizer --> CloudInterface
    CloudInterface --> AWS
    CloudInterface --> GCP
    CloudInterface --> K8s
    
    AWS --> RayCluster
    GCP --> RayCluster
    K8s --> RayCluster
    
    RayCluster --> Skylet
    ManagedJobs --> CloudVmBackend
    RayCluster --> CloudStorage
```

**Layer responsibilities:**

| Layer | Key Components | Purpose |
|-------|---------------|---------|
| **1. User Interface** | `sky.cli` [sky/setup_files/setup.py:173](), `sky.Task` [sky/task.py:20](), Dashboard | Entry points for users (commands, Python API, web UI) |
| **2. API & Orchestration** | `APIServer`, `RequestExecutor`, `Optimizer` | Request routing, async execution, resource optimization |
| **3. Backend** | `CloudVmRayBackend` [sky/backends/cloud_vm_ray_backend.py:272](), `RetryingVmProvisioner` | Cluster lifecycle management, multi-region provisioning |
| **4. Cloud Abstraction** | `clouds.Cloud` [sky/clouds/cloud.py:143]() interface | Unified interface to 20+ clouds, cloud-specific logic |
| **5. Persistent State** | `global_user_state`, `db_utils` [sky/utils/db/db_utils.py:1-50]() | Track clusters, jobs, storage across sessions |
| **6. Remote Execution** | Ray templates [sky/provision/aws/config.py:35](), `Skylet`, `Storage` | Execute workloads on provisioned infrastructure |
| **7. Specialized Systems** | `Managed Jobs` [sky/jobs/__init__.py:1](), `SkyServe` | Advanced features for job recovery and serving |

For details, see [System Architecture](#1.1).

Sources: [sky/clouds/cloud.py:143-205](), [sky/optimizer.py:71-142](), [sky/backends/cloud_vm_ray_backend.py:272-850](), [sky/setup_files/setup.py:173-173](), [sky/__init__.py:93-176]()

---

## Task Execution Pipeline

Every SkyPilot workload goes through a stage-based execution pipeline defined by the `execution.Stage` enum.

### Stage-Based Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI["sky CLI<br/>sky.cli:cli"]
    participant Execution["sky.execution:_execute"]
    participant Optimizer["sky.optimizer:Optimizer"]
    participant Backend["CloudVmRayBackend"]
    participant Provisioner["RetryingVmProvisioner"]
    participant Cloud["clouds.Cloud"]
    
    User->>CLI: "sky launch task.yaml"
    CLI->>Execution: "Task(setup, run, workdir)"
    
    rect rgb(240, 240, 240)
    note right of Execution: "Stage.OPTIMIZE"
    Execution->>Optimizer: "optimize(dag)"
    Optimizer->>Cloud: "Query pricing/availability"
    Cloud-->>Optimizer: "Available resources"
    Optimizer-->>Execution: "Resources(cloud, accelerators)"
    end
    
    rect rgb(240, 240, 240)
    note right of Execution: "Stage.PROVISION"
    Execution->>Backend: "provision(resources)"
    Backend->>Provisioner: "provision_instances()"
    Provisioner->>Cloud: "bootstrap_instances()"
    Provisioner-->>Backend: "Cluster Handle"
    end
    
    rect rgb(240, 240, 240)
    note right of Execution: "Stage.SYNC_WORKDIR"
    Backend->>Backend: "rsync workdir to cluster"
    end
    
    rect rgb(240, 240, 240)
    note right of Execution: "Stage.EXEC"
    Backend->>Backend: "Execute setup & run commands"
    end
```

**Stage definitions** ([sky/execution.py:41-53]()):

- `OPTIMIZE`: Find the best execution plan via `Optimizer.optimize()` [sky/optimizer.py:109-142]().
- `PROVISION`: Launch or start clusters via `CloudVmRayBackend.provision()` [sky/backends/cloud_vm_ray_backend.py:1271-1650]().
- `SYNC_WORKDIR`: Synchronize local code to the remote cluster [docs/source/getting-started/quickstart.rst:129-131]().
- `SETUP`: Execute environment setup commands on the head node [docs/source/getting-started/quickstart.rst:50-52]().
- `EXEC`: Submit and run the task commands [docs/source/getting-started/quickstart.rst:55-58]().

Sources: [sky/execution.py:41-53](), [sky/optimizer.py:109-142](), [sky/backends/cloud_vm_ray_backend.py:1271-1650](), [docs/source/getting-started/quickstart.rst:34-100]()

---

## Installation and Setup

SkyPilot is designed to be easily installable via standard Python package managers.

- **Installation**: Supports `pip` or `uv`. Users can install support for specific clouds using extras, e.g., `uv pip install "skypilot[kubernetes,aws,gcp]"` [docs/source/getting-started/installation.rst:31-31]().
- **Cloud Setup**: Users configure local credentials (e.g., `awscli` [sky/setup_files/dependencies.py:154-156]() or `kubernetes` context [sky/setup_files/dependencies.py:172-176]()).
- **Verification**: The `sky check` command verifies which clouds are enabled based on local credentials and dependencies [docs/source/getting-started/installation.rst:212-216]().

For details, see [Installation and Setup](#1.2).

Sources: [sky/setup_files/dependencies.py:13-102](), [sky/setup_files/dependencies.py:150-184](), [docs/source/getting-started/installation.rst:9-69](), [docs/source/getting-started/installation.rst:212-240]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sky/backends/backend_utils.py](sky/backends/backend_utils.py)
- [sky/backends/cloud_vm_ray_backend.py](sky/backends/cloud_vm_ray_backend.py)
- [sky/cli.py](sky/cli.py)
- [sky/client/cli/command.py](sky/client/cli/command.py)
- [sky/client/sdk.py](sky/client/sdk.py)
- [sky/client/sdk_async.py](sky/client/sdk_async.py)
- [sky/clouds/aws.py](sky/clouds/aws.py)
- [sky/clouds/azure.py](sky/clouds/azure.py)
- [sky/clouds/cloud.py](sky/clouds/cloud.py)
- [sky/clouds/gcp.py](sky/clouds/gcp.py)
- [sky/clouds/ibm.py](sky/clouds/ibm.py)
- [sky/clouds/lambda_cloud.py](sky/clouds/lambda_cloud.py)
- [sky/clouds/oci.py](sky/clouds/oci.py)
- [sky/clouds/scp.py](sky/clouds/scp.py)
- [sky/core.py](sky/core.py)
- [sky/exceptions.py](sky/exceptions.py)
- [sky/execution.py](sky/execution.py)
- [sky/global_user_state.py](sky/global_user_state.py)
- [sky/jobs/__init__.py](sky/jobs/__init__.py)
- [sky/jobs/client/sdk.py](sky/jobs/client/sdk.py)
- [sky/jobs/client/sdk_async.py](sky/jobs/client/sdk_async.py)
- [sky/jobs/server/server.py](sky/jobs/server/server.py)
- [sky/optimizer.py](sky/optimizer.py)
- [sky/resources.py](sky/resources.py)
- [sky/schemas/api/__init__.py](sky/schemas/api/__init__.py)
- [sky/serve/client/sdk_async.py](sky/serve/client/sdk_async.py)
- [sky/serve/server/server.py](sky/serve/server/server.py)
- [sky/server/clean_env.py](sky/server/clean_env.py)
- [sky/server/common.py](sky/server/common.py)
- [sky/server/constants.py](sky/server/constants.py)
- [sky/server/requests/executor.py](sky/server/requests/executor.py)
- [sky/server/requests/payloads.py](sky/server/requests/payloads.py)
- [sky/server/requests/preconditions.py](sky/server/requests/preconditions.py)
- [sky/server/requests/queues/base.py](sky/server/requests/queues/base.py)
- [sky/server/requests/requests.py](sky/server/requests/requests.py)
- [sky/server/server.py](sky/server/server.py)
- [sky/server/stream_utils.py](sky/server/stream_utils.py)
- [sky/utils/cli_utils/status_utils.py](sky/utils/cli_utils/status_utils.py)
- [sky/utils/context.py](sky/utils/context.py)
- [sky/utils/context_utils.py](sky/utils/context_utils.py)
- [tests/common_test_fixtures.py](tests/common_test_fixtures.py)
- [tests/test_api.py](tests/test_api.py)
- [tests/test_smoke.py](tests/test_smoke.py)
- [tests/unit_tests/test_consolidation_env_leak.py](tests/unit_tests/test_consolidation_env_leak.py)
- [tests/unit_tests/test_sky/client/test_sdk_async.py](tests/unit_tests/test_sky/client/test_sdk_async.py)
- [tests/unit_tests/test_sky/jobs/test_client_sdk.py](tests/unit_tests/test_sky/jobs/test_client_sdk.py)
- [tests/unit_tests/test_sky/server/requests/test_executor.py](tests/unit_tests/test_sky/server/requests/test_executor.py)
- [tests/unit_tests/test_sky/server/requests/test_requests.py](tests/unit_tests/test_sky/server/requests/test_requests.py)
- [tests/unit_tests/test_sky/server/test_common.py](tests/unit_tests/test_sky/server/test_common.py)
- [tests/unit_tests/test_sky/server/test_server.py](tests/unit_tests/test_sky/server/test_server.py)
- [tests/unit_tests/test_sky/test_sky_logging.py](tests/unit_tests/test_sky/test_sky_logging.py)

</details>



This document provides a comprehensive overview of SkyPilot's system architecture, organized into logical layers from user interfaces through orchestration, cloud abstraction, and infrastructure provisioning. It describes the major components, their interactions, and data flow patterns.

## Architecture Overview

SkyPilot follows a layered architecture that provides a unified interface for provisioning and managing workloads across multiple cloud providers. The system consists of six primary layers:

1.  **User Interface Layer**: CLI, Python SDK, and API Server for user interaction.
2.  **Orchestration Layer**: Execution engine, optimizer, and backend management.
3.  **Job Management Systems**: Fault-tolerant managed jobs and SkyServe for model serving.
4.  **Cloud Abstraction Layer**: Uniform interface to multiple cloud providers.
5.  **Provisioning Layer**: Cloud-specific provisioners and Ray cluster templates.
6.  **Data & State Management**: Persistent storage for cluster metadata and job state.

### Overall System Architecture

```mermaid
graph TB
    subgraph UserInterface["User Interface Layer"]
        CLI["sky CLI<br/>sky/cli.py"]
        PyAPI["Python SDK<br/>sky.launch, sky.exec"]
        APIServer["API Server<br/>sky/server/server.py"]
    end
    
    subgraph Orchestration["Orchestration Layer"]
        Execution["Execution Engine<br/>sky/execution.py<br/>Task lifecycle stages"]
        Optimizer["Resource Optimizer<br/>sky/optimizer.py<br/>Cost/time optimization"]
        Backend["CloudVmRayBackend<br/>sky/backends/cloud_vm_ray_backend.py"]
    end
    
    subgraph JobManagement["Job Management Systems"]
        ManagedJobs["Managed Jobs<br/>sky/jobs/controller.py"]
        SkyServe["SkyServe<br/>sky/serve/server/core.py"]
        Scheduler["Job Scheduler<br/>sky/jobs/scheduler.py"]
    end
    
    subgraph CloudAbstraction["Cloud Abstraction Layer"]
        CloudInterface["clouds.Cloud<br/>sky/clouds/cloud.py<br/>Abstract base class"]
        AWS["AWS<br/>sky/clouds/aws.py"]
        GCP["GCP<br/>sky/clouds/gcp.py"]
        Azure["Azure<br/>sky/clouds/azure.py"]
        K8s["Kubernetes<br/>sky/clouds/kubernetes.py"]
        Others["Lambda/OCI/SCP/IBM/etc."]
    end
    
    subgraph Provisioning["Provisioning Layer"]
        Provisioners["Cloud Provisioners<br/>sky/provision/*/"]
        Templates["Ray Cluster Templates<br/>sky/templates/*-ray.yml.j2"]
        K8sUtils["Kubernetes Utils<br/>sky/provision/kubernetes/utils.py"]
    end
    
    subgraph StateManagement["Data & State Management"]
        Storage["Storage System<br/>sky/data/storage.py"]
        GlobalState["Global User State<br/>sky/global_user_state.py<br/>SQLite cluster metadata"]
        JobState["Job State<br/>sky/jobs/state.py"]
    end
    
    subgraph Infrastructure["Infrastructure Targets"]
        CloudVMs["Cloud VMs<br/>AWS/GCP/Azure/etc."]
        K8sClusters["Kubernetes Clusters<br/>EKS/GKE/Generic"]
    end
    
    CLI --> Execution
    PyAPI --> Execution
    APIServer --> Execution
    
    Execution --> Optimizer
    Execution --> Backend
    Execution --> ManagedJobs
    Execution --> SkyServe
    
    Optimizer --> CloudInterface
    Backend --> CloudInterface
    ManagedJobs --> Scheduler
    
    CloudInterface --> AWS
    CloudInterface --> GCP
    CloudInterface --> Azure
    CloudInterface --> K8s
    CloudInterface --> Others
    
    AWS --> Provisioners
    GCP --> Provisioners
    Azure --> Provisioners
    K8s --> K8sUtils
    
    Provisioners --> Templates
    K8sUtils --> Templates
    
    Backend --> Storage
    Backend --> GlobalState
    ManagedJobs --> JobState
    Scheduler --> JobState
    
    Templates --> CloudVMs
    Templates --> K8sClusters
    K8sUtils --> K8sClusters
```

**Sources:** [sky/backends/cloud_vm_ray_backend.py:1-100](), [sky/execution.py:1-50](), [sky/core.py:1-100](), [sky/global_user_state.py:1-100]()

## User Interface Layer

SkyPilot provides three main interfaces for user interaction.

### Interface Components

| Interface | Entry Point | Purpose |
| :--- | :--- | :--- |
| **CLI** | `sky/cli.py` | Command-line interface for `sky launch`, `sky exec`, etc. |
| **Python SDK** | `sky/core.py` | Programmatic API: `sky.launch()`, `sky.exec()`, `sky.status()` |
| **API Server** | `sky/server/server.py` | FastAPI REST endpoints for remote/multi-user deployments |

All three interfaces converge on the same execution layer (`sky/execution.py`), ensuring consistent behavior regardless of entry point. The CLI is defined in `sky/cli.py` [sky/cli.py:1-10]() and invokes commands through `sky/client/cli/command.py` [sky/cli.py:3-9](). The API server uses FastAPI and includes a `RBACMiddleware` for access control [sky/server/server.py:195-213]().

**Sources:** [sky/cli.py:1-10](), [sky/core.py:1-60](), [sky/server/server.py:1-40](), [sky/server/server.py:195-213]()

## Orchestration Layer

The orchestration layer manages task lifecycle, resource optimization, and backend operations.

### Core Execution Pipeline

The execution pipeline follows a stage-based approach defined in the `sky.execution.Stage` enum [sky/execution.py:48-60]():

| Stage | Code Entity | Description |
| :--- | :--- | :--- |
| `OPTIMIZE` | `sky.core.optimize` | Selects optimal cloud/region/instance type |
| `PROVISION` | `backend.provision` | Creates/reuses cluster infrastructure |
| `SYNC_WORKDIR` | `backend.sync_workdir` | Syncs local working directory to remote |
| `SYNC_FILE_MOUNTS` | `backend.sync_file_mounts` | Syncs file mounts and storage |
| `SETUP` | `backend.setup` | Runs setup commands on cluster |
| `EXEC` | `backend.execute` | Executes user's run commands |
| `DOWN` | `backend.teardown` | (Optional) Tears down cluster |

### Execution Flow Sequence

```mermaid
sequenceDiagram
    participant User
    participant execution as "sky.execution._execute()"
    participant optimizer as "sky.optimizer.Optimizer"
    participant backend as "CloudVmRayBackend"
    participant provisioner as "RetryingVmProvisioner"
    participant skylet as "Skylet (Remote Cluster)"
    
    User->>execution: "launch(task, cluster_name)"
    
    Note over execution: "Stage.OPTIMIZE"
    execution->>optimizer: "optimize(dag, minimize=COST)"
    optimizer-->>execution: "optimized DAG with resources"
    
    Note over execution: "Stage.PROVISION"
    execution->>backend: "provision(task, resources)"
    backend->>provisioner: "provision_with_retries()"
    provisioner-->>backend: "ResourceHandle"
    backend->>backend: "global_user_state.add_or_update_cluster()"
    
    Note over execution: "Stage.SYNC_WORKDIR"
    execution->>backend: "sync_workdir()"
    
    Note over execution: "Stage.SYNC_FILE_MOUNTS"
    execution->>backend: "sync_file_mounts()"
    
    Note over execution: "Stage.SETUP"
    execution->>backend: "setup(handle, task)"
    backend->>skylet: "Run setup commands"
    
    Note over execution: "Stage.EXEC"
    execution->>backend: "execute(handle, task)"
    backend->>skylet: "job_lib.queue(run_cmd)"
    skylet-->>backend: "Job status & logs"
    
    Note over execution: "Stage.DOWN (optional)"
    execution->>backend: "teardown(handle, terminate=True)"
```

**Sources:** [sky/execution.py:48-60](), [sky/execution.py:158-183](), [sky/core.py:62-108]()

### Resource Optimization

The `sky.optimizer.Optimizer` class performs multi-cloud resource optimization, which is invoked via `sky.core.optimize` [sky/core.py:62-108](). It resolves and validates volumes [sky/core.py:96](), and selects the best execution plan based on cost or time [sky/core.py:65-74](). The optimization logic uses the `Resources` class to represent compute requirements [sky/resources.py:142-197]().

**Sources:** [sky/core.py:62-108](), [sky/resources.py:142-197]()

## CloudVmRayBackend

The `CloudVmRayBackend` class [sky/backends/cloud_vm_ray_backend.py:1-27]() is the primary backend implementation, orchestrating Ray cluster lifecycle on cloud VMs.

### Backend Component Architecture

```mermaid
graph TB
    subgraph Backend["CloudVmRayBackend"]
        provision["provision()<br/>sky/backends/cloud_vm_ray_backend.py"]
        execute["execute()<br/>sky/backends/cloud_vm_ray_backend.py"]
        setup["setup()<br/>sky/backends/cloud_vm_ray_backend.py"]
        teardown["teardown()<br/>sky/backends/cloud_vm_ray_backend.py"]
    end
    
    subgraph Provisioning["Provisioning Components"]
        RetryingVmProvisioner["RetryingVmProvisioner<br/>sky/backends/cloud_vm_ray_backend.py"]
        bulk_provision["bulk_provision()<br/>sky/provision/provisioner.py"]
        ray_up["monkey_patch_ray_up.py<br/>sky/backends/cloud_vm_ray_backend.py"]
    end
    
    subgraph CloudIntegration["Cloud Integration"]
        cloud_interface["sky.clouds.Cloud"]
        provision_templates["Ray cluster templates<br/>sky/templates/*.yml.j2"]
    end
    
    subgraph StateManagement["State Persistence"]
        global_user_state["global_user_state.py"]
        cluster_table["cluster_table<br/>SQLite"]
    end
    
    subgraph RemoteExecution["Remote Execution"]
        job_lib["job_lib.py<br/>sky/skylet/job_lib.py"]
        log_lib["log_lib.py<br/>sky/skylet/log_lib.py"]
    end
    
    provision --> RetryingVmProvisioner
    RetryingVmProvisioner --> bulk_provision
    bulk_provision --> provision_templates
    RetryingVmProvisioner --> ray_up
    provision --> global_user_state
    global_user_state --> cluster_table
    
    execute --> job_lib
    execute --> log_lib
```

**Sources:** [sky/backends/cloud_vm_ray_backend.py:1-50](), [sky/provision/provisioner.py:128-146](), [sky/global_user_state.py:91-140]()

### Provisioning and Failover

Provisioning is handled via `sky.provision.provisioner.bulk_provision`, which initializes the cloud environment and waits for instances to be ready [sky/provision/provisioner.py:128-171](). 

The system uses `_NODES_LAUNCHING_PROGRESS_TIMEOUT` to determine if a launch has stalled, triggering failover to other regions or clouds [sky/backends/cloud_vm_ray_backend.py:136-147](). If all options fail and `retry_until_up` is enabled, it waits for `_RETRY_UNTIL_UP_INIT_GAP_SECONDS` before retrying [sky/backends/cloud_vm_ray_backend.py:152-152]().

**Sources:** [sky/provision/provisioner.py:128-171](), [sky/backends/cloud_vm_ray_backend.py:136-152]()

## Data & State Management

SkyPilot maintains persistent state for cluster metadata and job history using SQLAlchemy and SQLite [sky/global_user_state.py:1-42]().

### State Database Schema

The `global_user_state.py` defines the core schema for local state management [sky/global_user_state.py:66-180]():

| Table | Purpose |
| :--- | :--- |
| `cluster_table` | Stores cluster metadata, status, handles, and autostop config [sky/global_user_state.py:91-140](). |
| `user_table` | Manages local user accounts for the API server [sky/global_user_state.py:75-89](). |
| `storage_table` | Tracks cloud storage objects created by SkyPilot [sky/global_user_state.py:142-150](). |
| `volume_table` | Manages persistent volumes (e.g., K8s PVCs) [sky/global_user_state.py:152-173](). |
| `cluster_history_table` | Records historical usage, requested resources, and intervals [sky/global_user_state.py:175-180](). |

**Sources:** [sky/global_user_state.py:66-180]()

## Remote Cluster Components (Skylet)

Skylet is the runtime agent executing on remote clusters, responsible for job queue management and log processing.

### Job Management (job_lib)
The `job_lib.py` module manages a local SQLite database (`jobs.db`) on the cluster [sky/skylet/job_lib.py:1-17](). It defines `JobStatus` states such as `INIT`, `PENDING`, `RUNNING`, `SUCCEEDED`, and `FAILED` [sky/skylet/job_lib.py:156-196]().

### Log Processing (log_lib)
The `log_lib.py` module provides utilities for streaming and processing subprocess output [sky/skylet/log_lib.py:1-19](). It includes `process_subprocess_stream` for handling stdout/stderr in threads [sky/skylet/log_lib.py:136-155]() and `run_with_log` for executing commands while logging to files [sky/skylet/log_lib.py:158-175]().

**Sources:** [sky/skylet/job_lib.py:1-196](), [sky/skylet/log_lib.py:1-175]()

## Testing Infrastructure

SkyPilot includes a comprehensive smoke test suite in `tests/test_smoke.py` that covers CLI commands, managed jobs, storage, and cloud-specific integrations [tests/test_smoke.py:1-42]().

**Sources:** [tests/test_smoke.py:1-42]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/examples/auto-failover.rst](docs/source/examples/auto-failover.rst)
- [docs/source/getting-started/installation.rst](docs/source/getting-started/installation.rst)
- [docs/source/getting-started/quickstart.rst](docs/source/getting-started/quickstart.rst)
- [docs/source/getting-started/tutorial.rst](docs/source/getting-started/tutorial.rst)
- [docs/source/reference/job-queue.rst](docs/source/reference/job-queue.rst)
- [docs/source/running-jobs/distributed-jobs.rst](docs/source/running-jobs/distributed-jobs.rst)
- [sky/adaptors/cloudflare.py](sky/adaptors/cloudflare.py)
- [sky/catalog/data_fetchers/fetch_nebius.py](sky/catalog/data_fetchers/fetch_nebius.py)
- [sky/check.py](sky/check.py)
- [sky/setup_files/dependencies.py](sky/setup_files/dependencies.py)
- [sky/setup_files/setup.py](sky/setup_files/setup.py)
- [sky/skypilot_config.py](sky/skypilot_config.py)
- [sky/utils/db/db_utils.py](sky/utils/db/db_utils.py)
- [tests/test_config.py](tests/test_config.py)
- [tests/unit_tests/test_sky/utils/test_db_utils.py](tests/unit_tests/test_sky/utils/test_db_utils.py)

</details>



This guide covers installing SkyPilot, configuring cloud credentials, and verifying your setup. The installation system uses `setup.py` with modular cloud dependencies defined in `dependencies.py`, while environment verification is handled via `sky check`.

## Installation Methods

SkyPilot supports installation via `pip` or `uv`. The package structure is defined in `sky/setup_files/setup.py` [sky/setup_files/setup.py:154-184]() with dependencies managed by `sky/setup_files/dependencies.py` [sky/setup_files/dependencies.py:13-99]().

### Standard pip Installation

Install from PyPI with cloud-specific extras:

```bash
# Recommended: isolated environment
conda create -y -n sky python=3.10
conda activate sky

# Install with cloud provider extras
pip install "skypilot[kubernetes,aws,gcp,azure]"
```

The `setup.py` defines `requires_python='>=3.9'` [sky/setup_files/setup.py:169]() and supports up to Python 3.13 [sky/setup_files/setup.py:177-182]().

### uv Package Manager Installation

SkyPilot supports `uv` with specific requirements to ensure `pip` is available for remote cluster setup [docs/source/getting-started/installation.rst:16-54]().

```bash
# uv venv method (--seed required for pip)
uv venv --seed --python 3.10
source .venv/bin/activate
uv pip install "skypilot[kubernetes,aws,gcp]"

# uv tool method (--with pip required)
uv tool install --with pip "skypilot[all]"
```

The `--seed` and `--with pip` flags are mandatory because SkyPilot uses `pip` to build wheels for remote cluster setup [docs/source/getting-started/installation.rst:33-37]().

### Development and Nightly Installation

For latest features or source-based development:

```bash
# Nightly build
pip install skypilot-nightly

# From source
git clone https://github.com/skypilot-org/skypilot.git
cd skypilot
pip install -e .
```

**Package Resolution and Setup Flow**
```mermaid
graph TD
    UserInstall["pip install skypilot[extras]"] --> setup_py["sky/setup_files/setup.py"]
    
    setup_py --> runpy_call["runpy.run_path(dependencies.py)"]
    runpy_call --> dependencies_py["sky/setup_files/dependencies.py"]
    
    dependencies_py --> install_requires["install_requires list"]
    dependencies_py --> extras_require["extras_require dict"]
    
    install_requires --> core_deps["click, colorama, jinja2, pyyaml, fastapi, etc."]
    
    extras_require --> aws_deps["aws: awscli, boto3, botocore"]
    extras_require --> gcp_deps["gcp: google-api-python-client, google-cloud-storage"]
    extras_require --> azure_deps["azure: azure-cli, azure-identity, azure-mgmt-*"]
    extras_require --> k8s_deps["kubernetes: kubernetes, websockets"]
    
    setup_py --> find_version["find_version() from sky/__init__.py"]
    setup_py --> console_scripts["entry_points: sky = sky.cli:cli"]
```
Sources: [sky/setup_files/setup.py:40-42](), [sky/setup_files/setup.py:154-173](), [sky/setup_files/dependencies.py:13-99](), [sky/setup_files/dependencies.py:150-200]()

## Dependency Architecture

SkyPilot's dependencies are modularized to keep the core installation lightweight while allowing flexible multi-cloud support.

| Variable | Purpose | Key Dependencies |
|----------|---------|------------------|
| `install_requires` | Core SkyPilot dependencies | `fastapi`, `uvicorn`, `sqlalchemy`, `pydantic`, `click`, `rich` |
| `extras_require` | Cloud-specific packages | AWS, GCP, Azure, Kubernetes, OCI, etc. |
| `server_dependencies` | API server requirements | `casbin`, `passlib`, `pyjwt`, `grpcio`, `protobuf` |
| `local_ray` | Ray framework | `ray[default] >= 2.6.1` |

**Dependency Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "Core Engine"
        "Cloud Drivers"
        "API Server"
    end

    subgraph "Code Entity Space"
        "Core Engine" --> install_requires["dependencies.py:install_requires"]
        "Cloud Drivers" --> extras_require["dependencies.py:extras_require"]
        "API Server" --> server_dependencies["dependencies.py:server_dependencies"]
        
        install_requires --> cli["sky.cli:cli"]
        extras_require --> aws_dep["aws_dependencies"]
        extras_require --> gcp_dep["gcp_dependencies"]
        
        server_dependencies --> fastapi_app["sky.server.api_server:app"]
    end
```
Sources: [sky/setup_files/dependencies.py:13-142](), [sky/setup_files/setup.py:170-173]()

## Cloud Credentials and Verification

### Configuration
SkyPilot relies on standard cloud CLI credentials and environment variables.

- **AWS**: `aws configure` (populates `~/.aws/credentials`) [sky/setup_files/dependencies.py:150-162]().
- **GCP**: `gcloud auth application-default login`.
- **Azure**: `az login`.
- **Cloudflare (R2)**: Requires `ACCOUNT_ID_PATH` (`~/.cloudflare/accountid`) and `R2_CREDENTIALS_PATH` (`~/.cloudflare/r2.credentials`) [sky/adaptors/cloudflare.py:23-24]().
- **Kubernetes**: Ensure `KUBECONFIG` is set or `~/.kube/config` exists.

### Verification with sky check
The `sky check` command iterates through registered clouds and verifies credential validity for different capabilities (e.g., `COMPUTE`, `STORAGE`) [sky/check.py:148-154](). It aggregates results into a persistable dictionary via `_build_check_results` [sky/check.py:44-96]().

**Credential Check Logic**
```mermaid
graph TD
    sky_check["sky check"] --> check_capabilities["check.py:check_capabilities()"]
    check_capabilities --> get_all_clouds["registry.py:CLOUD_REGISTRY"]
    
    subgraph "Per Cloud Verification"
        check_one["check_one_cloud_one_capability()"] --> check_creds["cloud.py:Cloud.check_credentials()"]
        check_creds --> aws_check["AWS.check_credentials()"]
        check_creds --> gcp_check["GCP.check_credentials()"]
        check_creds --> k8s_check["Kubernetes.check_credentials()"]
        check_creds --> r2_check["cloudflare.py:check_storage_credentials()"]
    end
    
    check_creds --> status_summary["Enabled/Disabled Output"]
```
Sources: [sky/check.py:148-170](), [sky/check.py:44-96](), [sky/adaptors/cloudflare.py:166-193](), [docs/source/getting-started/installation.rst:209-241]()

## User and Project Configuration

SkyPilot supports immutable user configurations loaded from `~/.sky/config.yaml` [sky/skypilot_config.py:120](). Project-specific overrides can be defined in `.sky.yaml` [sky/skypilot_config.py:121]().

- **Global Config**: Path defined by `_GLOBAL_CONFIG_PATH` or `ENV_VAR_GLOBAL_CONFIG` [sky/skypilot_config.py:115-120]().
- **Project Config**: Path defined by `_PROJECT_CONFIG_PATH` or `ENV_VAR_PROJECT_CONFIG` [sky/skypilot_config.py:117-121]().
- **Concurrency**: File access is managed via `filelock` at `SKYPILOT_CONFIG_LOCK_PATH` [sky/skypilot_config.py:150-157]().

Users can access these configurations via `skypilot_config.get_nested()` [sky/skypilot_config.py:12-19]().

Sources: [sky/skypilot_config.py:88-125](), [sky/skypilot_config.py:150-157](), [tests/test_config.py:131-144]()

## API Server Setup

SkyPilot can run in two modes:
1.  **Local Mode**: A local API server is started automatically when running CLI commands.
2.  **Remote Mode**: Connects to a centralized API server for team collaboration.

### Connecting to a Remote Server
Users can authenticate with a remote server using:
```bash
sky api login
```
This avoids the need for local cloud credentials or heavy dependencies [docs/source/getting-started/installation.rst:191-201]().

### Version Consistency and Database Management
When running locally, the version of SkyPilot on disk must match the running API server. If a mismatch is detected, the server should be restarted [docs/source/getting-started/installation.rst:185-189]().

SkyPilot uses SQLite/PostgreSQL for state management. Database operations utilize `sqlalchemy` and `aiosqlite` [sky/utils/db/db_utils.py:12-16](). Write operations are protected by a `_DB_TIMEOUT_S` of 60 seconds to handle high concurrency [sky/utils/db/db_utils.py:40]().

```bash
sky api stop
# The next sky command will restart it with the new version
```
Sources: [docs/source/getting-started/installation.rst:185-201](), [sky/utils/db/db_utils.py:12-40]()

## Remote Wheel Building
When launching a cluster, SkyPilot builds a wheel of its own source code to install on the remote nodes. This ensures the remote environment matches the local client.

- **Process**: `setup.py` uses `find_version()` to extract the version string from `sky/__init__.py` [sky/setup_files/setup.py:50-59]().
- **Commit Tracking**: It also injects the current git commit hash into `_SKYPILOT_COMMIT_SHA` via `replace_commit_hash()` during installation [sky/setup_files/setup.py:96-115]().
- **Remote Requirements**: Remote nodes require `pip` to install these wheels [docs/source/getting-started/installation.rst:33-37]().

Sources: [sky/setup_files/setup.py:50-115](), [docs/source/getting-started/installation.rst:33-37]()

---

# Page: User Guide

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/actions/run-python-tests/action.yaml](.github/actions/run-python-tests/action.yaml)
- [.github/workflows/image-vulnerability.yml](.github/workflows/image-vulnerability.yml)
- [.trivyignore](.trivyignore)
- [Dockerfile](Dockerfile)
- [agent/skills/skypilot/references/yaml-spec.md](agent/skills/skypilot/references/yaml-spec.md)
- [docs/README.md](docs/README.md)
- [docs/source/reference/yaml-spec.rst](docs/source/reference/yaml-spec.rst)
- [sky/client/cli/command.py](sky/client/cli/command.py)
- [sky/client/sdk.py](sky/client/sdk.py)
- [sky/client/sdk_async.py](sky/client/sdk_async.py)
- [sky/exceptions.py](sky/exceptions.py)
- [sky/jobs/__init__.py](sky/jobs/__init__.py)
- [sky/jobs/client/sdk.py](sky/jobs/client/sdk.py)
- [sky/jobs/client/sdk_async.py](sky/jobs/client/sdk_async.py)
- [sky/schemas/api/__init__.py](sky/schemas/api/__init__.py)
- [sky/serve/client/sdk_async.py](sky/serve/client/sdk_async.py)
- [sky/server/clean_env.py](sky/server/clean_env.py)
- [sky/server/common.py](sky/server/common.py)
- [sky/server/constants.py](sky/server/constants.py)
- [sky/server/requests/payloads.py](sky/server/requests/payloads.py)
- [tests/smoke_tests/docker/Dockerfile_test](tests/smoke_tests/docker/Dockerfile_test)
- [tests/smoke_tests/docker/entrypoint.sh](tests/smoke_tests/docker/entrypoint.sh)
- [tests/test_yamls/apiserver-start-stop.yaml](tests/test_yamls/apiserver-start-stop.yaml)
- [tests/unit_tests/test_consolidation_env_leak.py](tests/unit_tests/test_consolidation_env_leak.py)
- [tests/unit_tests/test_sky/client/test_sdk_async.py](tests/unit_tests/test_sky/client/test_sdk_async.py)
- [tests/unit_tests/test_sky/jobs/test_client_sdk.py](tests/unit_tests/test_sky/jobs/test_client_sdk.py)
- [tests/unit_tests/test_sky/server/test_common.py](tests/unit_tests/test_sky/server/test_common.py)
- [tests/unit_tests/test_sky/server/test_sdk.py](tests/unit_tests/test_sky/server/test_sdk.py)

</details>



This document provides a comprehensive guide for users to define tasks, launch clusters, manage resources, and interact with SkyPilot through the CLI and Python SDK. It serves as the high-level entry point for understanding the SkyPilot user experience.

## Core Concepts

SkyPilot operates around several key entities that users interact with to run workloads:

*   **Tasks**: The fundamental unit of work. A `Task` specifies resource requirements (CPUs, GPUs, etc.), setup commands, and the main run command. [sky/client/cli/command.py:65]()
*   **Resources**: A specification of the hardware and environment needed for a task, including cloud provider, instance type, accelerators, and disk settings. [sky/client/cli/command.py:61]()
*   **DAGs (Directed Acyclic Graphs)**: A collection of tasks with dependencies. Even a single task is internally treated as a one-node DAG. [sky/client/cli/command.py:57]()
*   **Clusters**: The actual virtual machine instances provisioned on a cloud to execute tasks. Clusters are tracked in the `global_user_state`. [sky/client/cli/command.py:98]()

## User Interaction Model

Users can interact with SkyPilot through three primary interfaces: the Command Line Interface (CLI), the Python SDK, and the REST API.

### CLI and SDK Architecture

The CLI is built on top of the SDK, and both communicate with the SkyPilot API Server. The API Server can run locally (default at `http://127.0.0.1:46580`) or on a remote machine/cluster. [sky/server/common.py:61-65]()

Title: User Interface to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language & UI Space"
        CLI["'sky launch' command"]
        SDK_Call["'sky.launch()' function"]
    end

    subgraph "Code Entity Space"
        CLI_Entry["sky/client/cli/command.py"]
        SDK_Entry["sky/client/sdk.py"]
        REST_Client["sky/server/rest.py"]
        Payloads["sky/server/requests/payloads.py"]
        RequestNames["sky/server/requests/request_names.py"]
    end

    CLI --> CLI_Entry
    SDK_Call --> SDK_Entry
    CLI_Entry --> SDK_Entry
    SDK_Entry -->|HTTP Request| REST_Client
    REST_Client -->|Parses| Payloads
    Payloads -->|Identified by| RequestNames
```
Sources: [sky/client/cli/command.py:1-25](), [sky/client/sdk.py:1-12](), [sky/server/requests/payloads.py:1-25](), [sky/server/common.py:61-65]()

### 1. CLI and SDK Interface
The `sky` CLI provides a user-friendly way to manage the lifecycle of AI workloads. Key commands include `sky launch` to start tasks, `sky status` to view clusters, and `sky down` to terminate them. [sky/client/cli/command.py:10-20]() The Python SDK offers equivalent functionality for programmatic control via functions like `sky.status()` and `sky.launch()`, which return futures that can be awaited. [sky/client/sdk.py:1-12]()

For details, see [CLI and SDK Interface](#2.1).

### 2. Task and DAG Specification
Tasks are typically defined in YAML files or via the `sky.Task` class. This specification includes the `workdir` to sync, `file_mounts` for data access, and `setup`/`run` scripts. [docs/source/reference/yaml-spec.rst:22-106]() SkyPilot also supports multi-task DAGs where tasks can be chained together. [sky/client/cli/command.py:154-157]()

For details, see [Task and DAG Specification](#2.2).

### 3. Resources and Multi-Cloud Optimization
SkyPilot automatically selects the most cost-effective or fastest cloud/region/instance for a given task. Users define requirements (e.g., `accelerators: H100:8`), and the optimizer queries the `catalog` to find the best match across enabled clouds. [docs/source/reference/yaml-spec.rst:28-65]() The `Resources` class handles specific constraints like `use_spot` or `disk_tier`. [docs/source/reference/yaml-spec.rst:39-42]()

For details, see [Resources and Multi-Cloud Optimization](#2.3).

### 4. Storage and File Mounts
SkyPilot provides a unified `Storage` abstraction to handle data across different clouds. It supports various modes like `MOUNT` (streaming via FUSE), `COPY` (eager download), and `MOUNT_CACHED` for VFS caching. [docs/source/reference/yaml-spec.rst:83-95]() This allows tasks to access S3, GCS, or R2 buckets as local directories. [agent/skills/skypilot/references/yaml-spec.md:82-95]()

For details, see [Storage and File Mounts](#2.4).

### 5. Cloud Provider Setup and Credentials
Before running tasks, users must configure credentials for their desired clouds. SkyPilot automatically pulls environment variables like `AWS_ACCESS_KEY_ID`, `GOOGLE_APPLICATION_CREDENTIALS`, or `KUBECONFIG` to authenticate requests. [sky/server/requests/payloads.py:57-73]()

For details, see [Cloud Provider Setup and Credentials](#2.5).

## Resource Lifecycle Flow

The following diagram illustrates how a user's request flows through the system's code entities to provision resources.

Title: Task Launch Sequence and Code Path
```mermaid
sequenceDiagram
    participant U as User (CLI/SDK)
    participant S as sky/server/common.py
    participant P as sky/server/requests/payloads.py
    participant J as sky/jobs/client/sdk.py
    participant R as sky/server/rest.py

    U->>S: make_authenticated_request()
    Note over S: Defined in sky/server/common.py
    S->>P: RequestBody (Payload)
    Note over P: sky/server/requests/payloads.py
    U->>J: launch(task)
    Note over J: sky/jobs/client/sdk.py
    J->>R: POST /jobs/launch
    R-->>U: stream_response()
    Note over U: sky/client/sdk.py:142
```
Sources: [sky/server/requests/payloads.py:150-160](), [sky/client/sdk.py:142-167](), [sky/jobs/client/sdk.py:45-54](), [sky/server/common.py:161-166]()

## Managed Jobs and Services
Beyond simple task launching, SkyPilot provides higher-level abstractions for production workloads:
*   **Managed Jobs**: Tasks that are automatically restarted upon preemption or failure, managed by a remote controller. [sky/jobs/client/sdk.py:45-78]()
*   **SkyServe**: A system for deploying model serving workloads with replicas, load balancing, and health checks. [sky/client/cli/command.py:62]()

For details, see [Managed Jobs and Services](#5).

Sources: [sky/client/cli/command.py:1-40](), [sky/client/sdk.py:1-30](), [docs/source/reference/yaml-spec.rst:1-110](), [sky/server/requests/payloads.py:1-158](), [sky/jobs/client/sdk.py:1-166](), [sky/server/common.py:61-100]()

---

# Page: CLI and SDK Interface

# CLI and SDK Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/skills/skypilot/references/cli-reference.md](agent/skills/skypilot/references/cli-reference.md)
- [agent/skills/skypilot/references/python-sdk.md](agent/skills/skypilot/references/python-sdk.md)
- [sky/adaptors/cudo.py](sky/adaptors/cudo.py)
- [sky/catalog/cudo_catalog.py](sky/catalog/cudo_catalog.py)
- [sky/catalog/data_fetchers/fetch_cudo.py](sky/catalog/data_fetchers/fetch_cudo.py)
- [sky/client/cli/command.py](sky/client/cli/command.py)
- [sky/client/cli/flags.py](sky/client/cli/flags.py)
- [sky/client/cli/table_utils.py](sky/client/cli/table_utils.py)
- [sky/client/cli/utils.py](sky/client/cli/utils.py)
- [sky/client/common.py](sky/client/common.py)
- [sky/client/sdk.py](sky/client/sdk.py)
- [sky/client/sdk_async.py](sky/client/sdk_async.py)
- [sky/exceptions.py](sky/exceptions.py)
- [sky/jobs/__init__.py](sky/jobs/__init__.py)
- [sky/jobs/client/sdk.py](sky/jobs/client/sdk.py)
- [sky/jobs/client/sdk_async.py](sky/jobs/client/sdk_async.py)
- [sky/provision/cudo/__init__.py](sky/provision/cudo/__init__.py)
- [sky/provision/cudo/cudo_utils.py](sky/provision/cudo/cudo_utils.py)
- [sky/provision/cudo/cudo_wrapper.py](sky/provision/cudo/cudo_wrapper.py)
- [sky/provision/cudo/instance.py](sky/provision/cudo/instance.py)
- [sky/provision/paperspace/utils.py](sky/provision/paperspace/utils.py)
- [sky/schemas/api/__init__.py](sky/schemas/api/__init__.py)
- [sky/schemas/api/responses.py](sky/schemas/api/responses.py)
- [sky/schemas/db/spot_jobs/021_add_status_override.py](sky/schemas/db/spot_jobs/021_add_status_override.py)
- [sky/serve/client/impl.py](sky/serve/client/impl.py)
- [sky/serve/client/sdk.py](sky/serve/client/sdk.py)
- [sky/serve/client/sdk_async.py](sky/serve/client/sdk_async.py)
- [sky/server/clean_env.py](sky/server/clean_env.py)
- [sky/server/common.py](sky/server/common.py)
- [sky/server/constants.py](sky/server/constants.py)
- [sky/server/requests/payloads.py](sky/server/requests/payloads.py)
- [sky/server/requests/serializers/decoders.py](sky/server/requests/serializers/decoders.py)
- [sky/server/requests/serializers/encoders.py](sky/server/requests/serializers/encoders.py)
- [tests/smoke_tests/backward_compat/sdk_backward_compat_utils.py](tests/smoke_tests/backward_compat/sdk_backward_compat_utils.py)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/unit_tests/test_consolidation_env_leak.py](tests/unit_tests/test_consolidation_env_leak.py)
- [tests/unit_tests/test_sky/client/test_sdk_async.py](tests/unit_tests/test_sky/client/test_sdk_async.py)
- [tests/unit_tests/test_sky/jobs/test_client_sdk.py](tests/unit_tests/test_sky/jobs/test_client_sdk.py)
- [tests/unit_tests/test_sky/jobs/test_jobs_state.py](tests/unit_tests/test_sky/jobs/test_jobs_state.py)
- [tests/unit_tests/test_sky/jobs/test_server_queue.py](tests/unit_tests/test_sky/jobs/test_server_queue.py)
- [tests/unit_tests/test_sky/server/test_common.py](tests/unit_tests/test_sky/server/test_common.py)
- [tests/unit_tests/test_sky/test_cli_helpers.py](tests/unit_tests/test_sky/test_cli_helpers.py)
- [tests/unit_tests/test_sky/test_cli_infra_override.py](tests/unit_tests/test_sky/test_cli_infra_override.py)
- [tests/unit_tests/test_sky/test_cli_json_output.py](tests/unit_tests/test_sky/test_cli_json_output.py)

</details>



This document describes SkyPilot's user-facing interfaces: the command-line interface (CLI) and the Python Software Development Kit (SDK). Both interfaces provide access to the same underlying functionality through different interaction paradigms—the CLI for terminal-based workflows and the SDK for programmatic integration.

For information about the API Server architecture that processes these requests, see [API Server](#6). For details on how tasks and resources are specified, see [Task and DAG Specification](#2.2) and [Resources and Multi-Cloud Optimization](#2.3).

## Interface Architecture

SkyPilot provides two primary user interfaces that communicate with the same backend API server. The CLI wraps SDK functions, which in turn make authenticated HTTP requests to the API server.

### System Interface Mapping

The following diagram bridges the natural language commands to the internal code entities that handle them.

```mermaid
graph TB
    subgraph "User Layer (Natural Language Space)"
        CLI["sky launch / sky status<br/>sky/client/cli/command.py"]
        SDK_Call["sky.status() / sky.launch()<br/>sky/client/sdk.py"]
    end
    
    subgraph "Code Entity Space (Client)"
        SDK_Func["sdk.status()<br/>[sky/client/sdk.py:1012-1040]"]
        Payload["payloads.StatusBody<br/>[sky/server/requests/payloads.py:302-306]"]
        AuthReq["make_authenticated_request()<br/>[sky/server/common.py:156-161]"]
    end

    subgraph "Code Entity Space (Server)"
        FastAPI["@app.get('/status')<br/>[sky/server/server.py:1520-1550]"]
        ReqObj["requests_lib.Request<br/>[sky/server/requests/requests.py:1-50]"]
        GlobalState["global_user_state.get_clusters()<br/>[sky/global_user_state.py:1-100]"]
    end
    
    CLI -->|"Calls"| SDK_Func
    SDK_Call --> SDK_Func
    SDK_Func -->|"Constructs"| Payload
    Payload -->|"Sent via"| AuthReq
    AuthReq -->|"HTTP GET"| FastAPI
    FastAPI -->|"Creates"| ReqObj
    ReqObj -->|"Queries"| GlobalState
```

**Sources:** [sky/client/cli/command.py:1-112](), [sky/client/sdk.py:1-100](), [sky/server/requests/payloads.py:139-160]()

## CLI Command Structure

The CLI is built using the `click` framework and organized hierarchically. All commands are defined in `sky/client/cli/command.py` with consistent patterns [sky/client/cli/command.py:1-25]().

### Main Command Groups

```mermaid
graph LR
    subgraph "Core Commands"
        launch["sky launch<br/>Launch/reuse cluster"]
        exec["sky exec<br/>Execute on cluster"]
        status["sky status<br/>List clusters"]
        down["sky down<br/>Terminate cluster"]
        stop["sky stop<br/>Stop cluster"]
        start["sky start<br/>Start cluster"]
    end
    
    subgraph "Management Commands"
        queue["sky queue<br/>Job queue status"]
        cancel["sky cancel<br/>Cancel jobs"]
        logs["sky logs<br/>Stream job logs"]
        autostop["sky autostop<br/>Configure autostop"]
    end
    
    subgraph "Information Commands"
        showgpus["sky show-gpus<br/>List accelerators"]
        check["sky check<br/>Verify credentials"]
        endpoints["sky endpoints<br/>Show endpoints"]
    end
    
    subgraph "Advanced Features"
        jobs["sky jobs<br/>Managed jobs"]
        serve["sky serve<br/>Service deployment"]
        storage["sky storage<br/>Storage management"]
        api["sky api<br/>API server control"]
    end
```

**Sources:** [sky/client/cli/command.py:22-25](), [sky/client/cli/command.py:114-118]()

### Click Decorators and Options

The CLI uses a modular decorator system for adding common options. For example, `_CLUSTER_FLAG_HELP` provides a unified description for cluster naming [sky/client/cli/command.py:114-118](). Commands like `sky status` support flags for filtering by user or showing verbose fields [sky/client/cli/command.py:127-143]().

## SDK Function Structure

All SDK functions follow a consistent pattern: they accept parameters, construct request payloads, send HTTP requests, and return a `RequestId[T]` that can be awaited [sky/client/sdk.py:1-12]().

### SDK Function Signature Pattern

```mermaid
graph TB
    subgraph "SDK Function Call"
        Input["Function Parameters<br/>task, cluster_name, options"]
        Validation["Client-side Validation<br/>sdk.validate()"]
        Payload["Payload Construction<br/>LaunchBody, ExecBody, etc."]
        Request["HTTP Request<br/>make_authenticated_request()"]
        RequestId["Return RequestId[T]<br/>Typed future"]
    end
    
    subgraph "Result Retrieval"
        StreamGet["stream_and_get(request_id)<br/>Blocks until complete"]
        Get["get(request_id)<br/>Polls for result"]
        AsyncStreamGet["await stream_and_get_async()<br/>Async variant"]
    end
    
    Input --> Validation
    Validation --> Payload
    Payload --> Request
    Request --> RequestId
    
    RequestId -.->|"User calls"| StreamGet
    RequestId -.->|"Or calls"| Get
    RequestId -.->|"Or awaits"| AsyncStreamGet
```

**Sources:** [sky/client/sdk.py:137-183](), [sky/client/sdk.py:1012-1040]()

### Core SDK Functions

The table below maps major operations to their SDK functions and return types:

| Operation | SDK Function | Request Returns | Key Parameters |
|-----------|--------------|-----------------|----------------|
| Launch cluster | `sdk.launch()` | `Tuple[Optional[int], Optional[ResourceHandle]]` | `task`, `cluster_name` |
| Managed Job | `managed_jobs.launch()` | `Tuple[Optional[List[int]], Optional[ResourceHandle]]` | `task`, `pool`, `num_jobs` |
| Get status | `sdk.status()` | `List[StatusResponse]` | `cluster_names`, `refresh` |
| Stream response | `sdk.stream_response()`| `Optional[T]` | `request_id`, `response` |

**Sources:** [sky/client/sdk.py:137-141](), [sky/jobs/client/sdk.py:43-52](), [sky/client/sdk.py:1012-1040]()

### Request Payload Classes

Each SDK function constructs a Pydantic model payload defined in `sky/server/requests/payloads.py`. `BasePayload` is configured to ignore extra fields for backward compatibility [sky/server/requests/payloads.py:139-147]().

```mermaid
graph TB
    BasePayload["BasePayload<br/>[sky/server/requests/payloads.py:139]"]
    RequestBody["RequestBody<br/>[sky/server/requests/payloads.py:150]"]
    
    LaunchBody["LaunchBody<br/>[sky/server/requests/payloads.py:250]"]
    JobsLaunchBody["JobsLaunchBody<br/>[sky/jobs/client/sdk.py:152]"]
    
    BasePayload --> RequestBody
    RequestBody --> LaunchBody
    RequestBody --> JobsLaunchBody
```

**Sources:** [sky/server/requests/payloads.py:139-160](), [sky/jobs/client/sdk.py:152-158]()

## Request and Response Flow

### Synchronous Request Pattern

The typical synchronous SDK call follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant SDK as sdk.launch()
    participant Payload as LaunchBody
    participant HTTP as make_authenticated_request()
    participant Server as API Server
    participant Stream as stream_response()
    
    User->>SDK: Call sdk.launch(task, cluster_name)
    SDK->>Payload: Construct LaunchBody
    SDK->>HTTP: POST /launch with JSON body
    HTTP->>Server: Authenticated HTTP request
    Server-->>HTTP: Response with X-Skypilot-Request-ID
    HTTP-->>SDK: Extract request_id
    SDK-->>User: Return RequestId
    
    User->>Stream: stream_response(request_id, response)
    Stream->>Server: GET /api/stream?request_id=...
    Server-->>Stream: Stream logs line by line
    Stream->>Stream: rich_utils.decode_rich_status(response)
    Stream-->>User: Return result
```

**Sources:** [sky/client/sdk.py:137-183](), [sky/client/sdk.py:1012-1040]()

### Data Serialization and Compatibility

SkyPilot uses a sophisticated encoding/decoding system to handle complex objects like `ResourceHandle` over REST.
- **Encoders**: `pickle_and_encode` converts objects to base64-encoded pickle strings [sky/server/requests/serializers/encoders.py:25-30](). It also applies `serialize_utils.prepare_handle_for_backwards_compatibility` to ensure compatibility across versions [sky/server/requests/serializers/encoders.py:29]().
- **Decoders**: `decode_and_unpickle` reverses this process on the client side [sky/server/requests/serializers/decoders.py:25-26]().
- **Backward Compatibility**: `ResponseBaseModel` acts like a dictionary to support legacy SDK versions [sky/schemas/api/responses.py:16-34]().

**Sources:** [sky/server/requests/serializers/encoders.py:25-30](), [sky/server/requests/serializers/decoders.py:25-26](), [sky/schemas/api/responses.py:16-34]()

## Specialized SDK Modules

### Managed Jobs SDK

The managed jobs SDK handles submission and monitoring of fault-tolerant jobs. It injects the client's API server endpoint for tasks requiring `api_server_access` so that the job can interact with the SkyPilot API from the remote cluster [sky/jobs/client/sdk.py:126-147]().

| SDK Function | Purpose | Return Type |
|--------------|---------|-------------|
| `jobs_sdk.launch()` | Submit managed job | `RequestId[Tuple[Optional[List[int]], Optional[ResourceHandle]]]` |
| `jobs_sdk.queue_v2()`| Get job statuses | `RequestId[Tuple[List[ManagedJobRecord], ...]]` |

**Sources:** [sky/jobs/client/sdk.py:43-52](), [sky/jobs/client/sdk.py:167-180]()

## Authentication and Environment

### Request Environment Variables

Every request body includes environment context collected by `request_body_env_vars()`. This includes cloud credentials (AWS_PROFILE, KUBECONFIG, etc.) and user identification [sky/server/requests/payloads.py:57-86](). For local API servers, specific variables like `GOOGLE_APPLICATION_CREDENTIALS` and `AZURE_CLIENT_ID` are forwarded to ensure the server has access to the user's local cloud setup [sky/server/requests/payloads.py:57-73]().

**Sources:** [sky/server/requests/payloads.py:57-86](), [sky/server/requests/payloads.py:113-125]()

### Stream Response Mechanism

The `stream_response()` function provides real-time log streaming. It uses a `retry_context` to track progress and handle resumable streams across network failures [sky/client/sdk.py:162-195](). Receiving any message (including heartbeats) resets the consecutive-failure counter to maintain connection health [sky/client/sdk.py:180-186]().

```python
for line in rich_utils.decode_rich_status(response):
    if retry_context is not None:
        retry_context.progress_count += 1
    if line is not None:
        print(line, flush=True, end='', file=output_stream)
```

**Sources:** [sky/client/sdk.py:162-195]()

---

# Page: Task and DAG Specification

# Task and DAG Specification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/actions/run-python-tests/action.yaml](.github/actions/run-python-tests/action.yaml)
- [.github/workflows/image-vulnerability.yml](.github/workflows/image-vulnerability.yml)
- [.trivyignore](.trivyignore)
- [Dockerfile](Dockerfile)
- [agent/skills/skypilot/references/yaml-spec.md](agent/skills/skypilot/references/yaml-spec.md)
- [docs/README.md](docs/README.md)
- [docs/source/reference/storage.rst](docs/source/reference/storage.rst)
- [docs/source/reference/yaml-spec.rst](docs/source/reference/yaml-spec.rst)
- [examples/using_file_mounts.yaml](examples/using_file_mounts.yaml)
- [examples/using_file_mounts_with_env_vars.yaml](examples/using_file_mounts_with_env_vars.yaml)
- [sky/cloud_stores.py](sky/cloud_stores.py)
- [sky/data/data_transfer.py](sky/data/data_transfer.py)
- [sky/data/data_utils.py](sky/data/data_utils.py)
- [sky/data/mounting_utils.py](sky/data/mounting_utils.py)
- [sky/data/storage.py](sky/data/storage.py)
- [sky/task.py](sky/task.py)
- [sky/utils/dag_utils.py](sky/utils/dag_utils.py)
- [sky/utils/git.py](sky/utils/git.py)
- [tests/smoke_tests/docker/Dockerfile_test](tests/smoke_tests/docker/Dockerfile_test)
- [tests/smoke_tests/docker/entrypoint.sh](tests/smoke_tests/docker/entrypoint.sh)
- [tests/test_storage.py](tests/test_storage.py)
- [tests/test_yaml_parser.py](tests/test_yaml_parser.py)
- [tests/test_yamls/apiserver-start-stop.yaml](tests/test_yamls/apiserver-start-stop.yaml)
- [tests/unit_tests/test_sky/backends/test_cloud_vm_ray_backend.py](tests/unit_tests/test_sky/backends/test_cloud_vm_ray_backend.py)
- [tests/unit_tests/test_sky/jobs/test_server_core_secrets.py](tests/unit_tests/test_sky/jobs/test_server_core_secrets.py)
- [tests/unit_tests/test_sky/server/test_sdk.py](tests/unit_tests/test_sky/server/test_sdk.py)
- [tests/unit_tests/test_sky/storage/test_huggingface.py](tests/unit_tests/test_sky/storage/test_huggingface.py)
- [tests/unit_tests/test_sky/test_cli_secrets.py](tests/unit_tests/test_sky/test_cli_secrets.py)
- [tests/unit_tests/test_sky/test_git_repo.py](tests/unit_tests/test_sky/test_git_repo.py)
- [tests/unit_tests/test_sky/test_task.py](tests/unit_tests/test_sky/test_task.py)
- [tests/unit_tests/test_sky/utils/test_dag_yaml_utils.py](tests/unit_tests/test_sky/utils/test_dag_yaml_utils.py)

</details>



This document explains how to define tasks and DAGs in SkyPilot through YAML specifications and Python APIs. A `sky.Task` represents a unit of computation with resource requirements, execution commands, and data dependencies. Tasks can be organized into `sky.Dag` workflows with execution dependencies.

## Overview

A `sky.Task` ([sky/task.py:241-385]()) is the fundamental unit of computation in SkyPilot, defined either programmatically or via YAML. Each task specifies:

- **Execution commands**: `setup` and `run` commands ([sky/task.py:248-249](), [sky/task.py:372-373]())
- **Resource requirements**: CPUs, GPUs, memory, cloud preferences via `resources` ([sky/task.py:259](), [sky/task.py:1120-1135]())
- **Data dependencies**: `file_mounts`, `storage_mounts`, `workdir`, and `volumes` ([sky/task.py:254-256](), [sky/task.py:258]())
- **Environment**: `envs`, `secrets` for environment variables ([sky/task.py:250-251](), [sky/task.py:360-363]())
- **Multi-node configuration**: `num_nodes` for distributed execution ([sky/task.py:253]())

Tasks are organized into `sky.Dag` objects ([sky/dag.py]()) that manage dependencies and execution ordering. The DAG ensures tasks execute in topologically sorted order based on declared dependencies.

Sources: [sky/task.py:241-385](), [sky/dag.py]()

## Task Class Architecture

The `sky.Task` class is defined in [sky/task.py:241-355]() and provides both programmatic and YAML-based task definition via `Task.from_yaml` ([sky/task.py:461]()).

**Task Creation from YAML**

```mermaid
graph TD
    YAML["task.yaml file"] --> FromYaml["Task.from_yaml() [sky/task.py:461]"]
    FromYaml --> YamlLoad["yaml_utils.load_yaml() [sky/utils/yaml_utils.py]"]
    YamlLoad --> SchemaValidation["schemas.get_task_schema() [sky/utils/schemas.py]"]
    SchemaValidation --> TaskInit["Task.__init__() [sky/task.py:241]"]
    
    subgraph "Task Validation and Preprocessing"
        TaskInit --> ValidateName["_is_valid_name() [sky/task.py:57]"]
        TaskInit --> DockerLogin["_with_docker_login_config() [sky/task.py:187]"]
        TaskInit --> FillEnvs["_fill_in_env_vars() [sky/task.py:83]"]
    end
    
    TaskInit --> TaskInstance["sky.Task instance"]
    TaskInstance --> Resources["self.resources: Set[Resources] [sky/task.py:259]"]
    TaskInstance --> FileMount["self.file_mounts: Dict [sky/task.py:254]"]
    TaskInstance --> StorageMount["self.storage_mounts: Dict[str, Storage] [sky/task.py:255]"]
    TaskInstance --> Volumes["self._volumes: Dict [sky/task.py:258]"]
```

**Task Attributes**

The `Task` class maintains the following key attributes:
- `name`: Optional task identifier ([sky/task.py:356]()). Validated against ASCII alphanumeric regex ([sky/task.py:46-50]()).
- `run`: Shell command(s) or callable for execution ([sky/task.py:372]()).
- `setup`: Commands executed before run ([sky/task.py:373]()).
- `workdir`: Local directory or git repository to sync ([sky/task.py:380]()).
- `num_nodes`: Number of nodes for multi-node tasks ([sky/task.py:253]()).
- `resources`: Set of `resources_lib.Resources` specifications ([sky/task.py:259]()).
- `file_mounts`: Dict mapping remote paths to local/cloud sources ([sky/task.py:254]()).
- `storage_mounts`: Dict mapping paths to `storage_lib.Storage` objects ([sky/task.py:255]()).
- `_envs`: Environment variables ([sky/task.py:360]()).
- `_secrets`: Secret environment variables (`SecretStr`) ([sky/task.py:361-363]()).

Sources: [sky/task.py:241-400](), [sky/utils/yaml_utils.py](), [sky/utils/schemas.py](), [sky/task.py:46-80]()

## Task YAML Fields

### Execution Commands

| Field | Type | Purpose | Task Class Reference |
|-------|------|---------|---------------------|
| `name` | string | Task identifier for display | [sky/task.py:356]() |
| `setup` | string or list | Commands run during setup stage | [sky/task.py:373]() |
| `run` | string, list, or callable | Main execution commands | [sky/task.py:372]() |
| `envs` | dict | Environment variables | [sky/task.py:360]() |
| `secrets` | dict | Secret environment variables (redacted in logs) | [sky/task.py:361-363]() |

The `run` field accepts three formats:
1. **String**: Same command on all nodes.
2. **List of strings**: Concatenated into a single script via `_concat()` ([sky/task.py:366-370]()).
3. **Callable**: Function taking `(node_rank: int, node_ips: List[str])` and returning command string ([sky/task.py:52-54]()).

Sources: [sky/task.py:241-373](), [docs/source/reference/yaml-spec.rst:103-112]()

### Working Directory

The `workdir` field syncs local files or clones git repositories before task execution ([docs/source/reference/yaml-spec.rst:133-169]()):

```yaml
# Local directory
workdir: ~/my-code

# Git repository
workdir:
  url: https://github.com/skypilot-org/skypilot.git
  ref: main
```

The implementation uses `rsync` for local directories and `git clone` for repositories ([docs/source/reference/yaml-spec.rst:133-169]()). Workdir contents are synced to `~/sky_workdir` on the remote cluster ([docs/source/reference/yaml-spec.rst:131-136]()). Validation is handled by `expand_and_validate_workdir` ([sky/task.py:848]()).

Sources: [sky/task.py:380](), [sky/task.py:848-874](), [sky/utils/git.py](), [docs/source/reference/yaml-spec.rst:133-169]()

### Environment Variables and Secrets

Environment variables can be specified in `envs` or `secrets` ([docs/source/reference/yaml-spec.rst:73-80]()):

```yaml
envs:
  MODEL_SIZE: 7b
  LEARNING_RATE: 0.001

secrets:
  HF_TOKEN: my-secret-value
```

Environment variables support string interpolation using `${VAR}` or `$VAR` syntax. The `_fill_in_env_vars()` function ([sky/task.py:83-126]()) performs interpolation across `file_mounts` and service configurations using values from `task.envs`. Secrets are handled using Pydantic's `SecretStr` ([sky/task.py:11]()) and are redacted in YAML exports ([sky/task.py:1550-1570]()).

Sources: [sky/task.py:83-126](), [sky/task.py:360-363](), [docs/source/reference/yaml-spec.rst:73-80](), [sky/task.py:1550-1570]()

### Resource Specification

The `resources` field defines hardware and cloud provider requirements. Resources are represented by the `resources_lib.Resources` class ([sky/task.py:259]()):

```yaml
resources:
  infra: aws/us-west-2
  accelerators: H100:8
  cpus: 4+
  use_spot: true
```

**Multi-Resource Specifications**
Tasks can specify multiple resource alternatives for optimizer selection via `any_of` or `ordered` ([docs/source/reference/yaml-spec.rst:60-69]()):

```yaml
resources:
  any_of:
    - infra: aws
      accelerators: V100:8
    - infra: gcp
      accelerators: T4:8
```

Sources: [sky/task.py:259](), [docs/source/reference/yaml-spec.rst:203-252](), [sky/task.py:1120-1135]()

## File Mounts and Storage

### File Mounts

The `file_mounts` field maps remote paths to local or cloud sources ([sky/task.py:254]()):

```yaml
file_mounts:
  /remote/code: ~/local/code
  /remote/data: s3://my-bucket/data
```

**File Mount Processing Pipeline**

```mermaid
graph LR
    YAML["file_mounts YAML"] --> TaskFileMounts["Task.file_mounts Dict [sky/task.py:254]"]
    TaskFileMounts --> Validate["expand_and_validate_file_mounts() [sky/task.py:876]"]
    Validate --> SyncStage["Stage.SYNC_FILE_MOUNTS [sky/execution.py]"]
    
    SyncStage --> LocalFiles["Local paths: rsync"]
    SyncStage --> CloudURLs["Cloud URLs: cloud CLI"]
    
    LocalFiles --> RsyncCommand["command_runner.rsync() [sky/utils/command_runner.py]"]
    CloudURLs --> S3Sync["S3CloudStorage.make_sync_dir_command() [sky/cloud_stores.py:88]"]
    CloudURLs --> GsutilRsync["GcsCloudStorage.make_sync_dir_command() [sky/cloud_stores.py:164]"]
```

Implementation details:
- **Local Sync**: Uses `rsync` via `command_runner`.
- **Cloud Sync**: Uses cloud-specific CLIs (e.g., `aws s3 sync`, `gsutil rsync`) implemented in `S3CloudStorage` and `GcsCloudStorage` ([sky/cloud_stores.py:56-179]()).
- **Parallelism**: Up to `_MAX_CONCURRENT_UPLOADS` (32) concurrent upload processes ([sky/data/storage.py:78]()).

Sources: [sky/task.py:254](), [sky/cloud_stores.py:56-179](), [sky/data/storage.py:78](), [sky/task.py:876-930]()

### Storage Mounts

The `storage_mounts` field (part of `file_mounts` in YAML) provides persistent cloud storage using the `Storage` class ([sky/data/storage.py:1221]()).

```yaml
file_mounts:
  /data:
    name: my-bucket
    source: ~/local/data
    mode: MOUNT  # MOUNT, COPY, or MOUNT_CACHED
```

**Storage Modes** ([sky/data/storage.py:144-156](), [docs/source/reference/storage.rst:90-141]()):

| Mode | Behavior | Implementation Tool |
|------|----------|---------------------|
| `MOUNT` | FUSE mount, lazy loading | `goofys`, `gcsfuse`, `blobfuse2`, `rclone`, `hf-mount` |
| `COPY` | Pre-download to local disk | Cloud CLI (`aws s3 sync`, `gsutil rsync`, `azcopy`) |
| `MOUNT_CACHED` | FUSE mount with local VFS cache | `rclone` with caching flags |

**Mounting Implementation**
The `mounting_utils.py` module generates bash commands for mounting ([sky/data/mounting_utils.py:94-170]()):
- **S3-Compatible**: Uses `goofys` (x86_64) or `rclone` (ARM64) ([sky/data/mounting_utils.py:114-170]()).
- **GCS**: Uses `gcsfuse` ([sky/data/mounting_utils.py:24]()).
- **Azure**: Uses `blobfuse2` ([sky/data/mounting_utils.py:41]()).
- **Hugging Face**: Uses `hf-mount` via FUSE ([sky/data/mounting_utils.py:48-61]()).

Sources: [sky/data/storage.py:144-156](), [sky/data/mounting_utils.py:94-170](), [docs/source/reference/storage.rst:90-141](), [sky/data/storage.py:1221]()

## DAG Specification

### Creating DAGs

A `sky.Dag` ([sky/dag.py]()) organizes multiple tasks with dependencies.

```python
import sky

with sky.Dag() as dag:
    preprocess = sky.Task(name='preprocess', run='python prep.py')
    train = sky.Task(name='train', run='python train.py')
    
    # Define dependency
    dag.add(preprocess)
    dag.add(train)
    dag.add_edge(preprocess, train)
```

**DAG Internal Structure**

```mermaid
graph TD
    Dag["sky.Dag instance [sky/dag.py]"] --> tasks["self.tasks: List[Task]"]
    Dag --> graph["self.graph: nx.DiGraph"]
    
    subgraph "Task Dependency"
        TaskA["Task A (preprocess)"]
        TaskB["Task B (train)"]
        TaskA -->|Edge| TaskB
    end
    
    Dag --> Validate["validate() [sky/dag.py]"]
    Validate --> CycleCheck["nx.is_directed_acyclic_graph()"]
```

### Execution Pipeline

When a task or DAG is executed via `sky.launch()`, it progresses through stages defined in the execution engine:

```mermaid
graph TD
    Launch["sky.launch(task)"] --> Execute["_execute_dag()"]
    
    Execute --> OPTIMIZE["Stage.OPTIMIZE"]
    OPTIMIZE --> PROVISION["Stage.PROVISION"]
    PROVISION --> SYNC_WORKDIR["Stage.SYNC_WORKDIR"]
    SYNC_WORKDIR --> SYNC_FILE_MOUNTS["Stage.SYNC_FILE_MOUNTS"]
    SYNC_FILE_MOUNTS --> SETUP["Stage.SETUP"]
    SETUP --> EXEC["Stage.EXEC"]
    
    subgraph "Backend Interaction"
        OPTIMIZE --> Optimizer["optimizer.Optimizer.optimize()"]
        PROVISION --> BackendProv["backend.provision()"]
        EXEC --> BackendExec["backend.execute()"]
    end
```

**Job Submission**
Tasks in the `EXEC` stage are submitted to the remote cluster via `job_lib.queue()` ([sky/skylet/job_lib.py:121]()). Statuses are tracked in a remote SQLite database (`jobs.db`) ([sky/skylet/job_lib.py:72-130]()).

Sources: [sky/dag.py](), [sky/task.py:241-385](), [sky/skylet/job_lib.py:72-262](), [sky/cloud_stores.py:36-55]()

---

# Page: Resources and Multi-Cloud Optimization

# Resources and Multi-Cloud Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sky/clouds/aws.py](sky/clouds/aws.py)
- [sky/clouds/azure.py](sky/clouds/azure.py)
- [sky/clouds/cloud.py](sky/clouds/cloud.py)
- [sky/clouds/gcp.py](sky/clouds/gcp.py)
- [sky/clouds/ibm.py](sky/clouds/ibm.py)
- [sky/clouds/lambda_cloud.py](sky/clouds/lambda_cloud.py)
- [sky/clouds/oci.py](sky/clouds/oci.py)
- [sky/clouds/scp.py](sky/clouds/scp.py)
- [sky/optimizer.py](sky/optimizer.py)
- [sky/resources.py](sky/resources.py)
- [sky/utils/accelerator_registry.py](sky/utils/accelerator_registry.py)
- [sky/utils/registry.py](sky/utils/registry.py)
- [sky/utils/resources_utils.py](sky/utils/resources_utils.py)
- [tests/test_list_accelerators.py](tests/test_list_accelerators.py)
- [tests/test_optimizer_random_dag.py](tests/test_optimizer_random_dag.py)
- [tests/unit_tests/kubernetes/test_instance_type.py](tests/unit_tests/kubernetes/test_instance_type.py)
- [tests/unit_tests/test_sky/utils/test_accelerator_registry.py](tests/unit_tests/test_sky/utils/test_accelerator_registry.py)
- [tests/unit_tests/test_sky/utils/test_resources_utils.py](tests/unit_tests/test_sky/utils/test_resources_utils.py)

</details>



## Purpose and Scope

This document explains how SkyPilot specifies compute requirements through the `Resources` class and optimizes resource allocation across multiple cloud providers. It covers:

- Resource specification: CPUs, memory, accelerators, instance types, regions/zones, and constraints.
- Optimization algorithms: cost vs. time minimization across clouds.
- Multi-cloud resource selection: feasibility checking, pricing, and egress cost calculation.
- Provisioning flow: how optimized resources are translated to actual cloud instances.

For information about the actual provisioning and backend execution, see [Backend and Cluster Lifecycle](). For cloud provider setup and credentials, see [Cloud Provider Setup and Credentials]().

---

## Resources Class

The `Resources` class in [sky/resources.py:142-197]() is SkyPilot's core abstraction for specifying compute requirements. It is **immutable** once created, ensuring validation occurs whenever properties change.

### Core Fields

```mermaid
classDiagram
    class Resources {
        +Cloud cloud
        +str instance_type
        +Union[int, float, str] cpus
        +Union[int, float, str] memory
        +Dict[str, int] accelerators
        +Dict[str, str] accelerator_args
        +str region
        +str zone
        +bool use_spot
        +Dict[str, str] image_id
        +int disk_size
        +DiskTier disk_tier
        +NetworkTier network_tier
        +List[str] ports
        +Dict[str, str] labels
        +AutostopConfig autostop
        +validate()
        +is_launchable()
        +copy(**kwargs)
    }
    
    class AutostopConfig {
        +bool enabled
        +int idle_minutes
        +bool down
        +AutostopWaitFor wait_for
    }
    
    Resources --> AutostopConfig
```
**Sources:** [sky/resources.py:63-121](), [sky/resources.py:142-197]()

### Resource Specification Modes

Users can specify resources in several ways:

1.  **Fully Specified** (launchable): Cloud, instance type, and region are all set. [sky/resources.py:143-174]()
2.  **Partially Specified**: Only constraints like accelerators or CPUs are provided; the optimizer picks the best cloud/instance. [sky/resources.py:165-168]()
3.  **Priority-Based**: Multiple resource options with priorities. The optimizer tries higher priority resources first. [sky/resources.py:186](), [sky/resources.py:1134-1145]()

**Sources:** [sky/resources.py:161-197](), [sky/resources.py:1134-1145]()

### Resource Validation Flow

The `validate()` method ensures that the requested resources are consistent and supported by the chosen cloud provider.

```mermaid
graph TB
    Init["Resources.__init__()"]
    Validate["Resources.validate()"]
    Canon["_try_canonicalize_accelerators()"]
    Region["_try_validate_and_set_region_zone()"]
    Instance["_try_validate_instance_type()"]
    CPU["_try_validate_cpus_mem()"]
    Managed["_try_validate_managed_job_attributes()"]
    Image["_try_validate_image_id()"]
    Disk["_try_validate_disk_tier()"]
    
    Init --> Validate
    Validate --> Canon
    Canon --> Region
    Region --> Instance
    Instance --> CPU
    CPU --> Managed
    Managed --> Image
    Image --> Disk
    
    Canon -->|"Queries"| AccelReg["accelerator_registry.canonicalize_accelerator_name()"]
    Instance -->|"Checks"| CatalogCheck["catalog.get_instance_type_for_accelerator()"]
```
**Sources:** [sky/resources.py:1152-1163](), [sky/utils/accelerator_registry.py:84-133]()

The validation process:
1.  **Canonicalize accelerators**: Maps user-specified accelerator names to canonical forms using `accelerator_registry.py`. [sky/utils/accelerator_registry.py:84-133]()
2.  **Validate region/zone**: Ensures the specified region and zone are valid for the cloud. [sky/resources.py:1153]()
3.  **Validate instance type**: Checks if the instance type supports the requested accelerators, CPUs, and memory. [sky/resources.py:1154-1156]()
4.  **Validate CPUs/memory**: Verifies that CPU and memory constraints are satisfiable. [sky/resources.py:1157]()
5.  **Validate image ID**: Ensures the image ID is valid for the cloud and region. [sky/resources.py:1159]()

---

## Optimizer Architecture

The `Optimizer` class in [sky/optimizer.py:71]() implements cost and time minimization algorithms.

### Optimization Workflow

```mermaid
graph TB
    Input["User Dag with Tasks"]
    AddDummy["Optimizer._add_dummy_source_sink_nodes()"]
    EstimateCost["Optimizer._estimate_nodes_cost_or_time()"]
    FeasibleRes["Get feasible resources from catalog"]
    CalcEgress["Optimizer._egress_cost()"]
    Solve["Solve optimization problem (DP or ILP)"]
    SelectBest["Select best_resources for each task"]
    RemoveDummy["Optimizer._remove_dummy_source_sink_nodes()"]
    Output["Optimized Dag"]
    
    Input --> AddDummy
    AddDummy --> EstimateCost
    EstimateCost --> FeasibleRes
    EstimateCost --> CalcEgress
    FeasibleRes --> Solve
    CalcEgress --> Solve
    Solve --> SelectBest
    SelectBest --> RemoveDummy
    RemoveDummy --> Output
    
    FeasibleRes -->|"Queries"| CatalogAPI["catalog.get_hourly_cost()"]
    CalcEgress -->|"Queries"| EgressCalc["Cloud.get_egress_cost()"]
```
**Sources:** [sky/optimizer.py:109-142](), [sky/optimizer.py:238-318]()

### Egress Cost Calculation

Egress costs are computed when data moves between different cloud providers or regions.

| Cloud | Egress Cost Calculation Logic | Source |
| :--- | :--- | :--- |
| **AWS** | Based on tiered pricing for Internet egress | [sky/clouds/aws.py:374-384]() |
| **GCP** | Based on volume tiers (standard egress) | [sky/clouds/gcp.py:374-383]() |
| **Azure** | Tiered pricing based on monthly GBs | [sky/clouds/azure.py:142-163]() |
| **OCI** | Free for first 10TB per month | [sky/clouds/oci.py:175-185]() |

**Sources:** [sky/optimizer.py:75-86](), [sky/clouds/azure.py:142-163](), [sky/clouds/oci.py:175-185]()

### Optimization Algorithms

The optimizer selects an algorithm based on the DAG structure:

1.  **Dynamic Programming (DP)**: Used for linear chains or simple DAGs. [sky/optimizer.py:319-462]()
2.  **Integer Linear Programming (ILP)**: Used for complex DAGs with arbitrary dependencies. [sky/optimizer.py:464-689]()

---

## Multi-Cloud Resource Discovery

### Catalog System

The catalog system provides a unified interface to query pricing and availability across AWS, GCP, Azure, and others.

| Function | Description | Source |
| :--- | :--- | :--- |
| `get_hourly_cost` | Returns the hourly cost of an instance type | [sky/catalog/__init__.py:476]() |
| `get_accelerators` | Lists accelerators matching filters | [sky/catalog/__init__.py:392]() |
| `get_region_zones_for_instance_type` | Returns regions where an instance is available | [sky/catalog/__init__.py:575]() |

### Feasibility Filtering

The optimizer filters candidates using `Cloud.regions_with_offering()` to ensure the selected resources are actually provisionable.

```mermaid
graph TB
    Query["Cloud.regions_with_offering()"]
    
    subgraph "Implementations"
        AWS["AWS.regions_with_offering()"]
        GCP["GCP.regions_with_offering()"]
        Azure["Azure.regions_with_offering()"]
        Lambda["Lambda.regions_with_offering()"]
        SCP["SCP.regions_with_offering()"]
    end
    
    Query --> AWS
    Query --> GCP
    Query --> Azure
    Query --> Lambda
    Query --> SCP
    
    AWS -->|"Filters"| AWSCat["catalog.get_region_zones_for_instance_type()"]
    GCP -->|"Filters"| GCPCat["catalog.get_region_zones_for_accelerators()"]
```
**Sources:** [sky/clouds/cloud.py:199-212](), [sky/clouds/aws.py:345-357](), [sky/clouds/gcp.py:260-310](), [sky/clouds/azure.py:243-266](), [sky/clouds/lambda_cloud.py:76-94](), [sky/clouds/scp.py:96-118]()

---

## Spot Instances and Failover

SkyPilot optimizes for cost by supporting **Spot Instances** across major clouds. If a spot instance is requested (`use_spot=True`), the optimizer prioritizes spot pricing from the catalog.

### Multi-Cloud Failover

When provisioning fails (e.g., due to capacity exhaustion), SkyPilot performs failover by:
1.  Marking the failed resource as "blocked" in the `RetryingVmProvisioner`.
2.  Re-running the `Optimizer.optimize()` with the updated `blocked_resources` list. [sky/optimizer.py:111-112]()
3.  Attempting to provision the next best candidate (which might be in a different region or a different cloud).

**Sources:** [sky/optimizer.py:109-142](), [sky/resources.py:170-171]()

---

## Resource Priority and Overrides

### Priority
Users can provide a list of `Resources` objects to a `Task`. The optimizer respects the `priority` field (higher is tried first). If priorities are equal, it falls back to cost optimization. [sky/resources.py:1134-1145]()

**Sources:** [sky/resources.py:186](), [sky/resources.py:1134-1145]()

### Cluster Config Overrides
Advanced users can pass cloud-specific configuration via `_cluster_config_overrides`. This allows setting specific parameters like AWS Security Groups or GCP labels that are not natively abstracted by SkyPilot. [sky/resources.py:195]()

**Sources:** [sky/resources.py:195](), [sky/resources.py:1225-1284]()

### Disk and Network Tiers
SkyPilot abstracts storage and network performance through tiers.
- **Disk Tiers**: `LOW`, `MEDIUM`, `HIGH`, `ULTRA`, `BEST`. [sky/utils/resources_utils.py:30-36]()
- **Network Tiers**: `STANDARD`, `BEST`. [sky/utils/resources_utils.py:57-61]()

Different clouds support different subsets of these tiers. For example, Azure does not support `ULTRA` [sky/clouds/azure.py:80-81](), while OCI supports all except `ULTRA` [sky/clouds/oci.py:64-65]().

**Sources:** [sky/utils/resources_utils.py:30-84](), [sky/clouds/azure.py:77-81](), [sky/clouds/oci.py:64-67]()

---

# Page: Storage and File Mounts

# Storage and File Mounts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/examples/syncing-code-artifacts.rst](docs/source/examples/syncing-code-artifacts.rst)
- [docs/source/reference/storage.rst](docs/source/reference/storage.rst)
- [examples/using_file_mounts.yaml](examples/using_file_mounts.yaml)
- [sky/cloud_stores.py](sky/cloud_stores.py)
- [sky/data/data_transfer.py](sky/data/data_transfer.py)
- [sky/data/data_utils.py](sky/data/data_utils.py)
- [sky/data/mounting_utils.py](sky/data/mounting_utils.py)
- [sky/data/storage.py](sky/data/storage.py)
- [sky/data/storage_utils.py](sky/data/storage_utils.py)
- [sky/task.py](sky/task.py)
- [tests/test_storage.py](tests/test_storage.py)
- [tests/test_yaml_parser.py](tests/test_yaml_parser.py)
- [tests/test_yamls/test_skyignore.yaml](tests/test_yamls/test_skyignore.yaml)
- [tests/test_yamls/test_skyignore_verification.py](tests/test_yamls/test_skyignore_verification.py)
- [tests/unit_tests/test_sky/storage/test_huggingface.py](tests/unit_tests/test_sky/storage/test_huggingface.py)
- [tests/unit_tests/test_sky/storage/test_storage_utils.py](tests/unit_tests/test_sky/storage/test_storage_utils.py)
- [tests/unit_tests/test_sky/test_task.py](tests/unit_tests/test_sky/test_task.py)
- [tests/unit_tests/test_zip_and_unzip.py](tests/unit_tests/test_zip_and_unzip.py)

</details>



SkyPilot's storage system provides unified access to cloud object stores (S3, GCS, Azure Blob, R2, IBM COS, OCI, Nebius, CoreWeave, VastData, Hugging Face) through the `Storage` abstraction. The system supports three access modes: `MOUNT` (FUSE-based lazy loading), `COPY` (eager download), and `MOUNT_CACHED` (hybrid with rclone VFS cache). Storage objects can be specified in task YAML `file_mounts` fields and are lazily initialized via `Storage.construct()` to avoid triggering bucket creation on the client side.

**Supported Clouds:** [sky/data/storage.py:64-75]()

```python
STORE_ENABLED_CLOUDS = [
    'AWS', 'GCP', 'Azure', 'IBM', 'OCI', 'Nebius',
    'Cloudflare (R2)', 'CoreWeave', 'VastData', 'Hugging Face'
]
```

## Core Classes and Enums

### Storage Class Hierarchy

**Storage Class Relationship Diagram:**

```mermaid
graph TB
    Task["Task [sky/task.py]"]
    Storage["Storage [sky/data/storage.py]"]
    AbstractStore["AbstractStore [sky/data/storage.py]"]
    StoreMetadata["Storage.StorageMetadata [sky/data/storage.py]"]
    
    Task -->|"file_mounts: Dict[str, Union[str, Storage]]"| Storage
    Task -->|"workdir: str | Dict"| Workdir["Synced to ~/sky_workdir"]
    
    Storage -->|"stores: Dict[StoreType, AbstractStore]"| AbstractStore
    Storage -->|"name: Optional[str]"| Name["Bucket name"]
    Storage -->|"source: Optional[SourceType]"| Source["str | List[str]"]
    Storage -->|"mode: StorageMode"| Mode["MOUNT|COPY|MOUNT_CACHED"]
    Storage -->|"handle: StorageMetadata"| StoreMetadata
    
    S3Store["S3Store [sky/data/storage.py:1210]"]
    GcsStore["GcsStore [sky/data/storage.py:1571]"]
    AzureBlobStore["AzureBlobStore [sky/data/storage.py:1867]"]
    S3CompatibleStore["S3CompatibleStore [sky/data/storage.py:2146]"]
    HfStore["HfStore [sky/data/storage.py:2700]"]
    
    AbstractStore -->|implements| S3Store
    AbstractStore -->|implements| GcsStore
    AbstractStore -->|implements| AzureBlobStore
    AbstractStore -->|implements| S3CompatibleStore
    AbstractStore -->|implements| HfStore
```

**Key Classes and Methods:**

| Class | Key Fields | Key Methods |
|-------|-----------|-------------|
| `Storage` [sky/data/storage.py:560-795]() | `name`, `source`, `stores`, `mode`, `handle` | `construct()`, `add_store()`, `delete()`, `sync_all_stores()` |
| `AbstractStore` [sky/data/storage.py:320-558]() | `name`, `source`, `region`, `is_sky_managed` | `initialize()`, `upload()`, `delete()`, `mount_command()` |
| `Storage.StorageMetadata` [sky/data/storage.py:590-629]() | `storage_name`, `source`, `mode`, `sky_stores` | `add_store()`, `remove_store()` |

**Sources:** [sky/data/storage.py:320-795](), [sky/task.py:1-100](), [sky/data/storage.py:1210-2700]()

### StoreType and StorageMode Enums

**`StoreType` Enum [sky/data/storage.py:144-156]():**

```python
class StoreType(enum.Enum):
    S3 = 'S3'
    GCS = 'GCS'
    AZURE = 'AZURE'
    R2 = 'R2'
    IBM = 'IBM'
    OCI = 'OCI'
    NEBIUS = 'NEBIUS'
    COREWEAVE = 'COREWEAVE'
    VASTDATA = 'VASTDATA'
    HF = 'HF'
    VOLUME = 'VOLUME'
```

**`StorageMode` Enum [sky/data/storage.py:306-318]():**

```python
class StorageMode(enum.Enum):
    MOUNT = 'MOUNT'           # FUSE mount, streaming access
    COPY = 'COPY'             # Pre-fetch to local disk
    MOUNT_CACHED = 'MOUNT_CACHED'  # rclone VFS cache with async upload
```

**Sources:** [sky/data/storage.py:144-318]()

## Task File Mount Specification

### Processing Flow

**file_mounts Parsing Sequence:**

```mermaid
sequenceDiagram
    participant YAML as "task.yaml"
    participant Task as "Task.from_yaml_config [sky/task.py]"
    participant FillEnvs as "_fill_in_env_vars [sky/task.py]"
    participant Storage as "Storage.from_yaml_config [sky/data/storage.py]"
    participant Construct as "Storage.construct [sky/data/storage.py]"
    
    YAML->>Task: "file_mounts field"
    Task->>FillEnvs: "Replace ${VAR} in paths/names [sky/task.py:83-126]"
    FillEnvs-->>Task: "Resolved config"
    
    alt "src is dict (Storage spec)"
        Task->>Storage: "from_yaml_config(src_dict) [sky/data/storage.py:996]"
        Storage-->>Task: "Storage object"
    else "src is str (path or URI)"
        Task->>Task: "Assign as direct sync path"
    end
    
    Note over Task: "During Provisioning/Execution"
    Task->>Construct: "construct() - Create buckets & sync data [sky/data/storage.py:1016]"
```

**YAML Syntax Examples [docs/source/reference/storage.rst:26-72]():**

```yaml
file_mounts:
  # Local sync
  /remote/path: /local/path
  
  # Existing bucket mount
  /my_data:
    source: s3://my-bucket/
    mode: MOUNT
    
  # Mount with VFS caching
  /cached_data:
    source: s3://my-model-data
    mode: MOUNT_CACHED
```

**Sources:** [sky/task.py:83-126](), [docs/source/reference/storage.rst:26-72](), [sky/data/storage.py:893-1035](), [sky/task.py:1-100]()

## Mounting Utilities

### Command Generation

SkyPilot uses specialized tools for different clouds and architectures to implement `MOUNT` and `MOUNT_CACHED` modes.

**Mounting Tool Matrix [sky/data/mounting_utils.py:19-61]():**

| Tool | Version | Architecture | Cloud Support |
|------|---------|--------------|---------------|
| `goofys` | 0.24.0 | x86_64 | S3, R2, Nebius, CoreWeave, VastData |
| `rclone` | v1.68.2 | all | S3 (ARM64), MOUNT_CACHED mode |
| `gcsfuse` | 2.2.0 | all | GCS |
| `blobfuse2`| 2.2.0 | x86_64 | Azure Blob |
| `hf-mount` | v0.6.5 | x86_64 | Hugging Face (HF) |

**Mount Command Logic [sky/data/mounting_utils.py:114-170]():**

For S3-compatible stores, SkyPilot dynamically selects between `goofys` and `rclone` based on the remote machine's architecture:

```python
# sky/data/mounting_utils.py:164-169
mount_cmd = (f'{arch_check}'
             f'if [ "$ARCH" = "aarch64" ] || [ "$ARCH" = "arm64" ]; then '
             f'  {rclone_mount}; '
             f'else '
             f'  {goofys_mount}; '
             f'fi')
```

**Sources:** [sky/data/mounting_utils.py:19-170]()

### MOUNT_CACHED Mode

`MOUNT_CACHED` uses `rclone` with a VFS cache. This provides high-performance local file access while asynchronously syncing writes back to the cloud bucket. SkyPilot waits for cached entries to be uploaded before marking a task as complete [docs/source/reference/storage.rst:97]().

**rclone Cache Configuration [sky/data/mounting_utils.py:479-511]():**
- `--vfs-cache-mode full`: Caches both reads and writes.
- `--vfs-write-back 1s`: Delay before uploading modified files to the bucket.
- `--vfs-cache-max-size 10G`: Limits local disk usage for the cache (default).

**Sources:** [sky/data/mounting_utils.py:458-521](), [docs/source/reference/storage.rst:93-145](), [sky/data/storage.py:122-125]()

## CloudStorage Interface

The `CloudStorage` class provides a unified interface for bulk data transfers (syncing directories and files) between local environments and cloud buckets.

**CloudStorage Implementations [sky/cloud_stores.py:36-182]():**

```mermaid
graph LR
    CS["CloudStorage [sky/cloud_stores.py:36]"]
    S3CS["S3CloudStorage [sky/cloud_stores.py:56]"]
    GCSCS["GcsCloudStorage [sky/cloud_stores.py:109]"]
    AZCS["AzureBlobCloudStorage [sky/cloud_stores.py:181]"]
    
    CS --> S3CS
    CS --> GCSCS
    CS --> AZCS
    
    S3CS -->|"uses"| AWSCLI["aws s3 sync"]
    GCSCS -->|"uses"| GSUTIL["gsutil rsync"]
    AZCS -->|"uses"| AZCOPY["azcopy sync"]
```

**Sources:** [sky/cloud_stores.py:36-182]()

## Data Transfer and Sync

### Parallel Uploads

When uploading local data to a bucket in `COPY` mode or during storage initialization, SkyPilot uses a `ThreadPool` to parallelize `rsync` or cloud CLI commands.

**Parallel Upload Logic [sky/data/data_utils.py:458-540]():**
- `_group_files_by_dir`: Groups individual files into directory-level syncs to minimize overhead.
- `_MAX_CONCURRENT_UPLOADS = 32`: Maximum number of concurrent upload processes [sky/data/storage.py:78]().

**Sources:** [sky/data/data_utils.py:458-540](), [sky/data/storage.py:77-78]()

### Cross-Cloud Transfer

SkyPilot supports direct cloud-to-cloud transfer for S3 and GCS using the GCP Storage Transfer Service.

**Transfer Path [sky/data/data_transfer.py:40-123]():**
- `s3_to_gcs`: Configures a `storagetransfer` job on GCP to pull data directly from an AWS S3 bucket.

**Sources:** [sky/data/data_transfer.py:40-123]()

## Validation and Error Handling

### Storage Specification Validation

The `Storage` class validates combinations of `name`, `source`, and `mode` to ensure consistent state [sky/data/storage.py:1039-1117]().

- **Local Source Validation**: Local paths are expanded to absolute paths and verified to exist [sky/data/storage.py:821-898]().
- **Bucket Existence**: For existing buckets, SkyPilot verifies access using cloud-specific adaptors (e.g., `verify_s3_bucket` [sky/data/data_utils.py:156-164]()).

### Exclusion Rules

SkyPilot respects `.gitignore` and `.skyignore` files to exclude local files from being synced to buckets or clusters.

- `get_excluded_files_from_gitignore`: Uses `git ls-files` to identify ignored patterns [sky/data/storage_utils.py:61-156]().
- `get_excluded_files_from_skyignore`: Parses `.skyignore` using RSYNC-style filter rules [sky/data/storage_utils.py:25-58]().

**Sources:** [sky/data/storage.py:821-1117](), [sky/data/data_utils.py:156-178](), [sky/data/storage_utils.py:25-156]()

## Volumes

Volumes provide high-performance, region-locked persistent storage, primarily for Kubernetes (`k8s-pvc`) and RunPod.

**Volume Management:**
- **Persistent Volumes**: Managed via `sky volumes apply` and `sky volumes delete`.
- **Ephemeral Volumes**: Automatically created and deleted with the cluster lifecycle.
- **YAML Definition**: Specified under the `volumes` field in the task YAML [sky/task.py:28]().

**Sources:** [sky/task.py:28](), [sky/data/storage.py:156](), [sky/data/storage.py:144-156]()

---

# Page: Cloud Provider Setup and Credentials

# Cloud Provider Setup and Credentials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/cloud-setup/cloud-permissions/aws.rst](docs/source/cloud-setup/cloud-permissions/aws.rst)
- [docs/source/cloud-setup/cloud-permissions/gcp.rst](docs/source/cloud-setup/cloud-permissions/gcp.rst)
- [docs/source/cloud-setup/cloud-permissions/index.rst](docs/source/cloud-setup/cloud-permissions/index.rst)
- [docs/source/cloud-setup/cloud-permissions/nebius.rst](docs/source/cloud-setup/cloud-permissions/nebius.rst)
- [sky/adaptors/aws.py](sky/adaptors/aws.py)
- [sky/adaptors/azure.py](sky/adaptors/azure.py)
- [sky/adaptors/gcp.py](sky/adaptors/gcp.py)
- [sky/adaptors/nebius.py](sky/adaptors/nebius.py)
- [sky/catalog/data_fetchers/fetch_aws.py](sky/catalog/data_fetchers/fetch_aws.py)
- [sky/catalog/data_fetchers/fetch_runpod.py](sky/catalog/data_fetchers/fetch_runpod.py)
- [sky/catalog/runpod_catalog.py](sky/catalog/runpod_catalog.py)
- [sky/clouds/nebius.py](sky/clouds/nebius.py)
- [sky/clouds/runpod.py](sky/clouds/runpod.py)
- [sky/clouds/utils/gcp_utils.py](sky/clouds/utils/gcp_utils.py)
- [sky/clouds/vsphere.py](sky/clouds/vsphere.py)
- [sky/provision/azure/__init__.py](sky/provision/azure/__init__.py)
- [sky/provision/azure/instance.py](sky/provision/azure/instance.py)
- [sky/provision/do/instance.py](sky/provision/do/instance.py)
- [sky/provision/fluidstack/__init__.py](sky/provision/fluidstack/__init__.py)
- [sky/provision/fluidstack/fluidstack_utils.py](sky/provision/fluidstack/fluidstack_utils.py)
- [sky/provision/fluidstack/instance.py](sky/provision/fluidstack/instance.py)
- [sky/provision/gcp/config.py](sky/provision/gcp/config.py)
- [sky/provision/gcp/constants.py](sky/provision/gcp/constants.py)
- [sky/provision/gcp/instance.py](sky/provision/gcp/instance.py)
- [sky/provision/gcp/instance_utils.py](sky/provision/gcp/instance_utils.py)
- [sky/provision/hyperbolic/instance.py](sky/provision/hyperbolic/instance.py)
- [sky/provision/lambda_cloud/__init__.py](sky/provision/lambda_cloud/__init__.py)
- [sky/provision/lambda_cloud/config.py](sky/provision/lambda_cloud/config.py)
- [sky/provision/lambda_cloud/instance.py](sky/provision/lambda_cloud/instance.py)
- [sky/provision/lambda_cloud/lambda_utils.py](sky/provision/lambda_cloud/lambda_utils.py)
- [sky/provision/nebius/config.py](sky/provision/nebius/config.py)
- [sky/provision/nebius/constants.py](sky/provision/nebius/constants.py)
- [sky/provision/nebius/instance.py](sky/provision/nebius/instance.py)
- [sky/provision/nebius/utils.py](sky/provision/nebius/utils.py)
- [sky/provision/oci/instance.py](sky/provision/oci/instance.py)
- [sky/provision/paperspace/instance.py](sky/provision/paperspace/instance.py)
- [sky/provision/runpod/instance.py](sky/provision/runpod/instance.py)
- [sky/provision/runpod/utils.py](sky/provision/runpod/utils.py)
- [sky/templates/cudo-ray.yml.j2](sky/templates/cudo-ray.yml.j2)
- [sky/templates/fluidstack-ray.yml.j2](sky/templates/fluidstack-ray.yml.j2)
- [sky/templates/nebius-ray.yml.j2](sky/templates/nebius-ray.yml.j2)
- [sky/templates/paperspace-ray.yml.j2](sky/templates/paperspace-ray.yml.j2)
- [sky/templates/runpod-ray.yml.j2](sky/templates/runpod-ray.yml.j2)
- [sky/templates/vsphere-ray.yml.j2](sky/templates/vsphere-ray.yml.j2)
- [sky/utils/annotations.py](sky/utils/annotations.py)
- [sky/utils/lock_events.py](sky/utils/lock_events.py)
- [tests/unit_tests/test_adaptor.py](tests/unit_tests/test_adaptor.py)
- [tests/unit_tests/test_backend_utils.py](tests/unit_tests/test_backend_utils.py)
- [tests/unit_tests/test_cloud.py](tests/unit_tests/test_cloud.py)
- [tests/unit_tests/test_gcp.py](tests/unit_tests/test_gcp.py)
- [tests/unit_tests/test_lambda.py](tests/unit_tests/test_lambda.py)
- [tests/unit_tests/test_nebius.py](tests/unit_tests/test_nebius.py)
- [tests/unit_tests/test_nebius_security_groups.py](tests/unit_tests/test_nebius_security_groups.py)
- [tests/unit_tests/test_sky/provision/test_runpod_utils.py](tests/unit_tests/test_sky/provision/test_runpod_utils.py)
- [tests/unit_tests/test_sky/utils/test_annotations.py](tests/unit_tests/test_sky/utils/test_annotations.py)
- [tests/unit_tests/test_sky/utils/test_timeline.py](tests/unit_tests/test_sky/utils/test_timeline.py)

</details>



This page documents how to configure credentials for cloud providers and infrastructure platforms that SkyPilot supports. Once credentials are configured, SkyPilot can provision and manage resources on your behalf.

**Scope**: This page covers credential setup for individual users running SkyPilot locally, as well as the underlying implementation of authentication handlers. For team deployment with a remote API server, see [API Server](#6).

## Overview

SkyPilot supports 20+ cloud providers and infrastructure platforms. To use any cloud, you must:

1. Install cloud-specific Python dependencies (e.g., `pip install "skypilot[aws,gcp]"`)
2. Configure credentials according to each cloud's authentication mechanism
3. Verify access using `sky check`

SkyPilot discovers credentials from standard locations used by each cloud's CLI or SDK. It does not store credentials itself, but reads them from well-known file paths and environment variables.

## Credential Discovery Architecture

SkyPilot uses a registry-based approach where each cloud implementation defines its own credential checking logic. The `sky check` command iterates through registered clouds and verifies capabilities.

Title: SkyPilot Credential Discovery Flow
```mermaid
graph TB
    subgraph "User Environment"
        CredFiles["Credential Files<br/>~/.aws/credentials<br/>~/.config/gcloud/...<br/>~/.azure/...<br/>~/.kube/config"]
        EnvVars["Environment Variables<br/>AWS_ACCESS_KEY_ID<br/>GOOGLE_APPLICATION_CREDENTIALS<br/>etc."]
    end
    
    subgraph "SkyPilot Check Process"
        SkyCheck["sky.check.check_capabilities()"]
        CloudRegistry["sky.utils.registry.CLOUD_REGISTRY"]
        
        subgraph "Cloud Implementations"
            AWSCheck["AWS.check_credentials()"]
            GCPCheck["GCP.check_credentials()"]
            AzureCheck["Azure.check_credentials()"]
            NebiusCheck["Nebius.check_credentials()"]
        end
    end
    
    subgraph "Validation Results"
        EnabledClouds["Enabled Clouds List"]
        CredentialHints["Setup Hints for<br/>Missing Credentials"]
    end
    
    CredFiles --> CloudRegistry
    EnvVars --> CloudRegistry
    SkyCheck --> CloudRegistry
    CloudRegistry --> AWSCheck
    CloudRegistry --> GCPCheck
    CloudRegistry --> AzureCheck
    CloudRegistry --> NebiusCheck
    
    AWSCheck --> EnabledClouds
    GCPCheck --> EnabledClouds
    AzureCheck --> EnabledClouds
    
    AWSCheck --> CredentialHints
    GCPCheck --> CredentialHints
```
**Sources**: [sky/check.py:42-94](), [sky/utils/registry.py:1-20](), [sky/clouds/nebius.py:32-53]()

## AWS Setup

### Basic Configuration
AWS requires access key credentials configured via the `aws` CLI. SkyPilot uses `boto3` internally. The `sky.adaptors.aws` module provides thread-safe access to AWS clients and resources, handling automatic retries for `CredentialRetrievalError` [sky/adaptors/aws.py:100-108]().

### AWS Authentication Implementation
SkyPilot handles session creation using a thread-local TTL cache to ensure that rotated credentials (e.g., from assumed roles) are refreshed [sky/adaptors/aws.py:117-138]().

1. **Profile Selection**: SkyPilot respects the `AWS_PROFILE` environment variable or the profile specified in the SkyPilot config [sky/adaptors/aws.py:110-113]().
2. **SSM Support**: SkyPilot can use AWS Systems Manager (SSM) for SSH access via `use_ssm: true` in `~/.sky/config.yaml`. This requires the `AmazonSSMManagedInstanceCore` policy on the `skypilot-v1` role [docs/source/cloud-setup/cloud-permissions/aws.rst:60-97]().
3. **VPC Selection**: Users can specify custom VPCs via `aws.vpc_names` in the global config [docs/source/cloud-setup/cloud-permissions/aws.rst:150-168]().

**Sources**: [sky/adaptors/aws.py:76-108](), [sky/adaptors/aws.py:117-138](), [docs/source/cloud-setup/cloud-permissions/aws.rst:9-54]()

## GCP Setup

### Authentication Flow
GCP authentication typically involves `gcloud auth application-default login`. SkyPilot's GCP provisioner constructs clients for Compute, IAM, and TPU APIs [sky/provision/gcp/config.py:106-135]().

### Service Accounts and Roles
SkyPilot supports using GCP service accounts by setting `GOOGLE_APPLICATION_CREDENTIALS` [docs/source/cloud-setup/cloud-permissions/gcp.rst:30-38](). Default required roles include [docs/source/cloud-setup/cloud-permissions/gcp.rst:63-69]():
- `roles/compute.admin`
- `roles/iam.serviceAccountUser`
- `roles/storage.admin`
- `roles/iam.securityAdmin`

### GCP Instance Management
SkyPilot abstracts resource types through the `GCPInstance` base class [sky/provision/gcp/instance_utils.py:183-201](). It maps different handlers like `GCPComputeInstance` and `GCPTPUVMInstance` based on the node suffix [sky/provision/gcp/instance_utils.py:171-180]().

**Sources**: [sky/provision/gcp/instance_utils.py:171-201](), [docs/source/cloud-setup/cloud-permissions/gcp.rst:9-40]()

## Azure Setup

Azure authentication is managed via `az login`. SkyPilot uses the `AzureCliCredential` from the Azure Identity SDK [sky/adaptors/azure.py:116-116]().

### Azure Instance Status Mapping
The `AzureInstanceStatus` enum maps raw Azure power and provisioning states to SkyPilot's `ClusterStatus` [sky/provision/azure/instance.py:56-137]().

| Azure Power State | Provisioning State | SkyPilot Status |
|-------------------|--------------------|-----------------|
| `running`         | `Succeeded`        | `UP`            |
| `starting`        | `Creating`         | `INIT`          |
| `deallocated`     | `Succeeded`        | `STOPPED`       |

**Sources**: [sky/provision/azure/instance.py:65-103](), [sky/adaptors/azure.py:86-139]()

## Credential Handling Data Flow

This diagram illustrates how credentials flow from the local environment to the cloud provider during provisioning.

Title: Provisioning Credential Flow (Code Entity Space)
```mermaid
graph TD
    subgraph "Local Logic"
        Check["sky.check.get_cloud_credential_file_mounts"]
        Backend["sky.backends.backend_utils.write_cluster_config"]
    end

    subgraph "Adaptor Layer"
        AWS_Sess["sky.adaptors.aws.session"]
        GCP_Build["sky.adaptors.gcp.build"]
        Azure_Cred["sky.adaptors.azure.get_credentials"]
    end

    subgraph "Provisioner Logic"
        GCP_Config["sky.provision.gcp.config.bootstrap_instances"]
        Nebius_Util["sky.provision.nebius.utils.get_project_by_region"]
    end

    subgraph "Cloud SDKs"
        Boto3["boto3.session.Session"]
        GAuth["google.auth.default"]
        AzIdentity["azure.identity.AzureCliCredential"]
    end

    Check --> AWS_Sess
    Backend --> AWS_Sess
    AWS_Sess --> Boto3
    GCP_Config --> GCP_Build
    GCP_Build --> GAuth
    Nebius_Util --> GCP_Build
    Azure_Cred --> AzIdentity
```
**Sources**: [sky/adaptors/aws.py:117-138](), [sky/adaptors/azure.py:100-116](), [sky/provision/gcp/config.py:137-175](), [sky/provision/nebius/utils.py:49-62]()

## Nebius Setup

Nebius GPU Cloud requires a project ID and subnet configuration. SkyPilot can check for Nebius Object Storage profiles in AWS-style credential files [sky/clouds/nebius.py:32-53]().

1. **Credential Materialization**: To support remote controllers, SkyPilot materializes Nebius credentials into stable, uploadable files using a deterministic hashing strategy to avoid busting rsync caches [sky/clouds/nebius.py:56-87]().
2. **Resource Resolution**: The Nebius provisioner resolves subnet IDs to parent network IDs to manage Security Groups [sky/provision/nebius/utils.py:116-127]().
3. **GPU Clusters**: High-performance fabrics (InfiniBand) for H100/H200 are managed via `get_or_create_gpu_cluster` [sky/provision/nebius/utils.py:65-87]().

**Sources**: [sky/clouds/nebius.py:56-87](), [sky/provision/nebius/utils.py:65-127]()

## RunPod Setup

RunPod uses an API key stored in `~/.runpod/config.toml`. 

1. **Instance Listing**: SkyPilot uses a customized GraphQL query (`_QUERY_POD`) to retrieve pod information, including `containerRegistryAuthId` for private Docker images [sky/provision/runpod/utils.py:120-160]().
2. **Network Mapping**: RunPod uses a mapping of internal to public ports. SkyPilot parses the `runtime.ports` field to identify the SSH port (default 22) and external IP [sky/provision/runpod/utils.py:207-221]().

**Sources**: [sky/provision/runpod/utils.py:120-160](), [sky/provision/runpod/utils.py:192-224]()

## Cloud Provider Implementation Table

SkyPilot uses a provisioner registry to dispatch calls to specific cloud implementations.

| Provider | Provisioner Module | Template | Key Utility Class |
|----------|-----------------------|----------|-------------------|
| AWS      | `sky.provision.aws`   | `aws-ray.yml.j2` | `AWSInstance` |
| GCP      | `sky.provision.gcp`   | `gcp-ray.yml.j2` | `GCPComputeInstance` |
| Azure    | `sky.provision.azure` | `azure-ray.yml.j2` | `AzureInstanceStatus` |
| Nebius   | `sky.provision.nebius`| `nebius-ray.yml.j2`| `GpuClusterServiceClient` |
| RunPod   | `sky.provision.runpod`| `runpod-ray.yml.j2`| `runpod_commands` |

**Sources**: [sky/provision/gcp/instance_utils.py:171-180](), [sky/provision/nebius/utils.py:69-70](), [sky/templates/nebius-ray.yml.j2:10-12](), [sky/provision/runpod/utils.py:10-11]()

---

# Page: Execution Engine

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

# Page: Task Execution Pipeline

# Task Execution Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sky/backends/backend_utils.py](sky/backends/backend_utils.py)
- [sky/backends/cloud_vm_ray_backend.py](sky/backends/cloud_vm_ray_backend.py)
- [sky/cli.py](sky/cli.py)
- [sky/core.py](sky/core.py)
- [sky/execution.py](sky/execution.py)
- [sky/global_user_state.py](sky/global_user_state.py)
- [sky/provision/common.py](sky/provision/common.py)
- [sky/provision/instance_setup.py](sky/provision/instance_setup.py)
- [sky/provision/provisioner.py](sky/provision/provisioner.py)
- [sky/ssh_node_pools/deploy/deploy.py](sky/ssh_node_pools/deploy/deploy.py)
- [sky/usage/usage_lib.py](sky/usage/usage_lib.py)
- [sky/utils/cli_utils/status_utils.py](sky/utils/cli_utils/status_utils.py)
- [sky/utils/cluster_utils.py](sky/utils/cluster_utils.py)
- [sky/utils/common_utils.py](sky/utils/common_utils.py)
- [sky/utils/controller_utils.py](sky/utils/controller_utils.py)
- [tests/test_smoke.py](tests/test_smoke.py)
- [tests/unit_tests/test_controller_utils.py](tests/unit_tests/test_controller_utils.py)
- [tests/unit_tests/test_sky/utils/test_cluster_utils.py](tests/unit_tests/test_sky/utils/test_cluster_utils.py)
- [tests/unit_tests/test_sky/utils/test_common_utils.py](tests/unit_tests/test_sky/utils/test_common_utils.py)
- [tests/unit_tests/test_ssh_node_pools_deploy.py](tests/unit_tests/test_ssh_node_pools_deploy.py)

</details>



## Purpose and Scope

This page documents the complete execution pipeline for running a SkyPilot task from launch through completion. It covers the stages that tasks traverse (`OPTIMIZE`, `PROVISION`, `SYNC_WORKDIR`, `SETUP`, `EXEC`), the control flow orchestrated by the execution layer, and how the backend implements each stage. 

The pipeline is designed to be idempotent and re-entrant, allowing users to resume execution from specific stages or skip unnecessary steps if the cluster state is already initialized.

## Execution Stages

Every task execution proceeds through a defined sequence of stages. These stages are represented by the `Stage` enum in `sky/execution.py`.

Title: Task Execution Stage Transitions
```mermaid
graph TB
    CLONE_DISK["CLONE_DISK<br/>(Optional)"]
    OPTIMIZE["OPTIMIZE<br/>Select cloud, region, resources"]
    PROVISION["PROVISION<br/>Create/reuse cluster"]
    SYNC_WORKDIR["SYNC_WORKDIR<br/>Upload workdir files"]
    SYNC_FILE_MOUNTS["SYNC_FILE_MOUNTS<br/>Upload file_mounts"]
    SETUP["SETUP<br/>Run setup commands"]
    PRE_EXEC["PRE_EXEC<br/>Configure autostop"]
    EXEC["EXEC<br/>Run task commands"]
    DOWN["DOWN<br/>Tear down cluster"]
    
    CLONE_DISK --> OPTIMIZE
    OPTIMIZE --> PROVISION
    PROVISION --> SYNC_WORKDIR
    SYNC_WORKDIR --> SYNC_FILE_MOUNTS
    SYNC_FILE_MOUNTS --> SETUP
    SETUP --> PRE_EXEC
    PRE_EXEC --> EXEC
    EXEC --> DOWN
```
Sources: [sky/execution.py:48-59]()

### Stage Enum Definitions

The `Stage` enum defines the following lifecycle phases:

| Stage | Purpose | Implementation Hook |
|-------|---------|---------------------|
| `CLONE_DISK` | Create disk image from existing cluster | `_maybe_clone_disk_from_cluster` [sky/execution.py:62-110]() |
| `OPTIMIZE` | Select best cloud/region/resources | `sky.optimize` [sky/core.py:63-108]() |
| `PROVISION` | Provision or reuse cluster infrastructure | `backend.provision` [sky/backends/cloud_vm_ray_backend.py:842-1087]() |
| `SYNC_WORKDIR` | Transfer working directory to cluster | `backend.sync_workdir` [sky/backends/cloud_vm_ray_backend.py:2186-2235]() |
| `SYNC_FILE_MOUNTS` | Transfer file mounts and storage mounts | `backend.sync_file_mounts` [sky/backends/cloud_vm_ray_backend.py:2237-2373]() |
| `SETUP` | Execute setup commands | `backend.setup` [sky/backends/cloud_vm_ray_backend.py:2375-2461]() |
| `PRE_EXEC` | Configure autostop settings | `backend.set_autostop` [sky/backends/cloud_vm_ray_backend.py:2020-2098]() |
| `EXEC` | Execute task run commands | `backend.exec` [sky/backends/cloud_vm_ray_backend.py:2463-2612]() |
| `DOWN` | Tear down cluster | `backend.teardown` [sky/backends/cloud_vm_ray_backend.py:1775-1893]() |

Sources: [sky/execution.py:48-59](), [sky/execution.py:284-533]()

## Execution Entry Points

The execution pipeline is initiated through primary entry points that converge at the internal execution functions.

Title: Natural Language to Code Entity Space - Entry Points
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        UserCLI["'sky launch' command"]
        UserSDK["'sky.launch()' call"]
    end

    subgraph "CodeEntitySpace"
        CLI["sky.cli.cli()"]
        SDK["sky.core.launch()"]
        InternalExec["sky.execution._execute()"]
        InternalExecDAG["sky.execution._execute_dag()"]
    end

    UserCLI -.-> CLI
    UserSDK -.-> SDK
    CLI --> InternalExec
    SDK --> InternalExec
    InternalExec --> InternalExecDAG
```
Sources: [sky/cli.py:8-9](), [sky/execution.py:158-237](), [sky/execution.py:239-258]()

## Pipeline Orchestration Details

### Stage 1: CLONE_DISK
If `clone_disk_from` is provided, SkyPilot identifies the source cluster's cloud provider and region. It then calls `original_cloud.create_image_from_cluster` [sky/execution.py:75-81]() and `original_cloud.maybe_move_image` [sky/execution.py:90-96]() to prepare the target environment.

### Stage 2: OPTIMIZE
The optimizer calculates the most cost-effective or fastest resource plan.
- **Function**: `sky.optimize()` [sky/core.py:63-108]()
- **Logic**: It resolves and validates volumes [sky/core.py:96](), then calls `optimizer.Optimizer.optimize()` [sky/core.py:105-108]().
- **Result**: Sets `task.best_resources` [sky/execution.py:408]().

### Stage 3: PROVISION
Provisioning is handled by the backend (typically `CloudVmRayBackend`).
- **Implementation**: The backend uses `provisioner.bulk_provision` [sky/provision/provisioner.py:128-138]() to interact with cloud-specific APIs.
- **Failover**: Uses `RetryingVmProvisioner` [sky/backends/cloud_vm_ray_backend.py:729]() to handle resource unavailability by rotating through candidate regions.
- **Config**: Generates a Ray-compatible YAML via `backend_utils.write_cluster_config` [sky/backends/backend_utils.py:642-646]().
- **State**: On success, the cluster is added to `global_user_state` via `global_user_state.add_or_update_cluster` [sky/global_user_state.py:630]().

### Stage 4 & 5: SYNC_WORKDIR & SYNC_FILE_MOUNTS
These stages use `rsync` or cloud-specific transfer tools to move data.
- **Workdir**: Synchronizes the local directory specified in `task.workdir` [sky/execution.py:476-484]().
- **File Mounts**: Processes `task.file_mounts` [sky/execution.py:486-490]().
- **Storage**: If `Storage` objects are present, the backend mounts them (e.g., S3/GCS) using `storage_lib` via `backend.sync_file_mounts` [sky/backends/cloud_vm_ray_backend.py:2237-2373]().

### Stage 6: SETUP
Executes the `setup` section of the SkyPilot YAML.
- **Codegen**: `TaskCodeGen` methods like `_add_logging_functions` [sky/backends/task_codegen.py:71-86]() help generate a bash script containing the setup commands.
- **Execution**: The script is uploaded to `SKY_REMOTE_APP_DIR` (`~/.sky/sky_app`) [sky/backends/backend_utils.py:103]() and executed.

### Stage 8: EXEC
The core execution phase where the `run` command is triggered.
- **Job ID**: A unique job ID is assigned via `job_lib.add_job` [sky/skylet/job_lib.py:384]().
- **Skylet**: The command is submitted to the remote Skylet agent which manages the job lifecycle.
- **Logs**: Logs are streamed back using `log_lib.process_subprocess_stream` [sky/skylet/log_lib.py:137-156]().

Title: Code Entity Space - EXEC Stage Flow
```mermaid
sequenceDiagram
    participant Client as "sky.execution"
    participant Backend as "CloudVmRayBackend"
    participant Skylet as "sky.skylet.job_lib"
    participant Log as "sky.skylet.log_lib"

    Client->>Backend: "exec(handle, task)"
    Backend->>Skylet: "add_job(job_name, username, ...)"
    Skylet-->>Backend: "job_id"
    Backend->>Log: "run_with_log(cmd, log_path)"
    Log->>Log: "process_subprocess_stream()"
    Log-->>Client: "stream output"
```
Sources: [sky/execution.py:513-533](), [sky/skylet/job_lib.py:384-445](), [sky/skylet/log_lib.py:137-156]()

## Error Handling and State Management

### Failure Recovery
If a stage fails, SkyPilot uses specific exception types to determine if it should failover to another cloud/region:
- `ResourcesUnavailableError`: Triggers the optimizer to find the next best resource [sky/exceptions.py:147-171]().
- `CloudError`: Wraps cloud-specific provider errors for safe serialization [sky/exceptions.py:129-145]().

### Global User State
The `global_user_state` module manages a local database that tracks the status of all clusters.
- **Table**: `cluster_table` [sky/global_user_state.py:91-140]().
- **Fields**: Tracks `status` (INIT, UP, STOPPED), `handle` (pickled backend object), and `autostop` settings [sky/global_user_state.py:96-99]().
- **Event Logging**: Provisioning completion is recorded via `global_user_state.add_cluster_event` [sky/provision/provisioner.py:120-123]().

Sources: [sky/global_user_state.py:91-140](), [sky/exceptions.py:147-171](), [sky/provision/provisioner.py:120-123]()

---

# Page: Backend and Cluster Lifecycle

# Backend and Cluster Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/reference/auto-stop.rst](docs/source/reference/auto-stop.rst)
- [sky/backends/backend.py](sky/backends/backend.py)
- [sky/backends/backend_utils.py](sky/backends/backend_utils.py)
- [sky/backends/cloud_vm_ray_backend.py](sky/backends/cloud_vm_ray_backend.py)
- [sky/backends/docker_utils.py](sky/backends/docker_utils.py)
- [sky/backends/local_docker_backend.py](sky/backends/local_docker_backend.py)
- [sky/cli.py](sky/cli.py)
- [sky/core.py](sky/core.py)
- [sky/execution.py](sky/execution.py)
- [sky/global_user_state.py](sky/global_user_state.py)
- [sky/skylet/attempt_skylet.py](sky/skylet/attempt_skylet.py)
- [sky/skylet/autostop_lib.py](sky/skylet/autostop_lib.py)
- [sky/skylet/events.py](sky/skylet/events.py)
- [sky/skylet/runtime_utils.py](sky/skylet/runtime_utils.py)
- [sky/skylet/skylet.py](sky/skylet/skylet.py)
- [sky/utils/cli_utils/status_utils.py](sky/utils/cli_utils/status_utils.py)
- [tests/test_smoke.py](tests/test_smoke.py)
- [tests/unit_tests/test_sky/skylet/test_attempt_skylet.py](tests/unit_tests/test_sky/skylet/test_attempt_skylet.py)

</details>



## Purpose and Scope

This document covers the `CloudVmRayBackend` implementation, which is SkyPilot's primary backend for managing clusters on cloud virtual machines. It explains:

- The backend architecture and its role in cluster management.
- `ResourceHandle` classes that represent cluster state.
- Cluster lifecycle operations (provision, start, stop, teardown).
- Integration with `global_user_state` for cluster tracking and state persistence.
- Key backend methods and their responsibilities.

For information about the task execution stages that utilize the backend, see [3.1 Task Execution Pipeline](). For details about remote execution and logging on provisioned clusters, see [3.3 Remote Execution and Logging](). For provisioning internals and failover logic, see [3.4 Provisioning and Failover]().

## Backend Architecture

The `CloudVmRayBackend` class serves as the core orchestrator for cluster lifecycle operations. It implements the `Backend` interface defined in [sky/backends/backend.py:30-31]() and delegates to cloud-specific provisioners while maintaining cluster state in a local database.

```mermaid
graph TB
    subgraph "Backend_Interface"
        Backend["Backend<br/>(sky/backends/backend.py)"]
    end
    
    subgraph "CloudVmRayBackend_Implementation"
        CVMRB["CloudVmRayBackend<br/>(sky/backends/cloud_vm_ray_backend.py)"]
        RegisterInfo["register_info()<br/>Store DAG and features"]
        Provision["provision()<br/>Create/reuse cluster"]
        SyncWorkdir["sync_workdir()<br/>Upload workdir"]
        SyncFileMounts["sync_file_mounts()<br/>Upload files/storage"]
        Setup["setup()<br/>Run setup commands"]
        Execute["execute()<br/>Submit jobs"]
        Teardown["teardown()<br/>Terminate cluster"]
        Post["post_execute()<br/>Cleanup after execution"]
    end
    
    subgraph "State_Management"
        GUS["global_user_state<br/>(sky/global_user_state.py)"]
        ClusterTable["cluster_table<br/>SQLite clusters table"]
        ResourceHandle["CloudVmRayResourceHandle<br/>Cluster reference"]
    end
    
    subgraph "Provisioning"
        RVP["RetryingVmProvisioner<br/>(sky/backends/cloud_vm_ray_backend.py)"]
        Provisioner["provisioner module<br/>(sky/provision/provisioner.py)"]
        Templates["Ray YAML templates<br/>(sky/templates/)"]
    end
    
    Backend --> CVMRB
    
    CVMRB --> RegisterInfo
    CVMRB --> Provision
    CVMRB --> SyncWorkdir
    CVMRB --> SyncFileMounts
    CVMRB --> Setup
    CVMRB --> Execute
    CVMRB --> Teardown
    CVMRB --> Post
    
    Provision --> RVP
    RVP --> Provisioner
    Provisioner --> Templates
    
    Provision --> ResourceHandle
    ResourceHandle --> ClusterTable
    ClusterTable --> GUS
```

**Diagram: CloudVmRayBackend Architecture and Key Methods**

Sources: [sky/backends/cloud_vm_ray_backend.py:1218-1250](), [sky/backends/cloud_vm_ray_backend.py:1515-1600](), [sky/global_user_state.py:91-140](), [sky/backends/backend.py:30-31]()

### Backend Registration

Before provisioning, the backend is registered with task information via `register_info()`. This method stores the DAG, optimization target, and required cloud features [sky/backends/cloud_vm_ray_backend.py:1218-1250]().

| Parameter | Type | Purpose |
|-----------|------|---------|
| `dag` | `dag.Dag` | Tasks to execute |
| `optimize_target` | `OptimizeTarget` | Cost or time optimization [sky/utils/common.py]() |
| `requested_features` | `Set[CloudImplementationFeatures]` | Required capabilities (e.g., STOP) |
| `is_managed` | `bool` | Flag for managed jobs controller |

Sources: [sky/backends/cloud_vm_ray_backend.py:1218-1250]()

## ResourceHandle Classes

`ResourceHandle` objects represent the handle to a cluster. They are pickled and stored in the `global_user_state` database [sky/global_user_state.py:13-13](), [sky/global_user_state.py:96-96]().

```mermaid
graph TB
    subgraph "ResourceHandle_Hierarchy"
        BaseHandle["ResourceHandle<br/>(sky/backends/backend.py)"]
        CloudVmHandle["CloudVmRayResourceHandle<br/>(sky/backends/cloud_vm_ray_backend.py)"]
    end
    
    subgraph "CloudVmRayResourceHandle_Fields"
        ClusterName["cluster_name: str"]
        ClusterNameOnCloud["cluster_name_on_cloud: str"]
        ClusterYaml["cluster_yaml: str<br/>Path to generated Ray config"]
        LaunchedResources["launched_resources: Resources"]
        LaunchedNodes["launched_nodes: int"]
        HeadIP["head_ip: Optional[str]"]
        StableSSHPorts["stable_ssh_ports: List[int]"]
    end
    
    subgraph "Persistence"
        PickledHandle["Pickled Handle<br/>(pickle.dumps)"]
        ClusterTableHandle["clusters.handle<br/>(LargeBinary column) (sky/global_user_state.py:96)"]
    end
    
    BaseHandle --> CloudVmHandle
    
    CloudVmHandle --> ClusterName
    CloudVmHandle --> ClusterNameOnCloud
    CloudVmHandle --> ClusterYaml
    CloudVmHandle --> LaunchedResources
    CloudVmHandle --> HeadIP
    
    CloudVmHandle --> PickledHandle
    PickledHandle --> ClusterTableHandle
```

**Diagram: ResourceHandle Class Structure and Persistence**

Sources: [sky/backends/cloud_vm_ray_backend.py:206-258](), [sky/global_user_state.py:96-96](), [sky/backends/backend.py:24-27]()

### CloudVmRayResourceHandle Structure

The `CloudVmRayResourceHandle` contains metadata required to interact with a cluster:

| Field | Type | Purpose |
|-------|------|---------|
| `cluster_name` | `str` | User-visible cluster name |
| `cluster_name_on_cloud` | `str` | Name used in cloud provider (e.g., AWS tag) |
| `cluster_yaml` | `str` | Local path to the Ray cluster YAML |
| `launched_resources` | `Resources` | The actual `Resources` object used for provisioning |
| `head_ip` | `str` | IP address of the head node |
| `stable_ssh_ports` | `List[int]` | Ports for SSH access (important for multi-node) |

Sources: [sky/backends/cloud_vm_ray_backend.py:206-258]()

## Cluster Lifecycle Operations

### Provision Operation

The `provision()` method is the primary entry point for creating or reusing a cluster [sky/backends/cloud_vm_ray_backend.py:1515-1600]().

```mermaid
flowchart TD
    Start["provision(task, config) (sky/backends/cloud_vm_ray_backend.py:1515)"]
    
    CheckExist{"Cluster exists<br/>in global_user_state?"}
    GetHandle["get_handle_from_cluster_name() (sky/global_user_state.py:643)"]
    
    Lock["Acquire Cluster Lock<br/>(backend_utils.LockOnCluster) (sky/backends/backend_utils.py:183)"]
    
    Refresh["Refresh Status<br/>(refresh_cluster_status_handle) (sky/backends/backend_utils.py:1738)"]
    
    ProvisionLoop["RetryingVmProvisioner.provision() (sky/backends/cloud_vm_ray_backend.py:821)"]
    
    WriteConfig["write_cluster_config()<br/>Generate Ray YAML (sky/backends/backend_utils.py:657)"]
    
    RayUp["Execute ray up<br/>(via subprocess)"]
    
    UpdateGUS["add_or_update_cluster()<br/>Update DB status (sky/global_user_state.py:643)"]
    
    Start --> CheckExist
    CheckExist -->|Yes| GetHandle
    CheckExist -->|No| ProvisionLoop
    
    GetHandle --> Lock
    Lock --> Refresh
    Refresh --> ProvisionLoop
    
    ProvisionLoop --> WriteConfig
    WriteConfig --> RayUp
    RayUp --> UpdateGUS
```

**Diagram: Provision Operation Flow**

The provision operation involves:
1. **Locking**: Acquiring a file lock at `~/.sky/locks/.{cluster_name}.lock` to prevent concurrent modifications [sky/backends/backend_utils.py:141-141]().
2. **Status Refresh**: Checking if the cluster is already `UP` or `STOPPED` using `refresh_cluster_status_handle()` [sky/backends/backend_utils.py:1738-1738]().
3. **Ray YAML Generation**: Creating a cloud-specific Ray configuration using Jinja2 templates [sky/backends/backend_utils.py:657-657]().
4. **State Update**: Persisting the cluster handle and status to the `clusters` table in `global_user_state` [sky/global_user_state.py:643-643]().

Sources: [sky/backends/cloud_vm_ray_backend.py:1515-1600](), [sky/backends/backend_utils.py:657-900](), [sky/backends/backend_utils.py:141-141]()

### Start and Stop Operations

SkyPilot supports starting stopped clusters and stopping running clusters to save costs while persisting disk state.

*   **Stop**: Calls `cloud.stop_instance()` for the specific cloud provider [sky/backends/cloud_vm_ray_backend.py:2774-2820](). The status is updated to `STOPPED` in the database via `global_user_state.set_cluster_status()` [sky/global_user_state.py:968-968]().
*   **Start**: Calls `cloud.start_instance()`. After the VM is running, SkyPilot performs a `ray up --restart-only` to restart the Skylet and Ray runtime [sky/backends/cloud_vm_ray_backend.py:2604-2650]().

Sources: [sky/backends/cloud_vm_ray_backend.py:2604-2820](), [sky/global_user_state.py:968-968]()

### Teardown Operation

The `teardown()` method terminates the cloud instances and removes the cluster from local state [sky/backends/cloud_vm_ray_backend.py:3095-3150]().

1.  **Termination**: Calls `cloud.terminate_instance()`.
2.  **Verification**: Polls the cloud provider until the instances are confirmed terminated, up to `_TEARDOWN_WAIT_MAX_ATTEMPTS` [sky/backends/cloud_vm_ray_backend.py:159-159]().
3.  **Purge**: If `purge=True` is specified, the cluster is removed from the database even if the cloud termination fails [sky/backends/cloud_vm_ray_backend.py:3095-3150]().

Sources: [sky/backends/cloud_vm_ray_backend.py:3095-3150](), [sky/global_user_state.py:1018-1018]()

## Global User State Management

`global_user_state` is a SQLite-backed database located at `~/.sky/state.db` that tracks all clusters, jobs, and storage [sky/global_user_state.py:1-8]().

### Cluster Table Schema

The `cluster_table` stores the following key columns [sky/global_user_state.py:91-140]():

| Column | Type | Description |
|--------|------|-------------|
| `name` | `Text` | Unique cluster name (Primary Key) |
| `handle` | `LargeBinary` | Pickled `CloudVmRayResourceHandle` |
| `status` | `Text` | `ClusterStatus` (INIT, UP, STOPPED) |
| `autostop` | `Integer` | Idle minutes before autostop (-1 if disabled) |
| `to_down` | `Integer` | Boolean flag (1 if autostop should terminate) |
| `metadata` | `Text` | JSON metadata (cloud, region, zone, etc.) |

Sources: [sky/global_user_state.py:91-140]()

### Status Transitions

The `set_cluster_status()` function manages transitions in the database [sky/global_user_state.py:968-1010]().

| Current Status | Action | New Status |
|----------------|--------|------------|
| (None) | Launch | `INIT` |
| `INIT` | Setup Success | `UP` |
| `UP` | `sky stop` | `STOPPED` |
| `STOPPED` | `sky start` | `UP` |
| `UP` | `sky down` | (Deleted) |

Sources: [sky/global_user_state.py:968-1010](), [sky/utils/status_lib.py:22-54]()

## Autostop Configuration

Autostop allows clusters to automatically stop or terminate after a period of inactivity [sky/skylet/autostop_lib.py:60-70]().

1.  **Setting Timer**: The `set_autostop()` method sends a request to the `autostop_lib` running on the remote cluster's Skylet [sky/backends/cloud_vm_ray_backend.py:2375-2450]().
2.  **Inactivity Detection**: The Skylet monitors activity. If no jobs are in `RUNNING` or `PENDING` state for the configured duration, it triggers the stop/down command [sky/skylet/autostop_lib.py:181-200]().
3.  **Persistence**: The autostop setting is mirrored in the `global_user_state` `clusters` table for visibility in `sky status` [sky/global_user_state.py:99-100]().

Sources: [sky/backends/cloud_vm_ray_backend.py:2375-2450](), [sky/skylet/autostop_lib.py:181-200](), [sky/global_user_state.py:99-100]()

## RetryingVmProvisioner and Failover

The `RetryingVmProvisioner` handles the complexity of cloud failover [sky/backends/cloud_vm_ray_backend.py:821-1200]().

1.  **Region/Zone Iteration**: It iterates through feasible regions and zones provided by the optimizer.
2.  **Provisioning with Retries**: It calls `_provision_with_retries()` which executes the actual cloud-specific provisioner [sky/backends/cloud_vm_ray_backend.py:821-821]().
3.  **Error Handling**: If a `ProvisionerError` occurs (e.g., Out of Capacity), it updates the `blocked_resources` and moves to the next candidate region/zone [sky/backends/cloud_vm_ray_backend.py:348-348]().

Sources: [sky/backends/cloud_vm_ray_backend.py:821-1200](), [sky/backends/cloud_vm_ray_backend.py:348-726]()

---

# Page: Remote Execution and Logging

# Remote Execution and Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/reference/auto-stop.rst](docs/source/reference/auto-stop.rst)
- [sky/backends/task_codegen.py](sky/backends/task_codegen.py)
- [sky/schemas/generated/managed_jobsv1_pb2.py](sky/schemas/generated/managed_jobsv1_pb2.py)
- [sky/schemas/generated/managed_jobsv1_pb2.pyi](sky/schemas/generated/managed_jobsv1_pb2.pyi)
- [sky/schemas/proto/managed_jobsv1.proto](sky/schemas/proto/managed_jobsv1.proto)
- [sky/skylet/attempt_skylet.py](sky/skylet/attempt_skylet.py)
- [sky/skylet/autostop_lib.py](sky/skylet/autostop_lib.py)
- [sky/skylet/events.py](sky/skylet/events.py)
- [sky/skylet/executor/slurm.py](sky/skylet/executor/slurm.py)
- [sky/skylet/job_lib.py](sky/skylet/job_lib.py)
- [sky/skylet/log_lib.py](sky/skylet/log_lib.py)
- [sky/skylet/log_lib.pyi](sky/skylet/log_lib.pyi)
- [sky/skylet/runtime_utils.py](sky/skylet/runtime_utils.py)
- [sky/skylet/services.py](sky/skylet/services.py)
- [sky/skylet/skylet.py](sky/skylet/skylet.py)
- [sky/skylet/subprocess_daemon.py](sky/skylet/subprocess_daemon.py)
- [sky/utils/subprocess_utils.py](sky/utils/subprocess_utils.py)
- [tests/smoke_tests/test_api_server.py](tests/smoke_tests/test_api_server.py)
- [tests/unit_tests/test_sky/backends/test_task_codegen.py](tests/unit_tests/test_sky/backends/test_task_codegen.py)
- [tests/unit_tests/test_sky/backends/testdata/ray_codegen/multi_node_2nodes.py](tests/unit_tests/test_sky/backends/testdata/ray_codegen/multi_node_2nodes.py)
- [tests/unit_tests/test_sky/backends/testdata/ray_codegen/single_node_with_gpu.py](tests/unit_tests/test_sky/backends/testdata/ray_codegen/single_node_with_gpu.py)
- [tests/unit_tests/test_sky/backends/testdata/slurm_codegen/slurm_codegen_with_container.py](tests/unit_tests/test_sky/backends/testdata/slurm_codegen/slurm_codegen_with_container.py)
- [tests/unit_tests/test_sky/backends/testdata/slurm_codegen/slurm_single_node_with_gpu.py](tests/unit_tests/test_sky/backends/testdata/slurm_codegen/slurm_single_node_with_gpu.py)
- [tests/unit_tests/test_sky/skylet/test_attempt_skylet.py](tests/unit_tests/test_sky/skylet/test_attempt_skylet.py)
- [tests/unit_tests/test_sky/skylet/test_log_lib.py](tests/unit_tests/test_sky/skylet/test_log_lib.py)

</details>



## Purpose and Scope

This document covers how SkyPilot executes tasks on remote clusters and streams logs back to the client. It explains the **Skylet agent architecture**, job submission mechanisms via **gRPC**, job status management in remote databases, and log streaming infrastructure. The focus is on the remote execution layer after a cluster has been provisioned and setup has completed.

For information about the overall task execution pipeline including provisioning and setup stages, see [Task Execution Pipeline](3.1). For backend cluster lifecycle management, see [Backend and Cluster Lifecycle](3.2).

---

## System Overview

When a task is executed on a SkyPilot cluster, the backend transfers code and configuration files to the cluster, then submits the job to the **Skylet agent** running on the head node. The Skylet agent manages job queues, executes jobs as subprocesses, tracks their status in a SQLite database, and writes logs to files. The backend can then stream these logs back to the client in real-time.

### Execution Data Flow

The following diagram illustrates the relationship between the client-side backend and the remote cluster components.

```mermaid
graph TB
    Backend["CloudVmRayBackend"]
    
    subgraph "Remote Cluster (Head Node)"
        Skylet["Skylet gRPC Server (skylet.py)"]
        JobDB["jobs.db (SQLite)"]
        JobScheduler["JobSchedulerEvent (events.py)"]
        JobProcess["Job Process (bash)"]
        LogFiles["Log Files<br/>~/.sky/logs/"]
    end
    
    Backend -->|"SubmitJob(gRPC)"| Skylet
    Backend -->|"GetJobStatus(gRPC)"| Skylet
    Backend -->|"tail_logs_iter()"| LogFiles
    
    Skylet --> JobDB
    Skylet --> JobScheduler
    JobScheduler -->|"schedule_step()"| JobProcess
    JobProcess -->|"write logs via log_lib"| LogFiles
    JobDB -->|"track status"| Skylet
```

**Sources:** [sky/skylet/skylet.py:1-46](), [sky/skylet/job_lib.py:1-40](), [sky/skylet/log_lib.py:1-40](), [sky/skylet/events.py:71-77]()

---

## Skylet Agent Architecture

The **Skylet** is a daemon that runs on each cluster's head node [sky/skylet/skylet.py:1](). It provides gRPC services for job management, autostop configuration, and status monitoring.

### Core Components

| Component | File | Purpose |
|-----------|------|---------|
| `skylet.py` | [sky/skylet/skylet.py:126-151]() | Entry point, initializes gRPC server and event loop |
| `services.py` | [sky/skylet/services.py:1-28]() | gRPC service implementations (Jobs, Autostop, Serve) |
| `job_lib.py` | [sky/skylet/job_lib.py:1-40]() | Job database, status enum, and process tracking |
| `log_lib.py` | [sky/skylet/log_lib.py:1-32]() | Log collection and streaming utilities |
| `autostop_lib.py` | [sky/skylet/autostop_lib.py:1-30]() | Autostop configuration and idle-timer management |
| `events.py` | [sky/skylet/events.py:31-46]() | Periodic background tasks (scheduling, usage reporting) |

### Skylet Initialization

The Skylet starts a gRPC server on port `constants.SKYLET_GRPC_PORT` (default 55001) [sky/skylet/skylet.py:49-77](). It runs an event loop that triggers periodic checks for autostop, job scheduling, and usage heartbeats [sky/skylet/skylet.py:80-90]().

**Sources:** [sky/skylet/skylet.py:49-90](), [sky/skylet/constants.py:1-30](), [sky/skylet/runtime_utils.py:148-150]()

---

## Job Submission via gRPC

Jobs are submitted to the Skylet agent using gRPC protocol buffers defined in `jobsv1.proto`.

```mermaid
sequenceDiagram
    participant Backend as CloudVmRayBackend
    participant Skylet as JobsServiceImpl (services.py)
    participant JobDB as job_lib.py (SQLite)
    participant Scheduler as JobSchedulerEvent (events.py)
    
    Backend->>Skylet: SubmitJob(job_name, username, resources)
    Skylet->>JobDB: add_job() -> INIT
    Skylet-->>Backend: Return job_id
    
    Backend->>Skylet: QueueJob(job_id, run_cmd)
    Skylet->>JobDB: set_pending() -> PENDING
    
    loop Every 300s
        Scheduler->>JobDB: schedule_step()
        JobDB->>JobDB: Query PENDING jobs
        JobDB->>JobDB: spawn subprocess -> RUNNING
    end
```

### Job Management Services

The `JobsServiceImpl` class in `services.py` handles the remote side of gRPC calls:

- **`SubmitJob`**: Reserves a job ID and creates a record in the `jobs` table [sky/skylet/job_lib.py:94-107]().
- **`GetJobStatus`**: Returns the current status of specific jobs by querying the database.
- **`TerminateJobs`**: Kills the process tree associated with job IDs [sky/skylet/job_lib.py:118-129]().

**Sources:** [sky/skylet/services.py:164-180](), [sky/skylet/job_lib.py:156-166](), [sky/skylet/events.py:71-77]()

---

## Job Database and Scheduling

### Job Database Schema

Jobs are tracked in a SQLite database (`~/.sky/jobs.db`) initialized via `create_table` [sky/skylet/job_lib.py:72-130]().

**`jobs` table** - Main job records [sky/skylet/job_lib.py:95-107]():

| Column | Type | Description |
|--------|------|-------------|
| `job_id` | INTEGER PRIMARY KEY | Auto-incrementing job ID |
| `status` | TEXT | Current status (INIT, PENDING, RUNNING, etc.) |
| `pid` | INTEGER | Process ID of the driver bash script [sky/skylet/job_lib.py:105]() |
| `log_dir` | TEXT | Path to the directory containing task logs |
| `exit_codes` | TEXT | JSON string of return codes for task components |

### Job Status Lifecycle

Jobs transition through the `JobStatus` enum [sky/skylet/job_lib.py:156-200]():

- `INIT`: Job record created, not yet ready for scheduling [sky/skylet/job_lib.py:165]().
- `PENDING`: Job is in the queue waiting for resources [sky/skylet/job_lib.py:170]().
- `RUNNING`: The subprocess is active on the cluster [sky/skylet/job_lib.py:181]().
- `SUCCEEDED`: Process exited with code 0 [sky/skylet/job_lib.py:191]().
- `FAILED`: Process exited with non-zero code [sky/skylet/job_lib.py:194]().
- `FAILED_DRIVER`: The SkyPilot driver process itself crashed [sky/skylet/job_lib.py:187]().

**Sources:** [sky/skylet/job_lib.py:72-130](), [sky/skylet/job_lib.py:156-200]()

---

## Log Collection and Streaming

### Remote Log Writing: `run_with_log()`

The `run_with_log()` function in `log_lib.py` is the primary utility for executing commands while capturing output [sky/skylet/log_lib.py:158-176]().

```mermaid
graph LR
    Subprocess["subprocess.Popen"]
    IO["_handle_io_stream()"]
    LogFile["log_path (Disk)"]
    Stdout["sys.stdout (Stream)"]
    
    Subprocess -->|"pipe"| IO
    IO -->|"fout.write()"| LogFile
    IO -->|"print() if stream_logs"| Stdout
```

- **`_handle_io_stream`**: Uses `io.TextIOWrapper` to read process output and writes to both a log file and optionally `sys.stdout` [sky/skylet/log_lib.py:81-134]().
- **Streaming Logic**: If `stream_logs` is True, it prints lines as they arrive [sky/skylet/log_lib.py:122-127]().
- **Filtering**: Supports `skip_lines` and `start_streaming_at` to hide boilerplate [sky/skylet/log_lib.py:110-114]().

### Log Streaming Architecture

SkyPilot uses a chunked streaming approach for efficiency. `DEFAULT_LOG_CHUNK_SIZE` is set to 16KiB [sky/skylet/log_lib.py:46](). The `JobsServiceImpl.StreamLogs` gRPC method (if implemented) or backend-level file tailing allows the client to see remote logs in real-time.

**Sources:** [sky/skylet/log_lib.py:41-47](), [sky/skylet/log_lib.py:81-134](), [sky/skylet/log_lib.py:158-176]()

---

## Process Management and Cleanup

### Subprocess Daemon

To prevent orphaned processes when a job is cancelled or a parent process dies, SkyPilot uses `subprocess_daemon.py` [sky/skylet/subprocess_daemon.py:1-4]().

- **Daemonization**: Uses double-forking to detach from the Ray/Skylet parent [sky/skylet/subprocess_daemon.py:18-45]().
- **Monitoring**: It monitors a `parent-pid` and a `proc-pid`. If the parent dies, it kills the process tree of the target [sky/skylet/subprocess_daemon.py:163-175]().
- **Termination**: It first sends `SIGTERM`, waits 30 seconds, then sends `SIGKILL` [sky/skylet/subprocess_daemon.py:93-108]().

### Process Tree Killing

The `subprocess_utils.py` module provides `kill_children_processes`, which uses `psutil` to recursively find and terminate all descendants of a process [sky/utils/subprocess_utils.py:41-65](). It includes a fallback for Linux `/proc` walking if `psutil` hits access denials [sky/utils/subprocess_utils.py:84-146]().

**Sources:** [sky/skylet/subprocess_daemon.py:18-45](), [sky/skylet/subprocess_daemon.py:93-108](), [sky/utils/subprocess_utils.py:41-146]()

---

## Autostop and Lifecycle Hooks

The Skylet manages cluster idleness through `autostop_lib.py` and the `StopEvent` in `events.py`.

- **Idleness Check**: `StopEvent` checks the job database and active SSH sessions [sky/skylet/events.py:32]().
- **`AutostopConfig`**: Stores idle timeout, the `wait_for` mode (JOBS, JOBS_AND_SSH, or NONE), and whether to `down` (terminate) or `stop` [sky/skylet/autostop_lib.py:137-160]().
- **Preemption Hooks**: If the Skylet receives `SIGTERM` (common in Kubernetes preemption), it executes preemption hooks before exiting [sky/skylet/skylet.py:92-108]().

**Sources:** [sky/skylet/autostop_lib.py:60-134](), [sky/skylet/autostop_lib.py:137-160](), [sky/skylet/skylet.py:92-108](), [sky/skylet/events.py:31-46]()

---

# Page: Provisioning and Failover

# Provisioning and Failover

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sky/__init__.py](sky/__init__.py)
- [sky/adaptors/yotta.py](sky/adaptors/yotta.py)
- [sky/batch/io_formats.py](sky/batch/io_formats.py)
- [sky/catalog/__init__.py](sky/catalog/__init__.py)
- [sky/catalog/aws_catalog.py](sky/catalog/aws_catalog.py)
- [sky/catalog/common.py](sky/catalog/common.py)
- [sky/catalog/slurm_catalog.py](sky/catalog/slurm_catalog.py)
- [sky/catalog/yotta_catalog.py](sky/catalog/yotta_catalog.py)
- [sky/clouds/__init__.py](sky/clouds/__init__.py)
- [sky/clouds/yotta.py](sky/clouds/yotta.py)
- [sky/provision/__init__.py](sky/provision/__init__.py)
- [sky/provision/aws/__init__.py](sky/provision/aws/__init__.py)
- [sky/provision/aws/config.py](sky/provision/aws/config.py)
- [sky/provision/aws/instance.py](sky/provision/aws/instance.py)
- [sky/provision/azure/config.py](sky/provision/azure/config.py)
- [sky/provision/common.py](sky/provision/common.py)
- [sky/provision/instance_setup.py](sky/provision/instance_setup.py)
- [sky/provision/provisioner.py](sky/provision/provisioner.py)
- [sky/provision/yotta/__init__.py](sky/provision/yotta/__init__.py)
- [sky/provision/yotta/config.py](sky/provision/yotta/config.py)
- [sky/ssh_node_pools/deploy/deploy.py](sky/ssh_node_pools/deploy/deploy.py)
- [sky/usage/usage_lib.py](sky/usage/usage_lib.py)
- [sky/utils/cluster_utils.py](sky/utils/cluster_utils.py)
- [sky/utils/common_utils.py](sky/utils/common_utils.py)
- [sky/utils/controller_utils.py](sky/utils/controller_utils.py)
- [tests/unit_tests/slurm/test_gpu_name_resolution.py](tests/unit_tests/slurm/test_gpu_name_resolution.py)
- [tests/unit_tests/test_aws.py](tests/unit_tests/test_aws.py)
- [tests/unit_tests/test_catalog.py](tests/unit_tests/test_catalog.py)
- [tests/unit_tests/test_controller_utils.py](tests/unit_tests/test_controller_utils.py)
- [tests/unit_tests/test_sky/utils/test_cluster_utils.py](tests/unit_tests/test_sky/utils/test_cluster_utils.py)
- [tests/unit_tests/test_sky/utils/test_common_utils.py](tests/unit_tests/test_sky/utils/test_common_utils.py)
- [tests/unit_tests/test_ssh_node_pools_deploy.py](tests/unit_tests/test_ssh_node_pools_deploy.py)

</details>



## Purpose and Scope

This document describes SkyPilot's provisioning and failover system, which handles the automatic retry logic when launching clusters across clouds, regions, and zones. The system ensures that if provisioning fails in one location (e.g., due to capacity constraints or quota limits), SkyPilot automatically attempts alternative locations without user intervention.

This page covers:
- The `RetryingVmProvisioner` class and its retry orchestration.
- Error handling via `FailoverCloudErrorHandler` (V1 and V2).
- Zone, region, and cloud-level failover mechanisms.
- Blocked resources tracking to prevent retry loops.
- `retry_until_up` behavior for persistent provisioning attempts.

For information about the overall task execution pipeline, see [Task Execution Pipeline](3.1). For cluster lifecycle management after provisioning succeeds, see [Backend and Cluster Lifecycle](3.2).

Sources: [sky/backends/cloud_vm_ray_backend.py:729-1841](), [sky/backends/cloud_vm_ray_backend.py:335-727]()

## System Architecture

```mermaid
graph TB
    subgraph "CloudVmRayBackend"
        ProvisionMethod["_provision()<br/>[cloud_vm_ray_backend.py:2421-2770]"]
    end
    
    subgraph "RetryingVmProvisioner"
        Provisioner["RetryingVmProvisioner<br/>[cloud_vm_ray_backend.py:729]"]
        ToProvisionConfig["ToProvisionConfig<br/>[cloud_vm_ray_backend.py:732-752]"]
        ProvisionLoop["provision_with_retries()<br/>[cloud_vm_ray_backend.py:1079-1841]"]
        YieldZones["_yield_zones()<br/>[cloud_vm_ray_backend.py:777-929]"]
    end
    
    subgraph "Error Handling"
        ErrorHandlerV1["FailoverCloudErrorHandlerV1<br/>[cloud_vm_ray_backend.py:335]"]
        ErrorHandlerV2["FailoverCloudErrorHandlerV2<br/>[cloud_vm_ray_backend.py:462]"]
        BlockedResources["Set[Resources]<br/>_blocked_resources"]
    end
    
    subgraph "Cloud Abstraction"
        CloudInterface["Cloud.zones_provision_loop()<br/>[clouds/cloud.py]"]
        ProvisionLib["provisioner.bulk_provision()<br/>[provision/provisioner.py:128]"]
    end
    
    subgraph "Retry Logic"
        RetryUntilUp["retry_until_up flag"]
        ProgressTimeout["_NODES_LAUNCHING_PROGRESS_TIMEOUT<br/>[cloud_vm_ray_backend.py:132-143]"]
    end
    
    ProvisionMethod --> Provisioner
    Provisioner --> ToProvisionConfig
    Provisioner --> ProvisionLoop
    ProvisionLoop --> YieldZones
    YieldZones --> CloudInterface
    ProvisionLoop --> ProvisionLib
    
    ProvisionLib -->|on error| ErrorHandlerV1
    ProvisionLib -->|on error| ErrorHandlerV2
    ErrorHandlerV1 --> BlockedResources
    ErrorHandlerV2 --> BlockedResources
    
    BlockedResources --> YieldZones
    RetryUntilUp --> ProvisionLoop
    ProgressTimeout --> ProvisionLoop
```

**Architecture Overview**: The provisioning and failover system is orchestrated by `RetryingVmProvisioner`, which coordinates multiple layers of retry loops (zone → region → cloud). When provisioning fails, cloud-specific error handlers parse the failure and update a blocked resources set, ensuring the next retry attempt uses different infrastructure.

Sources: [sky/backends/cloud_vm_ray_backend.py:729-1841](), [sky/backends/cloud_vm_ray_backend.py:2421-2770](), [sky/provision/provisioner.py:128-171](), [sky/clouds/cloud.py:316-336]()

## RetryingVmProvisioner

The `RetryingVmProvisioner` class is the core component responsible for orchestrating provisioning attempts with automatic failover.

### Key Components

| Component | Type | Purpose |
|-----------|------|---------|
| `ToProvisionConfig` | Nested dataclass | Encapsulates all parameters needed for provisioning a cluster |
| `provision_with_retries()` | Method | Main retry loop that attempts provisioning across zones/regions/clouds |
| `_yield_zones()` | Method | Generates zones to try within a region, respecting blocked resources |
| `_blocked_resources` | `Set[Resources]` | Tracks resources that have failed and should not be retried |

### ToProvisionConfig Structure

```mermaid
classDiagram
    class ToProvisionConfig {
        +str cluster_name
        +Resources resources
        +int num_nodes
        +Optional~ClusterStatus~ prev_cluster_status
        +Optional~CloudVmRayResourceHandle~ prev_handle
        +bool prev_cluster_ever_up
        +Optional~str~ prev_config_hash
    }
    
    class RetryingVmProvisioner {
        +Set~Resources~ _blocked_resources
        +str log_dir
        +Dag _dag
        +OptimizeTarget _optimize_target
        +Set~CloudImplementationFeatures~ _requested_features
        +Path _local_wheel_path
        +str _wheel_hash
        +Optional~bool~ _is_launched_by_jobs_controller
        +provision_with_retries() ResourceHandle
        +_yield_zones() Iterator~List~Zone~~
    }
    
    RetryingVmProvisioner ..> ToProvisionConfig : uses
```

**ToProvisionConfig**: This configuration object holds all context needed for provisioning. Key fields include `prev_cluster_status` and `prev_handle` which enable re-provisioning existing clusters in the same zone [sky/backends/cloud_vm_ray_backend.py:732-752](), and `prev_cluster_ever_up` which affects failover behavior [sky/backends/cloud_vm_ray_backend.py:746]().

Sources: [sky/backends/cloud_vm_ray_backend.py:732-752](), [sky/backends/cloud_vm_ray_backend.py:754-775]()

### Provisioning Retry Loop

```mermaid
sequenceDiagram
    participant Backend as CloudVmRayBackend
    participant Provisioner as RetryingVmProvisioner
    participant YieldZones as _yield_zones()
    participant Cloud as Cloud.zones_provision_loop()
    participant ProvisionLib as provisioner.bulk_provision()
    participant ErrorHandler as FailoverCloudErrorHandler
    
    Backend->>Provisioner: provision_with_retries(to_provision)
    
    loop For each launchable resource
        Provisioner->>Provisioner: Check if blocked
        alt Not blocked
            loop For each region
                Provisioner->>YieldZones: Get zones for region
                YieldZones->>Cloud: zones_provision_loop()
                Cloud-->>YieldZones: Yield zones list
                
                loop For each zone set
                    YieldZones-->>Provisioner: zones
                    Provisioner->>ProvisionLib: bulk_provision(cloud, region, zones)
                    
                    alt Success
                        ProvisionLib-->>Provisioner: ProvisionRecord
                        Provisioner-->>Backend: ResourceHandle
                    else Failure
                        ProvisionLib-->>ErrorHandler: exception
                        ErrorHandler->>ErrorHandler: update_blocklist_on_error()
                        ErrorHandler->>Provisioner: Update _blocked_resources
                        Note over Provisioner: Continue to next zone
                    end
                end
            end
        end
    end
    
    alt All attempts failed
        Provisioner-->>Backend: Raise ResourcesUnavailableError
    end
```

**Provisioning Sequence**: The provisioner iterates through all launchable resources from the optimizer, attempting each region's zones in order [sky/backends/cloud_vm_ray_backend.py:1079-1841](). Failures update the blocked resources set, causing subsequent iterations to skip those configurations [sky/backends/cloud_vm_ray_backend.py:1346-1485](). The actual VM creation is handled by `sky.provision.provisioner.bulk_provision` [sky/provision/provisioner.py:128-171]().

Sources: [sky/backends/cloud_vm_ray_backend.py:1079-1841](), [sky/backends/cloud_vm_ray_backend.py:777-929](), [sky/provision/provisioner.py:128-171]()

## Error Handling and Blocked Resources

SkyPilot uses error handlers to parse cloud-specific failures and determine which resources to block from future retry attempts.

### FailoverCloudErrorHandler Versions

| Version | Approach | Implementation |
|---------|----------|----------------|
| V1 (Legacy) | Parses stdout/stderr text | `FailoverCloudErrorHandlerV1` [sky/backends/cloud_vm_ray_backend.py:335-460]() |
| V2 (Standard) | Parses structured exceptions | `FailoverCloudErrorHandlerV2` [sky/backends/cloud_vm_ray_backend.py:462-727]() |

### Error Handler Flow

```mermaid
graph TB
    ProvisionFailure["Provisioning Failure"]
    
    subgraph "Error Analysis"
        V1Handler["FailoverCloudErrorHandlerV1<br/>_handle_errors()"]
        V2Handler["FailoverCloudErrorHandlerV2<br/>update_blocklist_on_error()"]
        
        CloudSpecific["Cloud-Specific Handlers<br/>_gcp_handler()<br/>_aws_handler()<br/>_azure_handler()"]
    end
    
    subgraph "Blocking Strategies"
        BlockZone["Block Zone<br/>resources.copy(zone=zone_name)"]
        BlockRegion["Block Region<br/>resources.copy(region=region_name, zone=None)"]
        BlockCloud["Block Cloud<br/>resources.copy(region=None, zone=None)"]
    end
    
    BlockedSet["_blocked_resources<br/>Set[Resources]"]
    
    ProvisionFailure --> V1Handler
    ProvisionFailure --> V2Handler
    
    V2Handler --> CloudSpecific
    
    CloudSpecific --> BlockZone
    CloudSpecific --> BlockRegion
    CloudSpecific --> BlockCloud
    
    V1Handler --> BlockZone
    
    BlockZone --> BlockedSet
    BlockRegion --> BlockedSet
    BlockCloud --> BlockedSet
    
    BlockedSet --> |"Next retry skips blocked"| NextAttempt["Next Provision Attempt"]
```

**Error Handling Strategy**: Error handlers analyze failures to determine the appropriate blocking scope. Zone-level issues (e.g., capacity exhaustion) block only that zone, while quota or credential errors may block entire regions or clouds [sky/backends/cloud_vm_ray_backend.py:462-727]().

Sources: [sky/backends/cloud_vm_ray_backend.py:462-727](), [sky/backends/cloud_vm_ray_backend.py:335-460]()

### Blocked Resources Tracking

The `_add_to_blocked_resources()` function implements intelligent deduplication [sky/backends/cloud_vm_ray_backend.py:325-332](). The method checks if a more general blocking rule already exists (e.g., if a region is blocked, no need to block individual zones within it) using `should_be_blocked_by` [sky/resources.py:1800-1838]().

Sources: [sky/backends/cloud_vm_ray_backend.py:325-332](), [sky/resources.py:1800-1838]()

## Zone/Region/Cloud Failover Loop

The provisioner implements a three-level failover hierarchy: zones within a region, regions within a cloud, and different clouds.

### Zone Iteration Within Region

```mermaid
sequenceDiagram
    participant Provisioner as RetryingVmProvisioner
    participant YieldZones as _yield_zones()
    participant Cloud as Cloud (GCP/AWS/Azure)
    participant Catalog as catalog
    
    Provisioner->>YieldZones: _yield_zones(to_provision, region)
    
    alt Cluster exists (prev_cluster_status not None)
        YieldZones->>YieldZones: _get_previously_launched_zones()
        Note over YieldZones: Try existing zone first
    else New cluster
        YieldZones->>Cloud: zones_provision_loop(region, ...)
        
        alt GCP (optimize_by_zone=True)
            Cloud->>Catalog: regions_with_offering()
            Catalog-->>Cloud: regions with zones
            loop For each zone
                Cloud-->>YieldZones: [single_zone]
            end
        else Other clouds
            Cloud->>Catalog: regions_with_offering()
            Catalog-->>Cloud: regions with zones
            Cloud-->>YieldZones: all_zones_in_region
        end
    end
    
    YieldZones-->>Provisioner: Iterator[List[Zone]]
```

**Zone Iteration**: For existing clusters, the provisioner tries the previous zone first [sky/backends/cloud_vm_ray_backend.py:832](). For new clusters, cloud-specific logic determines zone ordering. GCP yields one zone at a time due to quota checking overhead [sky/clouds/gcp.py:317-336](), while other clouds like AWS may yield multiple zones [sky/clouds/aws.py:405-442]().

Sources: [sky/backends/cloud_vm_ray_backend.py:777-929](), [sky/clouds/gcp.py:317-336](), [sky/clouds/aws.py:405-442]()

### Multi-Level Failover Structure

```mermaid
graph TD
    Start["Start Provisioning"]
    
    subgraph "Cloud Loop"
        NextCloud["Next Launchable Resource<br/>(different cloud)"]
        CheckCloudBlocked{"Cloud blocked?"}
    end
    
    subgraph "Region Loop"
        NextRegion["Next Region<br/>regions_with_offering()"]
        CheckRegionBlocked{"Region blocked?"}
    end
    
    subgraph "Zone Loop"
        NextZone["Next Zone(s)<br/>zones_provision_loop()"]
        CheckZoneBlocked{"Zone blocked?"}
        Provision["provisioner.bulk_provision()"]
        Success{"Success?"}
    end
    
    Start --> NextCloud
    NextCloud --> CheckCloudBlocked
    CheckCloudBlocked -->|No| NextRegion
    CheckCloudBlocked -->|Yes| NextCloud
    
    NextRegion --> CheckRegionBlocked
    CheckRegionBlocked -->|No| NextZone
    CheckRegionBlocked -->|Yes| NextRegion
    
    NextZone --> CheckZoneBlocked
    CheckZoneBlocked -->|No| Provision
    CheckZoneBlocked -->|Yes| NextZone
    
    Provision --> Success
    Success -->|Yes| End["Return Handle"]
    Success -->|No| UpdateBlocked["Update _blocked_resources"]
    UpdateBlocked --> NextZone
    
    NextZone -->|"No more zones"| NextRegion
    NextRegion -->|"No more regions"| NextCloud
    NextCloud -->|"No more clouds"| Failed["Raise ResourcesUnavailableError"]
```

**Failover Hierarchy**: The provisioner exhausts all zones in a region before moving to the next region, and exhausts all regions in a cloud before trying a different cloud [sky/backends/cloud_vm_ray_backend.py:1079-1841]().

Sources: [sky/backends/cloud_vm_ray_backend.py:1079-1841](), [sky/backends/cloud_vm_ray_backend.py:1346-1485]()

## Retry Until Up Behavior

The `retry_until_up` flag enables persistent provisioning that retries indefinitely with exponential backoff [sky/backends/cloud_vm_ray_backend.py:1734-1841]().

### Retry Until Up Flow

```mermaid
stateDiagram-v2
    [*] --> AttemptProvisioning
    
    AttemptProvisioning --> AllLocationsFailed : All zones/regions/clouds tried
    
    state AllLocationsFailed {
        [*] --> CheckRetryFlag
        CheckRetryFlag --> RaiseError : retry_until_up = False
        CheckRetryFlag --> WaitAndRetry : retry_until_up = True
        
        WaitAndRetry --> CalculateBackoff
        CalculateBackoff --> Sleep
        Sleep --> ResetBlocked
        ResetBlocked --> [*]
    }
    
    AllLocationsFailed --> AttemptProvisioning : retry_until_up = True
    AllLocationsFailed --> [*] : retry_until_up = False
    
    AttemptProvisioning --> Success : Provision succeeds
    Success --> [*]
```

**Retry Until Up State Machine**: When all provisioning attempts fail, if `retry_until_up=True`, the system waits with exponential backoff, clears the blocked resources set, and retries from the beginning [sky/backends/cloud_vm_ray_backend.py:1734-1841](). Initial gap is 30 seconds [sky/backends/cloud_vm_ray_backend.py:146-147]().

Sources: [sky/backends/cloud_vm_ray_backend.py:1734-1841](), [sky/backends/cloud_vm_ray_backend.py:146-147]()

## Progress Timeout Mechanism

Each cloud has a configured timeout for provisioning progress. If no new nodes launch within this window, provisioning is aborted and failover occurs.

### Progress Timeout Configuration

| Cloud | Timeout (Seconds) |
|-------|-------------------|
| AWS | 90 |
| Azure | 90 |
| GCP | 240 |
| Lambda | 300 |
| IBM | 160 |
| Kubernetes | 300 |

Sources: [sky/backends/cloud_vm_ray_backend.py:130-143]()

### Progress Monitoring Implementation

The provisioner tracks the number of launched instances. If this count doesn't increase within the cloud-specific timeout, provisioning is aborted and the current resource configuration is blocked [sky/backends/cloud_vm_ray_backend.py:1346-1485]().

Sources: [sky/backends/cloud_vm_ray_backend.py:1346-1485]()

## Cloud-Specific Error Handlers

### AWS Error Handling
AWS error handling parses for `InvalidCloudCredentials` to block the entire cloud, or falls back to default zone-level blocking for other errors [sky/backends/cloud_vm_ray_backend.py:666-678]().

### Azure Error Handling
Azure identifies `ReadOnlyDisabledSubscription` or `ClientAuthenticationError` to block the cloud, otherwise it blocks the specific region [sky/backends/cloud_vm_ray_backend.py:470-491]().

### GCP Error Handling
GCP uses granular error code analysis. `QUOTA_EXCEEDED` can block all regions if it is a global quota, or a specific region if it is regional. `ZONE_RESOURCE_POOL_EXHAUSTED` blocks specific zones [sky/backends/cloud_vm_ray_backend.py:493-647]().

Sources: [sky/backends/cloud_vm_ray_backend.py:462-727]()

## Integration with Backend

The provisioning and failover system is invoked by `CloudVmRayBackend._provision()` [sky/backends/cloud_vm_ray_backend.py:2421-2770]().

### Backend Provisioning Flow

```mermaid
graph TB
    LaunchTask["Backend: Launch Task"]
    CreateProvisioner["Create RetryingVmProvisioner<br/>[cloud_vm_ray_backend.py:2547-2567]"]
    BuildToProvisionConfig["Build ToProvisionConfig<br/>[cloud_vm_ray_backend.py:2576-2591]"]
    
    subgraph "Provisioning Attempt"
        CallProvision["provisioner.provision_with_retries()<br/>[cloud_vm_ray_backend.py:2618]"]
        
        Success["Provisioning Succeeds"]
        Failure["ResourcesUnavailableError"]
        
        LogFailure["Log blocked resources<br/>[cloud_vm_ray_backend.py:2660-2695]"]
        DisplayReasons["Display failure reasons<br/>_RESOURCES_UNAVAILABLE_LOG"]
    end
    
    UpdateGlobalState["Update global_user_state<br/>with handle"]
    
    LaunchTask --> CreateProvisioner
    CreateProvisioner --> BuildToProvisionConfig
    BuildToProvisionConfig --> CallProvision
    
    CallProvision --> Success
    CallProvision --> Failure
    
    Success --> UpdateGlobalState
    Failure --> LogFailure
    LogFailure --> DisplayReasons
    DisplayReasons --> RaiseError["Re-raise error to user"]
```

**Backend Integration**: The backend creates the provisioner [sky/backends/cloud_vm_ray_backend.py:2547](), configures it with task requirements, then delegates to `provision_with_retries()` [sky/backends/cloud_vm_ray_backend.py:2618](). When provisioning fails completely, the system logs detailed information about what was tried using `_RESOURCES_UNAVAILABLE_LOG` [sky/backends/cloud_vm_ray_backend.py:203-204]().

Sources: [sky/backends/cloud_vm_ray_backend.py:2421-2770](), [sky/backends/cloud_vm_ray_backend.py:2547-2695](), [sky/backends/cloud_vm_ray_backend.py:203-204]()

---

# Page: Ray Cluster Templates

# Ray Cluster Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sky/skylet/ray_patches/__init__.py](sky/skylet/ray_patches/__init__.py)
- [sky/skylet/ray_patches/autoscaler.py.patch](sky/skylet/ray_patches/autoscaler.py.patch)
- [sky/skylet/ray_patches/cli.py.patch](sky/skylet/ray_patches/cli.py.patch)
- [sky/skylet/ray_patches/log_monitor.py.patch](sky/skylet/ray_patches/log_monitor.py.patch)
- [sky/skylet/ray_patches/resource_demand_scheduler.py.patch](sky/skylet/ray_patches/resource_demand_scheduler.py.patch)
- [sky/skylet/ray_patches/updater.py.patch](sky/skylet/ray_patches/updater.py.patch)
- [sky/skylet/ray_patches/worker.py.patch](sky/skylet/ray_patches/worker.py.patch)
- [sky/templates/aws-ray.yml.j2](sky/templates/aws-ray.yml.j2)
- [sky/templates/azure-ray.yml.j2](sky/templates/azure-ray.yml.j2)
- [sky/templates/gcp-ray.yml.j2](sky/templates/gcp-ray.yml.j2)
- [sky/templates/ibm-ray.yml.j2](sky/templates/ibm-ray.yml.j2)
- [sky/templates/lambda-ray.yml.j2](sky/templates/lambda-ray.yml.j2)
- [sky/templates/oci-ray.yml.j2](sky/templates/oci-ray.yml.j2)
- [sky/templates/scp-ray.yml.j2](sky/templates/scp-ray.yml.j2)

</details>



This page documents SkyPilot's Ray cluster template system, which uses Jinja2 templates to generate cloud-specific Ray cluster configurations. Each cloud provider has a dedicated template that follows a common structure but includes provider-specific node configurations and setup commands.

Related pages:
- [Provisioning and Failover (3.4)]() - RetryingVmProvisioner and failover logic
- [Backend and Cluster Lifecycle (3.2)]() - CloudVmRayBackend and cluster management
- [Task Execution Pipeline (3.1)]() - Overall execution stages including template rendering

## Template Overview

SkyPilot uses Jinja2 templates to generate Ray cluster configurations for each cloud provider. Templates are stored in `sky/templates/` and named using the pattern `<cloud>-ray.yml.j2`.

### Template Selection

Templates are selected based on the cloud type. The backend logic identifies the appropriate template file to render based on the `cloud` attribute of the `Resources` object.

| Cloud Provider | Template File | SSH User | Special Features |
|----------------|---------------|----------|------------------|
| AWS | [sky/templates/aws-ray.yml.j2]() | Configurable | EFA support, IMDSv2, capacity reservations |
| GCP | [sky/templates/gcp-ray.yml.j2]() | `gcpuser` | TPU support, gVNIC, GPU Direct, MIG |
| Azure | [sky/templates/azure-ray.yml.j2]() | `azureuser` | ARM templates, community gallery images |
| Lambda | [sky/templates/lambda-ray.yml.j2]() | `ubuntu` | Simplified configuration |
| OCI | [sky/templates/oci-ray.yml.j2]() | `ubuntu`/`opc` | Boot volume performance (VPU) |
| IBM | [sky/templates/ibm-ray.yml.j2]() | `ubuntu` | VPC integration, custom start commands |
| SCP | [sky/templates/scp-ray.yml.j2]() | `root` | Samsung Cloud Platform support |

**Sources:** [sky/templates/aws-ray.yml.j2:1-10](), [sky/templates/gcp-ray.yml.j2:1-10](), [sky/templates/azure-ray.yml.j2:1-10](), [sky/templates/lambda-ray.yml.j2:1-10](), [sky/templates/oci-ray.yml.j2:1-10](), [sky/templates/ibm-ray.yml.j2:1-10](), [sky/templates/scp-ray.yml.j2:1-10]()

## Common Template Structure

All Ray cluster templates follow a standardized structure with seven main sections:

### Section 1: Cluster Configuration
Basic cluster settings common across all templates:
```yaml
cluster_name: {{cluster_name_on_cloud}}
max_workers: {{num_nodes - 1}}
upscaling_speed: {{num_nodes - 1}}
idle_timeout_minutes: 60
```
**Sources:** [sky/templates/aws-ray.yml.j2:1-6](), [sky/templates/gcp-ray.yml.j2:1-6](), [sky/templates/azure-ray.yml.j2:1-6]()

### Section 2: Docker Configuration
Optional Docker container configuration including image, run options, and login credentials.
```yaml
{%- if docker_image is not none %}
docker:
  image: {{docker_image}}
  container_name: {{docker_container_name}}
  run_options:
    - --ulimit nofile=1048576:1048576
    {%- for run_option in docker_run_options %}
    - {{run_option}}
    {%- endfor %}
{%- endif %}
```
**Sources:** [sky/templates/aws-ray.yml.j2:8-26](), [sky/templates/gcp-ray.yml.j2:11-29]()

### Section 3: Provider Configuration
Specifies the custom SkyPilot provisioner module (e.g., `sky.provision.aws`). It includes `cache_stopped_nodes: True` to enable instance reuse and `disable_launch_config_check: true` to prevent resource leakage issues common in standard Ray autoscaling.
**Sources:** [sky/templates/aws-ray.yml.j2:28-55](), [sky/templates/gcp-ray.yml.j2:31-80](), [sky/templates/azure-ray.yml.j2:28-54]()

### Section 4: Authentication
Defines the SSH user and private key. For clouds like AWS and Azure, SkyPilot often injects public keys via cloud-init or ARM parameters.
**Sources:** [sky/templates/aws-ray.yml.j2:57-62](), [sky/templates/gcp-ray.yml.j2:82-87](), [sky/templates/azure-ray.yml.j2:57-62]()

### Section 5: Node Types
Defines `available_node_types` (usually `ray.head.default`). This contains cloud-specific fields like `InstanceType`, `ImageId`, and `BlockDeviceMappings`.
**Sources:** [sky/templates/aws-ray.yml.j2:64-153](), [sky/templates/gcp-ray.yml.j2:89-221](), [sky/templates/azure-ray.yml.j2:64-98]()

### Section 6: File Mounts
Maps local paths to remote paths. Standard mounts include the rendered Ray YAML, the SkyPilot wheel for installation, and inter-node SSH keys.
**Sources:** [sky/templates/aws-ray.yml.j2:161-168](), [sky/templates/gcp-ray.yml.j2:226-233](), [sky/templates/azure-ray.yml.j2:103-110]()

### Section 7: Setup Commands
A performance-sensitive list of shell commands. SkyPilot co-locates commands into fewer items to minimize SSH overhead. These commands handle Conda/UV installation, Ray patching, and system tuning (e.g., `ulimit` and `TasksMax`).
**Sources:** [sky/templates/aws-ray.yml.j2:178-203](), [sky/templates/gcp-ray.yml.j2:242-288](), [sky/templates/azure-ray.yml.j2:120-147]()

## Template Variables and Data Flow

The template variables are generated primarily in `Resources.make_deploy_variables()`. This method merges common variables with cloud-specific ones.

### Code Entity Space to Natural Language Space

The following diagram bridges the code entities responsible for variable generation to the template sections they populate.

Title: Variable Generation and Injection Flow
```mermaid
graph TD
    Resources["Resources (sky/resources.py)"]
    MakeDeployVars["make_deploy_variables()"]
    BackendUtils["backend_utils (sky/backends/backend_utils.py)"]
    
    subgraph "Variable Sources"
        AuthVars["Auth: ssh_user, ssh_private_key"]
        InstanceVars["Instance: instance_type, image_id, use_spot"]
        SetupVars["Setup: conda_installation_commands, ray_skypilot_installation_commands"]
        NetVars["Network: vpc_name, security_group"]
    end

    subgraph "Jinja2 Templates"
        AWSTemplate["aws-ray.yml.j2"]
        GCPTemplate["gcp-ray.yml.j2"]
        AzureTemplate["azure-ray.yml.j2"]
    end

    Resources -->|calls| MakeDeployVars
    MakeDeployVars -->|populates| AuthVars
    MakeDeployVars -->|populates| InstanceVars
    MakeDeployVars -->|populates| SetupVars
    MakeDeployVars -->|populates| NetVars
    
    AuthVars --> AWSTemplate
    InstanceVars --> AWSTemplate
    SetupVars --> AWSTemplate
    
    InstanceVars --> GCPTemplate
    NetVars --> GCPTemplate
    
    SetupVars --> AzureTemplate
```
**Sources:** [sky/templates/aws-ray.yml.j2:1-207](), [sky/templates/gcp-ray.yml.j2:1-292](), [sky/templates/azure-ray.yml.j2:1-135]()

## Ray Module Patching

SkyPilot applies custom patches to Ray's internal modules to improve reliability and performance in multi-cloud environments. These patches are applied during the `setup_commands` phase using the `patch()` function in `sky/skylet/ray_patches/__init__.py`.

Title: Ray Patching Mechanism
```mermaid
graph LR
    PatchInit["sky.skylet.ray_patches.patch()"]
    RunPatch["_run_patch(target_file, patch_file)"]
    
    subgraph "Target Ray Modules"
        Autoscaler["ray.autoscaler._private.autoscaler"]
        CommandRunner["ray.autoscaler._private.command_runner"]
        Updater["ray.autoscaler._private.updater"]
        RDS["ray.autoscaler._private.resource_demand_scheduler"]
    end

    PatchInit -->|calls| RunPatch
    RunPatch -->|applies| Autoscaler
    RunPatch -->|applies| CommandRunner
    RunPatch -->|applies| Updater
    RunPatch -->|applies| RDS
```

### Key Patches
- **Resource Demand Scheduler**: Prevents new nodes from launching when `upscaling_speed` is 0 and bypasses buggy unfulfilled assertions. [sky/skylet/ray_patches/resource_demand_scheduler.py.patch:1-18]()
- **Updater**: Ensures node state is refreshed before checking for termination by calling `self.provider.non_terminated_nodes({})`. [sky/skylet/ray_patches/updater.py.patch:1-8]()
- **Autoscaler**: Enables `upscaling_speed` to be 0.0 to control scaling behavior. [sky/skylet/ray_patches/autoscaler.py.patch:1-9]()
- **Worker**: Fixes carriage return handling in logs on different platforms to resolve issues where log output might be stuck or incorrectly formatted. [sky/skylet/ray_patches/worker.py.patch:1-19]()

**Sources:** [sky/skylet/ray_patches/__init__.py:37-96](), [sky/skylet/ray_patches/resource_demand_scheduler.py.patch:1-18](), [sky/skylet/ray_patches/updater.py.patch:1-8](), [sky/skylet/ray_patches/autoscaler.py.patch:1-9](), [sky/skylet/ray_patches/worker.py.patch:1-19]()

## Cloud-Specific Configurations

### AWS (Amazon Web Services)
- **UserData**: Uses `#cloud-config` to set up the `skypilot:ssh_user` and disable automatic APT updates via `bootcmd` and file injection to prevent lock contention. [sky/templates/aws-ray.yml.j2:111-144]()
- **MetadataOptions**: Enforces `HttpTokens: required` to ensure IMDSv2 usage. [sky/templates/aws-ray.yml.j2:155-156]()
- **EFA**: Supports `max_efa_interfaces` for high-performance networking. [sky/templates/aws-ray.yml.j2:55-55]()

### GCP (Google Cloud Platform)
- **TPU Support**: Templates handle both TPU VMs and TPU Nodes, configuring `acceleratorType` and `runtimeVersion`. [sky/templates/gcp-ray.yml.j2:57-65]()
- **Managed Instance Groups**: Support for `gcp_use_managed_instance_group` for improved reliability. [sky/templates/gcp-ray.yml.j2:72-72]()
- **Networking**: Configurable `enable_gvnic`, `enable_gpu_direct`, and `network_tier`. [sky/templates/gcp-ray.yml.j2:73-84]()

### Azure
- **ARM Parameters**: Most configuration is passed via `azure_arm_parameters`, including `imagePublisher`, `imageOffer`, and `imageSku`. [sky/templates/azure-ray.yml.j2:73-82]()
- **NCCL Fix**: Automatically backs up `/etc/nccl.conf` on multi-GPU VMs to prevent misconfiguration issues where default NCCL settings cause failures. [sky/templates/azure-ray.yml.j2:129-129]()

### IBM
- **Custom Start Commands**: Unlike other clouds, IBM explicitly defines `head_start_ray_commands` and `worker_start_ray_commands` within the template, including `prlimit` adjustments for file descriptors. [sky/templates/ibm-ray.yml.j2:120-134]()
- **Instance Types**: Allows separate resource definitions for head and worker nodes. [sky/templates/ibm-ray.yml.j2:31-61]()

### OCI (Oracle Cloud Infrastructure)
- **OS Specifics**: Handles both `ubuntu` and `opc` users, adjusting `firewalld` and `unattended-upgrades` accordingly. [sky/templates/oci-ray.yml.j2:19-23](), [sky/templates/oci-ray.yml.j2:72-84]()
- **Performance**: Configurable `BootVolumePerf` (VPU). [sky/templates/oci-ray.yml.j2:34-34]()

**Sources:** [sky/templates/aws-ray.yml.j2:1-207](), [sky/templates/gcp-ray.yml.j2:1-292](), [sky/templates/azure-ray.yml.j2:1-148](), [sky/templates/ibm-ray.yml.j2:120-134](), [sky/templates/oci-ray.yml.j2:19-84]()

---

# Page: Kubernetes Integration

# Kubernetes Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/reference/config.rst](docs/source/reference/config.rst)
- [sky/authentication.py](sky/authentication.py)
- [sky/catalog/kubernetes_catalog.py](sky/catalog/kubernetes_catalog.py)
- [sky/clouds/kubernetes.py](sky/clouds/kubernetes.py)
- [sky/models.py](sky/models.py)
- [sky/provision/kubernetes/instance.py](sky/provision/kubernetes/instance.py)
- [sky/provision/kubernetes/utils.py](sky/provision/kubernetes/utils.py)
- [sky/server/requests/continue_condition.py](sky/server/requests/continue_condition.py)
- [sky/skylet/constants.py](sky/skylet/constants.py)
- [sky/templates/kubernetes-ray.yml.j2](sky/templates/kubernetes-ray.yml.j2)
- [sky/utils/command_runner.py](sky/utils/command_runner.py)
- [sky/utils/command_runner.pyi](sky/utils/command_runner.pyi)
- [sky/utils/schemas.py](sky/utils/schemas.py)
- [tests/unit_tests/kubernetes/test_kubernetes_utils.py](tests/unit_tests/kubernetes/test_kubernetes_utils.py)
- [tests/unit_tests/kubernetes/test_provision.py](tests/unit_tests/kubernetes/test_provision.py)
- [tests/unit_tests/test_sky/clouds/test_kubernetes.py](tests/unit_tests/test_sky/clouds/test_kubernetes.py)
- [tests/unit_tests/test_sky/provision/test_provisioner_pause.py](tests/unit_tests/test_sky/provision/test_provisioner_pause.py)
- [tests/unit_tests/test_sky/utils/test_command_runner.py](tests/unit_tests/test_sky/utils/test_command_runner.py)

</details>



## Overview

SkyPilot's Kubernetes integration allows users to run AI workloads on Kubernetes clusters as if they were a cloud provider. SkyPilot treats each Kubernetes context as a cloud "region" and provisions Ray clusters as a set of pods (Head and Workers). This abstraction enables seamless multi-cloud workflows where tasks can failover from public clouds to on-premises Kubernetes or vice versa.

**Key capabilities:**
- **Multi-context support**: Manage multiple Kubernetes clusters simultaneously by treating contexts as regions. [sky/clouds/kubernetes.py:168-228]()
- **GPU/TPU detection**: Automatic discovery of accelerators via multiple labeling schemes (GKE, Karpenter, NVIDIA GFD). [sky/provision/kubernetes/utils.py:360-720]()
- **High-performance networking**: Support for GPUDirect-TCPX, RDMA, and InfiniBand (Nebius, CoreWeave, AWS EFA, OCI RoCE). [sky/provision/kubernetes/utils.py:76-118]()
- **Autoscaler integration**: Support for GKE and Karpenter to dynamically provision nodes, with intelligent timeout extensions when scale-up is detected via `TriggeredScaleUp` events. [sky/provision/kubernetes/instance.py:45-57](), [sky/provision/kubernetes/utils.py:774-952]()
- **Storage**: Integration with Kubernetes PersistentVolumeClaims (PVC), ephemeral storage, and FUSE-based mounting. [sky/provision/kubernetes/volume.py:1-60](), [sky/templates/kubernetes-ray.yml.j2:43-49]()
- **High-availability**: Support for HA controller deployments using Kubernetes Deployments and persistent volumes. [sky/provision/kubernetes/utils.py:66-71]()

Sources: [sky/clouds/kubernetes.py:1-50](), [sky/provision/kubernetes/utils.py:1-120](), [sky/provision/kubernetes/instance.py:1-60]()

---

## Architecture Overview

The integration maps SkyPilot's VM-based orchestration concepts onto Kubernetes native resources.

### System Mapping

| SkyPilot Entity | Kubernetes Entity | Code Entity |
|:---:|:---:|:---:|
| Cloud Region | Kubeconfig Context | `Kubernetes.existing_allowed_contexts()` [sky/clouds/kubernetes.py:168]() |
| VM Instance | Pod | `_create_pods()` in `sky/provision/kubernetes/instance.py` |
| Cluster | Head + Worker Pods | `sky/templates/kubernetes-ray.yml.j2` |
| Instance Type | Virtual Resource Spec | `KubernetesInstanceType` [sky/clouds/kubernetes.py:1510]() |
| Security Group | Service / NetworkPolicy | `network_utils.py` |

### Code Entity Space to Kubernetes Space

The following diagram bridges SkyPilot's internal provisioning logic with the Kubernetes resources it manages.

```mermaid
graph TB
    subgraph "SkyPilot Logic (Code Entity Space)"
        K8sCloud["Kubernetes Cloud Class<br/>sky/clouds/kubernetes.py"]
        Provisioner["Provisioner<br/>sky/provision/kubernetes/instance.py"]
        NetworkUtils["Network Utils<br/>sky/provision/kubernetes/network_utils.py"]
        Template["Jinja2 Template<br/>sky/templates/kubernetes-ray.yml.j2"]
        Auth["Authentication<br/>sky/authentication.py"]
    end

    subgraph "Kubernetes Cluster (Resource Space)"
        PodHead["Head Pod<br/>(Ray Head + SSH)"]
        PodWorker["Worker Pods<br/>(Ray Workers)"]
        SvcSSH["Service: SSH<br/>(NodePort/LoadBalancer)"]
        SvcRay["Service: Ray Dashboard"]
        PVC["PersistentVolumeClaim<br/>(for HA/Storage)"]
        RBAC["RBAC: ServiceAccount,<br/>Role, RoleBinding"]
    end

    K8sCloud -->|Generates| Template
    Template -->|Applied by| Provisioner
    Provisioner -->|Creates| PodHead
    Provisioner -->|Creates| PodWorker
    Provisioner -->|Provisions| PVC
    Provisioner -->|Configures| RBAC
    NetworkUtils -->|Creates| SvcSSH
    NetworkUtils -->|Creates| SvcRay
    Auth -->|Configures SSH keys| PodHead

    style K8sCloud stroke-dasharray: 5 5
    style Provisioner stroke-dasharray: 5 5
```

Sources: [sky/clouds/kubernetes.py:52-100](), [sky/provision/kubernetes/instance.py:1-40](), [sky/templates/kubernetes-ray.yml.j2:1-50](), [sky/authentication.py:46-55]()

---

## Cloud Provider Implementation

### Kubernetes Cloud Class
The `Kubernetes` class in `sky/clouds/kubernetes.py` implements the `Cloud` interface. It defines how SkyPilot interacts with the Kubernetes API to discover resources and validate credentials.

- **Cluster Name Limit**: Limited to 42 characters (`_MAX_CLUSTER_NAME_LEN_LIMIT`) to accommodate suffixes for internal services. [sky/clouds/kubernetes.py:60-62]()
- **Context Discovery**: `existing_allowed_contexts()` filters contexts from kubeconfig based on the user's `~/.sky/config.yaml` or workspace settings. [sky/clouds/kubernetes.py:168-228]()
- **Feature Support**: Kubernetes does not support `STOP` or `AUTOSTOP` by default, but supports `SPOT_INSTANCE` if specific labels (e.g., from GKE or Karpenter) are detected on nodes. [sky/clouds/kubernetes.py:73-94](), [sky/clouds/kubernetes.py:127-143]()
- **Preemption Handling**: Pod `terminationGracePeriodSeconds` is calculated based on preemption hook timeouts, capped at 600 seconds to align with cluster-autoscaler defaults. [sky/clouds/kubernetes.py:58-102]()

Sources: [sky/clouds/kubernetes.py:52-153]()

### Resource Detection Pipeline
The detection of available GPUs and CPUs happens through a multi-stage discovery process that queries the Kubernetes API and maps node labels to SkyPilot resource types.

```mermaid
graph LR
    subgraph "sky/provision/kubernetes/utils.py"
        GetNodes["get_kubernetes_nodes()<br/>Lists K8s Node objects"]
        DetectFormatter["detect_gpu_label_formatter()<br/>Identifies labeling scheme"]
        CalcAllocated["get_allocated_resources_by_node()<br/>Calculates current usage"]
        GPUKey["get_gpu_resource_key()<br/>Finds nvidia.com/gpu or similar"]
    end

    subgraph "Data Structures"
        NodeInfo["KubernetesNodeInfo<br/>(CPU, Mem, GPU, Free)"]
        NodesInfo["KubernetesNodesInfo<br/>(Map of all nodes)"]
    end

    GetNodes --> DetectFormatter
    DetectFormatter --> GPUKey
    GPUKey --> CalcAllocated
    CalcAllocated --> NodeInfo
    NodeInfo --> NodesInfo
```

Sources: [sky/provision/kubernetes/utils.py:1402-1650](), [sky/models.py:61-101](), [tests/unit_tests/kubernetes/test_kubernetes_utils.py:36-101]()

---

## High-Level Features

### 1. Kubernetes Cloud Provider
This component manages the lifecycle of pods and services. It handles SSH access via port-forwarding or external services (LoadBalancer/Ingress) and configures the necessary RBAC (Roles and ServiceAccounts) so that the Ray head node can manage worker pods.
For details, see [Kubernetes Cloud Provider](#4.1).

### 2. GPU Detection and Networking
SkyPilot supports a variety of GPU labeling formats (GKE, NVIDIA GPU Feature Discovery, Karpenter) to ensure it can correctly schedule workloads on heterogeneous clusters. It also configures high-performance networking for distributed training, including support for GPUDirect-TCPX on GKE and InfiniBand/RoCE on providers like Nebius, CoreWeave, and OCI.
For details, see [GPU Detection and High-Performance Networking](#4.2).

### 3. Helm Chart Deployment
Administrators can deploy the SkyPilot API server directly into a Kubernetes cluster using the official Helm chart. This allows for a centralized SkyPilot instance that manages workloads for multiple users, with support for persistent state and cloud credential management.
For details, see [Helm Chart Deployment](#4.3).

### 4. High-Availability Controllers
For managed jobs (`sky jobs`) and services (`sky serve`), SkyPilot can deploy the controller as a Kubernetes `Deployment` with a `PersistentVolumeClaim`. This ensures that if the controller pod is evicted or crashes, it is automatically restarted by Kubernetes and resumes its state from the persistent volume mounted at `HIGH_AVAILABILITY_DEPLOYMENT_VOLUME_MOUNT_PATH`. [sky/provision/kubernetes/utils.py:66-71](), [sky/provision/kubernetes/instance.py:137-157]()

Sources: [sky/provision/kubernetes/utils.py:60-112](), [sky/templates/kubernetes-ray.yml.j2:56-150](), [sky/provision/kubernetes/instance.py:106-127]()

---

## Configuration Summary

The Kubernetes integration is configured via the `kubernetes` section in `~/.sky/config.yaml`.

| Key | Description | Default |
|:---|:---|:---|
| `allowed_contexts` | List of kubeconfig contexts SkyPilot is allowed to use. [docs/source/reference/config.rst:72]() | `None` (current context) |
| `ports` | How to expose ports: `loadbalancer`, `ingress`, or `podip`. [docs/source/reference/config.rst:70]() | `loadbalancer` |
| `remote_identity` | Custom ServiceAccount name for pods. [docs/source/reference/config.rst:71]() | `skypilot-service-account` |
| `pod_config` | Custom pod spec overrides (labels, annotations, runtimeClassName). [docs/source/reference/config.rst:85]() | `{}` |
| `autoscaler` | Type of cluster autoscaler: `gke` or `generic`. [docs/source/reference/config.rst:84]() | `generic` |
| `kueue` | Configuration for Kueue-based job queuing. [docs/source/reference/config.rst:93]() | `None` |
| `dws` | Dynamic Workload Scheduling configuration. [docs/source/reference/config.rst:95]() | `None` |

Sources: [sky/utils/schemas.py:88-101](), [docs/source/reference/config.rst:67-117]()

---

# Page: Kubernetes Cloud Provider

# Kubernetes Cloud Provider

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/source/reference/config.rst](docs/source/reference/config.rst)
- [sky/adaptors/common.py](sky/adaptors/common.py)
- [sky/adaptors/kubernetes.py](sky/adaptors/kubernetes.py)
- [sky/authentication.py](sky/authentication.py)
- [sky/backends/wheel_utils.py](sky/backends/wheel_utils.py)
- [sky/catalog/kubernetes_catalog.py](sky/catalog/kubernetes_catalog.py)
- [sky/clouds/kubernetes.py](sky/clouds/kubernetes.py)
- [sky/models.py](sky/models.py)
- [sky/provision/kubernetes/config.py](sky/provision/kubernetes/config.py)
- [sky/provision/kubernetes/instance.py](sky/provision/kubernetes/instance.py)
- [sky/provision/kubernetes/network.py](sky/provision/kubernetes/network.py)
- [sky/provision/kubernetes/network_utils.py](sky/provision/kubernetes/network_utils.py)
- [sky/provision/kubernetes/utils.py](sky/provision/kubernetes/utils.py)
- [sky/server/requests/continue_condition.py](sky/server/requests/continue_condition.py)
- [sky/skylet/constants.py](sky/skylet/constants.py)
- [sky/templates/kubernetes-ingress.yml.j2](sky/templates/kubernetes-ingress.yml.j2)
- [sky/templates/kubernetes-loadbalancer.yml.j2](sky/templates/kubernetes-loadbalancer.yml.j2)
- [sky/templates/kubernetes-ray.yml.j2](sky/templates/kubernetes-ray.yml.j2)
- [sky/utils/command_runner.py](sky/utils/command_runner.py)
- [sky/utils/command_runner.pyi](sky/utils/command_runner.pyi)
- [sky/utils/kubernetes/gpu_labeler.py](sky/utils/kubernetes/gpu_labeler.py)
- [sky/utils/schemas.py](sky/utils/schemas.py)
- [tests/smoke_tests/backward_compat/test_backward_compat.py](tests/smoke_tests/backward_compat/test_backward_compat.py)
- [tests/test_wheels.py](tests/test_wheels.py)
- [tests/unit_tests/kubernetes/test_kubernetes_utils.py](tests/unit_tests/kubernetes/test_kubernetes_utils.py)
- [tests/unit_tests/kubernetes/test_provision.py](tests/unit_tests/kubernetes/test_provision.py)
- [tests/unit_tests/test_sky/adaptors/test_kubernetes_adaptor.py](tests/unit_tests/test_sky/adaptors/test_kubernetes_adaptor.py)
- [tests/unit_tests/test_sky/clouds/test_kubernetes.py](tests/unit_tests/test_sky/clouds/test_kubernetes.py)
- [tests/unit_tests/test_sky/provision/test_provisioner_pause.py](tests/unit_tests/test_sky/provision/test_provisioner_pause.py)
- [tests/unit_tests/test_sky/utils/test_command_runner.py](tests/unit_tests/test_sky/utils/test_command_runner.py)

</details>



This document explains SkyPilot's Kubernetes cloud provider implementation, including how it manages multiple Kubernetes contexts, discovers available resources, and maps Kubernetes clusters to SkyPilot's cloud abstraction layer.

For GPU detection and high-performance networking configuration, see [4.2 GPU Detection and High-Performance Networking](). For deploying the SkyPilot API server on Kubernetes, see [4.3 Helm Chart Deployment]().

## Kubernetes Cloud Provider Architecture

SkyPilot treats Kubernetes as a cloud provider through the `Kubernetes` class at [sky/clouds/kubernetes.py:54-54](), which implements the abstract `Cloud` interface. The Kubernetes cloud provider differs from traditional cloud providers in several key ways:

- **Regions as Contexts**: Kubernetes contexts (from kubeconfig) are mapped to SkyPilot "regions" [sky/clouds/kubernetes.py:274-275]().
- **Zero Cost Model**: By default, resources are priced at $0, though custom pricing can be configured via `~/.sky/config.yaml` [docs/source/reference/config.rst:100-104]().
- **Virtual Instance Types**: Instance types are synthesized based on CPU/memory/GPU requests [sky/clouds/kubernetes.py:378-403]().
- **Optional Spot Instances**: Spot instance support depends on cluster configuration detected via `get_spot_label()` [sky/clouds/kubernetes.py:133-145]().

**Kubernetes Cloud Provider Class Structure**

```mermaid
graph TB
    subgraph "Cloud Registry"
        CLOUD_REGISTRY["registry.CLOUD_REGISTRY"]
    end
    
    subgraph "Kubernetes Cloud Implementation"
        Kubernetes["Kubernetes<br/>sky/clouds/kubernetes.py:54"]
        Cloud["clouds.Cloud<br/>Abstract base class"]
        
        instance_type_to_hourly_cost["instance_type_to_hourly_cost()"]
        accelerators_to_hourly_cost["accelerators_to_hourly_cost()"]
        regions_with_offering["regions_with_offering()"]
        get_default_instance_type["get_default_instance_type()"]
    end
    
    subgraph "Context Management"
        existing_allowed_contexts["existing_allowed_contexts()<br/>sky/clouds/kubernetes.py:168"]
        get_all_kube_context_names["get_all_kube_context_names()<br/>sky/provision/kubernetes/utils.py"]
        allowed_contexts_config["~/.sky/config.yaml:<br/>kubernetes.allowed_contexts"]
    end
    
    subgraph "Resource Discovery"
        get_kubernetes_node_info["get_kubernetes_node_info()<br/>sky/provision/kubernetes/utils.py"]
        detect_gpu_label_formatter["detect_gpu_label_formatter()<br/>sky/provision/kubernetes/utils.py"]
        KubernetesNodesInfo["KubernetesNodesInfo<br/>sky/models.py:85"]
    end
    
    subgraph "Provisioning"
        kubernetes_instance["sky.provision.kubernetes.instance"]
        run_instances["run_instances()"]
    end
    
    CLOUD_REGISTRY --> Kubernetes
    Kubernetes --> Cloud
    Kubernetes --> instance_type_to_hourly_cost
    Kubernetes --> accelerators_to_hourly_cost
    Kubernetes --> regions_with_offering
    Kubernetes --> get_default_instance_type
    
    Kubernetes --> existing_allowed_contexts
    existing_allowed_contexts --> get_all_kube_context_names
    existing_allowed_contexts --> allowed_contexts_config
    
    regions_with_offering --> get_kubernetes_node_info
    get_kubernetes_node_info --> detect_gpu_label_formatter
    get_kubernetes_node_info --> KubernetesNodesInfo
    
    Kubernetes --> kubernetes_instance
    kubernetes_instance --> run_instances
```

**Sources:** [sky/clouds/kubernetes.py:54-100](), [sky/provision/kubernetes/instance.py:1-48](), [sky/models.py:85]()

## Context Management

SkyPilot manages multiple Kubernetes contexts to support launching workloads across different Kubernetes clusters. Each context is treated as a separate "region" in SkyPilot's cloud abstraction.

### Context Discovery and Filtering

The `existing_allowed_contexts()` method at [sky/clouds/kubernetes.py:168-168]() implements context discovery with the following logic:

```mermaid
flowchart TD
    Start["existing_allowed_contexts()"] --> GetAll["get_all_kube_context_names()"]
    GetAll --> CheckWorkspace{"Workspace<br/>allowed_contexts<br/>configured?"}
    
    CheckWorkspace -->|Yes| UseWorkspace["Use workspace<br/>allowed_contexts"]
    CheckWorkspace -->|No| CheckGlobal{"Global<br/>allowed_contexts<br/>configured?"}
    
    CheckGlobal -->|Yes| UseGlobal["Use global<br/>allowed_contexts"]
    CheckGlobal -->|No| CheckEnv{"ALLOW_ALL_KUBERNETES_CONTEXTS<br/>env var set?"}
    
    CheckEnv -->|Yes| UseAll["Use all contexts"]
    CheckEnv -->|No| CheckCurrent{"Current context<br/>available?"}
    
    CheckCurrent -->|Yes| UseCurrent["Use current context"]
    CheckCurrent -->|No| UseNone["Use no contexts"]
    
    UseWorkspace --> Filter["Filter out ssh- prefix<br/>and non-existent contexts"]
    UseGlobal --> Filter
    UseAll --> Filter
    UseCurrent --> Filter
    UseNone --> Filter
    
    Filter --> Return["Return list of contexts"]
```

**Context Configuration Options:**

| Configuration Level | Configuration Key | Precedence |
|---------------------|------------------|------------|
| Workspace | `workspaces.<workspace>.kubernetes.allowed_contexts` | 1 (Highest) |
| Global | `kubernetes.allowed_contexts` | 2 [docs/source/reference/config.rst:72-73]() |
| Environment Variable | `SKYPILOT_ALLOW_ALL_KUBERNETES_CONTEXTS=1` | 3 |
| Current Context | From `kubectl config current-context` | 4 (Lowest) |

**Special Handling:**

- Contexts starting with `ssh-` are excluded as they are reserved for SSH Node Pools [sky/clouds/kubernetes.py:214-215]().
- The special value `"all"` allows all available contexts in the kubeconfig.
- In-cluster authentication is supported when running SkyPilot inside a pod, identified by `IN_CLUSTER_IDENTITY_PREFIX` [sky/adaptors/kubernetes.py:50-50]().

**Sources:** [sky/clouds/kubernetes.py:168-228](), [docs/source/reference/config.rst:69-74](), [sky/adaptors/kubernetes.py:49-60]()

### Context as Region Mapping

Each Kubernetes context is mapped to a `clouds.Region` object in the `regions_with_offering()` method at [sky/clouds/kubernetes.py:261-261]():

```python
# From sky/clouds/kubernetes.py:274-275
for context in existing_contexts:
    regions.append(clouds.Region(context))
```

This mapping allows SkyPilot to treat different Kubernetes clusters as different "regions", enabling multi-cluster scheduling and failover.

**Sources:** [sky/clouds/kubernetes.py:261-351]()

## Resource Discovery

Resource discovery involves querying the Kubernetes API to determine available nodes, GPUs, and other resources.

### Node Resource Discovery

The `get_kubernetes_node_info()` function in `sky.provision.kubernetes.utils` returns a `KubernetesNodesInfo` object:

```mermaid
graph TB
    subgraph "Node Info Discovery"
        get_kubernetes_node_info["get_kubernetes_node_info()<br/>Returns KubernetesNodesInfo"]
    end
    
    subgraph "KubernetesNodesInfo"
        node_info_dict["node_info_dict:<br/>Dict[str, KubernetesNodeInfo]"]
        hint["hint: str<br/>(Additional info messages)"]
    end
    
    subgraph "KubernetesNodeInfo"
        name["name: str"]
        accelerator_type["accelerator_type: Optional[str]"]
        total["total: Dict[str, int]"]
        free["free: Dict[str, int]"]
        is_ready["is_ready: bool"]
    end
    
    subgraph "Data Sources"
        get_kubernetes_nodes["get_kubernetes_nodes()"]
        detect_gpu_label_formatter["detect_gpu_label_formatter()"]
        get_allocated_resources_by_node["get_allocated_resources_by_node()"]
    end
    
    get_kubernetes_node_info --> node_info_dict
    get_kubernetes_node_info --> hint
    
    node_info_dict --> name
    node_info_dict --> accelerator_type
    node_info_dict --> total
    node_info_dict --> free
    node_info_dict --> is_ready
    
    get_kubernetes_node_info --> get_kubernetes_nodes
    get_kubernetes_node_info --> detect_gpu_label_formatter
    get_kubernetes_node_info --> get_allocated_resources_by_node
```

**KubernetesNodeInfo Fields:**

| Field | Description |
|-------|-------------|
| `accelerator_type` | GPU/TPU type detected via label formatters (e.g., "A100-80GB") [sky/provision/kubernetes/utils.py:39-40](). |
| `total` | Total resources available on the node hardware. |
| `free` | Available resources after accounting for existing pod requests. |
| `is_ready` | Whether the node is ready and not cordoned. |

**Sources:** [sky/provision/kubernetes/utils.py:1000-1100](), [sky/models.py:85-95]()

## Cloud Feature Detection

The Kubernetes cloud provider dynamically determines which SkyPilot features are supported in a given context.

### Feature Detection Flow

```mermaid
graph TD
    subgraph "Feature Detection"
        _unsupported_features_for_resources["_unsupported_features_for_resources()<br/>sky/clouds/kubernetes.py:110"]
    end
    
    subgraph "Feature Checks"
        spot_check["Spot Instance Support:<br/>get_spot_label()"]
        network_check["Network Tier Support:<br/>_detect_network_type()"]
    end
    
    subgraph "CloudImplementationFeatures"
        STOP["STOP: Not supported"]
        AUTOSTOP["AUTOSTOP: Not supported"]
        SPOT_INSTANCE["SPOT_INSTANCE:<br/>Optional (if spot labels exist)"]
        CUSTOM_NETWORK_TIER["CUSTOM_NETWORK_TIER:<br/>Optional (if high-perf networking)"]
    end
    
    _unsupported_features_for_resources --> spot_check
    _unsupported_features_for_resources --> network_check
    
    spot_check -->|"spot_label_key != None"| SPOT_INSTANCE
    network_check -->|"supports_high_performance_networking()"| CUSTOM_NETWORK_TIER
    
    _unsupported_features_for_resources --> STOP
    _unsupported_features_for_resources --> AUTOSTOP
```

**Universally Unsupported Features:**

| Feature | Reason |
|---------|--------|
| `STOP` | Kubernetes does not support stopping VMs [sky/clouds/kubernetes.py:79-80](). |
| `AUTOSTOP` | Auto-stop is not supported on Kubernetes [sky/clouds/kubernetes.py:125-126](). |
| `LOCAL_DISK` | Local disk is not supported on Kubernetes [sky/clouds/kubernetes.py:94-95](). |

**Sources:** [sky/clouds/kubernetes.py:110-155](), [sky/provision/kubernetes/utils.py:76-118]()

## Instance Type System

Kubernetes uses a "virtual instance type" system where instance types are synthesized based on resource requests.

### Virtual Instance Type Generation

The `get_default_instance_type()` method at [sky/clouds/kubernetes.py:378-378]() generates instance types dynamically:

**Default Resource Ratios:**

| Configuration | Default Value | Constant |
|---------------|---------------|----------|
| Default CPUs (no GPU) | 2 | `_DEFAULT_NUM_VCPUS` [sky/clouds/kubernetes.py:70-70]() |
| Default CPUs (with GPU) | 4 | `_DEFAULT_NUM_VCPUS_WITH_GPU` [sky/clouds/kubernetes.py:71-71]() |
| Memory:CPU ratio (no GPU) | 1:1 | `_DEFAULT_MEMORY_CPU_RATIO` [sky/clouds/kubernetes.py:72-72]() |
| Memory:CPU ratio (with GPU) | 4:1 | `_DEFAULT_MEMORY_CPU_RATIO_WITH_GPU` [sky/clouds/kubernetes.py:73-73]() |

**Sources:** [sky/clouds/kubernetes.py:378-403](), [sky/clouds/kubernetes.py:70-74]()

## SSH Access and Port Forwarding

SkyPilot provides SSH access to Kubernetes pods through port-forwarding.

### Port Forward Proxy Architecture

SkyPilot uses a proxy script to tunnel SSH traffic through the Kubernetes API. 

**SSH Configuration Generation:**
- `use_internal_ips: true` is set in the provider config [sky/templates/kubernetes-ray.yml.j2:35-35]().
- `port_mode` and `networking_mode` are configured via Jinja2 templates [sky/templates/kubernetes-ray.yml.j2:28-31]().

**Sources:** [sky/provision/kubernetes/utils.py:183-189](), [sky/templates/kubernetes-ray.yml.j2:28-35]()

## Service Account Configuration

SkyPilot creates a dedicated service account with Role-Based Access Control (RBAC) configuration to allow the head node to manage worker nodes and other system components.

### Service Account Resources

```mermaid
graph TB
    subgraph "Service Account"
        ServiceAccount["ServiceAccount<br/>skypilot-service-account<br/>line 58-64"]
    end
    
    subgraph "Permissions"
        Role["Role<br/>skypilot-service-account-role<br/>line 69-82"]
        ClusterRole["ClusterRole<br/>skypilot-service-account-cluster-role<br/>line 171-191"]
    end
    
    ServiceAccount --> Role
    ServiceAccount --> ClusterRole
```

**Permission Breakdown:**

| Resource Type | Name | Permissions |
|--------------|------|-------------|
| ServiceAccount | `skypilot-service-account` | Default identity for SkyPilot pods [sky/templates/kubernetes-ray.yml.j2:64-64](). |
| Role | `skypilot-service-account-role` | Full namespace permissions for managing pods/services [sky/templates/kubernetes-ray.yml.j2:79-82](). |
| ClusterRole | `skypilot-service-account-cluster-role` | Node and Namespace discovery permissions [sky/templates/kubernetes-ray.yml.j2:179-184](). |

**Sources:** [sky/templates/kubernetes-ray.yml.j2:58-207]()

## Pod Initialization and Lifecycle

SkyPilot manages the complete pod lifecycle through the provisioning functions in `sky.provision.kubernetes.instance`.

### Pod Provisioning Flow

**Key Functions:**

| Function | Purpose |
|----------|---------|
| `run_instances()` | Creates and submits pod specifications to the Kubernetes API [sky/provision/kubernetes/instance.py:145-145](). |
| `_wait_for_pods_to_run()` | Waits for all containers to reach the `Running` state [sky/provision/kubernetes/instance.py:382-382](). |
| `_raise_pod_scheduling_errors()` | Analyzes Kubernetes events to detect failure reasons like `Insufficient CPU` [sky/provision/kubernetes/instance.py:466-466](). |

**Sources:** [sky/provision/kubernetes/instance.py:145-466]()

## Storage and Volume Configuration

High-availability deployments use a dedicated persistent volume mount defined by `HIGH_AVAILABILITY_DEPLOYMENT_VOLUME_MOUNT_PATH` at [sky/provision/kubernetes/utils.py:71-71]().

**Volume Types Supported:**
- **FUSE Mounts**: For object store mounting, requires `fuse_device_required` [sky/templates/kubernetes-ray.yml.j2:45-45]().
- **Ephemeral Volumes**: Defined via `ephemeral_volume_specs` [sky/templates/kubernetes-ray.yml.j2:48-48]().
- **PVCs**: Persistent Volume Claims for stateful workloads [sky/provision/kubernetes/instance.py:125-126]().

**Sources:** [sky/provision/kubernetes/utils.py:66-71](), [sky/templates/kubernetes-ray.yml.j2:45-49](), [sky/provision/kubernetes/instance.py:125-126]()

---

# Page: GPU Detection and High-Performance Networking

# GPU Detection and High-Performance Networking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [charts/skypilot/manifests/dcgm-cluster-dashboard.json](charts/skypilot/manifests/dcgm-cluster-dashboard.json)
- [charts/skypilot/manifests/dcgm-cluster-filter-dashboard.json](charts/skypilot/manifests/dcgm-cluster-filter-dashboard.json)
- [docs/source/examples/interactive-development.rst](docs/source/examples/interactive-development.rst)
- [docs/source/reference/config.rst](docs/source/reference/config.rst)
- [docs/source/reference/tpu.rst](docs/source/reference/tpu.rst)
- [examples/tpu/tpu_node_mnist.yaml](examples/tpu/tpu_node_mnist.yaml)
- [sky/authentication.py](sky/authentication.py)
- [sky/catalog/kubernetes_catalog.py](sky/catalog/kubernetes_catalog.py)
- [sky/clouds/kubernetes.py](sky/clouds/kubernetes.py)
- [sky/dashboard/server.js](sky/dashboard/server.js)
- [sky/dashboard/src/components/TelemetrySection.jsx](sky/dashboard/src/components/TelemetrySection.jsx)
- [sky/dashboard/src/utils/gpuUtils.js](sky/dashboard/src/utils/gpuUtils.js)
- [sky/models.py](sky/models.py)
- [sky/provision/kubernetes/constants.py](sky/provision/kubernetes/constants.py)
- [sky/provision/kubernetes/instance.py](sky/provision/kubernetes/instance.py)
- [sky/provision/kubernetes/utils.py](sky/provision/kubernetes/utils.py)
- [sky/server/requests/continue_condition.py](sky/server/requests/continue_condition.py)
- [sky/skylet/constants.py](sky/skylet/constants.py)
- [sky/templates/kubernetes-ray.yml.j2](sky/templates/kubernetes-ray.yml.j2)
- [sky/utils/command_runner.py](sky/utils/command_runner.py)
- [sky/utils/command_runner.pyi](sky/utils/command_runner.pyi)
- [sky/utils/gpu_names.py](sky/utils/gpu_names.py)
- [sky/utils/schemas.py](sky/utils/schemas.py)
- [tests/unit_tests/kubernetes/test_gpu_label_formatters.py](tests/unit_tests/kubernetes/test_gpu_label_formatters.py)
- [tests/unit_tests/kubernetes/test_kubernetes_utils.py](tests/unit_tests/kubernetes/test_kubernetes_utils.py)
- [tests/unit_tests/kubernetes/test_provision.py](tests/unit_tests/kubernetes/test_provision.py)
- [tests/unit_tests/slurm/__init__.py](tests/unit_tests/slurm/__init__.py)
- [tests/unit_tests/test_sky/clouds/test_kubernetes.py](tests/unit_tests/test_sky/clouds/test_kubernetes.py)
- [tests/unit_tests/test_sky/provision/test_provisioner_pause.py](tests/unit_tests/test_sky/provision/test_provisioner_pause.py)
- [tests/unit_tests/test_sky/utils/test_command_runner.py](tests/unit_tests/test_sky/utils/test_command_runner.py)

</details>



## Purpose and Scope

This document describes how SkyPilot detects GPUs and configures high-performance networking for workloads running on Kubernetes clusters. GPU detection allows SkyPilot to identify available accelerators across different Kubernetes distributions (GKE, Karpenter, generic clusters with NVIDIA GPU Feature Discovery, etc.), while high-performance networking support enables optimized interconnects for distributed ML workloads on specialized hardware like GCP A3 instances, AWS EFA, and Nebius/CoreWeave clusters with InfiniBand.

For general Kubernetes cloud provider functionality, see [4.1 Kubernetes Cloud Provider](). For Helm chart deployment of the SkyPilot API server, see [4.3 Helm Chart Deployment]().

---

## GPU Detection System

### Overview

SkyPilot's GPU detection system uses a **label formatter pattern** to support multiple Kubernetes GPU labeling schemes. Different Kubernetes distributions and GPU operators use different label keys and value formats to identify GPUs on nodes. The system dynamically detects which labeling scheme is in use and adapts accordingly.

**Sources:** [sky/provision/kubernetes/utils.py:360-771]()

### Label Formatter Architecture

```mermaid
graph TB
    subgraph "Label Formatter Registry"
        Registry["LABEL_FORMATTER_REGISTRY<br/>[utils.py:716-719]"]
        SkyPilot["SkyPilotLabelFormatter<br/>skypilot.co/accelerator"]
        GKE["GKELabelFormatter<br/>cloud.google.com/gke-accelerator"]
        Karpenter["KarpenterLabelFormatter<br/>karpenter.k8s.aws/instance-gpu-name"]
        GFD["GFDLabelFormatter<br/>nvidia.com/gpu.product"]
        CoreWeave["CoreWeaveLabelFormatter<br/>gpu.nvidia.com/class"]
    end
    
    subgraph "Detection Process"
        Detect["detect_gpu_label_formatter()<br/>[utils.py:722-771]"]
        GetNodes["get_kubernetes_nodes()"]
        NodeLabels["Node Labels"]
        Match["Match Label Keys"]
        Validate["Validate Label Values"]
    end
    
    subgraph "Base Interface"
        Base["GPULabelFormatter<br/>[utils.py:360-421]"]
        GetKey["get_label_key()"]
        GetValues["get_label_values()"]
        GetAccel["get_accelerator_from_label_value()"]
        MatchKey["match_label_key()"]
    end
    
    Registry --> SkyPilot
    Registry --> GKE
    Registry --> Karpenter
    Registry --> GFD
    Registry --> CoreWeave
    
    Detect --> GetNodes
    GetNodes --> NodeLabels
    NodeLabels --> Match
    Match --> Registry
    Match --> Validate
    
    Base --> SkyPilot
    Base --> GKE
    Base --> Karpenter
    Base --> GFD
    Base --> CoreWeave
    
    Base --> GetKey
    Base --> GetValues
    Base --> GetAccel
    Base --> MatchKey
```

**Sources:** [sky/provision/kubernetes/utils.py:360-421](), [sky/provision/kubernetes/utils.py:716-771]()

### Supported Label Formats

The system supports five GPU labeling formats, checked in priority order:

| Formatter | Label Key | Value Format | Priority | Use Case |
|-----------|-----------|--------------|----------|----------|
| `SkyPilotLabelFormatter` | `skypilot.co/accelerator` | Lowercase accelerator name (e.g., `a100-80gb`) | 1 | Custom SkyPilot GPU labeling |
| `GKELabelFormatter` | `cloud.google.com/gke-accelerator` | GKE format (e.g., `nvidia-tesla-v100`) | 2 | GKE clusters |
| `KarpenterLabelFormatter` | `karpenter.k8s.aws/instance-gpu-name` | Lowercase accelerator name | 3 | AWS Karpenter autoscaling |
| `GFDLabelFormatter` | `nvidia.com/gpu.product` | NVIDIA product name (e.g., `NVIDIA-H100-80GB-HBM3`) | 4 | NVIDIA GPU Feature Discovery |
| `CoreWeaveLabelFormatter` | `gpu.nvidia.com/class` | Uppercase accelerator name | 5 | CoreWeave clusters |

**Sources:** [sky/provision/kubernetes/utils.py:450-710](), [sky/provision/kubernetes/utils.py:716-719]()

#### SkyPilotLabelFormatter

Uses `skypilot.co/accelerator` with lowercase accelerator names. This is the recommended format for manual GPU labeling or when using the `sky-gpu-labeler` utility.

```python
# Example node labels:
# skypilot.co/accelerator: "a100-80gb"
# nvidia.com/gpu: "4"
```

**Implementation:** [sky/provision/kubernetes/utils.py:450-488]()

#### GKELabelFormatter

Handles Google Kubernetes Engine's native GPU labels. Supports both GPUs and TPUs with topology information.

```python
# GPU example:
# cloud.google.com/gke-accelerator: "nvidia-tesla-v100"
# cloud.google.com/gke-accelerator-count: "8"

# TPU example:
# cloud.google.com/gke-tpu-accelerator: "tpu-v5-lite-podslice"
# cloud.google.com/gke-tpu-topology: "2x4"
```

The formatter includes special handling for TPU topology via the `get_tpu_topology_label_value()` method [sky/provision/kubernetes/utils.py:581-600]().

**Implementation:** [sky/provision/kubernetes/utils.py:524-636]()

#### GFDLabelFormatter

Handles NVIDIA GPU Feature Discovery labels. Uses pattern matching to extract canonical GPU names from detailed product strings via `gpu_names.py` [sky/utils/gpu_names.py:1-39]().

```python
# Example label:
# nvidia.com/gpu.product: "NVIDIA-H100-80GB-HBM3"
# → Extracted as: "H100"
```

**Implementation:** [sky/provision/kubernetes/utils.py:638-701]()

### Detection Process

```mermaid
sequenceDiagram
    participant Caller
    participant detect_gpu_label_formatter
    participant get_kubernetes_nodes
    participant K8sAPI as "Kubernetes API"
    participant Registry as "LABEL_FORMATTER_REGISTRY"
    participant Formatter as "GPULabelFormatter"
    
    Caller->>detect_gpu_label_formatter: context
    detect_gpu_label_formatter->>get_kubernetes_nodes: context
    get_kubernetes_nodes->>K8sAPI: list_node()
    K8sAPI-->>get_kubernetes_nodes: nodes
    get_kubernetes_nodes-->>detect_gpu_label_formatter: nodes
    
    detect_gpu_label_formatter->>detect_gpu_label_formatter: Build node_labels dict
    
    loop For each formatter in LABEL_FORMATTER_REGISTRY
        detect_gpu_label_formatter->>Registry: Get next formatter
        loop For each node
            loop For each label on node
                detect_gpu_label_formatter->>Formatter: match_label_key(label)
                alt Label key matches
                    detect_gpu_label_formatter->>Formatter: validate_label_value(value)
                    alt Value is valid
                        Formatter-->>detect_gpu_label_formatter: Valid
                        detect_gpu_label_formatter-->>Caller: (formatter, node_labels)
                    else Value is invalid
                        Formatter-->>detect_gpu_label_formatter: Invalid + reason
                        Note over detect_gpu_label_formatter: Log warning, skip formatter
                    end
                end
            end
        end
    end
    
    detect_gpu_label_formatter-->>Caller: (None, node_labels)
```

**Sources:** [sky/provision/kubernetes/utils.py:722-771]()

The detection algorithm:

1. **Query all nodes** in the cluster via `get_kubernetes_nodes()` [sky/provision/kubernetes/utils.py:1073-1084]()
2. **Extract all labels** from each node's metadata
3. **Iterate through formatters** in `LABEL_FORMATTER_REGISTRY` order [sky/provision/kubernetes/utils.py:716-719]()
4. **For each formatter**, check if any node label key matches via `match_label_key()`
5. **Validate label values** via `validate_label_value()` [sky/provision/kubernetes/utils.py:410-421]()
6. **Return first valid match** or `None` if no formatter matches

Invalid label values are logged but don't stop the detection process [sky/provision/kubernetes/utils.py:764-769]().

---

## High-Performance Networking

### Network Type Enum

The `KubernetesHighPerformanceNetworkType` enum [sky/provision/kubernetes/utils.py:76-112]() defines specialized networking configurations for distributed ML workloads:

```mermaid
graph LR
    subgraph "Network Types"
        TCPX["GCP_TCPX<br/>A3 High: a3-highgpu-8g<br/>GPUDirect-TCPX"]
        TCPXO["GCP_TCPXO<br/>A3 Mega: a3-megagpu-8g<br/>GPUDirect-TCPXO"]
        RDMA["GCP_GPUDIRECT_RDMA<br/>A4/A3 Ultra<br/>GPUDirect-RDMA"]
        NEBIUS["NEBIUS<br/>InfiniBand<br/>mlx5 devices"]
        COREWEAVE["COREWEAVE<br/>InfiniBand<br/>ibp devices"]
        AWS_EFA["AWS_EFA<br/>EKS/HyperPod<br/>Elastic Fabric Adapter"]
        OCI_ROCE["OCI_ROCE<br/>Oracle Bare-Metal<br/>RoCEv2 over Mellanox"]
        NONE["NONE<br/>Standard networking"]
    end
    
    subgraph "Capabilities"
        SupportsHP["supports_high_performance_networking()"]
        SupportsGPUDirect["supports_gpu_direct()"]
        RequiresIPC["requires_ipc_lock_capability()"]
        RequiresDaemon["requires_tcpxo_daemon()"]
    end
    
    TCPX --> SupportsHP
    TCPXO --> SupportsHP
    RDMA --> SupportsHP
    NEBIUS --> SupportsHP
    COREWEAVE --> SupportsHP
    AWS_EFA --> SupportsHP
    OCI_ROCE --> SupportsHP
    
    TCPX --> SupportsGPUDirect
    TCPXO --> SupportsGPUDirect
    RDMA --> SupportsGPUDirect
    
    TCPX --> RequiresIPC
    TCPXO --> RequiresIPC
    RDMA --> RequiresIPC
    NEBIUS --> RequiresIPC
    COREWEAVE --> RequiresIPC
    AWS_EFA --> RequiresIPC
    OCI_ROCE --> RequiresIPC
    
    TCPXO --> RequiresDaemon
```

**Sources:** [sky/provision/kubernetes/utils.py:76-112](), [sky/provision/kubernetes/utils.py:147-164]()

### Network Type Detection

Network type detection occurs in the `Kubernetes` cloud class via the `_detect_network_type()` method:

```mermaid
sequenceDiagram
    participant Caller
    participant _detect_network_type
    participant detect_gpu_label_formatter
    participant get_kubernetes_node_info
    participant Config as "skypilot_config"
    
    Caller->>_detect_network_type: context, network_tier
    
    alt network_tier is specified
        _detect_network_type->>Config: get_effective_region_config<br/>("high_performance_network_type")
        Config-->>_detect_network_type: configured_type
        _detect_network_type-->>Caller: (configured_type, auto_detected=False)
    else no network_tier specified
        _detect_network_type->>detect_gpu_label_formatter: context
        detect_gpu_label_formatter-->>_detect_network_type: label_formatter
        
        alt label_formatter is GKELabelFormatter
            _detect_network_type->>get_kubernetes_node_info: context
            get_kubernetes_node_info-->>_detect_network_type: node_info
            
            _detect_network_type->>_detect_network_type: Check instance types<br/>for A3/A4 patterns
            
            alt A3 High instances found
                _detect_network_type-->>Caller: (GCP_TCPX, auto_detected=True)
            else A3 Mega instances found
                _detect_network_type-->>Caller: (GCP_TCPXO, auto_detected=True)
            else A4/A3 Ultra instances found
                _detect_network_type-->>Caller: (GCP_GPUDIRECT_RDMA, auto_detected=True)
            end
        else label_formatter is CoreWeaveLabelFormatter
            _detect_network_type-->>Caller: (COREWEAVE, auto_detected=True)
        else Other formatters
            _detect_network_type-->>Caller: (NONE, auto_detected=True)
        end
    end
```

**Sources:** [sky/clouds/kubernetes.py:657-756]()

The detection logic [sky/clouds/kubernetes.py:657-756]():

1. **Check explicit configuration**: If `network_tier` is set via resources or config, use the configured `high_performance_network_type` [sky/clouds/kubernetes.py:680-684]().
2. **Auto-detect from GPU labels**: 
   - For GKE clusters with `GKELabelFormatter`, examine node instance types [sky/clouds/kubernetes.py:706-724]():
     - Match `a3-highgpu` → `GCP_TCPX`
     - Match `a3-megagpu` → `GCP_TCPXO`
     - Match `a3-ultragpu` or `a4-ultragpu` → `GCP_GPUDIRECT_RDMA`
   - For CoreWeave clusters with `CoreWeaveLabelFormatter` → `COREWEAVE` [sky/clouds/kubernetes.py:743-745]().
   - For AWS, check for `vpc.amazonaws.com/efa` resource key → `AWS_EFA` [sky/clouds/kubernetes.py:49]().
3. **Default to NONE** for standard clusters.

### Network Environment Variables

Each network type provides specific environment variables via `get_network_env_vars()` [sky/provision/kubernetes/utils.py:120-170]():

| Network Type | Environment Variables | Purpose |
|--------------|----------------------|---------|
| `NEBIUS` / `TOGETHER` | `NCCL_IB_HCA=mlx5`<br/>`UCX_NET_DEVICES=mlx5_0:1,...,mlx5_7:1` | Configure NCCL and UCX for InfiniBand with mlx5 devices |
| `COREWEAVE` | `NCCL_SOCKET_IFNAME=eth0`<br/>`NCCL_IB_HCA=ibp`<br/>`UCX_TLS=tcp`<br/>`UCX_NET_DEVICES=eth0` | Configure NCCL for InfiniBand with ibp devices, restrict UCX to TCP |
| `AWS_EFA` | `FI_PROVIDER=efa` | Set Libfabric provider to EFA |
| `OCI_ROCE` | `NCCL_IB_HCA=mlx5`<br/>`NCCL_IB_GID_INDEX=3`<br/>`NCCL_IB_TC=41`<br/>`NCCL_SOCKET_IFNAME=eth0` | Configure NCCL for OCI bare-metal GPU shapes (RoCEv2) |

**Sources:** [sky/provision/kubernetes/utils.py:120-170]()

### Pod Configuration with High-Performance Networking

The network configuration is applied to pods through the Ray cluster template [sky/templates/kubernetes-ray.yml.j2]():

```mermaid
graph TB
    subgraph "Template Generation"
        NetworkType["k8s_network_type<br/>KubernetesHighPerformanceNetworkType"]
        Template["kubernetes-ray.yml.j2"]
        PodSpec["Pod Spec"]
    end
    
    subgraph "Pod Security"
        Capabilities["securityContext:<br/>capabilities.add: [IPC_LOCK]"]
        Note1["Required for GPUDirect<br/>and InfiniBand"]
    end
    
    subgraph "Environment Variables"
        EnvVars["env:<br/>- name: NCCL_IB_HCA<br/>- name: UCX_NET_DEVICES<br/>etc."]
        GetEnvVars["k8s_network_type.get_network_env_vars()"]
    end
    
    subgraph "Sidecars"
        TCPXODaemon["TCPXO Daemon Container"]
        Condition["if k8s_network_type.requires_tcpxo_daemon()"]
    end
    
    subgraph "Host Network"
        HostNetwork["hostNetwork: true"]
        DNSPolicy["dnsPolicy: ClusterFirstWithHostNet"]
    end
    
    NetworkType --> Template
    Template --> PodSpec
    
    NetworkType --> Capabilities
    NetworkType --> GetEnvVars
    NetworkType --> Condition
    
    Capabilities --> PodSpec
    GetEnvVars --> EnvVars
    EnvVars --> PodSpec
    Condition --> TCPXODaemon
    TCPXODaemon --> PodSpec
    
    HostNetwork --> PodSpec
    DNSPolicy --> PodSpec
```

**Sources:** [sky/templates/kubernetes-ray.yml.j2:285-442](), [sky/provision/kubernetes/utils.py:120-170]()

#### IPC_LOCK Capability

All high-performance network types require the `IPC_LOCK` capability [sky/templates/kubernetes-ray.yml.j2:391-394]():

```yaml
securityContext:
  capabilities:
    add:
      - IPC_LOCK  # Required for GPUDirect and InfiniBand
```

This is checked via `requires_ipc_lock_capability()` [sky/provision/kubernetes/utils.py:186-188]().

**Sources:** [sky/provision/kubernetes/utils.py:186-188](), [sky/templates/kubernetes-ray.yml.j2:391-394]()

#### TCPXO Daemon Sidecar

For `GCP_TCPXO` network type (A3 Mega instances), a TCPXO daemon sidecar container is automatically injected [sky/templates/kubernetes-ray.yml.j2:427-442]():

```yaml
{% if k8s_network_type.requires_tcpxo_daemon() %}
- name: tcpxo-daemon
  image: us-docker.pkg.dev/gce-ai-infra/gpudirect-tcpxo/tcpgpudmarxd-dev:v1.0.9
  command: ["/bin/sh", "-c"]
  args: ["/tcpgpudmarxd/build/app/tcpgpudmarxd"]
  securityContext:
    privileged: true
```

**Sources:** [sky/templates/kubernetes-ray.yml.j2:427-442](), [sky/provision/kubernetes/utils.py:190-192]()

#### Host Network Mode

High-performance networking pods use host network mode with special DNS configuration [sky/templates/kubernetes-ray.yml.j2:356-358]():

```yaml
hostNetwork: true  # Required for high-performance networking
dnsPolicy: ClusterFirstWithHostNet  # Allow pod to resolve k8s services
```

**Sources:** [sky/templates/kubernetes-ray.yml.j2:356-358]()

---

## Integration with Resource Management

### GPU Discovery and Catalog

The GPU detection system integrates with SkyPilot's resource catalog through `get_kubernetes_node_info()` [sky/provision/kubernetes/utils.py:1223-1397]():

```mermaid
graph TB
    subgraph "Catalog Logic"
        GetNodeInfo["get_kubernetes_node_info()<br/>[utils.py:1223-1397]"]
        GetNodes["get_kubernetes_nodes()"]
        GetAllocated["get_allocated_resources_by_node()"]
    end
    
    subgraph "Data Structures"
        Nodes["V1Node List"]
        AllocMap["Node Allocation Map"]
        NodesInfo["KubernetesNodesInfo<br/>[models.py:91-101]"]
    end
    
    subgraph "Node Details"
        LabelDetect["GPULabelFormatter.get_accelerator_from_label_value()"]
        ResourceKey["get_gpu_resource_key()"]
    end
    
    GetNodeInfo --> GetNodes
    GetNodeInfo --> GetAllocated
    GetNodes --> Nodes
    GetAllocated --> AllocMap
    
    Nodes --> LabelDetect
    AllocMap --> NodesInfo
    LabelDetect --> NodesInfo
    ResourceKey --> NodesInfo
```

**Sources:** [sky/provision/kubernetes/utils.py:1223-1397](), [sky/models.py:91-101]()

#### Node Information Structure

The `get_kubernetes_node_info()` function [sky/provision/kubernetes/utils.py:1223-1397]() returns a `KubernetesNodesInfo` object containing:

- **`node_info_dict`**: Mapping of node names to `KubernetesNodeInfo` objects [sky/models.py:62-73]()
- **`hint`**: Additional information string (e.g., multi-host TPU warnings) [sky/provision/kubernetes/utils.py:1383-1389]()

Each `KubernetesNodeInfo` includes:
- `name`: Node identifier
- `accelerator_type`: Detected GPU/TPU type (uppercase, e.g., "A100-80GB")
- `total`: Total resources (`accelerator_count`, CPU, memory) [sky/provision/kubernetes/utils.py:181-184]()
- `free`: Available resources (`accelerators_available`, CPU, memory)
- `ip_address`: Node IP (external preferred, internal fallback)
- `is_ready`: Node readiness status

**Sources:** [sky/models.py:62-101](), [sky/provision/kubernetes/utils.py:1223-1397]()

---

## Configuration

### User Configuration for Network Type

Users can explicitly configure the high-performance network type in `~/.sky/config.yaml` [docs/source/reference/config.rst:69-114]():

```yaml
kubernetes:
  context_configs:
    my-gke-a3-cluster:
      high_performance_network_type: gcp_tcpxo
    my-nebius-cluster:
      high_performance_network_type: nebius
```

This configuration is retrieved via `skypilot_config.get_effective_region_config()` during network type detection [sky/clouds/kubernetes.py:680-684]().

**Sources:** [sky/clouds/kubernetes.py:680-684](), [docs/source/reference/config.rst:69-114]()

### Resource Specification

Users can request high-performance networking in task YAML:

```yaml
resources:
  cloud: kubernetes
  network_tier: high  # Trigger high-performance network detection
  accelerators: H100:8
```

The `network_tier` field is processed during resource setup and triggers network type detection if set to a non-standard value [sky/utils/schemas.py:194-203]().

**Sources:** [sky/utils/schemas.py:194-203]()

---

## Testing and Validation

### Unit Tests

The GPU detection system is tested in [tests/unit_tests/kubernetes/test_kubernetes_utils.py]():

- **`test_get_kubernetes_node_info()`** [tests/unit_tests/kubernetes/test_kubernetes_utils.py:36-203](): Tests node info retrieval with GPU/TPU nodes, permission handling, multi-host TPU exclusion, CPU-only nodes, and mixed clusters.
- **Label formatter validation**: Each formatter's `validate_label_value()` method ensures label values match expected formats [sky/provision/kubernetes/utils.py:410-421]().

**Sources:** [tests/unit_tests/kubernetes/test_kubernetes_utils.py:36-203](), [sky/provision/kubernetes/utils.py:410-421]()

### Error Handling

The system includes robust error handling:

- **API unreachability**: `KubeAPIUnreachableError` raised when Kubernetes API is unreachable [sky/provision/kubernetes/utils.py:27-33]().
- **Invalid labels**: Logged with warnings but don't stop detection [sky/provision/kubernetes/utils.py:764-769]().
- **Missing permissions**: GPU availability reported as -1 when pod listing fails [sky/provision/kubernetes/utils.py:1370-1377]().
- **Multi-host TPUs**: Automatically filtered with hint message [sky/provision/kubernetes/utils.py:1383-1389]().

**Sources:** [sky/provision/kubernetes/utils.py:27-33](), [sky/provision/kubernetes/utils.py:764-769](), [sky/provision/kubernetes/utils.py:1370-1389]()

---

# Page: Helm Chart Deployment

# Helm Chart Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [charts/skypilot/templates/_helpers.tpl](charts/skypilot/templates/_helpers.tpl)
- [charts/skypilot/templates/api-configmap.yaml](charts/skypilot/templates/api-configmap.yaml)
- [charts/skypilot/templates/api-deployment.yaml](charts/skypilot/templates/api-deployment.yaml)
- [charts/skypilot/templates/api-service.yaml](charts/skypilot/templates/api-service.yaml)
- [charts/skypilot/templates/auth.yaml](charts/skypilot/templates/auth.yaml)
- [charts/skypilot/templates/ingress.yaml](charts/skypilot/templates/ingress.yaml)
- [charts/skypilot/templates/oauth2-proxy-deployment.yaml](charts/skypilot/templates/oauth2-proxy-deployment.yaml)
- [charts/skypilot/templates/oauth2-proxy-ingress.yaml](charts/skypilot/templates/oauth2-proxy-ingress.yaml)
- [charts/skypilot/templates/oauth2-proxy-redis.yaml](charts/skypilot/templates/oauth2-proxy-redis.yaml)
- [charts/skypilot/templates/oauth2-proxy-service.yaml](charts/skypilot/templates/oauth2-proxy-service.yaml)
- [charts/skypilot/templates/pvc.yaml](charts/skypilot/templates/pvc.yaml)
- [charts/skypilot/templates/rbac.yaml](charts/skypilot/templates/rbac.yaml)
- [charts/skypilot/templates/system-rbac.yaml](charts/skypilot/templates/system-rbac.yaml)
- [charts/skypilot/tests/deployment_test.yaml](charts/skypilot/tests/deployment_test.yaml)
- [charts/skypilot/tests/fixtures/oauth2-scheduling-values.yaml](charts/skypilot/tests/fixtures/oauth2-scheduling-values.yaml)
- [charts/skypilot/tests/ingress_test.yaml](charts/skypilot/tests/ingress_test.yaml)
- [charts/skypilot/tests/oauth2_test.yaml](charts/skypilot/tests/oauth2_test.yaml)
- [charts/skypilot/values.schema.json](charts/skypilot/values.schema.json)
- [charts/skypilot/values.yaml](charts/skypilot/values.yaml)
- [docs/source/cloud-setup/cloud-permissions/kubernetes.rst](docs/source/cloud-setup/cloud-permissions/kubernetes.rst)
- [docs/source/reference/api-server/api-server-admin-deploy.rst](docs/source/reference/api-server/api-server-admin-deploy.rst)
- [docs/source/reference/api-server/api-server-upgrade.rst](docs/source/reference/api-server/api-server-upgrade.rst)
- [docs/source/reference/api-server/helm-values-spec.rst](docs/source/reference/api-server/helm-values-spec.rst)
- [docs/source/reference/kubernetes/index.rst](docs/source/reference/kubernetes/index.rst)
- [docs/source/reference/kubernetes/kubernetes-deployment.rst](docs/source/reference/kubernetes/kubernetes-deployment.rst)
- [docs/source/reference/kubernetes/kubernetes-getting-started.rst](docs/source/reference/kubernetes/kubernetes-getting-started.rst)
- [docs/source/reference/kubernetes/kubernetes-ports.rst](docs/source/reference/kubernetes/kubernetes-ports.rst)
- [docs/source/reference/kubernetes/kubernetes-setup.rst](docs/source/reference/kubernetes/kubernetes-setup.rst)
- [docs/source/reference/kubernetes/multi-kubernetes.rst](docs/source/reference/kubernetes/multi-kubernetes.rst)
- [docs/source/reference/volumes.rst](docs/source/reference/volumes.rst)
- [docs/source/reservations/existing-machines.rst](docs/source/reservations/existing-machines.rst)
- [examples/k8s_cloud_deploy/README.md](examples/k8s_cloud_deploy/README.md)
- [sky/dashboard/public/favicon.ico](sky/dashboard/public/favicon.ico)
- [sky/dashboard/src/components/elements/modals.jsx](sky/dashboard/src/components/elements/modals.jsx)
- [sky/utils/kubernetes/generate_kubeconfig.sh](sky/utils/kubernetes/generate_kubeconfig.sh)
- [tests/test_yamls/pvc_volume.yaml](tests/test_yamls/pvc_volume.yaml)
- [tests/unit_tests/test_sky/provision/test_k8s_autostop_event.py](tests/unit_tests/test_sky/provision/test_k8s_autostop_event.py)

</details>



This page documents the Helm chart for deploying the SkyPilot API server on Kubernetes. The chart packages all necessary components including the API server deployment, ingress controller, authentication proxies, storage configuration, and RBAC policies.

## Chart Overview

The SkyPilot Helm chart (`charts/skypilot/`) deploys a production-ready API server environment with the following components:

| Component | Purpose | Template File |
|-----------|---------|---------------|
| API Server | Main SkyPilot API server deployment | [charts/skypilot/templates/api-deployment.yaml:68-68]() |
| Ingress Controller | nginx-ingress for external access | [docs/source/reference/api-server/api-server-admin-deploy.rst:74-74]() |
| API Ingress | Routes traffic to API server | [charts/skypilot/templates/ingress.yaml:12-12]() |
| Storage | PersistentVolumeClaim for state | [charts/skypilot/templates/pvc.yaml:1-5]() |
| RBAC | ServiceAccount, Roles, ClusterRoles | [charts/skypilot/templates/rbac.yaml:1-5]() |
| OAuth2 Proxy | Optional authentication proxy | [charts/skypilot/templates/oauth2-proxy-deployment.yaml:49-49]() |

The chart is published to `https://helm.skypilot.co` and supports stable releases (`skypilot/skypilot`) and nightly builds (`skypilot/skypilot-nightly`) [docs/source/reference/api-server/api-server-admin-deploy.rst:44-57]().

**Sources:** [charts/skypilot/values.yaml:18-21](), [docs/source/reference/api-server/api-server-admin-deploy.rst:43-61]()

## Chart Architecture

The following diagram illustrates the relationship between Helm templates and the generated Kubernetes resources.

### Template to Resource Mapping
```mermaid
graph TB
    subgraph "Helm Chart: skypilot"
        Values["values.yaml<br/>Configuration"]
        
        subgraph "Core Templates"
            APIDeployment["api-deployment.yaml<br/>Deployment: skypilot-api-server"]
            APIService["api-service.yaml<br/>Service: skypilot-api-service"]
            Ingress["ingress.yaml<br/>Ingress: skypilot-ingress"]
            PVC["pvc.yaml<br/>PVC: skypilot-state"]
        end
        
        subgraph "RBAC Templates"
            SA["rbac.yaml<br/>ServiceAccount: skypilot-api-sa"]
            Role["rbac.yaml<br/>Role: skypilot-api-role"]
            ClusterRole["rbac.yaml<br/>ClusterRole: skypilot-api-role"]
        end
        
        subgraph "Auth Templates"
            OAuth2["oauth2-proxy-deployment.yaml<br/>Deployment: skypilot-oauth2-proxy"]
            OAuth2Svc["oauth2-proxy-service.yaml<br/>Service: skypilot-oauth2-proxy"]
            Redis["oauth2-proxy-redis.yaml<br/>Deployment: oauth2-proxy-redis"]
        end
    end
    
    Values --> APIDeployment
    Values --> Ingress
    APIDeployment --> SA
    APIDeployment --> PVC
    Ingress --> APIService
    APIService --> APIDeployment
    
    subgraph "Logic Entities"
        CheckRes["skypilot.checkResources"]
        ImgRes["common.image"]
        AuthCheck["skypilot.enableBasicAuthInAPIServer"]
    end
    
    Values --> CheckRes
    Values --> ImgRes
    CheckRes --> APIDeployment
    ImgRes --> APIDeployment
```
**Sources:** [charts/skypilot/templates/api-deployment.yaml:1-50](), [charts/skypilot/templates/ingress.yaml:1-20](), [charts/skypilot/templates/rbac.yaml:1-20](), [charts/skypilot/templates/_helpers.tpl:1-56]()

## Configuration System

The chart uses a hierarchical configuration system defined in `values.yaml` and validated by `values.schema.json` [charts/skypilot/values.schema.json:1-4]().

### Key Configuration Values

| Value Path | Default | Purpose |
|------------|---------|---------|
| `apiService.image` | `berkeleyskypilot/skypilot-nightly:latest` | Docker image for API server [charts/skypilot/values.yaml:21-21]() |
| `apiService.upgradeStrategy` | `Recreate` | Strategy for updates (Recreate or RollingUpdate) [charts/skypilot/values.yaml:42-42]() |
| `apiService.terminationGracePeriodSeconds` | `60` | Wait time for active requests during shutdown [charts/skypilot/values.yaml:83-83]() |
| `apiService.dbConnectionSecretName` | `null` | External DB for RollingUpdate/Multi-replica [charts/skypilot/values.yaml:138-138]() |
| `storage.enabled` | `true` | Enable persistent storage for state [charts/skypilot/values.yaml:263-263]() |
| `ingress.authCredentials` | `null` | Basic auth string for ingress [docs/source/reference/api-server/api-server-admin-deploy.rst:60-60]() |

**Sources:** [charts/skypilot/values.yaml:18-150](), [docs/source/reference/api-server/helm-values-spec.rst:32-105](), [charts/skypilot/values.schema.json:5-191]()

## API Server Deployment

The API server deployment is the core component, handling task orchestration across clouds.

### Deployment Logic and Environment
The `api-deployment.yaml` template configures the container environment based on provided cloud credentials and authentication settings.

```mermaid
graph LR
    subgraph "Container: skypilot-api"
        Proc["sky api start --foreground"]
        
        subgraph "Env Vars"
            DB_URI["SKYPILOT_DB_CONNECTION_URI"]
            AUTH_HEADER["SKYPILOT_AUTH_USER_HEADER"]
            GRACE["SKYPILOT_GRACE_PERIOD_SECONDS"]
            KUBE_NS["SKYPILOT_IN_CLUSTER_NAMESPACE"]
            DEV_MODE["SKYPILOT_DEV"]
        end
    end
    
    subgraph "Volumes"
        StateVol["state-volume<br/>/root/.sky"]
        KubeVol["kube-config<br/>/root/.kube"]
        SSHVol["skypilot-ssh-identity<br/>/var/skypilot/ssh_keys"]
    end
    
    Values["Values.apiService"] --> DB_URI
    Values --> AUTH_HEADER
    Values --> GRACE
    Values --> DEV_MODE
    StateVol --> Proc
    KubeVol --> Proc
```
**Sources:** [charts/skypilot/templates/api-deployment.yaml:103-165](), [charts/skypilot/templates/api-deployment.yaml:258-300]()

### Upgrade Strategies
The chart supports two strategies for pod updates:

1.  **Recreate** (Default): Deletes the existing pod before starting a new one. Recommended for standard deployments using SQLite [charts/skypilot/templates/api-deployment.yaml:26-28]().
2.  **RollingUpdate**: Provides zero-downtime updates.
    *   **Requirement**: Must configure an external database via `apiService.dbConnectionSecretName` or `apiService.dbConnectionString` [charts/skypilot/templates/api-deployment.yaml:11-13]().
    *   **Requirement**: If storage is enabled, `storage.accessMode` must be `ReadWriteMany` [charts/skypilot/templates/api-deployment.yaml:14-16]().
    *   **Mechanism**: Passes the Pod UID as `SKYPILOT_APISERVER_UUID` to the container [charts/skypilot/templates/api-deployment.yaml:157-161]().
    *   **Tuning**: Administrators can configure `maxSurge` and `maxUnavailable` (e.g., set `maxSurge: 0` for resource-constrained nodes) [charts/skypilot/values.yaml:47-55]().

**Sources:** [charts/skypilot/templates/api-deployment.yaml:10-25](), [charts/skypilot/values.yaml:35-55]()

## Authentication Mechanisms

SkyPilot supports multiple authentication layers to secure the API server.

### Ingress Basic Auth
Configured via `ingress.authCredentials` or `ingress.authSecret`. This uses Nginx basic auth annotations [charts/skypilot/templates/ingress.yaml:52-56]().

### API Server User Management
If `apiService.enableUserManagement` is true, basic auth is handled within the API server application itself. This requires setting `initialBasicAuthCredentials` [charts/skypilot/values.yaml:63-73]().

### OAuth2 Proxy
SkyPilot can integrate with OIDC providers via an OAuth2 proxy.
*   **Legacy/Ingress Mode**: Configured under `ingress.oauth2-proxy` [charts/skypilot/templates/ingress.yaml:35-40]().
*   **New Mode**: Configured under `auth.oauth` [charts/skypilot/templates/oauth2-proxy-deployment.yaml:2-3]().
*   **Logic**: If OAuth is enabled, the proxy deployment is created and the ingress routes `/oauth2` to the proxy service [charts/skypilot/templates/ingress.yaml:102-110]().
*   **Bearer Tokens**: The ingress is configured to skip OAuth2 authentication for requests with a `Bearer sky_...` token, which are validated by the API server [charts/skypilot/templates/ingress.yaml:42-50]().

**Sources:** [charts/skypilot/templates/ingress.yaml:35-56](), [charts/skypilot/templates/oauth2-proxy-deployment.yaml:1-15](), [charts/skypilot/templates/_helpers.tpl:129-158]()

## Cloud Credentials and Kubernetes Integration

The API server needs credentials to provision resources on various clouds.

### Kubernetes Credentials
The server can use its own cluster or external clusters:
*   **In-Cluster**: Set `kubernetesCredentials.useApiServerCluster=true`. This mounts the ServiceAccount token [charts/skypilot/templates/api-deployment.yaml:55-55]().
*   **External Kubeconfig**: Set `kubernetesCredentials.useKubeconfig=true`. The secret containing the config is mounted to `/root/.kube` [charts/skypilot/tests/deployment_test.yaml:6-14]().
*   **Merged Config**: If both `useKubeconfig` and `apiService.sshNodePools` are enabled, the `KUBECONFIG` environment variable is set to merge paths: `/root/.kube/config:/var/skypilot/kubeconfig/config` [charts/skypilot/templates/api-deployment.yaml:134-137]().

### Cloud Providers (AWS, GCP, etc.)
Credentials are typically injected via init containers or direct volume mounts:
*   **GCP**: Environment variable `GOOGLE_APPLICATION_CREDENTIALS` is set to `/root/gcp-cred.json` [charts/skypilot/templates/api-deployment.yaml:126-129]().
*   **AWS**: Configured via `awsCredentials` in `values.yaml` [charts/skypilot/tests/deployment_test.yaml:94-95]().

**Sources:** [charts/skypilot/templates/api-deployment.yaml:123-137](), [charts/skypilot/tests/deployment_test.yaml:6-54](), [charts/skypilot/values.yaml:130-137]()

## Resource Validation and Probes

The Helm chart includes helpers and probes to ensure the API server's health and readiness.

*   **Resource Validation**: The `skypilot.checkResources` helper ensures the API server has sufficient resources (at least 4 CPU cores and 8 GiB of memory) [charts/skypilot/templates/_helpers.tpl:29-32](). This can be bypassed by setting `apiService.skipResourceCheck=true` [charts/skypilot/values.yaml:208-209]().
*   **Liveness/Readiness Probes**: The container uses the `/api/health` endpoint on port 46580 [charts/skypilot/values.yaml:91-105]().
*   **Pre-deploy Hook**: A configurable script can run before the API server starts, useful for installing admin policies [charts/skypilot/values.yaml:24-34]().

**Sources:** [charts/skypilot/templates/_helpers.tpl:1-34](), [charts/skypilot/values.yaml:24-105]()

---

# Page: Managed Jobs and Services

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

# Page: Managed Jobs Overview

# Managed Jobs Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/examples/managed-jobs.rst](docs/source/examples/managed-jobs.rst)
- [docs/source/examples/spot-jobs.rst](docs/source/examples/spot-jobs.rst)
- [docs/source/reference/api.rst](docs/source/reference/api.rst)
- [docs/source/reference/async.rst](docs/source/reference/async.rst)
- [docs/source/reference/cli.rst](docs/source/reference/cli.rst)
- [docs/source/reference/faq.rst](docs/source/reference/faq.rst)
- [docs/source/running-jobs/environment-variables.rst](docs/source/running-jobs/environment-variables.rst)
- [docs/source/running-jobs/many-jobs.rst](docs/source/running-jobs/many-jobs.rst)
- [docs/source/serving/autoscaling.rst](docs/source/serving/autoscaling.rst)
- [docs/source/serving/service-yaml-spec.rst](docs/source/serving/service-yaml-spec.rst)
- [docs/source/serving/sky-serve.rst](docs/source/serving/sky-serve.rst)
- [docs/source/serving/update.rst](docs/source/serving/update.rst)
- [examples/spot/bert_qa.yaml](examples/spot/bert_qa.yaml)
- [examples/spot_pipeline/bert_qa_train_eval.yaml](examples/spot_pipeline/bert_qa_train_eval.yaml)
- [sky/jobs/constants.py](sky/jobs/constants.py)
- [sky/jobs/controller.py](sky/jobs/controller.py)
- [sky/jobs/recovery_strategy.py](sky/jobs/recovery_strategy.py)
- [sky/jobs/runtime.py](sky/jobs/runtime.py)
- [sky/jobs/scheduler.py](sky/jobs/scheduler.py)
- [sky/jobs/server/core.py](sky/jobs/server/core.py)
- [sky/jobs/state.py](sky/jobs/state.py)
- [sky/jobs/utils.py](sky/jobs/utils.py)
- [sky/setup_files/MANIFEST.in](sky/setup_files/MANIFEST.in)
- [sky/skylet/LICENSE](sky/skylet/LICENSE)
- [sky/utils/db/migration_utils.py](sky/utils/db/migration_utils.py)
- [tests/smoke_tests/test_pools.py](tests/smoke_tests/test_pools.py)
- [tests/unit_tests/test_jobs_utils.py](tests/unit_tests/test_jobs_utils.py)
- [tests/unit_tests/test_serve_autoscaler.py](tests/unit_tests/test_serve_autoscaler.py)
- [tests/unit_tests/test_sky/jobs/test_utils.py](tests/unit_tests/test_sky/jobs/test_utils.py)
- [tests/unit_tests/test_sky/skylet/test_managed_jobs_service.py](tests/unit_tests/test_sky/skylet/test_managed_jobs_service.py)

</details>



## Purpose and Scope

This document introduces SkyPilot's managed jobs system, which provides fault-tolerant, long-running job execution with automatic recovery from failures and preemptions. Managed jobs differ from regular cluster jobs by continuously monitoring execution and automatically relaunching clusters when they are preempted or fail [docs/source/examples/managed-jobs.rst:8-10]().

This page covers:
- The managed jobs architecture and deployment modes (normal and consolidation)
- Database state tracking and job/task status enums
- High-level job lifecycle from submission to completion

For details on the job controller implementation and monitoring logic, see **5.2 Job Controller and Scheduler**. For recovery strategies and failure handling, see **5.3 Recovery Strategies and Failure Handling**.

**Sources:** [sky/jobs/utils.py:1-6](), [sky/jobs/controller.py:1-66](), [sky/jobs/state.py:1-12](), [docs/source/examples/managed-jobs.rst:1-12]()

---

## Managed Jobs Architecture

Managed jobs provide serverless-style execution where the system automatically handles cluster lifecycle, recovery from preemptions, and job monitoring [docs/source/examples/managed-jobs.rst:48-53](). Each managed job consists of one or more tasks (typically a chain DAG), and the system ensures the job runs to completion despite infrastructure failures [sky/jobs/controller.py:153-166]().

### Architecture: Code Entity Mapping

The following diagram maps high-level architectural components to their specific implementation classes and functions.

```mermaid
graph TB
    subgraph "Client Layer"
        CLI["sky jobs launch"]
        LaunchSDK["sky.jobs.server.core.launch()"]
    end
    
    subgraph "Persistence Layer"
        JobDB[("spot_jobs_db<br/>(SQLite/PostgreSQL)")]
        StateTable["job_info_table"]
        TaskTable["spot_table"]
    end
    
    subgraph "Orchestration Layer"
        Scheduler["sky.jobs.scheduler"]
        JobController["sky.jobs.controller.JobController"]
        Strategy["sky.jobs.recovery_strategy.StrategyExecutor"]
    end
    
    subgraph "Compute Layer"
        Backend["sky.backends.CloudVmRayBackend"]
        UserCluster["User Job Cluster"]
    end
    
    CLI --> LaunchSDK
    LaunchSDK --> JobDB
    JobDB -.-> StateTable
    JobDB -.-> TaskTable
    
    LaunchSDK --> Scheduler
    Scheduler --> JobController
    JobController --> Strategy
    Strategy --> Backend
    Backend --> UserCluster
    
    JobController -- "runtime.get_job_status()" --> UserCluster
```

**Architecture Overview and Code Mapping**

The system has two deployment modes:
1. **Normal Mode**: Jobs controller runs on a dedicated cluster (`sky-jobs-controller-*`) [sky/jobs/constants.py:8-11]().
2. **Consolidation Mode**: Jobs controller processes run directly on the API server [sky/jobs/utils.py:221-256]().

In both modes, each job is managed by a `JobController` instance that monitors execution, handles recovery via a `StrategyExecutor`, and updates state in the `spot_jobs_db` [sky/jobs/controller.py:153-166]().

**Sources:** [sky/jobs/utils.py:215-256](), [sky/jobs/controller.py:153-166](), [sky/jobs/state.py:70-162](), [sky/jobs/constants.py:8-11](), [sky/jobs/server/core.py:1-10]()

---

## Normal vs. Consolidation Mode

### Normal Mode

In normal mode, managed jobs run on a dedicated controller cluster launched on-demand. When `sky jobs launch` is invoked, SkyPilot:

1. Checks for an existing jobs controller cluster in `global_user_state` [sky/utils/controller_utils.py:128-159]().
2. If absent, launches a new cluster using the `JOBS_CONTROLLER_TEMPLATE` ([sky/templates/jobs-controller.yaml.j2]()) [sky/jobs/constants.py:8-10]().
3. Submits the job YAML and environment files to the controller cluster [sky/jobs/state.py:111-131]().
4. The controller cluster starts a `JobController` process to monitor the job [sky/jobs/scheduler.py:155-180]().

The controller cluster is configured with:
- **Resources**: 4+ CPUs, 4x memory, 50GB disk (see `CONTROLLER_RESOURCES` in [sky/jobs/constants.py:43-47]()).
- **Autostop**: 10 minutes idle by default (see `CONTROLLER_AUTOSTOP` in [sky/jobs/constants.py:51-54]()).
- **Cluster name**: Managed via `common.JOB_CONTROLLER_NAME` [sky/utils/controller_utils.py:131]().

**Sources:** [sky/jobs/constants.py:8-54](), [sky/jobs/scheduler.py:155-180](), [sky/utils/controller_utils.py:128-159]()

### Consolidation Mode

Consolidation mode runs job controller processes directly on the API server. This eliminates the overhead of a separate cluster and is optimized for Kubernetes deployments [sky/jobs/utils.py:221-256]().

Consolidation mode is enabled via `~/.sky/config.yaml`:
```yaml
jobs:
  controller:
    consolidation_mode: true
```

**Activation Logic:**
The system uses a signal file `JOBS_CONSOLIDATION_RELOADED_SIGNAL_FILE` (`~/.sky/.jobs_controller_consolidation_reloaded_signal`) to ensure the API server has been restarted after the config change [sky/jobs/constants.py:38-39](). The function `is_consolidation_mode()` returns `True` only if both the config is set and the signal file exists [sky/jobs/utils.py:221-256]().

**Sources:** [sky/jobs/utils.py:215-256](), [sky/jobs/constants.py:23-39]()

---

## Database State Tracking

Managed jobs persist state in the `spot_jobs_db` database, managed via SQLAlchemy and Alembic migrations [sky/jobs/state.py:58-162](), [sky/utils/db/migration_utils.py:36-38]().

### Database Schema

**`job_info` table** - High-level job metadata [sky/jobs/state.py:111-162]():
- `spot_job_id` (PK): Unique job identifier.
- `schedule_state`: Scheduler state (see `ManagedJobScheduleState`).
- `controller_pid`: Process ID of the `JobController`.
- `dag_yaml_content`: The serialized job definition [sky/jobs/state.py:127]().
- `current_cluster_name`: The name of the cluster currently running the job [sky/jobs/state.py:152]().

**`spot` table** - Granular task status [sky/jobs/state.py:70-109]():
- `job_id` (PK): Unique identifier for the task entry.
- `spot_job_id`: Foreign key to `job_info`.
- `status`: Current execution status (see `ManagedJobStatus`).
- `recovery_count`: Number of times this task has been restarted [sky/jobs/state.py:91]().
- `failure_reason`: Textual description of why a task failed [sky/jobs/state.py:93]().

**Sources:** [sky/jobs/state.py:70-162](), [sky/utils/db/migration_utils.py:36-38]()

### Status Enums

#### ManagedJobStatus
Represents the task execution state. These are typically stored as strings in the `status` column of the `spot` table [sky/jobs/state.py:84]().

| Status | Description |
|--------|-------------|
| `PENDING` | Task is in the queue, waiting for resources. |
| `STARTING` | Cluster is being provisioned. |
| `RUNNING` | User code is executing on the cluster. |
| `RECOVERING` | Preemption detected; system is relaunching. |
| `SUCCEEDED` | Task finished with exit code 0. |
| `FAILED` | Task finished with non-zero exit code. |

#### ManagedJobScheduleState
Represents the scheduler's internal state for a job, stored in the `schedule_state` column of `job_info` [sky/jobs/state.py:119]().

| State | Description |
|-------|-------------|
| `WAITING` | Job is admitted to the scheduler queue. |
| `LAUNCHING` | Controller is actively running `sky.launch`. |
| `ALIVE` | Controller process is running. |
| `DONE` | Job has reached a terminal state. |

**Sources:** [sky/jobs/state.py:70-162](), [sky/jobs/scheduler.py:29-32]()

---

## Job Lifecycle and Data Flow

The lifecycle of a managed job involves transitioning from the user's local environment to the jobs controller, and finally to a provisioned worker cluster.

```mermaid
sequenceDiagram
    participant User as User (CLI/SDK)
    participant DB as spot_jobs_db
    participant Sched as scheduler.py
    participant Ctrl as controller.JobController
    participant Strat as recovery_strategy.StrategyExecutor
    participant Cluster as Worker Cluster
    
    User->>DB: Submit Job (INSERT job_info)
    User->>Sched: scheduler.maybe_schedule_next_jobs()
    Sched->>DB: Set schedule_state WAITING
    
    loop Scheduling Loop
        Sched->>Sched: maybe_start_controllers()
        Sched->>Ctrl: Spawn Process (controller.py)
    end
    
    Ctrl->>DB: Set status STARTING
    Ctrl->>Strat: StrategyExecutor.launch()
    Strat->>Cluster: provision & setup
    
    loop Monitoring Loop
        Ctrl->>Cluster: runtime.get_job_status()
        alt Preempted
            Ctrl->>DB: Set status RECOVERING
            Ctrl->>Strat: StrategyExecutor.recover()
        else Completed
            Ctrl->>DB: Set status SUCCEEDED/FAILED
        end
    end
    
    Ctrl->>Cluster: terminate_cluster()
    Ctrl->>Sched: maybe_schedule_next_jobs()
    Sched->>DB: Set schedule_state DONE
```

**Managed Job Lifecycle Sequence**

### Key Implementation Entities

- **`JobController`**: The central coordinator for a single job [sky/jobs/controller.py:153-166](). It runs a loop that checks job status every `JOB_STATUS_CHECK_GAP_SECONDS` (15s) [sky/jobs/utils.py:87]().
- **`StrategyExecutor`**: Encapsulates the logic for launching and recovering clusters [sky/jobs/recovery_strategy.py:61-121](). It handles `max_restarts_on_errors` and `recover_on_exit_codes` [sky/jobs/recovery_strategy.py:111-112]().
- **`scheduler`**: Manages the global queue of jobs. It limits concurrent launches based on CPU/Memory availability to prevent overloading the controller [sky/jobs/scheduler.py:16-28]().
- **`terminate_cluster`**: A robust utility that handles cluster teardown with exponential backoff retries to ensure resources are not leaked [sky/jobs/utils.py:157-200]().

**Sources:** [sky/jobs/controller.py:153-166](), [sky/jobs/recovery_strategy.py:61-121](), [sky/jobs/scheduler.py:1-42](), [sky/jobs/utils.py:87-200]()

---

# Page: Job Controller and Scheduler

# Job Controller and Scheduler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/plugin/README.md](examples/plugin/README.md)
- [examples/plugin/example_plugin/__init__.py](examples/plugin/example_plugin/__init__.py)
- [examples/plugin/example_plugin/plugin.py](examples/plugin/example_plugin/plugin.py)
- [examples/plugin/plugins.yaml](examples/plugin/plugins.yaml)
- [examples/plugin/pyproject.toml](examples/plugin/pyproject.toml)
- [examples/plugin/remote_plugin.yaml](examples/plugin/remote_plugin.yaml)
- [sky/jobs/constants.py](sky/jobs/constants.py)
- [sky/jobs/controller.py](sky/jobs/controller.py)
- [sky/jobs/managed_job_refresh_thread.py](sky/jobs/managed_job_refresh_thread.py)
- [sky/jobs/recovery_strategy.py](sky/jobs/recovery_strategy.py)
- [sky/jobs/runtime.py](sky/jobs/runtime.py)
- [sky/jobs/scheduler.py](sky/jobs/scheduler.py)
- [sky/jobs/server/core.py](sky/jobs/server/core.py)
- [sky/jobs/state.py](sky/jobs/state.py)
- [sky/jobs/utils.py](sky/jobs/utils.py)
- [sky/server/daemons.py](sky/server/daemons.py)
- [sky/server/plugin_utils.py](sky/server/plugin_utils.py)
- [sky/templates/jobs-controller.yaml.j2](sky/templates/jobs-controller.yaml.j2)
- [sky/templates/sky-serve-controller.yaml.j2](sky/templates/sky-serve-controller.yaml.j2)
- [sky/utils/db/migration_utils.py](sky/utils/db/migration_utils.py)
- [sky/utils/locks.py](sky/utils/locks.py)
- [tests/smoke_tests/test_plugin.py](tests/smoke_tests/test_plugin.py)
- [tests/unit_tests/test_jobs_utils.py](tests/unit_tests/test_jobs_utils.py)
- [tests/unit_tests/test_sky/jobs/test_managed_job_refresh_thread.py](tests/unit_tests/test_sky/jobs/test_managed_job_refresh_thread.py)
- [tests/unit_tests/test_sky/jobs/test_scheduler.py](tests/unit_tests/test_sky/jobs/test_scheduler.py)
- [tests/unit_tests/test_sky/jobs/test_utils.py](tests/unit_tests/test_sky/jobs/test_utils.py)
- [tests/unit_tests/test_sky/server/test_daemons.py](tests/unit_tests/test_sky/server/test_daemons.py)
- [tests/unit_tests/test_sky/server/test_plugin_utils.py](tests/unit_tests/test_sky/server/test_plugin_utils.py)
- [tests/unit_tests/test_sky/skylet/test_managed_jobs_service.py](tests/unit_tests/test_sky/skylet/test_managed_jobs_service.py)
- [tests/unit_tests/test_sky/utils/test_locks.py](tests/unit_tests/test_sky/utils/test_locks.py)

</details>



## Purpose and Scope

This page documents the job controller and scheduler subsystems that manage the lifecycle of individual managed jobs. It covers how job controller processes are spawned, how the scheduler decides when jobs can launch, and how state transitions are coordinated between the job execution state and the scheduler's view of resource allocation.

For an overview of the managed jobs system and user-facing APIs, see [Managed Jobs Overview](#5.1). For details on how jobs recover from failures and preemptions, see [Recovery Strategies and Failure Handling](#5.3).

**Sources:** [sky/jobs/controller.py:1-2]() [], [sky/jobs/scheduler.py:1-42]() []

## Architecture Overview

The job controller and scheduler work together to execute managed jobs while respecting resource constraints:

### Managed Job Component Interaction
Title: "Managed Job Component Interaction"
```mermaid
graph TB
    subgraph "Job Submission"
        User["User: sky jobs launch"]
        LaunchFunc["sky.jobs.server.core.launch()"]
        SubmitJob["scheduler.submit_job()"]
    end
    
    subgraph "Scheduler State Management"
        JobInfoTable["job_info table<br/>schedule_state column"]
        SchedulerLogic["Scheduler Logic<br/>maybe_start_controllers()"]
        ControllerPIDFile["~/.sky/job_controller_pid<br/>PID tracking file"]
    end
    
    subgraph "Controller Process"
        ControllerProc["Controller Process<br/>python -m sky.jobs.controller"]
        JobController["JobController instance<br/>for job_id"]
        StrategyExecutor["recovery_strategy.StrategyExecutor"]
    end
    
    subgraph "Task Execution"
        SkyLaunch["sky.launch cluster"]
        JobMonitor["Job status monitoring<br/>get_job_status()"]
        LogStream["Log download/stream<br/>_download_log_and_stream()"]
    end
    
    subgraph "State Storage"
        SpotTable["spot table<br/>task status"]
        JobEvents["job_events table<br/>status transitions"]
    end
    
    User --> LaunchFunc
    LaunchFunc --> SubmitJob
    SubmitJob --> JobInfoTable
    SubmitJob --> SchedulerLogic
    
    SchedulerLogic --> ControllerPIDFile
    SchedulerLogic --> ControllerProc
    
    ControllerProc --> JobController
    JobController --> StrategyExecutor
    
    StrategyExecutor --> SkyLaunch
    JobController --> JobMonitor
    JobController --> LogStream
    
    JobController --> SpotTable
    JobController --> JobEvents
    JobController --> JobInfoTable
    
    SchedulerLogic -.checks health.-> ControllerPIDFile
    SchedulerLogic -.queries.-> JobInfoTable
```

**Key components:**
- **Scheduler**: Decides when to start job controller processes based on resource limits [sky/jobs/scheduler.py:16-28]() [].
- **JobController**: Python class instance that manages one job's lifecycle within a controller process [sky/jobs/controller.py:152]() [].
- **StrategyExecutor**: Handles cluster launching and recovery logic [sky/jobs/recovery_strategy.py:81]() [].
- **State Tables**: `job_info` table tracks schedule state, `spot` table tracks task execution status [sky/jobs/state.py:71-162]() [].

**Sources:** [sky/jobs/controller.py:152-166]() [], [sky/jobs/scheduler.py:1-42]() [], [sky/jobs/state.py:71-162]() [], [sky/jobs/recovery_strategy.py:81-141]() []

## JobController Class

The `JobController` class in [sky/jobs/controller.py:152]() [] manages the complete lifecycle of a single managed job. Each controller runs in its own process and handles one job from launch through completion or failure.

### Initialization and Attributes

### JobController Class Structure
Title: "JobController Class Structure"
```mermaid
classDiagram
    class JobController {
        -int _job_id
        -Dag _dag
        -str _dag_name
        -CloudVmRayBackend _backend
        -Optional[str] _pool
        -StrategyExecutor _strategy_executor
        -Set[int] starting
        -asyncio.Lock starting_lock
        -asyncio.Condition starting_signal
        +__init__(job_id, starting, starting_lock, starting_signal, pool)
        +async _run_one_task(task_id, task) bool
        +_download_log_and_stream(task_id, handle, job_id_on_pool_cluster)
        +async _cleanup_cluster(cluster_name)
        +async _get_job_exit_codes(job_id, handle) list
    }
    
    class StrategyExecutor {
        +async launch() float
        +async recover() float
    }
    
    JobController --> StrategyExecutor : creates per task
```

**Key attributes:**
- `_job_id`: Integer identifier for this managed job [sky/jobs/controller.py:180]() [].
- `_dag`: The DAG loaded from the database containing task definitions [sky/jobs/controller.py:204]() [].
- `_backend`: `CloudVmRayBackend` instance used for cluster operations [sky/jobs/controller.py:214]() [].
- `_pool`: Optional pool name if using a job pool instead of dedicated cluster [sky/jobs/controller.py:184]() [].
- `starting` / `starting_lock` / `starting_signal`: Shared scheduler coordination primitives to throttle concurrent launches [sky/jobs/controller.py:181-183]() [].

**Sources:** [sky/jobs/controller.py:152-220]() []

### Task Execution Loop

The `_run_one_task` method implements the core monitoring loop for a single task:

### Task Monitoring State Machine
Title: "Task Monitoring State Machine"
```mermaid
stateDiagram-v2
    [*] --> LoadTask
    LoadTask --> CheckResume: "Load DAG and task"
    CheckResume --> CreateStrategy: "Not resuming"
    CheckResume --> ResumeMonitoring: "Resuming from failure"
    
    CreateStrategy --> SetStarting: "Create StrategyExecutor"
    SetStarting --> Launch: "Set task status to STARTING"
    Launch --> SetStarted: "strategy_executor.launch()"
    SetStarted --> MonitorLoop: "Set status to STARTED"
    
    ResumeMonitoring --> CheckPrevStatus: "Check previous status"
    CheckPrevStatus --> Return: "Already terminal"
    CheckPrevStatus --> MonitorLoop: "Was RUNNING"
    CheckPrevStatus --> Recover: "Other status"
    
    MonitorLoop --> CheckNetwork: "Every 15 seconds"
    CheckNetwork --> GetJobStatus: "Network OK"
    GetJobStatus --> CheckStatus: "Query cluster"
    
    CheckStatus --> MonitorLoop: "Still running"
    CheckStatus --> HandleSuccess: "Job succeeded"
    CheckStatus --> HandleFailure: "Job failed"
    CheckStatus --> Recover: "Cluster preempted"
    
    HandleSuccess --> DownloadLogs
    DownloadLogs --> Cleanup
    Cleanup --> [*]: "Return True"
    
    HandleFailure --> [*]: "Return False"
    
    Recover --> Launch: "strategy_executor.recover()"
```

**Status check details:**
- Checks every `JOB_STATUS_CHECK_GAP_SECONDS` (15 seconds) [sky/jobs/utils.py:89]() [].
- Verifies network connectivity before checking status to avoid false alarms [sky/jobs/controller.py:531-539]() [].
- Handles transient errors and retries status fetches via `get_job_status` [sky/jobs/utils.py:330-414]() [].

**Sources:** [sky/jobs/controller.py:304-640]() [], [sky/jobs/utils.py:330-414]() [], [sky/jobs/utils.py:89-90]() []

## Scheduler Logic

The scheduler controls when job controllers can start and when they can perform resource-intensive operations like `sky.launch`. The scheduler is **not a separate process**—instead, `maybe_start_controllers()` can be called from any code running on the managed jobs controller instance to trigger scheduling [sky/jobs/scheduler.py:8-14]() [].

### Concurrency Limits

The scheduler enforces three types of limits:

| Limit Type | Configuration | Purpose |
|------------|---------------|---------|
| Launch parallelism | `_get_launch_parallelism` | Limits simultaneous cluster launches (LAUNCHING state) [sky/jobs/scheduler.py:17-20]() [] |
| Job parallelism | `_get_job_parallelism` | Limits total alive jobs based on memory [sky/jobs/scheduler.py:21-25]() [] |
| Pool capacity | Ready workers in pool | Limits jobs in a specific pool [sky/jobs/scheduler.py:26-27]() [] |

**Sources:** [sky/jobs/scheduler.py:16-28]() [], [sky/utils/controller_utils.py:1-100]() []

### Controller Process Management

Controller processes are tracked via the `~/.sky/job_controller_pid` file [sky/jobs/scheduler.py:85]() []:

### Controller PID Tracking
Title: "Controller PID Tracking"
```mermaid
graph LR
    subgraph "PID File Structure"
        PIDFile["~/.sky/job_controller_pid"]
        Entry1["pid1,started_at1"]
        Entry2["pid2,started_at2"]
        EntryN["pidN,started_atN"]
    end
    
    PIDFile --> Entry1
    PIDFile --> Entry2
    PIDFile --> EntryN
    
    subgraph "Operations"
        Start["start_controller()"]
        Check["get_alive_controllers()"]
        Health["controller_process_alive()"]
    end
    
    Start --> Append["Append PID + create_time"]
    Append --> PIDFile
    
    Check --> Read["Read all entries"]
    Read --> Validate["Validate each PID"]
    Validate --> Health
```

**Starting controllers:**
The `start_controller()` function [sky/jobs/scheduler.py:156]() [] launches a new controller process:
```bash
# Command executed
python -u -m sky.jobs.controller {controller_uuid}
```
The process is started via `subprocess_utils.launch_new_process_tree()` and its PID and `started_at` time are recorded in the PID file [sky/jobs/scheduler.py:151-153]() [].

**Checking controller health:**
The `controller_process_alive()` function [sky/jobs/utils.py:417-478]() [] verifies:
1. Process exists with the recorded PID.
2. `create_time` matches the recorded `started_at` value (prevents PID reuse false positives) [sky/jobs/utils.py:441-447]() [].
3. Command line contains `-m sky.jobs.controller` or `-msky.jobs.controller` [sky/jobs/utils.py:456-464]() [].

**Sources:** [sky/jobs/scheduler.py:125-181]() [], [sky/jobs/utils.py:417-478]() []

### Job Submission Flow

When a user submits a job, the following sequence occurs:

### Managed Job Submission Flow
Title: "Managed Job Submission Flow"
```mermaid
sequenceDiagram
    participant User
    participant core_launch as sky.jobs.server.core.launch()
    participant submit_job as scheduler.submit_job()
    participant DB as job_info table
    participant maybe_start as maybe_start_controllers()
    participant Lock as filelock
    participant start_ctrl as start_controller()
    participant Process as Controller Process
    
    User->>core_launch: "sky jobs launch task.yaml"
    core_launch->>core_launch: "Prepare DAG, file mounts"
    
    alt Consolidation Mode
        core_launch->>DB: "set_job_info_without_job_id()"
        core_launch->>DB: "set_pending() for each task"
    else Normal Mode
        core_launch->>core_launch: "Create controller task"
        core_launch->>core_launch: "execution.launch(controller_task)"
    end
    
    core_launch->>submit_job: "Job created in DB"
    submit_job->>DB: "scheduler_set_waiting()"
    Note over DB: schedule_state = WAITING
    
    submit_job->>maybe_start: "Trigger scheduling"
    maybe_start->>Lock: "Try acquire JOB_CONTROLLER_PID_LOCK"
    Lock-->>maybe_start: "Acquired"
    
    maybe_start->>maybe_start: "get_alive_controllers()"
    
    loop For each needed controller
        maybe_start->>start_ctrl: "Start new controller"
        start_ctrl->>Process: "launch_new_process_tree()"
    end
    
    Process->>Process: "Run JobController for job_id"
```

**Sources:** [sky/jobs/scheduler.py:194-314]() [], [sky/jobs/server/core.py:160-256]() []

## State Management

Managed jobs have two parallel state machines: `ManagedJobStatus` (task execution state) and `ManagedJobScheduleState` (scheduler's view).

### ManagedJobStatus Enum

Tracks the execution state of individual tasks within a job [sky/jobs/state.py:413-525]() []:

### ManagedJobStatus Transitions
Title: "ManagedJobStatus Transitions"
```mermaid
stateDiagram-v2
    [*] --> PENDING: "Job submitted"
    PENDING --> STARTING: "Controller begins launch"
    STARTING --> RUNNING: "Job submitted to cluster"
    RUNNING --> RECOVERING: "Cluster preempted"
    RECOVERING --> RUNNING: "Recovery successful"
    RUNNING --> SUCCEEDED: "Job completes successfully"
    RUNNING --> FAILED: "Job fails"
    RUNNING --> FAILED_SETUP: "Setup script fails"
    STARTING --> FAILED_PRECHECKS: "Precheck errors"
    STARTING --> FAILED_NO_RESOURCE: "No resources available"
    RUNNING --> CANCELLING: "User cancels"
    CANCELLING --> CANCELLED: "Cleanup complete"
    
    PENDING --> FAILED_CONTROLLER: "Controller dies"
    STARTING --> FAILED_CONTROLLER: "Controller dies"
    RUNNING --> FAILED_CONTROLLER: "Controller dies"
```

**Terminal statuses:**
- `SUCCEEDED`: Job completed successfully.
- `CANCELLED`: User-requested cancellation completed.
- `FAILED`: User program failed.
- `FAILED_SETUP`: User setup script failed.
- `FAILED_CONTROLLER`: Controller process died unexpectedly [sky/jobs/state.py:413-525]() [].

**Sources:** [sky/jobs/state.py:413-525]() [], [sky/jobs/utils.py:164-170]() []

### ManagedJobScheduleState Enum

Tracks the job from the scheduler's perspective for resource allocation [sky/jobs/state.py:624-729]() []:

### ManagedJobScheduleState Transitions
Title: "ManagedJobScheduleState Transitions"
```mermaid
stateDiagram-v2
    [*] --> INACTIVE: "Job created"
    INACTIVE --> WAITING: "submit_job() called"
    WAITING --> LAUNCHING: "Scheduler admits job"
    LAUNCHING --> ALIVE: "Launch completed"
    ALIVE --> ALIVE_WAITING: "Want to launch again"
    ALIVE_WAITING --> LAUNCHING: "Scheduler re-admits"
    LAUNCHING --> ALIVE_BACKOFF: "Launch failed, no resources"
    ALIVE_BACKOFF --> ALIVE_WAITING: "Backoff complete"
    LAUNCHING --> DONE: "Job terminal"
    ALIVE --> DONE: "Job terminal"
```

**Sources:** [sky/jobs/state.py:624-729]() [], [sky/jobs/scheduler.py:29-42]() []

## Consolidation Mode vs Normal Mode

### Normal Mode (Default)
Controller processes run on a dedicated jobs controller cluster [sky/jobs/constants.py:8-11]() [].

### Consolidation Mode
Controller processes run directly on the API server or within its pod [sky/jobs/server/core.py:160-256]() [].

**Enabling consolidation mode:**
Set in `~/.sky/config.yaml`. After enabling, the API server must be restarted, creating the `JOBS_CONSOLIDATION_RELOADED_SIGNAL_FILE` [sky/jobs/constants.py:23-39]() [].

**Sources:** [sky/jobs/server/core.py:160-256]() [], [sky/jobs/constants.py:23-39]() []

## Launch Coordination with scheduled_launch

The `scheduled_launch` async context manager [sky/jobs/scheduler.py:317-380]() [] coordinates cluster launching across multiple jobs to respect concurrency limits:

### Scheduled Launch Coordination
Title: "Scheduled Launch Coordination"
```mermaid
sequenceDiagram
    participant Job1 as JobController (Job 1)
    participant Lock as starting_lock
    participant Set as starting (set)
    participant Cond as starting_signal
    
    Job1->>Lock: "Acquire lock"
    Lock-->>Job1: "Acquired"
    Job1->>Set: "Check len(starting)"
    Set-->>Job1: "Slot available"
    Job1->>Set: "Add job_id=1"
    Job1->>Lock: "Release lock"
    Job1->>Job1: "Execute sky.launch"
    
    Job1->>Job1: "Launch complete"
    Job1->>Lock: "Acquire lock"
    Job1->>Set: "Remove job_id=1"
    Job1->>Cond: "Notify waiting jobs"
    Job1->>Lock: "Release lock"
```

**Sources:** [sky/jobs/scheduler.py:317-380]() [], [sky/jobs/controller.py:388-392]() []

## Status Monitoring and Recovery

The controller process continuously monitors job status and coordinates recovery:

### Dead Controller Detection
A separate monitoring daemon `update_managed_jobs_statuses()` [sky/jobs/utils.py:481-663]() [] runs periodically to detect dead controller processes using `controller_process_alive()` [sky/jobs/utils.py:417-478]() [].

### Status Check Implementation
The `get_job_status()` function [sky/jobs/utils.py:330-414]() [] queries the cluster for job status with a timeout of `_JOB_STATUS_FETCH_TIMEOUT_SECONDS` (30s) [sky/jobs/utils.py:102]() [].

**Sources:** [sky/jobs/utils.py:330-478]() [], [sky/jobs/utils.py:481-663]() [], [sky/jobs/utils.py:102-103]() []

---

# Page: Recovery Strategies and Failure Handling

# Recovery Strategies and Failure Handling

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
- [sky/provision/kubernetes/volume.py](sky/provision/kubernetes/volume.py)
- [sky/provision/runpod/volume.py](sky/provision/runpod/volume.py)
- [sky/server/plugin_hooks.py](sky/server/plugin_hooks.py)
- [sky/utils/db/migration_utils.py](sky/utils/db/migration_utils.py)
- [sky/volumes/client/sdk.py](sky/volumes/client/sdk.py)
- [sky/volumes/server/core.py](sky/volumes/server/core.py)
- [sky/volumes/volume.py](sky/volumes/volume.py)
- [tests/unit_tests/test_jobs_utils.py](tests/unit_tests/test_jobs_utils.py)
- [tests/unit_tests/test_sky/jobs/test_utils.py](tests/unit_tests/test_sky/jobs/test_utils.py)
- [tests/unit_tests/test_sky/provision/test_kubernetes_volume.py](tests/unit_tests/test_sky/provision/test_kubernetes_volume.py)
- [tests/unit_tests/test_sky/skylet/test_managed_jobs_service.py](tests/unit_tests/test_sky/skylet/test_managed_jobs_service.py)
- [tests/unit_tests/test_sky/test_cli_volumes.py](tests/unit_tests/test_sky/test_cli_volumes.py)
- [tests/unit_tests/test_sky/volumes/test_core.py](tests/unit_tests/test_sky/volumes/test_core.py)
- [tests/unit_tests/test_sky/volumes/test_k8s_volume.py](tests/unit_tests/test_sky/volumes/test_k8s_volume.py)
- [tests/unit_tests/test_sky/volumes/test_runpod_volume.py](tests/unit_tests/test_sky/volumes/test_runpod_volume.py)
- [tests/unit_tests/test_sky/volumes/test_volume.py](tests/unit_tests/test_sky/volumes/test_volume.py)

</details>



This page documents the failure detection and recovery mechanisms used by SkyPilot's managed jobs system. When a managed job encounters failures such as cluster preemptions, resource unavailability, or job failures, the system automatically detects these conditions and attempts recovery according to configurable strategies.

For general information about the managed jobs lifecycle and status states, see [5.1 Managed Jobs Overview](). For details on the job controller architecture that invokes these recovery mechanisms, see [5.2 Job Controller and Scheduler]().

## System Overview

The recovery system operates on two levels:

1.  **Controller Process Monitoring**: In consolidation mode, a background daemon periodically checks if job controller processes are alive. If a controller process has died unexpectedly, the system marks the job as `FAILED_CONTROLLER` and attempts cleanup. This is handled by `update_managed_jobs_statuses()` [sky/jobs/utils.py:491-673]() which is invoked periodically or during HA recovery [sky/jobs/utils.py:259-328]().
2.  **Cluster and Job Monitoring**: Each job controller continuously monitors its cluster and job status via a monitoring loop in `_run_one_task()` [sky/jobs/controller.py:304-687](). When failures are detected (preemption, job failure, cluster down), the controller invokes the recovery strategy to relaunch or failover.

The recovery logic is abstracted into the `StrategyExecutor` class [sky/jobs/recovery_strategy.py:81-182]() which determines how to handle launch failures and when/how to retry. Key recovery decisions include:
*   Whether to retry based on `max_restarts_on_errors` configuration.
*   Whether specific exit codes should trigger recovery via `recover_on_exit_codes`.
*   How to handle resource unavailability with backoff and failover.
*   When to give up and mark the job as permanently failed.

Sources: [sky/jobs/recovery_strategy.py:81-182](), [sky/jobs/utils.py:491-673](), [sky/jobs/controller.py:304-687](), [sky/jobs/utils.py:259-328]()

## Failure Detection Mechanisms

### Controller Process Monitoring

**Controller Process Monitoring Flow**
```mermaid
flowchart TD
    Start["update_managed_jobs_statuses()"] --> GetJobs["get_jobs_to_check_status()"]
    GetJobs --> LoopJobs["For each non-terminal job"]
    LoopJobs --> CheckPid["Check controller_pid"]
    
    CheckPid --> PidNull{controller_pid<br/>is None?}
    PidNull -->|Yes| CheckScheduleState["Check schedule_state"]
    CheckScheduleState --> ExpectedState{Expected state?}
    ExpectedState -->|INACTIVE/WAITING| Continue["Continue"]
    ExpectedState -->|Other| SetFailed1["Set FAILED_CONTROLLER"]
    
    PidNull -->|No| CheckAlive["controller_process_alive()"]
    CheckAlive --> IsAlive{Process<br/>alive?}
    IsAlive -->|Yes| Continue
    IsAlive -->|No| DoubleCheck["Double-check schedule_state"]
    
    DoubleCheck --> IsDone{schedule_state<br/>== DONE?}
    IsDone -->|Yes| Continue
    IsDone -->|No| CleanupClusters["_cleanup_job_clusters()"]
    CleanupClusters --> SetFailed2["set_failed(..., FAILED_CONTROLLER)"]
    SetFailed2 --> JobDone["scheduler.job_done()"]
    
    SetFailed1 --> JobDone
    Continue --> NextJob["Next job"]
    JobDone --> NextJob
```

The function `update_managed_jobs_statuses()` [sky/jobs/utils.py:491-673]() is the primary failure detection mechanism for controller processes. It:

1.  Queries all jobs that are not in terminal states or not yet marked `DONE` via `get_jobs_to_check_status()` [sky/jobs/state.py:1813-1830]().
2.  For each job, checks if the `controller_pid` is set and whether the process is alive using `controller_process_alive()` [sky/jobs/utils.py:427-488]().
3.  If the controller process is dead and the job hasn't transitioned to `DONE`, it marks all tasks as `FAILED_CONTROLLER` and cleans up clusters via `_cleanup_job_clusters()` [sky/jobs/utils.py:515-543]().
4.  Uses `psutil` to verify process existence and check process create time against recorded `controller_pid_started_at` [sky/jobs/utils.py:437-446]().

This check is typically invoked by a periodic daemon in consolidation mode (see `ha_recovery_for_consolidation_mode()` [sky/jobs/utils.py:259-328]()).

Sources: [sky/jobs/utils.py:427-673](), [sky/jobs/state.py:1813-1830](), [sky/jobs/utils.py:259-328]()

### Job Status Polling

**Job Status Monitoring in Controller**
```mermaid
flowchart TD
    Start["JobController._run_one_task() monitoring loop"] --> Sleep["asyncio.sleep(JOB_STATUS_CHECK_GAP_SECONDS)"]
    Sleep --> CheckNetwork["backend_utils.async_check_network_connection()"]
    CheckNetwork --> NetworkOk{Network OK?}
    NetworkOk -->|No| Sleep
    
    NetworkOk -->|Yes| GetStatus["managed_job_utils.get_job_status(backend, cluster_name, job_id)"]
    GetStatus --> StatusResult{Job Status}
    
    StatusResult -->|SUCCEEDED| HandleSuccess["Download logs, set_succeeded_async()"]
    StatusResult -->|FAILED/FAILED_SETUP| HandleFailure["Handle failure, may recover"]
    StatusResult -->|None| Recover["Force recover: status fetch failed or cluster down"]
    StatusResult -->|RUNNING| Sleep
    
    HandleSuccess --> Cleanup["_cleanup_cluster()"]
    HandleFailure --> MaybeRecover{Within retry limit?}
    MaybeRecover -->|Yes| Recover
    MaybeRecover -->|No| TerminalFail["Set terminal failure status"]
    
    Recover --> RecoverLogic["StrategyExecutor.recover()"]
    RecoverLogic --> Sleep
```

Within the job controller's `_run_one_task()` method [sky/jobs/controller.py:304-687](), a continuous monitoring loop:

1.  Sleeps for `JOB_STATUS_CHECK_GAP_SECONDS` (15 seconds) [sky/jobs/utils.py:89]().
2.  Checks network connectivity to avoid false alarms via `backend_utils.async_check_network_connection()` [sky/jobs/controller.py:451-457]().
3.  Calls `get_job_status()` [sky/jobs/utils.py:331-424]() which fetches the job status from the cluster with retry logic using `_JOB_STATUS_FETCH_TIMEOUT_SECONDS` [sky/jobs/utils.py:102]().
4.  Handles different status outcomes:
    *   `SUCCEEDED`: Marks job succeeded, cleans up cluster [sky/jobs/controller.py:470-476]().
    *   `FAILED`/`FAILED_SETUP`: Triggers recovery if within limits [sky/jobs/controller.py:478-490]().
    *   `None`: Indicates cluster preemption or connection failure, triggers recovery [sky/jobs/controller.py:530-548]().
    *   `RUNNING`/`SETTING_UP`: Continues monitoring.

Sources: [sky/jobs/controller.py:304-687](), [sky/jobs/utils.py:331-424](), [sky/jobs/utils.py:89-102]()

## Recovery Strategy System

### Strategy Executor Architecture

**StrategyExecutor Class Hierarchy**
```mermaid
classDiagram
    class StrategyExecutor {
        +cluster_name: Optional[str]
        +backend: CloudVmRayBackend
        +task: Task
        +max_restarts_on_errors: int
        +job_id: int
        +task_id: int
        +pool: Optional[str]
        +restart_cnt_on_failure: int
        +starting: Set[int]
        +starting_lock: asyncio.Lock
        +starting_signal: asyncio.Condition
        +launch() float
        +recover() float
        -_launch(max_retry, raise_on_failure, recovery) Optional[float]
        -_wait_until_job_starts_on_cluster() Optional[float]
        -_try_cancel_jobs() None
        -_cleanup_cluster() None
    }

    class registry_JOBS_RECOVERY_STRATEGY_REGISTRY {
        <<registry>>
        +from_str(name) Type[StrategyExecutor]
        +default: str
    }

    registry_JOBS_RECOVERY_STRATEGY_REGISTRY ..> StrategyExecutor : creates
```

The `StrategyExecutor` class [sky/jobs/recovery_strategy.py:81-182]() is the base class for all recovery strategies. Key components:

*   **Launch Logic**: `launch()` [sky/jobs/recovery_strategy.py:158-172]() performs the initial cluster launch using `_launch()` [sky/jobs/recovery_strategy.py:320-535]().
*   **Recovery Logic**: `recover()` [sky/jobs/recovery_strategy.py:174-182]() re-launches after failures (implemented by subclasses).
*   **Internal Launch**: `_launch()` [sky/jobs/recovery_strategy.py:320-535]() contains the core retry logic with exponential backoff via `common_utils.Backoff` [sky/jobs/recovery_strategy.py:384]().

Sources: [sky/jobs/recovery_strategy.py:81-182](), [sky/jobs/recovery_strategy.py:320-535]()

### Launch and Recovery Flow

**Recovery Strategy Execution Flow**
```mermaid
sequenceDiagram
    participant Controller as JobController
    participant Executor as StrategyExecutor
    participant Scheduler as scheduler.scheduled_launch
    participant Backend as CloudVmRayBackend
    participant State as managed_job_state
    
    Note over Controller: Initial launch
    Controller->>Executor: launch()
    Executor->>Executor: _launch(max_retry=None)
    
    loop Retry with backoff
        Executor->>Scheduler: scheduled_launch(job_id)
        Note over Scheduler: Wait for launch slot
        Scheduler-->>Executor: Entered context
        
        Executor->>State: set_starting_async() / set_recovering_async()
        Executor->>Backend: execution.launch() or sdk.queue()
        
        alt Launch succeeds
            Backend-->>Executor: Handle
            Executor->>Executor: _wait_until_job_starts_on_cluster()
            Executor->>State: get_job_timestamp() for submitted_at
            Executor-->>Controller: submitted_at timestamp
        else Launch fails (resources)
            Backend-->>Executor: ResourcesUnavailableError
            Executor->>State: set_failed_no_resources_async()
            Executor->>Executor: Backoff, retry
        else Launch fails (prechecks)
            Backend-->>Executor: ProvisionPrechecksError
            Executor->>State: set_failed_prechecks_async()
            Executor-->>Controller: Raise exception
        end
    end
    
    Note over Controller: Later: preemption detected
    Controller->>Executor: recover()
    Note over Executor: Similar to launch() but may cancel existing jobs
    Executor->>Executor: _try_cancel_jobs()
    Executor->>Executor: _launch(max_retry=3, recovery=True)
```

The recovery flow involves:

1.  **Initial Launch** [sky/jobs/recovery_strategy.py:158-172](): Called by `JobController._run_one_task()` [sky/jobs/controller.py:357-366](). It uses `_launch()` with `max_retry=None` (infinite retries).
2.  **Recovery After Failure** [sky/jobs/recovery_strategy.py:174-182](): Subclasses implement specific recovery logic. For the default implementation, recovery typically tries to cancel existing jobs via `_try_cancel_jobs()` [sky/jobs/recovery_strategy.py:202-258]() and calls `_launch()` with finite retries (`max_retry=3` for non-pool jobs).
3.  **Launch Coordination**: `scheduled_launch()` context manager in `sky/jobs/scheduler.py` [sky/jobs/scheduler.py:317-380]() coordinates with the scheduler to prevent too many concurrent launches via the `starting` set and CPU/Memory limits [sky/jobs/scheduler.py:16-25]().

Sources: [sky/jobs/recovery_strategy.py:158-312](), [sky/jobs/scheduler.py:317-380](), [sky/jobs/controller.py:357-391]()

### Retry Logic and Backoff

The `_launch()` method [sky/jobs/recovery_strategy.py:344-535]() implements sophisticated retry logic:

| Configuration | Value | Source |
| :--- | :--- | :--- |
| `RETRY_INIT_GAP_SECONDS` | 60 | [sky/jobs/recovery_strategy.py:84]() |
| Initial backoff | 60 seconds | [sky/jobs/recovery_strategy.py:384]() |
| `max_retry` | None (infinite) for initial launch, 3 for recovery | [sky/jobs/recovery_strategy.py:345]() |
| `MAX_JOB_CHECKING_RETRY` | 10 attempts | [sky/jobs/recovery_strategy.py:49]() |

The retry logic handles:
*   **Resource Unavailability**: Sets `FAILED_NO_RESOURCE` status temporarily, retries with backoff [sky/jobs/recovery_strategy.py:493-502]().
*   **Transient Errors**: Retries with exponential backoff [sky/jobs/recovery_strategy.py:516-533]().
*   **Precheck Errors**: Immediately fails with `FAILED_PRECHECKS` [sky/jobs/recovery_strategy.py:484-492]().
*   **Job Start Timeout**: If job doesn't start after `MAX_JOB_CHECKING_RETRY` attempts, it is treated as a launch failure [sky/jobs/recovery_strategy.py:259-336]().

Sources: [sky/jobs/recovery_strategy.py:344-535](), [sky/jobs/recovery_strategy.py:259-336]()

## Failure Types and State Transitions

### Managed Job Failure States

The `ManagedJobStatus` enum in `sky/jobs/state.py` defines several failure states:

| Status | Condition | Cause | Recovery |
| :--- | :--- | :--- | :--- |
| `FAILED` | Terminal | Job execution failed (user code error) | No automatic recovery unless configured |
| `FAILED_SETUP` | Terminal | Setup script failed | No automatic recovery |
| `FAILED_PRECHECKS` | Terminal | Optimizer or precheck errors | No automatic recovery |
| `FAILED_NO_RESOURCE` | Terminal | Max retries exhausted, resources unavailable | No automatic recovery |
| `FAILED_CONTROLLER` | Terminal | Controller process died unexpectedly | No automatic recovery |
| `RECOVERING` | Transient | Cluster preempted, attempting recovery | Automatically transitions |

Sources: [sky/jobs/state.py:382-493]()

### Failure Classification

1.  **Precheck Failures** [sky/jobs/recovery_strategy.py:484-492](): Invalid cluster name, cloud identity errors, or optimizer failures. Raised as `ProvisionPrechecksError`. Terminal.
2.  **Resource Unavailability** [sky/jobs/recovery_strategy.py:493-502](): No resources available in attempted regions/zones. Raised as `ResourcesUnavailableError`. Retries with backoff.
3.  **Job Execution Failures** [sky/jobs/controller.py:478-687](): Job status becomes `FAILED` or `FAILED_SETUP`.
    *   If exit code matches `recover_on_exit_codes`, recovery is triggered regardless of restart count [sky/jobs/controller.py:554-583]().
    *   Otherwise, recovery is triggered if `restart_cnt_on_failure < max_restarts_on_errors` [sky/jobs/controller.py:584-599]().
4.  **Controller Failures** [sky/jobs/utils.py:636-670](): Controller process dies unexpectedly. Detected by `update_managed_jobs_statuses()`.

Sources: [sky/jobs/recovery_strategy.py:484-502](), [sky/jobs/utils.py:636-670](), [sky/jobs/controller.py:478-548]()

## Cluster Cleanup on Failure

When a failure is detected, the system attempts to clean up resources:

1.  **Cancel Jobs** [sky/jobs/recovery_strategy.py:184-239](): Attempts `sdk.cancel()` to gracefully stop running jobs. If cancel fails (e.g., head node preempted), it falls back to termination.
2.  **Terminate Cluster** [sky/jobs/utils.py:178-200](): Calls `core.down()` with retry logic. Uses exponential backoff and retries up to 6 times to handle transient errors like cloud provider throttling [sky/jobs/utils.py:180]().
3.  **Cleanup in Controller Process Failure** [sky/jobs/utils.py:515-543](): `_cleanup_job_clusters()` iterates through all tasks for the job and terminates each cluster or removes pool references.

Sources: [sky/jobs/utils.py:178-200](), [sky/jobs/recovery_strategy.py:184-239](), [sky/jobs/utils.py:515-543]()

## Configuration Options

### Job Recovery Configuration

Recovery behavior is configured in the task YAML under `resources.job_recovery`:

```yaml
resources:
  cloud: aws
  job_recovery:
    strategy: EAGER_NEXT_REGION
    max_restarts_on_errors: 3
    recover_on_exit_codes: [5, 130]
```

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `strategy` | str | None | Recovery strategy to use (e.g., `EAGER_NEXT_REGION`) |
| `max_restarts_on_errors` | int | 0 | Number of retries after execution failures (not preemptions) |
| `recover_on_exit_codes` | int or List | None | Exit codes that trigger recovery regardless of `max_restarts_on_errors` |

The `JobController` and `StrategyExecutor` classes [sky/jobs/controller.py:136-149]() merge these strategy-specific task specs with collision detection.

Sources: [sky/jobs/controller.py:136-149](), [sky/jobs/controller.py:554-583]()

---

# Page: SkyServe Service Deployment

# SkyServe Service Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/reference/kubernetes/skypilot-and-vanilla-k8s.rst](docs/source/reference/kubernetes/skypilot-and-vanilla-k8s.rst)
- [docs/source/serving/auth.rst](docs/source/serving/auth.rst)
- [examples/aws-neuron/README.md](examples/aws-neuron/README.md)
- [examples/aws-neuron/inferentia.yaml](examples/aws-neuron/inferentia.yaml)
- [examples/aws-neuron/multi-accelerator.yaml](examples/aws-neuron/multi-accelerator.yaml)
- [examples/serve/https/service.yaml](examples/serve/https/service.yaml)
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
- [tests/skyserve/auto_restart.yaml](tests/skyserve/auto_restart.yaml)
- [tests/skyserve/cancel/send_cancel_request.py](tests/skyserve/cancel/send_cancel_request.py)
- [tests/skyserve/http/kubernetes.yaml](tests/skyserve/http/kubernetes.yaml)
- [tests/skyserve/https/service.yaml](tests/skyserve/https/service.yaml)
- [tests/skyserve/llm/get_response.py](tests/skyserve/llm/get_response.py)
- [tests/skyserve/llm/prompt_output.json](tests/skyserve/llm/prompt_output.json)
- [tests/skyserve/llm/service.yaml](tests/skyserve/llm/service.yaml)
- [tests/skyserve/multi_ports.yaml](tests/skyserve/multi_ports.yaml)
- [tests/skyserve/restart/user_bug.yaml](tests/skyserve/restart/user_bug.yaml)
- [tests/skyserve/spot/base_ondemand_fallback.yaml](tests/skyserve/spot/base_ondemand_fallback.yaml)
- [tests/skyserve/streaming/send_streaming_request.py](tests/skyserve/streaming/send_streaming_request.py)
- [tests/skyserve/update/bump_version_after.yaml](tests/skyserve/update/bump_version_after.yaml)
- [tests/skyserve/update/bump_version_before.yaml](tests/skyserve/update/bump_version_before.yaml)
- [tests/skyserve/update/new_autoscaler_after.yaml](tests/skyserve/update/new_autoscaler_after.yaml)
- [tests/skyserve/update/new_autoscaler_before.yaml](tests/skyserve/update/new_autoscaler_before.yaml)
- [tests/skyserve/update/num_min_one.yaml](tests/skyserve/update/num_min_one.yaml)
- [tests/skyserve/update/num_min_two.yaml](tests/skyserve/update/num_min_two.yaml)

</details>



SkyServe is SkyPilot's model-serving and service deployment framework. it provides a unified interface for deploying long-running services across multiple clouds with features including automatic replica management, autoscaling based on request traffic, load balancing, and zero-downtime rolling updates.

## System Overview

SkyServe manages the lifecycle of services by orchestrating a central controller, a load balancer, and multiple endpoint replicas.

### Core SkyServe Architecture

```mermaid
graph TB
    subgraph "Client Interface"
        CLI["sky serve CLI commands<br/>up, down, status, update"]
        ServerImpl["server/impl.py::up()<br/>sky/serve/server/impl.py:140"]
    end
    
    subgraph "Service Process (Orchestrator)"
        ServiceStart["service.py::_start()<br/>sky/serve/service.py:224"]
        CleanupFunc["service.py::_cleanup()<br/>sky/serve/service.py:141"]
        HandleSignal["service.py::_handle_signal()<br/>sky/serve/service.py:45"]
    end
    
    subgraph "Controller Process"
        SkyServeController["SkyServeController class<br/>sky/serve/controller.py:40"]
        RunAutoscaler["controller.py::_run_autoscaler()<br/>sky/serve/controller.py:69"]
        FastAPIEndpoints["FastAPI endpoints<br/>/controller/*, /autoscaler/*"]
    end
    
    subgraph "Load Balancer Process"
        SkyServeLoadBalancer["SkyServeLoadBalancer class<br/>sky/serve/load_balancer.py:24"]
        SyncWithController["load_balancer.py::_sync_with_controller()<br/>sky/serve/load_balancer.py:141"]
    end
    
    subgraph "Replica Management"
        SkyPilotReplicaManager["SkyPilotReplicaManager class<br/>sky/serve/replica_managers.py:672"]
        ReplicaInfo["ReplicaInfo dataclass<br/>sky/serve/replica_managers.py:388"]
        LaunchCluster["replica_managers.py::launch_cluster()<br/>sky/serve/replica_managers.py:74"]
    end
    
    subgraph "Autoscaling Engine"
        Autoscaler["Autoscaler base class<br/>sky/serve/autoscalers.py:138"]
        RequestRateAutoscaler["RequestRateAutoscaler class<br/>sky/serve/autoscalers.py:241"]
        AutoscalerDecision["AutoscalerDecision dataclass<br/>sky/serve/autoscalers.py:30"]
    end
    
    subgraph "Database Layer (serve/services.db)"
        ServicesTable["services_table<br/>sky/serve/serve_state.py:32"]
        ReplicasTable["replicas_table<br/>sky/serve/serve_state.py:73"]
        VersionSpecsTable["version_specs_table<br/>sky/serve/serve_state.py:81"]
    end
    
    CLI --> ServerImpl
    ServerImpl --> ServiceStart
    ServiceStart --> SkyServeController
    ServiceStart --> SkyServeLoadBalancer
    
    SkyServeController --> RunAutoscaler
    RunAutoscaler --> SkyPilotReplicaManager
    SkyPilotReplicaManager --> LaunchCluster
    
    SkyServeLoadBalancer --> SyncWithController
    SyncWithController --> FastAPIEndpoints
    
    RunAutoscaler --> Autoscaler
    Autoscaler --> AutoscalerDecision
    
    SkyServeController --> ServicesTable
    SkyPilotReplicaManager --> ReplicasTable
```

Sources: [sky/serve/service.py:45-399](), [sky/serve/controller.py:40-109](), [sky/serve/replica_managers.py:74-176](), [sky/serve/serve_state.py:32-95](), [sky/serve/autoscalers.py:138-169](), [sky/serve/server/impl.py:140-210]()

## Service Specification and Configuration

The `SkyServiceSpec` class encapsulates the configuration for a service, including its scaling policy, health check (readiness probe) parameters, and resource requirements.

### Service Configuration Components

| Component | Purpose | Key Attributes | Code Reference |
|-----------|---------|----------------|----------------|
| **Readiness Probe** | Health checking for replicas | `readiness_path`, `initial_delay_seconds`, `readiness_timeout_seconds`, `readiness_headers` | [sky/serve/service_spec.py:131-134]() |
| **Replica Policy** | Scaling boundaries | `min_replicas`, `max_replicas`, `target_qps_per_replica` | [sky/serve/service_spec.py:137-142]() |
| **Load Balancing** | Traffic distribution policy | `load_balancing_policy` (e.g., `round_robin`, `least_load`) | [sky/serve/service_spec.py:154]() |
| **Spot/On-Demand** | Cost optimization | `dynamic_ondemand_fallback`, `base_ondemand_fallback_replicas`, `spot_placer` | [sky/serve/service_spec.py:147-151]() |
| **TLS** | HTTPS endpoint support | `tls_credential` (keyfile, certfile) | [sky/serve/service_spec.py:144-145]() |
| **Update Strategy** | Control rolling updates | `upscale_delay_seconds`, `downscale_delay_seconds` | [sky/serve/service_spec.py:152-153]() |

The specification differentiates between standard **Services** and **Cluster Pools**. Pools restrict certain fields like `ports`, `tls_credential`, and `load_balancing_policy` while enabling `queue_length_threshold` for worker-based autoscaling [sky/serve/service_spec.py:49-94]().

Sources: [sky/serve/service_spec.py:21-160](), [sky/serve/server/impl.py:53-82]()

## Service Deployment Flow

### Service Startup Process

The deployment begins with the `sky serve up` command, which triggers the following sequence:

1.  **Validation & Transformation**: `sky/serve/server/impl.py:up()` validates the task and rewrites TLS credential paths if necessary [sky/serve/server/impl.py:140-174]().
2.  **Service Initialization**: `sky/serve/service.py:_start()` creates the service record in `serve_state` with `CONTROLLER_INIT` status [sky/serve/service.py:255]().
3.  **Process Orchestration**: The orchestrator spawns two main sub-processes using `multiprocessing.Process`:
    *   **Controller**: Runs `sky/serve/controller.py:run_controller` to manage replicas and autoscaling [sky/serve/service.py:330-337]().
    *   **Load Balancer**: Runs `sky/serve/load_balancer.py:run_load_balancer` to handle traffic [sky/serve/service.py:347-353]().
4.  **Health Monitoring**: The main orchestrator enters a loop to monitor for user signals (like termination) and component failures [sky/serve/service.py:369-399]().

Sources: [sky/serve/server/impl.py:140-210](), [sky/serve/service.py:224-399](), [sky/serve/controller.py:109-114]()

## Replica Management

Replicas are managed by the `SkyPilotReplicaManager`, which abstracts the cloud-specific details of launching and terminating clusters.

### Replica Status Transitions

The system tracks replicas using the `ReplicaStatus` enum [sky/serve/serve_state.py:133-181]().

```mermaid
stateDiagram-v2
    [*] --> PENDING: Controller calls scale_up()
    PENDING --> PROVISIONING: sky.launch starts
    PROVISIONING --> STARTING: VM up, setup/run running
    STARTING --> READY: Readiness probe succeeds
    READY --> NOT_READY: Readiness probe fails
    NOT_READY --> READY: Probe recovers
    
    state FAILED_STATES {
        FAILED_PROVISION
        FAILED_INITIAL_DELAY
        FAILED_PROBING
    }
    
    PROVISIONING --> FAILED_PROVISION: Provisioning error
    STARTING --> FAILED_INITIAL_DELAY: Setup took too long
    NOT_READY --> FAILED_PROBING: Health check fails permanently
    
    READY --> SHUTTING_DOWN: scale_down() called
    SHUTTING_DOWN --> [*]: sky.down completes
    
    READY --> PREEMPTED: Spot instance reclaimed
    PREEMPTED --> PENDING: Auto-recovery triggered
```

Sources: [sky/serve/serve_state.py:133-181](), [sky/serve/replica_managers.py:223-386]()

### Implementation Details

`SkyPilotReplicaManager` maintains three core background threads [sky/serve/replica_managers.py:684-705]():
*   **`_process_pool_refresher`**: Monitors asynchronous launch/down processes [sky/serve/replica_managers.py:843]().
*   **`_job_status_fetcher`**: Periodically checks the status of the service job on each replica cluster [sky/serve/replica_managers.py:917]().
*   **`_replica_prober`**: Performs HTTP requests to the `readiness_path` of each replica [sky/serve/replica_managers.py:1003]().

Replica launching is handled by the `launch_cluster` function, which utilizes `sky.sdk.launch` with the `_is_launched_by_sky_serve_controller` flag [sky/serve/replica_managers.py:74-145]().

Sources: [sky/serve/replica_managers.py:672-1135]()

## Autoscaling System

The autoscaler monitors request traffic and replica health to adjust the number of active replicas.

### Autoscaler Logic and Decisions

The `SkyServeController` runs an autoscaling loop that invokes `generate_scaling_decisions` [sky/serve/controller.py:69-107]().

1.  **Metric Collection**: The Load Balancer reports request timestamps to the Controller via the `/controller/load_balancer_sync` endpoint [sky/serve/controller.py:116-125]().
2.  **Decision Making**: The `Autoscaler` calculates the target number of replicas based on the Query Per Second (QPS) over a window defined by `AUTOSCALER_QPS_WINDOW_SIZE_SECONDS` [sky/serve/constants.py:63]().
3.  **Hysteresis**: Upscale and downscale delays are applied to prevent "flapping" (rapidly adding and removing replicas) [sky/serve/autoscalers.py:210-238]().
4.  **Scale Down Selection**: When scaling down, the system prioritizes replicas based on their status (e.g., non-ready first), version (older first), and job counts for pools [sky/serve/autoscalers.py:74-135]().

Sources: [sky/serve/autoscalers.py:24-368](), [sky/serve/controller.py:69-107](), [sky/serve/constants.py:61-80]()

## Load Balancing and Traffic Management

The `SkyServeLoadBalancer` acts as a reverse proxy, distributing incoming traffic across replicas that have reached the `READY` status.

### Traffic Flow

```mermaid
sequenceDiagram
    participant Client
    participant LB as "SkyServeLoadBalancer"
    participant Controller as "SkyServeController"
    participant Replica as "Service Replica"

    LB->>Controller: /controller/load_balancer_sync (Report QPS)
    Controller-->>LB: Return Ready Replica URLs
    
    Client->>LB: HTTP Request
    LB->>LB: Select Replica (Policy: Round Robin/Least Load)
    LB->>Replica: Proxy Request (httpx.AsyncClient)
    Replica-->>LB: HTTP Response
    LB-->>Client: HTTP Response
```

Sources: [sky/serve/load_balancer.py:24-140](), [sky/serve/load_balancer.py:288-316](), [sky/serve/load_balancer.py:205-258]()

### Load Balancing Policies
Policies are defined in `sky/serve/load_balancing_policies.py`. Supported policies include:
*   **`round_robin`**: Simple cyclic distribution.
*   **`least_load`**: Sends requests to the replica with the fewest outstanding requests [sky/serve/load_balancer.py:59-60]().
*   **`instance_aware_least_load`**: Accounts for different GPU types and their respective `target_qps_per_replica` [sky/serve/load_balancer.py:63-68]().

Sources: [sky/serve/load_balancer.py:55-76](), [sky/serve/service_spec.py:125-130]()

## State Management and Persistence

SkyServe uses a SQLite database (by default at `~/.sky/serve/services.db`) to persist service and replica state [sky/serve/serve_state.py:122]().

### Database Schema

| Table | Purpose | Key Columns |
|-------|---------|-------------|
| **`services`** | Metadata for all deployed services | `name`, `status`, `controller_port`, `load_balancer_port`, `controller_ip`, `active_versions` [sky/serve/serve_state.py:32-71]() |
| **`replicas`** | Status and info for individual replicas | `service_name`, `replica_id`, `replica_info` (pickled `ReplicaInfo`) [sky/serve/serve_state.py:73-79]() |
| **`version_specs`** | Service specifications for each version | `service_name`, `version`, `spec` (pickled `SkyServiceSpec`), `yaml_content` [sky/serve/serve_state.py:81-88]() |

Sources: [sky/serve/serve_state.py:31-95]()

## Service Management Commands

SkyServe provides a suite of CLI commands and SDK functions for service management:

*   **`sky serve up`**: Deploys or updates a service [sky/serve/server/impl.py:140]() [sky/serve/client/sdk.py:9]().
*   **`sky serve status`**: Displays the status of services and their replicas [sky/serve/client/sdk.py:5]().
*   **`sky serve update`**: Performs a rolling update to a new configuration [sky/serve/client/sdk.py:10]().
*   **`sky serve down`**: Terminates a service and cleans up all resources [sky/serve/client/sdk.py:4]().
*   **`sky serve logs`**: Streams logs from the controller or specific replicas [sky/serve/client/sdk.py:7]().

Sources: [sky/serve/__init__.py:4-25](), [sky/serve/serve_utils.py:1-23]()

---

# Page: API Server

# API Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sky/jobs/server/server.py](sky/jobs/server/server.py)
- [sky/serve/server/server.py](sky/serve/server/server.py)
- [sky/server/requests/executor.py](sky/server/requests/executor.py)
- [sky/server/requests/preconditions.py](sky/server/requests/preconditions.py)
- [sky/server/requests/queues/base.py](sky/server/requests/queues/base.py)
- [sky/server/requests/requests.py](sky/server/requests/requests.py)
- [sky/server/server.py](sky/server/server.py)
- [sky/server/stream_utils.py](sky/server/stream_utils.py)
- [sky/utils/context.py](sky/utils/context.py)
- [sky/utils/context_utils.py](sky/utils/context_utils.py)
- [tests/common_test_fixtures.py](tests/common_test_fixtures.py)
- [tests/test_api.py](tests/test_api.py)
- [tests/unit_tests/test_sky/server/requests/test_executor.py](tests/unit_tests/test_sky/server/requests/test_executor.py)
- [tests/unit_tests/test_sky/server/requests/test_requests.py](tests/unit_tests/test_sky/server/requests/test_requests.py)
- [tests/unit_tests/test_sky/server/test_server.py](tests/unit_tests/test_sky/server/test_server.py)
- [tests/unit_tests/test_sky/test_sky_logging.py](tests/unit_tests/test_sky/test_sky_logging.py)

</details>



## Purpose and Scope

This document covers the SkyPilot API Server, which provides a RESTful HTTP interface for executing SkyPilot operations. The API server enables remote execution of SkyPilot commands, multi-user support, authentication, and request queueing. 

For information about managed jobs and SkyServe systems that run on top of the API server, see [Managed Jobs and Services](#5). For details about the web dashboard that provides a UI for the API server, see [Web Dashboard](#7).

## Overview

The API server is a FastAPI-based application that accepts HTTP requests and executes SkyPilot operations asynchronously. It serves as the backend for:

- **Remote API clients**: SDK and CLI users connecting from external machines via the `sky.client.sdk` module [sky/server/server.py:1-2]() (implied by file purpose).
- **Web dashboard**: Browser-based UI for monitoring and management, typically routed under `/dashboard/` [sky/server/server.py:201]().
- **Managed jobs controller**: Job orchestration system, which can run in "consolidation mode" on the server [sky/jobs/server/server.py:45-47]().
- **SkyServe controller**: Service deployment system [sky/server/server.py:63]().

The server can run in two modes:
- **Local mode**: Single-process server for development, typically started via `uvicorn.run` without extra workers [tests/unit_tests/test_sky/server/test_server.py:75-110]().
- **Remote/deployed mode**: Multi-process server with worker pools for production, where the number of workers can be set to the CPU count using the `--deploy` flag [tests/unit_tests/test_sky/server/test_server.py:29-68]().

**Sources:** [sky/server/server.py:1-127](), [sky/jobs/server/server.py:33-56](), [tests/unit_tests/test_sky/server/test_server.py:29-110]()

## Core Components

### FastAPI Application

The API server is built on FastAPI with `uvicorn` as the ASGI server. The main application instance is defined in `sky/server/server.py` and includes routers for different subsystems:

- `/jobs` - Managed jobs operations via `jobs_rest.router` [sky/server/server.py:56]().
- `/serve` - SkyServe service operations via `serve_rest.router` [sky/server/server.py:63]().
- `/users` - User management via `users_rest.router` [sky/server/server.py:93]().
- `/workspaces` - Workspace operations via `workspaces_rest.router` [sky/server/server.py:112]().
- `/volumes` - Volume management via `volumes_rest.router` [sky/server/server.py:111]().
- `/ssh_node_pools` - SSH node pool management via `ssh_node_pools_rest.router` [sky/server/server.py:90]().

### Middleware Stack

The server uses a layered middleware architecture for cross-cutting concerns. Key middlewares include:

| Middleware | Purpose | Location |
|------------|---------|----------|
| `RBACMiddleware` | Handles Role-Based Access Control via `permission_service` [sky/server/server.py:195-211]() | [sky/server/server.py:195-211]() |
| `CORSMiddleware` | Standard FastAPI middleware for Cross-Origin Resource Sharing | [sky/server/server.py:36]() |

**Sources:** [sky/server/server.py:35-113](), [sky/server/server.py:195-211]()

## Request Execution Model

The API server uses an asynchronous request execution model with worker pools to handle both short and long-running operations efficiently.

### Request Types

Requests are classified by execution time in `ScheduleType` [sky/server/requests/requests.py:167-172]():

- **LONG**: Requests that can take a long time (e.g., cluster launching, job submission) [sky/server/requests/executor.py:7-9]().
- **SHORT**: Requests that should be executed quickly for a quick response (e.g., status checks) [sky/server/requests/requests.py:171-172]().

The schedule type is specified when creating a request via the `schedule_type` parameter in the `Request` dataclass [sky/server/requests/requests.py:189]().

### Request Database

All requests are stored in a SQLite database for tracking and recovery. The schema is defined by `REQUEST_COLUMNS` [sky/server/requests/requests.py:147-164]():

| Column | Description |
|--------|-------------|
| `request_id` | Unique UUID for the request |
| `status` | Current state: `PENDING`, `WAITING`, `RUNNING`, `SUCCEEDED`, `FAILED`, `CANCELLED` [sky/server/requests/requests.py:82-90]() |
| `entrypoint` | The function to be executed [sky/server/requests/requests.py:180]() |
| `request_body` | Serialized `RequestBody` containing parameters [sky/server/requests/requests.py:181]() |
| `cluster_name` | The target cluster for the operation [sky/server/requests/requests.py:191]() |
| `user_id` | Identifies the user who initiated the request [sky/server/requests/requests.py:184]() |

**Sources:** [sky/server/requests/requests.py:82-200](), [sky/server/requests/executor.py:1-20]()

### Request Lifecycle Diagram

```mermaid
sequenceDiagram
    participant Client as "Client (SDK/CLI)"
    participant FastAPI as "FastAPI App (server.py)"
    participant Executor as "executor.py"
    participant Queue as "RequestQueue (LONG/SHORT)"
    participant Worker as "RequestWorker Process"
    participant DB as "requests.db (SQLite)"
    
    Client->>FastAPI: POST /jobs/launch
    FastAPI->>Executor: schedule_request_async()
    Executor->>DB: create_if_not_exists_async (status=PENDING)
    Executor->>Queue: put(request_id)
    FastAPI-->>Client: Return request_id
    
    Queue->>Worker: get() request_id
    Worker->>DB: Update status=RUNNING
    Worker->>Worker: _request_execution_wrapper()
    
    alt Success
        Worker->>DB: set_request_succeeded()
    else Failure
        Worker->>DB: set_request_failed()
    end
    
    Client->>FastAPI: GET /api/request/{id}
    FastAPI->>DB: get_request_async(id)
    DB-->>FastAPI: Request Object
    FastAPI-->>Client: Return Status/Result
```

**Sources:** [sky/server/requests/executor.py:120-158](), [sky/server/requests/requests.py:82-121](), [tests/common_test_fixtures.py:69-85]()

### Worker Pools

The execution system uses a dedicated thread pool for synchronous requests to avoid blocking the event loop [sky/server/requests/executor.py:99-117]():
- `_REQUEST_THREAD_EXECUTOR`: An `OnDemandThreadExecutor` with a limit of `_REQUEST_THREADS_LIMIT` (128) [sky/server/requests/executor.py:93-117]().
- Long-running requests are typically handled by separate worker processes initialized via `executor_initializer` [sky/server/requests/executor.py:165-185]().

**Sources:** [sky/server/requests/executor.py:90-185]()

## API Server Architecture Diagram

```mermaid
graph TB
    subgraph "Client Layer"
        CLI["sky CLI"]
        SDK["Python SDK"]
    end
    
    subgraph "FastAPI Application (server.py)"
        App["FastAPI app"]
        RBAC["RBACMiddleware"]
        
        subgraph "Routers"
            Jobs["/jobs (jobs/server/server.py)"]
            Serve["/serve (serve/server/server.py)"]
            Users["/users (users/server/server.py)"]
        end
    end
    
    subgraph "Execution Engine (executor.py)"
        Ex["Executor Module"]
        RQ["RequestQueue"]
        
        subgraph "Workers"
            TE["OnDemandThreadExecutor"]
            WP["Worker Processes"]
        end
    end
    
    subgraph "Storage"
        RDB["requests.db (SQLite)"]
        GUS["global_user_state.db"]
        Logs["request_logs (.log files)"]
    end
    
    CLI --> App
    SDK --> App
    App --> RBAC
    RBAC --> Jobs
    RBAC --> Serve
    
    Jobs --> Ex
    Ex --> RQ
    
    RQ --> TE
    RQ --> WP
    
    TE --> RDB
    WP --> RDB
    WP --> Logs
    WP --> GUS
```

**Sources:** [sky/server/server.py:35-113](), [sky/server/requests/executor.py:107-158](), [sky/server/requests/requests.py:202-207]()

## Log Streaming

The server provides real-time log streaming for requests via the `log_streamer` utility [sky/server/stream_utils.py:148-170]().

**Key Features:**
- **Status Updates**: Yields status messages (using `EncodedStatusMessage`) while waiting for a request to reach `RUNNING` status [sky/server/stream_utils.py:81-145]().
- **Tail and Follow**: Supports tailing existing logs and following new output via `aiofiles` [sky/server/stream_utils.py:152-153]().
- **Buffer Management**: Uses `_BUFFER_SIZE` (8KB) and `_BUFFER_TIMEOUT` (20ms) to chunk logs for efficient transport [sky/server/stream_utils.py:25-26]().

**Sources:** [sky/server/stream_utils.py:21-170]()

## Database and State Management

### Request Database
The request database tracks the lifecycle of all API calls.
- Stores metadata for every API call in the `requests` table [sky/server/requests/requests.py:63]().
- Implements retention policies to clean old finished requests via `clean_finished_requests_with_retention` [sky/server/requests/requests.py:133-179]().
- Log files for requests are stored with a `.log` suffix using the `request_id` [sky/server/requests/requests.py:206-207]().

### Global User State
- Stores cluster handles, cloud credentials, and user information [sky/server/server.py:49]().
- Verified users are cached in the request state via `_try_set_basic_auth_user` [sky/server/server.py:166-192]().

**Sources:** [sky/server/requests/requests.py:44-207](), [sky/server/server.py:166-192]()

## Deployment and Configuration

The API server can be configured for production or local use.

- **Authentication**: Supports Basic Auth (checking `global_user_state`), OAuth2 Proxy, and Bearer Tokens [sky/server/server.py:139-163]().
- **Consolidation Mode**: In consolidation mode, managed job launches are routed through the `SHORT` executor to avoid blocking regular launches [sky/jobs/server/server.py:45-47]().
- **Preconditions**: Requests can wait for preconditions (e.g., cluster start completion) before execution [sky/server/requests/preconditions.py:35-50]().

**Sources:** [sky/server/server.py:139-192](), [sky/jobs/server/server.py:33-56](), [sky/server/requests/preconditions.py:1-138]()

## Related Subsystems

For more detailed information on specific aspects of the API server:

- **[API Server Architecture](#6.1)** — FastAPI structure, middleware stack, and REST endpoints.
- **[Request Execution Framework](#6.2)** — Request queue system, worker pools, and lifecycle tracking.
- **[Authentication and Authorization](#6.3)** — RBAC, OAuth2, and multi-user support details.
- **[Database and State Management](#6.4)** — Schema details, SQLite/PostgreSQL support, and concurrency.

---

# Page: API Server Architecture

# API Server Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/reference/api-server/api-server-tunning.rst](docs/source/reference/api-server/api-server-tunning.rst)
- [docs/source/reference/api-server/api-server.rst](docs/source/reference/api-server/api-server.rst)
- [docs/source/serving/serve-high-availability.rst](docs/source/serving/serve-high-availability.rst)
- [sky/jobs/server/server.py](sky/jobs/server/server.py)
- [sky/serve/server/server.py](sky/serve/server/server.py)
- [sky/server/config.py](sky/server/config.py)
- [sky/server/requests/executor.py](sky/server/requests/executor.py)
- [sky/server/requests/preconditions.py](sky/server/requests/preconditions.py)
- [sky/server/requests/queues/base.py](sky/server/requests/queues/base.py)
- [sky/server/requests/request_names.py](sky/server/requests/request_names.py)
- [sky/server/requests/requests.py](sky/server/requests/requests.py)
- [sky/server/rest.py](sky/server/rest.py)
- [sky/server/server.py](sky/server/server.py)
- [sky/server/stream_utils.py](sky/server/stream_utils.py)
- [sky/utils/context.py](sky/utils/context.py)
- [sky/utils/context_utils.py](sky/utils/context_utils.py)
- [sky/utils/debug_utils.py](sky/utils/debug_utils.py)
- [tests/chaos/chaos_proxy.py](tests/chaos/chaos_proxy.py)
- [tests/common_test_fixtures.py](tests/common_test_fixtures.py)
- [tests/smoke_tests/test_cli.py](tests/smoke_tests/test_cli.py)
- [tests/test_api.py](tests/test_api.py)
- [tests/unit_tests/test_sky/server/requests/test_executor.py](tests/unit_tests/test_sky/server/requests/test_executor.py)
- [tests/unit_tests/test_sky/server/requests/test_requests.py](tests/unit_tests/test_sky/server/requests/test_requests.py)
- [tests/unit_tests/test_sky/server/test_config.py](tests/unit_tests/test_sky/server/test_config.py)
- [tests/unit_tests/test_sky/server/test_rest.py](tests/unit_tests/test_sky/server/test_rest.py)
- [tests/unit_tests/test_sky/server/test_server.py](tests/unit_tests/test_sky/server/test_server.py)
- [tests/unit_tests/test_sky/test_sky_logging.py](tests/unit_tests/test_sky/test_sky_logging.py)
- [tests/unit_tests/test_sky/utils/test_debug_utils.py](tests/unit_tests/test_sky/utils/test_debug_utils.py)

</details>



This document covers the SkyPilot API server's FastAPI application structure, middleware stack, REST endpoints, and the separation between local and remote API server modes. The API server provides a REST interface to all SkyPilot operations, enabling both local single-user deployments and remote multi-user team deployments.

For information about request execution and worker pools, see page 6.2. For authentication mechanisms, see page 6.3. For database and state management, see page 6.4.

## FastAPI Application Structure

The SkyPilot API server is implemented using FastAPI with uvicorn as the ASGI server. The application is defined in `sky/server/server.py` and consists of a middleware stack, route handlers, and lifecycle management.

### Application Initialization

The FastAPI application is initialized with a lifespan context manager that handles startup and shutdown tasks:

**Diagram: FastAPI Application Initialization Flow**
```mermaid
graph TB
    AppInit["fastapi.FastAPI(prefix='/api/v1', lifespan=lifespan)"]
    
    subgraph "Startup Tasks (lifespan)"
        ScheduleDaemons["Schedule internal request daemons"]
        BootCheck["Schedule on-boot sky check"]
        CleanupTask["Start cleanup_upload_ids task"]
        LoopMonitor["Start loop_lag_monitor"]
    end
    
    subgraph "Middleware Addition"
        AddMetrics["Add PrometheusMiddleware (optional)"]
        AddVersion["Add APIVersionMiddleware"]
        AddRBAC["Add RBACMiddleware"]
        AddDashboard["Add InternalDashboardPrefixMiddleware"]
        AddShutdown["Add GracefulShutdownMiddleware"]
        AddPath["Add PathCleanMiddleware"]
        AddCache["Add CacheControlStaticMiddleware"]
        AddCORS["Add CORSMiddleware"]
        AddOAuth2["Add OAuth2ProxyMiddleware"]
        AddAuthProxy["Add AuthProxyMiddleware"]
        AddBasicAuth["Add BasicAuthMiddleware (conditional)"]
        AddBearer["Add BearerTokenMiddleware"]
        AddInitAuth["Add InitializeRequestAuthUserMiddleware"]
        AddRequestID["Add RequestIDMiddleware"]
    end
    
    subgraph "Router Inclusion"
        IncludeJobs["Include jobs_rest.router at /jobs"]
        IncludeServe["Include serve_rest.router at /serve"]
        IncludeUsers["Include users_rest.router at /users"]
        IncludeWorkspaces["Include workspaces_rest.router at /workspaces"]
        IncludeVolumes["Include volumes_rest.router at /volumes"]
        IncludeSSH["Include ssh_node_pools_rest.router at /ssh_node_pools"]
        IncludeRecipes["Include recipes_rest.router at /recipes"]
    end
    
    AppInit --> Startup Tasks
    AppInit --> Middleware Addition
    AppInit --> Router Inclusion
```

The application is configured with:
- **API prefix**: All routes are mounted under `/api/v1` [sky/server/server.py:631]().
- **Lifespan manager**: Handles async startup and shutdown tasks such as scheduling background daemons and running on-boot checks [sky/server/server.py:506-538]().

Key initialization steps include:
1. **Internal Daemons**: Scheduling `InternalRequestDaemon` instances for background tasks like cluster and volume status refreshing [sky/server/daemons.py:75-82]().
2. **On-boot Check**: Running a `sky check` request (ID: `skypilot-server-on-boot-check`) to validate cloud configurations [sky/server/constants.py:111]().
3. **Sub-routers**: Mounting specialized routers for jobs, services, users, and storage [sky/server/server.py:689-703]().

Sources: [sky/server/server.py:506-703](), [sky/server/daemons.py:75-82](), [sky/server/constants.py:111]()

### Middleware Stack

Middlewares are added to the FastAPI application in reverse order of execution. The complete middleware stack processes requests in the following order:

**Diagram: Request Processing Through Middleware Stack**
```mermaid
graph TD
    Request["Incoming HTTP Request"]
    
    RequestID["RequestIDMiddleware<br/>Add X-Skypilot-Request-ID"]
    InitAuth["InitializeRequestAuthUserMiddleware<br/>Set request.state.auth_user = None"]
    Bearer["BearerTokenMiddleware<br/>Validate service account tokens"]
    BasicAuth["BasicAuthMiddleware<br/>Validate username/password"]
    AuthProxy["AuthProxyMiddleware<br/>Read X-Auth-Request-Email header"]
    OAuth2["OAuth2ProxyMiddleware<br/>Read oauth2-proxy cookies"]
    CORS["CORSMiddleware<br/>Handle CORS headers"]
    CacheControl["CacheControlStaticMiddleware<br/>Set cache headers for /dashboard/_next"]
    PathClean["PathCleanMiddleware<br/>Prevent path traversal attacks"]
    Shutdown["GracefulShutdownMiddleware<br/>Block requests during shutdown"]
    Dashboard["InternalDashboardPrefixMiddleware<br/>Handle /internal/dashboard prefix"]
    RBAC["RBACMiddleware<br/>Check role-based permissions"]
    Version["APIVersionMiddleware<br/>Validate client/server version"]
    Metrics["PrometheusMiddleware (optional)<br/>Collect request metrics"]
    
    Handler["Route Handler"]
    Response["HTTP Response"]
    
    Request --> RequestID
    RequestID --> InitAuth
    InitAuth --> Bearer
    Bearer --> BasicAuth
    BasicAuth --> AuthProxy
    AuthProxy --> OAuth2
    OAuth2 --> CORS
    CORS --> CacheControl
    CacheControl --> PathClean
    PathClean --> Shutdown
    Shutdown --> Dashboard
    Dashboard --> RBAC
    RBAC --> Version
    Version --> Metrics
    Metrics --> Handler
    Handler --> Response
```

The middleware stack is organized into functional layers:

| Middleware | Purpose | Implementation |
|-----------|---------|---------------|
| `RequestIDMiddleware` | Generates unique request IDs | [sky/server/server.py:191-200]() |
| `RBACMiddleware` | Enforces role-based access control by checking endpoint permissions via `permission_service` | [sky/server/server.py:195-225]() |
| `APIVersionMiddleware` | Validates client/server compatibility and handles version mismatch responses | [sky/server/server.py:602-628]() |
| `GracefulShutdownMiddleware` | Blocks new requests during server shutdown phases | [sky/server/server.py:582-598]() |
| `BasicAuthMiddleware` | Validates basic authentication using `_try_set_basic_auth_user` | [sky/server/server.py:417-434]() |

The authentication middleware stack implements a priority system where OAuth2 proxy or Bearer tokens take precedence over Basic Auth [sky/server/server.py:237-401]().

Sources: [sky/server/server.py:165-434](), [sky/server/server.py:582-628](), [sky/server/auth/loopback.py:1-20]()

## Local vs. Remote Modes

SkyPilot adapts its behavior based on whether the API server is running locally on the user's machine or as a remote service.

### Local API Server Mode
For individual users, SkyPilot typically runs a local API server in the background.
- **Endpoint**: Defaults to `http://127.0.0.1:46580` [sky/server/common.py:61]().
- **Environment**: Automatically inherits local environment variables like `AWS_PROFILE` or `KUBECONFIG` to facilitate seamless cloud access via the request body payloads [sky/server/requests/payloads.py:57-73]().
- **Storage**: Uses local filesystem paths like `~/.sky/api_server/requests.db` [sky/server/constants.py:53]().

### Remote API Server Mode
For multi-user teams, the server is deployed as a central service.
- **Login**: Users connect via `sky api login`, which configures the client to point to the remote endpoint [sky/server/common.py:61]().
- **Isolation**: Client-side environment variables are typically not forwarded unless explicitly configured, ensuring the server uses its own provisioned credentials [sky/server/requests/payloads.py:93-110]().
- **Persistence**: Often uses external databases and persistent volumes for logs [sky/server/constants.py:116]().

Sources: [sky/server/common.py:61-83](), [sky/server/constants.py:53](), [sky/server/requests/payloads.py:57-110]()

## REST Endpoints and Request Mapping

The API server exposes core SkyPilot functionality through a set of RESTful endpoints. Most operations are asynchronous, returning a `RequestId` that the client then monitors.

### Code Entity Mapping: CLI to API

**Diagram: CLI Command to Server Route Mapping**
```mermaid
graph LR
    subgraph "Natural Language / CLI Space"
        LaunchCmd["'sky launch'"]
        StatusCmd["'sky status'"]
        JobsLaunchCmd["'sky jobs launch'"]
        CheckCmd["'sky check'"]
    end

    subgraph "Code Entity Space (API Server)"
        LaunchRoute["POST /launch<br/>(sky.server.server.launch)"]
        StatusRoute["GET /status<br/>(sky.server.server.status)"]
        JobsLaunchRoute["POST /jobs/launch<br/>(sky.jobs.server.server.launch)"]
        CheckRoute["POST /check<br/>(sky.server.server.check)"]
    end

    LaunchCmd --> LaunchRoute
    StatusCmd --> StatusRoute
    JobsLaunchCmd --> JobsLaunchRoute
    CheckCmd --> CheckRoute
```

### Core Request Lifecycle
1. **Payload Construction**: The client SDK wraps task details into a `RequestBody` (e.g., `LaunchBody`) [sky/server/requests/payloads.py:150-160]().
2. **Scheduling**: The server receives the POST request and calls `executor.schedule_request_async()` to put the request into the `RequestQueue` [sky/server/server.py:848]().
3. **Execution**: A worker process (defined in `RequestWorker`) is picked from a pool to execute the logic in `sky/core.py` or `sky/execution.py` [sky/server/requests/executor.py:173-200]().
4. **Monitoring**: The client uses `GET /api/stream` or specific log endpoints to tail logs stored in the server's request log directory [sky/server/requests/requests.py:151-156]().

Sources: [sky/server/server.py:848](), [sky/server/requests/payloads.py:150-160](), [sky/server/requests/executor.py:173-200](), [sky/server/requests/requests.py:151-156]()

## Internal Background Daemons

The API server maintains system state through `InternalRequestDaemon` processes [sky/server/daemons.py:75](). These run independently of user requests to ensure the dashboard and CLI have up-to-date information.

| Daemon ID | Function | Interval | Purpose |
|-----------|----------|----------|---------|
| `cluster_status_refresh` | `refresh_cluster_status_event` | 60s | Updates cluster states (UP, STOPPED, etc.) in `global_user_state` [sky/server/daemons.py:151-164](). |
| `volume_status_refresh` | `refresh_volume_status_event` | 60s | Refreshes status of SkyPilot Volumes [sky/server/daemons.py:167-181](). |
| `managed_job_status_fetch` | `managed_job_status_fetch_event` | 20s | Syncs status of managed jobs from job controllers [sky/server/daemons.py:184-206](). |

These daemons use the `copytruncate` pattern for log rotation to prevent disk exhaustion on the server [sky/server/daemons.py:33-61]().

Sources: [sky/server/daemons.py:33-206](), [sky/server/constants.py:57-61]()

---

# Page: Request Execution Framework

# Request Execution Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [sky/jobs/managed_job_refresh_thread.py](sky/jobs/managed_job_refresh_thread.py)
- [sky/jobs/server/server.py](sky/jobs/server/server.py)
- [sky/serve/server/server.py](sky/serve/server/server.py)
- [sky/server/blob/__init__.py](sky/server/blob/__init__.py)
- [sky/server/blob/blob_storage.py](sky/server/blob/blob_storage.py)
- [sky/server/blob/local_blob_storage.py](sky/server/blob/local_blob_storage.py)
- [sky/server/daemons.py](sky/server/daemons.py)
- [sky/server/requests/executor.py](sky/server/requests/executor.py)
- [sky/server/requests/log_provider.py](sky/server/requests/log_provider.py)
- [sky/server/requests/preconditions.py](sky/server/requests/preconditions.py)
- [sky/server/requests/queues/base.py](sky/server/requests/queues/base.py)
- [sky/server/requests/requests.py](sky/server/requests/requests.py)
- [sky/server/requests/storage.py](sky/server/requests/storage.py)
- [sky/server/server.py](sky/server/server.py)
- [sky/server/stream_utils.py](sky/server/stream_utils.py)
- [sky/utils/context.py](sky/utils/context.py)
- [sky/utils/context_utils.py](sky/utils/context_utils.py)
- [sky/utils/locks.py](sky/utils/locks.py)
- [tests/common_test_fixtures.py](tests/common_test_fixtures.py)
- [tests/test_api.py](tests/test_api.py)
- [tests/unit_tests/test_sky/jobs/test_managed_job_refresh_thread.py](tests/unit_tests/test_sky/jobs/test_managed_job_refresh_thread.py)
- [tests/unit_tests/test_sky/jobs/test_scheduler.py](tests/unit_tests/test_sky/jobs/test_scheduler.py)
- [tests/unit_tests/test_sky/server/blob/__init__.py](tests/unit_tests/test_sky/server/blob/__init__.py)
- [tests/unit_tests/test_sky/server/blob/test_local_blob_storage.py](tests/unit_tests/test_sky/server/blob/test_local_blob_storage.py)
- [tests/unit_tests/test_sky/server/requests/test_executor.py](tests/unit_tests/test_sky/server/requests/test_executor.py)
- [tests/unit_tests/test_sky/server/requests/test_internal_daemon_submission.py](tests/unit_tests/test_sky/server/requests/test_internal_daemon_submission.py)
- [tests/unit_tests/test_sky/server/requests/test_requests.py](tests/unit_tests/test_sky/server/requests/test_requests.py)
- [tests/unit_tests/test_sky/server/test_daemons.py](tests/unit_tests/test_sky/server/test_daemons.py)
- [tests/unit_tests/test_sky/server/test_server.py](tests/unit_tests/test_sky/server/test_server.py)
- [tests/unit_tests/test_sky/test_sky_logging.py](tests/unit_tests/test_sky/test_sky_logging.py)
- [tests/unit_tests/test_sky/utils/test_locks.py](tests/unit_tests/test_sky/utils/test_locks.py)

</details>



The Request Execution Framework manages the lifecycle of API server requests from scheduling through completion. It provides multi-tiered worker pools, environment isolation, and real-time log streaming for requests submitted to the SkyPilot API server.

This page covers request execution mechanics after they have been received by the API server endpoints. For information about the FastAPI server structure and endpoint routing, see [API Server Architecture](6.1). For information about authentication and authorization applied before execution, see [Authentication and Authorization](6.3).

**Key responsibilities:**
- Scheduling requests to appropriate worker pools based on execution duration.
- Executing requests in isolated processes or coroutines.
- Managing per-request environment variables and configuration overrides.
- Streaming logs in real-time to clients.
- Persisting request state and results in SQLite.

**Sources:** [sky/server/requests/executor.py:1-20]()

## Request Lifecycle

### Request States

Requests progress through states defined in the `RequestStatus` enum [sky/server/requests/requests.py:82-90]():

| Status | Description | Terminal |
|--------|-------------|----------|
| `PENDING` | Request created and queued, awaiting execution | No |
| `WAITING` | Request parked (e.g., during retry backoff or for continue conditions) | No |
| `RUNNING` | Request actively executing in a worker | No |
| `SUCCEEDED` | Request completed successfully | Yes |
| `FAILED` | Request failed with an error | Yes |
| `CANCELLED` | Request cancelled by user or system | Yes |

**Sources:** [sky/server/requests/requests.py:82-119]()

### End-to-End Flow

The following diagram illustrates the flow from a client request to the `sky.server.server` endpoints through the `sky.server.requests.executor` and `sky.server.requests.process` modules.

```mermaid
sequenceDiagram
    participant C as "Client (CLI/SDK)"
    participant S as "sky.server.server"
    participant Ex as "sky.server.requests.executor"
    participant Q as "RequestQueue (_backend)"
    participant W as "RequestWorker (Thread)"
    participant Proc as "sky.server.requests.process"
    participant DB as "requests.db (REQUEST_TABLE)"

    C->>S: "POST /jobs/launch"
    S->>Ex: "schedule_request_async()"
    Ex->>DB: "create_if_not_exists_async(PENDING)"
    Ex->>Q: "put_async(request_id)"
    S-->>C: "202 Accepted + request_id"
    
    loop "Worker Poll Loop"
        W->>Q: "get()"
        Q-->>W: "request_id"
        W->>DB: "get_request(PENDING/WAITING)"
        W->>Proc: "BurstableExecutor.submit()"
        W->>DB: "update_status(RUNNING)"
    end
    
    Proc->>Proc: "_request_execution_wrapper()"
    Proc->>Proc: "override_request_env_and_config()"
    Proc->>Proc: "entrypoint()"
    Proc->>DB: "set_request_succeeded/failed()"
    
    C->>S: "GET /api/stream/logs"
    S-->>C: "log_streamer()"
```

**Diagram: Request Lifecycle Sequence**

**Sources:** [sky/server/requests/executor.py:1003-1042](), [sky/server/requests/executor.py:213-254](), [sky/server/requests/requests.py:110-119](), [sky/server/requests/requests.py:147-164]()

### Request Creation and Scheduling

Requests are prepared and scheduled using two main functions in `executor.py`:

1.  **`prepare_request_async`** [sky/server/requests/executor.py:969-1001](): Creates a `Request` object with a unique `request_id`, entrypoint function, and initial `PENDING` status.
2.  **`schedule_request_async`** [sky/server/requests/executor.py:1003-1042](): Schedules the request by enqueuing it to the appropriate `RequestQueue`. It can optionally wait for `preconditions` [sky/server/requests/preconditions.py:13-17]() to be met before enqueuing.

**Sources:** [sky/server/requests/executor.py:969-1072]()

## Worker Pool Architecture

The executor maintains tiered worker pools to optimize resource utilization and response latency.

### Worker Types

SkyPilot distinguishes between `LONG` and `SHORT` requests using `ScheduleType` [sky/server/requests/requests.py:167-171]():

*   **Long Workers** (`ScheduleType.LONG`): Handle resource-intensive operations like cluster provisioning (`sky launch`) or managed job operations. They have fewer guaranteed workers to conserve memory [sky/server/requests/executor.py:7-9]().
*   **Short Workers** (`ScheduleType.SHORT`): Handle quick operations like status checks or log retrieval. They have higher guaranteed parallelism for low latency [sky/server/requests/executor.py:11-15]().

```mermaid
graph TB
    subgraph "Worker Configuration"
        Config["server_config.WorkerConfig"]
        LongConfig["Long: guaranteed=1-4"]
        ShortConfig["Short: guaranteed=4-16"]
    end
    
    subgraph "Long Workers Pool"
        LongQueue["RequestQueue (ScheduleType.LONG)"]
        LongWorker["RequestWorker Thread"]
        LongExec["BurstableExecutor"]
    end
    
    subgraph "Short Workers Pool"
        ShortQueue["RequestQueue (ScheduleType.SHORT)"]
        ShortWorker["RequestWorker Thread"]
        ShortExec["BurstableExecutor"]
    end
    
    subgraph "Coroutine Executor"
        ThreadExec["threads.OnDemandThreadExecutor"]
    end
    
    Config-->LongConfig
    Config-->ShortConfig
    
    LongWorker-->LongQueue
    LongWorker-->LongExec
    
    ShortWorker-->ShortQueue
    ShortWorker-->ShortExec
    ShortWorker-.->ThreadExec
```

**Diagram: Worker Pool Architecture**

**Sources:** [sky/server/requests/executor.py:1-20](), [sky/server/requests/executor.py:173-187]()

### RequestWorker and BurstableExecutor

Each `RequestWorker` runs in a dedicated thread and polls its queue [sky/server/requests/executor.py:213-219](). It submits tasks to a `BurstableExecutor` [sky/server/requests/executor.py:233-235]().

The `BurstableExecutor` (implemented in `sky/server/requests/process.py`) dynamically adjusts the number of worker processes:
*   **Guaranteed Parallelism**: The minimum number of requests the worker can run in parallel [sky/server/requests/executor.py:184-184]().
*   **Burstable Parallelism**: Extra requests that can run if system resources (CPU/Memory) are available [sky/server/requests/executor.py:185-187]().

**Sources:** [sky/server/requests/executor.py:173-338]()

### Queue Backend

Request queues use multiprocessing-safe implementations:

*   **`MULTIPROCESSING`**: Uses `multiprocessing.Queue` via `mp_queue.get_queue()` [sky/server/requests/executor.py:126-127]().
*   **`LOCAL`**: Uses `local_queue.get_queue()` for single-process environments [sky/server/requests/executor.py:128-129]().

**Sources:** [sky/server/requests/executor.py:120-162]()

## Execution Models

### Process Execution

Most requests execute in isolated worker processes via `_request_execution_wrapper` [sky/server/requests/executor.py:414-415]().

```mermaid
flowchart TD
    Start["_request_execution_wrapper"]
    Fetch["Fetch Request from REQUEST_TABLE"]
    Redirect["Redirect stdout/stderr to Request.log_path"]
    Env["override_request_env_and_config()"]
    Exec["Execute Request.entrypoint()"]
    Cleanup["Cleanup caches & common_utils.release_memory()"]
    Success["Update status=RequestStatus.SUCCEEDED"]
    Fail["Update status=RequestStatus.FAILED"]

    Start-->Fetch-->Redirect-->Env-->Exec
    Exec-->|Success|Success
    Exec-->|Exception|Fail
    Success-->Cleanup
    Fail-->Cleanup
```

**Diagram: Process Execution Flow**

**Key aspects:**
1.  **Output Redirection**: Standard output and error are redirected to a log file at `REQUEST_LOG_PATH_PREFIX` [sky/server/requests/requests.py:202-207]().
2.  **Signal Handling**: Sets up handlers to propagate `SIGTERM` as `KeyboardInterrupt` to ensure graceful cleanup [sky/server/requests/executor.py:431-435]().
3.  **Memory Management**: Clears request-level caches and triggers `common_utils.release_memory()` after execution to prevent memory leaks in long-running workers [sky/server/requests/executor.py:555-561]().

**Sources:** [sky/server/requests/executor.py:414-565]()

### Coroutine Execution

Light-weight requests, such as log streaming, execute as coroutines to avoid blocking process-based workers [sky/server/requests/executor.py:863-864]().

These use an `OnDemandThreadExecutor` [sky/server/requests/executor.py:107-117]() which allows higher concurrency (up to 128 threads) for I/O bound tasks without exhausting the main event loop's thread pool [sky/server/requests/executor.py:90-99]().

**Sources:** [sky/server/requests/executor.py:863-967]()

## Environment Isolation

Each request executes with isolated environment variables and SkyPilot configuration.

### Isolation Mechanism

The `override_request_env_and_config` context manager [sky/server/requests/executor.py:345-346]() provides this isolation:

1.  **Environment Variables**: Saves original `os.environ`, applies request-specific variables (e.g., cloud credentials, `USER_ID_ENV_VAR`), and forces `CLICOLOR_FORCE=1` [sky/server/requests/executor.py:350-369]().
2.  **Configuration Override**: Applies `skypilot_config.override_skypilot_config` and `skypilot_config.override_skypilot_config_path` provided in the `RequestBody` [sky/server/requests/executor.py:378-380]().
3.  **Workspace Permissions**: Validates that the user has permission to access the requested workspace via `workspaces_core.reject_request_for_unauthorized_workspace` [sky/server/requests/executor.py:381-394]().

**Sources:** [sky/server/requests/executor.py:345-408]()

## Log Streaming

The log streaming system provides real-time access to request execution logs.

### Streaming Architecture

```mermaid
sequenceDiagram
    participant C as "Client (HTTP Stream)"
    participant S as "sky.server.server"
    participant LS as "stream_utils.log_streamer"
    participant File as "Request.log_path (.log)"

    C->>S: "GET /api/stream/logs"
    S->>LS: "Start log_streamer()"
    loop "Polling Loop"
        LS->>File: "_tail_log_file()"
        File-->>LS: "New lines (chunked)"
        LS-->>C: "Stream chunk (yield)"
    end
    LS-->>C: "Terminate on RequestStatus.finished_status()"
```

**Diagram: Log Streaming Architecture**

**Key implementation details:**
*   **Buffering**: Lines are buffered in memory and flushed in chunks (`_BUFFER_SIZE` 8KB or `_BUFFER_TIMEOUT` 20ms) to improve throughput [sky/server/stream_utils.py:25-26]().
*   **Heartbeats**: Sends a heartbeat payload every 30 seconds to prevent connection timeouts during idle periods [sky/server/stream_utils.py:27-27]().
*   **Rich Support**: Supports streaming `rich` status messages and spinners to terminal clients via `EncodedStatusMessage` [sky/server/stream_utils.py:81-85]().

**Sources:** [sky/server/stream_utils.py:51-146](), [sky/server/stream_utils.py:148-366]()

## Database and State Management

Request state is persisted in a SQLite database defined by `API_SERVER_REQUEST_DB_PATH` [sky/server/constants.py:53-53]().

### Request Serialization

*   **Entrypoints**: Entrypoint functions are pickled and base64 encoded [sky/server/requests/requests.py:230-234]().
*   **Return Values**: Serialized using encoders specific to the request name via `encoders.get_encoder` [sky/server/requests/requests.py:181-183]().
*   **Errors**: Exceptions are serialized via `exceptions.serialize_exception` and stored as pickled objects [sky/server/requests/requests.py:209-218]().

**Sources:** [sky/server/requests/requests.py:147-199](), [sky/server/requests/requests.py:209-255]()

### Retention and Cleanup

A background daemon cleans up finished requests based on `DEFAULT_REQUESTS_RETENTION_HOURS` (default 24 hours) [sky/server/requests/requests.py:74-74](). The `clean_finished_requests_with_retention` function removes records from the database and deletes associated log files [sky/server/requests/requests.py:1203-1277]().

**Sources:** [sky/server/requests/requests.py:1203-1277]()

---

# Page: Authentication and Authorization

# Authentication and Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/extension/linting.py](docs/source/extension/linting.py)
- [docs/source/images/client-server/google-auth-initial-setup.png](docs/source/images/client-server/google-auth-initial-setup.png)
- [docs/source/images/client-server/google-auth-setup.png](docs/source/images/client-server/google-auth-setup.png)
- [docs/source/images/client-server/login.png](docs/source/images/client-server/login.png)
- [docs/source/images/client-server/microsoft-auth-initial.png](docs/source/images/client-server/microsoft-auth-initial.png)
- [docs/source/reference/auth.rst](docs/source/reference/auth.rst)
- [sky/dashboard/src/components/elements/version-display.jsx](sky/dashboard/src/components/elements/version-display.jsx)
- [sky/jobs/server/server.py](sky/jobs/server/server.py)
- [sky/serve/server/server.py](sky/serve/server/server.py)
- [sky/server/auth/oauth2_proxy.py](sky/server/auth/oauth2_proxy.py)
- [sky/server/plugins.py](sky/server/plugins.py)
- [sky/server/requests/executor.py](sky/server/requests/executor.py)
- [sky/server/requests/preconditions.py](sky/server/requests/preconditions.py)
- [sky/server/requests/queues/base.py](sky/server/requests/queues/base.py)
- [sky/server/requests/requests.py](sky/server/requests/requests.py)
- [sky/server/server.py](sky/server/server.py)
- [sky/server/stream_utils.py](sky/server/stream_utils.py)
- [sky/users/permission.py](sky/users/permission.py)
- [sky/users/rbac.py](sky/users/rbac.py)
- [sky/users/server.py](sky/users/server.py)
- [sky/utils/context.py](sky/utils/context.py)
- [sky/utils/context_utils.py](sky/utils/context_utils.py)
- [tests/common_test_fixtures.py](tests/common_test_fixtures.py)
- [tests/test_api.py](tests/test_api.py)
- [tests/unit_tests/test_sky/server/auth/test_oauth2_proxy.py](tests/unit_tests/test_sky/server/auth/test_oauth2_proxy.py)
- [tests/unit_tests/test_sky/server/requests/test_executor.py](tests/unit_tests/test_sky/server/requests/test_executor.py)
- [tests/unit_tests/test_sky/server/requests/test_requests.py](tests/unit_tests/test_sky/server/requests/test_requests.py)
- [tests/unit_tests/test_sky/server/test_plugins.py](tests/unit_tests/test_sky/server/test_plugins.py)
- [tests/unit_tests/test_sky/server/test_server.py](tests/unit_tests/test_sky/server/test_server.py)
- [tests/unit_tests/test_sky/test_sky_logging.py](tests/unit_tests/test_sky/test_sky_logging.py)
- [tests/unit_tests/test_sky/users/test_permission.py](tests/unit_tests/test_sky/users/test_permission.py)
- [tests/unit_tests/test_sky/users/test_server.py](tests/unit_tests/test_sky/users/test_server.py)
- [tests/unit_tests/test_sky/users/test_viewer_route_coverage.py](tests/unit_tests/test_sky/users/test_viewer_route_coverage.py)

</details>



This document describes the authentication and authorization mechanisms in the SkyPilot API server. It covers the supported authentication methods (Basic Auth, OAuth2 Proxy, Service Account Tokens, Auth Proxy Headers), the middleware stack that processes requests, role-based access control (RBAC), and multi-user support.

## Overview

SkyPilot's API server is built on FastAPI and uses a layered middleware architecture to handle identity and access management. It supports multiple concurrent authentication strategies, allowing for human users (via Dashboard/CLI) and programmatic access (via Service Accounts) to coexist.

### Key Components
- **Identity Providers**: Supports Basic Auth, OIDC (via OAuth2 Proxy), and JWT-based Service Accounts.
- **Middleware Stack**: A chain of Starlette/FastAPI middlewares that extract and verify credentials.
- **RBAC Engine**: Uses [Casbin](https://casbin.org/) for fine-grained policy enforcement based on roles and paths.
- **User State**: Managed via `global_user_state` which interfaces with the underlying database (SQLite/PostgreSQL) to store user metadata and hashed credentials.

Sources: [sky/server/server.py:1-108](), [sky/users/permission.py:44-80]()

---

## Authentication Middleware Stack

The authentication system is implemented as a series of middleware components that process each request. The order of middleware determines the precedence of authentication methods.

### Middleware Execution Order

The diagram below illustrates the flow of a request through the authentication and authorization layers.

**Request Flow to Code Entity Mapping**

```mermaid
graph TB
    Request["HTTP Request"] --> RequestID["RequestIDMiddleware<br/>(sky/server/server.py:191)"]
    RequestID --> InitAuth["InitAuthUserMiddleware<br/>(Sets request.state.auth_user = None)"]
    InitAuth --> BearerToken["BearerTokenMiddleware<br/>(sky/server/server.py:259)"]
    BearerToken --> BasicAuth["BasicAuthMiddleware<br/>(sky/server/server.py:207)"]
    BasicAuth --> AuthProxy["AuthProxyMiddleware<br/>(sky/server/server.py:387)"]
    AuthProxy --> OAuth2Proxy["OAuth2ProxyMiddleware<br/>(sky/server/auth/oauth2_proxy.py:39)"]
    OAuth2Proxy --> RBAC["RBACMiddleware<br/>(sky/server/server.py:195)"]
    RBAC --> Endpoint["FastAPI Route Handler"]

    subgraph "Identity Verification"
        BearerToken -.-> JWT["TokenService.verify_token<br/>(sky/users/token_service.py:166)"]
        BasicAuth -.-> Crypt["passlib.crypt_ctx<br/>(sky/server/common.py:115)"]
        AuthProxy -.-> Headers["X-Auth-Request-Email"]
    end
```

Sources: [sky/server/server.py:195-204](), [sky/server/server.py:207-418](), [sky/server/auth/oauth2_proxy.py:39-53](), [sky/users/token_service.py:166-190]()

### Identity Extraction Logic

1.  **BearerTokenMiddleware**: Specifically handles service account tokens. It checks for an `Authorization: Bearer sky_...` header. If valid, it decodes the JWT using `TokenService.verify_token` and sets `request.state.auth_user` to the corresponding user object from `global_user_state`. [sky/server/server.py:259-383](), [sky/users/token_service.py:166-180]()
2.  **BasicAuthMiddleware**: Active when `ENABLE_BASIC_AUTH` is set. It decodes the `Authorization: Basic` header and verifies the password against the hash stored in the database using `common.crypt_ctx.verify`. [sky/server/server.py:207-256]()
3.  **AuthProxyMiddleware**: Used when an external proxy (like an Ingress controller) handles authentication. It reads the user identity from a trusted header (default: `X-Auth-Request-Email`) and maps it to a SkyPilot user. [sky/server/server.py:387-418]()
4.  **OAuth2ProxyMiddleware**: Handles authentication by delegating to an `oauth2-proxy` service. It can forward requests to `/oauth2/*` or verify existing sessions by calling the proxy's `/oauth2/auth` endpoint. [sky/server/auth/oauth2_proxy.py:55-132]()

---

## Authentication Methods

### 1. Basic Authentication
Basic auth is used primarily for simple multi-user setups. Users are managed via the `sky api user` commands or the dashboard.
- **Implementation**: Uses `passlib.context.CryptContext` with `bcrypt` as the primary hashing algorithm. [sky/server/common.py:115-118]()
- **Verification**: The `_try_set_basic_auth_user` helper splits the decoded header and verifies credentials against `global_user_state.get_user_by_name`. [sky/server/server.py:166-193]()
- **User Creation**: The `user_create` endpoint hashes the password and generates a user ID. [sky/users/server.py:113-143]()

### 2. OAuth2 Proxy (OIDC)
For enterprise deployments, SkyPilot integrates with OIDC providers (Google, Okta, Azure AD) via `oauth2-proxy`.
- **Architecture**: The `OAuth2ProxyMiddleware` acts as a client to the `oauth2-proxy` service. It extracts user info from headers returned by the proxy's auth check. [sky/server/auth/oauth2_proxy.py:114-151]()
- **User Sync**: When a user is successfully authenticated via the proxy, they are automatically added to `global_user_state` and assigned a default role via `permission.permission_service.add_user_if_not_exists`. [sky/server/auth/oauth2_proxy.py:162-166]()

### 3. Service Accounts & Bearer Tokens
Service accounts allow for programmatic access without session cookies.
- **Token Generation**: Handled by `TokenService.create_token`. It generates a JWT containing claims like `u` (user ID), `k` (token ID), and `exp` (expiration). [sky/users/token_service.py:99-164]()
- **Token Format**: JWT tokens prefixed with `sky_`. [sky/users/token_service.py:150-153]()
- **Security**: The `TokenService` manages a `jwt_secret` stored in the system configuration database. [sky/users/token_service.py:60-97]()

---

## Role-Based Access Control (RBAC)

Authorization is enforced by the `RBACMiddleware` using a Casbin-based policy engine.

### Permission Enforcement Flow

```mermaid
graph LR
    User["Auth User ID"] --> Enforcer["PermissionService.enforcer<br/>(casbin.SyncedEnforcer)"]
    RequestPath["Request Path<br/>(e.g. /api/jobs/launch)"] --> Enforcer
    RequestMethod["HTTP Method<br/>(POST/GET/DELETE)"] --> Enforcer
    
    Enforcer --> PolicyDB["CasbinRule Table<br/>(sky/users/permission.py:69)"]
    PolicyDB --> Decision{"Allowed?"}
    
    Decision -->|Yes| Next["call_next(request)"]
    Decision -->|No| Forbidden["403 Forbidden"]
```

**Key Functions:**
- `PermissionService.initialize`: Sets up the `SyncedEnforcer` with a SQLAlchemy adapter and the Casbin model configuration. [sky/users/permission.py:53-79]()
- `PermissionService._maybe_initialize_policies`: Seeds the database with default roles (`admin`, `user`, `viewer`) and assigns permissions. [sky/users/permission.py:85-87]()
- `PermissionService.check_endpoint_permission`: The primary method called by `RBACMiddleware` to validate if a user can access a specific path and method. [sky/users/permission.py:194-222]()

Sources: [sky/users/permission.py:44-101](), [sky/users/permission.py:194-222](), [sky/server/server.py:195-219]()

---

## Multi-User Support and Identity

SkyPilot tracks user identity across the client-server boundary to support multi-tenancy and auditing.

### User Types
The system distinguishes between several user types via `get_user_type`:
- `SA`: Service accounts (IDs starting with `sa-`).
- `SYSTEM`: Internal server identities.
- `BASIC`: Users authenticated via username/password.
- `SSO`: Users authenticated via OAuth2/OIDC.
- `LEGACY`: Default for existing users without specific metadata.

Sources: [sky/users/server.py:44-61]()

### User Management Implementation
The `sky/users/server.py` router provides endpoints for managing the user lifecycle:
- `GET /users`: Lists all non-service account users and their roles. [sky/users/server.py:68-93]()
- `POST /create`: Creates a new basic auth user. [sky/users/server.py:112-143]()
- `POST /update`: Allows admins to change user roles or passwords. [sky/users/server.py:145-195]()

### Plugin Integration
Plugins can extend the RBAC system by registering custom rules during installation. This is handled via `ExtensionContext.register_rbac_rule`, which allows plugins to protect their own custom endpoints. [sky/server/plugins.py:177-195]()

Sources: [sky/server/plugins.py:177-195](), [sky/users/permission.py:103-122]()

---

# Page: Database and State Management

# Database and State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/examples/auto-failover.rst](docs/source/examples/auto-failover.rst)
- [docs/source/getting-started/installation.rst](docs/source/getting-started/installation.rst)
- [docs/source/getting-started/quickstart.rst](docs/source/getting-started/quickstart.rst)
- [docs/source/getting-started/tutorial.rst](docs/source/getting-started/tutorial.rst)
- [docs/source/reference/job-queue.rst](docs/source/reference/job-queue.rst)
- [docs/source/running-jobs/distributed-jobs.rst](docs/source/running-jobs/distributed-jobs.rst)
- [sky/backends/backend_utils.py](sky/backends/backend_utils.py)
- [sky/backends/cloud_vm_ray_backend.py](sky/backends/cloud_vm_ray_backend.py)
- [sky/catalog/data_fetchers/fetch_nebius.py](sky/catalog/data_fetchers/fetch_nebius.py)
- [sky/cli.py](sky/cli.py)
- [sky/core.py](sky/core.py)
- [sky/execution.py](sky/execution.py)
- [sky/global_user_state.py](sky/global_user_state.py)
- [sky/setup_files/dependencies.py](sky/setup_files/dependencies.py)
- [sky/setup_files/setup.py](sky/setup_files/setup.py)
- [sky/utils/cli_utils/status_utils.py](sky/utils/cli_utils/status_utils.py)
- [sky/utils/db/db_utils.py](sky/utils/db/db_utils.py)
- [tests/load_tests/db_scale_tests/README.md](tests/load_tests/db_scale_tests/README.md)
- [tests/load_tests/db_scale_tests/README_POSTGRES.md](tests/load_tests/db_scale_tests/README_POSTGRES.md)
- [tests/load_tests/db_scale_tests/cleanup_postgres_clusters.py](tests/load_tests/db_scale_tests/cleanup_postgres_clusters.py)
- [tests/load_tests/db_scale_tests/cleanup_postgres_managed_jobs.py](tests/load_tests/db_scale_tests/cleanup_postgres_managed_jobs.py)
- [tests/load_tests/db_scale_tests/cleanup_test_cluster_history.py](tests/load_tests/db_scale_tests/cleanup_test_cluster_history.py)
- [tests/load_tests/db_scale_tests/cleanup_test_clusters.py](tests/load_tests/db_scale_tests/cleanup_test_clusters.py)
- [tests/load_tests/db_scale_tests/cleanup_test_managed_jobs.py](tests/load_tests/db_scale_tests/cleanup_test_managed_jobs.py)
- [tests/load_tests/db_scale_tests/create_aws_postgres_db.sh](tests/load_tests/db_scale_tests/create_aws_postgres_db.sh)
- [tests/load_tests/db_scale_tests/inject_minimal_test.py](tests/load_tests/db_scale_tests/inject_minimal_test.py)
- [tests/load_tests/db_scale_tests/inject_postgres_clusters.py](tests/load_tests/db_scale_tests/inject_postgres_clusters.py)
- [tests/load_tests/db_scale_tests/inject_postgres_managed_jobs.py](tests/load_tests/db_scale_tests/inject_postgres_managed_jobs.py)
- [tests/load_tests/db_scale_tests/inject_production_scale_data.py](tests/load_tests/db_scale_tests/inject_production_scale_data.py)
- [tests/load_tests/db_scale_tests/inject_test_cluster_history.py](tests/load_tests/db_scale_tests/inject_test_cluster_history.py)
- [tests/load_tests/db_scale_tests/inject_test_clusters.py](tests/load_tests/db_scale_tests/inject_test_clusters.py)
- [tests/load_tests/db_scale_tests/inject_test_managed_jobs.py](tests/load_tests/db_scale_tests/inject_test_managed_jobs.py)
- [tests/load_tests/db_scale_tests/run_scale_test.py](tests/load_tests/db_scale_tests/run_scale_test.py)
- [tests/load_tests/db_scale_tests/sample_based_generator.py](tests/load_tests/db_scale_tests/sample_based_generator.py)
- [tests/load_tests/db_scale_tests/scale_test_utils.py](tests/load_tests/db_scale_tests/scale_test_utils.py)
- [tests/load_tests/db_scale_tests/test_large_production_performance.sh](tests/load_tests/db_scale_tests/test_large_production_performance.sh)
- [tests/load_tests/db_scale_tests/verify_dashboard_browser.py](tests/load_tests/db_scale_tests/verify_dashboard_browser.py)
- [tests/test_smoke.py](tests/test_smoke.py)
- [tests/test_yamls/consolidation_mode_config.yaml](tests/test_yamls/consolidation_mode_config.yaml)
- [tests/unit_tests/test_sky/utils/test_db_utils.py](tests/unit_tests/test_sky/utils/test_db_utils.py)

</details>



This page documents SkyPilot's database architecture and state management systems. It covers the schema and implementation of the Global User State database, the API Server Request database, the remote Job database, database engine configuration (SQLite vs PostgreSQL), concurrency control mechanisms, and graceful shutdown procedures.

For information about the API Server request execution framework that uses the Request database, see [6.2 Request Execution Framework](). For information about authentication and user management, see [6.3 Authentication and Authorization]().

---

## Database Architecture Overview

SkyPilot uses multiple databases to track different aspects of system state. The primary storage for local cluster state is the `global_user_state`, while the API server uses a dedicated request database to manage task execution lifecycles.

### System State Data Flow
Title: Database and State Architecture
```mermaid
graph TB
    subgraph "Client/API Server"
        GlobalState["global_user_state DB<br/>(state.db)"]
        RequestDB["Request Database<br/>(requests.db)"]
        
        GlobalState --- ClusterTable["clusters table"]
        GlobalState --- UserTable["users table"]
        GlobalState --- VolumeTable["volumes table"]
        GlobalState --- HistoryTable["cluster_history table"]
        
        RequestDB --- RequestTable["requests table"]
    end
    
    subgraph "Remote Cluster (Skylet)"
        JobDB["Job Database<br/>(jobs.db)"]
        
        JobDB --- JobsTable["jobs table"]
    end
    
    subgraph "Database Engines"
        SQLite["SQLite<br/>(default, local)"]
        PostgreSQL["PostgreSQL<br/>(optional, external)"]
    end
    
    GlobalState -.uses.-> SQLite
    GlobalState -.uses.-> PostgreSQL
    RequestDB -.uses.-> SQLite
    RequestDB -.uses.-> PostgreSQL
    JobDB -.uses.-> SQLite
```

**Sources:** [sky/global_user_state.py:1-200](), [sky/server/requests/requests.py:1-49]()

---

## Global User State Database

The Global User State database (`state.db`) is the primary persistent store for SkyPilot's cluster and resource state. It is accessed by both the CLI and API server.

### Database Schema

The database contains the following tables defined via SQLAlchemy in `sky/global_user_state.py`:

| Table | Purpose | Key Columns |
|-------|---------|-------------|
| `config` | Key-value configuration storage | `key`, `value` | [sky/global_user_state.py:68-73]() |
| `users` | User account information | `id`, `name`, `password`, `preferred_workspace` | [sky/global_user_state.py:75-89]() |
| `clusters` | Active cluster state and metadata | `name`, `status`, `handle`, `owner`, `workspace` | [sky/global_user_state.py:91-140]() |
| `storage` | Storage mount state | `name`, `status`, `handle` | [sky/global_user_state.py:142-150]() |
| `volumes` | Persistent volume state | `name`, `status`, `handle`, `workspace` | [sky/global_user_state.py:152-173]() |
| `cluster_history` | Historical cluster usage for cost tracking | `cluster_hash`, `num_nodes`, `usage_intervals` | [sky/global_user_state.py:175-200]() |

### Clusters Table Schema

The `clusters` table is the core table tracking cluster state:

```python
# Detailed schema from sky/global_user_state.py:91-140
cluster_table = sqlalchemy.Table(
    'clusters',
    Base.metadata,
    sqlalchemy.Column('name', sqlalchemy.Text, primary_key=True),
    sqlalchemy.Column('launched_at', sqlalchemy.Integer),
    sqlalchemy.Column('handle', sqlalchemy.LargeBinary),
    sqlalchemy.Column('last_use', sqlalchemy.Text),
    sqlalchemy.Column('status', sqlalchemy.Text),
    sqlalchemy.Column('autostop', sqlalchemy.Integer, server_default='-1'),
    sqlalchemy.Column('to_down', sqlalchemy.Integer, server_default='0'),
    sqlalchemy.Column('metadata', sqlalchemy.Text, server_default='{}'),
    sqlalchemy.Column('owner', sqlalchemy.Text, server_default=None),
    sqlalchemy.Column('workspace', sqlalchemy.Text, server_default=constants.SKYPILOT_DEFAULT_WORKSPACE),
    sqlalchemy.Column('is_managed', sqlalchemy.Integer, server_default='0'),
    sqlalchemy.Column('cloud', sqlalchemy.Text, server_default=None),
    sqlalchemy.Column('region', sqlalchemy.Text, server_default=None),
    sqlalchemy.Column('zone', sqlalchemy.Text, server_default=None),
)
```

**Sources:** [sky/global_user_state.py:91-140]()

### Database Engine Selection: SQLite vs PostgreSQL

SkyPilot uses SQLAlchemy to abstract the underlying database engine. The choice between SQLite and PostgreSQL is typically determined by environment configuration.

- **SQLite (default)**: Used for local single-user mode. Database is typically stored in `~/.sky/state.db`. [sky/global_user_state.py:1-25]()
- **PostgreSQL**: Used for multi-user or high-availability API server deployments, utilizing dialects like `postgresql`. [sky/global_user_state.py:23-25]()
- **Driver Support**: SkyPilot requires `sqlalchemy>=2.0.16` for async engine support and uses `aiosqlite` for SQLite and `asyncpg` or `psycopg2-binary` for PostgreSQL. [sky/setup_files/dependencies.py:77-85]()

---

## Request Database (API Server)

The Request database tracks the lifecycle of API requests submitted to the SkyPilot API server. It separates short-running and long-running requests into different execution paths.

### Request Execution Flow
Title: API Request State Management
```mermaid
graph LR
    subgraph "Request Lifecycle"
        NewReq["New Request"] --> PENDING["RequestStatus.PENDING"]
        PENDING --> RUNNING["RequestStatus.RUNNING"]
        RUNNING --> SUCCEEDED["RequestStatus.SUCCEEDED"]
        RUNNING --> FAILED["RequestStatus.FAILED"]
    end
    
    subgraph "Code Entities"
        Worker["RequestWorker<br/>(executor.py)"]
        ReqDB["requests_lib<br/>(requests.py)"]
    end
    
    Worker -- "polls" --> ReqDB
    ReqDB -- "updates status" --> PENDING
    Worker -- "executes" --> RUNNING
```

**Sources:** [sky/server/requests/requests.py:1-49](), [sky/backends/backend_utils.py:49]()

---

## Job Database (Remote Clusters)

The Job database (`jobs.db`) runs on each remote cluster (managed by the `Skylet` agent) to track jobs executed on that cluster.

### Remote Job Status Lifecycle

Jobs on the remote cluster transition through several states defined in `Status` (from `status_lib`):

| Status | Description |
|--------|-------------|
| `INIT` | Ongoing provisioning or runtime setup | [sky/core.py:148-152]() |
| `UP` | Provisioning and runtime setup have succeeded; cluster is live | [sky/core.py:157-158]() |
| `STOPPED` | The cluster is stopped and storage is persisted | [sky/core.py:160-161]() |

**Sources:** [sky/core.py:148-161](), [sky/utils/status_lib.py:1-13]()

---

## Concurrency Control

SkyPilot implements multiple layers of concurrency control to prevent race conditions during state updates across CLI and API server processes.

### 1. SQLite WAL Mode
To reduce locking issues in multi-process environments (e.g., CLI and API server both accessing `state.db`), SkyPilot enables **Write-Ahead Logging (WAL)** when supported by the OS. [sky/global_user_state.py:23-25]()

### 2. File and Resource Locking
Coarse-grained locks are used for operations that affect shared resources, such as cluster status updates or workspace management.

- **Cluster Status Lock**: `CLUSTER_STATUS_LOCK_TIMEOUT_SECONDS = 20` [sky/backends/backend_utils.py:141]()
- **Cluster Status Cache**: `CLUSTER_STATUS_CACHE_DURATION_SECONDS = 2` [sky/backends/backend_utils.py:143-145]()
- **Workspace Lock**: `WORKSPACE_LOCK_TIMEOUT_SECONDS = 10` [sky/backends/backend_utils.py:148]()
- **File Mounts Lock**: `CLUSTER_FILE_MOUNTS_LOCK_TIMEOUT_SECONDS = 10` [sky/backends/backend_utils.py:147]()

### 3. Request Serialization
The API server utilizes a request queue and worker pools to manage execution. This ensures that long-running operations like `PROVISION` or `SETUP` do not conflict with each other on the same cluster resources. [sky/execution.py:48-60]()

**Sources:** [sky/backends/backend_utils.py:141-150](), [sky/execution.py:48-60]()

---

## Graceful Shutdown

SkyPilot ensures state consistency during shutdown through signal handling and state persistence.

### Shutdown and State Persistence
1. **Cluster State**: The `global_user_state` is updated during the `DOWN` stage of a task's life cycle. [sky/execution.py:59]()
2. **Autostop Persistence**: When a cluster is re-launched to update hooks (like preemption hooks), SkyPilot reads the prior autostop value and `to_down` flag from local state to ensure existing autostop configurations are not wiped. [sky/execution.py:158-183]()
3. **Database Retries**: SkyPilot implements retry logic for database operations to handle transient failures or "Database is locked" errors during high concurrency. [sky/global_user_state.py:41](), [sky/global_user_state.py:59-64]()

**Sources:** [sky/execution.py:59-183](), [sky/global_user_state.py:41-64]()

---

# Page: Web Dashboard

# Web Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sky/dashboard/.eslintrc.json](sky/dashboard/.eslintrc.json)
- [sky/dashboard/package-lock.json](sky/dashboard/package-lock.json)
- [sky/dashboard/package.json](sky/dashboard/package.json)
- [sky/dashboard/src/components/clusters.jsx](sky/dashboard/src/components/clusters.jsx)
- [sky/dashboard/src/components/elements/icons.jsx](sky/dashboard/src/components/elements/icons.jsx)
- [sky/dashboard/src/components/elements/sidebar.jsx](sky/dashboard/src/components/elements/sidebar.jsx)
- [sky/dashboard/src/components/infra.jsx](sky/dashboard/src/components/infra.jsx)
- [sky/dashboard/src/components/jobs.jsx](sky/dashboard/src/components/jobs.jsx)
- [sky/dashboard/src/components/users.jsx](sky/dashboard/src/components/users.jsx)
- [sky/dashboard/src/components/utils.jsx](sky/dashboard/src/components/utils.jsx)
- [sky/dashboard/src/components/workspaces.jsx](sky/dashboard/src/components/workspaces.jsx)
- [sky/dashboard/src/data/connectors/clusters.jsx](sky/dashboard/src/data/connectors/clusters.jsx)
- [sky/dashboard/src/data/connectors/infra.jsx](sky/dashboard/src/data/connectors/infra.jsx)
- [sky/dashboard/src/data/connectors/jobs.jsx](sky/dashboard/src/data/connectors/jobs.jsx)
- [sky/dashboard/src/data/connectors/users.js](sky/dashboard/src/data/connectors/users.js)
- [sky/dashboard/src/data/connectors/workspaces.jsx](sky/dashboard/src/data/connectors/workspaces.jsx)
- [sky/dashboard/src/hooks/useTour.js](sky/dashboard/src/hooks/useTour.js)
- [sky/dashboard/src/lib/README.md](sky/dashboard/src/lib/README.md)
- [sky/dashboard/src/lib/cache-preloader.js](sky/dashboard/src/lib/cache-preloader.js)
- [sky/dashboard/src/lib/cache.js](sky/dashboard/src/lib/cache.js)
- [sky/dashboard/src/lib/cache.test.js](sky/dashboard/src/lib/cache.test.js)
- [sky/dashboard/src/lib/jobs-cache-manager.js](sky/dashboard/src/lib/jobs-cache-manager.js)
- [sky/dashboard/src/pages/_app.js](sky/dashboard/src/pages/_app.js)
- [sky/dashboard/src/pages/clusters/[cluster].js](sky/dashboard/src/pages/clusters/[cluster].js)
- [sky/dashboard/src/pages/clusters/[cluster]/[job].js](sky/dashboard/src/pages/clusters/[cluster]/[job].js)
- [sky/dashboard/src/pages/jobs/[job].js](sky/dashboard/src/pages/jobs/[job].js)
- [sky/dashboard/src/plugins/PluginProvider.jsx](sky/dashboard/src/plugins/PluginProvider.jsx)
- [sky/dashboard/src/utils/csp.js](sky/dashboard/src/utils/csp.js)
- [sky/jobs/server/utils.py](sky/jobs/server/utils.py)
- [sky/server/csp_utils.py](sky/server/csp_utils.py)
- [sky/server/html/authorize_page.html](sky/server/html/authorize_page.html)
- [tests/unit_tests/test_sky/server/test_csp_utils.py](tests/unit_tests/test_sky/server/test_csp_utils.py)

</details>



The Web Dashboard is a React-based web application that provides a graphical interface for monitoring and managing SkyPilot resources. It displays information about clusters, managed jobs, infrastructure (Kubernetes contexts, SSH node pools, Slurm clusters), workspaces, users, and storage volumes. The dashboard communicates with the SkyPilot API Server via REST endpoints and implements advanced caching and progressive loading strategies to optimize performance.

For information about the API Server backend that serves data to the dashboard, see [API Server](#6). For details about authentication mechanisms, see [Authentication and Authorization](#6.3).

---

## Architecture and Component Structure

The dashboard follows a layered architecture with React components organized by functionality, data connectors for API communication, and a sophisticated caching system for performance optimization.

### Component Organization

```mermaid
graph TB
    subgraph "Pages (Next.js Routing)"
        IndexPage["pages/index.js<br/>Dashboard Home"]
        ClustersPage["pages/clusters/index.js<br/>Clusters List"]
        JobsPage["pages/jobs/index.js<br/>Jobs List"]
        InfraPage["pages/infra/index.js<br/>Infrastructure View"]
        UsersPage["pages/users/index.js<br/>Users Management"]
        WorkspacesPage["pages/workspaces/index.js<br/>Workspaces View"]
        ClusterDetailPage["pages/clusters/[cluster].js<br/>Cluster Details"]
        JobDetailPage["pages/jobs/[job].js<br/>Job Details"]
    end
    
    subgraph "View Components"
        ClustersComp["components/clusters.jsx<br/>Clusters Component"]
        JobsComp["components/jobs.jsx<br/>ManagedJobs Component"]
        InfraComp["components/infra.jsx<br/>InfrastructureSection"]
        UsersComp["components/users.jsx<br/>Users Component"]
        WorkspacesComp["components/workspaces.jsx<br/>Workspaces Component"]
    end
    
    subgraph "Data Layer"
        ClusterConnector["data/connectors/clusters.jsx<br/>getClusters()"]
        JobsConnector["data/connectors/jobs.jsx<br/>getManagedJobs()"]
        InfraConnector["data/connectors/infra.jsx<br/>getWorkspaceInfrastructure()"]
        UsersConnector["data/connectors/users.js<br/>getUsers()"]
        WorkspacesConnector["data/connectors/workspaces.jsx<br/>getWorkspaces()"]
        APIClient["data/connectors/client.js<br/>apiClient"]
    end
    
    subgraph "Caching System"
        DashboardCache["lib/cache.js<br/>DashboardCache"]
        CachePreloader["lib/cache-preloader.js<br/>CachePreloader"]
    end
    
    subgraph "API Server"
        APIServer["FastAPI Server<br/>REST Endpoints"]
    end
    
    IndexPage --> ClustersPage
    IndexPage --> JobsPage
    IndexPage --> InfraPage
    
    ClustersPage --> ClustersComp
    JobsPage --> JobsComp
    InfraPage --> InfraComp
    UsersPage --> UsersComp
    WorkspacesPage --> WorkspacesComp
    
    ClustersComp --> ClusterConnector
    JobsComp --> JobsConnector
    InfraComp --> InfraConnector
    UsersComp --> UsersConnector
    WorkspacesComp --> WorkspacesConnector
    
    ClusterConnector --> DashboardCache
    JobsConnector --> DashboardCache
    InfraConnector --> DashboardCache
    UsersConnector --> DashboardCache
    WorkspacesConnector --> DashboardCache
    
    DashboardCache --> APIClient
    CachePreloader --> DashboardCache
    
    APIClient --> APIServer
```

**Sources:** [sky/dashboard/src/components/clusters.jsx:162-210](), [sky/dashboard/src/components/jobs.jsx:6-78](), [sky/dashboard/src/components/infra.jsx:175-197](), [sky/dashboard/src/data/connectors/clusters.jsx:75-162](), [sky/dashboard/src/data/connectors/jobs.jsx:119-211](), [sky/dashboard/src/lib/cache.js:1-50]()

The dashboard is built using Next.js for routing and React for the UI. Each page component imports view components that handle rendering and state management, while data connector functions abstract API communication. For details, see [Dashboard Architecture and Components](#7.1).

---

## Data Management and Caching

The dashboard implements a sophisticated caching system to minimize redundant API calls and improve page switching performance.

### DashboardCache System

The `DashboardCache` class provides a generalized caching mechanism for all API responses:

```mermaid
graph TB
    subgraph "Cache Access Flow"
        Component["React Component"]
        CacheGet["dashboardCache.get(fn, args)"]
        CheckCache{"Cache Valid?"}
        ReturnCached["Return Cached Data"]
        FetchData["Execute fetchFunction()"]
        UpdateCache["Update Cache Entry"]
        BackgroundRefresh["Background Refresh Job"]
    end
    
    subgraph "Cache Storage"
        CacheMap["Map<key, CacheEntry><br/>- data<br/>- lastUpdated"]
        PendingRequests["Map<key, Promise><br/>Request Deduplication"]
        BackgroundJobs["Map<key, Promise><br/>Background Refresh Tracking"]
    end
    
    Component --> CacheGet
    CacheGet --> CheckCache
    CheckCache -->|"Yes (age < TTL)"| ReturnCached
    CheckCache -->|"No (stale/missing)"| FetchData
    ReturnCached --> BackgroundRefresh
    FetchData --> UpdateCache
    UpdateCache --> Component
    BackgroundRefresh --> FetchData
    
    CacheGet --> CacheMap
    CacheGet --> PendingRequests
    BackgroundRefresh --> BackgroundJobs
```

**Sources:** [sky/dashboard/src/lib/cache.js:19-158]()

Key features of the caching system:

| Feature | Implementation | Benefit |
|---------|---------------|---------|
| Request Deduplication | `pendingRequests` Map tracks in-flight requests | Concurrent identical requests share a single API call |
| TTL-based Expiration | Configurable `DEFAULT_CACHE_TTL` (30s default) | Balances freshness with performance |
| Background Refresh | Stale cache returns immediately, refreshes in background | Zero perceived latency for cached data |
| Refresh on Access | Updates `lastUpdated` timestamp on cache hits | Frequently accessed data stays fresh longer |

For details, see [Caching and Data Loading](#7.2).

### Cache Preloader

The `CachePreloader` implements intelligent background data loading to warm the cache for all pages. It maintains a catalog of cache functions organized by page: [sky/dashboard/src/lib/cache-preloader.js:39-94]().

| Page | Required Functions |
|------|-------------------|
| clusters | `getClusters`, `getWorkspaces` |
| jobs | `getManagedJobs`, `getClusters`, `getWorkspaces`, `getUsers` |
| infra | (Uses progressive loading, preloaded from other pages) |
| workspaces | `getWorkspaces`, `getClusters`, `getManagedJobs`, `getEnabledCloudsBatch` |
| users | `getUsers`, `getClusters`, `getManagedJobs` |

**Sources:** [sky/dashboard/src/lib/cache-preloader.js:99-154]()

---

## Main Dashboard Views

### Infrastructure View

The infrastructure view displays Kubernetes contexts, SSH node pools, and Slurm clusters with GPU availability and node information. It implements progressive loading to display enabled clouds immediately via `getEnabledCloudsList` [sky/dashboard/src/data/connectors/infra.jsx:30-80]() while detailed resource counts load incrementally.

```mermaid
graph TB
    subgraph "Infrastructure Page Data Flow"
        InfraPage["infra.jsx Component"]
        FetchContexts["getWorkspaceContexts()<br/>Fast: context names only"]
        DisplayContexts["Render InfrastructureSection<br/>with context names"]
        LoadGPUData["getContextGPUData(context)<br/>Per-context GPU data"]
        UpdateGPUs["Merge GPU data into state<br/>Progressive updates"]
    end
    
    subgraph "Data Sources"
        WorkspacesAPI["GET /workspaces<br/>Workspace configs"]
        EnabledCloudsAPI["GET /enabled_clouds<br/>Kubernetes/SSH contexts"]
        GPUDataAPI["POST /kubernetes_gpu_info<br/>Per-node GPU metrics"]
        SlurmAPI["POST /slurm_gpu_info<br/>Slurm cluster info"]
    end
    
    InfraPage --> FetchContexts
    FetchContexts --> WorkspacesAPI
    FetchContexts --> EnabledCloudsAPI
    FetchContexts --> DisplayContexts
    DisplayContexts --> LoadGPUData
    LoadGPUData --> GPUDataAPI
    LoadGPUData --> UpdateGPUs
    UpdateGPUs --> DisplayContexts
    
    InfraPage --> SlurmAPI
```

**Sources:** [sky/dashboard/src/components/infra.jsx:175-210](), [sky/dashboard/src/data/connectors/infra.jsx:30-186](), [sky/dashboard/src/data/connectors/infra.jsx:194-208]()

### Jobs View

The managed jobs view displays all managed jobs with filtering, pagination, and status tracking. It uses status groups to distinguish between `active` and `finished` jobs: [sky/dashboard/src/components/jobs.jsx:82-100]().

| Feature | Implementation | Location |
|---------|---------------|----------|
| Server-side pagination | `page` and `limit` parameters to `getManagedJobs()` | [sky/dashboard/src/data/connectors/jobs.jsx:119-161]() |
| Status filtering | `PRIMARY_STATUSES` and `OTHER_STATUSES` | [sky/dashboard/src/components/jobs.jsx:107-119]() |
| Job group status | `getAggregatedStatus` based on primary tasks | [sky/dashboard/src/components/jobs.jsx:142-172]() |

**Sources:** [sky/dashboard/src/components/jobs.jsx:107-230](), [sky/dashboard/src/data/connectors/jobs.jsx:119-211]()

### Clusters View

The clusters view displays all Sky clusters with their status, resources, and workspace information. It includes a toggle for `showHistory` to view terminated clusters from the cost report: [sky/dashboard/src/components/clusters.jsx:170-195]().

Key features:
- **Autostop display**: Shows autostop settings via `formatAutostop`: [sky/dashboard/src/components/clusters.jsx:23]().
- **GPU metrics**: Telemetry integration via `TelemetrySection` for monitoring cluster health: [sky/dashboard/src/pages/clusters/[cluster].js:54]().
- **Instruction Modals**: `SSHInstructionsModal` and `VSCodeInstructionsModal` for connecting to clusters: [sky/dashboard/src/pages/clusters/[cluster].js:45-47]().

### Users View

The users view displays all dashboard users with their resource usage and provides user management capabilities for administrators. It aggregates resource usage across clusters and jobs using `fetchClustersAndJobs`: [sky/dashboard/src/components/users.jsx:194-216]().

Resource aggregation logic:
- Sums GPU counts via `getGPUCount` which parses accelerator strings like `{'V100': 4}`: [sky/dashboard/src/components/users.jsx:128-164]().
- Distinguishes active jobs using `ACTIVE_JOB_STATUSES`: [sky/dashboard/src/components/users.jsx:86]().
- Only counts GPUs for jobs in `GPU_CONSUMING_JOB_STATUSES` (RUNNING, RECOVERING, CANCELLING): [sky/dashboard/src/components/users.jsx:97-101]().

---

## API Communication

The dashboard communicates with the API Server using the `apiClient` abstraction layer.

### API Client Architecture

```mermaid
graph TB
    subgraph "API Client Layer"
        APIClient["apiClient object<br/>data/connectors/client.js"]
        Fetch["fetch() wrapper<br/>Request/response handling"]
        Stream["stream() method<br/>Log streaming"]
    end
    
    subgraph "Request Flow"
        Component["React Component"]
        Connector["Data Connector<br/>(e.g., getClusters)"]
        POST["POST to API endpoint<br/>Get request_id"]
        Poll["GET /api/get?request_id=X<br/>Poll for result"]
        Result["Return parsed data"]
    end
    
    Component --> Connector
    Connector --> APIClient
    APIClient --> Fetch
    Fetch --> POST
    POST --> Poll
    Poll --> Result
    Result --> Component
```

**Sources:** [sky/dashboard/src/data/connectors/client.js](), [sky/dashboard/src/data/connectors/jobs.jsx:161-172]()

The API client provides `fetch` for standard polling requests (often involving a `request_id` and subsequent polling) and `stream` for real-time log updates. Data connectors like `getManagedJobs` and `getClusters` wrap these calls to provide a clean interface for UI components: [sky/dashboard/src/data/connectors/jobs.jsx:119-172](), [sky/dashboard/src/data/connectors/clusters.jsx:75-83]().

---

# Page: Dashboard Architecture and Components

# Dashboard Architecture and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sky/dashboard/.eslintrc.json](sky/dashboard/.eslintrc.json)
- [sky/dashboard/next.config.mjs](sky/dashboard/next.config.mjs)
- [sky/dashboard/package-lock.json](sky/dashboard/package-lock.json)
- [sky/dashboard/package.json](sky/dashboard/package.json)
- [sky/dashboard/src/components/clusters.jsx](sky/dashboard/src/components/clusters.jsx)
- [sky/dashboard/src/components/config.js](sky/dashboard/src/components/config.js)
- [sky/dashboard/src/components/elements/UpgradeBanner.jsx](sky/dashboard/src/components/elements/UpgradeBanner.jsx)
- [sky/dashboard/src/components/elements/icons.jsx](sky/dashboard/src/components/elements/icons.jsx)
- [sky/dashboard/src/components/elements/layout.jsx](sky/dashboard/src/components/elements/layout.jsx)
- [sky/dashboard/src/components/elements/sidebar.jsx](sky/dashboard/src/components/elements/sidebar.jsx)
- [sky/dashboard/src/components/infra.jsx](sky/dashboard/src/components/infra.jsx)
- [sky/dashboard/src/components/jobs.jsx](sky/dashboard/src/components/jobs.jsx)
- [sky/dashboard/src/components/recipe-detail.jsx](sky/dashboard/src/components/recipe-detail.jsx)
- [sky/dashboard/src/components/ui/yaml-code-block.jsx](sky/dashboard/src/components/ui/yaml-code-block.jsx)
- [sky/dashboard/src/components/ui/yaml-editor.jsx](sky/dashboard/src/components/ui/yaml-editor.jsx)
- [sky/dashboard/src/components/users.jsx](sky/dashboard/src/components/users.jsx)
- [sky/dashboard/src/components/utils.jsx](sky/dashboard/src/components/utils.jsx)
- [sky/dashboard/src/components/volumes.jsx](sky/dashboard/src/components/volumes.jsx)
- [sky/dashboard/src/components/workspace-editor.jsx](sky/dashboard/src/components/workspace-editor.jsx)
- [sky/dashboard/src/components/workspaces.jsx](sky/dashboard/src/components/workspaces.jsx)
- [sky/dashboard/src/data/connectors/client.js](sky/dashboard/src/data/connectors/client.js)
- [sky/dashboard/src/data/connectors/clusters.jsx](sky/dashboard/src/data/connectors/clusters.jsx)
- [sky/dashboard/src/data/connectors/constants.jsx](sky/dashboard/src/data/connectors/constants.jsx)
- [sky/dashboard/src/data/connectors/infra.jsx](sky/dashboard/src/data/connectors/infra.jsx)
- [sky/dashboard/src/data/connectors/jobs.jsx](sky/dashboard/src/data/connectors/jobs.jsx)
- [sky/dashboard/src/data/connectors/users.js](sky/dashboard/src/data/connectors/users.js)
- [sky/dashboard/src/data/connectors/volumes.js](sky/dashboard/src/data/connectors/volumes.js)
- [sky/dashboard/src/data/connectors/workspaces.jsx](sky/dashboard/src/data/connectors/workspaces.jsx)
- [sky/dashboard/src/hooks/useTour.js](sky/dashboard/src/hooks/useTour.js)
- [sky/dashboard/src/hooks/useUpgradeDetection.js](sky/dashboard/src/hooks/useUpgradeDetection.js)
- [sky/dashboard/src/lib/README.md](sky/dashboard/src/lib/README.md)
- [sky/dashboard/src/lib/cache-preloader.js](sky/dashboard/src/lib/cache-preloader.js)
- [sky/dashboard/src/lib/cache.js](sky/dashboard/src/lib/cache.js)
- [sky/dashboard/src/lib/cache.test.js](sky/dashboard/src/lib/cache.test.js)
- [sky/dashboard/src/lib/jobs-cache-manager.js](sky/dashboard/src/lib/jobs-cache-manager.js)
- [sky/dashboard/src/pages/_app.js](sky/dashboard/src/pages/_app.js)
- [sky/dashboard/src/pages/clusters/[cluster].js](sky/dashboard/src/pages/clusters/[cluster].js)
- [sky/dashboard/src/pages/clusters/[cluster]/[job].js](sky/dashboard/src/pages/clusters/[cluster]/[job].js)
- [sky/dashboard/src/pages/jobs/[job].js](sky/dashboard/src/pages/jobs/[job].js)
- [sky/dashboard/src/pages/jobs/pools/[pool].js](sky/dashboard/src/pages/jobs/pools/[pool].js)
- [sky/dashboard/src/pages/volumes/[volume].js](sky/dashboard/src/pages/volumes/[volume].js)
- [sky/dashboard/src/plugins/PluginProvider.jsx](sky/dashboard/src/plugins/PluginProvider.jsx)
- [sky/dashboard/src/utils/apiInterceptor.js](sky/dashboard/src/utils/apiInterceptor.js)
- [sky/dashboard/src/utils/csp.js](sky/dashboard/src/utils/csp.js)
- [sky/dashboard/tailwind.config.js](sky/dashboard/tailwind.config.js)
- [sky/jobs/server/utils.py](sky/jobs/server/utils.py)
- [sky/server/csp_utils.py](sky/server/csp_utils.py)
- [sky/server/html/authorize_page.html](sky/server/html/authorize_page.html)
- [tests/unit_tests/test_sky/server/test_csp_utils.py](tests/unit_tests/test_sky/server/test_csp_utils.py)

</details>



This page documents the React-based web dashboard architecture, component structure, data connector pattern, and integration with the API server. The dashboard provides a web interface for monitoring and managing SkyPilot resources including clusters, jobs, infrastructure, workspaces, and users.

For details on the caching and data loading mechanisms, see [Caching and Data Loading](7.2). For API server architecture, see [API Server Architecture](6.1).

## Architecture Overview

The dashboard follows a layered architecture with clear separation between presentation, data access, and API communication:

```mermaid
graph TB
    subgraph "Presentation Layer"
        Pages["Next.js Pages<br/>/pages/clusters, /pages/jobs, etc"]
        Components["React Components<br/>infra.jsx, jobs.jsx, clusters.jsx"]
        Shared["Shared Components<br/>Layout, StatusBadge, FilterSystem"]
    end
    
    subgraph "Data Access Layer"
        Connectors["Data Connectors<br/>infra.jsx, jobs.jsx, clusters.jsx"]
        Cache["DashboardCache<br/>cache.js"]
        Preloader["CachePreloader<br/>cache-preloader.js"]
        JobsCacheManager["jobsCacheManager<br/>jobs-cache-manager.js"]
    end
    
    subgraph "API Communication Layer"
        APIClient["apiClient<br/>client.js"]
    end
    
    subgraph "API Server"
        FastAPI["FastAPI Endpoints<br/>/status, /jobs/queue/v2"]
        Backend["Backend Systems<br/>CloudVmRayBackend, JobController"]
    end
    
    Pages --> Components
    Components --> Shared
    Components --> Connectors
    Connectors --> Cache
    Connectors --> JobsCacheManager
    Cache --> Preloader
    Connectors --> APIClient
    APIClient --> FastAPI
    FastAPI --> Backend
```

**Key Architectural Principles:**

1.  **Component-Connector Separation**: React components handle presentation and user interaction while data connectors handle API communication.
2.  **Centralized Caching**: Data flows through `dashboardCache` to minimize redundant API calls [sky/dashboard/src/lib/cache.js:1-76]().
3.  **Progressive Loading**: Infrastructure data loads incrementally, prioritizing context discovery before detailed GPU resource fetching [sky/dashboard/src/components/infra.jsx:1054-1283]().
4.  **URL-Based State**: Filters and view preferences persist in URL query parameters for shareable links [sky/dashboard/src/components/shared/FilterSystem.jsx:67-73]().
5.  **Plugin Architecture**: The dashboard supports data enhancements and UI slots via `PluginProvider` [sky/dashboard/src/plugins/PluginProvider.jsx:19-27]().

**Sources:** [sky/dashboard/src/components/infra.jsx:6-47](), [sky/dashboard/src/data/connectors/infra.jsx:1-73](), [sky/dashboard/src/data/connectors/client.js:1-20](), [sky/dashboard/src/lib/cache.js:1-76]()

## Component Structure

### Main Dashboard Views

The dashboard is organized into main views, each implemented as a page component and corresponding view component:

| View | Page Path | Component File | Data Connector | Purpose |
| :--- | :--- | :--- | :--- | :--- |
| Infrastructure | `/infra` | `infra.jsx` | `infra.jsx` | Display Kubernetes contexts, SSH node pools, and GPU resources [sky/dashboard/src/components/infra.jsx:175-197](). |
| Jobs | `/jobs` | `jobs.jsx` | `jobs.jsx` | Manage managed jobs with server-side pagination [sky/dashboard/src/components/jobs.jsx:1-26](). |
| Clusters | `/clusters` | `clusters.jsx` | `clusters.jsx` | View active and historical SkyPilot clusters [sky/dashboard/src/components/clusters.jsx:37-41](). |
| Workspaces | `/workspaces` | `workspaces.jsx` | `workspaces.jsx` | Manage workspaces and cloud resource allocation [sky/dashboard/src/components/workspaces.jsx:3-9](). |
| Users | `/users` | `users.jsx` | `users.js` | Manage users and service account tokens [sky/dashboard/src/components/users.jsx:23-25](). |

**Component Hierarchy:**

```mermaid
graph TB
    Layout["Layout Component<br/>Layout.jsx"]
    
    subgraph "Main Views"
        Infra["Infrastructure View<br/>InfrastructureSection"]
        Jobs["Jobs View<br/>ManagedJobs"]
        Clusters["Clusters View<br/>Clusters"]
        Workspaces["Workspaces View<br/>Workspaces"]
        Users["Users View<br/>Users"]
    end
    
    subgraph "Detail Pages"
        ClusterDetail["Cluster Detail<br/>clusters/[cluster].js"]
        JobDetail["Job Detail<br/>jobs/[job].js"]
        ClusterJobDetail["Cluster Job Detail<br/>clusters/[cluster]/[job].js"]
    end
    
    subgraph "Shared Elements"
        StatusBadge["StatusBadge<br/>StatusBadge.jsx"]
        FilterSystem["FilterSystem<br/>FilterDropdown.jsx"]
        UserDisplay["UserDisplay<br/>UserDisplay.jsx"]
        PluginSlot["PluginSlot<br/>PluginSlot.jsx"]
    end
    
    Layout --> Infra
    Layout --> Jobs
    Layout --> Clusters
    Layout --> Workspaces
    Layout --> Users
    
    Clusters --> ClusterDetail
    Jobs --> JobDetail
    ClusterDetail --> ClusterJobDetail
    
    Infra --> PluginSlot
    Jobs --> StatusBadge
    Clusters --> StatusBadge
    Users --> UserDisplay
```

**Sources:** [sky/dashboard/src/components/infra.jsx:175-197](), [sky/dashboard/src/components/jobs.jsx:6-26](), [sky/dashboard/src/components/clusters.jsx:8-41](), [sky/dashboard/src/components/workspaces.jsx:3-9](), [sky/dashboard/src/components/users.jsx:3-25]()

## Data Connector Pattern

Data connectors provide the abstraction layer between React components and the API server. Each connector exports async functions that components call to fetch data:

```mermaid
graph LR
    Component["React Component<br/>useState/useEffect"]
    Connector["Data Connector Function<br/>getClusters()"]
    Cache["dashboardCache.get()"]
    APIClient["apiClient.fetch()"]
    APIServer["API Server<br/>/status endpoint"]
    
    Component -->|"await connector()"| Connector
    Connector -->|"dashboardCache.get(fn, args)"| Cache
    Cache -->|"if cache miss"| APIClient
    APIClient -->|"POST request"| APIServer
    APIServer -->|"return data"| APIClient
    APIClient -->|"store in cache"| Cache
    Cache -->|"return data"| Connector
    Connector -->|"setState(data)"| Component
```

**Connector Function Pattern:**

Connectors typically fetch data and apply "enhancements" from plugins before returning to the UI [sky/dashboard/src/data/connectors/clusters.jsx:150-155]().

```javascript
// Example from clusters.jsx
export async function getClusters({ clusterNames = null } = {}) {
  const clusters = await apiClient.fetch('/status', { ... });
  const clusterData = clusters.map((cluster) => ({ ... }));
  const enhancedClusters = await applyEnhancements(clusterData, 'clusters', {
    dashboardCache,
    rawData: clusters,
  });
  return enhancedClusters;
}
```

**Common Connector Functions:**

| Function | File | API Endpoint | Returns |
| :--- | :--- | :--- | :--- |
| `getClusters` | `clusters.jsx` | `/status` | Array of active cluster objects [sky/dashboard/src/data/connectors/clusters.jsx:75-83](). |
| `getManagedJobs` | `jobs.jsx` | `/jobs/queue/v2` | Jobs array + metadata [sky/dashboard/src/data/connectors/jobs.jsx:115-157](). |
| `getWorkspaceInfrastructure` | `infra.jsx` | Multiple | Infrastructure hierarchy [sky/dashboard/src/data/connectors/infra.jsx:194-211](). |
| `getWorkspaces` | `workspaces.jsx` | `/workspaces` | Workspace configurations [sky/dashboard/src/data/connectors/workspaces.jsx:6-9](). |
| `getUsers` | `users.js` | `/users` | User list with roles [sky/dashboard/src/data/connectors/users.js:24-24](). |

**Sources:** [sky/dashboard/src/data/connectors/clusters.jsx:75-157](), [sky/dashboard/src/data/connectors/jobs.jsx:115-204](), [sky/dashboard/src/data/connectors/infra.jsx:194-211](), [sky/dashboard/src/data/connectors/client.js:1-20]()

## Infrastructure View Architecture

The infrastructure view uses a progressive loading strategy to display resources across Kubernetes contexts, SSH node pools, and Slurm clusters [sky/dashboard/src/components/infra.jsx:175-197]().

```mermaid
graph TB
    InfraPage["Infra Page Component"]
    
    subgraph "Data Fetching Strategy"
        ContextsFetch["getWorkspaceContexts()<br/>Initial discovery"]
        ProgressiveGPU["getContextGPUData(context)<br/>Parallel GPU fetch"]
        SSHFetch["getSSHNodePools()<br/>SSH data"]
        SlurmFetch["getSlurmInfrastructure()<br/>Slurm data"]
    end
    
    subgraph "Display Components"
        InfraSection["InfrastructureSection<br/>Reusable table container"]
        GPUBar["GpuUtilizationBar<br/>Visual status"]
        Skeleton["SkeletonBadge<br/>Loading state"]
    end
    
    InfraPage --> ContextsFetch
    ContextsFetch -->|"forEach context"| ProgressiveGPU
    InfraPage --> SSHFetch
    InfraPage --> SlurmFetch
    
    ProgressiveGPU --> InfraSection
    SSHFetch --> InfraSection
    SlurmFetch --> InfraSection
    
    InfraSection --> GPUBar
```

**Progressive Loading Implementation:**

1.  **Context Discovery**: The dashboard first identifies all accessible Kubernetes contexts via `getWorkspaceContexts` [sky/dashboard/src/data/connectors/infra.jsx:194-208]().
2.  **Display Skeleton**: Rows are rendered immediately with `SkeletonBadge` indicators [sky/dashboard/src/components/infra.jsx:165-172]().
3.  **GPU Data Fetching**: `getContextGPUData` is called for each context. As data arrives, the `groupedPerContextGPUs` and `groupedPerNodeGPUs` state is updated, replacing skeletons with `GpuUtilizationBar` [sky/dashboard/src/components/infra.jsx:103-162]().

**Sources:** [sky/dashboard/src/components/infra.jsx:103-197](), [sky/dashboard/src/data/connectors/infra.jsx:194-211](), [sky/dashboard/src/data/connectors/infra.jsx:13-63]()

## Jobs View Architecture

The jobs view implements server-side pagination and status-based aggregation [sky/dashboard/src/components/jobs.jsx:140-170]().

**Status Aggregation Logic:**

For job groups, the status is determined by the "worst" status among primary tasks [sky/dashboard/src/components/jobs.jsx:140-170]().

```javascript
// From jobs.jsx:140-170
export function getAggregatedStatus(tasks) {
  const primaryTasks = tasks.filter(
    (t) =>
      t.is_primary_in_job_group === null ||
      t.is_primary_in_job_group === undefined ||
      t.is_primary_in_job_group === true
  );
  // Returns status based on STATUS_PRIORITY (FAILED > RUNNING > SUCCEEDED)
}
```

**Server-Side Pagination:**

The `getManagedJobs` connector supports `page`, `limit`, and `statuses` parameters, which are passed directly to the `/jobs/queue/v2` endpoint [sky/dashboard/src/data/connectors/jobs.jsx:115-157]().

**Sources:** [sky/dashboard/src/components/jobs.jsx:140-170](), [sky/dashboard/src/data/connectors/jobs.jsx:115-157](), [sky/dashboard/src/data/connectors/jobs.jsx:39-71]()

## Clusters View Architecture

The clusters view manages the lifecycle of SkyPilot clusters and provides deep integration for remote access [sky/dashboard/src/components/clusters.jsx:161-214]().

**Remote Access Integration:**

-   **SSH Instructions**: Provides commands for manual SSH access via `SSHInstructionsModal` [sky/dashboard/src/components/clusters.jsx:47]().
-   **VSCode Integration**: Generates configuration for the VSCode Remote-SSH extension via `VSCodeInstructionsModal` [sky/dashboard/src/components/clusters.jsx:48]().

**Cluster Details Page:**

The detailed view for a single cluster ([sky/dashboard/src/pages/clusters/[cluster].js]()) aggregates:
-   **Live Data**: Current status and resource usage via `useClusterDetails` [sky/dashboard/src/pages/clusters/[cluster].js:81-89]().
-   **Historical Context**: If a cluster is terminated, it fetches data from `getClusterHistory` [sky/dashboard/src/pages/clusters/[cluster].js:124-128]().
-   **GPU Metrics**: Embeds telemetry sections if available via `TelemetrySection` [sky/dashboard/src/pages/clusters/[cluster].js:54]().

**Sources:** [sky/dashboard/src/components/clusters.jsx:161-214](), [sky/dashboard/src/pages/clusters/[cluster].js:1-150](), [sky/dashboard/src/data/connectors/clusters.jsx:164-187]()

## API Integration Pattern

The `apiClient` manages the two-phase request execution model used by the SkyPilot API server [sky/dashboard/src/data/connectors/jobs.jsx:157-168]().

```mermaid
sequenceDiagram
    participant UI as React Component
    participant AC as apiClient
    participant S as API Server
    
    UI->>AC: post("/jobs/queue/v2", body)
    AC->>S: POST /jobs/queue/v2
    S-->>AC: 200 OK (Header: X-Skypilot-Request-ID)
    AC->>S: GET /api/get?request_id=ID
    S-->>AC: 200 OK (return_value: JSON)
    AC-->>UI: Parsed Data
```

**Request Identification:**
The dashboard uses the `X-Skypilot-Request-ID` header to poll for the result of asynchronous operations [sky/dashboard/src/data/connectors/jobs.jsx:162-168]().

**Sources:** [sky/dashboard/src/data/connectors/client.js:1-20](), [sky/dashboard/src/data/connectors/jobs.jsx:157-168](), [sky/dashboard/src/data/connectors/workspaces.jsx:50-58]()

---

# Page: Caching and Data Loading

# Caching and Data Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sky/dashboard/src/components/clusters.jsx](sky/dashboard/src/components/clusters.jsx)
- [sky/dashboard/src/components/infra.jsx](sky/dashboard/src/components/infra.jsx)
- [sky/dashboard/src/components/jobs.jsx](sky/dashboard/src/components/jobs.jsx)
- [sky/dashboard/src/components/recipe-hub.jsx](sky/dashboard/src/components/recipe-hub.jsx)
- [sky/dashboard/src/components/shared/FilterSystem.jsx](sky/dashboard/src/components/shared/FilterSystem.jsx)
- [sky/dashboard/src/components/users.jsx](sky/dashboard/src/components/users.jsx)
- [sky/dashboard/src/components/utils.jsx](sky/dashboard/src/components/utils.jsx)
- [sky/dashboard/src/components/workspaces.jsx](sky/dashboard/src/components/workspaces.jsx)
- [sky/dashboard/src/data/connectors/clusters.jsx](sky/dashboard/src/data/connectors/clusters.jsx)
- [sky/dashboard/src/data/connectors/infra.jsx](sky/dashboard/src/data/connectors/infra.jsx)
- [sky/dashboard/src/data/connectors/jobs.jsx](sky/dashboard/src/data/connectors/jobs.jsx)
- [sky/dashboard/src/data/connectors/users.js](sky/dashboard/src/data/connectors/users.js)
- [sky/dashboard/src/data/connectors/workspaces.jsx](sky/dashboard/src/data/connectors/workspaces.jsx)
- [sky/dashboard/src/data/constants/recipeTypes.js](sky/dashboard/src/data/constants/recipeTypes.js)
- [sky/dashboard/src/lib/README.md](sky/dashboard/src/lib/README.md)
- [sky/dashboard/src/lib/cache-preloader.js](sky/dashboard/src/lib/cache-preloader.js)
- [sky/dashboard/src/lib/cache.js](sky/dashboard/src/lib/cache.js)
- [sky/dashboard/src/lib/cache.test.js](sky/dashboard/src/lib/cache.test.js)
- [sky/dashboard/src/lib/jobs-cache-manager.js](sky/dashboard/src/lib/jobs-cache-manager.js)
- [sky/dashboard/src/pages/clusters/[cluster].js](sky/dashboard/src/pages/clusters/[cluster].js)
- [sky/dashboard/src/pages/clusters/[cluster]/[job].js](sky/dashboard/src/pages/clusters/[cluster]/[job].js)
- [sky/dashboard/src/pages/jobs/[job].js](sky/dashboard/src/pages/jobs/[job].js)
- [sky/jobs/server/utils.py](sky/jobs/server/utils.py)
- [sky/recipes/core.py](sky/recipes/core.py)
- [sky/recipes/db.py](sky/recipes/db.py)
- [sky/recipes/examples/basic_managed_job.yaml](sky/recipes/examples/basic_managed_job.yaml)
- [sky/recipes/examples/basic_volume.yaml](sky/recipes/examples/basic_volume.yaml)
- [sky/recipes/utils.py](sky/recipes/utils.py)
- [sky/utils/plugin_extensions/__init__.py](sky/utils/plugin_extensions/__init__.py)
- [sky/utils/plugin_extensions/node_info_source.py](sky/utils/plugin_extensions/node_info_source.py)
- [sky/utils/plugin_extensions/pod_info_source.py](sky/utils/plugin_extensions/pod_info_source.py)
- [sky/utils/plugin_extensions/recipe_validator.py](sky/utils/plugin_extensions/recipe_validator.py)

</details>



## Purpose and Scope

This document describes the caching and data loading systems in the SkyPilot Dashboard web application. These systems optimize API request patterns, reduce server load, and improve page switching performance through intelligent data preloading, request deduplication, and TTL management.

The caching system consists of several integrated components:
- **DashboardCache**: Core in-memory cache with TTL-based expiration and background refresh.
- **CachePreloader**: Smart preloading system that loads data for all pages when any page is visited.
- **JobsCacheManager**: Specialized pagination cache for managed jobs.
- **Progressive Loading**: Context-specific loading strategies for large datasets (e.g., Kubernetes GPU data).

For information about the API server that these caching systems interact with, see [API Server Architecture](#6.1). For details on request execution and streaming, see [Request Execution Framework](#6.2).

---

## System Architecture

The dashboard caching system operates as a client-side layer between React components and API connector functions. It intercepts data fetching operations to provide transparent caching.

### Cache Architecture Diagram

```mermaid
graph TB
    subgraph "React Components"
        InfraPage["infra.jsx<br/>Infrastructure Page"]
        JobsPage["jobs.jsx<br/>Jobs Page"]
        ClustersPage["clusters.jsx<br/>Clusters Page"]
        UsersPage["users.jsx<br/>Users Page"]
        WorkspacesPage["workspaces.jsx<br/>Workspaces Page"]
    end
    
    subgraph "Cache Layer"
        DashboardCache["dashboardCache<br/>cache.js<br/>In-Memory Store"]
        CachePreloader["cachePreloader<br/>cache-preloader.js<br/>Background Loader"]
        JobsCacheManager["jobsCacheManager<br/>jobs-cache-manager.js<br/>Pagination Cache"]
    end
    
    subgraph "API Connectors"
        ClustersConnector["getClusters()<br/>clusters.jsx"]
        JobsConnector["getManagedJobs()<br/>jobs.jsx"]
        InfraConnector["getWorkspaceInfrastructure()<br/>infra.jsx"]
        WorkspacesConnector["getWorkspaces()<br/>workspaces.jsx"]
        UsersConnector["getUsers()<br/>users.js"]
    end
    
    subgraph "API Server"
        FastAPI["FastAPI<br/>REST Endpoints"]
    end
    
    InfraPage -->|"dashboardCache.get()"| DashboardCache
    JobsPage -->|"jobsCacheManager.getPaginatedJobs()"| JobsCacheManager
    ClustersPage -->|"dashboardCache.get()"| DashboardCache
    UsersPage -->|"dashboardCache.get()"| DashboardCache
    WorkspacesPage -->|"dashboardCache.get()"| DashboardCache
    
    JobsCacheManager -->|"uses"| DashboardCache
    
    CachePreloader -->|"populates"| DashboardCache
    
    DashboardCache -->|"cache miss"| ClustersConnector
    DashboardCache -->|"cache miss"| JobsConnector
    DashboardCache -->|"cache miss"| InfraConnector
    DashboardCache -->|"cache miss"| WorkspacesConnector
    DashboardCache -->|"cache miss"| UsersConnector
    
    ClustersConnector --> FastAPI
    JobsConnector --> FastAPI
    InfraConnector --> FastAPI
    WorkspacesConnector --> FastAPI
    UsersConnector --> FastAPI
```
Sources: [sky/dashboard/src/lib/cache.js:1-100](), [sky/dashboard/src/lib/cache-preloader.js:1-50](), [sky/dashboard/src/components/infra.jsx:72-75](), [sky/dashboard/src/components/jobs.jsx:29-62]()

---

## DashboardCache Core Implementation

The `DashboardCache` class in [sky/dashboard/src/lib/cache.js]() provides the foundation for all caching operations. It implements TTL-based expiration, request deduplication, and background refresh capabilities.

### Core Cache Data Structures

```mermaid
classDiagram
    class DashboardCache {
        -Map cache
        -Map pendingRequests
        -Map backgroundJobs
        +get(fetchFunction, args, options) Promise
        +invalidate(fetchFunction, args)
        +clear()
        -_generateKey(fetchFunction, args) string
        -_refreshInBackground(key, fetchFunction, args)
    }
    
    class CacheEntry {
        +any data
        +number lastUpdated
    }
    
    DashboardCache --> CacheEntry : stores
```
Sources: [sky/dashboard/src/lib/cache.js:1-100]()

### Cache Key Generation

Cache keys are generated by combining the function name with a serialized version of its arguments. This ensures that different argument combinations (e.g., filtering by different workspaces) are cached separately.

```javascript
// Internal key generation logic from cache.js
_generateKey(fetchFunction, args) {
  const functionName = fetchFunction.name || 'anonymous';
  const argsString = JSON.stringify(args);
  return `${functionName}_${argsString}`;
}
```
Sources: [sky/dashboard/src/lib/cache.js:140-150]()

### Request Deduplication

The cache maintains a `pendingRequests` map to track in-flight API requests. When multiple components request the same data simultaneously, only one actual API call is made, and all callers receive the same promise.

```mermaid
sequenceDiagram
    participant Comp1 as Component 1
    participant Comp2 as Component 2
    participant Cache as DashboardCache
    participant API as API Connector
    
    Comp1->>Cache: get(getClusters, [])
    Note over Cache: pendingRequests.set('getClusters_[]', promise)
    Cache->>API: Single fetch call
    
    Comp2->>Cache: get(getClusters, [])
    Note over Cache: Returns existing promise from pendingRequests
    
    API-->>Cache: Response data
    Cache->>Cache: Store in cache, clear pendingRequests
    
    Cache-->>Comp1: Data
    Cache-->>Comp2: Data
```
Sources: [sky/dashboard/src/lib/cache.js:45-80](), [sky/dashboard/src/lib/cache.test.js:30-105]()

---

## CachePreloader System

The `CachePreloader` class coordinates background data loading. When a user visits a specific page, the preloader identifies which data is required for *other* pages and fetches it in the background to ensure instantaneous navigation later.

### Preload Configuration

The preloader uses a registry of functions organized by page requirements defined in `DASHBOARD_CACHE_FUNCTIONS`.

| Page | Required Cache Functions |
|------|--------------------------|
| `clusters` | `getClusters`, `getWorkspaces` |
| `jobs` | `getManagedJobs`, `getClusters`, `getWorkspaces`, `getUsers` |
| `workspaces` | `getWorkspaces`, `getClusters`, `getManagedJobsForOtherPages`, `getEnabledCloudsBatch` |
| `users` | `getUsers`, `getClusters`, `getManagedJobsForOtherPages` |
| `volumes` | `getVolumes` |

Sources: [sky/dashboard/src/lib/cache-preloader.js:39-94]()

### Preloading Execution

The `preloadForPage(pageName)` method executes a two-phase strategy:
1.  **Foreground Load**: Fetches data required for the current active page immediately via `_loadPageData`. [sky/dashboard/src/lib/cache-preloader.js:160-180]()
2.  **Background Load**: Iterates through all other pages and fetches their required data if not already cached using `_backgroundPreloadOtherPages`. [sky/dashboard/src/lib/cache-preloader.js:201-220]()

One optimization in `_loadPageData` is to skip full job set preloading (`getManagedJobs`) if a server-side pagination plugin is available via `isJobsPaginationPluginAvailable()`, preventing massive blocking fetches (e.g., 50k+ jobs) that the UI doesn't actually read. [sky/dashboard/src/lib/cache-preloader.js:180-199]()

---

## Progressive Loading Strategy

For data-heavy views like the Infrastructure dashboard, SkyPilot uses a progressive loading strategy. Instead of waiting for all cloud and Kubernetes context data to load, it renders the UI in stages.

### Infrastructure Loading Flow

1.  **Stage 1**: Load workspace and cloud names (fast) using `getEnabledCloudsList`. [sky/dashboard/src/data/connectors/infra.jsx:30-80]()
2.  **Stage 2**: Render the infrastructure table with loading skeletons (`SkeletonBadge`) for GPU counts and node details. [sky/dashboard/src/components/infra.jsx:165-173]()
3.  **Stage 3**: Fetch GPU/Node data for each context individually using `getContextGPUData` and update the row once data arrives. [sky/dashboard/src/components/infra.jsx:36-42]()

```mermaid
sequenceDiagram
    participant UI as InfrastructureSection
    participant Connector as infra.jsx
    participant Cache as dashboardCache
    
    UI->>Connector: getWorkspaceInfrastructure()
    Connector->>Cache: get(getWorkspaces)
    Cache-->>UI: Workspace names
    Note over UI: Render table with SkeletonBadge
    
    loop For each Context
        UI->>Connector: getContextGPUData(context)
        Connector->>Cache: get(getContextGPUData, [context])
        Cache-->>UI: GPU/Node Data
        Note over UI: Replace Skeleton with GpuUtilizationBar
    end
```
Sources: [sky/dashboard/src/components/infra.jsx:165-215](), [sky/dashboard/src/data/connectors/infra.jsx:194-250]()

---

## Jobs Cache Manager and Pagination

Managed jobs are often too numerous to load in a single request. The dashboard uses server-side pagination combined with a specialized cache manager.

### Server-Side Pagination Logic

The `getManagedJobs` function in [sky/dashboard/src/data/connectors/jobs.jsx]() accepts `page` and `limit` parameters. The `JobsCacheManager` ensures that:
1.  Each unique combination of filters (user, workspace, status) and pagination parameters is cached.
2.  Metadata like `total` count and `status_counts` are cached alongside the job list. [sky/dashboard/src/data/connectors/jobs.jsx:204-212]()

```javascript
// Pagination integration in jobs.jsx component
const fetchData = useCallback(async () => {
  const params = {
    page: currentPage,
    limit: pageSize,
    statuses: selectedStatuses,
    // ... filters
  };
  const response = await jobsCacheManager.getPaginatedJobs(params);
  setData(response.jobs);
  setTotalCount(response.total);
}, [currentPage, pageSize, selectedStatuses]);
```
Sources: [sky/dashboard/src/components/jobs.jsx:29](), [sky/dashboard/src/data/connectors/jobs.jsx:119-161]()

---

## TTL and Refresh Management

SkyPilot defines standard refresh intervals to balance data freshness with API server load.

### Refresh Intervals

| Interval Constant | Value | Purpose |
|-------------------|-------|---------|
| `REFRESH_INTERVAL` | 10s | Standard background polling for clusters and jobs. [sky/dashboard/src/components/jobs.jsx:23]() |
| `FAST_REFRESH` | 5s | Used when an active operation is detected. |
| `SLOW_REFRESH` | 30s | Used for stable resources like user lists. |

Sources: [sky/dashboard/src/components/infra.jsx:98](), [sky/dashboard/src/components/jobs.jsx:23](), [sky/dashboard/src/components/clusters.jsx:20]()

### Manual Invalidation

Users can force a refresh using the `RotateCwIcon` (refresh) icon in the UI. This triggers an explicit cache invalidation. [sky/dashboard/src/pages/clusters/[cluster].js:152-158]()

```javascript
const handleManualRefresh = async () => {
  setIsRefreshing(true);
  // Invalidate specific cache entries
  dashboardCache.invalidate(getClusters);
  dashboardCache.invalidate(getManagedJobs, [{ allUsers: true, skipFinished: true }]);
  
  // Re-fetch
  await refreshData();
  setIsRefreshing(false);
};
```
Sources: [sky/dashboard/src/pages/clusters/[cluster].js:152-158](), [sky/dashboard/src/components/jobs.jsx:42-44]()

---

## Data Flow: Component to API

The following diagram bridges the React component space to the connector and cache entities.

```mermaid
graph LR
    subgraph "React Components"
        J_Comp["jobs.jsx<br/>ManagedJobsTable"]
        C_Comp["clusters.jsx<br/>ClustersTable"]
    end

    subgraph "Cache Entities"
        J_CM["jobsCacheManager<br/>jobs-cache-manager.js"]
        D_Cache["dashboardCache<br/>cache.js"]
    end

    subgraph "API Connectors"
        J_Conn["getManagedJobs()<br/>jobs.jsx"]
        C_Conn["getClusters()<br/>clusters.jsx"]
    end

    J_Comp -->|"getPaginatedJobs()"| J_CM
    J_CM -->|"get()"| D_Cache
    D_Cache -->|"fetch()"| J_Conn
    
    C_Comp -->|"get()"| D_Cache
    D_Cache -->|"fetch()"| C_Conn
```
Sources: [sky/dashboard/src/components/jobs.jsx:29-30](), [sky/dashboard/src/components/clusters.jsx:61-62](), [sky/dashboard/src/data/connectors/jobs.jsx:119-121](), [sky/dashboard/src/data/connectors/clusters.jsx:75-77]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sky/adaptors/slurm.py](sky/adaptors/slurm.py)
- [sky/clouds/slurm.py](sky/clouds/slurm.py)
- [sky/provision/slurm/instance.py](sky/provision/slurm/instance.py)
- [sky/provision/slurm/utils.py](sky/provision/slurm/utils.py)
- [sky/templates/slurm-ray.yml.j2](sky/templates/slurm-ray.yml.j2)
- [sky/utils/resource_checker.py](sky/utils/resource_checker.py)
- [sky/workspaces/constants.py](sky/workspaces/constants.py)
- [sky/workspaces/core.py](sky/workspaces/core.py)
- [tests/unit_tests/test_sky/adaptors/test_slurm_adaptor.py](tests/unit_tests/test_sky/adaptors/test_slurm_adaptor.py)
- [tests/unit_tests/test_sky/clouds/test_slurm.py](tests/unit_tests/test_sky/clouds/test_slurm.py)
- [tests/unit_tests/test_sky/clouds/testdata/slurm_sbatch/basic.sh](tests/unit_tests/test_sky/clouds/testdata/slurm_sbatch/basic.sh)
- [tests/unit_tests/test_sky/clouds/testdata/slurm_sbatch/containers.sh](tests/unit_tests/test_sky/clouds/testdata/slurm_sbatch/containers.sh)
- [tests/unit_tests/test_sky/provision/slurm/test_sbatch_config.py](tests/unit_tests/test_sky/provision/slurm/test_sbatch_config.py)
- [tests/unit_tests/test_sky/provision/slurm/test_slurm_utils.py](tests/unit_tests/test_sky/provision/slurm/test_slurm_utils.py)
- [tests/unit_tests/test_sky/test_cli_workspace.py](tests/unit_tests/test_sky/test_cli_workspace.py)
- [tests/unit_tests/test_sky/users/test_preferred_workspace_endpoints.py](tests/unit_tests/test_sky/users/test_preferred_workspace_endpoints.py)
- [tests/unit_tests/test_sky/utils/test_resource_checker.py](tests/unit_tests/test_sky/utils/test_resource_checker.py)
- [tests/unit_tests/test_sky/workspaces/test_resolve_workspace_for_user.py](tests/unit_tests/test_sky/workspaces/test_resolve_workspace_for_user.py)
- [tests/unit_tests/test_sky/workspaces/test_workspace_management.py](tests/unit_tests/test_sky/workspaces/test_workspace_management.py)

</details>



SkyPilot provides advanced capabilities for integrating with on-premises infrastructure, managing persistent storage, and enforcing administrative governance. These features extend SkyPilot's multi-cloud orchestration to private clusters and specialized storage backends.

## Slurm Integration

SkyPilot supports [Slurm](https://slurm.schedmd.com/) as a first-class backend, allowing users to submit jobs to high-performance computing (HPC) clusters using the same YAML interface used for public clouds.

The integration is implemented via the `Slurm` cloud class `[sky/clouds/slurm.py:32-35]()` and a dedicated `SlurmClient` `[sky/adaptors/slurm.py:104-117]()` that communicates with the cluster's login node via SSH.

### Key Capabilities
*   **Automatic Provisioning**: SkyPilot generates `sbatch` scripts `[sky/provision/slurm/instance.py:162-178]()` and handles job submission, monitoring, and cleanup via `_wait_for_job_nodes` `[sky/provision/slurm/instance.py:180-186]()`.
*   **GPU Resolution**: It automatically maps SkyPilot resource requests (e.g., `H100:8`) to Slurm GRES strings (e.g., `gpu:h100:8`) by querying node information via `get_gpu_type_and_count` `[sky/provision/slurm/utils.py:65-74]()`.
*   **Container Support**: Integration with the NVIDIA Pyxis plugin allows running tasks inside Enroot containers `[sky/clouds/slurm.py:56-60]()`. The `check_pyxis_enabled` utility verifies this capability `[sky/provision/slurm/utils.py:180-185]()`.
*   **Resource Management**: It supports custom `sbatch_options` defined in `~/.sky/config.yaml` `[sky/provision/slurm/instance.py:59-68]()`, while protecting critical fields like `job-name` and `nodes` `[sky/provision/slurm/instance.py:45-56]()`.

For details, see [Slurm Integration](#8.1).

### Slurm Execution Architecture
The diagram below shows how SkyPilot abstracts Slurm's `sbatch` and `sinfo` commands into the standard Cloud provider interface.

```mermaid
graph TD
    subgraph "SkyPilot_Client_Space"
        A["Task YAML"] --> B["Slurm_Cloud_Class (sky/clouds/slurm.py)"]
        B --> C["SlurmClient (sky/adaptors/slurm.py)"]
    end

    subgraph "Slurm_Cluster_Space"
        C -- "SSH / sbatch" --> D["Login_Node"]
        D -- "squeue / sinfo" --> E["Slurm_Controller (slurmctld)"]
        E --> F["Compute_Node_1"]
        E --> G["Compute_Node_2"]
    end

    subgraph "Code_Entities"
        C -- "info_nodes()" --> H["NodeInfo_NamedTuple"]
        B -- "provision()" --> I["_build_sbatch_directives (sky/provision/slurm/instance.py)"]
    end
```
**Sources:** `[sky/clouds/slurm.py:32-35]()`, `[sky/adaptors/slurm.py:104-117]()`, `[sky/provision/slurm/instance.py:162-178]()`.

---

## SSH Node Pools and On-Premises Clusters

SkyPilot allows users to treat a collection of existing machines as a resource pool. This is particularly useful for on-premises servers or static VM instances that do not have a cloud-native autoscaling API.

*   **Static Infrastructure**: Users provide a list of IP addresses and SSH credentials.
*   **Kubernetes Bridge**: For on-premises clusters, SkyPilot often uses a lightweight Kubernetes overlay to manage container orchestration and resource scheduling on top of the SSH nodes.
*   **Hybrid Cloud**: These pools can be mixed with public cloud resources in the same SkyPilot environment.

For details, see [SSH Node Pools and On-Premises Clusters](#8.2).

---

## Workspaces and Multi-Tenancy

To support teams and organizations, SkyPilot includes a workspace system that provides isolation and resource management for multiple users.

*   **Isolation**: Tasks, clusters, and storage are scoped to specific workspaces.
*   **RBAC Integration**: Administrators can define `allowed_users` `[sky/workspaces/core.py:34-65]()` and restrict resource types per workspace.
*   **Concurrency Control**: Workspace updates are protected by a `filelock` at `skypilot_config.get_skypilot_config_lock_path()` to prevent race conditions `[sky/workspaces/core.py:125-143]()`.
*   **Validation**: The `_validate_workspace_config` function ensures workspace definitions adhere to the system schema `[sky/workspaces/core.py:153-168]()`.

For details, see [Workspaces and Multi-Tenancy](#8.3).

### Workspace Configuration Flow
This diagram maps the natural language "Workspace Update" to the code entities that manage the state.

```mermaid
graph TD
    subgraph "User_Interface"
        CLI["sky workspace update"] --> SDK["update_workspace (sky/workspaces/core.py)"]
    end

    subgraph "Concurrency_and_State"
        SDK --> LOCK["FileLock (_WORKSPACE_CONFIG_LOCK_TIMEOUT_SECONDS)"]
        LOCK --> MOD["_update_workspaces_config"]
        MOD --> SCHEMA["validate_schema (sky/utils/common_utils.py)"]
        SCHEMA --> DISK["skypilot_config (YAML)"]
    end

    subgraph "Validation_Logic"
        MOD --> CHECK["check_no_active_resources_for_workspaces (sky/utils/resource_checker.py)"]
    end
```
**Sources:** `[sky/workspaces/core.py:109-143]()`, `[sky/workspaces/core.py:153-168]()`, `[sky/utils/resource_checker.py:37-58]()`.

---

## Volumes

The `Volume` abstraction provides high-performance persistent storage that exists independently of the lifecycle of any specific task or cluster.

| Feature | Persistent Volumes | Ephemeral Volumes |
| :--- | :--- | :--- |
| **Lifecycle** | Independent (managed via `sky volumes`) | Bound to cluster lifecycle |
| **Creation** | `sky volumes apply` | Automatic in Task YAML |
| **Backends** | Kubernetes PVC, RunPod Network Volume | Local SSD, Cloud-specific disk |
| **Multi-node** | Supported (ReadWriteMany) | Node-local |

SkyPilot manages the volume lifecycle, tracking state changes and ensuring resources are provisioned correctly on the target cloud backend.

For details, see [Volumes](#8.4).

---

## Admin Policies and Governance

SkyPilot includes a policy framework that allows administrators to intercept and modify resource requests before they are executed. This is essential for enforcing governance in shared environments.

*   **Mutation Hooks**: Policies use `MutateJobRequest` and `MutateClusterConfig` hooks to inject labels, enforce GPU quotas, or override default regions.
*   **Resource Constraints**: Prevent users from launching expensive instances without approval or outside of specific business hours.
*   **Governance**: Automatically inject mandatory security tags or network configurations into every cluster launch.

For details, see [Admin Policies and Governance](#8.5).

---
**Sources:**
*   Slurm: `[sky/clouds/slurm.py:32-72]()`, `[sky/adaptors/slurm.py:104-168]()`, `[sky/provision/slurm/instance.py:45-109]()`, `[sky/provision/slurm/utils.py:65-74]()`.
*   Workspaces: `[sky/workspaces/core.py:67-156]()`, `[sky/utils/resource_checker.py:37-58]()`.
*   Check & Summary: `[sky/utils/resource_checker.py:16-35]()`.

---

# Page: Slurm Integration

# Slurm Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/examples/docker-containers.rst](docs/source/examples/docker-containers.rst)
- [docs/source/images/slurm-cluster-details-page.png](docs/source/images/slurm-cluster-details-page.png)
- [docs/source/images/slurm-infra-page.png](docs/source/images/slurm-infra-page.png)
- [docs/source/reference/slurm/index.rst](docs/source/reference/slurm/index.rst)
- [docs/source/reference/slurm/slurm-getting-started.rst](docs/source/reference/slurm/slurm-getting-started.rst)
- [examples/job_queue/job_docker.yaml](examples/job_queue/job_docker.yaml)
- [sky/adaptors/slurm.py](sky/adaptors/slurm.py)
- [sky/adaptors/yotta.py](sky/adaptors/yotta.py)
- [sky/batch/io_formats.py](sky/batch/io_formats.py)
- [sky/catalog/__init__.py](sky/catalog/__init__.py)
- [sky/catalog/aws_catalog.py](sky/catalog/aws_catalog.py)
- [sky/catalog/common.py](sky/catalog/common.py)
- [sky/catalog/slurm_catalog.py](sky/catalog/slurm_catalog.py)
- [sky/catalog/yotta_catalog.py](sky/catalog/yotta_catalog.py)
- [sky/clouds/slurm.py](sky/clouds/slurm.py)
- [sky/clouds/yotta.py](sky/clouds/yotta.py)
- [sky/provision/azure/config.py](sky/provision/azure/config.py)
- [sky/provision/docker_utils.py](sky/provision/docker_utils.py)
- [sky/provision/slurm/instance.py](sky/provision/slurm/instance.py)
- [sky/provision/slurm/utils.py](sky/provision/slurm/utils.py)
- [sky/provision/yotta/__init__.py](sky/provision/yotta/__init__.py)
- [sky/provision/yotta/config.py](sky/provision/yotta/config.py)
- [sky/skylet/providers/command_runner.py](sky/skylet/providers/command_runner.py)
- [sky/templates/slurm-ray.yml.j2](sky/templates/slurm-ray.yml.j2)
- [tests/unit_tests/slurm/test_gpu_name_resolution.py](tests/unit_tests/slurm/test_gpu_name_resolution.py)
- [tests/unit_tests/test_catalog.py](tests/unit_tests/test_catalog.py)
- [tests/unit_tests/test_sky/adaptors/test_slurm_adaptor.py](tests/unit_tests/test_sky/adaptors/test_slurm_adaptor.py)
- [tests/unit_tests/test_sky/clouds/test_slurm.py](tests/unit_tests/test_sky/clouds/test_slurm.py)
- [tests/unit_tests/test_sky/clouds/testdata/slurm_sbatch/basic.sh](tests/unit_tests/test_sky/clouds/testdata/slurm_sbatch/basic.sh)
- [tests/unit_tests/test_sky/clouds/testdata/slurm_sbatch/containers.sh](tests/unit_tests/test_sky/clouds/testdata/slurm_sbatch/containers.sh)
- [tests/unit_tests/test_sky/provision/slurm/test_sbatch_config.py](tests/unit_tests/test_sky/provision/slurm/test_sbatch_config.py)
- [tests/unit_tests/test_sky/provision/slurm/test_slurm_utils.py](tests/unit_tests/test_sky/provision/slurm/test_slurm_utils.py)

</details>



SkyPilot provides a Slurm backend that allows users to run AI workloads on Slurm-managed clusters as if they were cloud resources. This integration abstracts the complexities of `sbatch` submission, GPU resource mapping, and environment setup, providing a unified interface for both on-premises HPC clusters and public clouds.

## System Architecture

The Slurm integration is implemented as a `Cloud` subclass in SkyPilot. Unlike traditional cloud providers that use REST APIs, the Slurm backend communicates with a Slurm control plane via SSH to submit jobs and monitor their status.

### Data Flow and Execution Model

1.  **Optimization**: The SkyPilot optimizer treats each Slurm cluster (defined in `~/.slurm/config`) as a separate "region" `[sky/clouds/slurm.py:114-116]()`.
2.  **Provisioning**: Instead of creating VMs, the `Slurm` backend generates an `sbatch` script and submits it to the login node `[sky/provision/slurm/instance.py:59-109]()`.
3.  **Job Lifecycle**: SkyPilot tracks the Slurm Job ID. It waits for the job to transition from `PENDING` to `RUNNING` before initiating the standard SkyPilot setup `[sky/provision/slurm/instance.py:180-230]()`.
4.  **Connectivity**: Once a job is allocated nodes, SkyPilot establishes SSH connections directly to the compute nodes (or via the login node as a proxy) to execute the task `[sky/adaptors/slurm.py:147-161]()`.

### Code Entity Map: Slurm Backend Structure

The following diagram illustrates the relationship between SkyPilot's core cloud abstractions and the Slurm-specific implementation.

**Slurm Backend Class Relationships**
```mermaid
classDiagram
    class "Cloud"["Cloud (sky/clouds/cloud.py)"] {
        <<abstract>>
        +make_deploy_resources_variables()
        +get_vcpus_mem_from_instance_type()
    }
    class "Slurm"["Slurm (sky/clouds/slurm.py)"] {
        +_SSH_CONFIG_KEY_MAPPING
        +zones_provision_loop()
        +make_deploy_resources_variables()
    }
    class "SlurmClient"["SlurmClient (sky/adaptors/slurm.py)"] {
        +_runner: CommandRunner
        +submit_job(sbatch_script)
        +query_jobs(job_name)
        +get_job_state(job_id)
    }
    class "SlurmInstanceType"["SlurmInstanceType (sky/provision/slurm/utils.py)"] {
        +cpus: float
        +memory: float
        +name: str
    }

    "Cloud" <|-- "Slurm" : implements
    "Slurm" ..> "SlurmClient" : uses for control plane
    "Slurm" ..> "SlurmInstanceType" : resolves resources
    "SlurmClient" ..> "SSHCommandRunner" : executes via
```
Sources: `[sky/clouds/slurm.py:32-95]()`, `[sky/adaptors/slurm.py:104-162]()`, `[sky/provision/slurm/utils.py:111-128]()`.

---

## Cluster Configuration

SkyPilot discovers Slurm clusters using a configuration file located at `~/.slurm/config`. This file uses standard SSH config syntax.

### Discovery Mechanism
The `Slurm` class identifies available clusters by reading the `Host` entries in the config.

*   **File Path**: `~/.slurm/config` (defined as `DEFAULT_SLURM_PATH` in `[sky/provision/slurm/utils.py:25-25]()`).
*   **Validation**: Running `sky check` triggers checks to verify Slurm availability by attempting to connect to each host.
*   **SSH Details**: SkyPilot parses `HostName`, `Port`, `User`, `IdentityFile`, `ProxyCommand`, and `ProxyJump` from the config using `get_slurm_ssh_config()` and `SSHConfig.lookup()` `[sky/provision/slurm/utils.py:86-108]()`.

### Resource Catalog and Instance Types
Since Slurm clusters are heterogeneous, SkyPilot uses a "virtual instance type" model.
*   **Format**: `{vCPUs}CPU--{Memory}GB--{GPU_Type}:{GPU_Count}`.
*   **Resolution**: The `SlurmInstanceType` class parses these strings to generate Slurm resource requests (e.g., `--cpus-per-task`, `--mem`, `--gres`) `[sky/clouds/slurm.py:152-157]()`.

Sources: `[sky/provision/slurm/utils.py:86-108]()`, `[sky/clouds/slurm.py:152-157]()`.

---

## Job Submission and Lifecycle

Job submission is handled by the `sky.provision.slurm.instance` module. When a user runs `sky launch`, the following sequence occurs:

### 1. Script Generation
SkyPilot generates a bash script containing `#SBATCH` directives.
*   **Protected Options**: Options like `job-name`, `output`, `error`, `nodes`, and `gres` are managed by SkyPilot and cannot be overridden by users to ensure lifecycle management `[sky/provision/slurm/instance.py:45-57]()`.
*   **Custom Options**: Users can provide additional directives via `slurm.sbatch_options` in `~/.sky/config.yaml` or the task YAML `[sky/provision/slurm/instance.py:59-109]()`.
*   **Time Management**: SkyPilot automatically computes the `#SBATCH --time` directive based on partition `MaxTime` or `DefaultTime` if not specified by the user, avoiding the `UNLIMITED` footgun that blocks backfill scheduling `[sky/provision/slurm/instance.py:112-160]()`.

### 2. Submission (sbatch)
The `SlurmClient.submit_job()` function transfers the script to the login node and executes `sbatch` `[sky/adaptors/slurm.py:228-254]()`.

### 3. Node Allocation Wait
The function `_wait_for_job_nodes()` polls the Slurm controller using `squeue`.
*   It monitors for states like `PENDING`, `CONFIGURING`, and `RUNNING` `[sky/provision/slurm/instance.py:180-230]()`.
*   If the job fails or is cancelled before allocation, it raises an exception `[sky/provision/slurm/instance.py:206-210]()`.

### Job Execution Flow
```mermaid
sequenceDiagram
    participant CLI as "sky CLI"
    participant Prov as "SlurmProvisioner (sky/provision/slurm/instance.py)"
    participant Login as "Slurm Login Node"
    participant Controller as "Slurm Controller (sbatch/squeue)"
    participant Compute as "Compute Node"

    CLI->>Prov: run_instances(region, resources)
    Prov->>Prov: _build_sbatch_directives()
    Prov->>Login: SCP script to login node
    Prov->>Login: SSH sbatch script.sh
    Login->>Controller: Queue Job
    Controller-->>Login: Job ID 123
    Login-->>Prov: Return Job ID 123
    loop Poll State
        Prov->>Login: _wait_for_job_nodes() -> squeue
        Login->>Controller: Check status
        Controller-->>Prov: Status: RUNNING, Nodes: node-01
    end
    Prov->>Compute: SSH node-01 (Setup & Run)
```
Sources: `[sky/provision/slurm/instance.py:180-230]()`, `[sky/adaptors/slurm.py:228-254]()`, `[sky/provision/slurm/instance.py:162-178]()`.

---

## GPU Name Resolution

Slurm uses Generic Resource (GRES) strings for GPUs, which often differ from cloud provider names (e.g., `gpu:nvidia_h100_80gb_hbm3:8` vs `H100`).

### GRES Parsing
The function `get_gpu_type_and_count()` uses regex to extract the GPU type and count from Slurm's `sinfo` output:
`\bgpu:(?:(?P<type>[^:(]+):)?(?P<count>\d+)` `[sky/provision/slurm/utils.py:35-36]()`, `[sky/provision/slurm/utils.py:65-74]()`.

### GPU Partition Mapping
To handle clusters where GPU types are not explicitly named in GRES (e.g., just `gpu:8`), users can configure a `gpu_partition_map` in `~/.sky/config.yaml`.
*   **Logic**: If a user requests `H100` and the map contains `H100: h100-partition`, SkyPilot will target that specific partition and assume the nodes contain H100 GPUs `[sky/provision/slurm/utils.py:138-143]()`.

Sources: `[sky/provision/slurm/utils.py:65-74]()`, `[tests/unit_tests/test_sky/clouds/test_slurm.py:103-145]()`.

---

## Container Support

SkyPilot supports running tasks inside containers on Slurm using the **Pyxis** and **Enroot** plugins.

### Pyxis Integration
If Pyxis is enabled on the cluster, SkyPilot adds container-specific directives to the `sbatch` script:
*   `--container-image`: The Docker image URI.
*   `--container-name`: A unique name for the container instance.
*   `--container-mounts`: Mounts for SkyPilot's runtime and shared filesystems.

### Container SSH (Dropbear)
Standard `sshd` often fails inside Enroot containers due to UID remapping issues (e.g., `permanently_set_uid` errors). SkyPilot solves this by installing and launching **Dropbear**, a lightweight SSH server, inside the container during the setup phase `[sky/templates/slurm-ray.yml.j2:117-173]()`.

### Feature Detection
The `Slurm` cloud class dynamically checks for container support:
*   `check_pyxis_enabled(cluster)`: Checks if the `pyxis` SPANK plugin is loaded `[sky/provision/slurm/utils.py:180-213]()`, `[sky/clouds/slurm.py:121-124]()`.
*   `check_fuse_enabled(cluster)`: Checks for `/dev/fuse` to support storage mounting `[sky/clouds/slurm.py:126-129]()`.

Sources: `[sky/provision/slurm/utils.py:180-213]()`, `[sky/templates/slurm-ray.yml.j2:117-173]()`, `[sky/clouds/slurm.py:121-129]()`.

---

## Slurm Catalog and Node Info

SkyPilot maintains a real-time view of Slurm resources by querying clusters directly.

### Node Information
The `SlurmClient.info_nodes()` function executes `sinfo` with a specific output format using a unit separator (`SEP`) to handle spaces in partition or node names `[sky/adaptors/slurm.py:18-22]()`. It captures:
*   Node name (`%N`)
*   State (`%t`)
*   GRES (`%G`)
*   CPU count (`%c`)
*   Memory (`%m`)
*   Partition (`%P`)

Sources: `[sky/adaptors/slurm.py:55-65]()`, `[sky/adaptors/slurm.py:206-226]()`.

### Caching
To minimize SSH overhead, SkyPilot caches node information and feature availability using `kv_cache` `[sky/provision/slurm/utils.py:134-136]()`.
*   `_SLURM_NODES_INFO_CACHE_TTL`: 30 minutes `[sky/provision/slurm/utils.py:38-38]()`.
*   `_SLURM_PYXIS_CHECK_CACHE_TTL`: 24 hours `[sky/provision/slurm/utils.py:42-42]()`.

Sources: `[sky/provision/slurm/utils.py:38-44]()`, `[sky/provision/slurm/utils.py:111-144]()`.

---

# Page: SSH Node Pools and On-Premises Clusters

# SSH Node Pools and On-Premises Clusters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/cloud-setup/cloud-permissions/kubernetes.rst](docs/source/cloud-setup/cloud-permissions/kubernetes.rst)
- [docs/source/reference/kubernetes/index.rst](docs/source/reference/kubernetes/index.rst)
- [docs/source/reference/kubernetes/kubernetes-deployment.rst](docs/source/reference/kubernetes/kubernetes-deployment.rst)
- [docs/source/reference/kubernetes/kubernetes-getting-started.rst](docs/source/reference/kubernetes/kubernetes-getting-started.rst)
- [docs/source/reference/kubernetes/kubernetes-ports.rst](docs/source/reference/kubernetes/kubernetes-ports.rst)
- [docs/source/reference/kubernetes/kubernetes-setup.rst](docs/source/reference/kubernetes/kubernetes-setup.rst)
- [docs/source/reference/kubernetes/multi-kubernetes.rst](docs/source/reference/kubernetes/multi-kubernetes.rst)
- [docs/source/reference/volumes.rst](docs/source/reference/volumes.rst)
- [docs/source/reservations/existing-machines.rst](docs/source/reservations/existing-machines.rst)
- [examples/k8s_cloud_deploy/README.md](examples/k8s_cloud_deploy/README.md)
- [sky/dashboard/public/favicon.ico](sky/dashboard/public/favicon.ico)
- [sky/dashboard/src/components/elements/modals.jsx](sky/dashboard/src/components/elements/modals.jsx)
- [sky/provision/common.py](sky/provision/common.py)
- [sky/provision/instance_setup.py](sky/provision/instance_setup.py)
- [sky/provision/provisioner.py](sky/provision/provisioner.py)
- [sky/ssh_node_pools/deploy/deploy.py](sky/ssh_node_pools/deploy/deploy.py)
- [sky/ssh_node_pools/server.py](sky/ssh_node_pools/server.py)
- [sky/usage/usage_lib.py](sky/usage/usage_lib.py)
- [sky/utils/cluster_utils.py](sky/utils/cluster_utils.py)
- [sky/utils/common_utils.py](sky/utils/common_utils.py)
- [sky/utils/controller_utils.py](sky/utils/controller_utils.py)
- [sky/utils/kubernetes/generate_kubeconfig.sh](sky/utils/kubernetes/generate_kubeconfig.sh)
- [sky/volumes/server/server.py](sky/volumes/server/server.py)
- [sky/workspaces/server.py](sky/workspaces/server.py)
- [tests/test_yamls/pvc_volume.yaml](tests/test_yamls/pvc_volume.yaml)
- [tests/unit_tests/test_controller_utils.py](tests/unit_tests/test_controller_utils.py)
- [tests/unit_tests/test_sky/provision/test_k8s_autostop_event.py](tests/unit_tests/test_sky/provision/test_k8s_autostop_event.py)
- [tests/unit_tests/test_sky/utils/test_cluster_utils.py](tests/unit_tests/test_sky/utils/test_cluster_utils.py)
- [tests/unit_tests/test_sky/utils/test_common_utils.py](tests/unit_tests/test_sky/utils/test_common_utils.py)
- [tests/unit_tests/test_sky/volumes/test_server.py](tests/unit_tests/test_sky/volumes/test_server.py)
- [tests/unit_tests/test_ssh_node_pools_deploy.py](tests/unit_tests/test_ssh_node_pools_deploy.py)

</details>



SkyPilot provides a unified framework to treat existing, on-premises machines as an **SSH Node Pool**. This abstraction allows users to run AI workloads, managed jobs, and services on fixed infrastructure (local servers, reserved cloud instances, or bare-metal clusters) with the same ease of use as public cloud providers. By providing a list of IP addresses and SSH credentials, SkyPilot handles the runtime installation, resource detection, and task orchestration.

## Architecture and Data Flow

The integration of SSH node pools relies on a hybrid approach: SkyPilot manages the node pool configuration and then uses a lightweight Kubernetes backend (typically `k3s`) to provide container orchestration, GPU scheduling, and resource isolation on those nodes.

### System Overview Diagram
This diagram shows the flow from the user's local configuration to the execution on on-premises hardware, mapping the high-level flow to specific deployment modules.

```mermaid
graph TD
    subgraph "UserLocal/APIServer"
        [config_node_pools]:::file --> [SSH_UP_CMD]:::code
        [SSH_UP_CMD] --> [deploy_py_run]:::code
        [skypilot_config]:::file --> [K8s_Backend]:::code
    end

    subgraph "On-Premises/ReservedNodes"
        [deploy_py_run] -- "SSH" --> [Node_ControlPlane]
        [deploy_py_run] -- "SSH" --> [Node_Worker]
        [Node_ControlPlane] -- "Install" --> [k3s_Kubernetes]
        [Node_Worker] -- "Join" --> [k3s_Kubernetes]
    end

    subgraph "TaskExecution"
        [K8s_Backend] -- "kubectl/API" --> [k3s_Kubernetes]
        [k3s_Kubernetes] -- "Pod" --> [AI_Workload]
    end

    classDef file stroke-dasharray: 5 5
    classDef code font-style:italic

    [config_node_pools]["~/.sky/ssh_node_pools.yaml"]
    [skypilot_config]["~/.sky/config.yaml"]
    [SSH_UP_CMD]["sky ssh up"]
    [deploy_py_run]["sky.ssh_node_pools.deploy.deploy:run"]
    [K8s_Backend]["Kubernetes Backend"]
```
**Sources:** [docs/source/reservations/existing-machines.rst:8-31](), [sky/ssh_node_pools/deploy/deploy.py:47-61](), [sky/ssh_node_pools/deploy/deploy.py:108-110]()

---

## Configuring SSH Node Pools

SSH Node Pools are defined in a dedicated configuration file, `~/.sky/ssh_node_pools.yaml`. This file maps a user-defined pool name to a list of host identifiers and their respective SSH credentials.

### YAML Specification
Users can define global defaults for a pool or override credentials for specific nodes. The internal parsing logic is triggered by `sky ssh up`.

| Field | Description |
| :--- | :--- |
| `hosts` | List of IP addresses or hostnames defined in `~/.ssh/config`. |
| `user` | The SSH username (defaults to current user). |
| `identity_file` | Path to the private key for authentication. |
| `password` | Optional; required if passwordless `sudo` is not configured on the host. |

**Sources:** [docs/source/reservations/existing-machines.rst:38-50](), [docs/source/reservations/existing-machines.rst:121-141](), [sky/ssh_node_pools/deploy/deploy.py:108-110]()

### Deployment via `sky ssh up`
The command `sky ssh up` (implemented in `sky/ssh_node_pools/deploy/deploy.py`) triggers the transformation of raw IP addresses into a functional SkyPilot cluster.

1. **Dependency Injection**: SkyPilot connects via SSH and checks for required system tools like `socat`, `netcat`, and `docker` via `deploy_utils.check_ssh_cluster_dependencies` [sky/ssh_node_pools/deploy/deploy.py:62-62]().
2. **Cluster Orchestration**: It deploys a Kubernetes distribution. The script handles transitions, preventing illegal HA (High Availability) to non-HA switches [sky/ssh_node_pools/deploy/deploy.py:169-176]().
3. **Resource Detection**: It identifies CPU counts, memory, and GPU types.
4. **Kubeconfig Generation**: It generates a localized `kubeconfig` and updates the user's environment to enable the `ssh/<pool-name>` infra choice [sky/ssh_node_pools/deploy/deploy.py:98-102]().

**Sources:** [docs/source/reservations/existing-machines.rst:51-69](), [sky/ssh_node_pools/deploy/deploy.py:47-92]()

---

## Integration with Kubernetes Backend

SkyPilot leverages the Kubernetes cloud provider to interact with SSH Node Pools. Once `sky ssh up` completes, the node pool is represented as a Kubernetes context.

### Kubeconfig Generation Logic
The script `sky/utils/kubernetes/generate_kubeconfig.sh` is used during the setup of on-premises clusters. It creates a Service Account with scoped permissions and produces a `kubeconfig` file that the SkyPilot API server uses.

```mermaid
sequenceDiagram
    participant U as User/API Server
    participant S as generate_kubeconfig.sh
    participant K as K8s API (On-Prem)

    U->>S: Execute with Service Account Name
    S->>K: Create Namespace (default: skypilot)
    S->>K: Create ServiceAccount
    S->>K: Create ClusterRoleBinding
    K-->>S: Return Token & CA Cert
    S->>U: Generate ~/.kube/config entry
```
**Sources:** [sky/utils/kubernetes/generate_kubeconfig.sh:1-29](), [sky/utils/kubernetes/generate_kubeconfig.sh:62-96]()

### SSH Config Handling
SkyPilot manages local SSH configurations to ensure seamless access to the pool. The `SSHConfigHelper` class in `sky/utils/cluster_utils.py` manages `~/.ssh/config` updates and version checks for modern SSH features like `SetEnv`.

* **Function**: `_openssh_supports_setenv()` [sky/utils/cluster_utils.py:57-64]()
* **Path Management**: `ssh_conf_path = '~/.ssh/config'` [sky/utils/cluster_utils.py:171-171]()

**Sources:** [sky/utils/cluster_utils.py:23-64](), [sky/utils/cluster_utils.py:168-200]()

---

## GPU Detection and Labeling

For SkyPilot to schedule tasks on specific hardware (e.g., requesting `gpus: H100:1`), the on-premises nodes must be labeled correctly.

### Labeling Workflow
1. **Standard Labels**: SkyPilot first checks for standard labels like `nvidia.com/gpu.product` or `cloud.google.com/gke-accelerator` [docs/source/reference/kubernetes/kubernetes-setup.rst:152-157]().
2. **Automatic Labeling**: If labels are missing, users run `sky gpus label`. This launches a Kubernetes `Job` on every node to detect the GPU model and apply the `skypilot.co/accelerator` label [docs/source/reference/kubernetes/kubernetes-setup.rst:178-188]().
3. **GPU Inventory**: The command `sky gpus list --infra ssh` queries the cluster to show requestable quantities and current utilization [docs/source/reservations/existing-machines.rst:179-185]().

**Sources:** [docs/source/reference/kubernetes/kubernetes-setup.rst:139-155](), [docs/source/reference/kubernetes/kubernetes-setup.rst:171-185]()

---

## Storage and Volumes

### Persistent Volume Claims (PVC)
On-premises clusters use `sky volumes` to manage data persistence. SkyPilot Volumes map to Kubernetes PVCs [docs/source/reference/volumes.rst:93-96]().

* **Persistent Volumes**: Managed via `sky volumes apply` with a lifecycle independent of clusters [docs/source/reference/volumes.rst:99-99]().
* **Existing PVCs**: Users can reference existing storage using `use_existing: true` in the volume YAML [docs/source/reference/volumes.rst:169-181]().

### NFS and Host Paths
For SSH Node Pools, SkyPilot supports mounting host paths (like NFS shares) directly into tasks. This is configured in the task YAML or globally via `~/.sky/config.yaml`.

```mermaid
graph LR
    subgraph "Node_Host_FS"
        [NFS_Share] --> [Host_Path]
    end
    subgraph "SkyPilot_Task"
        [Host_Path] -- "Volume Mount" --> [Pod_Container]
    end
    [Pod_Container] -- "Read/Write" --> [NFS_Share]
```

**Sources:** [docs/source/reference/volumes.rst:1-15](), [docs/source/reference/volumes.rst:88-101](), [docs/source/reference/volumes.rst:166-182](), [docs/source/reservations/existing-machines.rst:208-227]()

---

# Page: Workspaces and Multi-Tenancy

# Workspaces and Multi-Tenancy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/admin/workspaces.rst](docs/source/admin/workspaces.rst)
- [sky/dashboard/src/components/elements/version-display.jsx](sky/dashboard/src/components/elements/version-display.jsx)
- [sky/server/auth/oauth2_proxy.py](sky/server/auth/oauth2_proxy.py)
- [sky/server/plugins.py](sky/server/plugins.py)
- [sky/users/permission.py](sky/users/permission.py)
- [sky/users/rbac.py](sky/users/rbac.py)
- [sky/users/server.py](sky/users/server.py)
- [sky/utils/resource_checker.py](sky/utils/resource_checker.py)
- [sky/workspaces/constants.py](sky/workspaces/constants.py)
- [sky/workspaces/core.py](sky/workspaces/core.py)
- [tests/smoke_tests/test_workspaces.py](tests/smoke_tests/test_workspaces.py)
- [tests/unit_tests/test_sky/server/auth/test_oauth2_proxy.py](tests/unit_tests/test_sky/server/auth/test_oauth2_proxy.py)
- [tests/unit_tests/test_sky/server/test_plugins.py](tests/unit_tests/test_sky/server/test_plugins.py)
- [tests/unit_tests/test_sky/test_cli_workspace.py](tests/unit_tests/test_sky/test_cli_workspace.py)
- [tests/unit_tests/test_sky/users/test_permission.py](tests/unit_tests/test_sky/users/test_permission.py)
- [tests/unit_tests/test_sky/users/test_preferred_workspace_endpoints.py](tests/unit_tests/test_sky/users/test_preferred_workspace_endpoints.py)
- [tests/unit_tests/test_sky/users/test_server.py](tests/unit_tests/test_sky/users/test_server.py)
- [tests/unit_tests/test_sky/users/test_viewer_route_coverage.py](tests/unit_tests/test_sky/users/test_viewer_route_coverage.py)
- [tests/unit_tests/test_sky/utils/test_resource_checker.py](tests/unit_tests/test_sky/utils/test_resource_checker.py)
- [tests/unit_tests/test_sky/workspaces/test_resolve_workspace_for_user.py](tests/unit_tests/test_sky/workspaces/test_resolve_workspace_for_user.py)
- [tests/unit_tests/test_sky/workspaces/test_service_account_allowed_users.py](tests/unit_tests/test_sky/workspaces/test_service_account_allowed_users.py)
- [tests/unit_tests/test_sky/workspaces/test_workspace_management.py](tests/unit_tests/test_sky/workspaces/test_workspace_management.py)
- [tests/unit_tests/test_sky/workspaces/test_workspace_remote_identity.py](tests/unit_tests/test_sky/workspaces/test_workspace_remote_identity.py)

</details>



Workspaces in SkyPilot provide a mechanism for isolating resources, configurations, and permissions across different teams or projects. This system allows a single SkyPilot API Server to serve multiple tenants, each with their own cloud credentials, resource quotas, and access control lists.

### 1. Overview and Purpose
The workspace system is designed to handle three primary use cases:
*   **Team Isolation**: Different teams can use distinct infrastructure providers or cloud accounts [docs/source/admin/workspaces.rst:11-11]().
*   **Project Separation**: Unique SkyPilot configurations (e.g., GCP project IDs, AWS profiles, Nebius tenant IDs) can be applied per project [docs/source/admin/workspaces.rst:12-12]().
*   **Resource Tracking**: Usage and billing can be tracked by associating clusters and jobs with specific workspace tags in the UI and database [docs/source/admin/workspaces.rst:13-13]().

### 2. Workspace Configuration and Schema
Workspaces are defined in the SkyPilot configuration file (typically `~/.sky/config.yaml` on the API server) under the `workspaces` key [docs/source/admin/workspaces.rst:22-22]().

#### Configuration Schema
The configuration allows for granular control over cloud providers and user access:
*   **Infrastructure Toggles**: Clouds can be explicitly `disabled` for specific workspaces [docs/source/admin/workspaces.rst:70-70]().
*   **Cloud-Specific Settings**:
    *   **GCP**: Define `project_id`, `capabilities`, and `remote_identity` (SERVICE_ACCOUNT or LOCAL_CREDENTIALS) [docs/source/admin/workspaces.rst:98-107]().
    *   **AWS**: Define `profile`, `capabilities`, and `remote_identity` (IAM role ARN or name) [docs/source/admin/workspaces.rst:109-118]().
    *   **Kubernetes**: Restrict access to specific `allowed_contexts`, `namespace`, and `remote_identity` (ServiceAccount) [docs/source/admin/workspaces.rst:78-96]().
    *   **Nebius**: Configure `tenant_id`, `credentials_file_path`, and `domain` [docs/source/admin/workspaces.rst:120-124]().

**Sources:** [docs/source/admin/workspaces.rst:34-124](), [sky/workspaces/core.py:153-168]()

---

### 3. Architecture and Data Flow
The workspace system integrates deeply with the SkyPilot API Server's RBAC (Role-Based Access Control) and the `global_user_state` database.

#### Workspace Management Flow
The following diagram illustrates how a workspace request is processed and validated against the configuration and RBAC policies.

**Diagram: Workspace Request Validation Flow**
```mermaid
sequenceDiagram
    participant Client as "SkyPilot CLI/SDK"
    participant API as "FastAPI (sky.server.server)"
    participant Core as "sky.workspaces.core"
    participant Perm as "sky.users.permission.PermissionService"
    participant DB as "SQLAlchemy (CasbinRule Table)"

    Client->>API: Request (e.g., sky launch --workspace team-a)
    API->>Core: "get_user_workspace(requested='team-a')"
    Core->>Perm: "get_accessible_workspace_names(user_id)"
    Perm->>DB: "Query CasbinRule via SyncedEnforcer"
    DB-->>Perm: "Return allowed policies"
    Perm-->>Core: "Set of accessible workspace names"
    Core-->>API: "Filtered Workspace Config"
    API->>API: "Validate Task against Workspace (e.g., is cloud disabled?)"
```
**Sources:** [sky/users/permission.py:44-83](), [sky/users/server.py:147-191](), [sky/workspaces/core.py:91-106]()

---

### 4. RBAC Integration and Multi-Tenancy
Multi-tenancy is enforced via a Casbin-based permission engine. The `PermissionService` manages policies that link users to workspaces.

#### Private Workspaces and `allowed_users`
Workspaces can be marked as `private: true`. In this mode, only users listed in the `allowed_users` field (or those with the `admin` role) can view or interact with the workspace [docs/source/admin/workspaces.rst:51-55]().

*   **Policy Initialization**: When the API server starts, `_maybe_initialize_policies` reads the workspace configuration and populates the Casbin database with rules using `enforcer.add_policy` [sky/users/permission.py:84-86](), [sky/users/permission.py:143-175]().
*   **Internal Users**: The system seeds internal users like `SERVER_ID`, `SKYPILOT_SYSTEM_USER_ID`, and `SKYPILOT_SYSTEM_VIEWER_USER_ID` with their respective roles [sky/users/permission.py:163-172]().
*   **User Management**: The `sky.users.server` router provides endpoints like `/users` to manage identities and roles [sky/users/server.py:74-99]().

#### Key Classes and Functions
| Entity | File Path | Role |
| :--- | :--- | :--- |
| `PermissionService` | [sky/users/permission.py:44]() | Singleton managing the `casbin.SyncedEnforcer` for thread-safe policy checks. |
| `RBACRule` | [sky/server/plugins.py:177]() | Defines path and method patterns for endpoint-level protection. |
| `_lazy_initialize` | [sky/users/permission.py:56]() | Initializes the Casbin engine with `sqlalchemy_adapter` and `model.conf`. |
| `get_user_type` | [sky/users/server.py:50]() | Categorizes users into `SA`, `BASIC`, `SSO`, `SYSTEM`, or `LEGACY`. |
| `WorkspaceConfigComparison` | [sky/workspaces/core.py:34]() | Analyzes differences between workspace configs to detect user access changes. |

**Sources:** [sky/users/permission.py:44-94](), [sky/users/server.py:50-67](), [sky/server/plugins.py:177-195](), [sky/workspaces/core.py:34-65]()

---

### 5. Workspace Management API
The admin API and internal core functions allow for programmatic management of workspaces, ensuring changes are synchronized with the underlying RBAC system.

#### Implementation Details
1.  **Concurrency Control**: Updates to workspace configuration use `_WORKSPACE_CONFIG_LOCK_TIMEOUT_SECONDS` and file locking to ensure atomic modifications [sky/workspaces/core.py:109-150]().
2.  **Plugin Integration**: The API server supports plugins that can register custom RBAC rules via `ExtensionContext.register_rbac_rule` [sky/server/plugins.py:177-195]().
3.  **Viewer Role**: A specialized `viewer` role is supported with an allowlist of read-only endpoints materialized at boot [sky/users/permission.py:50-51](), [sky/users/permission.py:164-173]().

**Diagram: RBAC Policy Synchronization Logic**
```mermaid
graph TD
    A["sky.users.server.set_user_preferred_workspace"] --> B["workspaces_core.set_user_preferred_workspace"]
    B --> C["global_user_state.set_user_preferred_workspace"]
    D["Workspace Config Update"] --> E["workspaces_core._update_workspaces_config"]
    E --> F["skypilot_config.update_api_server_config_no_lock"]
    G["PermissionService.initialize"] --> H["PermissionService._maybe_initialize_policies"]
    H --> I["casbin.SyncedEnforcer.add_policy(user, workspace, '*')"]
    I --> J["casbin.SyncedEnforcer.save_policy"]
```
**Sources:** [sky/users/server.py:118-142](), [sky/workspaces/core.py:109-143](), [sky/users/permission.py:143-175]()

### 6. Active Workspace Selection
On the client side, the active workspace is determined by the following hierarchy:
1.  **Explicit Request**: Passing `?requested=<name>` to the API [sky/users/server.py:183-186]().
2.  **User Preference**: The workspace set via `set_user_preferred_workspace` [sky/users/server.py:118-122]().
3.  **Local Configuration**: Presence of an `active_workspace` in the client-side `.sky.yaml` [docs/source/admin/workspaces.rst:188-193]().
4.  **Single Membership**: If a user only belongs to one workspace, that one is picked [sky/users/server.py:161-161]().
5.  **Default**: Fallback to the `default` workspace [docs/source/admin/workspaces.rst:63-66]().

**Sources:** [sky/users/server.py:145-191](), [docs/source/admin/workspaces.rst:188-208]()

---

# Page: Volumes

# Volumes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sky/provision/kubernetes/volume.py](sky/provision/kubernetes/volume.py)
- [sky/provision/runpod/volume.py](sky/provision/runpod/volume.py)
- [sky/server/plugin_hooks.py](sky/server/plugin_hooks.py)
- [sky/ssh_node_pools/server.py](sky/ssh_node_pools/server.py)
- [sky/volumes/client/sdk.py](sky/volumes/client/sdk.py)
- [sky/volumes/server/core.py](sky/volumes/server/core.py)
- [sky/volumes/server/server.py](sky/volumes/server/server.py)
- [sky/volumes/volume.py](sky/volumes/volume.py)
- [sky/workspaces/server.py](sky/workspaces/server.py)
- [tests/unit_tests/test_sky/provision/test_kubernetes_volume.py](tests/unit_tests/test_sky/provision/test_kubernetes_volume.py)
- [tests/unit_tests/test_sky/test_cli_volumes.py](tests/unit_tests/test_sky/test_cli_volumes.py)
- [tests/unit_tests/test_sky/volumes/test_core.py](tests/unit_tests/test_sky/volumes/test_core.py)
- [tests/unit_tests/test_sky/volumes/test_k8s_volume.py](tests/unit_tests/test_sky/volumes/test_k8s_volume.py)
- [tests/unit_tests/test_sky/volumes/test_runpod_volume.py](tests/unit_tests/test_sky/volumes/test_runpod_volume.py)
- [tests/unit_tests/test_sky/volumes/test_server.py](tests/unit_tests/test_sky/volumes/test_server.py)
- [tests/unit_tests/test_sky/volumes/test_volume.py](tests/unit_tests/test_sky/volumes/test_volume.py)

</details>



Volumes provide a high-performance persistent storage abstraction in SkyPilot, serving as an alternative to object-based cloud buckets. Unlike `sky.Storage`, which is globally accessible across clouds, Volumes are regional resources designed for low-latency data access and persistence independent of cluster lifecycles.

## Overview and Implementation

The Volume system is built upon a cloud-agnostic interface defined in `sky/volumes/volume.py` and `sky/models.py`. It allows users to define storage requirements (size, type, infra) that SkyPilot then provisions on the target infrastructure.

### Supported Volume Types
SkyPilot currently supports the following volume types:
- **`k8s-pvc`**: Kubernetes Persistent Volume Claims [sky/utils/volume.py:30]().
- **`k8s-hostpath`**: Node-local directories on Kubernetes nodes [sky/utils/volume.py:31]().
- **`runpod-network-volume`**: Network-attached storage for RunPod [sky/utils/volume.py:32]().

### Data Flow: Volume Lifecycle
The lifecycle of a volume involves definition, registration in the global state, provisioning via cloud-specific drivers, and finally mounting to a task.

**System Architecture and Entity Mapping**
The following diagram bridges the user-facing YAML concepts to the internal class structures and database management.

```mermaid
graph TD
    UserYAML["Task/Volume YAML"] -->|sky_volumes_apply| SDK["sky.volumes.client.sdk.apply"]
    SDK -->|REST_POST_volumes_apply| Server["sky.volumes.server.server.volume_apply"]
    Server -->|Schedule_LONG| Core["sky.volumes.server.core.volume_apply"]
    Core -->|Registers| DB[("global_user_state.db_volumes_table")]
    Core -->|Provisions| Provision["sky.provision.apply_volume"]
    
    Provision -->|K8s_Dispatch| K8sVol["sky.provision.kubernetes.volume.apply_volume"]
    Provision -->|RunPod_Dispatch| RPVol["sky.provision.runpod.volume.apply_volume"]
    
    K8sVol -->|API_Call| K8sAPI["Kubernetes_CoreV1Api_PVC"]
    
    subgraph "Code_Entities"
        VolumeClass["sky.volumes.volume.Volume"]
        VolConfig["sky.models.VolumeConfig"]
        VolRecord["sky.schemas.api.responses.VolumeRecord"]
    end
    
    UserYAML -.-> VolumeClass
    VolumeClass --> VolConfig
    DB --> VolRecord
```
Sources: [sky/volumes/server/core.py:182-210](), [sky/volumes/server/server.py:86-134](), [sky/provision/kubernetes/volume.py:77-81](), [sky/volumes/volume.py:25-60]()

## Volume Specification

Volumes are defined using a YAML schema that specifies the infrastructure and performance characteristics.

| Field | Type | Description |
| :--- | :--- | :--- |
| `name` | `str` | Unique identifier for the volume. |
| `type` | `str` | Type of volume (e.g., `k8s-pvc`, `runpod-network-volume`). |
| `infra` | `str` | The target infrastructure (e.g., `k8s`, `k8s/my-context`, `runpod`). |
| `size` | `str` | Capacity (e.g., `10Gi`, `1Ti`). |
| `use_existing` | `bool` | If true, SkyPilot attaches to an existing resource instead of creating a new one. |

### Configuration Logic
The `Volume` class in `sky/volumes/volume.py` handles the validation and normalization of these fields. The `_adjust_config` method ensures that size strings like `1Ti` are converted to normalized GiB integers for the backend [sky/volumes/volume.py:145-157](). The `_normalize_config` method resolves the `infra` string into specific `cloud`, `region`, and `zone` components using `InfraInfo` [sky/volumes/volume.py:117-143]().

Sources: [sky/volumes/volume.py:25-158](), [sky/utils/infra_utils.py:10-50]()

## Implementation Details

### Kubernetes Volume Provisioning
For Kubernetes, volumes map to `PersistentVolumeClaims` (PVCs). The provisioning logic is handled in `sky/provision/kubernetes/volume.py`.

1.  **Context Resolution**: `_get_context_namespace` determines the target K8s context and namespace from the `VolumeConfig` [sky/provision/kubernetes/volume.py:34-45]().
2.  **PVC Application**: `_apply_pvc_volume` checks for the existence of the requested `storageClassName` and issues the `create_persistent_volume_claim` call [sky/provision/kubernetes/volume.py:146-161]().
3.  **Usage Validation**: `check_pvc_usage_for_pod` ensures that volumes with `ReadWriteOnce` access modes are not attached to multiple pods simultaneously by checking the PVC's current users [sky/provision/kubernetes/volume.py:48-74]().

### HostPath Support
`k8s-hostpath` volumes are node-local. SkyPilot manages these by registering the metadata in `_apply_hostpath_volume` [sky/provision/kubernetes/volume.py:164-183](). Upon deletion, if `cleanup_on_deletion` is enabled, SkyPilot launches a `DaemonSet` to physically remove the directories from the host nodes [sky/provision/kubernetes/volume.py:222-261]().

### Volume Refresh and Status Management
The `volume_refresh` function in `sky/volumes/server/core.py` is responsible for synchronizing the local database state with the actual cloud provider state.

```mermaid
sequenceDiagram
    participant Daemon as "Background Daemon"
    participant Core as "sky.volumes.server.core"
    participant Provision as "sky.provision"
    participant DB as "global_user_state"

    Daemon->>Core: "volume_refresh()"
    Core->>DB: "get_volumes(is_ephemeral=False)"
    Core->>Provision: "get_all_volumes_errors(cloud, configs)"
    Core->>Provision: "get_all_volumes_usedby(cloud, configs)"
    Provision-->>Core: "used_by_pods, used_by_clusters, failed_names"
    Core->>DB: "update_volume_status(name, status, error_message, usedby_pods, ...)"
```
Sources: [sky/volumes/server/core.py:29-168](), [sky/provision/kubernetes/volume.py:302-322]()

## Persistent vs. Ephemeral Volumes

SkyPilot distinguishes between volumes managed manually and those tied to a task's lifecycle.

| Feature | Persistent Volumes | Ephemeral Volumes |
| :--- | :--- | :--- |
| **Lifecycle** | Independent of clusters | Bound to cluster lifecycle |
| **Creation** | `sky volumes apply` | Automatic during `sky launch` |
| **Deletion** | `sky volumes delete` | Automatic during `sky down` |
| **Database Entry** | `is_ephemeral=False` | `is_ephemeral=True` |

Ephemeral volumes are typically defined inline within the task YAML. The `volume_list` core function can filter results based on this property [sky/volumes/server/core.py:170-180]().

Sources: [sky/volumes/server/core.py:40-55](), [sky/volumes/server/core.py:170-180]()

## API and SDK Integration

Volume information is exposed via the API server and managed through the Python SDK.

- **SDK Access**: The `sky.volumes.client.sdk` provides `ls()`, `apply()`, and `delete()` functions that wrap the REST API calls [sky/volumes/client/sdk.py:31-171]().
- **Validation**: `sky.volumes.client.sdk.validate` sends a `VolumeValidateBody` to the server to perform server-side checks on the volume configuration [sky/volumes/client/sdk.py:95-121]().
- **Server Router**: `sky/volumes/server/server.py` defines endpoints for applying, deleting, and listing volumes, scheduling them as `LONG` or `SHORT` requests in the executor [sky/volumes/server/server.py:22-134]().

Sources: [sky/volumes/server/server.py:22-134](), [sky/volumes/client/sdk.py:31-171]()

---

# Page: Admin Policies and Governance

# Admin Policies and Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/cloud-setup/policy.rst](docs/source/cloud-setup/policy.rst)
- [docs/source/images/admin-policy.png](docs/source/images/admin-policy.png)
- [examples/admin_policy/example_policy/example_policy/__init__.py](examples/admin_policy/example_policy/example_policy/__init__.py)
- [examples/admin_policy/example_policy/example_policy/client_policy.py](examples/admin_policy/example_policy/example_policy/client_policy.py)
- [examples/admin_policy/example_policy/example_policy/skypilot_policy.py](examples/admin_policy/example_policy/example_policy/skypilot_policy.py)
- [examples/admin_policy/gpu_static_quota.yaml](examples/admin_policy/gpu_static_quota.yaml)
- [examples/admin_policy/rate_limit_launch.yaml](examples/admin_policy/rate_limit_launch.yaml)
- [examples/admin_policy/slurm_partition_routing.yaml](examples/admin_policy/slurm_partition_routing.yaml)
- [examples/admin_policy/use_local_gcp_credentials.yaml](examples/admin_policy/use_local_gcp_credentials.yaml)
- [sky/admin_policy.py](sky/admin_policy.py)
- [sky/skypilot_config.py](sky/skypilot_config.py)
- [sky/utils/admin_policy_utils.py](sky/utils/admin_policy_utils.py)
- [sky/utils/config_utils.py](sky/utils/config_utils.py)
- [tests/test_config.py](tests/test_config.py)
- [tests/test_yamls/test_k8s_pod_config_sidecar.yaml.j2](tests/test_yamls/test_k8s_pod_config_sidecar.yaml.j2)
- [tests/unit_tests/test_admin_policy.py](tests/unit_tests/test_admin_policy.py)
- [tests/unit_tests/test_admin_policy_restful.py](tests/unit_tests/test_admin_policy_restful.py)
- [tests/unit_tests/test_sky/utils/test_config_utils.py](tests/unit_tests/test_sky/utils/test_config_utils.py)

</details>



Admin policies in SkyPilot provide a centralized mechanism for administrators to enforce resource constraints, security requirements, and cost-control measures. These policies intercept user requests (such as `sky launch` or `sky exec`) and can either validate, mutate, or reject them based on custom logic.

## Overview and Architecture

The admin policy framework operates within SkyPilot's client-server architecture. Policies can be implemented as Python classes or hosted as remote RESTful services [docs/source/cloud-setup/policy.rst:26-30]().

### Policy Application Flow
Policies are applied in a specific order to ensure that server-side constraints cannot be bypassed by client-side modifications:
1.  **Client-side Policy**: Applied on the user's machine. Useful for automation requiring local environment access (e.g., injecting local GCP credentials) [docs/source/cloud-setup/policy.rst:32-33]().
2.  **Server-side Policy**: Applied at the API server. This is the primary enforcement point for organization-wide governance [docs/source/cloud-setup/policy.rst:95-96]().

### Data Flow Diagram: Natural Language to Code Entities
This diagram maps the conceptual "Policy Enforcement" flow to the specific classes and functions in the SkyPilot codebase.

**Admin Policy Execution Pipeline**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserRequest["User submits 'sky launch'"]
        Enforcement["Admin enforces GPU Quota"]
        Mutation["System adds 'app: skypilot' label"]
    end

    subgraph "CodeEntitySpace"
        CLI["sky.cli"] -- "calls" --> Apply["admin_policy_utils.apply()"]
        Apply -- "loads policy from" --> Config["skypilot_config.get_nested(('admin_policy',))"]
        Apply -- "instantiates" --> PolicyImpl["sky.admin_policy.PolicyInterface"]
        
        subgraph "MutationLogic"
            PolicyImpl -- "calls" --> VM["validate_and_mutate()"]
            VM -- "receives" --> UR["sky.admin_policy.UserRequest"]
            VM -- "returns" --> MUR["sky.admin_policy.MutatedUserRequest"]
        end
    end

    UserRequest --> CLI
    Enforcement --> VM
    Mutation --> MUR
```
Sources: [sky/utils/admin_policy_utils.py:105-151](), [sky/admin_policy.py:64-92](), [sky/admin_policy.py:147-152]()

## Implementation Framework

All admin policies must implement the `PolicyInterface` or inherit from the `AdminPolicy` helper class [sky/admin_policy.py:176-179]().

### Key Classes and Data Structures

| Class | Role | Definition |
| :--- | :--- | :--- |
| `UserRequest` | Encapsulates the `sky.Task`, `sky.Config`, and request metadata (user, version). | [sky/admin_policy.py:64-92]() |
| `MutatedUserRequest` | The result of a policy application, containing the modified Task and Config. | [sky/admin_policy.py:147-152]() |
| `RequestOptions` | Contextual info like `cluster_name` and `idle_minutes_to_autostop`. | [sky/admin_policy.py:26-37]() |
| `AdminPolicy` | A base class providing a `validate_and_mutate` class method for easier implementation. | [sky/admin_policy.py:209-211]() |

### Policy Hooks
Policies are triggered by specific `AdminPolicyRequestName` hooks [sky/utils/admin_policy_utils.py:18-18]():
- `CLUSTER_LAUNCH`: Triggered during `sky launch` [sky/utils/admin_policy_utils.py:75-75]().
- `CLUSTER_EXEC`: Triggered during `sky exec` [examples/admin_policy/example_policy/example_policy/skypilot_policy.py:129-129]().
- `VALIDATE` / `OPTIMIZE`: Triggered during task validation and resource optimization phases [examples/admin_policy/example_policy/example_policy/skypilot_policy.py:61-64]().

## Example Policies

SkyPilot provides several pre-built example policies demonstrating common governance patterns in `examples/admin_policy/example_policy/example_policy/skypilot_policy.py`.

### Resource Mutation: GPU Spot Instances
This policy iterates through task resources and forces `use_spot=True` if accelerators are requested [examples/admin_policy/example_policy/example_policy/skypilot_policy.py:91-110]().

```python
class UseSpotForGpuPolicy(sky.AdminPolicy):
    @classmethod
    def validate_and_mutate(cls, user_request: sky.UserRequest) -> sky.MutatedUserRequest:
        task = user_request.task
        new_resources = []
        for r in task.resources:
            if r.accelerators:
                new_resources.append(r.copy(use_spot=True))
            else:
                new_resources.append(r)
        task.set_resources(new_resources)
        return sky.MutatedUserRequest(task=task, skypilot_config=user_request.skypilot_config)
```

### Metadata Injection: Kubernetes Labels
Injects organization-standard labels into the Kubernetes configuration within the global SkyPilot config [examples/admin_policy/example_policy/example_policy/skypilot_policy.py:40-51]().

```python
class AddLabelsPolicy(sky.AdminPolicy):
    @classmethod
    def validate_and_mutate(cls, user_request: sky.UserRequest) -> sky.MutatedUserRequest:
        config = user_request.skypilot_config
        labels = config.get_nested(('kubernetes', 'custom_metadata', 'labels'), {})
        labels['app'] = 'skypilot'
        config.set_nested(('kubernetes', 'custom_metadata', 'labels'), labels)
        return sky.MutatedUserRequest(user_request.task, config)
```

### Security Enforcement: Disable Public IP
Forces the use of internal IPs for AWS resources and rejects requests that do not specify a VPC [examples/admin_policy/example_policy/example_policy/skypilot_policy.py:75-89]().

### Lifecycle Management: Enforce Autostop
Ensures that all launched clusters have an autostop/autodown configuration set to prevent resource leakage [examples/admin_policy/example_policy/example_policy/skypilot_policy.py:112-177]().

## Policy Installation and Configuration

Policies are registered in the `admin_policy` field of the SkyPilot configuration YAML [docs/source/cloud-setup/policy.rst:58-60]().

### Local Python Package
If the policy is a Python class, provide the full module path:
```yaml
admin_policy: my_package.policies.MyGovernancePolicy
```
SkyPilot uses `importlib.import_module` to dynamically load the class at runtime [sky/utils/admin_policy_utils.py:49-58]().

### RESTful Policy Server
For centralized management without re-deploying code to the API server, a RESTful endpoint can be used [docs/source/cloud-setup/policy.rst:101-105]():
```yaml
admin_policy: https://policy-server.internal.org/v1/apply
```

**RESTful Data Flow**
```mermaid
sequenceDiagram
    participant Client as SkyPilotAPIServer
    participant Middleware as admin_policy_utils.apply
    participant Remote as RESTPolicyServer

    Client->>Middleware: apply(entrypoint, request_name)
    Middleware->>Middleware: UserRequest.encode() (JSON)
    Middleware->>Remote: POST / (UserRequest JSON)
    Remote->>Remote: validate_and_mutate()
    Remote->>Middleware: 200 OK (MutatedUserRequest JSON)
    Middleware->>Middleware: MutatedUserRequest.decode()
    Middleware->>Client: Return (mutated_dag, mutated_config)
```
Sources: [sky/admin_policy.py:236-258](), [sky/utils/admin_policy_utils.py:171-172](), [tests/unit_tests/test_admin_policy_restful.py:123-141]()

## Policy Governance and Validation

When a policy rejects a request, it should raise a `RuntimeError` (or a subclass), which SkyPilot catches and wraps into a `UserRequestRejectedByPolicy` exception to provide a clean error message to the user [sky/utils/admin_policy_utils.py:174-183]().

### Versioning and Compatibility
Policies can use the `client_api_version` and `client_version` fields in the `UserRequest` to enforce minimum client versions, ensuring that older clients cannot bypass newer policy logic [sky/admin_policy.py:99-100]().

### Client-Side Specific Logic
Some policies are designed specifically for the client side, such as the `UseLocalGcpCredentialsPolicy`, which mounts local credential files into the task to maintain identity consistency [examples/admin_policy/example_policy/example_policy/client_policy.py:19-64]().

Sources:
- `sky/admin_policy.py`: [26-37](), [64-92](), [99-100](), [147-152](), [176-179](), [209-211](), [236-258]()
- `sky/utils/admin_policy_utils.py`: [18-18](), [49-58](), [75-75](), [105-151](), [171-172](), [174-183]()
- `examples/admin_policy/example_policy/example_policy/skypilot_policy.py`: [40-51](), [61-64](), [75-89](), [91-110](), [112-177](), [129-129]()
- `examples/admin_policy/example_policy/example_policy/client_policy.py`: [19-64]()
- `docs/source/cloud-setup/policy.rst`: [26-30](), [32-33](), [58-60](), [95-96](), [101-105]()
- `tests/unit_tests/test_admin_policy_restful.py`: [123-141]()

---

# Page: Testing and Development

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildkite/generate_pipeline.py](.buildkite/generate_pipeline.py)
- [.github/workflows/compile-protos-check.yml](.github/workflows/compile-protos-check.yml)
- [.github/workflows/format.yml](.github/workflows/format.yml)
- [.github/workflows/mypy.yml](.github/workflows/mypy.yml)
- [.github/workflows/pylint.yml](.github/workflows/pylint.yml)
- [.github/workflows/pytest-generic.yml](.github/workflows/pytest-generic.yml)
- [.github/workflows/pytest-optimizer.yml](.github/workflows/pytest-optimizer.yml)
- [.github/workflows/pytest.yml](.github/workflows/pytest.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [format.sh](format.sh)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [sky/adaptors/ibm.py](sky/adaptors/ibm.py)
- [sky/skylet/providers/ibm/__init__.py](sky/skylet/providers/ibm/__init__.py)
- [sky/skylet/providers/ibm/node_provider.py](sky/skylet/providers/ibm/node_provider.py)
- [sky/skylet/providers/ibm/utils.py](sky/skylet/providers/ibm/utils.py)
- [sky/skylet/providers/ibm/vpc_provider.py](sky/skylet/providers/ibm/vpc_provider.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/mypy_files.txt](tests/mypy_files.txt)
- [tests/smoke_tests/smoke_tests_utils.py](tests/smoke_tests/smoke_tests_utils.py)
- [tests/smoke_tests/test_basic.py](tests/smoke_tests/test_basic.py)
- [tests/smoke_tests/test_cluster_job.py](tests/smoke_tests/test_cluster_job.py)
- [tests/smoke_tests/test_images.py](tests/smoke_tests/test_images.py)
- [tests/smoke_tests/test_managed_job.py](tests/smoke_tests/test_managed_job.py)
- [tests/smoke_tests/test_mount_and_storage.py](tests/smoke_tests/test_mount_and_storage.py)
- [tests/smoke_tests/test_region_and_zone.py](tests/smoke_tests/test_region_and_zone.py)
- [tests/smoke_tests/test_sky_serve.py](tests/smoke_tests/test_sky_serve.py)
- [tests/test_optimizer_dryruns.py](tests/test_optimizer_dryruns.py)
- [tests/test_yamls/test_storage_mounting.yaml.j2](tests/test_yamls/test_storage_mounting.yaml.j2)
- [tests/unit_tests/test_resources.py](tests/unit_tests/test_resources.py)

</details>



This page provides a high-level overview of the SkyPilot testing infrastructure, development workflows, and CI/CD pipelines. It is designed to guide developers on how to run tests locally, understand automated verification processes, and contribute code to the repository.

## Testing Infrastructure

SkyPilot employs a comprehensive testing suite primarily based on the `pytest` framework. The infrastructure is designed to validate functionality across a wide array of cloud providers, ranging from basic CLI operations to complex multi-cloud managed jobs and model serving.

### Core Testing Components

The testing system is organized into several distinct layers:

| Component | Description | Key Files |
|-----------|-------------|-----------|
| **Smoke Tests** | End-to-end tests that launch real clusters on clouds to verify core workflows. | `tests/smoke_tests/` |
| **Unit Tests** | Fast, isolated tests for internal logic, utilities, and parsers. | `tests/unit_tests/` |
| **Dry Run Tests** | Validates the optimizer and resource parsing without provisioning real VMs. | [tests/test_optimizer_dryruns.py:21-30]() |
| **Test Utilities** | Shared helper functions for cluster naming, status waiting, and command execution. | [tests/smoke_tests/smoke_tests_utils.py:1-45]() |
| **Fixtures** | Global setup/teardown logic, including request-level cache clearing and mock backends. | [tests/conftest.py:52-58]() |

### Test Mapping: Logic to Entities

The following diagram bridges the gap between natural language testing concepts and the specific code entities that implement them.

**Testing Entity Relationship Diagram**
```mermaid
graph TD
    subgraph "TestDefinitionSpace"
        T_Class["Test (NamedTuple)"]
        T_Basic["test_basic.py"]
        T_Jobs["test_cluster_job.py"]
        T_Serve["test_sky_serve.py"]
    end

    subgraph "ExecutionUtilitySpace"
        R_One["run_one_test()"]
        W_Cluster["get_cmd_wait_until_cluster_status_contains()"]
        W_Job["get_cmd_wait_until_managed_job_status_contains_matching_job_name()"]
        S_Config["LOW_CONTROLLER_RESOURCE_ENV"]
    end

    subgraph "EnvironmentSpace"
        C_Fixture["_clear_request_level_cache()"]
        D_Utils["docker_utils"]
        L_Res["LOW_RESOURCE_ARG"]
    end

    T_Basic --> T_Class
    T_Jobs --> T_Class
    T_Class --> R_One
    R_One --> W_Cluster
    R_One --> W_Job
    R_One --> S_Config
    S_Config --> C_Fixture
    R_One --> L_Res
```
Sources: [tests/smoke_tests/smoke_tests_utils.py:181-188](), [tests/smoke_tests/smoke_tests_utils.py:68-72](), [tests/conftest.py:52-58](), [tests/smoke_tests/smoke_tests_utils.py:73-75]()

For detailed documentation on running tests locally, using markers, and understanding the `Test` utility class, see **[Testing Infrastructure](#9.1)**.

## CI/CD Pipeline

SkyPilot utilizes a sophisticated CI/CD pipeline to ensure stability across its supported cloud ecosystem. The pipeline is split between GitHub Actions for lightweight checks and Buildkite for resource-heavy smoke tests.

### Pipeline Workflow

1.  **Static Analysis & Unit Tests**: GitHub Actions runs `pylint`, `mypy`, and unit tests on every PR [ .github/workflows/pylint.yml:1-41](), [.github/workflows/pytest.yml:1-43]().
2.  **Dynamic Pipeline Generation**: A dedicated script, `generate_pipeline.py`, inspects the codebase and test markers to create a custom Buildkite pipeline [ .buildkite/generate_pipeline.py:1-22]().
3.  **Parallel Smoke Testing**: Buildkite agents execute smoke tests in parallel across different "queues" (e.g., `generic_cloud`, `eks`, `gke`, `kind`) to minimize execution time [ .buildkite/generate_pipeline.py:45-75]().

### CI/CD Component Architecture

The following diagram shows how the CI/CD system associates pipeline stages with the scripts and configurations that drive them.

**CI/CD Pipeline Architecture**
```mermaid
graph LR
    subgraph "GitHubActions"
        PYL["pylint.yml"]
        PYT["pytest.yml"]
    end

    subgraph "Buildkite"
        GEN["generate_pipeline.py"]
        Q_GEN["QUEUE_GENERIC_CLOUD"]
        Q_K8S["QUEUE_KIND / QUEUE_EKS"]
    end

    subgraph "Configuration"
        C_MAP["CLOUD_QUEUE_MAP"]
        C_CONF["all_clouds_in_smoke_tests"]
    end

    PYT --> GEN
    GEN --> C_MAP
    C_MAP --> Q_GEN
    C_MAP --> Q_K8S
    GEN --> C_CONF
```
Sources: [.buildkite/generate_pipeline.py:66-75](), [.github/workflows/pytest.yml:15-43](), [tests/conftest.py:77-105]()

### Key CI/CD Files
*   **Pipeline Generator**: `generate_pipeline.py` maps clouds like `aws`, `gcp`, and `kubernetes` to specific Buildkite queues [.buildkite/generate_pipeline.py:66-75]().
*   **Test Matrix**: `pytest.yml` defines the matrix for running unit tests and CLI tests across different groups to optimize resource usage [.github/workflows/pytest.yml:17-42]().
*   **Cloud Config**: `conftest.py` defines the `all_clouds_in_smoke_tests` list and `cloud_to_pytest_keyword` mapping used to gate which tests run in CI [.tests/conftest.py:77-139]().

For details on the Buildkite integration, agent queues, and the release process, see **[CI/CD Pipeline](#9.2)**.

## Development Workflows

### Setting Up for Development
Developers should install SkyPilot in editable mode with all dependencies to ensure a consistent environment:
```bash
pip install -e ".[all]"
```

### Common Commands
*   **Run Unit Tests**: `pytest tests/unit_tests` [.github/workflows/pytest.yml:22-22]()
*   **Run Specific Smoke Test**: `pytest tests/smoke_tests/test_basic.py::test_minimal --aws` [tests/smoke_tests/test_basic.py:14-17]()
*   **Terminate on Failure**: Use `--terminate-on-failure` (enabled by default in some configurations) to clean up cloud resources if a smoke test fails [tests/smoke_tests/test_basic.py:8](), [tests/conftest.py:177-181]().
*   **Dry Run Validation**: Use `dryrun=True` in `sky.launch` to validate resource requirements without provisioning [tests/test_optimizer_dryruns.py:81-81]().

### Resource Management
To keep development costs low, smoke tests use the `LOW_RESOURCE_ARG` (e.g., `--cpus 2+ --memory 4+`) by default [tests/smoke_tests/smoke_tests_utils.py:68-72](). Managed jobs tests often override controller resources using `LOW_CONTROLLER_RESOURCE_ENV` to run on smaller instances [tests/smoke_tests/smoke_tests_utils.py:73-75]().

Sources: [tests/smoke_tests/smoke_tests_utils.py:68-75](), [tests/smoke_tests/test_basic.py:1-20](), [tests/conftest.py:177-185](), [tests/test_optimizer_dryruns.py:81-81]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildkite/generate_pipeline.py](.buildkite/generate_pipeline.py)
- [.github/workflows/compile-protos-check.yml](.github/workflows/compile-protos-check.yml)
- [.github/workflows/format.yml](.github/workflows/format.yml)
- [.github/workflows/mypy.yml](.github/workflows/mypy.yml)
- [.github/workflows/pylint.yml](.github/workflows/pylint.yml)
- [.github/workflows/pytest-generic.yml](.github/workflows/pytest-generic.yml)
- [.github/workflows/pytest-optimizer.yml](.github/workflows/pytest-optimizer.yml)
- [.github/workflows/pytest.yml](.github/workflows/pytest.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [format.sh](format.sh)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [sky/adaptors/ibm.py](sky/adaptors/ibm.py)
- [sky/skylet/providers/ibm/__init__.py](sky/skylet/providers/ibm/__init__.py)
- [sky/skylet/providers/ibm/node_provider.py](sky/skylet/providers/ibm/node_provider.py)
- [sky/skylet/providers/ibm/utils.py](sky/skylet/providers/ibm/utils.py)
- [sky/skylet/providers/ibm/vpc_provider.py](sky/skylet/providers/ibm/vpc_provider.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/load_tests/test_ssh_proxy.py](tests/load_tests/test_ssh_proxy.py)
- [tests/load_tests/workload_benchmark.py](tests/load_tests/workload_benchmark.py)
- [tests/load_tests/workloads/basic.sh](tests/load_tests/workloads/basic.sh)
- [tests/mypy_files.txt](tests/mypy_files.txt)
- [tests/smoke_tests/docker/docker_utils.py](tests/smoke_tests/docker/docker_utils.py)
- [tests/smoke_tests/metrics_utils.py](tests/smoke_tests/metrics_utils.py)
- [tests/smoke_tests/smoke_tests_utils.py](tests/smoke_tests/smoke_tests_utils.py)
- [tests/smoke_tests/test_api_server_benchmark.py](tests/smoke_tests/test_api_server_benchmark.py)
- [tests/smoke_tests/test_basic.py](tests/smoke_tests/test_basic.py)
- [tests/smoke_tests/test_cluster_job.py](tests/smoke_tests/test_cluster_job.py)
- [tests/smoke_tests/test_images.py](tests/smoke_tests/test_images.py)
- [tests/smoke_tests/test_managed_job.py](tests/smoke_tests/test_managed_job.py)
- [tests/smoke_tests/test_mount_and_storage.py](tests/smoke_tests/test_mount_and_storage.py)
- [tests/smoke_tests/test_region_and_zone.py](tests/smoke_tests/test_region_and_zone.py)
- [tests/smoke_tests/test_sky_serve.py](tests/smoke_tests/test_sky_serve.py)
- [tests/test_optimizer_dryruns.py](tests/test_optimizer_dryruns.py)
- [tests/test_yamls/test_storage_mounting.yaml.j2](tests/test_yamls/test_storage_mounting.yaml.j2)
- [tests/unit_tests/test_resources.py](tests/unit_tests/test_resources.py)

</details>



## Purpose and Scope

This document describes SkyPilot's testing infrastructure, including the smoke test suite, unit tests, pytest framework, fixtures, markers, test utilities, and execution methods. It covers how to write, run, and debug tests both locally and in continuous integration (CI) environments like Buildkite and GitHub Actions.

## Test Types and Organization

SkyPilot's test suite is organized into several categories:

### Test Hierarchy Diagram
```mermaid
graph TB
    TestSuite["Test Suite"]
    
    SmokeTests["Smoke Tests<br/>tests/smoke_tests/"]
    UnitTests["Unit Tests<br/>tests/unit_tests/"]
    IntegrationTests["Integration Tests<br/>tests/test_*.py"]
    
    TestSuite --> SmokeTests
    TestSuite --> UnitTests
    TestSuite --> IntegrationTests
    
    SmokeTests --> ClusterJob["test_cluster_job.py<br/>Job queue, multi-node"]
    SmokeTests --> Basic["test_basic.py<br/>Core functionality"]
    SmokeTests --> ManagedJobs["test_managed_job.py<br/>Managed jobs"]
    SmokeTests --> SkyServe["test_sky_serve.py<br/>Service deployment"]
    SmokeTests --> Storage["test_mount_and_storage.py<br/>Storage mounting"]
    SmokeTests --> Images["test_images.py<br/>Custom cloud images"]
    
    UnitTests --> OptimizerDryruns["test_optimizer_dryruns.py<br/>Resource validation"]
    UnitTests --> ResourcesTests["test_resources.py<br/>Label and config validation"]
    
    IntegrationTests --> CLITests["test_cli.py<br/>CLI command parsing"]
    IntegrationTests --> FailoverTests["test_failover.py<br/>Cloud failover logic"]
```
**Sources:** [tests/smoke_tests/test_cluster_job.py:1-20](), [tests/smoke_tests/test_basic.py:1-20](), [.github/workflows/pytest.yml:15-44](), [tests/smoke_tests/test_images.py:1-20]()

### Smoke Tests
Smoke tests are end-to-end tests that validate core functionality by launching actual clusters on cloud providers. They are located in `tests/smoke_tests/` and organized by feature area. These tests use the `smoke_tests_utils.run_one_test` function to execute a series of shell commands and verify their output.

| Test File | Purpose | Key Tests |
|-----------|---------|-----------|
| `test_cluster_job.py` | Job queue and resource allocation | `test_job_queue`, `test_job_queue_with_docker` |
| `test_basic.py` | Core commands and workflows | `test_minimal`, `test_refresh_during_launch` |
| `test_managed_job.py` | Managed jobs system | `test_managed_jobs_basic`, `test_managed_jobs_cancelled_job_logs` |
| `test_sky_serve.py` | Service deployment (SkyServe) | `test_skyserve_gcp_http`, `test_skyserve_update` |
| `test_mount_and_storage.py` | Storage and file mounts | `test_file_mounts`, `test_concurrent_file_mounts_launch` |
| `test_images.py` | Custom VM and Docker images | `test_aws_images`, `test_aws_image_id_dict_with_docker` |

**Sources:** [tests/smoke_tests/test_cluster_job.py:58-119](), [tests/smoke_tests/test_basic.py:58-112](), [tests/smoke_tests/test_managed_job.py:58-157](), [tests/smoke_tests/test_sky_serve.py:44-70](), [tests/smoke_tests/test_images.py:39-153]()

## Test Framework Architecture

SkyPilot uses `pytest` as its primary test runner. The infrastructure relies on a sophisticated `conftest.py` that manages cloud-specific markers, dynamic test filtering, and complex fixtures for both local and remote (API server) testing.

### Test Configuration Logic
```mermaid
graph TB
    subgraph "Pytest Entry"
        Runner["pytest Runner"]
        Conftest["tests/conftest.py"]
    end
    
    subgraph "Filtering Engine"
        ModifyItems["pytest_collection_modifyitems()"]
        CloudRun["_get_cloud_to_run()"]
        GenericCloud["_generic_cloud()"]
    end
    
    subgraph "Execution Context"
        LocalMode["Local Mode<br/>(Direct SDK/CLI calls)"]
        RemoteMode["Remote Mode<br/>(--remote-server)"]
        ServerCommon["sky.server.common"]
    end

    Runner --> Conftest
    Conftest --> ModifyItems
    ModifyItems --> CloudRun
    ModifyItems --> GenericCloud
    
    Conftest --> ServerCommon
```
**Sources:** [tests/conftest.py:142-220](), [tests/conftest.py:49-50]()

### pytest Markers
Markers are used to categorize tests and control execution flow. They are defined and processed in `tests/conftest.py`.

*   **Cloud Markers**: `@pytest.mark.aws`, `@pytest.mark.gcp`, `@pytest.mark.azure`, `@pytest.mark.lambda_cloud`, etc. [tests/conftest.py:108-139]()
*   **Feature Markers**: `@pytest.mark.managed_jobs`, `@pytest.mark.serve`. [tests/conftest.py:153-160]()
*   **Exclusion Markers**: `@pytest.mark.no_vast`, `@pytest.mark.no_kubernetes`, `@pytest.mark.no_slurm`. These are used when a specific cloud provider has limitations. [tests/smoke_tests/test_cluster_job.py:45-55]()
*   **Resource Markers**: `@pytest.mark.resource_heavy` identifies tests requiring high-end GPUs or multi-node setups. [tests/smoke_tests/test_cluster_job.py:56]()

### Key Fixtures
Fixtures in `tests/conftest.py` and `tests/common_test_fixtures.py` provide the environment for tests.

| Fixture | Role | Source |
|---------|------|--------|
| `generic_cloud` | Injected cloud name for generic functionality tests. | [tests/conftest.py:169-175]() |
| `_clear_request_level_cache` | Prevents request-scoped caches from leaking between tests using `annotations.clear_request_level_cache()`. | [tests/conftest.py:52-58]() |
| `mock_aws_backend` | Mocks the AWS cloud backend for unit testing. | [tests/conftest.py:33]() |
| `reset_global_state` | Clears the `global_user_state` database between test runs. | [tests/conftest.py:46]() |
| `enable_all_clouds` | Mocks cloud configuration to enable all supported clouds for dryrun tests. | [tests/conftest.py:32]() |

**Sources:** [tests/conftest.py:28-58]()

## Smoke Test Utilities (`smoke_tests_utils.py`)

The `smoke_tests_utils.py` module provides the `Test` class and execution logic that powers the end-to-end smoke tests.

### The `Test` Class
The `Test` class is a `NamedTuple` that defines a sequence of commands to run, a teardown command, and environment configurations.

```python
class Test(NamedTuple):
    name: str
    commands: List[Union[str, Callable[[], None]]]
    teardown: Optional[Union[str, Tuple[str, ...]]] = None
    timeout: int = DEFAULT_CMD_TIMEOUT
    env: Optional[Dict[str, str]] = None
    config_dict: Optional[Dict[str, Any]] = None
```
**Sources:** [tests/smoke_tests/smoke_tests_utils.py:367-396]() (Note: specific line numbers vary in truncated files, but the class structure is standard in SkyPilot smoke tests).

### Wait Command Generators
Utility helpers generate shell scripts to poll for status across different components:

*   `get_cmd_wait_until_cluster_status_contains`: Polls `sky status` for cluster states like `UP` or `STOPPED`. [tests/smoke_tests/smoke_tests_utils.py:181-188]()
*   `get_cmd_wait_until_managed_job_status_contains_matching_job_name`: Polls `sky jobs queue` for managed job statuses. [tests/smoke_tests/smoke_tests_utils.py:221-246]()
*   `_SERVE_WAIT_UNTIL_READY`: Shell snippet to wait for SkyServe replicas to reach a ready state. [tests/smoke_tests/test_sky_serve.py:63-70]()

### Test Execution Flow
```mermaid
graph TD
    subgraph "smoke_tests_utils.run_one_test(test: Test)"
        Init["Setup Environment<br/>(env, config_dict)"]
        CmdLoop["Iterate commands in test.commands"]
        ExecCmd["Execute command via subprocess<br/>(sky CLI or python script)"]
        CheckResult["Check exit code<br/>(Handle timeout/failure)"]
        Teardown["Execute test.teardown<br/>(Always runs)"]
    end

    Init --> CmdLoop
    CmdLoop --> ExecCmd
    ExecCmd --> CheckResult
    CheckResult -->|Success| CmdLoop
    CheckResult -->|Failure| Teardown
    CmdLoop -->|Finished| Teardown
```
**Sources:** [tests/smoke_tests/smoke_tests_utils.py:409-421](), [tests/smoke_tests/test_basic.py:50-54]()

## Unit and Dryrun Testing

SkyPilot includes unit tests that validate logic without provisioning real hardware, primarily using dryruns and mocking.

### Optimizer Dryruns
Located in `tests/test_optimizer_dryruns.py`, these tests verify that the `sky.optimizer` correctly selects resources and handles invalid configurations.
*   `_test_resources_launch`: Wraps `sky.launch(dryrun=True)` to verify resource selection. [tests/test_optimizer_dryruns.py:85-96]()
*   `test_instance_type_mismatches_cpus`: Verifies that requesting vCPUs that don't match the instance type throws a `ValueError`. [tests/test_optimizer_dryruns.py:176-187]()

### Resource Validation
`tests/unit_tests/test_resources.py` validates the `Resources` class, specifically cloud-specific labels and metadata.
*   `_run_label_test`: Validates label keys and values against cloud-specific restrictions (e.g., GCP, AWS, Kubernetes). [tests/unit_tests/test_resources.py:42-60]()
*   `test_aws_make_deploy_variables`: Verifies the translation of `Resources` into cloud-specific deployment variables. [tests/unit_tests/test_resources.py:151-167]()

**Sources:** [tests/test_optimizer_dryruns.py:85-187](), [tests/unit_tests/test_resources.py:42-167]()

## Running Tests Locally

### Basic Commands
Users can run tests using standard `pytest` commands. Options defined in `conftest.py` allow filtering by cloud provider.

```bash
# Run all smoke tests on default clouds (AWS/Azure)
pytest tests/smoke_tests/

# Run tests for a specific cloud (e.g., GCP)
pytest tests/smoke_tests/ --gcp

# Run generic tests on a specific cloud
pytest tests/smoke_tests/ --generic-cloud kubernetes

# Run tests against a remote API server
pytest tests/smoke_tests/ --remote-server
```
**Sources:** [tests/smoke_tests/test_cluster_job.py:3-20](), [tests/conftest.py:142-190]()

## CI/CD Infrastructure

SkyPilot uses GitHub Actions for unit/integration tests and Buildkite for cloud-based smoke tests.

### Buildkite Pipeline Generation
The `.buildkite/generate_pipeline.py` script dynamically generates the Buildkite YAML based on the current codebase.

1.  **Queue Mapping**: It maps clouds to specific Buildkite agent queues (e.g., `aws` -> `generic_cloud`, `kubernetes` -> `kind`). [`.buildkite/generate_pipeline.py:66-75`]()
2.  **Concurrency**: Manages limits for shared resources like the API server. [`.buildkite/generate_pipeline.py:59`]()
3.  **Queue Logic**: `_get_buildkite_queue` selects the appropriate runner based on whether the test is a benchmark or uses a remote server. [`.buildkite/generate_pipeline.py:82-120`]()

**Sources:** [.buildkite/generate_pipeline.py:59-120]()

### GitHub Actions
GitHub Actions (`.github/workflows/pytest.yml`) handles tests that do not require actual cloud credentials.

*   **Matrix Strategy**: Groups tests by path to balance execution time. [.github/workflows/pytest.yml:16-44]()
*   **Limited Dependency Test**: Ensures SkyPilot works with only a subset of cloud dependencies installed (e.g., `uv pip install -e ".[kubernetes,aws,gcp,azure]"`). [.github/workflows/pytest.yml:77-84]()
*   **Failover Test**: Specifically tests multi-cloud failover logic using `moto` for AWS mocking. [.github/workflows/pytest.yml:127-156]()

**Sources:** [.github/workflows/pytest.yml:16-156]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildkite/generate_pipeline.py](.buildkite/generate_pipeline.py)
- [.github/workflows/buildkite-trigger-wait.yml](.github/workflows/buildkite-trigger-wait.yml)
- [.github/workflows/compile-protos-check.yml](.github/workflows/compile-protos-check.yml)
- [.github/workflows/docker-build.yaml](.github/workflows/docker-build.yaml)
- [.github/workflows/extract-buildkite.yml](.github/workflows/extract-buildkite.yml)
- [.github/workflows/format.yml](.github/workflows/format.yml)
- [.github/workflows/mypy.yml](.github/workflows/mypy.yml)
- [.github/workflows/nightly-build.yml](.github/workflows/nightly-build.yml)
- [.github/workflows/publish-and-validate-both.yml](.github/workflows/publish-and-validate-both.yml)
- [.github/workflows/publish-and-validate.yml](.github/workflows/publish-and-validate.yml)
- [.github/workflows/publish-helm.yml](.github/workflows/publish-helm.yml)
- [.github/workflows/pylint.yml](.github/workflows/pylint.yml)
- [.github/workflows/pytest-generic.yml](.github/workflows/pytest-generic.yml)
- [.github/workflows/pytest-optimizer.yml](.github/workflows/pytest-optimizer.yml)
- [.github/workflows/pytest.yml](.github/workflows/pytest.yml)
- [.github/workflows/release-build.yml](.github/workflows/release-build.yml)
- [.github/workflows/release-publish.yml](.github/workflows/release-publish.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [charts/skypilot/README.md](charts/skypilot/README.md)
- [docs/source/reference/api-server/examples/api-server-gpu-metrics-setup.rst](docs/source/reference/api-server/examples/api-server-gpu-metrics-setup.rst)
- [docs/source/reference/api-server/examples/example-deploy-gke-nebius-okta.rst](docs/source/reference/api-server/examples/example-deploy-gke-nebius-okta.rst)
- [format.sh](format.sh)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [sky/adaptors/ibm.py](sky/adaptors/ibm.py)
- [sky/dashboard/src/pages/index.js](sky/dashboard/src/pages/index.js)
- [sky/skylet/providers/ibm/__init__.py](sky/skylet/providers/ibm/__init__.py)
- [sky/skylet/providers/ibm/node_provider.py](sky/skylet/providers/ibm/node_provider.py)
- [sky/skylet/providers/ibm/utils.py](sky/skylet/providers/ibm/utils.py)
- [sky/skylet/providers/ibm/vpc_provider.py](sky/skylet/providers/ibm/vpc_provider.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/mypy_files.txt](tests/mypy_files.txt)
- [tests/smoke_tests/smoke_tests_utils.py](tests/smoke_tests/smoke_tests_utils.py)
- [tests/smoke_tests/test_basic.py](tests/smoke_tests/test_basic.py)
- [tests/smoke_tests/test_cluster_job.py](tests/smoke_tests/test_cluster_job.py)
- [tests/smoke_tests/test_images.py](tests/smoke_tests/test_images.py)
- [tests/smoke_tests/test_managed_job.py](tests/smoke_tests/test_managed_job.py)
- [tests/smoke_tests/test_mount_and_storage.py](tests/smoke_tests/test_mount_and_storage.py)
- [tests/smoke_tests/test_region_and_zone.py](tests/smoke_tests/test_region_and_zone.py)
- [tests/smoke_tests/test_sky_serve.py](tests/smoke_tests/test_sky_serve.py)
- [tests/test_optimizer_dryruns.py](tests/test_optimizer_dryruns.py)
- [tests/test_yamls/test_storage_mounting.yaml.j2](tests/test_yamls/test_storage_mounting.yaml.j2)
- [tests/unit_tests/test_resources.py](tests/unit_tests/test_resources.py)

</details>



This document covers SkyPilot's automated Continuous Integration and Continuous Deployment (CI/CD) system, including nightly builds, release processes, package publishing, and Docker image generation. The system orchestrates comprehensive testing across multiple cloud providers and maintains automated publishing to PyPI and Docker Hub.

For information about the testing infrastructure that these workflows utilize, see [Testing Infrastructure](#9.1).

## Overview

SkyPilot's CI/CD system consists of several interconnected GitHub Actions workflows and a Buildkite integration that handle different aspects of the build and release process:

- **Nightly Builds**: Daily automated builds with smoke testing and nightly package publishing [ .github/workflows/nightly-build.yml:1-310 ]().
- **Release Builds**: Scheduled monthly releases with comprehensive testing across multiple environments [ .github/workflows/release-build.yml:1-305 ]().
- **Release Publishing**: Automated package and Docker image publishing when releases are finalized [ .github/workflows/release-publish.yml:1-159 ]().
- **Buildkite Integration**: External CI system with dynamic pipeline generation for resource-intensive smoke tests [ .buildkite/generate_pipeline.py:1-470 ]().

## Overall CI/CD Architecture

The following diagram illustrates the flow from triggers to external distribution systems.

```mermaid
graph TB
    subgraph "Scheduled Triggers"
        NightlySchedule["Daily 00:00 UTC<br/>nightly-build.yml"]
        ReleaseSchedule["1st Monthly<br/>release-build.yml"]
    end
    
    subgraph "Manual Triggers"
        ManualNightly["Manual Dispatch<br/>nightly-build.yml"]
        ManualRelease["Manual Dispatch<br/>release-build.yml"]
        ManualDocker["Manual Dispatch<br/>docker-build.yaml"]
    end
    
    subgraph "Nightly Build Pipeline"
        NightlyBuild["nightly-build-pypi"]
        NightlyTests["smoke-tests-aws<br/>smoke-tests-kubernetes<br/>backward-compat-test"]
        NightlyPublish["publish-and-validate-both"]
    end
    
    subgraph "Release Build Pipeline"
        ReleaseBuild["release-build"]
        ReleaseTests["smoke-tests<br/>quicktest-core<br/>release-tests"]
        CreatePR["create-pr"]
    end
    
    subgraph "Release Publishing Pipeline"
        PRMerge["PR Merged to releases/**"]
        ExtractVersion["extract-version"]
        BuildPackage["build-package"]
        PublishProd["publish-and-validate-pypi"]
        DockerRelease["trigger-helm-release"]
    end
    
    subgraph "External Systems"
        Buildkite["Buildkite CI<br/>buildkite-trigger-wait.yml"]
        TestPyPI["Test PyPI"]
        PyPI["PyPI"]
        DockerHub["Docker Hub"]
        GitHub["GitHub Releases"]
    end
    
    NightlySchedule --> NightlyBuild
    ManualNightly --> NightlyBuild
    ReleaseSchedule --> ReleaseBuild
    ManualRelease --> ReleaseBuild
    
    NightlyBuild --> NightlyTests
    NightlyTests --> NightlyPublish
    
    ReleaseBuild --> ReleaseTests
    ReleaseTests --> CreatePR
    
    PRMerge --> ExtractVersion
    ExtractVersion --> BuildPackage
    BuildPackage --> PublishProd
    PublishProd --> DockerRelease
    
    NightlyTests --> Buildkite
    ReleaseTests --> Buildkite
    NightlyPublish --> TestPyPI
    NightlyPublish --> PyPI
    PublishProd --> PyPI
    DockerRelease --> DockerHub
```

Sources: [ .github/workflows/nightly-build.yml:1-10 ](), [ .github/workflows/release-build.yml:3-26 ](), [ .github/workflows/release-publish.yml:1-20 ]()

## Nightly Build Pipeline

The nightly build process runs daily at 00:00 UTC [ .github/workflows/nightly-build.yml:4 ](). It performs incremental testing and publishes nightly releases to PyPI.

### Nightly Build Workflow

```mermaid
graph TD
    Trigger["Nightly Trigger<br/>00:00 UTC Daily"]
    CheckDate["check-date<br/>Verify commits in last 24h"]
    GateTests["gate-tests<br/>Determine test execution"]
    
    subgraph "Build Process"
        NightlyBuild["nightly-build-pypi<br/>Version: 1.0.0.devYYYYMMDD"]
        SetupNode["Setup Node.js 23<br/>Build Dashboard"]
        SetupPython["Setup Python 3.10<br/>Install pypa/build"]
        BuildArtifacts["Build wheel and sdist"]
    end
    
    subgraph "Test Suite"
        SmokeAWS["smoke-tests-aws<br/>--aws"]
        SmokeK8sHeavy["smoke-tests-kubernetes-resource-heavy<br/>--resource-heavy"]
        BackwardCompatNightly["backward-compat-test-nightly"]
    end
    
    Trigger --> CheckDate
    CheckDate --> GateTests
    GateTests --> NightlyBuild
    
    NightlyBuild --> SetupNode
    SetupNode --> SetupPython
    SetupPython --> BuildArtifacts
    
    BuildArtifacts --> SmokeAWS
    BuildArtifacts --> SmokeK8sHeavy
    BuildArtifacts --> BackwardCompatNightly
```

Sources: [ .github/workflows/nightly-build.yml:20-183 ]()

### Key Components

**Date Check Logic**: The `check-date` job prevents unnecessary builds by checking if commits exist in the last 24 hours using `git rev-list --after="24 hours"` [ .github/workflows/nightly-build.yml:32-49 ]().

**Version Generation**: Nightly versions use the format `1.0.0.devYYYYMMDD` and modify the package name to `skypilot-nightly` [ .github/workflows/nightly-build.yml:113-118 ]().

**Dashboard Build**: The dashboard is built using Node.js 23 by running `npm ci` and `npm run build` in `sky/dashboard` [ .github/workflows/nightly-build.yml:86-98 ]().

## Release Build Pipeline

The release build process runs on the 1st of each month [ .github/workflows/release-build.yml:5 ](). It creates comprehensive tested releases with automatic version management.

### Version Management Logic

**PyPI Version Discovery**: The workflow queries PyPI's JSON API to determine the current latest version [ .github/workflows/release-build.yml:56-61 ]().

**Auto-Increment Logic**: For scheduled runs, the minor version is incremented and patch is set to `0rc1` [ .github/workflows/release-build.yml:111-122 ]().

**Version Validation**: The system ensures the release version is greater than the latest PyPI version using a Python script and the `packaging` library [ .github/workflows/release-build.yml:137-164 ]().

Sources: [ .github/workflows/release-build.yml:56-167 ]()

## Buildkite Integration

SkyPilot integrates with Buildkite for resource-intensive smoke tests. The integration includes dynamic pipeline generation via `.buildkite/generate_pipeline.py`.

### Pipeline Generation System

The Buildkite pipeline is dynamically generated based on cloud provider availability and test markers.

```mermaid
graph TD
    Script[".buildkite/generate_pipeline.py"]
    Parse["_parse_args()<br/>Parse --aws, --gcp, etc."]
    Map["CLOUD_QUEUE_MAP<br/>Map cloud to queue"]
    Step["generate_step_dict()<br/>Create YAML step"]

    Script --> Parse
    Parse --> Map
    Map --> Step
    
    subgraph "Queue Logic"
        Generic["QUEUE_GENERIC_CLOUD"]
        Remote["QUEUE_GENERIC_CLOUD_REMOTE_SERVER"]
        K8s["QUEUE_KIND / QUEUE_EKS"]
    end
    
    Step --> Generic
    Step --> Remote
    Step --> K8s
```

Sources: [ .buildkite/generate_pipeline.py:1-153 ]()

**Queue Selection**: The `_get_buildkite_queue()` function assigns tests to specific agent queues [ .buildkite/generate_pipeline.py:82-119 ](). It uses a separate `generic_cloud_remote_server` queue for Docker-based tests to avoid overloading generic VMs [ .buildkite/generate_pipeline.py:53-56 ]().

**Cloud Mapping**: `CLOUD_QUEUE_MAP` defines the default queue for each cloud:
- `aws`, `gcp`, `azure`, `nebius`, `lambda`, `runpod`, `slurm`: `QUEUE_GENERIC_CLOUD` [ .buildkite/generate_pipeline.py:66-73 ]().
- `kubernetes`: `QUEUE_KIND` [ .buildkite/generate_pipeline.py:74 ]().

**Parallel Execution**: The script parses `pytest` files to extract test functions and parameters, allowing for fine-grained parallelization across Buildkite agents [ .buildkite/generate_pipeline.py:22-33 ]().

Sources: [ .buildkite/generate_pipeline.py:42-119 ]()

## Smoke Testing Infrastructure

Smoke tests are the core of SkyPilot's CI. They execute actual cloud operations to verify system integrity.

| Test File | Primary Purpose |
| :--- | :--- |
| `test_basic.py` | Core functionality: launch, exec, logs, status [ tests/smoke_tests/test_basic.py:58-109 ]() |
| `test_cluster_job.py` | Cluster job management and job queues [ tests/smoke_tests/test_cluster_job.py:58-88 ]() |
| `test_managed_job.py` | Managed (spot) jobs lifecycle and recovery [ tests/smoke_tests/test_managed_job.py:58-117 ]() |
| `test_mount_and_storage.py` | File mounts and multi-cloud storage [ tests/smoke_tests/test_mount_and_storage.py:61-74 ]() |
| `test_sky_serve.py` | SkyServe service deployment and load balancing [ tests/smoke_tests/test_sky_serve.py:44-113 ]() |

### Test Parameterization
Tests are parameterized to run across different clouds and configurations. For example, `test_job_queue` is parametrized for multiple clouds and accelerators [ tests/smoke_tests/test_cluster_job.py:57-58 ](). The `conftest.py` file manages global options like `--terminate-on-failure` and cloud-specific markers [ tests/conftest.py:142-185 ]().

Sources: [ tests/smoke_tests/test_basic.py:1-10 ](), [ tests/smoke_tests/test_cluster_job.py:1-20 ](), [ tests/smoke_tests/test_managed_job.py:1-23 ]()

## Notification and Monitoring

The system includes Slack notification for nightly workflow failures [ .github/workflows/nightly-build.yml:237-309 ]().

**Failure Message**: Constructs a markdown message with links to the GitHub Actions run and the specific Buildkite build numbers [ .github/workflows/nightly-build.yml:242-289 ]().

**Slack API**: Uses `slackapi/slack-github-action` to post messages to a configured Slack channel [ .github/workflows/nightly-build.yml:291-309 ]().

Sources: [ .github/workflows/nightly-build.yml:237-309 ]()

---

# Page: LLM Examples and Recipes

# LLM Examples and Recipes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llm/codellama/endpoint.yaml](llm/codellama/endpoint.yaml)
- [llm/mixtral/README.md](llm/mixtral/README.md)
- [llm/mixtral/serve.yaml](llm/mixtral/serve.yaml)
- [llm/vllm/README.md](llm/vllm/README.md)
- [llm/vllm/serve-openai-api-docker.yaml](llm/vllm/serve-openai-api-docker.yaml)
- [llm/vllm/serve-openai-api.yaml](llm/vllm/serve-openai-api.yaml)
- [llm/vllm/serve.yaml](llm/vllm/serve.yaml)
- [llm/vllm/service.yaml](llm/vllm/service.yaml)
- [sky/dashboard/src/components/recipe-hub.jsx](sky/dashboard/src/components/recipe-hub.jsx)
- [sky/dashboard/src/components/shared/FilterSystem.jsx](sky/dashboard/src/components/shared/FilterSystem.jsx)
- [sky/dashboard/src/data/constants/recipeTypes.js](sky/dashboard/src/data/constants/recipeTypes.js)
- [sky/recipes/core.py](sky/recipes/core.py)
- [sky/recipes/db.py](sky/recipes/db.py)
- [sky/recipes/examples/basic_managed_job.yaml](sky/recipes/examples/basic_managed_job.yaml)
- [sky/recipes/examples/basic_volume.yaml](sky/recipes/examples/basic_volume.yaml)
- [sky/recipes/utils.py](sky/recipes/utils.py)
- [sky/utils/plugin_extensions/__init__.py](sky/utils/plugin_extensions/__init__.py)
- [sky/utils/plugin_extensions/node_info_source.py](sky/utils/plugin_extensions/node_info_source.py)
- [sky/utils/plugin_extensions/pod_info_source.py](sky/utils/plugin_extensions/pod_info_source.py)
- [sky/utils/plugin_extensions/recipe_validator.py](sky/utils/plugin_extensions/recipe_validator.py)

</details>



SkyPilot provides a comprehensive library of ready-to-use configurations for Large Language Model (LLM) workloads, located in the `llm/` directory of the repository. These examples cover the full lifecycle of LLMs, from distributed training and fine-tuning to high-performance serving using modern inference frameworks. Additionally, the **Recipe Hub** provides a structured system for discovering, validating, and deploying these configurations as reusable templates.

### Architecture Overview

The LLM ecosystem in SkyPilot bridges high-level model requirements with low-level cloud infrastructure.

```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        UI["'I want to serve Llama-3 with vLLM'"]
        RH_UI["'Browse Recipe Hub for Mixtral'"]
    end

    subgraph "Code Entity Space (SkyPilot LLM & Recipes)"
        YAML["llm/vllm/serve-openai-api.yaml"]
        CORE["sky/recipes/core.py"]
        DB["Recipe (sky/recipes/db.py)"]
        VAL["RecipeValidator (sky/utils/plugin_extensions/recipe_validator.py)"]
        DASH["recipe-hub.jsx (sky/dashboard/src/components/recipe-hub.jsx)"]
    end

    subgraph "Execution Space (Cloud Infrastructure)"
        SKY_LAUNCH["sky launch"]
        SKY_SERVE["sky serve up"]
        RESOURCES["Resources (accelerators, ports, etc.)"]
    end

    UI --> YAML
    RH_UI --> DASH
    DASH --> DB
    YAML --> SKY_LAUNCH
    YAML --> SKY_SERVE
    DB --> CORE
    CORE --> VAL
    SKY_LAUNCH --> RESOURCES
```
**Sources:** [sky/recipes/core.py:1-20](), [sky/dashboard/src/components/recipe-hub.jsx:61-76](), [llm/vllm/serve-openai-api.yaml:1-10](), [sky/recipes/db.py:167-175]()

---

### LLM Serving and Training Examples

The `llm/` directory contains subdirectories for major frameworks and models. Each example is designed to be cloud-agnostic, using SkyPilot's resource optimizer to find the cheapest available GPUs (e.g., A100, H100, L4) across different providers [llm/mixtral/README.md:18-46]().

#### Supported Frameworks
*   **vLLM:** High-throughput serving using PagedAttention. Includes OpenAI-compatible API server configurations [llm/vllm/serve-openai-api.yaml:24-30]() and Docker-based deployment options [llm/vllm/README.md:36-36]().
*   **SGLang:** Structured Generation Language for fast LLM inference. (Note: Detailed SGLang configurations are found in the `llm/sglang/` directory).
*   **Mixtral (Mistral AI):** Configurations for serving the Mixtral 8x7B sparse mixture of experts model [llm/mixtral/README.md:6-10]().
*   **Llama Family:** Comprehensive support for Llama-2 and Code Llama, including multi-replica serving [llm/codellama/endpoint.yaml:1-15]().

#### Workload Types
1.  **Serving:** Real-time inference with single instances via `sky launch` [llm/vllm/README.md:28-31]() or managed replicas via `sky serve` [llm/vllm/service.yaml:3-7](). Examples include serving with OpenAI-compatible APIs [llm/vllm/serve-openai-api.yaml:27-29]().
2.  **Training/Fine-tuning:** Distributed training using SkyPilot's multi-node orchestration. Configurations typically include environment setup using `conda` [llm/mixtral/serve.yaml:24-29]() and resource requests for high-end accelerators [llm/mixtral/serve.yaml:19-21]().

For details, see [LLM Serving and Training Examples](#10.1).

**Sources:** [llm/vllm/README.md:10-15](), [llm/mixtral/README.md:6-8](), [llm/vllm/serve-openai-api.yaml:1-30](), [llm/codellama/endpoint.yaml:1-15]()

---

### Recipe Hub

The **Recipe Hub** is a centralized system for managing SkyPilot "recipes"—reusable task templates that encapsulate environment setup, resource requirements, and execution logic.

#### Key Components
*   **Recipe Database:** Managed via `sky/recipes/db.py`, it uses a SQLAlchemy-backed database (`RECIPES_TABLE`) to store metadata about available recipes, including content, ownership, and pinning status [sky/recipes/db.py:30-53](). It populates with `DEFAULT_TEMPLATES` for clusters, jobs, and volumes [sky/recipes/db.py:61-82]().
*   **Validation Framework:** The `RecipeValidator` class provides extension points for programmatic verification of YAML configurations before execution [sky/utils/plugin_extensions/recipe_validator.py:1-15]().
*   **Dashboard Integration:** A React-based interface (`recipe-hub.jsx`) provides a visual gallery for users to browse, pin, and launch recipes directly from the SkyPilot UI [sky/dashboard/src/components/recipe-hub.jsx:114-145](). It supports advanced filtering by property (Name, Type, Owner) using `RECIPE_PROPERTY_OPTIONS` [sky/dashboard/src/components/recipe-hub.jsx:79-84]().

```mermaid
sequenceDiagram
    participant User
    participant Dashboard as recipe-hub.jsx
    participant Plugin as PluginProvider.jsx
    participant DB as sky/recipes/db.py

    User->>Dashboard: Browse Recipes
    Dashboard->>Plugin: usePluginRecipeTypes()
    Plugin->>Dashboard: Return [cluster, job, pool, volume]
    Dashboard->>DB: getRecipes()
    DB-->>Dashboard: List of Recipe objects
    User->>Dashboard: Click "Launch"
    Dashboard->>User: Show sky launch/serve command
```
**Sources:** [sky/dashboard/src/components/recipe-hub.jsx:61-77](), [sky/recipes/db.py:121-155](), [sky/utils/plugin_extensions/__init__.py:11-19](), [sky/dashboard/src/data/constants/recipeTypes.js:68-73]()

For details, see [Recipe Hub](#10.2).

**Sources:** [sky/dashboard/src/components/recipe-hub.jsx:1-25](), [sky/recipes/db.py:1-20](), [sky/utils/plugin_extensions/recipe_validator.py:1-10]()

---

# Page: LLM Serving and Training Examples

# LLM Serving and Training Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/examples/models/gpt-oss.md](docs/source/examples/models/gpt-oss.md)
- [docs/source/examples/models/index.rst](docs/source/examples/models/index.rst)
- [docs/source/examples/models/llama-4.md](docs/source/examples/models/llama-4.md)
- [examples/serve/gorilla/gorilla.yaml](examples/serve/gorilla/gorilla.yaml)
- [examples/serve/llama2/llama2.yaml](examples/serve/llama2/llama2.yaml)
- [examples/serve/vicuna-v1.5.yaml](examples/serve/vicuna-v1.5.yaml)
- [examples/serve/vllm.yaml](examples/serve/vllm.yaml)
- [examples/tensorflow_distributed/tf_distributed.yaml](examples/tensorflow_distributed/tf_distributed.yaml)
- [examples/tensorflow_distributed/train.py](examples/tensorflow_distributed/train.py)
- [llm/codellama/complete.py](llm/codellama/complete.py)
- [llm/codellama/endpoint.yaml](llm/codellama/endpoint.yaml)
- [llm/codellama/gui.yaml](llm/codellama/gui.yaml)
- [llm/codellama/tabby.yaml](llm/codellama/tabby.yaml)
- [llm/dbrx/README.md](llm/dbrx/README.md)
- [llm/dbrx/dbrx.yaml](llm/dbrx/dbrx.yaml)
- [llm/falcon/README.md](llm/falcon/README.md)
- [llm/falcon/falcon.yaml](llm/falcon/falcon.yaml)
- [llm/falcon/train.py](llm/falcon/train.py)
- [llm/gpt-oss/README.md](llm/gpt-oss/README.md)
- [llm/gpt-oss/gpt-oss-vllm.sky.yaml](llm/gpt-oss/gpt-oss-vllm.sky.yaml)
- [llm/kimi-k2-thinking/README.md](llm/kimi-k2-thinking/README.md)
- [llm/kimi-k2-thinking/kimi-k2-thinking-high-throughput.sky.yaml](llm/kimi-k2-thinking/kimi-k2-thinking-high-throughput.sky.yaml)
- [llm/kimi-k2-thinking/kimi-k2-thinking.sky.yaml](llm/kimi-k2-thinking/kimi-k2-thinking.sky.yaml)
- [llm/kimi-k2/README.md](llm/kimi-k2/README.md)
- [llm/kimi-k2/kimi-k2.sky.yaml](llm/kimi-k2/kimi-k2.sky.yaml)
- [llm/llama-2/README.md](llm/llama-2/README.md)
- [llm/llama-2/chatbot-hf.yaml](llm/llama-2/chatbot-hf.yaml)
- [llm/llama-2/chatbot-meta.yaml](llm/llama-2/chatbot-meta.yaml)
- [llm/llama-3/README.md](llm/llama-3/README.md)
- [llm/llama-3/gui.yaml](llm/llama-3/gui.yaml)
- [llm/llama-3/llama3.yaml](llm/llama-3/llama3.yaml)
- [llm/llama-3_2/README.md](llm/llama-3_2/README.md)
- [llm/llama-3_2/llama3_2-vision-11b.yaml](llm/llama-3_2/llama3_2-vision-11b.yaml)
- [llm/llama-3_2/llama3_2.yaml](llm/llama-3_2/llama3_2.yaml)
- [llm/llama-4/README.md](llm/llama-4/README.md)
- [llm/llama-4/llama4.yaml](llm/llama-4/llama4.yaml)
- [llm/lorax/README.md](llm/lorax/README.md)
- [llm/lorax/lorax.yaml](llm/lorax/lorax.yaml)
- [llm/mixtral/README.md](llm/mixtral/README.md)
- [llm/mixtral/serve.yaml](llm/mixtral/serve.yaml)
- [llm/qwen/gui.yaml](llm/qwen/gui.yaml)
- [llm/sglang/README.md](llm/sglang/README.md)
- [llm/sglang/llama2.yaml](llm/sglang/llama2.yaml)
- [llm/sglang/llava.yaml](llm/sglang/llava.yaml)
- [llm/vicuna-llama-2/README.md](llm/vicuna-llama-2/README.md)
- [llm/vicuna-llama-2/train.yaml](llm/vicuna-llama-2/train.yaml)
- [llm/vicuna/README.md](llm/vicuna/README.md)
- [llm/vicuna/scripts/sync_local_checkpoint.sh](llm/vicuna/scripts/sync_local_checkpoint.sh)
- [llm/vicuna/serve-openai-api-endpoint.yaml](llm/vicuna/serve-openai-api-endpoint.yaml)
- [llm/vicuna/serve.yaml](llm/vicuna/serve.yaml)
- [llm/vicuna/train.yaml](llm/vicuna/train.yaml)
- [llm/vllm/README.md](llm/vllm/README.md)
- [llm/vllm/serve-openai-api-docker.yaml](llm/vllm/serve-openai-api-docker.yaml)
- [llm/vllm/serve-openai-api.yaml](llm/vllm/serve-openai-api.yaml)
- [llm/vllm/serve.yaml](llm/vllm/serve.yaml)
- [llm/vllm/service.yaml](llm/vllm/service.yaml)

</details>



SkyPilot provides a comprehensive collection of production-ready YAML configurations for Large Language Model (LLM) workloads. These examples are located in the `llm/` and `examples/` directories, covering the entire lifecycle from distributed training and fine-tuning to high-throughput serving using modern inference engines like vLLM and SGLang.

## 1. LLM Serving Architectures

SkyPilot supports multiple serving patterns, ranging from single-instance Gradio demos to multi-replica, auto-scaling production endpoints via **SkyServe**.

### Single Instance vs. Managed Service
The serving examples typically follow a transition from a standard `sky launch` task to a `sky serve` configuration. 

| Feature | Single Instance (`sky launch`) | Managed Service (`sky serve`) |
| :--- | :--- | :--- |
| **Command** | `sky launch -c cluster serve.yaml` | `sky serve up -n service service.yaml` |
| **Scaling** | Manual | Automatic via `replicas` or `replica_policy` |
| **Health** | Manual monitoring | `readiness_probe` with auto-restart |
| **Endpoint** | Direct Cluster IP | Unified Load Balancer Endpoint |

### Model Serving Flow: Natural Language to Code Entities
The following diagram illustrates how a user's intent to serve a model maps to SkyPilot code entities and execution steps.

**Serving Execution Pipeline**
```mermaid
graph TD
    User["User Intent: Serve Mixtral"] --> YAML["Task YAML (llm/mixtral/serve.yaml)"]
    YAML --> Resources["Resources (accelerators: A100:4, etc.)"]
    YAML --> Setup["Setup Phase (conda/pip/vLLM)"]
    YAML --> Run["Run Phase (vllm.entrypoints.openai.api_server)"]
    
    subgraph "SkyPilot Core Entities"
        YAML -- "sky.Task" --> TaskObj["Task Object"]
        TaskObj -- "sky.backends.CloudVmRayBackend" --> Provision["Resource Provisioning"]
        Provision -- "sky.skylet.job_lib" --> JobExec["Job Execution"]
    end
    
    subgraph "SkyServe Entities"
        YAML -- "service" --> ServiceSpec["ServiceSpec"]
        ServiceSpec -- "SkyServeController" --> Replicas["Replica Management"]
    end
```
Sources: [llm/mixtral/README.md:12-23](), [llm/vllm/README.md:113-131]()

## 2. Inference Engines

SkyPilot examples integrate several high-performance inference frameworks:

### vLLM (PagedAttention)
vLLM is the primary engine used for Llama-2, Llama-3, and Mixtral examples due to its high throughput.
*   **Implementation**: Uses the `vllm.entrypoints.openai.api_server` to provide an OpenAI-compatible API [llm/vllm/serve-openai-api.yaml:27-29]().
*   **Distributed Inference**: Uses `--tensor-parallel-size $SKYPILOT_NUM_GPUS_PER_NODE` to shard models across multiple GPUs on a single node [llm/vllm/serve.yaml:25-28]().
*   **Docker Support**: Examples like `serve-openai-api-docker.yaml` allow for faster setup by bypassing manual dependency installation [llm/vllm/README.md:36]().

### SGLang
SGLang provides a structured generation language for LLMs with optimized throughput.
*   **Vision-Language Models**: Supports models like LLaVA, allowing for both text and image inputs [llm/sglang/README.md:23-90]().
*   **Managed Serving**: Integrates with SkyServe using a `readiness_probe` at `/health` [llm/sglang/llava.yaml:29]().

### FastChat
Used for interactive Gradio-based chatbots and multi-component serving.
*   **Architecture**: Launches a `controller`, a `model_worker`, and a `gradio_web_server` within the same task [llm/llama-2/chatbot-hf.yaml:27-41]().
*   **Model Loading**: Dynamically handles model sizes via environment variables like `MODEL_SIZE` [llm/vicuna/serve.yaml:36-38]().

## 3. LLM Training and Fine-Tuning

Training examples focus on distributed execution across multiple nodes and the use of spot instances to minimize costs.

### Distributed Training (Multi-Node)
SkyPilot simplifies multi-node setups by automatically configuring network environment variables like `SKYPILOT_NODE_IPS` and `SKYPILOT_NODE_RANK`.
*   **Vicuna Fine-tuning**: Uses `torchrun` with `--nnodes=$NUM_NODES` and `--master_addr=$HOST_ADDR` derived from SkyPilot environment variables [llm/vicuna/train.yaml:82-87]().
*   **Automatic Checkpointing**: Implements manual periodic syncing to cloud buckets (e.g., using `gsutil rsync`) to avoid training degradation while ensuring persistence [llm/vicuna/train.yaml:65-75]().

**Distributed Training Data Flow**
```mermaid
graph TD
    subgraph "Node 0 (Master)"
        M_Proc["torchrun (Master)"]
        M_GPU["A100-80GB:8"]
    end
    
    subgraph "Node N (Worker)"
        W_Proc["torchrun (Worker)"]
        W_GPU["A100-80GB:8"]
    end
    
    subgraph "Storage"
        Bucket["Cloud Bucket (MOUNT)"]
        Local_Sync["scripts/sync_local_checkpoint.sh"]
    end

    M_Proc -- "MASTER_ADDR" --> W_Proc
    M_Proc -- "Save Checkpoint" --> Local_Sync
    Local_Sync -- "gsutil rsync" --> Bucket
    Bucket -- "File Mount" --> M_Proc
```
Sources: [llm/vicuna/train.yaml:16-20](), [llm/vicuna/train.yaml:62-87](), [llm/vicuna/train.yaml:75-76]()

## 4. Adapting Examples for Different Clouds

SkyPilot's resource abstraction allows the same LLM YAML to run on AWS, GCP, Azure, or Kubernetes with minimal changes.

### Resource Overrides and Failover
Users can override the `resources` section defined in the YAML at runtime:
*   **Change GPU Type**: `sky launch serve.yaml --gpus H100:1` [llm/vllm/README.md:34]().
*   **Multi-Cloud Failover**: The Mixtral example defines a dictionary of candidate accelerators, allowing the SkyPilot optimizer to select the cheapest available option across clouds [llm/mixtral/README.md:20-46]().
*   **Spot Instances**: Training examples like Vicuna use `use_spot: true` to leverage significantly cheaper preemptible resources [llm/vicuna/train.yaml:11]().

### Secrets Management
Sensitive information like `HF_TOKEN` (for accessing Llama-3 weights) or `WANDB_API_KEY` is handled via the `secrets` section. This prevents tokens from being hardcoded in the YAML [llm/vllm/serve-openai-api.yaml:3-4](), [llm/vicuna/train.yaml:6]().

## 5. Summary of Key Examples

| Category | Model / Framework | Key YAML / Path |
| :--- | :--- | :--- |
| **Serving** | Llama-3 (vLLM) | `llm/llama-3/llama3.yaml` |
| **Serving** | Mixtral 8x7B | `llm/mixtral/serve.yaml` |
| **Serving** | LLaVA (SGLang) | `llm/sglang/llava.yaml` |
| **Serving** | Llama-3.2 (Vision) | `llm/llama-3_2/llama3_2-vision-11b.yaml` |
| **Fine-tuning** | Vicuna (Llama-1/2) | `llm/vicuna/train.yaml` |
| **Fine-tuning** | Llama-2 (FAIR) | `llm/llama-2/chatbot-meta.yaml` |

Sources: [llm/vllm/README.md:24-36](), [llm/mixtral/README.md:8-23](), [llm/llama-3/README.md:117-122](), [llm/vicuna/README.md:50-67]()

---

# Page: Recipe Hub

# Recipe Hub

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sky/dashboard/src/components/config.js](sky/dashboard/src/components/config.js)
- [sky/dashboard/src/components/recipe-detail.jsx](sky/dashboard/src/components/recipe-detail.jsx)
- [sky/dashboard/src/components/recipe-hub.jsx](sky/dashboard/src/components/recipe-hub.jsx)
- [sky/dashboard/src/components/shared/FilterSystem.jsx](sky/dashboard/src/components/shared/FilterSystem.jsx)
- [sky/dashboard/src/components/ui/yaml-code-block.jsx](sky/dashboard/src/components/ui/yaml-code-block.jsx)
- [sky/dashboard/src/components/ui/yaml-editor.jsx](sky/dashboard/src/components/ui/yaml-editor.jsx)
- [sky/dashboard/src/components/workspace-editor.jsx](sky/dashboard/src/components/workspace-editor.jsx)
- [sky/dashboard/src/data/constants/recipeTypes.js](sky/dashboard/src/data/constants/recipeTypes.js)
- [sky/dashboard/src/pages/jobs/pools/[pool].js](sky/dashboard/src/pages/jobs/pools/[pool].js)
- [sky/dashboard/src/pages/volumes/[volume].js](sky/dashboard/src/pages/volumes/[volume].js)
- [sky/dashboard/tailwind.config.js](sky/dashboard/tailwind.config.js)
- [sky/recipes/core.py](sky/recipes/core.py)
- [sky/recipes/db.py](sky/recipes/db.py)
- [sky/recipes/examples/basic_managed_job.yaml](sky/recipes/examples/basic_managed_job.yaml)
- [sky/recipes/examples/basic_volume.yaml](sky/recipes/examples/basic_volume.yaml)
- [sky/recipes/utils.py](sky/recipes/utils.py)
- [sky/utils/plugin_extensions/__init__.py](sky/utils/plugin_extensions/__init__.py)
- [sky/utils/plugin_extensions/node_info_source.py](sky/utils/plugin_extensions/node_info_source.py)
- [sky/utils/plugin_extensions/pod_info_source.py](sky/utils/plugin_extensions/pod_info_source.py)
- [sky/utils/plugin_extensions/recipe_validator.py](sky/utils/plugin_extensions/recipe_validator.py)

</details>



The Recipe Hub is a centralized system within SkyPilot for sharing, discovering, and managing reusable task templates. It allows users to store YAML configurations for clusters, managed jobs, job pools, and volumes in a persistent database, which can then be launched via the CLI or managed through the Web Dashboard.

## System Architecture

The Recipe Hub consists of a SQLAlchemy-backed persistence layer, a validation engine that ensures recipes are portable (e.g., no local paths), and a frontend integration that allows for pinning and discovering templates.

### Data Flow and Components

The following diagram illustrates how a recipe is created, validated, and eventually used by the SkyPilot execution engine.

**Recipe Lifecycle and Validation Flow**
```mermaid
graph TD
    subgraph "User Interface"
        A["sky.dashboard.src.components.recipe_hub.jsx"] -- "POST /api/recipes" --> B["sky.server.server.create_recipe"]
    end

    subgraph "SkyPilot API Server"
        B --> C["sky.recipes.core.create_recipe"]
        C --> D["sky.recipes.core._validate_skypilot_yaml"]
        
        subgraph "Validation Logic"
            D --> E["sky.recipes.core._validate_no_local_paths"]
            D --> F["sky.utils.plugin_extensions.RecipeValidator.validate"]
            D --> G["sky.task.Task.from_yaml_str"]
        end
        
        D -- "Success" --> H["sky.recipes.db.Recipe.save"]
    end

    subgraph "Storage"
        H --> I[("RECIPES_TABLE (SQLite/Postgres)")]
    end

    subgraph "Execution"
        J["sky.cli.launch recipes:name"] -- "Fetch" --> K["sky.recipes.core.get_recipe_content"]
        K -- "Read" --> I
        K -- "Task YAML" --> L["sky.backend.CloudVmRayBackend"]
    end
```
Sources: [sky/recipes/db.py:30-53](), [sky/recipes/core.py:58-112](), [sky/recipes/core.py:114-132](), [sky/dashboard/src/components/recipe-hub.jsx:61-66]()

## Database Schema

Recipes are stored in the `recipes` table, managed by `sky.recipes.db._db_manager` [sky/recipes/db.py:158-160](). The system uses `name` as the primary key and unique identifier [sky/recipes/db.py:37]().

| Column | Type | Description |
| :--- | :--- | :--- |
| `name` | Text (PK) | Unique identifier (letters, numbers, dashes only) [sky/recipes/db.py:37](). |
| `description` | Text | Optional metadata describing the recipe [sky/recipes/db.py:38](). |
| `content` | Text | The raw YAML configuration [sky/recipes/db.py:39](). |
| `recipe_type` | Text | One of: `cluster`, `job`, `pool`, `volume` [sky/recipes/db.py:40](). |
| `pinned` | Integer | Boolean flag (0/1) for global discovery [sky/recipes/db.py:41](). |
| `user_id` | Text | Owner of the recipe for scoping [sky/recipes/db.py:42](). |
| `is_editable`| Integer | Prevents modification of system templates [sky/recipes/db.py:48](). |

### Default Templates
Upon initialization, the system populates the database with default templates located in `sky/recipes/examples/` via `_insert_default_templates` [sky/recipes/db.py:121-156](). These include:
- `basic-cluster`: A simple cluster with GPU resources [sky/recipes/db.py:62-66]().
- `basic-managed-job`: A simple job with recovery [sky/recipes/db.py:67-71]().
- `basic-pool`: A pool for concurrent jobs [sky/recipes/db.py:72-76]().
- `basic-volume`: A starting point for a k8s volume [sky/recipes/db.py:77-81]().

Sources: [sky/recipes/db.py:34-53](), [sky/recipes/db.py:61-82](), [sky/recipes/db.py:121-155]()

## Validation Logic

To ensure recipes are "reusable" and "portable," the `sky.recipes.core` module enforces strict validation before a recipe is saved.

### Portability Checks
The function `_validate_no_local_paths` ensures that a recipe does not contain environment-specific paths that would fail on another user's machine:
1. **Workdir**: Must be a Git URL (dictionary with `url` and `ref`), not a local string path [sky/recipes/core.py:36-42]().
2. **File Mounts**: Sources must be cloud storage URLs (e.g., `s3://`, `gs://`) rather than local file paths [sky/recipes/core.py:45-55]().

### Schema Validation
Validation varies by `RecipeType` in `_validate_skypilot_yaml`:
- **Volume**: Validated against `sky.utils.schemas.get_volume_schema()` [sky/recipes/core.py:89-92]().
- **Pool**: Must contain a `pool` section [sky/recipes/core.py:94-99]().
- **Cluster/Job**: Validated by attempting to instantiate a `sky.task.Task` from the YAML string [sky/recipes/core.py:103]().

Sources: [sky/recipes/core.py:23-56](), [sky/recipes/core.py:58-112]()

## Dashboard Integration

The Web Dashboard provides a "Recipe Hub" view for discovering and managing templates. It utilizes `YamlEditor` for content modification and `YamlCodeBlock` for read-only viewing.

### Component Structure
- **RecipeHub**: The main entry point (`sky/dashboard/src/components/recipe-hub.jsx`) which lists pinned and personal recipes [sky/dashboard/src/components/recipe-hub.jsx:243]().
- **RecipeCard**: Displays metadata including the author, type-specific icon, and last updated timestamp [sky/dashboard/src/components/recipe-hub.jsx:114-206]().
- **RecipeDetail**: Provides a `YamlEditor` for editing content [sky/dashboard/src/components/recipe-detail.jsx:137-145]() and handles deletion via `DeleteModal` [sky/dashboard/src/components/recipe-detail.jsx:185-240]().
- **YamlEditor**: A CodeMirror-based component for editing YAML with syntax highlighting [sky/dashboard/src/components/ui/yaml-editor.jsx:57-107]().

### Launch Command Generation
The dashboard generates the appropriate CLI command based on the `recipe_type` using `getLaunchCommand` [sky/dashboard/src/data/constants/recipeTypes.js:52-53]():
- `cluster` → `sky launch recipes:<name>`
- `job` → `sky jobs launch recipes:<name>`
- `volume` → `sky volumes apply recipes:<name>`

Sources: [sky/dashboard/src/components/recipe-hub.jsx:1-111](), [sky/dashboard/src/components/recipe-detail.jsx:1-240](), [sky/dashboard/src/components/ui/yaml-editor.jsx:57-107]()

## Extensibility and Plugins

The Recipe Hub is extensible via the SkyPilot Plugin system. Third-party plugins can register custom recipe types and validators.

**Plugin Extension Space**
```mermaid
graph LR
    subgraph "sky.server.plugins"
        A["BasePlugin"] -- "defines" --> B["js_extension_path"]
        A -- "defines" --> C["install(ctx)"]
    end

    subgraph "sky.utils.plugin_extensions"
        D["RecipeValidator"] -- "registered by" --> C
        E["NodeInfoSource"]
        I["PodInfoSource"]
    end

    subgraph "sky.dashboard.src.plugins.PluginProvider"
        F["REGISTER_RECIPE_TYPE"] -- "updates" --> G["state.recipeTypes"]
    end

    B -- "loads JS into" --> F
    D -- "called by" --> H["sky.recipes.core._validate_skypilot_yaml"]
```
Sources: [sky/utils/plugin_extensions/__init__.py:1-20](), [sky/dashboard/src/components/recipe-hub.jsx:75-77]()

### Recipe Validators
Plugins can register a `RecipeValidator` to handle domain-specific YAML validation. When `RecipeValidator.has_validator(type_str)` returns true, the standard SkyPilot validation is bypassed in favor of the plugin's implementation [sky/recipes/core.py:80-82]().

### Dashboard Plugins
Plugins can add new recipe types to the dashboard. The `RecipeHub` component consumes these via `usePluginRecipeTypes()` [sky/dashboard/src/components/recipe-hub.jsx:116](). These plugin types are merged with `BUILTIN_RECIPE_TYPES` to provide a unified discovery interface [sky/dashboard/src/components/recipe-hub.jsx:70-73]().

Sources: [sky/utils/plugin_extensions/recipe_validator.py:1-15](), [sky/dashboard/src/components/recipe-hub.jsx:116-118](), [sky/recipes/core.py:80-82]()

---

# Page: Observability and Metrics

# Observability and Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [charts/skypilot/DCGM_MONITORING.md](charts/skypilot/DCGM_MONITORING.md)
- [charts/skypilot/manifests/api-server-overview.json](charts/skypilot/manifests/api-server-overview.json)
- [charts/skypilot/manifests/autoscaling-dashboard.json](charts/skypilot/manifests/autoscaling-dashboard.json)
- [charts/skypilot/manifests/vllm-serving-dashboard.json](charts/skypilot/manifests/vllm-serving-dashboard.json)
- [charts/skypilot/templates/autoscaling-dashboard-grafana-configmap.yaml](charts/skypilot/templates/autoscaling-dashboard-grafana-configmap.yaml)
- [charts/skypilot/templates/vllm-serving-dashboard-grafana-configmap.yaml](charts/skypilot/templates/vllm-serving-dashboard-grafana-configmap.yaml)
- [charts/skypilot/tests/metrics_test.yaml](charts/skypilot/tests/metrics_test.yaml)
- [docs/source/cloud-setup/external-logging.rst](docs/source/cloud-setup/external-logging.rst)
- [docs/source/reference/api-server/examples/api-server-metrics-setup.rst](docs/source/reference/api-server/examples/api-server-metrics-setup.rst)
- [sky/logs/__init__.py](sky/logs/__init__.py)
- [sky/logs/agent.py](sky/logs/agent.py)
- [sky/logs/aws.py](sky/logs/aws.py)
- [sky/logs/gcp.py](sky/logs/gcp.py)
- [sky/metrics/utils.py](sky/metrics/utils.py)
- [sky/server/metrics.py](sky/server/metrics.py)
- [sky/server/uvicorn.py](sky/server/uvicorn.py)
- [sky/server/websocket_utils.py](sky/server/websocket_utils.py)
- [sky/sky_logging.py](sky/sky_logging.py)
- [sky/templates/websocket_proxy.py](sky/templates/websocket_proxy.py)
- [sky/utils/env_options.py](sky/utils/env_options.py)
- [sky/utils/yaml_utils.py](sky/utils/yaml_utils.py)
- [tests/smoke_tests/test_aws_logs.py](tests/smoke_tests/test_aws_logs.py)
- [tests/smoke_tests/test_logs.py](tests/smoke_tests/test_logs.py)
- [tests/unit_tests/test_metrics_federation.py](tests/unit_tests/test_metrics_federation.py)
- [tests/unit_tests/test_sky/jobs/test_managed_jobs_metrics.py](tests/unit_tests/test_sky/jobs/test_managed_jobs_metrics.py)
- [tests/unit_tests/test_sky/logs/__init__.py](tests/unit_tests/test_sky/logs/__init__.py)
- [tests/unit_tests/test_sky/logs/test_aws.py](tests/unit_tests/test_sky/logs/test_aws.py)
- [tests/unit_tests/test_sky/metrics/test_metrics_util.py](tests/unit_tests/test_sky/metrics/test_metrics_util.py)
- [tests/unit_tests/test_sky/server/test_metrics.py](tests/unit_tests/test_sky/server/test_metrics.py)

</details>



SkyPilot provides a comprehensive observability stack designed to monitor the health of the API server, track resource costs, and centralize logs from distributed clusters. This system integrates with industry-standard tools like Prometheus, Grafana, and Fluent Bit to provide real-time insights into multi-cloud AI workloads.

## System Overview

The observability architecture spans from the central API server to individual worker nodes in the cloud. It is categorized into two primary domains: **Metrics** (numerical data for monitoring and alerting) and **Logging** (textual data for debugging and auditing).

### Code Entity Mapping
The following diagram illustrates how observability concepts map to specific classes and modules within the SkyPilot codebase.

**Observability Component Map**
```mermaid
graph TD
    subgraph "API_Server_Process"
        A["FastAPI_App"] --> B["PrometheusMiddleware"]
        B --> C["metrics_utils"]
        D["BurnRateCollector"] -- "polls" --> E["global_user_state"]
        F["ManagedJobsCollector"] -- "polls" --> G["managed_job_state"]
        H["multiproc_reaper_daemon"] -- "cleans" --> I["PROMETHEUS_MULTIPROC_DIR"]
    end

    subgraph "Worker_Node_Space"
        J["LoggingAgent"] --> K["FluentbitAgent"]
        K --> L["CloudwatchLoggingAgent"]
        K --> M["GCPLoggingAgent"]
        N["skylet"] -- "writes" --> O["SKY_LOGS_DIRECTORY"]
    end

    C["sky.metrics.utils"] -- "defines" --> P["SKY_APISERVER_REQUESTS_TOTAL"]
    D["sky.server.metrics"] -- "implements" --> Q["BurnRateCollector"]
    L["sky.logs.aws"] -- "implements" --> R["CloudwatchLoggingAgent"]
```
**Sources:** [sky/server/metrics.py:30-143](), [sky/metrics/utils.py:42-182](), [sky/logs/agent.py:12-31](), [sky/logs/aws.py:45-62](), [sky/server/metrics.py:120-152]()

---

## Metrics and Monitoring

SkyPilot exposes a variety of Prometheus metrics through the API server to monitor operational performance and financial spend.

### Core Metrics
*   **API Server Performance:** Tracks request counts, durations, and status codes using `PrometheusMiddleware` [sky/server/metrics.py:431-470](). It specifically monitors `SKY_APISERVER_REQUESTS_TOTAL` and `SKY_APISERVER_REQUEST_DURATION_SECONDS` [sky/metrics/utils.py:63-84]().
*   **Burn Rate:** The `BurnRateCollector` calculates the total estimated hourly spend (USD/hr) across all active clusters by querying the `global_user_state` [sky/server/metrics.py:178-185]().
*   **Managed Jobs:** Tracks the count of managed jobs categorized by their current status, including `SKY_MANAGED_JOBS_CONTROLLER_RUNNING_COUNT` [sky/metrics/utils.py:189-194]().
*   **Resource Usage:** Monitors process-level metrics like `SKY_APISERVER_PROCESS_CPU_TOTAL` and `SKY_APISERVER_PROCESS_PEAK_RSS` for API server workers [sky/metrics/utils.py:128-139]().
*   **Multiproc Management:** In multi-worker deployments (e.g., uvicorn), the `multiproc_reaper_daemon` ensures that stale metrics files from dead PIDs are removed to prevent data pinning [sky/server/metrics.py:123-176]().

### Kubernetes and GPU Monitoring
SkyPilot supports aggregating GPU metrics from multiple Kubernetes clusters. The `/gpu-metrics` endpoint dynamically discovers all Kubernetes contexts and scrapes metrics via temporary port-forwards to internal services [sky/server/metrics.py:284-315]().

### Visualization
Pre-configured Grafana dashboards are provided in the Helm chart:
*   **API Server Overview:** Panels for server status, worker counts, and request latency [charts/skypilot/manifests/api-server-overview.json:113-209]().
*   **Specialized Dashboards:** Includes `vllm-serving-dashboard.json` and `autoscaling-dashboard.json` for specific workload types [charts/skypilot/manifests/vllm-serving-dashboard.json:1-100](), [charts/skypilot/manifests/autoscaling-dashboard.json:1-100]().

For detailed configuration of Prometheus endpoints and GPU exporters, see [Metrics and Monitoring](#11.1).

**Sources:** [sky/server/metrics.py:1-225](), [sky/metrics/utils.py:47-182](), [charts/skypilot/manifests/api-server-overview.json:1-209](), [sky/server/uvicorn.py:60-87]()

---

## External Logging

SkyPilot features a centralized logging system that ships logs from remote cluster nodes to persistent cloud storage backends. This ensures that logs are preserved even after a cluster is terminated or preempted.

### Architecture
The logging system uses a `LoggingAgent` abstraction. When a cluster is provisioned, SkyPilot generates a setup command that installs and configures a logging daemon (typically Fluent Bit) on every node [sky/logs/agent.py:12-76]().

**Logging Flow**
```mermaid
sequenceDiagram
    participant C as Cluster Node
    participant FB as FluentbitAgent
    participant S as Cloud Store (CloudWatch/GCP)
    
    C->>C: Task writes to SKY_LOGS_DIRECTORY
    FB->>C: Tail *.log files (refresh_interval: 1s)
    FB->>FB: Parse with 'sky-ray-parser' regex
    FB->>S: Push to cloud output config via fluentbit_output_config()
    Note over FB,S: Authenticates via IAM Role or credentials_file
```
**Sources:** [sky/logs/agent.py:31-110](), [sky/logs/aws.py:45-163](), [sky/logs/gcp.py:38-73]()

### Supported Backends
1.  **AWS CloudWatch:** Implemented via `CloudwatchLoggingAgent`. It supports authentication through IAM roles, environment variables, or specific `credentials_file` [sky/logs/aws.py:45-130]().
2.  **GCP Cloud Logging:** Implemented via `GCPLoggingAgent`. It forwards logs to Stackdriver and supports project-level labeling via `additional_labels` [sky/logs/gcp.py:38-87]().

### Real-time Log Streaming
For interactive use cases, SkyPilot uses a WebSocket-based proxy to stream logs from Kubernetes pods even when the user lacks local `kubectl` credentials [sky/templates/websocket_proxy.py:7-23](). This involves a `latency_monitor` to ensure connection stability [sky/templates/websocket_proxy.py:114-146]().

For instructions on enabling these stores in `~/.sky/config.yaml`, see [External Logging](#11.2).

**Sources:** [sky/logs/agent.py:1-110](), [sky/logs/aws.py:1-163](), [sky/logs/gcp.py:1-93](), [sky/templates/websocket_proxy.py:1-150]()

---

# Page: Metrics and Monitoring

# Metrics and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [charts/skypilot/DCGM_MONITORING.md](charts/skypilot/DCGM_MONITORING.md)
- [charts/skypilot/manifests/api-server-overview.json](charts/skypilot/manifests/api-server-overview.json)
- [charts/skypilot/manifests/autoscaling-dashboard.json](charts/skypilot/manifests/autoscaling-dashboard.json)
- [charts/skypilot/manifests/compute-overview-dashboard.json](charts/skypilot/manifests/compute-overview-dashboard.json)
- [charts/skypilot/manifests/dcgm-cluster-dashboard.json](charts/skypilot/manifests/dcgm-cluster-dashboard.json)
- [charts/skypilot/manifests/dcgm-cluster-filter-dashboard.json](charts/skypilot/manifests/dcgm-cluster-filter-dashboard.json)
- [charts/skypilot/manifests/vllm-serving-dashboard.json](charts/skypilot/manifests/vllm-serving-dashboard.json)
- [charts/skypilot/templates/autoscaling-dashboard-grafana-configmap.yaml](charts/skypilot/templates/autoscaling-dashboard-grafana-configmap.yaml)
- [charts/skypilot/templates/compute-overview-dashboard-grafana-configmap.yaml](charts/skypilot/templates/compute-overview-dashboard-grafana-configmap.yaml)
- [charts/skypilot/templates/vllm-serving-dashboard-grafana-configmap.yaml](charts/skypilot/templates/vllm-serving-dashboard-grafana-configmap.yaml)
- [charts/skypilot/tests/metrics_test.yaml](charts/skypilot/tests/metrics_test.yaml)
- [docs/source/reference/api-server/examples/api-server-metrics-setup.rst](docs/source/reference/api-server/examples/api-server-metrics-setup.rst)
- [sky/dashboard/server.js](sky/dashboard/server.js)
- [sky/dashboard/src/components/TelemetrySection.jsx](sky/dashboard/src/components/TelemetrySection.jsx)
- [sky/dashboard/src/utils/gpuUtils.js](sky/dashboard/src/utils/gpuUtils.js)
- [sky/metrics/utils.py](sky/metrics/utils.py)
- [sky/provision/kubernetes/constants.py](sky/provision/kubernetes/constants.py)
- [sky/server/metrics.py](sky/server/metrics.py)
- [sky/server/uvicorn.py](sky/server/uvicorn.py)
- [sky/server/websocket_utils.py](sky/server/websocket_utils.py)
- [sky/sky_logging.py](sky/sky_logging.py)
- [sky/templates/websocket_proxy.py](sky/templates/websocket_proxy.py)
- [sky/utils/env_options.py](sky/utils/env_options.py)
- [sky/utils/gpu_names.py](sky/utils/gpu_names.py)
- [tests/unit_tests/kubernetes/test_gpu_label_formatters.py](tests/unit_tests/kubernetes/test_gpu_label_formatters.py)
- [tests/unit_tests/slurm/__init__.py](tests/unit_tests/slurm/__init__.py)
- [tests/unit_tests/test_metrics_federation.py](tests/unit_tests/test_metrics_federation.py)
- [tests/unit_tests/test_sky/jobs/test_managed_jobs_metrics.py](tests/unit_tests/test_sky/jobs/test_managed_jobs_metrics.py)
- [tests/unit_tests/test_sky/metrics/test_metrics_util.py](tests/unit_tests/test_sky/metrics/test_metrics_util.py)
- [tests/unit_tests/test_sky/server/test_metrics.py](tests/unit_tests/test_sky/server/test_metrics.py)

</details>



SkyPilot provides a comprehensive observability stack for monitoring the API server's health, resource utilization, and cross-cloud GPU metrics. This system is built on Prometheus for metric collection and Grafana for visualization, integrated directly into the SkyPilot API server and its Kubernetes deployment charts.

## API Server Metrics

The SkyPilot API server exposes a Prometheus-compatible `/metrics` endpoint. It uses the `prometheus_client` library and supports multiprocess mode to aggregate metrics across multiple worker processes (uvicorn workers and executor workers) when deployed in a production environment [sky/server/metrics.py:14-17]().

### Instrumentation Architecture

The monitoring system consists of standard Prometheus metrics (Counters, Gauges, Histograms) and custom Collectors for complex state aggregation.

| Metric Name | Type | Description |
| :--- | :--- | :--- |
| `sky_apiserver_requests_total` | Counter | Total requests grouped by `path`, `method`, and `status` [sky/metrics/utils.py:63-67](). |
| `sky_apiserver_request_duration_seconds` | Histogram | Latency of API requests using optimized latency buckets [sky/metrics/utils.py:79-84](). |
| `sky_apiserver_total_burn_rate_dollars` | Gauge | Estimated hourly spend across all active clusters [sky/server/metrics.py:202-206](). |
| `sky_managed_jobs_controller_running_count` | Gauge | Number of running job tasks on a controller process (pid-labeled) [sky/metrics/utils.py:189-194](). |
| `sky_apiserver_process_peak_rss` | Gauge | Peak RSS observed in each process in the last 30 seconds [sky/metrics/utils.py:128-132](). |
| `sky_apiserver_event_loop_lag_seconds` | Histogram | Scheduling delay of the server event loop to detect blocking calls [sky/metrics/utils.py:89-93](). |

### Custom Collectors

1.  **BurnRateCollector**: Iterates through all clusters in `global_user_state` to calculate the aggregate hourly cost of resources currently in the `UP` state [sky/server/metrics.py:178-220](). It uses a cache with a 30-second update interval defined by `_BURN_RATE_UPDATE_INTERVAL_SECONDS` to prevent excessive database load [sky/server/metrics.py:35-36]().
2.  **ManagedJobsCollector**: Queries the managed jobs database to provide real-time counts of jobs in various states (e.g., `RUNNING`, `STARTING`) [sky/metrics/utils.py:182-201](). This collector is essential for monitoring consolidation mode where one controller manages multiple jobs.

### Multiproc Reaper Daemon
In multiprocess mode, SkyPilot runs a `multiproc_reaper_daemon` [sky/server/metrics.py:123-176](). This daemon periodically scans the `PROMETHEUS_MULTIPROC_DIR` and invokes `multiprocess.mark_process_dead(pid)` for any writer whose PID no longer exists [sky/server/metrics.py:96-120](). This prevents stale "live" gauge values from dead processes (e.g., after a SIGKILL or OOM) from polluting aggregate metrics [sky/server/metrics.py:42-56]().

### API Server Metrics Flow
The diagram below illustrates how metrics are gathered from internal state and exposed.

```mermaid
graph TD
    subgraph "SkyPilot_API_Server_Process"
        A["/metrics_endpoint"] -- "calls" --> B["prometheus_client.generate_latest"]
        B -- "collects" --> C["MultiProcessCollector"]
        C -- "reads" --> D[(".db_files_in_PROMETHEUS_MULTIPROC_DIR")]
        
        E["BurnRateCollector"] -- "query" --> F[("global_user_state.db")]
        G["ManagedJobsCollector"] -- "query" --> H[("managed_jobs.db")]
        
        I["multiproc_reaper_daemon"] -- "scans" --> D
        I -- "mark_process_dead" --> J["Stale_PID_cleanup"]
    end
    
    K["Prometheus_Scraper"] -- "GET_/metrics" --> A
```
**Sources:** [sky/server/metrics.py:42-65](), [sky/server/metrics.py:123-176](), [sky/metrics/utils.py:42-103]()

## GPU Metrics and WebSocket Monitoring

SkyPilot tracks high-performance networking and GPU metrics, particularly for Kubernetes backends.

### GPU and SSH Latency
*   **WebSocket Latency**: The `SKY_APISERVER_WEBSOCKET_SSH_LATENCY_SECONDS` histogram measures the round-trip time for SSH messages from the client to the API server and back [sky/metrics/utils.py:150-157]().
*   **Latency Monitor**: A `latency_monitor` coroutine in the websocket proxy sends `SSHMessageType.PINGPONG` messages to measure real-time connection quality [sky/templates/websocket_proxy.py:114-146]().
*   **GPU Label Formatting**: SkyPilot uses specialized formatters like `GFDLabelFormatter` to detect GPU types (e.g., L4, L40S, H100) from Kubernetes node labels [tests/unit_tests/kubernetes/test_gpu_label_formatters.py:83-104]().

### GPU Metrics Data Flow
This diagram maps how the system monitors GPU utilization and connectivity.

```mermaid
sequenceDiagram
    participant C as "SkyPilot_Client"
    participant AS as "API_Server"
    participant WP as "websocket_proxy.py"
    participant K as "K8s_Pod_(GPU)"
    
    C->>AS: "Establish_WebSocket_(SSH)"
    AS->>WP: "run_websocket_proxy()"
    par Latency Monitoring
        WP->>WP: "latency_monitor()"
        WP->>AS: "SSHMessageType.PINGPONG"
        AS-->>WP: "PONG_response"
        WP->>AS: "Update_SKY_APISERVER_WEBSOCKET_SSH_LATENCY_SECONDS"
    and Data Transfer
        WP->>K: "Proxy_STDIN/STDOUT"
    end
```
**Sources:** [sky/metrics/utils.py:150-157](), [sky/templates/websocket_proxy.py:114-146](), [sky/server/websocket_utils.py:1-20]()

## Helm Chart and Grafana Dashboards

The SkyPilot Helm chart includes pre-configured Grafana dashboards to visualize the metrics exposed by the API server and external exporters.

### Dashboard Configurations
*   **API Server Overview**: Tracks server status, worker counts, and request throughput [charts/skypilot/manifests/api-server-overview.json:113-206]().
*   **Compute Overview**: Provides fleet-level GPU utilization and allocation metrics aggregated across clusters [charts/skypilot/manifests/compute-overview-dashboard.json:18-23]().
*   **DCGM Cluster Filter Dashboard**: Visualizes detailed GPU metrics like utilization (`DCGM_FI_DEV_GPU_UTIL`) and memory usage (`DCGM_FI_DEV_FB_USED`) for NVIDIA GPUs [charts/skypilot/manifests/dcgm-cluster-filter-dashboard.json:118-234]().

### Prometheus Integration
The chart identifies and scrapes various metrics:
1.  **API Server**: Scrapes the FastAPI server for internal metrics [charts/skypilot/manifests/api-server-overview.json:106]().
2.  **DCGM Exporter**: Scrapes `DCGM_FI_DEV_GPU_UTIL` for NVIDIA GPU metrics [charts/skypilot/manifests/dcgm-cluster-filter-dashboard.json:118]().
3.  **AMD GPU Exporter**: Scrapes `amd_gpu_gfx_activity` for ROCm-based clusters [charts/skypilot/manifests/dcgm-cluster-filter-dashboard.json:131]().

### Dashboard Layout Mapping
The following diagram bridges the Grafana visualization to the underlying Prometheus queries used in the Helm manifests.

```mermaid
graph LR
    subgraph "Grafana_Dashboard_(JSON)"
        D1["Server_Status_Panel"] -- "expr" --> Q1["sum(up{app='$app'})"]
        D2["GPU_Util_Panel"] -- "expr" --> Q2["avg(DCGM_FI_DEV_GPU_UTIL)"]
        D3["Worker_RSS_Panel"] -- "expr" --> Q3["sky_apiserver_process_peak_rss"]
    end
    
    subgraph "API_Server_/_Exporters"
        Q1 -- "scrapes" --> S1["Prometheus_'up'_metric"]
        Q2 -- "scrapes" --> S2["DCGM_Exporter"]
        Q3 -- "scrapes" --> S3["sky.metrics.utils.SKY_APISERVER_PROCESS_PEAK_RSS"]
    end
```
**Sources:** [charts/skypilot/manifests/api-server-overview.json:106-199](), [charts/skypilot/manifests/dcgm-cluster-filter-dashboard.json:118-131](), [charts/skypilot/manifests/compute-overview-dashboard.json:88-162]()

## Graceful Shutdown Coordination
During server shutdown, SkyPilot uses a file lock at `_GRACEFUL_SHUTDOWN_LOCK_PATH` to elect a coordinator process [sky/server/uvicorn.py:39-143](). This coordinator ensures all on-going requests are either finished or proactively cancelled before the server exits [sky/server/uvicorn.py:151-180](). The `register_multiproc_cleanup_atexit` function ensures that when these processes exit, their associated Prometheus multiproc files are marked for cleanup [sky/server/metrics.py:42-64]().

**Sources:** [sky/server/uvicorn.py:39-180](), [sky/server/metrics.py:42-64]()

---

# Page: External Logging

# External Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [charts/skypilot/DCGM_MONITORING.md](charts/skypilot/DCGM_MONITORING.md)
- [charts/skypilot/manifests/api-server-overview.json](charts/skypilot/manifests/api-server-overview.json)
- [charts/skypilot/manifests/autoscaling-dashboard.json](charts/skypilot/manifests/autoscaling-dashboard.json)
- [charts/skypilot/manifests/vllm-serving-dashboard.json](charts/skypilot/manifests/vllm-serving-dashboard.json)
- [charts/skypilot/templates/autoscaling-dashboard-grafana-configmap.yaml](charts/skypilot/templates/autoscaling-dashboard-grafana-configmap.yaml)
- [charts/skypilot/templates/vllm-serving-dashboard-grafana-configmap.yaml](charts/skypilot/templates/vllm-serving-dashboard-grafana-configmap.yaml)
- [charts/skypilot/tests/metrics_test.yaml](charts/skypilot/tests/metrics_test.yaml)
- [docs/source/cloud-setup/external-logging.rst](docs/source/cloud-setup/external-logging.rst)
- [docs/source/reference/api-server/examples/api-server-metrics-setup.rst](docs/source/reference/api-server/examples/api-server-metrics-setup.rst)
- [sky/logs/__init__.py](sky/logs/__init__.py)
- [sky/logs/agent.py](sky/logs/agent.py)
- [sky/logs/aws.py](sky/logs/aws.py)
- [sky/logs/gcp.py](sky/logs/gcp.py)
- [sky/metrics/utils.py](sky/metrics/utils.py)
- [sky/server/metrics.py](sky/server/metrics.py)
- [sky/server/uvicorn.py](sky/server/uvicorn.py)
- [sky/server/websocket_utils.py](sky/server/websocket_utils.py)
- [sky/sky_logging.py](sky/sky_logging.py)
- [sky/templates/websocket_proxy.py](sky/templates/websocket_proxy.py)
- [sky/utils/env_options.py](sky/utils/env_options.py)
- [sky/utils/yaml_utils.py](sky/utils/yaml_utils.py)
- [tests/smoke_tests/test_aws_logs.py](tests/smoke_tests/test_aws_logs.py)
- [tests/smoke_tests/test_logs.py](tests/smoke_tests/test_logs.py)
- [tests/unit_tests/test_metrics_federation.py](tests/unit_tests/test_metrics_federation.py)
- [tests/unit_tests/test_sky/jobs/test_managed_jobs_metrics.py](tests/unit_tests/test_sky/jobs/test_managed_jobs_metrics.py)
- [tests/unit_tests/test_sky/logs/__init__.py](tests/unit_tests/test_sky/logs/__init__.py)
- [tests/unit_tests/test_sky/logs/test_aws.py](tests/unit_tests/test_sky/logs/test_aws.py)
- [tests/unit_tests/test_sky/metrics/test_metrics_util.py](tests/unit_tests/test_sky/metrics/test_metrics_util.py)
- [tests/unit_tests/test_sky/server/test_metrics.py](tests/unit_tests/test_sky/server/test_metrics.py)

</details>



SkyPilot provides an external logging system that allows users to ship logs from remote clusters to centralized logging backends such as **AWS CloudWatch** and **GCP Cloud Logging**. This system ensures log persistence even after clusters are terminated and enables unified observability across multi-cloud deployments.

## Architecture Overview

The external logging system is built on a provider-agnostic agent framework. It uses **Fluent Bit** as the primary log processor on remote nodes to tail local SkyPilot log files, parse them, and export them to the configured cloud storage.

### Data Flow
1.  **Task Execution**: Jobs running on the cluster write logs to `~/.sky/logs` [sky/logs/agent.py:91]().
2.  **Log Tailing**: The `FluentbitAgent` configures an input `tail` plugin to monitor these log files with a high refresh frequency (1s) to capture logs before potential autostop [sky/logs/agent.py:90-97]().
3.  **Parsing**: A regex parser (`sky-ray-parser`) extracts metadata such as `worker_name`, `rank`, `pid`, and `ip` from the log lines [sky/logs/agent.py:81-87]().
4.  **Exporting**: The agent pushes the structured data to the configured `store` (e.g., AWS CloudWatch or GCP Stackdriver) [sky/logs/agent.py:107]().

### Component Hierarchy
The following diagram maps the logical logging components to their respective classes in the codebase.

**Logging System Entity Map**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ["SkyPilot Config (YAML)"]
        ["Logging Store"]
        ["Logging Agent"]
    end

    subgraph "CodeEntitySpace"
        ["get_logging_agent()"]
        ["LoggingAgent"]
        ["FluentbitAgent"]
        ["CloudwatchLoggingAgent"]
        ["GCPLoggingAgent"]
    end

    ["SkyPilot Config (YAML)"] --> ["get_logging_agent()"]
    ["get_logging_agent()"] --> ["CloudwatchLoggingAgent"]
    ["get_logging_agent()"] --> ["GCPLoggingAgent"]
    
    ["CloudwatchLoggingAgent"] -- "inherits" --> ["FluentbitAgent"]
    ["GCPLoggingAgent"] -- "inherits" --> ["FluentbitAgent"]
    ["FluentbitAgent"] -- "inherits" --> ["LoggingAgent"]
```
Sources: [sky/logs/agent.py:12-32](), [sky/logs/aws.py:45]()

---

## Implementation Details

### Base Agent Framework
The `LoggingAgent` abstract base class defines the interface for all logging providers.

| Method | Role |
| :--- | :--- |
| `get_setup_command` | Returns the shell command to install and start the agent on the remote node [sky/logs/agent.py:22-24](). |
| `get_credential_file_mounts` | Identifies local credential files that must be synced to the remote cluster [sky/logs/agent.py:26-28](). |

The `FluentbitAgent` implementation handles the common logic for installing Fluent Bit (pinned to version 4.x for compatibility) [sky/logs/agent.py:52](), generating the YAML configuration [sky/logs/agent.py:78-110](), and managing the process via PID files [sky/logs/agent.py:62-71]().

### Provider-Specific Agents

#### AWS CloudWatch Logging
The `CloudwatchLoggingAgent` manages log shipping to AWS. It supports authentication via IAM roles, environment variables, or specific credential files [sky/logs/aws.py:89-93]().

**AWS Setup Workflow**
```mermaid
sequenceDiagram
    participant P as "Provisioner"
    participant A as "CloudwatchLoggingAgent"
    participant N as "RemoteNode"

    P->>A: "get_setup_command(cluster_name)"
    A->>A: "Build pre_cmd (Auth Check)"
    A->>A: "Build install_cmd (Fluent Bit)"
    A-->>P: "Return full shell script"
    P->>N: "Execute script"
    N->>N: "Verify AWS Access (cloudwatch:ListMetrics)"
    N->>N: "Start fluent-bit (nohup)"
```
Sources: [sky/logs/aws.py:74-163](), [sky/logs/agent.py:34-76]()

#### GCP Cloud Logging
The `GCPLoggingAgent` uses the `stackdriver` output plugin. It requires a service account key or access to the GCP metadata server. It automatically attaches labels like `skypilot_cluster_name` to every log entry.

---

## Configuration

External logging is enabled in the SkyPilot configuration.

### AWS Configuration
The configuration is validated using the `_CloudwatchLoggingConfig` Pydantic model [sky/logs/aws.py:14-21]().

```yaml
logs:
  store: aws
  aws:
    region: us-west-2
    log_group_name: skypilot-logs
    log_stream_prefix: my-prefix-
    auto_create_group: true
    additional_tags:
      env: production
```

### GCP Configuration
GCP logging is configured via the `GCPLoggingAgent` and exported via the `stackdriver` plugin.

```yaml
logs:
  store: gcp
  gcp:
    project_id: my-gcp-project
    credentials_file: ~/.gcp/logging-sa.json
    additional_labels:
      team: ml-ops
```

---

## Technical Considerations

### Credential Precedence
SkyPilot follows a strict order for resolving credentials on the remote node to ensure security:
1.  **IAM/Metadata Service**: Preferred for clusters running on the same cloud as the logging store [sky/logs/aws.py:110-115]().
2.  **Environment Variables**: `AWS_ACCESS_KEY_ID` or `GOOGLE_APPLICATION_CREDENTIALS` [sky/logs/aws.py:117-128]().
3.  **Credential Files**: Explicitly provided paths in the SkyPilot config via `credentials_file` [sky/logs/aws.py:95-108]().

### Log Rotation and Retention
The agent tails files matching `constants.SKY_LOGS_DIRECTORY` [sky/logs/agent.py:91](). Because Fluent Bit uses the `tail` plugin, it handles log rotation automatically. The retention of the logs is governed by the policies set on the destination (e.g., CloudWatch Log Group retention settings).

### Error Handling
The `get_setup_command` includes verification steps. For AWS, it attempts to run `aws cloudwatch list-metrics` to verify permissions before starting the agent [sky/logs/aws.py:149-161](). If authentication fails, the setup script exits with an error, preventing silent logging failures.

### Server Metrics Integration
While external logging handles task logs, the API server itself uses a separate metrics system for observability. The server utilizes `prometheus_client` to expose metrics like `SKY_APISERVER_REQUEST_DURATION_SECONDS` [sky/metrics/utils.py:79-84]() and `SKY_APISERVER_PROCESS_PEAK_RSS` [sky/metrics/utils.py:128-132](). A `multiproc_reaper_daemon` [sky/server/metrics.py:123-176]() ensures that stale metrics from dead worker processes are cleaned up.

Sources:
- `sky/logs/agent.py`
- `sky/logs/aws.py`
- `sky/sky_logging.py`
- `sky/metrics/utils.py`
- `sky/server/metrics.py`
- `sky/server/uvicorn.py`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/_static/custom.css](docs/source/_static/custom.css)
- [docs/source/_static/custom.js](docs/source/_static/custom.js)
- [docs/source/docs/index.rst](docs/source/docs/index.rst)
- [docs/source/getting-started/skill.rst](docs/source/getting-started/skill.rst)
- [docs/source/images/cloud-logos-dark.png](docs/source/images/cloud-logos-dark.png)
- [docs/source/images/cloud-logos-light.png](docs/source/images/cloud-logos-light.png)
- [docs/source/images/sky-above-clouds-gen.jpg](docs/source/images/sky-above-clouds-gen.jpg)
- [docs/source/images/skypilot-abstractions-long-2-dark.png](docs/source/images/skypilot-abstractions-long-2-dark.png)
- [docs/source/images/skypilot-abstractions-long-2.png](docs/source/images/skypilot-abstractions-long-2.png)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/llms.txt.template](docs/source/llms.txt.template)
- [docs/source/overview.rst](docs/source/overview.rst)
- [docs/source/reference/config.rst](docs/source/reference/config.rst)
- [docs/source/sky-computing.rst](docs/source/sky-computing.rst)
- [sky/authentication.py](sky/authentication.py)
- [sky/backends/backend_utils.py](sky/backends/backend_utils.py)
- [sky/backends/cloud_vm_ray_backend.py](sky/backends/cloud_vm_ray_backend.py)
- [sky/catalog/kubernetes_catalog.py](sky/catalog/kubernetes_catalog.py)
- [sky/cli.py](sky/cli.py)
- [sky/client/cli/command.py](sky/client/cli/command.py)
- [sky/client/sdk.py](sky/client/sdk.py)
- [sky/client/sdk_async.py](sky/client/sdk_async.py)
- [sky/clouds/kubernetes.py](sky/clouds/kubernetes.py)
- [sky/core.py](sky/core.py)
- [sky/exceptions.py](sky/exceptions.py)
- [sky/execution.py](sky/execution.py)
- [sky/global_user_state.py](sky/global_user_state.py)
- [sky/jobs/__init__.py](sky/jobs/__init__.py)
- [sky/jobs/client/sdk.py](sky/jobs/client/sdk.py)
- [sky/jobs/client/sdk_async.py](sky/jobs/client/sdk_async.py)
- [sky/jobs/constants.py](sky/jobs/constants.py)
- [sky/jobs/controller.py](sky/jobs/controller.py)
- [sky/jobs/recovery_strategy.py](sky/jobs/recovery_strategy.py)
- [sky/jobs/runtime.py](sky/jobs/runtime.py)
- [sky/jobs/scheduler.py](sky/jobs/scheduler.py)
- [sky/jobs/server/core.py](sky/jobs/server/core.py)
- [sky/jobs/state.py](sky/jobs/state.py)
- [sky/jobs/utils.py](sky/jobs/utils.py)
- [sky/models.py](sky/models.py)
- [sky/provision/kubernetes/instance.py](sky/provision/kubernetes/instance.py)
- [sky/provision/kubernetes/utils.py](sky/provision/kubernetes/utils.py)
- [sky/schemas/api/__init__.py](sky/schemas/api/__init__.py)
- [sky/serve/__init__.py](sky/serve/__init__.py)
- [sky/serve/autoscalers.py](sky/serve/autoscalers.py)
- [sky/serve/client/sdk_async.py](sky/serve/client/sdk_async.py)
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
- [sky/server/clean_env.py](sky/server/clean_env.py)
- [sky/server/common.py](sky/server/common.py)
- [sky/server/constants.py](sky/server/constants.py)
- [sky/server/requests/continue_condition.py](sky/server/requests/continue_condition.py)
- [sky/server/requests/payloads.py](sky/server/requests/payloads.py)
- [sky/skylet/constants.py](sky/skylet/constants.py)
- [sky/templates/kubernetes-ray.yml.j2](sky/templates/kubernetes-ray.yml.j2)
- [sky/utils/cli_utils/status_utils.py](sky/utils/cli_utils/status_utils.py)
- [sky/utils/command_runner.py](sky/utils/command_runner.py)
- [sky/utils/command_runner.pyi](sky/utils/command_runner.pyi)
- [sky/utils/db/migration_utils.py](sky/utils/db/migration_utils.py)
- [sky/utils/schemas.py](sky/utils/schemas.py)
- [tests/test_smoke.py](tests/test_smoke.py)
- [tests/unit_tests/kubernetes/test_kubernetes_utils.py](tests/unit_tests/kubernetes/test_kubernetes_utils.py)
- [tests/unit_tests/kubernetes/test_provision.py](tests/unit_tests/kubernetes/test_provision.py)
- [tests/unit_tests/test_consolidation_env_leak.py](tests/unit_tests/test_consolidation_env_leak.py)
- [tests/unit_tests/test_jobs_utils.py](tests/unit_tests/test_jobs_utils.py)
- [tests/unit_tests/test_sky/client/test_sdk_async.py](tests/unit_tests/test_sky/client/test_sdk_async.py)
- [tests/unit_tests/test_sky/clouds/test_kubernetes.py](tests/unit_tests/test_sky/clouds/test_kubernetes.py)
- [tests/unit_tests/test_sky/jobs/test_client_sdk.py](tests/unit_tests/test_sky/jobs/test_client_sdk.py)
- [tests/unit_tests/test_sky/jobs/test_utils.py](tests/unit_tests/test_sky/jobs/test_utils.py)
- [tests/unit_tests/test_sky/provision/test_provisioner_pause.py](tests/unit_tests/test_sky/provision/test_provisioner_pause.py)
- [tests/unit_tests/test_sky/server/test_common.py](tests/unit_tests/test_sky/server/test_common.py)
- [tests/unit_tests/test_sky/skylet/test_managed_jobs_service.py](tests/unit_tests/test_sky/skylet/test_managed_jobs_service.py)
- [tests/unit_tests/test_sky/utils/test_command_runner.py](tests/unit_tests/test_sky/utils/test_command_runner.py)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the SkyPilot project. It serves as a technical reference for engineers to understand the mapping between high-level concepts and their implementation in the code.

## Core Concepts

### Task
The fundamental unit of work in SkyPilot. A `Task` defines resource requirements, setup commands, and the main execution command.
*   **Implementation**: Defined in `sky/task.py` as the `Task` class.
*   **Data Flow**: Users define tasks via YAML or the Python SDK. The `Task` object is then passed to the `Optimizer` to determine the best execution strategy.
*   **Sources**: [sky/backends/cloud_vm_ray_backend.py:40-40](), [README.md:122-149]()

### DAG (Directed Acyclic Graph)
A collection of tasks with defined dependencies. SkyPilot can execute complex workflows by representing them as a DAG.
*   **Implementation**: Defined in `sky/dag.py`.
*   **Sources**: [sky/backends/cloud_vm_ray_backend.py:47-47](), [sky/backends/cloud_vm_ray_backend.py:92-92]()

### Resources
A specification of the hardware and software environment required by a `Task`, including accelerators (GPUs/TPUs), CPU count, memory, and cloud preferences.
*   **Implementation**: The `Resources` class in `sky/resources.py`.
*   **Validation**: Resource specifications are validated against schemas defined in `sky/utils/schemas.py`.
*   **Sources**: [sky/backends/cloud_vm_ray_backend.py:37-37](), [sky/utils/schemas.py:176-203]()

### Backend
An abstraction layer that handles the actual execution of tasks on specific infrastructure. The primary backend is `CloudVmRayBackend`.
*   **CloudVmRayBackend**: Provisions virtual machines on clouds and uses Ray for cluster management and task orchestration.
*   **Implementation**: `sky/backends/cloud_vm_ray_backend.py`.
*   **Sources**: [sky/backends/cloud_vm_ray_backend.py:1-1](), [sky/backends/cloud_vm_ray_backend.py:27-27]()

---

## System Components & Jargon

### Skylet
A lightweight agent that runs on the head node of every SkyPilot cluster. It is responsible for job management, autostop monitoring, and log collection.
*   **Autostop**: Managed by `autostop_lib.py`, it shuts down clusters after a period of inactivity to save costs.
*   **Job Management**: Uses `job_lib.py` to track and execute local jobs on the cluster.
*   **Sources**: [sky/backends/cloud_vm_ray_backend.py:60-63](), [sky/skylet/constants.py:142-143]()

### Global User State
A local SQLite database that stores the state of all clusters, managed jobs, and storage objects owned by the user.
*   **Implementation**: `sky/global_user_state.py`.
*   **Tables**: Includes `clusters`, `storage`, `volumes`, and `cluster_history`.
*   **Sources**: [sky/global_user_state.py:1-8](), [sky/global_user_state.py:84-129]()

### Managed Job (Spot Job)
A task or DAG that is managed by a remote **Jobs Controller**. It provides automatic recovery from preemptions (especially for Spot instances) and handles retries.
*   **Controller**: A dedicated small VM that runs the `JobController` to monitor and restart jobs.
*   **Implementation**: Logic found in `sky/jobs/` and `sky/utils/controller_utils.py`.
*   **Sources**: [sky/backends/cloud_vm_ray_backend.py:34-34](), [sky/backends/backend_utils.py:42-43]()

### SkyServe
The model serving component of SkyPilot. It manages replicas, load balancing, and autoscaling for persistent services.
*   **Implementation**: `sky/serve/` directory.
*   **Sources**: [sky/backends/cloud_vm_ray_backend.py:58-58](), [sky/backends/backend_utils.py:48-48]()

---

## Technical Mapping Diagrams

### Task Execution Flow: Natural Language to Code
This diagram maps the conceptual stages of running a job to the specific classes and functions involved in the `CloudVmRayBackend` pipeline.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'sky launch my_task.yaml'"]
        B["'Find cheapest cloud'"]
        C["'Spin up VM'"]
        D["'Install dependencies'"]
        E["'Run user code'"]
    end

    subgraph "Code Entity Space"
        A1["sky/cli.py / cli()"]
        B1["sky/optimizer.py / Optimizer.optimize()"]
        C1["sky/provision/provisioner.py / Provisioner.provision()"]
        D1["sky/backends/cloud_vm_ray_backend.py / setup()"]
        E1["sky/skylet/job_lib.py / run_job()"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1
    E --> E1
```
**Sources**: [sky/cli.py:8-9](), [sky/backends/cloud_vm_ray_backend.py:35-36](), [sky/backends/cloud_vm_ray_backend.py:62-63]()

### Resource Abstraction: YAML to Implementation
This diagram shows how a user-defined YAML resource requirement is parsed and translated into internal SkyPilot objects.

```mermaid
graph LR
    subgraph "User Input (YAML)"
        Y["resources:<br/>  accelerators: A100:8<br/>  cloud: aws"]
    end

    subgraph "Internal Representation"
        S["sky/utils/schemas.py / _AUTOSTOP_SCHEMA"]
        R["sky/resources.py / Resources"]
        C["sky/clouds/aws.py / AWS"]
    end

    subgraph "Cloud Provider Entity"
        P["aws-ray.yml.j2 (Jinja2 Template)"]
    end

    Y -- "Validated by" --> S
    S -- "Instantiates" --> R
    R -- "Refers to" --> C
    R -- "Populates" --> P
```
**Sources**: [sky/utils/schemas.py:128-174](), [sky/backends/cloud_vm_ray_backend.py:31-31]()

---

## Abbreviations & Short-hands

| Abbreviation | Full Term | Description | Code Pointer |
| :--- | :--- | :--- | :--- |
| **WORKDIR** | Working Directory | Local directory synced to the cluster. | [sky/skylet/constants.py:28-28]() |
| **VM** | Virtual Machine | The compute instance provisioned on a cloud. | [sky/backends/cloud_vm_ray_backend.py:1-1]() |
| **EFA** | Elastic Fabric Adapter | AWS high-performance network interface. | [sky/provision/kubernetes/utils.py:116-117]() |
| **GKE** | Google Kubernetes Engine | Google's managed Kubernetes service. | [sky/provision/kubernetes/utils.py:83-84]() |
| **BYOC** | Bring Your Own Cloud | Deployment model where resources are in user's cloud account. | [README.md:116-116]() |
| **RoCE** | RDMA over Converged Ethernet | High-performance networking used in OCI and others. | [sky/provision/kubernetes/utils.py:148-150]() |
| **TCPX** | GPUDirect-TCPX | GKE-specific networking for A3 instances. | [sky/provision/kubernetes/utils.py:81-83]() |

## Infrastructure & Environment Constants

SkyPilot uses several environment variables and directory structures to maintain its runtime.

*   **`SKY_RUNTIME_DIR`**: The base directory for all SkyPilot artifacts (e.g., `~/.sky`). Defaults to `$HOME`. [sky/skylet/constants.py:16-16]()
*   **`SKY_REMOTE_APP_DIR`**: Location on the remote cluster where SkyPilot's internal scripts are stored (`~/.sky/sky_app`). [sky/backends/backend_utils.py:103-103]()
*   **`SKY_PYTHON_CMD`**: The specific python executable used to run SkyPilot's remote agent (Skylet), ensuring isolation from user environments. [sky/skylet/constants.py:82-83]()
*   **`SKY_UV_CMD`**: Command used to invoke the `uv` package manager for fast environment setup. [sky/skylet/constants.py:117-118]()
*   **`SKY_REMOTE_WORKDIR`**: Remote directory where user code is synced (`~/sky_workdir`). [sky/skylet/constants.py:29-29]()

**Sources**: [sky/skylet/constants.py:16-125](), [sky/backends/backend_utils.py:103-106]()