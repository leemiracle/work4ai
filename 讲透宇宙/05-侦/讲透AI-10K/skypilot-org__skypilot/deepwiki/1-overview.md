<!-- source: DeepWiki mcp.deepwiki.com · repo skypilot-org/skypilot · page 1 Overview · fetched 2026-11-19 -->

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

