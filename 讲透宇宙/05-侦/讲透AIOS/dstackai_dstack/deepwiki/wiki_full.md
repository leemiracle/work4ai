# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE.md](LICENSE.md)
- [README.md](README.md)
- [contributing/ARCHITECTURE.md](contributing/ARCHITECTURE.md)
- [contributing/BACKENDS.md](contributing/BACKENDS.md)
- [contributing/DEVELOPMENT.md](contributing/DEVELOPMENT.md)
- [contributing/FRONTEND.md](contributing/FRONTEND.md)
- [contributing/LOCKING.md](contributing/LOCKING.md)
- [contributing/MIGRATIONS.md](contributing/MIGRATIONS.md)
- [contributing/RELEASE.md](contributing/RELEASE.md)
- [contributing/RUNS-AND-JOBS.md](contributing/RUNS-AND-JOBS.md)
- [mkdocs.yml](mkdocs.yml)
- [scripts/build_frontend.sh](scripts/build_frontend.sh)
- [src/dstack/_internal/server/services/placement.py](src/dstack/_internal/server/services/placement.py)

</details>



`dstack` is a unified control plane for GPU provisioning and orchestration that works with any GPU cloud, Kubernetes, or on-prem clusters. It streamlines development, training, and inference, and is compatible with any hardware, open-source tools, and frameworks.

## Purpose and Scope

`dstack` provides ML teams with:

- **GPU Provisioning**: Automatic provisioning across 15+ cloud providers and Kubernetes clusters.
- **Workload Orchestration**: Running dev environments, tasks (single-node or distributed), and services.
- **Cost Optimization**: Multi-cloud price comparison and spot instance support.
- **Infrastructure Abstraction**: Unified interface across AWS, GCP, Azure, Lambda, RunPod, and others.
- **On-Premises Support**: SSH fleets for managing existing servers without cloud backend configuration.

The system consists of a Python-based control plane server, Go-based execution components (`dstack-runner` and `dstack-shim`), and multi-cloud backend integrations.

Sources:
- [README.md:17-19]()
- [README.md:21-24]()
- [mkdocs.yml:5-6]()

## System Architecture

`dstack` follows a three-tier architecture: user interfaces (CLI/Web/SDK) → server (Python) → execution layer (Go), with multi-cloud backend abstraction.

**High-Level Architecture Diagram**

```mermaid
graph TB
    subgraph UserInterfaces["User Interface Layer"]
        CLI["dstack CLI<br/>(src/dstack/_internal/cli)"]
        WebUI["Web UI<br/>(frontend/)"]
        SDK["Python SDK<br/>(src/dstack/api)"]
    end
    
    subgraph Server["dstack Server (Python)"]
        API["FastAPI App<br/>(src/dstack/_internal/server/main.py)"]
        Services["Core Services<br/>(src/dstack/_internal/server/services)"]
        BgTasks["Background Pipelines<br/>(src/dstack/_internal/server/background)"]
        DB[(Database<br/>SQLite/PostgreSQL)]
        
        Services --> RunsSvc["RunsService"]
        Services --> FleetsSvc["FleetsService"]
        Services --> BackendsSvc["BackendsService"]
        
        BgTasks --> RunPipeline["RunPipeline"]
        BgTasks --> JobPipeline["JobRunningPipeline"]
        BgTasks --> InstancePipeline["InstancePipeline"]
    end
    
    subgraph ExecutionLayer["Execution Layer (Go)"]
        Shim["dstack-shim<br/>(runner/shim)"]
        Runner["dstack-runner<br/>(runner/runner)"]
        
        Shim -->|"manages"| Docker["Docker Daemon"]
        Docker -->|"runs"| Container["Task Container"]
        Container -->|"executes"| Runner
    end
    
    subgraph Backends["Multi-Cloud Backends"]
        Compute["Compute Interface<br/>(src/dstack/_internal/core/backends/base/compute.py)"]
        AWS["AWSCompute"]
        GCP["GCPCompute"]
        K8s["KubernetesCompute"]
        
        Compute --> AWS
        Compute --> GCP
        Compute --> K8s
    end
    
    CLI --> API
    WebUI --> API
    SDK --> API
    
    API --> Services
    Services --> DB
    BgTasks --> Services
    
    BackendsSvc --> Compute
    BgTasks -.->|"provisions"| Backends
```

For details, see [System Architecture](#1.1).

Sources:
- [contributing/ARCHITECTURE.md:5-23]()
- [contributing/ARCHITECTURE.md:43-86]()

## Core Concepts

The system revolves around declarative configurations defined in YAML files. These are transformed into runtime objects managed by the server.

**Resource Mapping Diagram**

```mermaid
graph LR
    subgraph ConfigSpace["Natural Language / Config Space"]
        TaskYaml["type: task"]
        ServiceYaml["type: service"]
        FleetYaml["type: fleet"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        RunSpec["RunSpec<br/>(src/dstack/_internal/core/models/runs.py)"]
        JobSpec["JobSpec<br/>(src/dstack/_internal/core/models/jobs.py)"]
        InstanceModel["InstanceModel<br/>(src/dstack/_internal/server/models.py)"]
        FleetModel["FleetModel<br/>(src/dstack/_internal/server/models.py)"]
    end

    TaskYaml --> RunSpec
    ServiceYaml --> RunSpec
    FleetYaml --> FleetModel
    RunSpec --> JobSpec
    JobSpec --> InstanceModel
```

**Key Concepts:**
- **Runs**: The primary unit of workload (Task, Service, or Dev Environment).
- **Jobs**: Sub-units of a run (e.g., a multi-node task has one job per node).
- **Fleets**: Pools of instances used to reduce startup time or manage on-prem servers.
- **Backends**: Implementations of the `Compute` class for specific cloud providers.

For details, see [Core Concepts](#1.2).

Sources:
- [contributing/RUNS-AND-JOBS.md:5-16]()
- [contributing/ARCHITECTURE.md:31-31]()
- [contributing/BACKENDS.md:109-112]()

## User Workflow

`dstack` uses a **Plan-Apply** pattern similar to infrastructure-as-code tools.

**Workflow Sequence Diagram**

```mermaid
sequenceDiagram
    participant U as User
    participant C as dstack CLI
    participant S as dstack Server
    participant B as Backend (Cloud/K8s)
    participant E as Execution (Shim/Runner)

    U->>C: dstack apply (config.yml)
    C->>S: Request Plan (get_plan)
    S->>B: Query Instance Offers (gpuhunt)
    B-->>S: Available GPUs & Prices
    S-->>C: Return RunPlan
    C->>U: Show Plan & Cost
    U->>C: Confirm
    C->>S: Submit Run (apply_plan)
    S->>B: Provision Instance (Compute.create_instance)
    B-->>S: Instance Ready
    S->>E: Submit Job to dstack-shim
    E->>E: dstack-runner starts task
    E-->>S: Stream Logs & Status
    S-->>C: Display Output
```

For details, see [User Workflow](#1.3).

Sources:
- [contributing/ARCHITECTURE.md:24-42]()
- [contributing/RUNS-AND-JOBS.md:20-37]()

## Implementation Details

- **Server**: A FastAPI application using SQLAlchemy for state management. It supports SQLite for local use and Postgres for multi-replica deployments. [contributing/LOCKING.md:3-10]().
- **Database**: Managed via Alembic migrations, following an "expand and contract" pattern for zero-downtime. [contributing/MIGRATIONS.md:1-19]().
- **Execution**: The `dstack-shim` manages the Docker container lifecycle on the instance, while `dstack-runner` handles the actual command execution inside the container. [contributing/ARCHITECTURE.md:18-21]().
- **Backends**: Integrated via `gpuhunt` for hardware/pricing data and the `Compute` interface for lifecycle operations. [contributing/BACKENDS.md:7-14]().

Sources:
- [contributing/ARCHITECTURE.md:45-86]()
- [contributing/LOCKING.md:3-10]()
- [contributing/MIGRATIONS.md:3-10]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE.md](LICENSE.md)
- [README.md](README.md)
- [contributing/ARCHITECTURE.md](contributing/ARCHITECTURE.md)
- [contributing/BACKENDS.md](contributing/BACKENDS.md)
- [contributing/DEVELOPMENT.md](contributing/DEVELOPMENT.md)
- [contributing/FRONTEND.md](contributing/FRONTEND.md)
- [contributing/LOCKING.md](contributing/LOCKING.md)
- [contributing/MIGRATIONS.md](contributing/MIGRATIONS.md)
- [contributing/RELEASE.md](contributing/RELEASE.md)
- [contributing/RUNS-AND-JOBS.md](contributing/RUNS-AND-JOBS.md)
- [mkdocs.yml](mkdocs.yml)
- [mkdocs/docs/concepts/metrics.md](mkdocs/docs/concepts/metrics.md)
- [mkdocs/docs/guides/server-deployment.md](mkdocs/docs/guides/server-deployment.md)
- [mkdocs/docs/reference/env.md](mkdocs/docs/reference/env.md)
- [scripts/build_frontend.sh](scripts/build_frontend.sh)
- [src/dstack/_internal/server/app.py](src/dstack/_internal/server/app.py)
- [src/dstack/_internal/server/identity.py](src/dstack/_internal/server/identity.py)
- [src/dstack/_internal/server/services/placement.py](src/dstack/_internal/server/services/placement.py)
- [src/dstack/_internal/server/services/prometheus/__init__.py](src/dstack/_internal/server/services/prometheus/__init__.py)
- [src/dstack/_internal/server/services/prometheus/client_metrics.py](src/dstack/_internal/server/services/prometheus/client_metrics.py)
- [src/dstack/_internal/server/settings.py](src/dstack/_internal/server/settings.py)
- [src/dstack/_internal/server/utils/otel/utils.py](src/dstack/_internal/server/utils/otel/utils.py)
- [src/dstack/api/server/__init__.py](src/dstack/api/server/__init__.py)
- [src/tests/_internal/server/utils/test_tracing.py](src/tests/_internal/server/utils/test_tracing.py)

</details>



This document provides a high-level overview of `dstack`'s system architecture, explaining the key components and their interactions. It covers the server, backend systems, client interfaces, and execution environment. `dstack` is a unified control plane for GPU provisioning and orchestration that works with any GPU cloud, Kubernetes, or on-prem clusters [README.md:17-19]().

## System Overview

`dstack` is designed to simplify GPU allocation and AI workload management. The system architecture consists of four main layers:

1.  **Client Layer**: Interfaces for users to interact with `dstack` (CLI and Python SDK).
2.  **Server Layer**: Core system implemented with FastAPI that processes requests, manages state in a database, and orchestrates resources via background tasks.
3.  **Backend Layer**: Multi-cloud provider abstraction layer for provisioning compute.
4.  **Resource Layer**: The execution environment where `dstack-runner` and `dstack-shim` manage containerized workloads.

### High-Level Architecture Diagram

```mermaid
graph TB
    subgraph "Client Layer"
        CLI["CLI\n(dstack apply, run, etc.)"]
        PythonAPI["Python API\n(APIClient)"]
    end
    
    subgraph "Server Layer"
        FastAPI["FastAPI App\n(app.py)"]
        Services["Services\n(runs, fleets, volumes)"]
        BackgroundTasks["Background Tasks\n(pipeline_tasks.py)"]
        Database[("Database\n(SQLite/PostgreSQL)")]
    end
    
    subgraph "Backend Layer"
        ComputeAbstraction["Compute Abstraction\n(base/compute.py)"]
        CloudBackends["Cloud Backends\n(AWS, GCP, Azure)"]
        GPUBackends["GPU Providers\n(Lambda, RunPod, etc.)"]
    end
    
    subgraph "Resource Layer"
        Instances["Instances / VMs"]
        Shim["dstack-shim\n(Go)"]
        Runner["dstack-runner\n(Go)"]
        Docker["Docker Engine"]
    end
    
    CLI -->|"HTTP API"| FastAPI
    PythonAPI -->|"HTTP API"| FastAPI
    FastAPI --> Services
    FastAPI --> BackgroundTasks
    Services --> Database
    Services --> ComputeAbstraction
    BackgroundTasks --> Database
    BackgroundTasks --> ComputeAbstraction
    ComputeAbstraction --> CloudBackends
    ComputeAbstraction --> GPUBackends
    CloudBackends --> Instances
    GPUBackends --> Instances
    Instances --> Shim
    Shim --> Docker
    Docker --> Runner
```

**Sources:**
*   [src/dstack/_internal/server/app.py:88-103]()
*   [README.md:33-39]()
*   [contributing/BACKENDS.md:5-9]()

## Core Components

### 1. Server Component
The server is the central orchestrator, built on **FastAPI** [src/dstack/_internal/server/app.py:90-96](). It handles the lifecycle of runs, jobs, and instances. It supports **SQLite** (default) for local use and **PostgreSQL** for production deployments requiring multiple replicas [mkdocs/docs/guides/server-deployment.md:95-98]().

#### Server Lifecycle and Initialization
The server initializes during the FastAPI `lifespan` context [src/dstack/_internal/server/app.py:106-107](). Key steps include:
*   **Database Migration**: Running `alembic` upgrades [src/dstack/_internal/server/app.py:121]().
*   **Configuration**: Loading `config.yml` via `ServerConfigManager` [src/dstack/_internal/server/app.py:128-129]().
*   **Background Tasks**: Starting `pipeline_tasks` (for state transitions) and `scheduled_tasks` (for cleanup and monitoring) [src/dstack/_internal/server/app.py:177-178]().

#### Data Entity Mapping
| System Concept | Code Entity (SQLAlchemy Model) | File Path |
| :--- | :--- | :--- |
| **Run** | `RunModel` | [src/dstack/_internal/server/models.py]() |
| **Job** | `JobModel` | [src/dstack/_internal/server/models.py]() |
| **Instance** | `InstanceModel` | [src/dstack/_internal/server/models.py]() |
| **Fleet** | `FleetModel` | [src/dstack/_internal/server/models.py]() |
| **Placement Group**| `PlacementGroupModel` | [src/dstack/_internal/server/services/placement.py:21-21]() |

**Sources:**
*   [src/dstack/_internal/server/app.py:106-180]()
*   [src/dstack/_internal/server/settings.py:24-30]()
*   [contributing/LOCKING.md:1-10]()

### 2. Backend System
The backend system abstracts cloud providers. It uses `gpuhunt` to discover instance offers, prices, and capabilities [contributing/BACKENDS.md:12-16]().

*   **Compute Interface**: Backends implement the `Compute` base class. Advanced features are added via mixins like `ComputeWithPlacementGroupSupport` [src/dstack/_internal/server/services/placement.py:9-12]() or `ComputeWithCreateInstanceSupport` [contributing/BACKENDS.md:136-137]().
*   **Provisioning**: The server generates `PlacementGroupConfiguration` and `PlacementGroupProvisioningData` to coordinate multi-node jobs [src/dstack/_internal/server/services/placement.py:15-20]().

**Sources:**
*   [contributing/BACKENDS.md:76-140]()
*   [src/dstack/_internal/server/services/placement.py:121-138]()

### 3. Execution Layer (Runner & Shim)
Workloads run inside Docker containers managed by two Go-based binaries:
*   **dstack-shim**: Runs on the host VM. It manages the Docker lifecycle, handles GPU device locking, and sets up networking [runner/README.md]().
*   **dstack-runner**: Runs inside the user's container. It executes the `commands` defined in `.dstack.yml`, streams logs, and monitors the process.

**Sources:**
*   [README.md:116-118]()
*   [mkdocs/docs/reference/env.md:5-25]()

### 4. Client (CLI & Python API)
Users interact with the system via the `dstack` CLI or the `APIClient`.
*   **APIClient**: A low-level wrapper for all server HTTP endpoints, including `runs`, `fleets`, `backends`, and `volumes` [src/dstack/api/server/__init__.py:40-58]().
*   **CLI**: Commands like `dstack apply` use the API to submit configurations and track progress.

**Sources:**
*   [src/dstack/api/server/__init__.py:60-150]()
*   [README.md:76-86]()

## Data Flow: Job Provisioning

The following diagram bridges the user's intent to the code-level orchestration of instances and placement groups.

```mermaid
sequenceDiagram
    participant CLI as "CLI (dstack apply)"
    participant Srv as "Server (app.py)"
    participant Pipe as "pipeline_tasks.py"
    participant Place as "placement.py"
    participant Back as "Compute Backend"

    CLI->>Srv: POST /runs/apply
    Srv->>Srv: Create RunModel & JobModel
    Note over Srv, Pipe: Background processing starts
    Pipe->>Place: find_or_create_suitable_placement_group()
    Place->>Back: create_placement_group(PlacementGroupModel)
    Back-->>Place: PlacementGroupProvisioningData
    Place-->>Pipe: placement_group_model
    Pipe->>Back: provision_instance(instance_offer, placement_group)
    Back-->>Pipe: InstanceModel (Status: RUNNING)
```

**Sources:**
*   [src/dstack/_internal/server/services/placement.py:121-138]()
*   [src/dstack/_internal/server/app.py:23-24]()
*   [src/dstack/api/server/__init__.py:108-109]()

## Observability and Monitoring
The server integrates several observability tools:
*   **OpenTelemetry**: Supports traces, metrics, and logs. `FastAPIInstrumentor` and `SQLAlchemyInstrumentor` are used to track request and database performance [src/dstack/_internal/server/utils/otel/utils.py:104-108]().
*   **Prometheus**: Metrics are exposed via the `/metrics` endpoint [src/dstack/_internal/server/utils/otel/utils.py:79-83]().
*   **Sentry**: Used for error tracking and performance profiling [src/dstack/_internal/server/app.py:109-118]().

**Sources:**
*   [src/dstack/_internal/server/utils/otel/utils.py:49-60]()
*   [src/dstack/_internal/server/settings.py:122-142]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mkdocs/docs/concepts/gateways.md](mkdocs/docs/concepts/gateways.md)
- [src/dstack/_internal/cli/commands/run.py](src/dstack/_internal/cli/commands/run.py)
- [src/dstack/_internal/cli/services/configurators/run.py](src/dstack/_internal/cli/services/configurators/run.py)
- [src/dstack/_internal/cli/utils/gateway.py](src/dstack/_internal/cli/utils/gateway.py)
- [src/dstack/_internal/cli/utils/run.py](src/dstack/_internal/cli/utils/run.py)
- [src/dstack/_internal/core/compatibility/runs.py](src/dstack/_internal/core/compatibility/runs.py)
- [src/dstack/_internal/core/models/configurations.py](src/dstack/_internal/core/models/configurations.py)
- [src/dstack/_internal/core/models/fleets.py](src/dstack/_internal/core/models/fleets.py)
- [src/dstack/_internal/core/models/gateways.py](src/dstack/_internal/core/models/gateways.py)
- [src/dstack/_internal/core/models/profiles.py](src/dstack/_internal/core/models/profiles.py)
- [src/dstack/_internal/core/models/resources.py](src/dstack/_internal/core/models/resources.py)
- [src/dstack/_internal/core/models/runs.py](src/dstack/_internal/core/models/runs.py)
- [src/dstack/_internal/server/compatibility/gateways.py](src/dstack/_internal/server/compatibility/gateways.py)
- [src/dstack/_internal/server/models.py](src/dstack/_internal/server/models.py)
- [src/dstack/_internal/server/services/fleets.py](src/dstack/_internal/server/services/fleets.py)
- [src/dstack/_internal/server/services/gateways/__init__.py](src/dstack/_internal/server/services/gateways/__init__.py)
- [src/dstack/_internal/server/services/instances.py](src/dstack/_internal/server/services/instances.py)
- [src/dstack/_internal/server/services/jobs/__init__.py](src/dstack/_internal/server/services/jobs/__init__.py)
- [src/dstack/_internal/server/services/jobs/configurators/base.py](src/dstack/_internal/server/services/jobs/configurators/base.py)
- [src/dstack/_internal/server/services/jobs/configurators/dev.py](src/dstack/_internal/server/services/jobs/configurators/dev.py)
- [src/dstack/_internal/server/services/jobs/configurators/service.py](src/dstack/_internal/server/services/jobs/configurators/service.py)
- [src/dstack/_internal/server/services/jobs/configurators/task.py](src/dstack/_internal/server/services/jobs/configurators/task.py)
- [src/dstack/_internal/server/testing/common.py](src/dstack/_internal/server/testing/common.py)
- [src/dstack/api/_public/runs.py](src/dstack/api/_public/runs.py)
- [src/tests/_internal/cli/services/configurators/test_run.py](src/tests/_internal/cli/services/configurators/test_run.py)
- [src/tests/_internal/core/models/test_configurations.py](src/tests/_internal/core/models/test_configurations.py)
- [src/tests/_internal/core/models/test_resources.py](src/tests/_internal/core/models/test_resources.py)
- [src/tests/_internal/server/compatibility/test_gateways.py](src/tests/_internal/server/compatibility/test_gateways.py)
- [src/tests/_internal/server/routers/test_fleets.py](src/tests/_internal/server/routers/test_fleets.py)
- [src/tests/_internal/server/routers/test_gateways.py](src/tests/_internal/server/routers/test_gateways.py)
- [src/tests/_internal/server/routers/test_runs.py](src/tests/_internal/server/routers/test_runs.py)
- [src/tests/_internal/server/services/jobs/configurators/test_service.py](src/tests/_internal/server/services/jobs/configurators/test_service.py)
- [src/tests/_internal/server/services/jobs/configurators/test_task.py](src/tests/_internal/server/services/jobs/configurators/test_task.py)
- [src/tests/_internal/server/services/test_instances.py](src/tests/_internal/server/services/test_instances.py)

</details>



This document explains the fundamental concepts in dstack: **runs**, **jobs**, **run configuration types** (dev environments, tasks, services), **fleets**, **volumes**, and **gateways**. These concepts form the building blocks for understanding how dstack orchestrates GPU workloads.

For information about backend configuration and multi-cloud support, see the Backends documentation (page 3). For details on the server architecture and background task processing, see Server (page 2).

---

## Runs and Jobs

A **run** is the top-level execution unit in dstack. When you execute `dstack apply`, you create a run. Each run is defined by a **run configuration** (specified in `.dstack.yml` files or CLI arguments) and results in one or more **jobs** being created and executed.

### Relationship Between Runs and Jobs

```mermaid
graph TB
    User["User executes<br/>'dstack apply'"]
    Config["AnyRunConfiguration<br/>(Task/Service/DevEnv)"]
    RunSpec["RunSpec"]
    Run["Run<br/>(RunModel in DB)"]
    Job1["Job 1<br/>(JobModel)"]
    Job2["Job 2<br/>(JobModel)"]
    JobN["Job N<br/>(JobModel)"]
    Instance1["InstanceModel"]
    Instance2["InstanceModel"]
    InstanceN["InstanceModel"]
    
    User --> Config
    Config --> RunSpec
    RunSpec --> Run
    Run --> Job1
    Run --> Job2
    Run --> JobN
    Job1 --> Instance1
    Job2 --> Instance2
    JobN --> InstanceN
    
    Job1 -.->|contains| JobSpec1["JobSpec<br/>JobProvisioningData<br/>JobRuntimeData"]
    Job2 -.->|contains| JobSpec2["JobSpec<br/>JobProvisioningData<br/>JobRuntimeData"]
```

**Sources:** [src/dstack/_internal/core/models/runs.py:402-466](), [src/dstack/_internal/core/models/configurations.py:77-80](), [src/dstack/_internal/server/models.py:414-497]()

### Run Data Model

A run is represented by the `RunModel` database entity and the `Run` core model:

| Database Field | Type | Description |
|---------------|------|-------------|
| `id` | UUID | Unique run identifier |
| `run_name` | String | User-visible run name |
| `status` | RunStatus | Current status (SUBMITTED, PENDING, RUNNING, etc.) |
| `run_spec` | JSON | Serialized `RunSpec` with configuration |
| `deployment_num` | Integer | Incremented on each update |
| `desired_replica_count` | Integer | Target number of replicas (for services) |
| `jobs` | Relationship | One-to-many relationship with `JobModel` |

**Sources:** [src/dstack/_internal/server/models.py:414-437](), [src/dstack/_internal/core/models/runs.py:442-469]()

### Job Data Model

A job represents a single unit of work within a run. For single-node runs, there is one job. For distributed runs (multi-node tasks or service replicas), there are multiple jobs.

| Database Field | Type | Description |
|---------------|------|-------------|
| `id` | UUID | Unique job identifier |
| `job_num` | Integer | Job index within replica (0-based) |
| `replica_num` | Integer | Replica index (0-based) |
| `submission_num` | Integer | Retry attempt number |
| `deployment_num` | Integer | Deployment version from run |
| `status` | JobStatus | Current status (SUBMITTED, PROVISIONING, RUNNING, etc.) |
| `job_spec_data` | JSON | Serialized `JobSpec` |
| `job_provisioning_data` | JSON | Serialized `JobProvisioningData` (instance info) |
| `job_runtime_data` | JSON | Serialized `JobRuntimeData` (runtime constraints) |
| `instance_id` | UUID | Foreign key to `InstanceModel` |

**Sources:** [src/dstack/_internal/server/models.py:498-545](), [src/dstack/_internal/core/models/runs.py:248-285]()

### Run and Job Status Lifecycles

```mermaid
stateDiagram-v2
    [*] --> SUBMITTED: dstack apply
    SUBMITTED --> PENDING: scheduled tasks
    SUBMITTED --> PROVISIONING: job provisioning starts
    PENDING --> PROVISIONING: scheduled trigger
    PROVISIONING --> RUNNING: all jobs running
    RUNNING --> TERMINATING: stop/abort/error
    TERMINATING --> TERMINATED: cleanup complete
    TERMINATING --> FAILED: error during termination
    TERMINATING --> DONE: successful completion
    TERMINATED --> [*]
    FAILED --> [*]
    DONE --> [*]
    
    note right of SUBMITTED
        RunStatus enum values
        from runs.py
    end note
```

**Sources:** [src/dstack/_internal/core/models/runs.py:45-47](), [src/dstack/_internal/core/models/runs.py:62-72](), [src/dstack/_internal/core/models/runs.py:91-98]()

### Key Job Components

Each `Job` contains three critical components defined in `src/dstack/_internal/core/models/runs.py`:

1. **JobSpec**: Defines what to execute
   - Commands to run
   - Docker image name
   - Environment variables (`env`)
   - Resource requirements (`Requirements`)
   - Volume mounts (`MountPoint`)
   - Repository data (`AnyRunRepoData`)

2. **JobProvisioningData**: Information about the provisioned instance
   - `BackendType`
   - Instance type and ID
   - Hostname and IP addresses
   - SSH connection parameters (`SSHConnectionParams`)
   - Price and region

3. **JobRuntimeData**: Runtime constraints and mappings
   - `NetworkMode`
   - CPU/GPU/memory limits
   - Port mappings (`AppSpec`)
   - Volume names

**Sources:** [src/dstack/_internal/core/models/runs.py:248-285](), [src/dstack/_internal/core/models/runs.py:287-319](), [src/dstack/_internal/core/models/runs.py:321-346]()

---

## Run Configuration Types

dstack supports three types of run configurations defined by `RunConfigurationType`:

```mermaid
graph LR
    subgraph "Run Configuration Types"
        DevEnv["dev-environment<br/>DevEnvironmentConfiguration"]
        Task["task<br/>TaskConfiguration"]
        Service["service<br/>ServiceConfiguration"]
    end
    
    subgraph "Use Cases"
        DevEnv --> IDE["Interactive development<br/>with IDE connection"]
        Task --> Batch["Batch jobs<br/>Training<br/>Distributed tasks"]
        Service --> Deploy["Model deployment<br/>Web apps<br/>Auto-scaling endpoints"]
    end
    
    subgraph "Characteristics"
        IDE --> Interactive["Interactive<br/>Long-running<br/>SSH/VS Code access"]
        Batch --> Finite["Finite duration<br/>Exit on completion<br/>Single or multi-node"]
        Deploy --> Persistent["Always-on<br/>Load balanced<br/>Gateway integration"]
    end
```

**Sources:** [src/dstack/_internal/core/models/configurations.py:77-80]()

### Dev Environments

Dev environments enable interactive development by connecting your local IDE to a remote GPU instance.

**Configuration Class:** `DevEnvironmentConfiguration`

**Key Properties:**
- `ide`: IDE type (vscode, ssh, jupyter, etc.)
- `python`: Python version to configure (`PythonVersion`)
- `init`: Initialization commands
- `setup`: Setup commands before IDE starts
- `inactivity_duration`: Auto-terminate after period of inactivity

**Generated Commands:**
The `DevEnvironmentJobConfigurator` generates commands to set up a Python environment and keep the container running. For example, when `docker=False`, it creates a virtual environment using `uv`:

```bash
uv venv -q --prompt dstack -p 3.13 --seed /dstack/venv
. /dstack/venv/bin/activate
uv pip install -q --no-cache-dir ipykernel
tail -f /dev/null  # Keep container alive
```

**Sources:** [src/dstack/_internal/core/models/configurations.py:595-662](), [src/tests/_internal/server/routers/test_runs.py:131-157]()

### Tasks

Tasks are for running batch jobs, training scripts, or any finite-duration workload.

**Configuration Class:** `TaskConfiguration`

**Key Properties:**
- `commands`: Commands to execute
- `nodes`: Number of nodes for distributed training (default: 1)
- `replicas`: Number of replicas for parallel tasks (default: 1)
- `schedule`: Optional `Schedule` (cron) for periodic execution

**Multi-node Execution:**
When `nodes > 1`, the `TaskJobConfigurator` creates multiple jobs (one per node) and sets up cluster environment variables such as `DSTACK_NODES_NUM`, `DSTACK_NODE_RANK`, and `DSTACK_MASTER_NODE_IP`.

**Sources:** [src/dstack/_internal/core/models/configurations.py:672-775](), [src/dstack/_internal/server/services/jobs/configurators/task.py:49-55]()

### Services

Services deploy long-running applications with auto-scaling, load balancing, and gateway integration.

**Configuration Class:** `ServiceConfiguration`

**Key Properties:**
- `port`: Container port to expose
- `model`: Optional `AnyModel` for OpenAI-compatible endpoint registration
- `scaling`: `ScalingSpec` for auto-scaling (min/max replicas)
- `router`: Optional `ReplicaGroupRouterConfig` for disaggregated deployments

**Service-Specific Features:**
1. **Model Registration**: If `model` is specified (e.g., `OpenAIChatModel`), the service is registered as an OpenAI-compatible endpoint.
2. **Auto-scaling**: Managed via `ScalingSpec` based on metrics like requests-per-second.
3. **Health Probes**: Defined via `ProbeSpec` to determine service readiness.

**Sources:** [src/dstack/_internal/core/models/configurations.py:821-967](), [src/dstack/_internal/core/models/runs.py:32-33]()

---

## Fleets

Fleets manage pools of instances that can be reused across multiple runs. They serve two purposes:
1. Instance pool for run scheduling.
2. Template for provisioning new instances.

```mermaid
graph TB
    subgraph "Fleet Types"
        Standard["Standard Fleet<br/>FleetModel<br/>instances provisioned<br/>via backends"]
        SSH["SSH Fleet<br/>FleetModel<br/>spec.ssh_config<br/>on-prem servers"]
    end
    
    subgraph "Fleet Properties"
        Standard --> Config["FleetConfiguration<br/>name<br/>nodes<br/>placement<br/>env"]
        SSH --> SSHConfig["SSHParams<br/>hosts<br/>network<br/>user"]
    end
    
    subgraph "Instance Pool"
        Config --> Pool["Instance Pool"]
        SSHConfig --> Pool
        Pool --> Idle["IDLE instances<br/>available for runs"]
        Pool --> Busy["BUSY instances<br/>running jobs"]
        Pool --> Terminated["TERMINATED instances"]
    end
```

**Sources:** [src/dstack/_internal/core/models/fleets.py:1-264](), [src/dstack/_internal/server/models.py:293-326]()

### Fleet Configuration

A `FleetSpec` defines how instances should be provisioned:

| Field | Type | Description |
|-------|------|-------------|
| `name` | String | Fleet name |
| `nodes` | `FleetNodesSpec` | Min/max instance count |
| `placement` | `InstanceGroupPlacement` | Cluster or spread placement strategy |
| `resources` | `ResourcesSpec` | CPU/GPU/memory requirements |
| `ssh_config` | `SSHParams` | For SSH fleets only |

**Sources:** [src/dstack/_internal/core/models/fleets.py:133-172]()

---

## Volumes

Volumes provide persistent storage that survives instance termination.

```mermaid
graph LR
    subgraph "Volume Types"
        Native["Native Volume<br/>VolumeModel<br/>volume_id != None<br/>provisioned by backend"]
        Registered["Registered Volume<br/>VolumeModel<br/>external_id != None<br/>existing cloud volume"]
    end
    
    subgraph "Volume Lifecycle"
        Native --> Submitted["SUBMITTED"]
        Registered --> Submitted
        Submitted --> Provisioning["PROVISIONING"]
        Provisioning --> Active["ACTIVE"]
    end
```

**Sources:** [src/dstack/_internal/core/models/volumes.py:1-261](), [src/dstack/_internal/server/models.py:718-767]()

### Volume Configuration

dstack supports multiple volume configuration types, including `VolumeConfiguration` (cloud volumes) and `KubernetesVolumeConfiguration`.

| Field | Type | Description |
|-------|------|-------------|
| `name` | String | Volume name |
| `backend` | `BackendType` | Backend to provision on |
| `size` | `Memory` | Volume size |
| `volume_id` | String | Cloud provider volume ID |

**Sources:** [src/dstack/_internal/core/models/volumes.py:88-136](), [src/dstack/_internal/core/models/volumes.py:36-43]()

---

## Gateways

Gateways provide HTTP/HTTPS endpoints with load balancing for services.

```mermaid
graph TB
    subgraph "Gateway Components"
        Gateway["Gateway<br/>GatewayModel"]
        Compute["Gateway Compute<br/>GatewayComputeModel<br/>(nginx instance)"]
        Service["Service<br/>ServiceModel"]
    end
    
    subgraph "Gateway Types"
        Gateway --> External["External Gateway<br/>wildcard_domain<br/>public endpoint"]
        Gateway --> Internal["Private Gateway<br/>VPC internal"]
    end
```

**Sources:** [src/dstack/_internal/core/models/gateways.py:1-218](), [src/dstack/_internal/server/models.py:634-687]()

### Gateway Configuration

A `GatewayConfiguration` defines the gateway's properties:

| Field | Type | Description |
|-------|------|-------------|
| `name` | String | Gateway name |
| `backend` | `BackendType` | Backend for provisioning |
| `domain` | String | Custom domain |
| `replicas` | Integer | Number of gateway replicas |
| `certificate` | `LetsEncryptGatewayCertificate` | SSL certificate configuration |

**Sources:** [src/dstack/_internal/core/models/gateways.py:60-94](), [src/dstack/_internal/core/models/gateways.py:45]()

---

## Plan-Apply Workflow

The plan-apply pattern allows users to review resource allocation before execution. This is implemented in the CLI via `BaseRunConfigurator`.

```mermaid
sequenceDiagram
    participant User
    participant CLI["BaseRunConfigurator"]
    participant Server["RunsAPIClient"]
    
    User->>CLI: dstack apply
    CLI->>Server: get_run_plan()
    Server-->>CLI: RunPlan
    CLI->>User: print_run_plan()
    User->>CLI: Confirm (y/n)
    CLI->>Server: apply_run_plan()
    Server-->>CLI: Run
```

**Sources:** [src/dstack/_internal/cli/services/configurators/run.py:91-108](), [src/dstack/_internal/cli/services/configurators/run.py:140-149]()

### RunPlan Structure

A `RunPlan` contains:
- `run_spec`: User's configuration.
- `job_plans`: List of `JobPlan` objects containing sorted `InstanceOfferWithAvailability`.
- `current_resource`: Existing `Run` if updating.
- `action`: `ApplyAction` (CREATE, UPDATE, or NO_CHANGE).

**Sources:** [src/dstack/_internal/core/models/runs.py:471-516](), [src/dstack/_internal/core/models/common.py:16]()

---

# Page: User Workflow

# User Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mkdocs.yml](mkdocs.yml)
- [src/dstack/_internal/cli/commands/apply.py](src/dstack/_internal/cli/commands/apply.py)
- [src/dstack/_internal/cli/services/configurators/base.py](src/dstack/_internal/cli/services/configurators/base.py)
- [src/dstack/_internal/cli/services/configurators/fleet.py](src/dstack/_internal/cli/services/configurators/fleet.py)
- [src/dstack/_internal/cli/services/configurators/gateway.py](src/dstack/_internal/cli/services/configurators/gateway.py)
- [src/dstack/_internal/cli/services/configurators/run.py](src/dstack/_internal/cli/services/configurators/run.py)
- [src/dstack/_internal/cli/services/configurators/volume.py](src/dstack/_internal/cli/services/configurators/volume.py)
- [src/dstack/_internal/cli/utils/run.py](src/dstack/_internal/cli/utils/run.py)
- [src/dstack/_internal/cli/utils/volume.py](src/dstack/_internal/cli/utils/volume.py)
- [src/dstack/_internal/core/compatibility/runs.py](src/dstack/_internal/core/compatibility/runs.py)
- [src/dstack/_internal/core/models/configurations.py](src/dstack/_internal/core/models/configurations.py)
- [src/dstack/_internal/core/models/runs.py](src/dstack/_internal/core/models/runs.py)
- [src/dstack/_internal/server/services/jobs/configurators/base.py](src/dstack/_internal/server/services/jobs/configurators/base.py)
- [src/dstack/_internal/server/services/jobs/configurators/dev.py](src/dstack/_internal/server/services/jobs/configurators/dev.py)
- [src/dstack/_internal/server/services/jobs/configurators/service.py](src/dstack/_internal/server/services/jobs/configurators/service.py)
- [src/dstack/_internal/server/services/jobs/configurators/task.py](src/dstack/_internal/server/services/jobs/configurators/task.py)
- [src/dstack/api/_public/runs.py](src/dstack/api/_public/runs.py)
- [src/tests/_internal/cli/services/configurators/test_run.py](src/tests/_internal/cli/services/configurators/test_run.py)
- [src/tests/_internal/core/models/test_configurations.py](src/tests/_internal/core/models/test_configurations.py)
- [src/tests/_internal/server/routers/test_runs.py](src/tests/_internal/server/routers/test_runs.py)
- [src/tests/_internal/server/services/jobs/configurators/test_service.py](src/tests/_internal/server/services/jobs/configurators/test_service.py)
- [src/tests/_internal/server/services/jobs/configurators/test_task.py](src/tests/_internal/server/services/jobs/configurators/test_task.py)

</details>



This page documents the typical workflow for users interacting with `dstack`, explaining how to initialize repositories, create and apply configurations, and manage the lifecycle of different types of workloads.

## Workflow Overview

The `dstack` workflow follows a "plan-apply" pattern similar to Infrastructure-as-Code (IaC) tools.

```mermaid
graph LR
    subgraph "Local Space"
    Init["dstack init\n(Initialize Repo)"] --> Config["Edit YAML\n(.dstack.yml)"]
    Config --> Apply["dstack apply\n(Plan-Apply)"]
    end

    subgraph "Server Space"
    Apply --> Plan["GetPlan\n(API call)"]
    Plan --> Confirm["User Confirmation"]
    Confirm --> Execute["ApplyPlan\n(Submission)"]
    end

    subgraph "Execution Space"
    Execute --> Provision["Instance Provisioning"]
    Provision --> Run["Job Execution\n(Runner/Shim)"]
    end
```

Sources: [src/dstack/_internal/cli/commands/apply.py:90-131](), [src/dstack/_internal/cli/services/configurators/run.py:91-108]()

## Repository Initialization

Before applying configurations, the local directory must be initialized. This registers the local code with the `dstack` server.

*   **Command**: `dstack init`
*   **Entity**: `Repo` [src/dstack/_internal/core/models/repos/base.py:61-61]()
*   **Implementation**: The CLI detects if the current directory is a Git repository or initializes a "virtual" repository if not.

Sources: [src/dstack/_internal/cli/services/repos.py:25-31](), [src/dstack/_internal/cli/services/configurators/run.py:135-137]()

## The Plan-Apply Pattern

The core of the user journey is the `dstack apply` command. It is handled by the `BaseApplyConfigurator` class and its subclasses.

### 1. Planning (`get_plan`)
The CLI sends the local configuration to the server via `self.api.runs.get_run_plan`. The server responds with a `RunPlan`, which includes:
*   **Offers**: Available instance types from configured backends (AWS, GCP, etc.) [src/dstack/_internal/core/models/runs.py:33-33]().
*   **Action**: Whether the resource will be created, updated, or recreated (`ApplyAction`) [src/dstack/_internal/core/models/common.py:16-16]().

### 2. User Confirmation
The CLI renders the plan using `print_run_plan` [src/dstack/_internal/cli/utils/run.py:65-141](). It shows resource requirements, spot policies, and price estimates.

### 3. Execution (`apply_plan`)
Once confirmed, the CLI calls `self.api.runs.apply_run_plan`. The server then transitions the `Run` into the `SUBMITTED` state.

```mermaid
sequenceDiagram
    participant U as User (CLI)
    participant C as Configurator
    participant S as Server (API)
    participant B as Backend (Cloud)

    U->>C: dstack apply -f task.yml
    C->>S: POST /runs/get_plan (RunSpec)
    S-->>C: Return RunPlan (Offers + Action)
    C->>U: Display Plan & Offers
    U->>C: Confirm (Yes)
    C->>S: POST /runs/apply_plan (ApplyRunPlanInput)
    S->>B: Provision Instance
    S-->>C: Return RunModel
    C->>U: Stream Logs (Attach)
```

Sources: [src/dstack/_internal/cli/services/configurators/run.py:152-190](), [src/dstack/_internal/cli/utils/run.py:65-156]()

## Configuration and Resource Lifecycle

`dstack` handles several resource types, each with a specialized configurator in `src/dstack/_internal/cli/services/configurators/`.

| Resource Type | Configurator Class | Data Model |
| :--- | :--- | :--- |
| **Run** (Task/Dev/Service) | `BaseRunConfigurator` | `AnyRunConfiguration` |
| **Fleet** | `FleetConfigurator` | `FleetConfiguration` |
| **Volume** | `VolumeConfigurator` | `VolumeConfiguration` |
| **Gateway** | `GatewayConfigurator` | `GatewayConfiguration` |

Sources: [src/dstack/_internal/cli/services/configurators/run.py:87-90](), [src/dstack/_internal/cli/services/configurators/fleet.py:47-48](), [src/dstack/_internal/cli/services/configurators/gateway.py:37-38]()

### Run Lifecycle States
A `Run` (and its associated `Job`) moves through several statuses:
1.  **PENDING**: Waiting for resources or schedule.
2.  **SUBMITTED**: Accepted by the server, waiting for provisioning.
3.  **PROVISIONING**: Backend is creating the instance.
4.  **RUNNING**: The `dstack-runner` has started execution.
5.  **TERMINATED/DONE/FAILED**: Terminal states.

Sources: [src/dstack/_internal/core/models/runs.py:62-71](), [src/dstack/_internal/cli/utils/run.py:199-207]()

## Workflow by Configuration Type

### Dev Environments
Users typically apply a `dev-environment` configuration to get a remote IDE. The `DevEnvironmentConfiguration` includes `ide` (e.g., `vscode`) and `python` version [src/tests/_internal/server/routers/test_runs.py:165-177]().
*   **Data Flow**: The server configures the job to output a `vscode://` or SSH connection string in the logs [src/tests/_internal/server/routers/test_runs.py:121-125]().

### Services
Services are long-running applications.
*   **Scaling**: Uses `ScalingSpec` to manage replicas [src/tests/_internal/server/routers/test_runs.py:21-21]().
*   **Probes**: The server uses `ProbeSpec` to check if the service is healthy before routing traffic [src/dstack/_internal/server/services/jobs/configurators/base.py:45-45]().

### Fleets
Fleets represent pools of instances.
*   **Workflow**: `FleetConfigurator` manages the lifecycle of `FleetSpec` [src/dstack/_internal/cli/services/configurators/fleet.py:59-63]().
*   **Re-creation**: If a configuration change cannot be updated in-place, the CLI warns the user and handles the `delete` -> `create` sequence [src/dstack/_internal/cli/services/configurators/fleet.py:103-115]().

## System Entity Mapping

This diagram maps Natural Language concepts to the specific Code Entities that implement them.

```mermaid
graph TD
    subgraph "Natural Language Space"
    NL_Plan["'What will dstack do?'"]
    NL_Apply["'Run my code'"]
    NL_Task["'A batch job'"]
    NL_Env["'Environment variables'"]
    end

    subgraph "Code Entity Space"
    NL_Plan -->|Implemented by| CE_Plan["RunPlan\n(src/dstack/_internal/core/models/runs.py)"]
    NL_Apply -->|Executed by| CE_Apply["BaseRunConfigurator.apply_plan\n(src/dstack/_internal/cli/services/configurators/run.py)"]
    NL_Task -->|Defined by| CE_Task["TaskConfiguration\n(src/dstack/_internal/core/models/configurations.py)"]
    NL_Env -->|Handled by| CE_Env["ApplyEnvVarsConfiguratorMixin\n(src/dstack/_internal/cli/services/configurators/base.py)"]
    end
```

Sources: [src/dstack/_internal/cli/services/configurators/run.py:152-160](), [src/dstack/_internal/core/models/configurations.py:79-79](), [src/dstack/_internal/core/models/runs.py:64-64]()

## Execution Environment Details

When a job starts, the `JobConfigurator` prepares the `JobSpec`. This includes:
*   **Image Resolution**: Selecting the base Docker image (e.g., `dstackai/base`) based on `nvcc` or `python` requirements [src/dstack/_internal/server/services/jobs/configurators/base.py:85-94]().
*   **Repository Setup**: Handling `RepoSpec` to clone Git repositories or upload local code [src/dstack/_internal/core/models/configurations.py:123-168]().
*   **Command Wrapping**: Commands are often wrapped in a shell (e.g., `/bin/bash -i -c`) to ensure environment variables and profiles are loaded [src/tests/_internal/server/routers/test_runs.py:131-157]().

Sources: [src/dstack/_internal/server/services/jobs/configurators/base.py:169-200](), [src/dstack/_internal/server/services/jobs/configurators/base.py:202-209]()

---

# Page: Server

# Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mkdocs/docs/concepts/gateways.md](mkdocs/docs/concepts/gateways.md)
- [mkdocs/docs/concepts/metrics.md](mkdocs/docs/concepts/metrics.md)
- [mkdocs/docs/guides/server-deployment.md](mkdocs/docs/guides/server-deployment.md)
- [mkdocs/docs/reference/env.md](mkdocs/docs/reference/env.md)
- [src/dstack/_internal/cli/utils/gateway.py](src/dstack/_internal/cli/utils/gateway.py)
- [src/dstack/_internal/core/models/gateways.py](src/dstack/_internal/core/models/gateways.py)
- [src/dstack/_internal/server/app.py](src/dstack/_internal/server/app.py)
- [src/dstack/_internal/server/compatibility/gateways.py](src/dstack/_internal/server/compatibility/gateways.py)
- [src/dstack/_internal/server/identity.py](src/dstack/_internal/server/identity.py)
- [src/dstack/_internal/server/models.py](src/dstack/_internal/server/models.py)
- [src/dstack/_internal/server/services/gateways/__init__.py](src/dstack/_internal/server/services/gateways/__init__.py)
- [src/dstack/_internal/server/services/jobs/__init__.py](src/dstack/_internal/server/services/jobs/__init__.py)
- [src/dstack/_internal/server/services/prometheus/__init__.py](src/dstack/_internal/server/services/prometheus/__init__.py)
- [src/dstack/_internal/server/services/prometheus/client_metrics.py](src/dstack/_internal/server/services/prometheus/client_metrics.py)
- [src/dstack/_internal/server/settings.py](src/dstack/_internal/server/settings.py)
- [src/dstack/_internal/server/testing/common.py](src/dstack/_internal/server/testing/common.py)
- [src/dstack/_internal/server/utils/otel/utils.py](src/dstack/_internal/server/utils/otel/utils.py)
- [src/dstack/api/server/__init__.py](src/dstack/api/server/__init__.py)
- [src/tests/_internal/server/compatibility/test_gateways.py](src/tests/_internal/server/compatibility/test_gateways.py)
- [src/tests/_internal/server/routers/test_gateways.py](src/tests/_internal/server/routers/test_gateways.py)
- [src/tests/_internal/server/utils/test_tracing.py](src/tests/_internal/server/utils/test_tracing.py)

</details>



The `dstack` server is the central orchestration component of the platform, responsible for managing workloads across different cloud providers and on-premises infrastructure. It handles API requests from clients, provisions compute resources through various backends, manages runs and jobs, and monitors the health of instances.

## Architecture Overview

The server is built using **FastAPI** and utilizes **SQLAlchemy** for database interactions. It follows a service-oriented architecture where routers handle HTTP logic and delegate business logic to a dedicated services layer.

```mermaid
graph TB
    subgraph "Server Components [src/dstack/_internal/server]"
        app["FastAPI Application\n(app.py)"]
        routers["Routers\n(routers/)"]
        services["Services Layer\n(services/)"]
        models["SQLAlchemy Models\n(models.py)"]
        bg["Background Tasks\n(background/)"]
    end

    subgraph "Storage & Config"
        db[("Database\n(SQLite/Postgres)")]
        conf["config.yml\n(ServerConfigManager)"]
    end

    subgraph "External"
        client["dstack CLI/SDK\n(APIClient)"]
        backends["Cloud Backends\n(AWS, GCP, etc.)"]
        runners["Runner/Shim\n(on Instances)"]
    end

    client -->|"HTTP API"| routers
    routers --> services
    services --> models
    models --> db
    services -->|"Provision"| backends
    bg -->|"Orchestrate"| services
    runners <-->|"Heartbeats/Logs"| services
    app -->|"Load"| conf
```

**Sources:**
- [src/dstack/_internal/server/app.py:88-103]() (FastAPI app creation)
- [src/dstack/_internal/server/models.py:200-203]() (SQLAlchemy Base)
- [src/dstack/_internal/server/services/config.py:53-54]() (`ServerConfigManager` definition)

## Server Lifecycle

The server follows a managed lifecycle using FastAPI's lifespan mechanism, ensuring database migrations and background processors are initialized before accepting traffic.

```mermaid
sequenceDiagram
    participant OS as Operating System
    participant App as FastAPI App
    participant DB as Database (Alembic)
    participant CM as ServerConfigManager
    participant BG as Background Tasks

    OS->>App: Start (dstack server)
    App->>DB: migrate()
    App->>CM: load_config()
    App->>CM: apply_encryption()
    App->>CM: apply_config()
    App->>BG: start_scheduled_tasks()
    App->>BG: start_pipeline_tasks()
    Note over App: Listening on DSTACK_SERVER_PORT
    App->>OS: Ready
```

**Sources:**
- [src/dstack/_internal/server/app.py:107-175]() (Lifespan implementation)
- [src/dstack/_internal/server/app.py:121-121]() (Database migration call)
- [src/dstack/_internal/server/app.py:131-157]() (Config application)

## Core Components

The following sections provide a high-level overview of the server's subsystems. For technical details, follow the links to the respective child pages.

### Server Configuration
The server is configured via `config.yml` (located in `DSTACK_SERVER_DIR`) and environment variables. It supports multi-replica deployments when using PostgreSQL and handles sensitive data through an internal encryption layer.
*For details, see [Server Configuration](#2.1).*

### FastAPI Application
The API layer defines the interface for the CLI and Web UI. It includes routers for projects, runs, backends, gateways, and more. It also manages authentication via `Bearer` tokens and ensures client-server version compatibility.
*For details, see [FastAPI Application](#2.2).*

### Run and Job Orchestration
This is the "brain" of the server. It translates high-level `RunSpec` (from `dstack.yml`) into executable `JobSpec` objects. It manages the planning phase, where the server determines the best instance offers across configured backends.
*For details, see [Run and Job Orchestration](#2.3).*

### Job Processing Pipeline
The server uses a background pipeline to transition jobs through states (e.g., `SUBMITTED` -> `PROVISIONING` -> `RUNNING`). This system handles the coordination between the server and the `runner` executing on the instance.
*For details, see [Job Processing Pipeline](#2.4).*

### Instance Lifecycle Management
The server manages the full lifecycle of cloud VMs and on-premise servers. This includes provisioning via backend-specific APIs, health checks, and automatic termination based on idle policies.
*For details, see [Instance Lifecycle Management](#2.5).*

### Background Tasks System
Beyond the job pipeline, the server runs several background tasks for system maintenance, such as event TTL cleanup, instance health probing, and gateway connection pooling.
*For details, see [Background Tasks System](#2.6).*

### Services Layer
The services layer ([src/dstack/_internal/server/services/]()) encapsulates the business logic for every resource type. It abstracts database operations and provides a consistent internal API for routers and background tasks.
*For details, see [Services Layer](#2.7).*

## Data Persistence

The server supports two database dialects: **SQLite** (default for local use) and **PostgreSQL** (recommended for production).

| Entity | Code Model | Table Name |
| :--- | :--- | :--- |
| **Run** | `RunModel` | `runs` |
| **Job** | `JobModel` | `jobs` |
| **Instance** | `InstanceModel` | `instances` |
| **Gateway** | `GatewayModel` | `gateways` |
| **Project** | `ProjectModel` | `projects` |
| **User** | `UserModel` | `users` |

**Sources:**
- [src/dstack/_internal/server/models.py:200-210]() (Base models)
- [src/dstack/_internal/server/settings.py:24-26]() (Database URL configuration)

## Observability

The server includes built-in support for:
- **OpenTelemetry**: Tracing, metrics, and logs export.
- **Sentry**: Error tracking and performance monitoring.
- **Prometheus**: A `/metrics` endpoint for scraping server and workload metrics.

**Sources:**
- [src/dstack/_internal/server/app.py:98-102]() (OTel configuration)
- [src/dstack/_internal/server/app.py:109-118]() (Sentry initialization)
- [src/dstack/_internal/server/services/prometheus/client_metrics.py:1-10]() (Prometheus metrics)

**Sources:**
- [src/dstack/_internal/server/app.py:1-200]()
- [src/dstack/_internal/server/settings.py:1-150]()
- [src/dstack/_internal/server/models.py:1-250]()

---

# Page: Server Configuration

# Server Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mkdocs/docs/concepts/metrics.md](mkdocs/docs/concepts/metrics.md)
- [mkdocs/docs/guides/server-deployment.md](mkdocs/docs/guides/server-deployment.md)
- [mkdocs/docs/reference/env.md](mkdocs/docs/reference/env.md)
- [src/dstack/_internal/core/backends/configurators.py](src/dstack/_internal/core/backends/configurators.py)
- [src/dstack/_internal/core/backends/models.py](src/dstack/_internal/core/backends/models.py)
- [src/dstack/_internal/core/models/backends/__init__.py](src/dstack/_internal/core/models/backends/__init__.py)
- [src/dstack/_internal/core/models/backends/base.py](src/dstack/_internal/core/models/backends/base.py)
- [src/dstack/_internal/server/app.py](src/dstack/_internal/server/app.py)
- [src/dstack/_internal/server/identity.py](src/dstack/_internal/server/identity.py)
- [src/dstack/_internal/server/migrations/env.py](src/dstack/_internal/server/migrations/env.py)
- [src/dstack/_internal/server/migrations/versions/2026/02_18_1122_a8ed24fd7f90_add_pipeline_indexes_for_compute_and_.py](src/dstack/_internal/server/migrations/versions/2026/02_18_1122_a8ed24fd7f90_add_pipeline_indexes_for_compute_and_.py)
- [src/dstack/_internal/server/routers/backends.py](src/dstack/_internal/server/routers/backends.py)
- [src/dstack/_internal/server/services/backends/__init__.py](src/dstack/_internal/server/services/backends/__init__.py)
- [src/dstack/_internal/server/services/config.py](src/dstack/_internal/server/services/config.py)
- [src/dstack/_internal/server/services/prometheus/__init__.py](src/dstack/_internal/server/services/prometheus/__init__.py)
- [src/dstack/_internal/server/services/prometheus/client_metrics.py](src/dstack/_internal/server/services/prometheus/client_metrics.py)
- [src/dstack/_internal/server/settings.py](src/dstack/_internal/server/settings.py)
- [src/dstack/_internal/server/utils/common.py](src/dstack/_internal/server/utils/common.py)
- [src/dstack/_internal/server/utils/otel/utils.py](src/dstack/_internal/server/utils/otel/utils.py)
- [src/dstack/api/server/__init__.py](src/dstack/api/server/__init__.py)
- [src/tests/_internal/server/routers/test_backends.py](src/tests/_internal/server/routers/test_backends.py)
- [src/tests/_internal/server/services/test_config.py](src/tests/_internal/server/services/test_config.py)
- [src/tests/_internal/server/test_migrations.py](src/tests/_internal/server/test_migrations.py)
- [src/tests/_internal/server/utils/test_tracing.py](src/tests/_internal/server/utils/test_tracing.py)

</details>



## Purpose and Scope

This page documents the server-side configuration system in dstack, which is managed through the `~/.dstack/server/config.yml` file. This configuration defines projects, backends, encryption keys, permissions, and plugins that control how the dstack server operates.

This page covers the structure and loading of server configuration, environment variables, and the initialization lifecycle. For information about backend implementations and provider-specific details, see [Backend Architecture](#3.1). For API endpoint handling, see [FastAPI Application](#2.2). For the services that use this configuration, see [Services Layer](#2.7).

---

## Configuration File and Environment

The server configuration file is located at `~/.dstack/server/config.yml` by default. This path is resolved from `DSTACK_SERVER_DIR` or defaults to `~/.dstack/server/config.yml` [src/dstack/_internal/server/settings.py:15-19]().

### Core Server Settings
The server's behavior is heavily influenced by environment variables defined in `settings.py`.

| Variable | Default | Description |
|----------|---------|-------------|
| `DSTACK_SERVER_DIR` | `~/.dstack/server` | Root directory for server data and config. |
| `DSTACK_DATABASE_URL` | `sqlite+aiosqlite:///.../sqlite.db` | Connection string for SQLite or Postgres [src/dstack/_internal/server/settings.py:24-26](). |
| `DSTACK_SERVER_URL` | `http://localhost:8000` | Public URL of the server [src/dstack/_internal/server/settings.py:30-30](). |
| `DSTACK_DB_POOL_SIZE` | `20` | Database connection pool size [src/dstack/_internal/server/settings.py:44-44](). |
| `DSTACK_SERVER_CONFIG_DISABLED` | `False` | If set, the server ignores `config.yml` [src/dstack/_internal/server/settings.py:58-59](). |

**Sources:** [src/dstack/_internal/server/settings.py:15-60]()

---

## Configuration Model Hierarchy

The configuration is parsed using Pydantic models to ensure type safety and validation before application to the database.

```mermaid
classDiagram
    class ServerConfig {
        +List~ProjectConfig~ projects
        +EncryptionConfig encryption
        +DefaultPermissions default_permissions
        +List~str~ plugins
    }
    
    class ProjectConfig {
        +str name
        +List~BackendFileConfigWithCreds~ backends
    }
    
    class EncryptionConfig {
        +List~EncryptionKeyConfig~ keys
    }
    
    class BackendFileConfigWithCreds {
        <<discriminator: type>>
        +str type
        +AnyBackendCreds creds
    }
    
    class DefaultPermissions {
        +bool can_create_projects
        +bool can_manage_backends
    }
    
    ServerConfig "1" --> "*" ProjectConfig : contains
    ServerConfig "1" --> "0..1" EncryptionConfig : contains
    ServerConfig "1" --> "0..1" DefaultPermissions : contains
    ProjectConfig "1" --> "*" BackendFileConfigWithCreds : contains
    EncryptionConfig "1" --> "*" EncryptionKeyConfig : contains
```

### ServerConfig Model
The root configuration model is `ServerConfig`, which contains all server-level settings [src/dstack/_internal/server/services/config.py:72-83]().

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `projects` | `List[ProjectConfig]` | Yes | List of project configurations |
| `encryption` | `EncryptionConfig` | No | Encryption key configuration |
| `default_permissions` | `DefaultPermissions` | No | Default user permissions |
| `plugins` | `List[str]` | No | Server-side plugins to enable |

**Sources:** [src/dstack/_internal/server/services/config.py:58-83]()

---

## Initialization Lifecycle

The `lifespan` function in the FastAPI application coordinates the server startup sequence, including database migrations and configuration application.

```mermaid
sequenceDiagram
    participant App as app.py (lifespan)
    participant DB as db.py (migrate)
    participant SCM as ServerConfigManager
    participant Enc as encryption_services
    participant Proj as projects_services

    App->>DB: migrate()
    Note over DB: Run Alembic upgrades
    App->>SCM: load_config()
    App->>SCM: apply_encryption()
    SCM->>Enc: init_encryption_keys()
    
    App->>Proj: get_or_create_admin_user()
    App->>Proj: get_or_create_default_project()
    
    alt Config Exists
        App->>SCM: apply_config(session, admin)
    else No Config
        App->>SCM: init_config(session)
    end
```

### 1. Database Migrations
The server calls `migrate()` at startup [src/dstack/_internal/server/app.py:121-121](), which uses Alembic to bring the schema to the latest version. For PostgreSQL, it sets a `lock_timeout` of 15s to prevent blocking live queries during deployment [src/dstack/_internal/server/migrations/env.py:72-76]().

### 2. Encryption Setup
Encryption keys must be configured before working with users or projects [src/dstack/_internal/server/app.py:130-131](). `ServerConfigManager.apply_encryption()` passes the keys from `config.yml` to the encryption service [src/dstack/_internal/server/services/config.py:103-108]().

### 3. Configuration Application
`ServerConfigManager.apply_config()` performs the following:
1. **Permissions:** Sets global default permissions [src/dstack/_internal/server/services/config.py:113-114]().
2. **Projects:** Iterates through projects in `config.yml`, creating them if they don't exist [src/dstack/_internal/server/services/config.py:127-137]().
3. **Backends:** Synchronizes backends for each project. It compares the current `source_config` in the DB with the YAML config to decide whether to update or skip [src/dstack/_internal/server/services/config.py:158-166]().
4. **Plugins:** Loads server-side plugins [src/dstack/_internal/server/services/config.py:119-119]().

**Sources:** [src/dstack/_internal/server/app.py:107-165](), [src/dstack/_internal/server/services/config.py:103-119]()

---

## Backend Configuration Application

Backends are defined in `config.yml` and reconciled into the `BackendModel` in the database.

### Backend Data Flow
This diagram shows how a YAML backend entry becomes a functional code entity.

```mermaid
flowchart TD
    YAML["config.yml [BackendFileConfig]"] -- "SCM.load_config()" --> Pydantic["AnyBackendFileConfigWithCreds"]
    Pydantic -- "file_config_to_config()" --> Internal["AnyBackendConfigWithCreds"]
    Internal -- "configurator.validate_config()" --> Validated["Validated Config"]
    Validated -- "configurator.create_backend()" --> Record["StoredBackendRecord"]
    Record -- "validate_and_create_backend_model()" --> DB["BackendModel (SQLAlchemy)"]
    DB -- "get_configurator()" --> BackendObj["Backend Instance (Compute Class)"]

    subgraph "Natural Language Space"
    YAML
    end

    subgraph "Code Entity Space"
    Pydantic
    Internal
    DB
    BackendObj
    end
```

### Backend Reconciliation Logic
The server ensures the database state matches the YAML configuration:
- **Creation:** If a backend type exists in YAML but not in the project, `backends_services.create_backend` is called [src/dstack/_internal/server/services/config.py:171-172]().
- **Update:** If the configuration has changed (compared via `source_config`), `backends_services.update_backend` is called [src/dstack/_internal/server/services/config.py:175-175]().
- **Deletion:** Backend types not present in the YAML (but available in the system) are safely removed via `delete_backends_safe` [src/dstack/_internal/server/services/config.py:180-180]().

**Sources:** [src/dstack/_internal/server/services/config.py:141-180](), [src/dstack/_internal/server/services/backends/__init__.py:65-112]()

---

## Persistence and Multi-Replica Deployment

dstack supports SQLite (default) and PostgreSQL for state persistence.

### SQLite with Litestream
For single-replica deployments, SQLite is stored in `SERVER_DATA_DIR_PATH` [src/dstack/_internal/server/settings.py:21-26](). It can be replicated to cloud storage (S3, GCS, ABS) using Litestream by setting `LITESTREAM_REPLICA_URL` and provider credentials [mkdocs/docs/guides/server-deployment.md:100-132]().

### PostgreSQL for Multi-Replica
PostgreSQL is recommended for production and required for running multiple server replicas [mkdocs/docs/guides/server-deployment.md:98-98](). 
- **Connection:** Set `DSTACK_DATABASE_URL` to a `postgresql+asyncpg://` string [mkdocs/docs/guides/server-deployment.md:135-139]().
- **Concurrency:** Adjust `DSTACK_DB_POOL_SIZE` and `DSTACK_DB_MAX_OVERFLOW` based on the database instance size [src/dstack/_internal/server/settings.py:44-45]().
- **Advisory Locking:** During initialization, the server uses an advisory lock (`server_init`) to ensure only one replica performs the initial setup [src/dstack/_internal/server/app.py:133-137]().

**Sources:** [mkdocs/docs/guides/server-deployment.md:93-145](), [src/dstack/_internal/server/app.py:133-137]()

---

## Observability Configuration

The server supports several observability stacks via environment variables.

| System | Variables | Description |
|--------|-----------|-------------|
| **Sentry** | `DSTACK_SENTRY_DSN` | Enables error reporting and tracing [src/dstack/_internal/server/settings.py:115-120](). |
| **OpenTelemetry** | `DSTACK_OTEL_TRACES_ENABLED` | Enables OTLP tracing, metrics, and logs [src/dstack/_internal/server/settings.py:122-142](). |
| **Prometheus** | `DSTACK_ENABLE_PROMETHEUS_METRICS` | Exposes metrics at `/metrics` [mkdocs/docs/reference/env.md:123-123](). |
| **Logging** | `DSTACK_SERVER_LOG_FORMAT` | Supports `rich`, `standard`, and `json` [src/dstack/_internal/server/settings.py:36-36](). |

Cloud-native log storage can be configured via `DSTACK_SERVER_CLOUDWATCH_LOG_GROUP` (AWS) or `DSTACK_SERVER_GCP_LOGGING_PROJECT` (GCP) [src/dstack/_internal/server/settings.py:69-72]().

**Sources:** [src/dstack/_internal/server/settings.py:115-142](), [mkdocs/docs/reference/env.md:94-131]()

---

# Page: FastAPI Application

# FastAPI Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mkdocs/docs/concepts/metrics.md](mkdocs/docs/concepts/metrics.md)
- [mkdocs/docs/guides/server-deployment.md](mkdocs/docs/guides/server-deployment.md)
- [mkdocs/docs/reference/env.md](mkdocs/docs/reference/env.md)
- [src/dstack/_internal/core/compatibility/__init__.py](src/dstack/_internal/core/compatibility/__init__.py)
- [src/dstack/_internal/server/app.py](src/dstack/_internal/server/app.py)
- [src/dstack/_internal/server/identity.py](src/dstack/_internal/server/identity.py)
- [src/dstack/_internal/server/routers/fleets.py](src/dstack/_internal/server/routers/fleets.py)
- [src/dstack/_internal/server/routers/prometheus.py](src/dstack/_internal/server/routers/prometheus.py)
- [src/dstack/_internal/server/routers/repos.py](src/dstack/_internal/server/routers/repos.py)
- [src/dstack/_internal/server/routers/runs.py](src/dstack/_internal/server/routers/runs.py)
- [src/dstack/_internal/server/schemas/common.py](src/dstack/_internal/server/schemas/common.py)
- [src/dstack/_internal/server/schemas/fleets.py](src/dstack/_internal/server/schemas/fleets.py)
- [src/dstack/_internal/server/schemas/repos.py](src/dstack/_internal/server/schemas/repos.py)
- [src/dstack/_internal/server/schemas/runs.py](src/dstack/_internal/server/schemas/runs.py)
- [src/dstack/_internal/server/security/permissions.py](src/dstack/_internal/server/security/permissions.py)
- [src/dstack/_internal/server/services/prometheus/__init__.py](src/dstack/_internal/server/services/prometheus/__init__.py)
- [src/dstack/_internal/server/services/prometheus/client_metrics.py](src/dstack/_internal/server/services/prometheus/client_metrics.py)
- [src/dstack/_internal/server/services/prometheus/custom_metrics.py](src/dstack/_internal/server/services/prometheus/custom_metrics.py)
- [src/dstack/_internal/server/services/repos.py](src/dstack/_internal/server/services/repos.py)
- [src/dstack/_internal/server/settings.py](src/dstack/_internal/server/settings.py)
- [src/dstack/_internal/server/utils/otel/utils.py](src/dstack/_internal/server/utils/otel/utils.py)
- [src/dstack/_internal/server/utils/routers.py](src/dstack/_internal/server/utils/routers.py)
- [src/dstack/api/server/__init__.py](src/dstack/api/server/__init__.py)
- [src/dstack/api/server/_fleets.py](src/dstack/api/server/_fleets.py)
- [src/dstack/api/server/_repos.py](src/dstack/api/server/_repos.py)
- [src/dstack/api/server/_runs.py](src/dstack/api/server/_runs.py)
- [src/dstack/api/server/_volumes.py](src/dstack/api/server/_volumes.py)
- [src/dstack/plugins/builtin/rest_plugin/_plugin.py](src/dstack/plugins/builtin/rest_plugin/_plugin.py)
- [src/tests/_internal/server/routers/test_prometheus.py](src/tests/_internal/server/routers/test_prometheus.py)
- [src/tests/_internal/server/routers/test_repos.py](src/tests/_internal/server/routers/test_repos.py)
- [src/tests/_internal/server/services/prometheus/__init__.py](src/tests/_internal/server/services/prometheus/__init__.py)
- [src/tests/_internal/server/services/prometheus/test_client_metrics.py](src/tests/_internal/server/services/prometheus/test_client_metrics.py)
- [src/tests/_internal/server/services/test_repos.py](src/tests/_internal/server/services/test_repos.py)
- [src/tests/_internal/server/utils/test_routers.py](src/tests/_internal/server/utils/test_routers.py)
- [src/tests/_internal/server/utils/test_tracing.py](src/tests/_internal/server/utils/test_tracing.py)

</details>



This document details the architecture, lifecycle, and components of the `dstack` server's FastAPI application. It explains how the server is initialized, how routes are registered, and how the application integrates with other system components.

## Application Architecture

The `dstack` server is built on FastAPI, a modern Python web framework. The application serves as the central component in the server layer, handling client requests, managing authentication, and initializing background tasks.

```mermaid
graph TB
    subgraph "Client Space"
        CLI["dstack CLI"]
        API["APIClient (Python SDK)"]
    end

    subgraph "FastAPI Application (app.py)"
        direction TB
        App["FastAPI Instance"]
        Lifespan["lifespan()"]
        
        subgraph "Routing Layer"
            RR["runs.root_router"]
            PR["runs.project_router"]
            FR["fleets.root_router"]
            RE["repos.router"]
        end

        subgraph "Middleware & Utils"
            CV["_check_client_version"]
            COR["CustomORJSONResponse"]
        end
    end

    subgraph "Data & Logic"
        DB[(SQLAlchemy/DB)]
        Services["Service Layer (runs, fleets, etc.)"]
    end

    CLI -->|"HTTP POST"| App
    API -->|"HTTP POST"| App
    App --> CV
    App --> Lifespan
    Lifespan --> DB
    RR & PR & FR & RE --> Services
    Services --> DB
```

Sources: [src/dstack/_internal/server/app.py:88-103](), [src/dstack/api/server/__init__.py:40-77](), [src/dstack/_internal/server/routers/runs.py:31-40]()

## Application Creation and Initialization

The application is created by the `create_app()` function [src/dstack/_internal/server/app.py:88-103](). It initializes the `FastAPI` instance with a `lifespan` handler and a global dependency `_check_client_version` to ensure compatibility between the CLI and server.

### Lifespan Context

The `lifespan` function [src/dstack/_internal/server/app.py:107-190]() is an asynchronous context manager that handles the server's startup and shutdown phases:

1.  **Logging & Observability**: Configures logging and initializes Sentry if `SENTRY_DSN` is provided [src/dstack/_internal/server/app.py:108-118]().
2.  **Database Migration**: Executes `migrate()` to bring the database schema up to date [src/dstack/_internal/server/app.py:121]().
3.  **Identity Setup**: Ensures an admin user and a default project exist via `get_or_create_admin_user` and `get_or_create_default_project` [src/dstack/_internal/server/app.py:138-142]().
4.  **Configuration**: Loads `config.yml` via `ServerConfigManager` and applies encryption settings [src/dstack/_internal/server/app.py:127-131]().
5.  **Background Systems**: Starts `scheduled_tasks` and `pipeline_tasks` if background processing is enabled [src/dstack/_internal/server/app.py:174-184]().

Sources: [src/dstack/_internal/server/app.py:107-190](), [src/dstack/_internal/server/settings.py:115-121]()

## API Clients and Communication

The `APIClient` [src/dstack/api/server/__init__.py:40-150]() in the Python SDK is the primary interface for programmatic interaction with the server. It aggregates specialized clients like `RunsAPIClient` and `FleetsAPIClient`.

### Client-Server Flow

```mermaid
sequenceDiagram
    participant User as "User Code / CLI"
    participant Client as "RunsAPIClient"
    participant API as "APIClient._request"
    participant Server as "FastAPI (runs.py)"
    participant Service as "runs_service"

    User->>Client: apply_plan(project, plan)
    Client->>Client: patch_run_spec(plan.run_spec)
    Client->>API: _request("/api/project/.../runs/apply", body)
    API->>Server: HTTP POST (JSON + X-API-VERSION)
    Server->>Server: Depends(_check_client_version)
    Server->>Service: apply_plan(session, user, project, plan)
    Service-->>Server: RunModel
    Server-->>API: CustomORJSONResponse(Run)
    API-->>Client: HTTP Response
    Client-->>User: Run object
```

Sources: [src/dstack/api/server/_runs.py:96-112](), [src/dstack/api/server/__init__.py:156-180](), [src/dstack/_internal/server/routers/runs.py:151-178]()

## Key Routers and Schemas

The application logic is partitioned into routers, typically separated into `root_router` (global operations) and `project_router` (scoped to a specific project).

| Resource | Router File | Key Endpoints |
| :--- | :--- | :--- |
| **Runs** | `routers/runs.py` | `/list`, `/get_plan`, `/apply`, `/stop` |
| **Fleets** | `routers/fleets.py` | `/list`, `/get_plan`, `/apply`, `/delete` |
| **Repos** | `routers/repos.py` | `/init`, `/get`, `/upload_code` |
| **Users** | `routers/users.py` | User management and auth |

### Response Handling
The server uses `CustomORJSONResponse` [src/dstack/_internal/server/utils/routers.py:30-49]() to serialize Pydantic models efficiently using `orjson`. This avoids the overhead of FastAPI's default `jsonable_encoder`.

### Version Compatibility
Compatibility is enforced by `check_client_server_compatibility` [src/dstack/_internal/server/utils/routers.py:160-183](). If the client version (passed in the `X-API-VERSION` header) is significantly newer than the server version, a `400 Bad Request` is returned.

Sources: [src/dstack/_internal/server/routers/runs.py:31-40](), [src/dstack/_internal/server/routers/fleets.py:36-45](), [src/dstack/_internal/server/utils/routers.py:143-157]()

## Configuration and Environment

The server is configured via environment variables and a `config.yml` file.

- **`DATABASE_URL`**: Defaults to a local SQLite database at `~/.dstack/server/data/sqlite.db` [src/dstack/_internal/server/settings.py:24-26]().
- **`SERVER_PORT`**: Defaults to `8000` [src/dstack/_internal/server/settings.py:29]().
- **`SERVER_EXECUTOR_MAX_WORKERS`**: Controls the thread pool size for blocking operations (default: 128) [src/dstack/_internal/server/settings.py:52]().

Sources: [src/dstack/_internal/server/settings.py:15-59](), [mkdocs/docs/reference/env.md:87-131]()

---

# Page: Run and Job Orchestration

# Run and Job Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE.md](LICENSE.md)
- [contributing/ARCHITECTURE.md](contributing/ARCHITECTURE.md)
- [contributing/BACKENDS.md](contributing/BACKENDS.md)
- [contributing/DEVELOPMENT.md](contributing/DEVELOPMENT.md)
- [contributing/FRONTEND.md](contributing/FRONTEND.md)
- [contributing/LOCKING.md](contributing/LOCKING.md)
- [contributing/MIGRATIONS.md](contributing/MIGRATIONS.md)
- [contributing/RELEASE.md](contributing/RELEASE.md)
- [contributing/RUNS-AND-JOBS.md](contributing/RUNS-AND-JOBS.md)
- [scripts/build_frontend.sh](scripts/build_frontend.sh)
- [src/dstack/_internal/cli/commands/offer.py](src/dstack/_internal/cli/commands/offer.py)
- [src/dstack/_internal/cli/services/configurators/run.py](src/dstack/_internal/cli/services/configurators/run.py)
- [src/dstack/_internal/cli/utils/run.py](src/dstack/_internal/cli/utils/run.py)
- [src/dstack/_internal/core/compatibility/gpus.py](src/dstack/_internal/core/compatibility/gpus.py)
- [src/dstack/_internal/core/compatibility/runs.py](src/dstack/_internal/core/compatibility/runs.py)
- [src/dstack/_internal/core/models/configurations.py](src/dstack/_internal/core/models/configurations.py)
- [src/dstack/_internal/core/models/routers.py](src/dstack/_internal/core/models/routers.py)
- [src/dstack/_internal/core/models/runs.py](src/dstack/_internal/core/models/runs.py)
- [src/dstack/_internal/proxy/lib/const.py](src/dstack/_internal/proxy/lib/const.py)
- [src/dstack/_internal/server/background/pipeline_tasks/service_router_worker_sync.py](src/dstack/_internal/server/background/pipeline_tasks/service_router_worker_sync.py)
- [src/dstack/_internal/server/routers/gpus.py](src/dstack/_internal/server/routers/gpus.py)
- [src/dstack/_internal/server/schemas/gpus.py](src/dstack/_internal/server/schemas/gpus.py)
- [src/dstack/_internal/server/services/gpus.py](src/dstack/_internal/server/services/gpus.py)
- [src/dstack/_internal/server/services/jobs/configurators/base.py](src/dstack/_internal/server/services/jobs/configurators/base.py)
- [src/dstack/_internal/server/services/jobs/configurators/dev.py](src/dstack/_internal/server/services/jobs/configurators/dev.py)
- [src/dstack/_internal/server/services/jobs/configurators/service.py](src/dstack/_internal/server/services/jobs/configurators/service.py)
- [src/dstack/_internal/server/services/jobs/configurators/task.py](src/dstack/_internal/server/services/jobs/configurators/task.py)
- [src/dstack/_internal/server/services/placement.py](src/dstack/_internal/server/services/placement.py)
- [src/dstack/_internal/server/services/proxy/services/service_proxy.py](src/dstack/_internal/server/services/proxy/services/service_proxy.py)
- [src/dstack/_internal/server/services/runs/plan.py](src/dstack/_internal/server/services/runs/plan.py)
- [src/dstack/_internal/server/services/runs/replicas.py](src/dstack/_internal/server/services/runs/replicas.py)
- [src/dstack/_internal/server/services/runs/service_router_worker_sync.py](src/dstack/_internal/server/services/runs/service_router_worker_sync.py)
- [src/dstack/_internal/server/services/runs/spec.py](src/dstack/_internal/server/services/runs/spec.py)
- [src/dstack/api/_public/runs.py](src/dstack/api/_public/runs.py)
- [src/dstack/api/server/_gpus.py](src/dstack/api/server/_gpus.py)
- [src/tests/_internal/cli/services/configurators/test_run.py](src/tests/_internal/cli/services/configurators/test_run.py)
- [src/tests/_internal/core/models/test_configurations.py](src/tests/_internal/core/models/test_configurations.py)
- [src/tests/_internal/server/routers/test_gpus.py](src/tests/_internal/server/routers/test_gpus.py)
- [src/tests/_internal/server/routers/test_runs.py](src/tests/_internal/server/routers/test_runs.py)
- [src/tests/_internal/server/services/jobs/configurators/test_service.py](src/tests/_internal/server/services/jobs/configurators/test_service.py)
- [src/tests/_internal/server/services/jobs/configurators/test_task.py](src/tests/_internal/server/services/jobs/configurators/test_task.py)
- [src/tests/_internal/server/services/runs/test_plan.py](src/tests/_internal/server/services/runs/test_plan.py)
- [src/tests/_internal/server/services/runs/test_spec.py](src/tests/_internal/server/services/runs/test_spec.py)

</details>



This document describes the core orchestration system that coordinates runs and jobs in dstack. A **run** represents a workload submitted by a user, while **jobs** are the individual execution units within a run. The orchestration system manages the complete lifecycle from planning through execution to termination, coordinating state transitions across runs, jobs, and cloud instances.

The orchestration layer sits between user-facing APIs and the backend provisioning system, translating high-level run specifications into concrete job executions on cloud infrastructure.

Sources:
- [src/dstack/_internal/core/models/runs.py:1-50]()
- [src/dstack/_internal/core/models/runs.py:421-436]()

## Run Models and Relationships

In dstack, runs follow a hierarchical structure:

1. A **Run** is the top-level resource representing a workload (Task, Service, or Dev-environment).
2. A run contains one or more **Jobs** (potentially across multiple replicas).
3. Each job has one or more **Job Submissions** representing attempts to execute the job (e.g., after a spot interruption).
4. Jobs execute on **Instances** provisioned via backends.

Title: Code Entity Relationship Diagram
```mermaid
classDiagram
    class RunModel {
        <<SQLAlchemy>>
        id: UUID
        project_name: str
        status: RunStatus
        run_spec: RunSpec
        jobs: List[JobModel]
    }
    class RunSpec {
        <<CoreModel>>
        run_name: str
        configuration: AnyRunConfiguration
        profile: Profile
        repo_data: AnyRunRepoData
    }
    class JobModel {
        <<SQLAlchemy>>
        job_spec: JobSpec
        job_submissions: List[JobSubmissionModel]
    }
    class JobSpec {
        <<CoreModel>>
        replica_num: int
        job_num: int
        job_name: str
        requirements: Requirements
        commands: List[str]
    }
    class JobSubmissionModel {
        <<SQLAlchemy>>
        status: JobStatus
        job_provisioning_data: JobProvisioningData
    }

    RunModel "1" *-- "1" RunSpec : has
    RunModel "1" *-- "many" JobModel : contains
    JobModel "1" *-- "1" JobSpec : defined by
    JobModel "1" *-- "many" JobSubmissionModel : attempts
```

Sources:
- [src/dstack/_internal/server/models.py:50-50]()
- [src/dstack/_internal/core/models/runs.py:421-436]()
- [src/dstack/_internal/core/models/runs.py:306-362]()
- [src/dstack/_internal/core/models/runs.py:185-207]()

## State Machines

The orchestration system manages two interconnected state machines: one for runs and one for jobs. Run state transitions are derived from the aggregate status of their constituent jobs.

### Run State Machine

Title: Run Status State Machine
```mermaid
stateDiagram-v2
    [*] --> PENDING: schedule set
    [*] --> SUBMITTED: submit_run()
    PENDING --> SUBMITTED: trigger time reached
    SUBMITTED --> PROVISIONING: first job provisioning
    PROVISIONING --> RUNNING: first job running
    RUNNING --> TERMINATING: stop_runs() or failure
    SUBMITTED --> TERMINATING: stop_runs() or no capacity
    PROVISIONING --> TERMINATING: stop_runs() or failure
    TERMINATING --> TERMINATED: graceful stop
    TERMINATING --> FAILED: job failures
    TERMINATING --> DONE: all jobs succeeded
```

**Run Statuses:**
- `PENDING`: Scheduled run waiting for trigger time or scaled to zero. [src/dstack/_internal/core/models/runs.py:512-528]()
- `SUBMITTED`: Run created, jobs awaiting provisioning.
- `PROVISIONING`: At least one job provisioning infrastructure.
- `RUNNING`: At least one job executing.
- `TERMINATING`: Run stopping (user request or error).
- `TERMINATED`: Run stopped gracefully.
- `FAILED`: Run terminated due to job failures or `RETRY_LIMIT_EXCEEDED`. [src/dstack/_internal/core/models/runs.py:114-123]()
- `DONE`: All jobs completed successfully.

### Job State Machine

Title: Job Status State Machine
```mermaid
stateDiagram-v2
    [*] --> SUBMITTED: create_job_model_for_new_submission()
    SUBMITTED --> PROVISIONING: instance assigned
    PROVISIONING --> PULLING: shim ready, pulling image
    PROVISIONING --> RUNNING: runner ready (no shim)
    PULLING --> RUNNING: image pulled, container started
    RUNNING --> TERMINATING: completion or error
    TERMINATING --> TERMINATED: graceful stop
    TERMINATING --> ABORTED: user abort
    TERMINATING --> FAILED: execution error
    TERMINATING --> DONE: successful completion
```

**Job Statuses:**
- `SUBMITTED`: Job created, awaiting instance assignment. [src/dstack/_internal/core/models/runs.py:63-71]()
- `PROVISIONING`: Instance assigned, waiting for readiness.
- `PULLING`: Container image being pulled (shim-based backends).
- `RUNNING`: Job executing in container.
- `TERMINATING`: Job stopping.
- `DONE`: Job completed successfully (`DONE_BY_RUNNER`). [src/dstack/_internal/core/models/runs.py:171-171]()

## Planning and Submission

dstack uses a two-phase approach: **Planning** (previewing resource allocation) and **Submission** (committing to execution).

### The Job Configurator Pipeline

Before a run is submitted, the `JobConfigurator` translates user configurations (`TaskConfiguration`, `ServiceConfiguration`, etc.) into low-level `JobSpec` objects.

| Configurator Class | Source | Purpose |
|--------------------|--------|---------|
| `JobConfigurator` | [src/dstack/_internal/server/services/jobs/configurators/base.py:97-97]() | Base class for job specification generation. |
| `TaskJobConfigurator` | [src/dstack/_internal/server/services/jobs/configurators/task.py:1-10]() | Handles multi-node task distribution and commands. |
| `ServiceJobConfigurator`| [src/dstack/_internal/server/services/jobs/configurators/service.py:1-10]() | Handles replica groups, probes, and model serving. |
| `DevEnvironmentJobConfigurator` | [src/dstack/_internal/server/services/jobs/configurators/dev.py:1-10]() | Handles IDE setup (VS Code/Jupyter) and inactivity. |

### Planning Phase

The planning phase queries backends for available instances (`InstanceOfferWithAvailability`) without actually provisioning them.

Title: Run Planning Sequence
```mermaid
sequenceDiagram
    participant CLI as dstack apply
    participant API as runs.py::get_run_plan()
    participant Plan as plan.py::get_job_plans()
    participant Configurator as JobConfigurator
    participant Offers as offers.py::get_offers_by_requirements()

    CLI->>API: POST /get_plan
    API->>Plan: get_job_plans(run_spec)
    Plan->>Configurator: get_jobs_from_run_spec()
    Configurator-->>Plan: List[JobSpec]
    loop For each Job
        Plan->>Offers: get_offers_by_requirements(requirements)
        Offers-->>Plan: List[InstanceOfferWithAvailability]
    end
    Plan-->>API: RunPlan
    API-->>CLI: Return RunPlan (JSON)
```

Sources:
- [src/dstack/_internal/server/services/runs/plan.py:85-105]()
- [src/dstack/_internal/server/services/runs/plan.py:143-148]()
- [src/dstack/_internal/cli/services/configurators/run.py:110-150]()

### Submission Phase

Once a plan is applied, the server creates the database records and triggers background processing.

1. **`submit_run`**: Validates the run, generates a name if missing, and persists the `RunModel`. [src/tests/_internal/server/routers/test_runs.py:69-69]()
2. **`create_job_model_for_new_submission`**: Persists `JobModel` and initial `JobSubmissionModel` with `SUBMITTED` status. [src/tests/_internal/server/routers/test_runs.py:66-66]()
3. **`apply_run_plan`**: The top-level service method coordinating the transition from `RunPlan` to `RunModel`. [src/dstack/_internal/core/models/runs.py:16-16]()

## Orchestration Pipeline

The core logic resides in background tasks that transition jobs through their lifecycle.

### 1. Job Submission Processing
`process_submitted_jobs` selects `SUBMITTED` jobs and attempts to assign them to an instance. It prioritizes pool instances (fleets) before requesting new cloud instances.
- **Optimal Fleet Selection**: Uses `find_optimal_fleet_with_offers` to choose the best compute path. [src/dstack/_internal/server/services/runs/plan.py:151-163]()
- **Provisioning**: Calls `_run_job_on_new_instance` to trigger backend-specific provisioning.

### 2. Running Job Processing
`process_running_jobs` monitors jobs in `PROVISIONING`, `PULLING`, or `RUNNING` states.
- **Runner Submission**: Once an instance is ready, it submits the `JobSpec` to the runner via `_submit_job_to_runner`.
- **Shim Coordination**: For dockerized jobs, it monitors image pulling progress (`PULLING` status). [src/dstack/_internal/cli/utils/run.py:28-28]()
- **Readiness Probes**: Monitors `ProbeSpec` for services to determine when a replica is ready to receive traffic. [src/dstack/_internal/server/services/jobs/configurators/base.py:198-198]()

### 3. Run State Coordination
`process_runs` aggregates job statuses to update the parent `RunModel`.
- **Retry Logic**: If a job fails with a retryable reason (e.g., `INTERRUPTED_BY_NO_CAPACITY`), it creates a new `JobSubmissionModel` if the `Retry` policy allows. [src/dstack/_internal/core/models/runs.py:137-137]() [src/dstack/_internal/core/models/runs.py:81-83]()
- **Termination**: When a run is stopped, `process_terminating_run` ensures all jobs are moved to `TERMINATING` and resources are cleaned up. [src/dstack/_internal/core/models/runs.py:91-98]()

Sources:
- [src/dstack/_internal/core/models/runs.py:57-75]()
- [src/dstack/_internal/server/services/runs/plan.py:1-20]()
- [src/dstack/_internal/server/services/jobs/configurators/base.py:163-200]()

## Multi-Node Coordination

For multi-node tasks (where `nodes > 1`), dstack coordinates the cluster startup.
- **Master Job**: The job with `job_num=0` is designated as the master. [src/dstack/_internal/server/services/runs/plan.py:55-55]()
- **Cluster Info**: The server provides `DSTACK_MASTER_NODE_IP` and `DSTACK_NODE_RANK` to all nodes.
- **Startup Order**: Workers typically wait for the master node to be `RUNNING` before they start their commands, ensuring synchronization.

Sources:
- [src/dstack/_internal/server/services/runs/plan.py:56-57]()
- [src/dstack/_internal/core/models/runs.py:172-174]()

---

# Page: Job Processing Pipeline

# Job Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dstack/_internal/server/background/__init__.py](src/dstack/_internal/server/background/__init__.py)
- [src/dstack/_internal/server/background/pipeline_tasks/instances/__init__.py](src/dstack/_internal/server/background/pipeline_tasks/instances/__init__.py)
- [src/dstack/_internal/server/background/pipeline_tasks/jobs_running.py](src/dstack/_internal/server/background/pipeline_tasks/jobs_running.py)
- [src/dstack/_internal/server/background/pipeline_tasks/jobs_submitted.py](src/dstack/_internal/server/background/pipeline_tasks/jobs_submitted.py)
- [src/dstack/_internal/server/background/pipeline_tasks/jobs_terminating.py](src/dstack/_internal/server/background/pipeline_tasks/jobs_terminating.py)
- [src/dstack/_internal/server/background/pipeline_tasks/runs/__init__.py](src/dstack/_internal/server/background/pipeline_tasks/runs/__init__.py)
- [src/dstack/_internal/server/background/pipeline_tasks/runs/active.py](src/dstack/_internal/server/background/pipeline_tasks/runs/active.py)
- [src/dstack/_internal/server/background/pipeline_tasks/runs/common.py](src/dstack/_internal/server/background/pipeline_tasks/runs/common.py)
- [src/dstack/_internal/server/background/pipeline_tasks/runs/terminating.py](src/dstack/_internal/server/background/pipeline_tasks/runs/terminating.py)
- [src/dstack/_internal/server/migrations/versions/2026/07_22_1256_ad348ea93493_add_eventtargetmodel_entity_run_id.py](src/dstack/_internal/server/migrations/versions/2026/07_22_1256_ad348ea93493_add_eventtargetmodel_entity_run_id.py)
- [src/dstack/_internal/server/migrations/versions/2026/07_22_1331_87d4312605e5_backfill_eventtargetmodel_entity_run_id.py](src/dstack/_internal/server/migrations/versions/2026/07_22_1331_87d4312605e5_backfill_eventtargetmodel_entity_run_id.py)
- [src/dstack/_internal/server/services/runs/__init__.py](src/dstack/_internal/server/services/runs/__init__.py)
- [src/tests/_internal/server/background/pipeline_tasks/test_running_jobs.py](src/tests/_internal/server/background/pipeline_tasks/test_running_jobs.py)
- [src/tests/_internal/server/background/pipeline_tasks/test_runs/test_active.py](src/tests/_internal/server/background/pipeline_tasks/test_runs/test_active.py)
- [src/tests/_internal/server/background/pipeline_tasks/test_runs/test_pending.py](src/tests/_internal/server/background/pipeline_tasks/test_runs/test_pending.py)
- [src/tests/_internal/server/background/pipeline_tasks/test_runs/test_termination.py](src/tests/_internal/server/background/pipeline_tasks/test_runs/test_termination.py)
- [src/tests/_internal/server/background/pipeline_tasks/test_submitted_jobs.py](src/tests/_internal/server/background/pipeline_tasks/test_submitted_jobs.py)
- [src/tests/_internal/server/background/pipeline_tasks/test_terminating_jobs.py](src/tests/_internal/server/background/pipeline_tasks/test_terminating_jobs.py)

</details>



## Purpose and Scope

The Job Processing Pipeline is a high-concurrency background task system responsible for advancing jobs and runs through their lifecycles. It utilizes a **Fetcher/Worker/Heartbeater** pattern to ensure reliable processing, state consistency, and multi-node coordination. This document covers the core pipelines—`JobSubmittedPipeline`, `JobRunningPipeline`, `RunPipeline`, and `JobTerminatingPipeline`—that coordinate provisioning, execution monitoring, and lifecycle transitions.

For information about initial job creation, see [Run and Job Orchestration](2.3). For instance-level details, see [Instance Lifecycle Management](2.5).

---

## Pipeline Architecture

All job processing tasks follow a standardized `Pipeline` architecture. This design decouples the discovery of eligible work from the actual execution logic, allowing for horizontal scaling and robust error handling.

### Fetcher/Worker/Heartbeater Pattern

```mermaid
graph TB
    subgraph "Pipeline Structure"
        Fetcher["Fetcher (e.g., JobRunningFetcher)"]
        Queue["asyncio.Queue"]
        Workers["Worker Pool (JobRunningWorker x N)"]
        Heartbeater["Heartbeater"]
    end

    subgraph "Database Space"
        JobModel["JobModel (SQLAlchemy)"]
        RunModel["RunModel (SQLAlchemy)"]
    end

    Fetcher -- "1. SELECT eligible & LOCK" --> JobModel
    Fetcher -- "2. Enqueue" --> Queue
    Queue -- "3. Dequeue" --> Workers
    Workers -- "4. Heartbeat" --> Heartbeater
    Heartbeater -- "5. UPDATE lock_expires_at" --> JobModel
    Workers -- "6. Execute Business Logic" --> JobModel
```

**Key Components:**
- **Fetcher**: Periodically queries the database for models requiring processing (e.g., `JobStatus.SUBMITTED`). It applies a software lock by setting `lock_owner`, `lock_token`, and `lock_expires_at` in the database. [src/dstack/_internal/server/background/pipeline_tasks/base.py:160-165]()
- **Worker**: Consumes items from the queue and executes the state transition logic. [src/dstack/_internal/server/background/pipeline_tasks/base.py:220-225]()
- **Heartbeater**: Background task that periodically extends the lock on items currently being processed by workers to prevent other fetchers from picking them up if processing takes a long time. [src/dstack/_internal/server/background/pipeline_tasks/base.py:85-90]()

**Sources:**
- [src/dstack/_internal/server/background/pipeline_tasks/jobs_submitted.py:155-194]()
- [src/dstack/_internal/server/background/pipeline_tasks/jobs_running.py:138-177]()
- [src/dstack/_internal/server/background/pipeline_tasks/runs/__init__.py:58-97]()

---

## Job State Machine and Pipelines

Jobs transition through states managed by specific pipeline implementations.

| Pipeline | Target Status | Key Responsibilities |
| :--- | :--- | :--- |
| **JobSubmittedPipeline** | `SUBMITTED` | Instance assignment, cloud provisioning, volume attachment. |
| **JobRunningPipeline** | `PROVISIONING`, `PULLING`, `RUNNING` | Runner health checks, image pulling, job submission to runner, service registration. |
| **JobTerminatingPipeline**| `TERMINATING` | Stopping runner, detaching volumes, instance cleanup. |
| **RunPipeline** | (All Run Statuses) | Aggregating job states to update `RunStatus`, scaling services, handling retries. |

### 1. JobSubmittedPipeline
This pipeline handles the transition from `SUBMITTED` to `PROVISIONING`. It is responsible for selecting the optimal fleet and provisioning the underlying compute resources.

- **Selection**: Selects jobs where `status == JobStatus.SUBMITTED`. [src/dstack/_internal/server/background/pipeline_tasks/jobs_submitted.py:228-245]()
- **Provisioning Logic**: 
    1. Checks for available idle instances in existing fleets. [src/dstack/_internal/server/background/pipeline_tasks/jobs_submitted.py:535-550]()
    2. If no instance is available, it invokes the backend's provisioning logic (e.g., `create_instance` or `run_job`). [src/dstack/_internal/server/background/pipeline_tasks/jobs_submitted.py:844-860]()
    3. Handles volume attachments before moving the job to `PROVISIONING`. [src/dstack/_internal/server/background/pipeline_tasks/jobs_submitted.py:1003-1020]()

### 2. JobRunningPipeline
Monitors active jobs and handles the complex handoff to the `dstack-runner` on the instance.

```mermaid
sequenceDiagram
    participant Pipeline as JobRunningWorker
    participant Shim as dstack-shim (Port 3000)
    participant Runner as dstack-runner (Port 3001)

    Note over Pipeline: Status: PROVISIONING
    Pipeline->>Shim: GET /healthcheck
    Pipeline->>Shim: POST /api/submit (JobSpec)
    Note over Pipeline: Status: PULLING
    loop Check Pull Status
        Pipeline->>Shim: GET /api/pull
    end
    Note over Pipeline: Status: RUNNING
    Pipeline->>Runner: POST /api/submit (JobSpec)
    loop Monitor Health
        Pipeline->>Runner: GET /api/state
    end
```

- **Connectivity**: Uses `RunnerClient` and `ShimClient` to communicate with the instance, often over an SSH tunnel via `runner_ssh_tunnel`. [src/dstack/_internal/server/background/pipeline_tasks/jobs_running.py:106-107]()
- **Health Checks**: If a runner is unreachable for more than `JOB_DISCONNECTED_RETRY_TIMEOUT` (2 minutes), the job is marked as interrupted. [src/dstack/_internal/server/background/pipeline_tasks/jobs_running.py:128-129]()

**Sources:**
- [src/dstack/_internal/server/background/pipeline_tasks/jobs_running.py:227-315]()
- [src/dstack/_internal/server/background/pipeline_tasks/jobs_running.py:846-860]()

### 3. RunPipeline
Coordinates run-level logic, aggregating the status of one or more jobs.

- **Status Aggregation**: The run status is derived from its jobs: `FAILED > RUNNING > PROVISIONING > SUBMITTED > DONE`. [src/dstack/_internal/server/background/pipeline_tasks/runs/active.py:100-105]()
- **Scaling**: For services, `RunPipeline` calculates the `desired_replica_count` based on metrics (e.g., RPS from gateways) and submits new jobs or terminates excess ones. [src/dstack/_internal/server/background/pipeline_tasks/runs/active.py:141-150]()
- **Retry Logic**: If a job fails with a retryable reason (like `INTERRUPTED_BY_NO_CAPACITY`), `RunPipeline` handles the resubmission attempt if within the `retry.duration`. [src/dstack/_internal/server/background/pipeline_tasks/runs/active.py:136-140]()

**Sources:**
- [src/dstack/_internal/server/background/pipeline_tasks/runs/__init__.py:136-167]()
- [src/dstack/_internal/server/background/pipeline_tasks/runs/active.py:121-169]()

### 4. JobTerminatingPipeline
Ensures clean teardown of resources.

- **Cleanup**: It stops the runner, detaches volumes using `ComputeWithVolumeSupport`, and updates the instance status. [src/dstack/_internal/server/background/pipeline_tasks/jobs_terminating.py:265-285]()
- **Finalization**: Once volumes are detached and the runner is stopped, it marks the job as finished and sets `remove_at` for database cleanup. [src/dstack/_internal/server/background/pipeline_tasks/jobs_terminating.py:315-330]()

**Sources:**
- [src/dstack/_internal/server/background/pipeline_tasks/jobs_terminating.py:169-200]()

---

## Data Flow and Coordination

The system relies on database state as the primary coordination mechanism. The following table maps system actions to the code entities responsible for them.

| Action | Implementation Entity | File Reference |
| :--- | :--- | :--- |
| **Fetch Eligible Jobs** | `Fetcher.fetch()` | [src/dstack/_internal/server/background/pipeline_tasks/base.py:131-135]() |
| **Assign Instance** | `_assign_job_to_fleet_instance` | [src/dstack/_internal/server/background/pipeline_tasks/jobs_submitted.py:252-255]() |
| **Submit to Runner** | `RunnerClient.submit_job` | [src/dstack/_internal/server/services/runner/client.py]() |
| **Calculate Scaling** | `compute_desired_replica_counts` | [src/dstack/_internal/server/background/pipeline_tasks/runs/common.py]() |
| **Process Termination** | `process_terminating_run` | [src/dstack/_internal/server/background/pipeline_tasks/runs/terminating.py:61-65]() |

**Sources:**
- [src/dstack/_internal/server/background/pipeline_tasks/jobs_submitted.py:252-255]()
- [src/dstack/_internal/server/background/pipeline_tasks/runs/active.py:121-169]()
- [src/dstack/_internal/server/background/pipeline_tasks/jobs_running.py:227-315]()

---

# Page: Instance Lifecycle Management

# Instance Lifecycle Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-artifacts.yml](.github/workflows/build-artifacts.yml)
- [.github/workflows/vm-images.yml](.github/workflows/vm-images.yml)
- [src/dstack/_internal/cli/commands/run.py](src/dstack/_internal/cli/commands/run.py)
- [src/dstack/_internal/core/errors.py](src/dstack/_internal/core/errors.py)
- [src/dstack/_internal/core/models/fleets.py](src/dstack/_internal/core/models/fleets.py)
- [src/dstack/_internal/core/models/profiles.py](src/dstack/_internal/core/models/profiles.py)
- [src/dstack/_internal/core/models/resources.py](src/dstack/_internal/core/models/resources.py)
- [src/dstack/_internal/server/background/pipeline_tasks/instances/cloud_provisioning.py](src/dstack/_internal/server/background/pipeline_tasks/instances/cloud_provisioning.py)
- [src/dstack/_internal/server/services/backends/provisioning.py](src/dstack/_internal/server/services/backends/provisioning.py)
- [src/dstack/_internal/server/services/fleets.py](src/dstack/_internal/server/services/fleets.py)
- [src/dstack/_internal/server/services/instances.py](src/dstack/_internal/server/services/instances.py)
- [src/tests/_internal/core/models/test_resources.py](src/tests/_internal/core/models/test_resources.py)
- [src/tests/_internal/server/background/pipeline_tasks/test_instances/test_cloud_provisioning.py](src/tests/_internal/server/background/pipeline_tasks/test_instances/test_cloud_provisioning.py)
- [src/tests/_internal/server/routers/test_fleets.py](src/tests/_internal/server/routers/test_fleets.py)
- [src/tests/_internal/server/services/backends/test_provisioning.py](src/tests/_internal/server/services/backends/test_provisioning.py)
- [src/tests/_internal/server/services/test_instances.py](src/tests/_internal/server/services/test_instances.py)

</details>



## Purpose and Scope

This document describes the instance lifecycle management system in dstack, which handles the complete lifecycle of compute instances from creation through termination. The system is implemented as a background task processor that continuously monitors and manages instance states, performs health checks, handles provisioning, and orchestrates termination.

For information about job processing and task execution on instances, see [Job Processing Pipeline](#2.4). For fleet management and instance pool configuration, see [Fleets](#6.3).

**Sources:** [src/dstack/_internal/server/services/instances.py:1-68]()

---

## Instance State Machine

Instances in dstack progress through a well-defined state machine. The background task processor continuously evaluates each instance and transitions it to the appropriate state based on provisioning status, health checks, job assignments, and termination policies.

```mermaid
stateDiagram-v2
    [*] --> PENDING: Instance created
    
    PENDING --> PROVISIONING: Remote instance deployed\nor cloud instance launched
    PENDING --> TERMINATED: Provisioning timeout\nor no offers
    
    PROVISIONING --> IDLE: Health check passes\n(no jobs assigned)
    PROVISIONING --> BUSY: Health check passes\n(jobs assigned)
    PROVISIONING --> TERMINATING: Health check timeout\nor provisioning deadline
    
    IDLE --> BUSY: Job assigned
    IDLE --> TERMINATING: Idle timeout\nor termination deadline\nor unreachable
    
    BUSY --> IDLE: All jobs finished
    BUSY --> TERMINATING: Jobs finished\n(on-demand instance)\nor unreachable
    
    TERMINATING --> TERMINATED: Backend termination\nconfirmed
    
    TERMINATED --> [*]
```

**Key State Transitions:**

The function `switch_instance_status` [src/dstack/_internal/server/services/instances.py:71-101]() is responsible for updating the `InstanceModel.status` and emitting status change events.

| From State | To State | Trigger | Handling logic |
|------------|----------|---------|------------------|
| PENDING | PROVISIONING | Instance creation succeeds | Handled in provisioning pipelines |
| PROVISIONING | IDLE/BUSY | Health check passes | `InstanceStatus.IDLE` or `InstanceStatus.BUSY` [src/dstack/_internal/core/models/instances.py:28]() |
| IDLE | TERMINATING | Idle duration expired | Marks status as `TERMINATING` [src/dstack/_internal/core/models/fleets.py:39]() |
| BUSY | TERMINATING | Jobs finished (for on-demand) | Evaluated by background monitors |
| TERMINATING | TERMINATED | Backend confirms termination | Final state `TERMINATED` [src/dstack/_internal/core/models/instances.py:28]() |

**Sources:** [src/dstack/_internal/server/services/instances.py:71-150](), [src/dstack/_internal/core/models/instances.py:22-35]()

---

## Background Processing Architecture

The instance lifecycle is managed by background tasks that query for instances requiring attention. These tasks use database-level locking to ensure each instance is processed by at most one worker.

```mermaid
graph TB
    subgraph "Code Entity Space"
        Task["Background Task"]
        Switch["switch_instance_status()"]
        Model["InstanceModel"]
        DB["SQLAlchemy Session"]
    end

    Task -->|"Check Status"| Model
    Task -->|"Update State"| Switch
    Switch -->|"Commit"| DB
    DB -->|"Update"| Model
```

**Key Constants:**

| Constant | Value | Purpose |
|----------|-------|---------|
| `DEFAULT_RUN_TERMINATION_IDLE_TIME` | 300s (5m) | Default idle time before terminating run instances [src/dstack/_internal/core/models/profiles.py:25]() |
| `DEFAULT_FLEET_TERMINATION_IDLE_TIME` | 259200s (3d) | Default idle time before terminating fleet instances [src/dstack/_internal/core/models/profiles.py:26]() |

**Sources:** [src/dstack/_internal/core/models/profiles.py:23-29](), [src/dstack/_internal/server/services/instances.py:71-101]()

---

## Instance Creation and Provisioning

Instance creation handles cloud-based instances by selecting offers and provisioning compute resources via backend implementations.

### Offer Selection and Requirements
The system selects instances based on `Requirements` [src/dstack/_internal/core/models/runs.py:50]() which include CPU [src/dstack/_internal/core/models/resources.py:141](), GPU [src/dstack/_internal/core/models/resources.py:215](), and Memory [src/dstack/_internal/core/models/resources.py:78]() specifications.

### Provisioning Image Resolution
During provisioning, the system resolves the correct Docker image for the instance using `resolve_provisioning_image` [src/dstack/_internal/server/services/backends/provisioning.py:97-108](). This includes patching images for specific hardware features like AWS EFA (Elastic Fabric Adapter) [src/dstack/_internal/server/services/backends/provisioning.py:111-136]().

```mermaid
graph TD
    Resolve["resolve_provisioning_image()"]
    PatchEFA["_patch_base_image_for_aws_efa()"]
    Defaults["apply_server_docker_defaults()"]

    Resolve --> Defaults
    Resolve -->|"If AWS"| PatchEFA
    PatchEFA -->|"Check patterns"| Patterns["_AWS_EFA_ENABLED_INSTANCE_TYPE_PATTERNS"]
```

**Sources:** [src/dstack/_internal/server/services/backends/provisioning.py:13-136](), [src/dstack/_internal/core/models/resources.py:132-215]()

---

## Instance Health Checking

Health checking verifies that instances are reachable and functioning correctly. The `get_instance_health_checks` function [src/dstack/_internal/server/services/instances.py:157-173]() retrieves history from the `InstanceHealthCheckModel` [src/dstack/_internal/server/models.py:53]().

**Health Check Components:**
- **Reachability**: Verified via `ShimClient` communication [src/dstack/_internal/server/services/instances.py:64]().
- **GPU Health**: Collected via DCGM (Data Center GPU Manager) metrics, represented by `DCGMHealthResponse` [src/dstack/_internal/server/schemas/health/dcgm.py:58]().
- **Status Mapping**: Health status transitions between `HEALTHY`, `WARNING`, and `FAILURE` [src/dstack/_internal/core/models/health.py:21]().

**Sources:** [src/dstack/_internal/server/services/instances.py:157-200](), [src/dstack/_internal/core/models/health.py:21-21]()

---

## Instance Termination Flow

Instance termination is triggered by idle timeouts, manual deletion, or failures.

1. **Termination Policy**: Controlled by `TerminationPolicy` (e.g., `DESTROY_AFTER_IDLE`) [src/dstack/_internal/core/models/profiles.py:42]().
2. **Status Update**: The instance is moved to `TERMINATING` status. `InstanceTerminationReason` [src/dstack/_internal/core/models/instances.py:29]() must be provided.
3. **Backend Execution**: The backend implementation handles the actual resource deletion.
4. **Finalization**: Once confirmed, status moves to `TERMINATED`.

**Termination Reasons:**
- `IDLE_TIMEOUT`: Instance exceeded its allowed idle time.
- `ERROR`: A failure occurred during provisioning or execution [src/dstack/_internal/server/services/instances.py:85]().
- `SUCCESS`: Task completed and policy dictates destruction.

**Sources:** [src/dstack/_internal/server/services/instances.py:71-150](), [src/dstack/_internal/core/models/profiles.py:42-45]()

---

## Key Data Models

### InstanceModel
The `InstanceModel` [src/dstack/_internal/server/models.py:62]() tracks the persistent state of a compute resource in the database.

| Field | Type | Purpose |
|-------|------|---------|
| `status` | `InstanceStatus` | Lifecycle state [src/dstack/_internal/core/models/instances.py:28]() |
| `termination_reason` | `InstanceTerminationReason` | Why the instance was stopped [src/dstack/_internal/core/models/instances.py:29]() |
| `project_id` | `UUID` | Ownership context |
| `instance_num` | `int` | Human-readable index within a fleet |

### JobProvisioningData
`JobProvisioningData` [src/dstack/_internal/core/models/runs.py:49]() contains the runtime information required to connect to and use the instance, including `hostname`, `ssh_port`, and `backend` type.

**Sources:** [src/dstack/_internal/server/models.py:62-63](), [src/dstack/_internal/core/models/instances.py:22-35](), [src/dstack/_internal/core/models/runs.py:48-53]()

---

# Page: Background Tasks System

# Background Tasks System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/types/fleet.d.ts](frontend/src/types/fleet.d.ts)
- [src/dstack/_internal/server/background/__init__.py](src/dstack/_internal/server/background/__init__.py)
- [src/dstack/_internal/server/background/pipeline_tasks/__init__.py](src/dstack/_internal/server/background/pipeline_tasks/__init__.py)
- [src/dstack/_internal/server/background/pipeline_tasks/base.py](src/dstack/_internal/server/background/pipeline_tasks/base.py)
- [src/dstack/_internal/server/background/pipeline_tasks/compute_groups.py](src/dstack/_internal/server/background/pipeline_tasks/compute_groups.py)
- [src/dstack/_internal/server/background/pipeline_tasks/fleets.py](src/dstack/_internal/server/background/pipeline_tasks/fleets.py)
- [src/dstack/_internal/server/background/pipeline_tasks/gateway_replicas.py](src/dstack/_internal/server/background/pipeline_tasks/gateway_replicas.py)
- [src/dstack/_internal/server/background/pipeline_tasks/gateways.py](src/dstack/_internal/server/background/pipeline_tasks/gateways.py)
- [src/dstack/_internal/server/background/pipeline_tasks/instances/common.py](src/dstack/_internal/server/background/pipeline_tasks/instances/common.py)
- [src/dstack/_internal/server/background/pipeline_tasks/placement_groups.py](src/dstack/_internal/server/background/pipeline_tasks/placement_groups.py)
- [src/dstack/_internal/server/background/pipeline_tasks/volumes.py](src/dstack/_internal/server/background/pipeline_tasks/volumes.py)
- [src/dstack/_internal/server/background/scheduled_tasks/__init__.py](src/dstack/_internal/server/background/scheduled_tasks/__init__.py)
- [src/dstack/_internal/server/background/scheduled_tasks/gateways.py](src/dstack/_internal/server/background/scheduled_tasks/gateways.py)
- [src/dstack/_internal/server/background/scheduled_tasks/offers_catalog.py](src/dstack/_internal/server/background/scheduled_tasks/offers_catalog.py)
- [src/dstack/_internal/server/migrations/versions/2026/03_30_0841_e9d81c97c042_add_jobmodel_graceful_termination_.py](src/dstack/_internal/server/migrations/versions/2026/03_30_0841_e9d81c97c042_add_jobmodel_graceful_termination_.py)
- [src/dstack/_internal/server/migrations/versions/2026/07_27_0552_d35995d56249_add_gateway_scaling_fields.py](src/dstack/_internal/server/migrations/versions/2026/07_27_0552_d35995d56249_add_gateway_scaling_fields.py)
- [src/dstack/_internal/server/migrations/versions/2026/07_27_0555_dd83c131e78f_add_gatewaycomputemodel_scale_in.py](src/dstack/_internal/server/migrations/versions/2026/07_27_0555_dd83c131e78f_add_gatewaycomputemodel_scale_in.py)
- [src/tests/_internal/server/background/pipeline_tasks/test_fleets.py](src/tests/_internal/server/background/pipeline_tasks/test_fleets.py)
- [src/tests/_internal/server/background/pipeline_tasks/test_gateway_replicas.py](src/tests/_internal/server/background/pipeline_tasks/test_gateway_replicas.py)
- [src/tests/_internal/server/background/pipeline_tasks/test_gateways.py](src/tests/_internal/server/background/pipeline_tasks/test_gateways.py)

</details>



The background tasks system in `dstack` is responsible for asynchronous orchestration, resource lifecycle management, and periodic maintenance. It is divided into two primary subsystems: **Pipeline Tasks**, which handle high-throughput state transitions for core entities (runs, jobs, instances), and **Scheduled Tasks**, which handle periodic maintenance and infrastructure health.

## Overview

The system ensures that long-running operations—such as provisioning cloud instances, pulling Docker images, or reconciling gateway connections—do not block the main API server.

```mermaid
graph TD
    subgraph "Server Background System"
        PM["PipelineManager"]
        AS["AsyncIOScheduler"]
        
        subgraph "Pipeline Tasks (High Throughput)"
            FP["FleetPipeline"]
            IP["InstancePipeline"]
            JP["JobPipelines (Sub/Run/Term)"]
            GP["GatewayPipeline"]
        end
        
        subgraph "Scheduled Tasks (Periodic)"
            GC["Gateway Connection Processor"]
            OC["Offers Catalog Preloader"]
            IV["Idle Volume Processor"]
        end
    end

    PM --> FP & IP & JP & GP
    AS --> GC & OC & IV

    FP & IP & JP & GP --> DB[(Database)]
    GC & OC & IV --> DB
```

Sources: [src/dstack/_internal/server/background/pipeline_tasks/__init__.py:31-48](), [src/dstack/_internal/server/background/scheduled_tasks/__init__.py:37-62]()

## Pipeline Tasks System

The Pipeline system is designed for tasks that run frequently and require row-level locking for extended periods. It follows a **Fetcher-Worker-Heartbeater** pattern.

### Architecture

Each `Pipeline` consists of:
1.  **Fetcher**: Queries the database for eligible items, applies a lock, and places them in an internal `asyncio.Queue`.
2.  **Workers**: A pool of concurrent workers that pull items from the queue and execute the business logic.
3.  **Heartbeater**: Periodically updates the `lock_expires_at` timestamp in the database for items currently being processed to prevent other server replicas from hijacking the task.

```mermaid
graph LR
    subgraph "Pipeline Instance"
        F["Fetcher"] --> Q["asyncio.Queue"]
        Q --> W1["Worker 1"]
        Q --> W2["Worker 2"]
        Q --> Wn["Worker N"]
        H["Heartbeater"] -.->|"Extends Locks"| DB[(Database)]
    end
    DB --> F
    W1 & W2 & Wn --> DB
```

Sources: [src/dstack/_internal/server/background/pipeline_tasks/base.py:67-85](), [src/dstack/_internal/server/background/pipeline_tasks/base.py:166-180]()

### Fetching and Locking

The `Fetcher` selects items where `lock_expires_at` is null or in the past, and `last_processed_at` exceeds the `min_processing_interval`.

| Component | Code Entity | Role |
|-----------|-------------|------|
| Base Item | `PipelineItem` | Holds `id`, `lock_token`, and `lock_expires_at`. |
| Lock Logic | `with_for_update(skip_locked=True)` | Database-level concurrency control. |
| Pipeline Hinter | `PipelineHinter` | Allows API routes to trigger an immediate fetch when an entity changes. |

Sources: [src/dstack/_internal/server/background/pipeline_tasks/base.py:34-44](), [src/dstack/_internal/server/background/pipeline_tasks/fleets.py:168-175](), [src/dstack/_internal/server/background/pipeline_tasks/__init__.py:80-94]()

### Key Pipelines

| Pipeline Class | Model | Purpose |
|----------------|-------|---------|
| `FleetPipeline` | `FleetModel` | Reconciles fleet instance counts and placement groups. |
| `JobSubmittedPipeline` | `JobModel` | Provisions instances for newly submitted jobs. |
| `JobRunningPipeline` | `JobModel` | Monitors health, probes, and shim status for running jobs. |
| `InstancePipeline` | `InstanceModel` | Manages cloud VM lifecycle (Provisioning -> Running -> Terminating). |
| `GatewayPipeline` | `GatewayModel` | Manages top-level gateway state and replica scaling. |
| `VolumePipeline` | `VolumeModel` | Handles cloud volume creation, attachment, and deletion. |

Sources: [src/dstack/_internal/server/background/pipeline_tasks/__init__.py:35-48]()

## Scheduled Tasks System

Scheduled tasks use `APScheduler` for operations that are less frequent or do not require complex per-item state machine transitions.

| Task Function | Interval | Purpose |
|---------------|----------|---------|
| `init_gateways_in_background` | Once at start | Initializes gateway infrastructure. |
| `preload_offers_catalog` | 10 minutes | Refreshes the `gpuhunt` cache for instance pricing/availability. |
| `process_gateways_connections` | 15 seconds | Maintains SSH tunnels to gateways and collects traffic stats. |
| `process_idle_volumes` | 60 seconds | Identifies and cleans up unattached volumes. |
| `process_probes` | 3 seconds | Executes health probes for active services. |

Sources: [src/dstack/_internal/server/background/scheduled_tasks/__init__.py:43-61]()

## Gateway Background Processing

Gateways require specialized background coordination to manage both the cloud infrastructure (VMs) and the network connectivity (SSH tunnels).

### Gateway Replica Reconciliation
The `GatewayPipeline` and `GatewayReplicaPipeline` work together to ensure the `desired_replica_count` matches the actual number of `GatewayComputeModel` entries.

1.  **Scaling Up**: If `desired_replica_count` > active replicas, `GatewayWorker` creates new `GatewayComputeModel` entries.
2.  **Provisioning**: `GatewayReplicaWorker` calls the backend (e.g., AWS, GCP) to provision the VM.
3.  **Connection**: Once a replica is `RUNNING`, the scheduled `process_gateways_connections` task establishes an SSH tunnel using `gateway_connections_pool`.

```mermaid
sequenceDiagram
    participant GP as GatewayPipeline
    participant GRP as GatewayReplicaPipeline
    participant SC as process_gateways_connections
    participant CP as gateway_connections_pool

    GP->>DB: Detect replica mismatch
    GP->>DB: Create GatewayComputeModel (SUBMITTED)
    GRP->>DB: Fetch SUBMITTED replica
    GRP->>Cloud: Provision VM
    GRP->>DB: Update status to RUNNING
    SC->>DB: Fetch RUNNING replicas
    SC->>CP: init/check SSH tunnel
    CP->>Cloud: Open Tunnel
```

Sources: [src/dstack/_internal/server/background/pipeline_tasks/gateways.py:164-172](), [src/dstack/_internal/server/background/pipeline_tasks/gateway_replicas.py:138-166](), [src/dstack/_internal/server/background/scheduled_tasks/gateways.py:26-54]()

## Coordination and Locking

To prevent race conditions in multi-replica server deployments, the system uses two types of locks:

1.  **Row-level Locks**: Used by Pipelines via `lock_token` and `lock_owner` columns in the database. Only the server instance that owns the token can process the row.
2.  **Advisory Locks**: Used by Scheduled Tasks (e.g., `gateway_tunnels`) to ensure only one server process manages infrastructure that cannot be partitioned by row (like global SSH tunnel state).

Sources: [src/dstack/_internal/server/background/pipeline_tasks/base.py:204-214](), [src/dstack/_internal/server/background/scheduled_tasks/gateways.py:48-52]()

---

# Page: Services Layer

# Services Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/pages/Project/Secrets/index.tsx](frontend/src/pages/Project/Secrets/index.tsx)
- [frontend/src/pages/Project/utils.ts](frontend/src/pages/Project/utils.ts)
- [src/dstack/_internal/cli/commands/export.py](src/dstack/_internal/cli/commands/export.py)
- [src/dstack/_internal/core/compatibility/exports.py](src/dstack/_internal/core/compatibility/exports.py)
- [src/dstack/_internal/core/models/events.py](src/dstack/_internal/core/models/events.py)
- [src/dstack/_internal/core/models/exports.py](src/dstack/_internal/core/models/exports.py)
- [src/dstack/_internal/core/models/projects.py](src/dstack/_internal/core/models/projects.py)
- [src/dstack/_internal/core/models/users.py](src/dstack/_internal/core/models/users.py)
- [src/dstack/_internal/server/db.py](src/dstack/_internal/server/db.py)
- [src/dstack/_internal/server/migrations/versions/2026/07_23_0822_0ebd6564f375_add_eventtargetmodel_entity_fleet_id.py](src/dstack/_internal/server/migrations/versions/2026/07_23_0822_0ebd6564f375_add_eventtargetmodel_entity_fleet_id.py)
- [src/dstack/_internal/server/migrations/versions/2026/07_23_0825_4d3cbb932bb2_backfill_eventtargetmodel_entity_fleet_.py](src/dstack/_internal/server/migrations/versions/2026/07_23_0825_4d3cbb932bb2_backfill_eventtargetmodel_entity_fleet_.py)
- [src/dstack/_internal/server/routers/exports.py](src/dstack/_internal/server/routers/exports.py)
- [src/dstack/_internal/server/routers/projects.py](src/dstack/_internal/server/routers/projects.py)
- [src/dstack/_internal/server/routers/secrets.py](src/dstack/_internal/server/routers/secrets.py)
- [src/dstack/_internal/server/routers/users.py](src/dstack/_internal/server/routers/users.py)
- [src/dstack/_internal/server/schemas/exports.py](src/dstack/_internal/server/schemas/exports.py)
- [src/dstack/_internal/server/schemas/projects.py](src/dstack/_internal/server/schemas/projects.py)
- [src/dstack/_internal/server/schemas/users.py](src/dstack/_internal/server/schemas/users.py)
- [src/dstack/_internal/server/services/events.py](src/dstack/_internal/server/services/events.py)
- [src/dstack/_internal/server/services/exports.py](src/dstack/_internal/server/services/exports.py)
- [src/dstack/_internal/server/services/locking.py](src/dstack/_internal/server/services/locking.py)
- [src/dstack/_internal/server/services/permissions.py](src/dstack/_internal/server/services/permissions.py)
- [src/dstack/_internal/server/services/projects.py](src/dstack/_internal/server/services/projects.py)
- [src/dstack/_internal/server/services/secrets.py](src/dstack/_internal/server/services/secrets.py)
- [src/dstack/_internal/server/services/users.py](src/dstack/_internal/server/services/users.py)
- [src/dstack/_internal/server/utils/otel/__init__.py](src/dstack/_internal/server/utils/otel/__init__.py)
- [src/dstack/api/server/_exports.py](src/dstack/api/server/_exports.py)
- [src/dstack/api/server/_projects.py](src/dstack/api/server/_projects.py)
- [src/dstack/api/server/_users.py](src/dstack/api/server/_users.py)
- [src/tests/_internal/server/routers/test_events.py](src/tests/_internal/server/routers/test_events.py)
- [src/tests/_internal/server/routers/test_exports.py](src/tests/_internal/server/routers/test_exports.py)
- [src/tests/_internal/server/routers/test_projects.py](src/tests/_internal/server/routers/test_projects.py)
- [src/tests/_internal/server/routers/test_secrets.py](src/tests/_internal/server/routers/test_secrets.py)
- [src/tests/_internal/server/routers/test_users.py](src/tests/_internal/server/routers/test_users.py)

</details>



This page documents the services layer in dstack, which provides the core business logic for managing runs, jobs, fleets, backends, volumes, and gateways. These services act as an intermediary between the API layer and the database/backend systems.

## Overview

The services layer is organized as a collection of Python modules in `src/dstack/_internal/server/services/` that encapsulate business logic for different resource types. These services handle validation, state transitions, database operations, and coordination with backend systems.

**Services Layer Architecture**

```mermaid
graph TB
    subgraph "API Layer"
        RunsRouter["runs.py router"]
        FleetsRouter["fleets.py router"]
        BackendsRouter["backends.py router"]
    end
    
    subgraph "Services Layer"
        RunsService["runs.py"]
        JobsService["jobs/"]
        FleetsService["fleets.py"]
        BackendsService["backends/"]
        VolumesService["volumes.py"]
        GatewaysService["gateways.py"]
        InstancesService["instances.py"]
        ProjectsService["projects.py"]
        UsersService["users.py"]
    end
    
    subgraph "Background Tasks"
        ProcessSubmittedJobs["process_submitted_jobs"]
        ProcessRunningJobs["process_running_jobs"]
        ProcessRuns["process_runs"]
    end
    
    subgraph "Data Layer"
        DB[("Database\nRunModel\nJobModel\nInstanceModel")]
    end
    
    subgraph "Backend Layer"
        Backends["Backend Implementations"]
    end
    
    RunsRouter --> RunsService
    FleetsRouter --> FleetsService
    BackendsRouter --> BackendsService
    
    RunsService --> JobsService
    RunsService --> DB
    
    ProcessSubmittedJobs --> RunsService
    ProcessSubmittedJobs --> JobsService
    ProcessSubmittedJobs --> BackendsService
    
    ProcessRunningJobs --> JobsService
    ProcessRuns --> RunsService
    
    JobsService --> DB
    FleetsService --> DB
    BackendsService --> Backends
    VolumesService --> DB
```

Sources:
- [src/dstack/_internal/server/services/runs.py:1-100]()
- [src/dstack/_internal/server/services/projects.py:1-57]()
- [src/dstack/_internal/server/services/users.py:1-41]()

## Locking Patterns

dstack employs a multi-layered locking strategy to ensure data consistency across concurrent requests and background tasks. The locking mechanism varies based on the underlying database dialect.

### Advisory Locks vs. In-Memory Locks
- **PostgreSQL**: Uses native advisory locks via `pg_advisory_lock` and `pg_try_advisory_lock`. These are often used as transaction-level locks (`pg_advisory_xact_lock`) which are automatically released when the transaction ends [src/dstack/_internal/server/services/locking.py:125-169]().
- **SQLite**: Since SQLite lacks native advisory locks, dstack falls back to an `InMemoryResourceLocker` using `asyncio.Lock` [src/dstack/_internal/server/services/locking.py:54-69]().

### Resource-Specific Locking
Common locking namespaces include:
- `GLOBAL_EXPORTS_LOCK_NAMESPACE`: Used when creating or updating global exports to prevent naming collisions and inconsistent state across projects [src/dstack/_internal/server/services/exports.py:144-150]().
- `export_names_{project_name}`: Project-scoped lock for export creation [src/dstack/_internal/server/services/exports.py:122-132]().

Sources:
- [src/dstack/_internal/server/services/locking.py:1-182]()
- [src/dstack/_internal/server/services/exports.py:122-150]()

## User and Project Services

These services manage the foundational identity and organizational structures of the dstack server.

### User Service (`users.py`)
Handles user lifecycle, authentication tokens, and SSH key generation.
- **Admin Initialization**: Automatically creates an admin user on startup, potentially using `DSTACK_SERVER_ADMIN_TOKEN` [src/dstack/_internal/server/services/users.py:46-56]().
- **SSH Key Management**: Every user is provisioned with a unique RSA key pair for accessing instances [src/dstack/_internal/server/services/users.py:177-188]().
- **Token Hashing**: Tokens are stored as hashes (`token_hash`) while the plaintext is stored in a `DecryptedString` field [src/dstack/_internal/server/services/users.py:178-188]().

### Project Service (`projects.py`)
Manages projects, memberships, and backend assignments.
- **Default Project**: Ensures a `main` project exists for every installation [src/dstack/_internal/server/services/projects.py:60-75]().
- **Quotas**: Enforces project creation limits for non-admin users [src/dstack/_internal/server/services/projects.py:187-194]().
- **Access Control**: Projects can be `is_public`, allowing visibility to non-members, though administrative actions still require membership roles [src/dstack/_internal/server/services/projects.py:90-116]().

Sources:
- [src/dstack/_internal/server/services/users.py:46-199]()
- [src/dstack/_internal/server/services/projects.py:60-195]()

## Events System

The events service (`events.py`) provides a unified way to record audit logs and system transitions.

**Event Emission Flow**

```mermaid
sequenceDiagram
    participant Service as Any Service
    participant Events as events.emit()
    participant DB as EventModel
    
    Service->>Events: emit(message, actor, targets)
    Note over Events: actor = UserActor or SystemActor
    Note over Events: targets = List[Target(model)]
    Events->>DB: Add EventModel to session
    Events->>DB: Add EventTargetModel for each target
    Note over Service: session.commit() saves events
```

### Actor and Target Models
- **Actors**: Can be a `UserActor` (representing a person) or a `SystemActor` (representing background automation) [src/dstack/_internal/server/services/events.py:34-61]().
- **Targets**: Events are linked to specific entities (Run, Job, Fleet, etc.) via `EventTargetModel`. This allows the UI to show a "History" tab for any specific resource [src/dstack/_internal/server/services/events.py:67-183]().

Sources:
- [src/dstack/_internal/server/services/events.py:1-207]()
- [src/tests/_internal/server/routers/test_events.py:38-115]()

## Runs and Jobs Services

### Runs Service
The runs service (`src/dstack/_internal/server/services/runs.py`) is the primary service for managing run lifecycle, from planning to execution to termination.

| Function | Purpose | Key Operations |
|----------|---------|----------------|
| `get_plan()` | Plan run execution | Generate offers, calculate costs, validate configuration [src/dstack/_internal/server/services/runs.py:305-407]() |
| `submit_run()` | Submit new run | Create run and initial jobs, generate run name [src/dstack/_internal/server/services/runs.py:486-578]() |
| `stop_runs()` | Terminate runs | Graceful or abort termination [src/dstack/_internal/server/services/runs.py:410-484]() |

### Jobs Service
The jobs service (`src/dstack/_internal/server/services/jobs/`) handles job configuration and volume management.

**Job Configurator Pattern**
dstack uses a configurator pattern to build `JobSpec` objects from `RunSpec` based on the run type (Task, Service, or Dev-Environment) [src/dstack/_internal/server/services/jobs/__init__.py:69-88]().

Sources:
- [src/dstack/_internal/server/services/runs.py:305-578]()
- [src/dstack/_internal/server/services/jobs/__init__.py:1-117]()

## Backends and Exports

### Backends Service
Manages backend configurations and coordinates offer discovery across cloud providers.
- **Offer Discovery**: Aggregates instance offers from all configured project backends, filtering by requirements and sorting by price [src/dstack/_internal/server/services/backends/__init__.py:136-235]().

### Exports Service
Allows sharing resources (Fleets, Gateways) between projects.
- **Global Exports**: Admin-created exports that are automatically imported into all projects [src/dstack/_internal/server/services/exports.py:134-170]().
- **Consistency**: Uses advisory locks to prevent concurrent modifications to the export/import graph [src/dstack/_internal/server/services/exports.py:47-93]().

Sources:
- [src/dstack/_internal/server/services/backends/__init__.py:45-235]()
- [src/dstack/_internal/server/services/exports.py:105-186]()

## Database Interaction Patterns

Services typically follow a standard pattern for DB interactions:
1. **Fetch for Update**: Use `with_for_update()` to lock rows in PostgreSQL [src/dstack/_internal/server/services/exports.py:91]().
2. **Model Conversion**: Convert SQLAlchemy models to Pydantic schemas (e.g., `user_model_to_user`) before returning to the API layer [src/dstack/_internal/server/services/users.py:255-272]().
3. **Pagination**: Implemented at the service level using `prev_created_at` and `prev_id` filters to ensure stable ordering across pages [src/dstack/_internal/server/services/projects.py:117-145]().

Sources:
- [src/dstack/_internal/server/services/projects.py:117-158]()
- [src/dstack/_internal/server/services/users.py:105-145]()
- [src/dstack/_internal/server/db.py:91-110]()

---

# Page: Backends

# Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dstack/_internal/core/backends/aws/compute.py](src/dstack/_internal/core/backends/aws/compute.py)
- [src/dstack/_internal/core/backends/azure/compute.py](src/dstack/_internal/core/backends/azure/compute.py)
- [src/dstack/_internal/core/backends/base/compute.py](src/dstack/_internal/core/backends/base/compute.py)
- [src/dstack/_internal/core/backends/base/offers.py](src/dstack/_internal/core/backends/base/offers.py)
- [src/dstack/_internal/core/backends/configurators.py](src/dstack/_internal/core/backends/configurators.py)
- [src/dstack/_internal/core/backends/gcp/compute.py](src/dstack/_internal/core/backends/gcp/compute.py)
- [src/dstack/_internal/core/backends/gcp/resources.py](src/dstack/_internal/core/backends/gcp/resources.py)
- [src/dstack/_internal/core/backends/lambdalabs/compute.py](src/dstack/_internal/core/backends/lambdalabs/compute.py)
- [src/dstack/_internal/core/backends/models.py](src/dstack/_internal/core/backends/models.py)
- [src/dstack/_internal/core/backends/nebius/compute.py](src/dstack/_internal/core/backends/nebius/compute.py)
- [src/dstack/_internal/core/backends/oci/compute.py](src/dstack/_internal/core/backends/oci/compute.py)
- [src/dstack/_internal/core/models/backends/__init__.py](src/dstack/_internal/core/models/backends/__init__.py)
- [src/dstack/_internal/core/models/backends/base.py](src/dstack/_internal/core/models/backends/base.py)
- [src/dstack/_internal/core/models/instances.py](src/dstack/_internal/core/models/instances.py)
- [src/dstack/_internal/server/routers/backends.py](src/dstack/_internal/server/routers/backends.py)
- [src/dstack/_internal/server/services/backends/__init__.py](src/dstack/_internal/server/services/backends/__init__.py)
- [src/dstack/_internal/server/services/config.py](src/dstack/_internal/server/services/config.py)
- [src/tests/_internal/server/routers/test_backends.py](src/tests/_internal/server/routers/test_backends.py)
- [src/tests/_internal/server/services/test_config.py](src/tests/_internal/server/services/test_config.py)

</details>



The backends system is a core component of dstack that enables provisioning and management of compute resources across different cloud providers, marketplaces, and on-premises infrastructure. Backends provide a unified abstraction layer that allows dstack to work consistently across diverse compute environments while leveraging each platform's specific capabilities.

For information about configuration of backends, see the Server Configuration documentation. For information about the runners that execute within provisioned instances, see [Execution Layer](#4).

## Backend Architecture

The backend system follows a modular architecture with a base `Compute` interface that defines the common methods all backends must implement. This is extended by various capability-specific interfaces that backends can implement based on the features they support.

```mermaid
graph TD
    subgraph "Server Components"
        Services["Services\n(runs, fleets, volumes)"]
        BackgroundTasks["Background Tasks\n(process_instances, process_jobs)"]
    end
    
    subgraph "Backend Abstraction Layer"
        Compute["Compute Interface\n(base/compute.py)"]
        CreateInstance["ComputeWithCreateInstanceSupport"]
        MultiNode["ComputeWithMultinodeSupport"]
        PlacementGroup["ComputeWithPlacementGroupSupport"]
        Gateway["ComputeWithGatewaySupport"]
        Volume["ComputeWithVolumeSupport"]
    end
    
    subgraph "Backend Implementations"
        CloudBackends["Cloud Backends\n(AWS, GCP, Azure, OCI, Nebius)"]
        MarketplaceBackends["GPU Backends\n(Lambda, RunPod, etc.)"]
        OnPremBackends["On-Prem Backends\n(Kubernetes, Slurm)"]
    end
    
    subgraph "Cloud Resources"
        VMs["Virtual Machines"]
        Containers["Containers"]
        Disks["Storage Volumes"]
        Networks["Networks & Gateways"]
    end
    
    Services --> Compute
    BackgroundTasks --> Compute
    
    Compute --> CreateInstance
    Compute --> MultiNode
    Compute --> PlacementGroup
    Compute --> Gateway
    Compute --> Volume
    
    CreateInstance --> CloudBackends
    CreateInstance --> MarketplaceBackends
    MultiNode --> CloudBackends
    PlacementGroup --> CloudBackends
    Gateway --> CloudBackends
    Gateway --> OnPremBackends
    Volume --> CloudBackends
    Volume --> MarketplaceBackends
    
    CloudBackends --> VMs
    CloudBackends --> Disks
    CloudBackends --> Networks
    MarketplaceBackends --> Containers
    OnPremBackends --> Containers
    OnPremBackends --> Networks
```

Sources: [src/dstack/_internal/core/backends/base/compute.py:105-128](), [src/dstack/_internal/core/backends/aws/compute.py:116-128](), [src/dstack/_internal/core/backends/gcp/compute.py:105-117]()

## Backend Interfaces

The backend system is built on a hierarchy of interfaces that define the capabilities each backend can provide. For a deep dive into these interfaces, see [Backend Architecture](#3.1).

### Base Compute Interface

The `Compute` abstract base class defines the minimal functionality all backends must implement:

```mermaid
classDiagram
    class Compute {
        <<abstract>>
        +get_offers(requirements, full_offers, unallocated_resources) Iterator[InstanceOfferWithAvailability]
        +run_job(run, job, instance_offer, ...) JobProvisioningData
        +terminate_instance(instance_id, region, backend_data) void
        +update_provisioning_data(provisioning_data, ...) void
    }
    
    class ComputeWithCreateInstanceSupport {
        <<interface>>
        +create_instance(instance_offer, instance_config, placement_group) JobProvisioningData
    }
    
    class ComputeWithMultinodeSupport {
        <<interface>>
    }
    
    class ComputeWithPlacementGroupSupport {
        <<interface>>
        +create_placement_group(placement_group) PlacementGroupProvisioningData
        +delete_placement_group(placement_group) void
    }
    
    class ComputeWithGatewaySupport {
        <<interface>>
        +create_gateway(configuration) GatewayProvisioningData
        +terminate_gateway(instance_id, configuration) void
    }
    
    class ComputeWithVolumeSupport {
        <<interface>>
        +register_volume(volume) VolumeProvisioningData
        +create_volume(volume) VolumeProvisioningData
        +delete_volume(volume) void
        +attach_volume(volume, instance_id) VolumeAttachmentData
        +detach_volume(volume, instance_id, force) void
    }
    
    Compute <|-- ComputeWithCreateInstanceSupport
    Compute <|-- ComputeWithMultinodeSupport
    Compute <|-- ComputeWithPlacementGroupSupport
    Compute <|-- ComputeWithGatewaySupport
    Compute <|-- ComputeWithVolumeSupport
```

Sources: [src/dstack/_internal/core/backends/base/compute.py:105-190](), [src/dstack/_internal/core/backends/base/compute.py:203-210](), [src/dstack/_internal/core/backends/base/compute.py:220-244](), [src/dstack/_internal/core/backends/base/compute.py:247-273](), [src/dstack/_internal/core/backends/base/compute.py:288-336]()

## Backend Types and Implementations

dstack supports various cloud providers and marketplaces. These are broadly categorized into major cloud providers and specialized GPU providers.

### Major Cloud Providers
These backends typically support the full range of features including multinode placement, VPC integration, and managed volumes.
- **AWS**: Implemented in `AWSCompute` [src/dstack/_internal/core/backends/aws/compute.py:116-128]().
- **GCP**: Implemented in `GCPCompute` [src/dstack/_internal/core/backends/gcp/compute.py:105-117]().
- **Azure**: Implemented in `AzureCompute` [src/dstack/_internal/core/backends/azure/compute.py:85-93]().
- **OCI**: Implemented in `OCICompute` [src/dstack/_internal/core/backends/oci/compute.py:55-62]().

For implementation details, see [Cloud Provider Implementations](#3.2).

### GPU and Marketplace Providers
Specialized backends for GPU-heavy workloads, often container-based or simplified VM provisioning.
- **Nebius**: Implemented in `NebiusCompute` [src/dstack/_internal/core/backends/nebius/compute.py:92-100]().
- **Lambda Labs**: Implemented in `LambdaCompute`.
- **RunPod, VastAI, TensorDock**: Specialized implementations for spot GPU marketplaces.

For details, see [GPU Provider Implementations](#3.3).

## Instance Offering System

dstack uses a unified catalog system called `gpuhunt` to discover and filter instances across all backends.

1. **Catalog Querying**: Backends use `get_catalog_offers` [src/dstack/_internal/core/backends/base/offers.py:45-83]() to retrieve baseline data.
2. **Availability Checks**: Each backend implements `get_all_offers_with_availability` [src/dstack/_internal/core/backends/aws/compute.py:160-184]() to check real-time quotas and capacity.
3. **Offer Modifiers**: The system uses `OfferModifier` [src/dstack/_internal/core/backends/base/offers.py:23]() to adjust offer resources (e.g., configurable disk size) based on requirements.

For details, see [Instance Offering System](#3.4).

## Resource Provisioning

Provisioning involves transforming a `JobSpec` or `InstanceConfiguration` into a running resource.

- **User Data**: Backends generate cloud-init scripts using `get_user_data` [src/dstack/_internal/core/backends/base/compute.py:40]() to bootstrap the `dstack-shim`.
- **Networking**: VPC and subnet selection logic (e.g., `check_vpc` in GCP [src/dstack/_internal/core/backends/gcp/resources.py:67-113]()) ensures connectivity.
- **Provisioning Data**: The transition from `JobProvisioningData` to a fully active instance is managed by `update_provisioning_data` [src/dstack/_internal/core/backends/base/compute.py:174-188]().

For details, see [Resource Provisioning](#3.5).

## Kubernetes Backend

The Kubernetes backend is a specialized implementation that treats a K8s cluster as a compute provider. It supports multi-context configuration and maps dstack jobs to Kubernetes Pods.

For details, see [Kubernetes Backend](#3.6).

## Mapping: Code Entities to System Concepts

The following diagram maps high-level provisioning concepts to their specific class implementations within the backend system.

```mermaid
graph LR
    subgraph "Logic Entities"
        Config["Backend Configuration"]
        Discovery["Offer Discovery"]
        Lifecycle["Instance Lifecycle"]
    end

    subgraph "Code Implementation"
        Configurator["Configurator Class\n(e.g., AWSConfigurator)"]
        ComputeClass["Compute Class\n(e.g., AWSCompute)"]
        ProvisioningData["JobProvisioningData\n(core/models/runs.py)"]
    end

    Config --- Configurator
    Discovery --- ComputeClass
    Lifecycle --- ComputeClass
    ComputeClass -- returns --> ProvisioningData

    style Configurator stroke-dasharray: 5 5
    style ComputeClass stroke-width: 2px
```

Sources: [src/dstack/_internal/core/backends/base/compute.py:105](), [src/dstack/_internal/server/services/backends/__init__.py:15-18](), [src/dstack/_internal/core/models/runs.py:73]()

---

# Page: Backend Architecture

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dstack/_internal/core/backends/__init__.py](src/dstack/_internal/core/backends/__init__.py)
- [src/dstack/_internal/core/backends/aws/compute.py](src/dstack/_internal/core/backends/aws/compute.py)
- [src/dstack/_internal/core/backends/azure/compute.py](src/dstack/_internal/core/backends/azure/compute.py)
- [src/dstack/_internal/core/backends/base/compute.py](src/dstack/_internal/core/backends/base/compute.py)
- [src/dstack/_internal/core/backends/base/offers.py](src/dstack/_internal/core/backends/base/offers.py)
- [src/dstack/_internal/core/backends/configurators.py](src/dstack/_internal/core/backends/configurators.py)
- [src/dstack/_internal/core/backends/gcp/compute.py](src/dstack/_internal/core/backends/gcp/compute.py)
- [src/dstack/_internal/core/backends/gcp/resources.py](src/dstack/_internal/core/backends/gcp/resources.py)
- [src/dstack/_internal/core/backends/lambdalabs/compute.py](src/dstack/_internal/core/backends/lambdalabs/compute.py)
- [src/dstack/_internal/core/backends/models.py](src/dstack/_internal/core/backends/models.py)
- [src/dstack/_internal/core/backends/nebius/compute.py](src/dstack/_internal/core/backends/nebius/compute.py)
- [src/dstack/_internal/core/backends/oci/compute.py](src/dstack/_internal/core/backends/oci/compute.py)
- [src/dstack/_internal/core/backends/vultr/__init__.py](src/dstack/_internal/core/backends/vultr/__init__.py)
- [src/dstack/_internal/core/backends/vultr/api_client.py](src/dstack/_internal/core/backends/vultr/api_client.py)
- [src/dstack/_internal/core/models/backends/__init__.py](src/dstack/_internal/core/models/backends/__init__.py)
- [src/dstack/_internal/core/models/backends/base.py](src/dstack/_internal/core/models/backends/base.py)
- [src/dstack/_internal/core/models/instances.py](src/dstack/_internal/core/models/instances.py)
- [src/dstack/_internal/server/routers/backends.py](src/dstack/_internal/server/routers/backends.py)
- [src/dstack/_internal/server/services/backends/__init__.py](src/dstack/_internal/server/services/backends/__init__.py)
- [src/dstack/_internal/server/services/config.py](src/dstack/_internal/server/services/config.py)
- [src/tests/_internal/server/routers/test_backends.py](src/tests/_internal/server/routers/test_backends.py)
- [src/tests/_internal/server/services/test_config.py](src/tests/_internal/server/services/test_config.py)

</details>



## Purpose and Scope

This document explains the architecture of dstack's backend system, which provides abstractions for interacting with various cloud providers and compute platforms. The backend system is responsible for provisioning resources, executing jobs, managing volumes, and more across different infrastructure providers while maintaining a consistent interface.

For information about runner and shim components, see [Runner Architecture](4.1) and [Shim Architecture](4.3) which cover how dstack executes workloads on provisioned instances.

## Core Architecture

The backend architecture is built around a modular design pattern with a core abstract base class (`Compute`) and capability-specific extension interfaces (mixins). This design allows each backend implementation to support different features while maintaining a uniform API.

### The Compute Base Class

At the heart of the backend system is the `Compute` abstract base class, defined in `[src/dstack/_internal/core/backends/base/compute.py:105-189]()`. It defines the fundamental operations all backends must implement.

| Method | Role | Source |
| :--- | :--- | :--- |
| `get_offers` | Returns available instance offers matching specified requirements. | `[src/dstack/_internal/core/backends/base/compute.py:112-137]()` |
| `run_job` | Launches a new instance for a specific job. | `[src/dstack/_internal/core/backends/base/compute.py:140-156]()` |
| `terminate_instance` | Terminates an instance by its provider ID. | `[src/dstack/_internal/core/backends/base/compute.py:159-172]()` |
| `update_provisioning_data` | Asynchronously updates info (IPs, ports) after initial provisioning. | `[src/dstack/_internal/core/backends/base/compute.py:174-188]()` |

**Sources:** `[src/dstack/_internal/core/backends/base/compute.py:105-189]()`

### Extension Interfaces (Mixins)

To support varying capabilities across backends, dstack defines several mixin interfaces. Backends subclass these to signal support for specific features.

**Compute Interface Hierarchy**
```mermaid
classDiagram
    class Compute {
        <<abstract>>
        +get_offers()
        +run_job()
        +terminate_instance()
    }
    
    class ComputeWithCreateInstanceSupport {
        <<interface>>
        +create_instance()
    }
    
    class ComputeWithMultinodeSupport {
        <<interface>>
        +create_compute_group()
    }
    
    class ComputeWithPlacementGroupSupport {
        <<interface>>
        +create_placement_group()
        +delete_placement_group()
    }
    
    class ComputeWithGatewaySupport {
        <<interface>>
        +create_gateway()
        +terminate_gateway()
    }
    
    class ComputeWithVolumeSupport {
        <<interface>>
        +create_volume()
        +delete_volume()
        +attach_volume()
    }
    
    Compute <|-- ComputeWithCreateInstanceSupport
    Compute <|-- ComputeWithMultinodeSupport
    Compute <|-- ComputeWithPlacementGroupSupport
    Compute <|-- ComputeWithGatewaySupport
    Compute <|-- ComputeWithVolumeSupport
```

**Key Mixins:**
- `ComputeWithCreateInstanceSupport`: Used for provisioning standalone instances (e.g., for fleets). `[src/dstack/_internal/core/backends/base/compute.py:227-237]()`
- `ComputeWithMultinodeSupport`: For distributed training across multiple nodes. `[src/dstack/_internal/core/backends/base/compute.py:240-256]()`
- `ComputeWithPlacementGroupSupport`: For backends supporting low-latency node placement. `[src/dstack/_internal/core/backends/base/compute.py:259-281]()`
- `ComputeWithGatewaySupport`: For backends supporting gateway/load-balancer instances. `[src/dstack/_internal/core/backends/base/compute.py:284-307]()`
- `ComputeWithVolumeSupport`: For backends supporting persistent cloud volumes. `[src/dstack/_internal/core/backends/base/compute.py:321-344]()`

**Sources:** `[src/dstack/_internal/core/backends/base/compute.py:191-364]()`

## Configurator System and Lifecycle

The `Configurator` is responsible for the initialization lifecycle of a backend. It handles validation, credential processing, and creation of the `BackendModel` stored in the database.

**Backend Initialization Flow**
```mermaid
sequenceDiagram
    participant Manager as "ServerConfigManager"
    participant Svc as "backends_services"
    participant Configurator as "AWSConfigurator / GCPConfigurator"
    participant DB as "BackendModel (SQLite/Postgres)"

    Manager->>Svc: create_backend(config)
    Svc->>Configurator: validate_config(config)
    Configurator-->>Svc: Success
    Svc->>Configurator: create_backend(project, config)
    Note over Configurator: Encrypts creds & <br/>builds StoredBackendRecord
    Configurator-->>Svc: StoredBackendRecord
    Svc->>DB: Save BackendModel (config, auth, source_config)
```

1. **Validation**: `Configurator.validate_config` checks if the provided credentials and regions are valid (e.g., checking VPCs in `[src/dstack/_internal/server/services/backends/__init__.py:123-125]()`).
2. **Storage**: User intent is stored in `source_config` and `source_auth` (encrypted), while the effective operational config is stored in `config` and `auth` `[src/dstack/_internal/server/services/backends/__init__.py:131-138]()`.
3. **Retrieval**: When a backend is needed, `get_configurator(backend_type)` retrieves the implementation, and `get_backend_config` decrypts the credentials `[src/dstack/_internal/server/services/backends/__init__.py:141-157]()`.

**Sources:** `[src/dstack/_internal/server/services/backends/__init__.py:65-139]()`, `[src/dstack/_internal/server/services/config.py:110-180]()`

## Provider Implementations

Cloud providers implement the `Compute` base class and relevant mixins.

**Implementation Example: AWS vs GCP**
```mermaid
classDiagram
    class AWSCompute {
        +session: boto3.Session
        +get_all_offers_with_availability()
        +create_instance()
        +create_gateway()
    }
    
    class GCPCompute {
        +instances_client: compute_v1.InstancesClient
        +get_all_offers_with_availability()
        +create_instance()
        +create_gateway()
    }

    Compute <|-- AWSCompute
    ComputeWithCreateInstanceSupport <|-- AWSCompute
    ComputeWithGatewaySupport <|-- AWSCompute
    
    Compute <|-- GCPCompute
    ComputeWithCreateInstanceSupport <|-- GCPCompute
    ComputeWithGatewaySupport <|-- GCPCompute
```

### Provider Capabilities Matrix

| Provider | Create Instance | Multinode | Placement Group | Gateway | Volume |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **AWS** | ✅ | ✅ | ✅ | ✅ | ✅ |
| **GCP** | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Azure** | ✅ | ✅ | ❌ | ✅ | ✅ |
| **OCI** | ✅ | ✅ | ❌ | ❌ | ✅ |
| **Nebius** | ✅ | ✅ | ✅ | ❌ | ✅ |

**Sources:** 
- **AWS**: `[src/dstack/_internal/core/backends/aws/compute.py:116-128]()`
- **GCP**: `[src/dstack/_internal/core/backends/gcp/compute.py:105-117]()`
- **Azure**: `[src/dstack/_internal/core/backends/azure/compute.py:85-93]()`
- **OCI**: `[src/dstack/_internal/core/backends/oci/compute.py:55-62]()`
- **Nebius**: `[src/dstack/_internal/core/backends/nebius/compute.py:92-100]()`

## Feature Detection and Offer Modifiers

dstack uses a "post-filter" and "modifier" system to adapt catalog offers to specific run requirements.

### Offer Modifiers
`OfferModifier` functions allow backends to adjust an offer's resources (like disk size) based on `Requirements`.
- **AWS**: Uses `get_offers_disk_modifier` with a range of 100GB to 16TB `[src/dstack/_internal/core/backends/aws/compute.py:85, 189]()`.
- **GCP**: Uses `get_offers_disk_modifier` with a range of 20GB to 32TB `[src/dstack/_internal/core/backends/gcp/compute.py:86, 178]()`.

### Feature Detection
Backends implement `get_offers_post_filter` to exclude instances that don't support specific features requested in `Requirements`. For example, GCP checks for `tcpx` support for specific multi-node GPU requirements `[src/dstack/_internal/core/backends/gcp/compute.py:192-205]()`.

**Sources:** `[src/dstack/_internal/core/backends/base/offers.py:45-83]()`, `[src/dstack/_internal/core/backends/aws/compute.py:191-195]()`

## Provisioning Workflow

The backend system manages the lifecycle from offer discovery to instance termination.

**Provisioning Lifecycle**
```mermaid
sequenceDiagram
    participant Srv as "dstack Server"
    participant Bck as "AWSCompute / GCPCompute"
    participant Cloud as "Cloud API (EC2/GCE)"

    Srv->>Bck: run_job(run, job, offer)
    Bck->>Cloud: Provision Instance (Request)
    Cloud-->>Bck: instance_id
    Bck-->>Srv: JobProvisioningData (Partial)
    
    loop Every few seconds
        Srv->>Bck: update_provisioning_data(data)
        Bck->>Cloud: DescribeInstance(instance_id)
        Cloud-->>Bck: IP Address / Hostname
        Bck-->>Srv: Updated JobProvisioningData
    end
```

### Instance Naming and User Data
- **Naming**: Backends use `generate_unique_instance_name` to create provider-compliant resource names `[src/dstack/_internal/core/backends/base/compute.py:35-38]()`.
- **User Data**: Cloud-init scripts are generated via `get_user_data`, which injects SSH keys and firewall rules `[src/dstack/_internal/core/backends/base/compute.py:40]()`. Backends like Nebius also inject custom Docker daemon configs for NVIDIA runtimes `[src/dstack/_internal/core/backends/nebius/compute.py:68-78]()`.

**Sources:** `[src/dstack/_internal/core/backends/base/compute.py:158-188]()`, `[src/dstack/_internal/core/backends/aws/compute.py:220-289]()`, `[src/dstack/_internal/core/backends/nebius/compute.py:143-200]()`

---

# Page: Cloud Provider Implementations

# Cloud Provider Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dstack/_internal/core/backends/aws/compute.py](src/dstack/_internal/core/backends/aws/compute.py)
- [src/dstack/_internal/core/backends/aws/configurator.py](src/dstack/_internal/core/backends/aws/configurator.py)
- [src/dstack/_internal/core/backends/aws/resources.py](src/dstack/_internal/core/backends/aws/resources.py)
- [src/dstack/_internal/core/backends/azure/compute.py](src/dstack/_internal/core/backends/azure/compute.py)
- [src/dstack/_internal/core/backends/azure/configurator.py](src/dstack/_internal/core/backends/azure/configurator.py)
- [src/dstack/_internal/core/backends/azure/models.py](src/dstack/_internal/core/backends/azure/models.py)
- [src/dstack/_internal/core/backends/azure/resources.py](src/dstack/_internal/core/backends/azure/resources.py)
- [src/dstack/_internal/core/backends/base/compute.py](src/dstack/_internal/core/backends/base/compute.py)
- [src/dstack/_internal/core/backends/base/offers.py](src/dstack/_internal/core/backends/base/offers.py)
- [src/dstack/_internal/core/backends/datacrunch/configurator.py](src/dstack/_internal/core/backends/datacrunch/configurator.py)
- [src/dstack/_internal/core/backends/gcp/compute.py](src/dstack/_internal/core/backends/gcp/compute.py)
- [src/dstack/_internal/core/backends/gcp/configurator.py](src/dstack/_internal/core/backends/gcp/configurator.py)
- [src/dstack/_internal/core/backends/gcp/models.py](src/dstack/_internal/core/backends/gcp/models.py)
- [src/dstack/_internal/core/backends/gcp/resources.py](src/dstack/_internal/core/backends/gcp/resources.py)
- [src/dstack/_internal/core/backends/lambdalabs/compute.py](src/dstack/_internal/core/backends/lambdalabs/compute.py)
- [src/dstack/_internal/core/backends/lambdalabs/configurator.py](src/dstack/_internal/core/backends/lambdalabs/configurator.py)
- [src/dstack/_internal/core/backends/nebius/__init__.py](src/dstack/_internal/core/backends/nebius/__init__.py)
- [src/dstack/_internal/core/backends/nebius/backend.py](src/dstack/_internal/core/backends/nebius/backend.py)
- [src/dstack/_internal/core/backends/nebius/compute.py](src/dstack/_internal/core/backends/nebius/compute.py)
- [src/dstack/_internal/core/backends/nebius/configurator.py](src/dstack/_internal/core/backends/nebius/configurator.py)
- [src/dstack/_internal/core/backends/nebius/models.py](src/dstack/_internal/core/backends/nebius/models.py)
- [src/dstack/_internal/core/backends/nebius/resources.py](src/dstack/_internal/core/backends/nebius/resources.py)
- [src/dstack/_internal/core/backends/oci/compute.py](src/dstack/_internal/core/backends/oci/compute.py)
- [src/dstack/_internal/core/backends/oci/configurator.py](src/dstack/_internal/core/backends/oci/configurator.py)
- [src/dstack/_internal/core/backends/oci/region.py](src/dstack/_internal/core/backends/oci/region.py)
- [src/dstack/_internal/core/backends/oci/resources.py](src/dstack/_internal/core/backends/oci/resources.py)
- [src/dstack/_internal/core/backends/runpod/configurator.py](src/dstack/_internal/core/backends/runpod/configurator.py)
- [src/dstack/_internal/core/models/instances.py](src/dstack/_internal/core/models/instances.py)
- [src/dstack/_internal/settings.py](src/dstack/_internal/settings.py)
- [src/tests/_internal/core/backends/aws/test_resources.py](src/tests/_internal/core/backends/aws/test_resources.py)
- [src/tests/_internal/core/backends/azure/test_configurator.py](src/tests/_internal/core/backends/azure/test_configurator.py)
- [src/tests/_internal/core/backends/gcp/test_resources.py](src/tests/_internal/core/backends/gcp/test_resources.py)

</details>



This page provides a detailed technical overview of how VM-based cloud backends are implemented in `dstack`. It covers the core abstraction layers and specific implementations for major providers like AWS, GCP, Azure, OCI, and Nebius.

## Core Abstractions

The system relies on a capability-oriented architecture defined in `src/dstack/_internal/core/backends/base/compute.py`. The `Compute` base class provides the minimal interface for resource discovery and lifecycle management.

### Capability Mixins
Backends declare supported features by inheriting from specialized mixins:
- `ComputeWithCreateInstanceSupport`: For backends that provision new VMs (e.g., EC2, Compute Engine) [src/dstack/_internal/core/backends/base/compute.py:199-204]().
- `ComputeWithVolumeSupport`: For managing external block storage (e.g., EBS, Azure Managed Disks) [src/dstack/_internal/core/backends/base/compute.py:236-258]().
- `ComputeWithGatewaySupport`: For provisioning load balancers or gateway nodes [src/dstack/_internal/core/backends/base/compute.py:279-293]().
- `ComputeWithPlacementGroupSupport`: For low-latency or high-availability node placement [src/dstack/_internal/core/backends/base/compute.py:317-327]().
- `ComputeWithMultinodeSupport`: A marker for backends supporting distributed multi-node jobs [src/dstack/_internal/core/backends/base/compute.py:275-277]().

### Code Entity Space: Base Interface

```mermaid
classDiagram
    class Compute {
        <<abstract>>
        +get_offers(requirements, full_offers, unallocated_resources)*
        +run_job(run, job, instance_offer, ...)*
        +terminate_instance(instance_id, region, backend_data)*
        +update_provisioning_data(provisioning_data, ...)*
    }

    class ComputeWithAllOffersCached {
        <<abstract>>
        +get_all_offers_with_availability(unallocated_resources)*
        +get_offers(requirements, full_offers, unallocated_resources)
    }

    Compute <|-- ComputeWithAllOffersCached
    Compute <|-- ComputeWithCreateInstanceSupport
    Compute <|-- ComputeWithVolumeSupport
    ComputeWithAllOffersCached <|-- AWSCompute
    ComputeWithAllOffersCached <|-- GCPCompute
    ComputeWithAllOffersCached <|-- AzureCompute
```
Sources: [src/dstack/_internal/core/backends/base/compute.py:105-197](), [src/dstack/_internal/core/backends/aws/compute.py:116-128](), [src/dstack/_internal/core/backends/gcp/compute.py:105-117]()

## AWS Implementation

The `AWSCompute` class handles EC2 provisioning using `boto3`.

### Key Components
- **Offer Discovery**: Uses `gpuhunt` to get catalog offers and filters them by supported instance types and quotas [src/dstack/_internal/core/backends/aws/compute.py:160-184]().
- **Resource Setup**: Managed in `src/dstack/_internal/core/backends/aws/resources.py`. It creates security groups [src/dstack/_internal/core/backends/aws/resources.py:59-136](), selects AMIs (DLAMI for GPUs) [src/dstack/_internal/core/backends/aws/resources.py:18-57](), and configures network interfaces including EFA for high-performance networking [src/dstack/_internal/core/backends/aws/resources.py:197-210]().
- **Provisioning**: The `create_instance` method generates a unique name via `generate_unique_instance_name` and calls `ec2_client.run_instances` using the structure built by `create_instances_struct` [src/dstack/_internal/core/backends/aws/compute.py:231-291]().

Sources: [src/dstack/_internal/core/backends/aws/compute.py:116-159](), [src/dstack/_internal/core/backends/aws/resources.py:139-210]()

## GCP Implementation

The `GCPCompute` class interacts with the Google Cloud SDK.

### Key Components
- **TPU Support**: Unlike other backends, GCP includes specialized handling for TPU nodes using the `TpuClient` [src/dstack/_internal/core/backends/gcp/compute.py:127-132]().
- **Firewall Management**: Automatically creates VPC firewall rules to allow traffic for `dstack-runner` and SSH [src/dstack/_internal/core/backends/gcp/resources.py:108-186]().
- **Instance Struct**: `create_instance_struct` in `resources.py` configures the boot disk (pd-balanced or hyperdisk-balanced), machine type, and guest accelerators (GPUs) [src/dstack/_internal/core/backends/gcp/resources.py:133-176]().
- **Availability Zones**: Dynamically fetches zones for configured regions to ensure resource distribution [src/dstack/_internal/core/backends/gcp/resources.py:58-64]().

Sources: [src/dstack/_internal/core/backends/gcp/compute.py:118-171](), [src/dstack/_internal/core/backends/gcp/resources.py:133-210]()

## Azure Implementation

The `AzureCompute` class uses the Azure Management SDK.

### Key Components
- **Networking**: Handles the creation of Network Interfaces (NICs) and Public IPs (if configured) via `network_mgmt.NetworkManagementClient` [src/dstack/_internal/core/backends/azure/compute.py:101-103]().
- **Disk Configuration**: Supports configurable OS disk sizes between 30GB and 4095GB [src/dstack/_internal/core/backends/azure/compute.py:80-82]().
- **Provisioning Flow**:
    1. Resolve Network/Subnet [src/dstack/_internal/core/backends/azure/compute.py:145-152]().
    2. Build `VirtualMachine` model with `StorageProfile` and `OSProfile` [src/dstack/_internal/core/backends/azure/compute.py:202-230]().
    3. Execute `compute_client.virtual_machines.begin_create_or_update` [src/dstack/_internal/core/backends/azure/compute.py:245-252]().

Sources: [src/dstack/_internal/core/backends/azure/compute.py:85-118](), [src/dstack/_internal/core/backends/azure/compute.py:125-260]()

## Other VM Backends

### OCI (Oracle Cloud)
- **Shapes Quota**: Implements `ShapesQuota` to check limits before attempting to provision instances, reducing "LimitExceeded" errors [src/dstack/_internal/core/backends/oci/compute.py:68-70]().
- **Marketplace**: Automatically accepts marketplace agreements for GPU-enabled images [src/dstack/_internal/core/backends/oci/compute.py:136-138]().

### Nebius
- **Operation-based Provisioning**: Uses the Nebius SDK's asynchronous operation pattern. It waits for disk creation [src/dstack/_internal/core/backends/nebius/compute.py:187-194]() before launching the instance.
- **Custom Runtimes**: Configures Docker with `nvidia-container-runtime` and specific cgroup drivers via cloud-init [src/dstack/_internal/core/backends/nebius/compute.py:68-78]().

### Lambda Cloud
- **API Integration**: Uses a specialized `LambdaAPIClient` to launch instances and manage SSH keys by their hex-encoded public key hash [src/dstack/_internal/core/backends/lambdalabs/compute.py:139-158]().
- **Shim Injection**: Since Lambda does not support standard cloud-init, `dstack` injects shim commands via SSH immediately after the instance boots [src/dstack/_internal/core/backends/lambdalabs/compute.py:93-114]().

## Instance Provisioning Data Flow

This diagram illustrates how a `Run` request is translated into a cloud instance.

```mermaid
sequenceDiagram
    participant S as "dstack Server"
    participant B as "Backend (e.g. AWSCompute)"
    participant C as "Cloud Provider API"
    participant R as "dstack-runner"

    S->>B: run_job(Requirements)
    B->>B: generate_unique_instance_name()
    B->>B: get_user_data(ssh_keys, shim_commands)
    B->>C: InsertInstance/RunInstances
    C-->>B: instance_id, status=PENDING
    B-->>S: JobProvisioningData(instance_id, hostname=None)
    
    loop update_provisioning_data
        S->>B: update_provisioning_data()
        B->>C: DescribeInstances(instance_id)
        C-->>B: public_ip, status=RUNNING
        B-->>S: JobProvisioningData(hostname=public_ip)
    end

    Note over R: Instance boots, runs cloud-init
    Note over R: Downloads dstack-shim & dstack-runner
```
Sources: [src/dstack/_internal/core/backends/base/compute.py:140-188](), [src/dstack/_internal/core/backends/aws/compute.py:231-291](), [src/dstack/_internal/core/backends/lambdalabs/compute.py:93-114]()

## Summary of Configuration Constraints

Each provider has specific disk and instance constraints defined in their implementation:

| Provider | Min Disk | Max Disk | Default Gateway Type |
| :--- | :--- | :--- | :--- |
| **AWS** | 100 GB | 16 TB | `t3.micro` |
| **GCP** | 20 GB | 32 TB | `e2-medium` |
| **Azure** | 30 GB | 4095 GB | `Standard_B1ms` |
| **OCI** | 50 GB | 32 TB | N/A |
| **Nebius** | 40 GB | 8192 GB | N/A |

Sources: [src/dstack/_internal/core/backends/aws/compute.py:85-86](), [src/dstack/_internal/core/backends/gcp/compute.py:86-93](), [src/dstack/_internal/core/backends/azure/compute.py:80-82](), [src/dstack/_internal/core/backends/oci/compute.py:52](), [src/dstack/_internal/core/backends/nebius/compute.py:60-63]()

---

# Page: GPU Provider Implementations

# GPU Provider Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [examples/plugins/example_plugin/pyproject.toml](examples/plugins/example_plugin/pyproject.toml)
- [examples/plugins/example_plugin_server/pyproject.toml](examples/plugins/example_plugin_server/pyproject.toml)
- [src/dstack/_internal/cli/commands/login.py](src/dstack/_internal/cli/commands/login.py)
- [src/dstack/_internal/cli/commands/metrics.py](src/dstack/_internal/cli/commands/metrics.py)
- [src/dstack/_internal/cli/commands/project.py](src/dstack/_internal/cli/commands/project.py)
- [src/dstack/_internal/cli/utils/common.py](src/dstack/_internal/cli/utils/common.py)
- [src/dstack/_internal/core/backends/cloudrift/compute.py](src/dstack/_internal/core/backends/cloudrift/compute.py)
- [src/dstack/_internal/core/backends/crusoe/compute.py](src/dstack/_internal/core/backends/crusoe/compute.py)
- [src/dstack/_internal/core/backends/datacrunch/compute.py](src/dstack/_internal/core/backends/datacrunch/compute.py)
- [src/dstack/_internal/core/backends/digitalocean_base/api_client.py](src/dstack/_internal/core/backends/digitalocean_base/api_client.py)
- [src/dstack/_internal/core/backends/digitalocean_base/compute.py](src/dstack/_internal/core/backends/digitalocean_base/compute.py)
- [src/dstack/_internal/core/backends/hotaisle/compute.py](src/dstack/_internal/core/backends/hotaisle/compute.py)
- [src/dstack/_internal/core/backends/jarvislabs/__init__.py](src/dstack/_internal/core/backends/jarvislabs/__init__.py)
- [src/dstack/_internal/core/backends/jarvislabs/api_client.py](src/dstack/_internal/core/backends/jarvislabs/api_client.py)
- [src/dstack/_internal/core/backends/jarvislabs/backend.py](src/dstack/_internal/core/backends/jarvislabs/backend.py)
- [src/dstack/_internal/core/backends/jarvislabs/compute.py](src/dstack/_internal/core/backends/jarvislabs/compute.py)
- [src/dstack/_internal/core/backends/jarvislabs/configurator.py](src/dstack/_internal/core/backends/jarvislabs/configurator.py)
- [src/dstack/_internal/core/backends/jarvislabs/models.py](src/dstack/_internal/core/backends/jarvislabs/models.py)
- [src/dstack/_internal/core/backends/lambdalabs/api_client.py](src/dstack/_internal/core/backends/lambdalabs/api_client.py)
- [src/dstack/_internal/core/backends/runpod/api_client.py](src/dstack/_internal/core/backends/runpod/api_client.py)
- [src/dstack/_internal/core/backends/runpod/compute.py](src/dstack/_internal/core/backends/runpod/compute.py)
- [src/dstack/_internal/core/backends/vastai/api_client.py](src/dstack/_internal/core/backends/vastai/api_client.py)
- [src/dstack/_internal/core/backends/vastai/compute.py](src/dstack/_internal/core/backends/vastai/compute.py)
- [src/dstack/_internal/core/backends/verda/compute.py](src/dstack/_internal/core/backends/verda/compute.py)
- [src/dstack/_internal/core/backends/vultr/compute.py](src/dstack/_internal/core/backends/vultr/compute.py)
- [src/dstack/_internal/server/services/docker.py](src/dstack/_internal/server/services/docker.py)
- [src/dstack/_internal/server/services/plugins.py](src/dstack/_internal/server/services/plugins.py)
- [src/tests/_internal/cli/commands/test_login.py](src/tests/_internal/cli/commands/test_login.py)
- [src/tests/_internal/cli/commands/test_metrics.py](src/tests/_internal/cli/commands/test_metrics.py)
- [src/tests/_internal/core/backends/jarvislabs/test_api_client.py](src/tests/_internal/core/backends/jarvislabs/test_api_client.py)
- [src/tests/_internal/core/backends/jarvislabs/test_compute.py](src/tests/_internal/core/backends/jarvislabs/test_compute.py)
- [src/tests/_internal/core/backends/runpod/test_api_client.py](src/tests/_internal/core/backends/runpod/test_api_client.py)
- [src/tests/_internal/core/backends/vastai/test_compute.py](src/tests/_internal/core/backends/vastai/test_compute.py)
- [src/tests/_internal/core/backends/verda/test_compute.py](src/tests/_internal/core/backends/verda/test_compute.py)
- [src/tests/_internal/core/backends/verda/test_configurator.py](src/tests/_internal/core/backends/verda/test_configurator.py)
- [src/tests/_internal/server/services/test_docker.py](src/tests/_internal/server/services/test_docker.py)

</details>



## Purpose and Scope

This document covers specialized GPU provider backends in dstack. These are cloud providers focused primarily on GPU compute resources, as opposed to the general-purpose cloud providers covered in [Cloud Provider Implementations](#3.2). GPU providers typically offer simpler infrastructure with fewer managed services but competitive GPU pricing.

For information about the backend architecture and common patterns across all providers, see [Backend Architecture](#3.1). For details on how instance offers are discovered and filtered, see [Instance Offering System](#3.4).

## GPU Provider Architecture

GPU providers in dstack share a common architecture but differ from traditional cloud providers in several key ways:

```mermaid
graph TB
    subgraph "Base Classes"
        Compute["Compute<br/>(Abstract Base)"]
        CachedOffers["ComputeWithAllOffersCached<br/>or<br/>ComputeWithFilteredOffersCached"]
        CreateInstance["ComputeWithCreateInstanceSupport"]
        Privileged["ComputeWithPrivilegedSupport"]
    end
    
    subgraph "Shim-Based Providers"
        RunPod["RunpodCompute"]
        VastAI["VastAICompute"]
        JarvisLabs["JarvisLabsCompute"]
        DataCrunch["DataCrunchCompute"]
        CloudRift["CloudRiftCompute"]
    end
    
    subgraph "VM-Based Providers"
        Verda["VerdaCompute"]
        Vultr["VultrCompute"]
        HotAisle["HotAisleCompute"]
    end
    
    Compute --> CachedOffers
    Compute --> CreateInstance
    Compute --> Privileged
    
    CachedOffers --> RunPod
    CachedOffers --> VastAI
    CachedOffers --> Verda
    CachedOffers --> Vultr
    CachedOffers --> HotAisle
    CachedOffers --> CloudRift
    
    CreateInstance --> Verda
    CreateInstance --> Vultr
    CreateInstance --> HotAisle
    CreateInstance --> CloudRift
```

**Sources:** [src/dstack/_internal/core/backends/runpod/compute.py:65-71](), [src/dstack/_internal/core/backends/vastai/compute.py:49-52](), [src/dstack/_internal/core/backends/verda/compute.py:51-57](), [src/dstack/_internal/core/backends/vultr/compute.py:37-44](), [src/dstack/_internal/core/backends/hotaisle/compute.py:39-45](), [src/dstack/_internal/core/backends/cloudrift/compute.py:31-37]()

### Key Differences from Cloud Providers

GPU providers typically:
- **Limited volume support**: Most do not support external volumes, though RunPod is an exception with `ComputeWithVolumeSupport` [src/dstack/_internal/core/backends/runpod/compute.py:67]().
- **Multi-node support**: Providers like RunPod and Vultr support multinode/cluster deployments [src/dstack/_internal/core/backends/runpod/compute.py:68](), [src/dstack/_internal/core/backends/vultr/compute.py:42]().
- **Container-centric**: Providers like RunPod and VastAI often deploy containers directly rather than full VMs [src/dstack/_internal/core/backends/runpod/compute.py:170-181](), [src/dstack/_internal/core/backends/vastai/api_client.py:41-50]().

## Common Implementation Patterns

### Offer Discovery and Caching

GPU providers use two primary caching strategies:

**All Offers Cached** (`ComputeWithAllOffersCached`):
- Used by: RunPod, Verda, Vultr, HotAisle, CloudRift.
- Fetches the entire catalog via `gpuhunt` and caches it [src/dstack/_internal/core/backends/runpod/compute.py:82-87]().

**Filtered Offers Cached** (`ComputeWithFilteredOffersCached`):
- Used by: VastAI.
- Fetches offers based on specific requirements [src/dstack/_internal/core/backends/vastai/compute.py:92-114]().

### Shim and Runner Installation

GPU providers use different methods to bootstrap the `dstack` environment:

| Method | Implementation | Providers |
|--------|----------------|-----------|
| **Docker Args** | Passed to container runtime | RunPod [src/dstack/_internal/core/backends/runpod/compute.py:180]() |
| **On-start Scripts** | Commands run inside container | VastAI [src/dstack/_internal/core/backends/vastai/api_client.py:81-82]() |
| **Startup Scripts** | VM-level initialization | Verda [src/dstack/_internal/core/backends/verda/compute.py:127-134](), CloudRift [src/dstack/_internal/core/backends/cloudrift/compute.py:89-90]() |
| **User Data** | Cloud-init | Vultr [src/dstack/_internal/core/backends/vultr/compute.py:86-89]() |

## Provider-Specific Implementations

### RunPod

RunPod offers both "Secure Cloud" and "Community Cloud" instances. It is one of the few GPU providers supporting multinode and volumes.

**Key Features**:
- **Multinode Support**: Filters for cluster offers when `requirements.multinode` is set [src/dstack/_internal/core/backends/runpod/compute.py:119-124]().
- **Volume Support**: Supports mounting exactly one network volume [src/dstack/_internal/core/backends/runpod/compute.py:157-161]().
- **Registry Auth**: Manages container registry credentials via `add_container_registry_auth` [src/dstack/_internal/core/backends/runpod/api_client.py:196]().

**Sources:** [src/dstack/_internal/core/backends/runpod/compute.py:65-181](), [src/dstack/_internal/core/backends/runpod/api_client.py:51-147]()

### Vast.ai

Vast.ai provides a marketplace for GPU rentals with a reliability-based scoring system.

**Key Features**:
- **Reliability Filtering**: Filters offers based on `min_reliability` and `verified` status [src/dstack/_internal/core/backends/vastai/compute.py:61-67]().
- **Spot Bidding**: Supports spot instances with a `min_bid` [src/dstack/_internal/core/backends/vastai/compute.py:137-143]().
- **Direct Port Mapping**: Maps `DSTACK_RUNNER_SSH_PORT` directly for runner communication [src/dstack/_internal/core/backends/vastai/api_client.py:77-79]().

**Sources:** [src/dstack/_internal/core/backends/vastai/compute.py:49-176](), [src/dstack/_internal/core/backends/vastai/api_client.py:41-101]()

### Verda and DataCrunch

`DataCrunchCompute` is a direct subclass of `VerdaCompute`, sharing the same logic for VM-based GPU provisioning [src/dstack/_internal/core/backends/datacrunch/compute.py:6-9]().

**Implementation Details**:
- **Availability Checking**: Polls `get_availabilities` for both on-demand and spot instances [src/dstack/_internal/core/backends/verda/compute.py:86-95]().
- **Resource Management**: Automatically cleans up SSH keys and startup scripts if provisioning fails [src/dstack/_internal/core/backends/verda/compute.py:164-180]().
- **Disk Customization**: Uses `get_offers_disk_modifier` to handle requested disk sizes [src/dstack/_internal/core/backends/verda/compute.py:77-80]().

**Sources:** [src/dstack/_internal/core/backends/verda/compute.py:51-180](), [src/dstack/_internal/core/backends/datacrunch/compute.py:1-9]()

### Vultr

Vultr provides high-performance bare-metal and virtualized GPU instances.

**Key Features**:
- **VPC Networking**: Automatically creates or retrieves a VPC for the region to ensure private networking [src/dstack/_internal/core/backends/vultr/compute.py:74-81]().
- **Bare Metal Detection**: Distinguishes between bare-metal and VM plans in `backend_data` [src/dstack/_internal/core/backends/vultr/compute.py:105-111]().
- **Firewall Integration**: Configures `user_data` to allow traffic from the VPC subnet [src/dstack/_internal/core/backends/vultr/compute.py:86-89]().

**Sources:** [src/dstack/_internal/core/backends/vultr/compute.py:37-142]()

### HotAisle

HotAisle specializes in AMD GPU (MI300X) instances.

**Key Features**:
- **AMD Focus**: Strictly filters for `MI300X` GPUs [src/dstack/_internal/core/backends/hotaisle/compute.py:36](), [src/dstack/_internal/core/backends/hotaisle/compute.py:173-176]().
- **SSH Bootstrapping**: Uses a background thread to connect via SSH and launch the shim using `get_shim_commands()` [src/dstack/_internal/core/backends/hotaisle/compute.py:107-118]().
- **Manual IP Mapping**: Maps the provider's `ip_address` to the `hostname` in `update_provisioning_data` [src/dstack/_internal/core/backends/hotaisle/compute.py:102-106]().

**Sources:** [src/dstack/_internal/core/backends/hotaisle/compute.py:39-125]()

### CloudRift

CloudRift provides virtualized GPU instances with a custom shim bootstrapping process.

**Key Features**:
- **NTP Synchronization**: Includes a specific command to wait for NTP synchronization before starting the shim to prevent Docker lifecycle issues [src/dstack/_internal/core/backends/cloudrift/compute.py:80-88]().
- **Port Mapping**: Includes complex logic to extract the correct SSH port from port mappings or instructions [src/dstack/_internal/core/backends/cloudrift/compute.py:164-171]().

**Sources:** [src/dstack/_internal/core/backends/cloudrift/compute.py:31-162]()

## Data Flow: Provisioning to Execution

The following diagram illustrates how natural language requirements are translated into provider-specific API calls and then into a running `dstack` job.

```mermaid
sequenceDiagram
    participant User as "User (CLI/API)"
    participant Config as "Requirements (Requirements class)"
    participant Backend as "GPU Backend (e.g., RunpodCompute)"
    participant API as "Provider API (e.g., RunpodApiClient)"
    participant Instance as "Compute Instance/Container"

    User->>Config: "dstack run --gpu 1 --backend runpod"
    Config->>Backend: "get_offers_by_requirements(requirements)"
    Backend->>Backend: "Filter by GPU count, RAM, etc."
    Backend-->>User: "InstanceOfferWithAvailability"
    
    User->>Backend: "run_job(run, job, offer)"
    Backend->>Backend: "generate_unique_instance_name()"
    Backend->>API: "create_pod(name, image, docker_args)"
    API-->>Backend: "pod_id"
    Backend-->>User: "JobProvisioningData"

    Note over Backend, Instance: "Background Polling"
    Backend->>API: "get_pod(pod_id)"
    API-->>Backend: "pod_status (running), ip_address"
    Backend->>Instance: "Execute shim commands via SSH/Docker Entrypoint"
    Instance->>Instance: "dstack-shim starts"
```

**Sources:** [src/dstack/_internal/core/backends/runpod/compute.py:128-181](), [src/dstack/_internal/core/backends/runpod/api_client.py:51-106](), [src/dstack/_internal/core/models/runs.py:41]()

## Code Entity Space: Provisioning Models

This diagram maps the code entities involved in the provisioning lifecycle.

```mermaid
classDiagram
    class JobProvisioningData {
        +BackendType backend
        +InstanceType instance_type
        +str instance_id
        +str hostname
        +int ssh_port
        +bool dockerized
        +str backend_data
    }
    
    class InstanceOfferWithAvailability {
        +InstanceOffer offer
        +InstanceAvailability availability
        +float price
    }
    
    class Compute {
        <<interface>>
        +get_all_offers_with_availability()
        +run_job()
        +terminate_instance()
    }
    
    class RunpodCompute {
        +api_client: RunpodApiClient
        +run_job()
    }
    
    class VastAICompute {
        +api_client: VastAIAPIClient
        +run_job()
    }

    Compute <|-- RunpodCompute
    Compute <|-- VastAICompute
    RunpodCompute ..> JobProvisioningData : "returns"
    VastAICompute ..> JobProvisioningData : "returns"
    Compute ..> InstanceOfferWithAvailability : "discovers"
```

**Sources:** [src/dstack/_internal/core/models/runs.py:41](), [src/dstack/_internal/core/models/instances.py:33-36](), [src/dstack/_internal/core/backends/base/backend.py:7-12](), [src/dstack/_internal/core/backends/runpod/compute.py:65-71](), [src/dstack/_internal/core/backends/vastai/compute.py:49-52]()

---

# Page: Instance Offering System

# Instance Offering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dstack/_internal/cli/commands/offer.py](src/dstack/_internal/cli/commands/offer.py)
- [src/dstack/_internal/core/backends/aws/compute.py](src/dstack/_internal/core/backends/aws/compute.py)
- [src/dstack/_internal/core/backends/azure/compute.py](src/dstack/_internal/core/backends/azure/compute.py)
- [src/dstack/_internal/core/backends/base/compute.py](src/dstack/_internal/core/backends/base/compute.py)
- [src/dstack/_internal/core/backends/base/offers.py](src/dstack/_internal/core/backends/base/offers.py)
- [src/dstack/_internal/core/backends/gcp/compute.py](src/dstack/_internal/core/backends/gcp/compute.py)
- [src/dstack/_internal/core/backends/gcp/resources.py](src/dstack/_internal/core/backends/gcp/resources.py)
- [src/dstack/_internal/core/backends/lambdalabs/compute.py](src/dstack/_internal/core/backends/lambdalabs/compute.py)
- [src/dstack/_internal/core/backends/nebius/compute.py](src/dstack/_internal/core/backends/nebius/compute.py)
- [src/dstack/_internal/core/backends/oci/compute.py](src/dstack/_internal/core/backends/oci/compute.py)
- [src/dstack/_internal/core/backends/slurm/compute.py](src/dstack/_internal/core/backends/slurm/compute.py)
- [src/dstack/_internal/core/backends/slurm/resources.py](src/dstack/_internal/core/backends/slurm/resources.py)
- [src/dstack/_internal/core/backends/template/compute.py.jinja](src/dstack/_internal/core/backends/template/compute.py.jinja)
- [src/dstack/_internal/core/compatibility/gpus.py](src/dstack/_internal/core/compatibility/gpus.py)
- [src/dstack/_internal/core/models/instances.py](src/dstack/_internal/core/models/instances.py)
- [src/dstack/_internal/server/routers/gpus.py](src/dstack/_internal/server/routers/gpus.py)
- [src/dstack/_internal/server/schemas/gpus.py](src/dstack/_internal/server/schemas/gpus.py)
- [src/dstack/_internal/server/services/gpus.py](src/dstack/_internal/server/services/gpus.py)
- [src/dstack/_internal/server/services/offers.py](src/dstack/_internal/server/services/offers.py)
- [src/dstack/_internal/server/services/runs/plan.py](src/dstack/_internal/server/services/runs/plan.py)
- [src/dstack/api/server/_gpus.py](src/dstack/api/server/_gpus.py)
- [src/tests/_internal/core/backends/base/test_offers.py](src/tests/_internal/core/backends/base/test_offers.py)
- [src/tests/_internal/core/backends/slurm/test_compute.py](src/tests/_internal/core/backends/slurm/test_compute.py)
- [src/tests/_internal/server/routers/test_gpus.py](src/tests/_internal/server/routers/test_gpus.py)
- [src/tests/_internal/server/services/runs/test_plan.py](src/tests/_internal/server/services/runs/test_plan.py)

</details>



## Purpose and Scope

The Instance Offering System is a core component of `dstack` that provides a unified interface for discovering, filtering, and selecting computing resources across various cloud providers. This system abstracts away the complexity of different provider APIs, instance types, and pricing models, allowing users to specify requirements in a provider-agnostic way while selecting the most suitable resources.

For information about how instances are managed after selection and provisioning, see [Instance Lifecycle Management (2.5)](/2.5). For details on how backends are implemented, see [Backend Architecture (3.1)](/3.1).

## Architecture Overview

The Instance Offering System sits between user requirements and backend implementations, translating abstract requirements into concrete instance offers.

### Offer Discovery Flow
The following diagram maps the logical discovery flow to the specific code entities responsible for each stage.

```mermaid
flowchart TD
    subgraph "Client Space"
        CLI["dstack offer (OfferCommand)"]
    end

    subgraph "Server Space (Orchestration)"
        PlanSvc["get_job_plans()"]
        OfferSvc["get_offers_by_requirements()"]
    end

    subgraph "Core Backend Space (Discovery)"
        BaseComp["Compute.get_offers()"]
        GpuHunt["gpuhunt.Catalog.query()"]
        BaseOffers["get_catalog_offers()"]
    end

    subgraph "Cloud Implementations"
        AWS["AWSCompute"]
        GCP["GCPCompute"]
        Azure["AzureCompute"]
    end

    CLI -->|"GET /runs/get_plan"| PlanSvc
    PlanSvc --> OfferSvc
    OfferSvc --> BaseComp
    BaseComp --> AWS
    BaseComp --> GCP
    BaseComp --> Azure
    AWS & GCP & Azure --> BaseOffers
    BaseOffers --> GpuHunt
```
Sources: [src/dstack/_internal/cli/commands/offer.py:86-94](), [src/dstack/_internal/server/services/runs/plan.py:85-110](), [src/dstack/_internal/core/backends/base/compute.py:112-137](), [src/dstack/_internal/core/backends/base/offers.py:45-53]().

## Core Components

### gpuhunt Integration
The system relies on the `gpuhunt` library for a unified catalog of instance types. `dstack` maps its internal `Requirements` model to `gpuhunt.QueryFilter`.

Key mappings in `requirements_to_query_filter`:
- **CPU**: Maps `res.cpu` (count and arch) to `min_cpu`/`max_cpu`.
- **Memory**: Maps `res.memory` to `min_memory`/`max_memory`.
- **GPU**: Maps `res.gpu.name`, `vendor`, `memory`, and `count`.
- **Price**: Maps `max_price` and `spot` preferences.

Sources: [src/dstack/_internal/core/backends/base/offers.py:164-205]().

### Offer Modifiers
Some backends support configurable resources (like disk size) that aren't fixed in the static catalog. `OfferModifier` functions allow backends to adjust an offer's resources or price based on specific job requirements.

- **Disk Modifiers**: Backends like AWS, GCP, and Azure use `get_offers_disk_modifier` to adjust the `Resources.disk` size of an offer to match user requirements, provided it falls within the backend's `CONFIGURABLE_DISK_SIZE` range.

Sources: [src/dstack/_internal/core/backends/base/offers.py:215-226](), [src/dstack/_internal/core/backends/aws/compute.py:85-85](), [src/dstack/_internal/core/backends/gcp/compute.py:86-86]().

## Offering Data Models

The system uses specialized models to track instance capabilities and their real-time availability.

```mermaid
classDiagram
    class InstanceOffer {
        +BackendType backend
        +InstanceType instance
        +str region
        +float price
        +dict backend_data
    }
    class InstanceOfferWithAvailability {
        +InstanceAvailability availability
        +List~str~ availability_zones
        +InstanceRuntime instance_runtime
    }
    class InstanceType {
        +str name
        +Resources resources
    }
    class Resources {
        +int cpus
        +int memory_mib
        +List~Gpu~ gpus
        +Disk disk
        +CPUArchitecture cpu_arch
    }
    InstanceOfferWithAvailability --|> InstanceOffer
    InstanceOffer --> InstanceType
    InstanceType --> Resources
```
Sources: [src/dstack/_internal/core/models/instances.py:54-67](), [src/dstack/_internal/core/models/instances.py:126-129](), [src/dstack/_internal/core/models/instances.py:190-210]().

## Backend Implementations

Backends typically inherit from `ComputeWithAllOffersCached` if their offers are static and can be fetched in bulk.

### AWS Implementation (`AWSCompute`)
- **Discovery**: Uses `get_catalog_offers` filtered by `self.config.regions`.
- **Availability**: Checks EC2 service quotas via `_get_regions_to_quotas`.
- **Caching**: Implements `ComputeTTLCache` for quotas and zones to avoid redundant API calls during rapid planning.

Sources: [src/dstack/_internal/core/backends/aws/compute.py:116-159](), [src/dstack/_internal/core/backends/aws/compute.py:160-184]().

### GCP Implementation (`GCPCompute`)
- **Discovery**: Filters catalog items by project regions.
- **Availability**: Checks regional quotas for specific metrics (e.g., `NVIDIA_L4_GPUS`).
- **Special Features**: Supports TPU discovery through `KNOWN_TPUS` and `TpuClient`.

Sources: [src/dstack/_internal/core/backends/gcp/compute.py:105-136](), [src/dstack/_internal/core/backends/gcp/compute.py:137-171]().

### Azure Implementation (`AzureCompute`)
- **Discovery**: Fetches catalog offers and maps them to Azure-specific SKUs.
- **Availability**: Uses `_get_offers_with_availability` to query the Azure Compute Management Client for regional SKU availability.

Sources: [src/dstack/_internal/core/backends/azure/compute.py:85-104](), [src/dstack/_internal/core/backends/azure/compute.py:105-118]().

### Specialized Providers (Lambda, OCI, Nebius)
- **Lambda Labs**: Directly queries `list_instance_types()` to check `regions_with_capacity_available`.
- **OCI**: Uses `ShapesQuota` to check compartment-level limits and `get_shapes_availability` for real-time capacity.
- **Nebius**: Maps instance types to specific `platforms` and `presets`, verifying availability through their SDK's operation status.

Sources: [src/dstack/_internal/core/backends/lambdalabs/compute.py:121-136](), [src/dstack/_internal/core/backends/oci/compute.py:72-103](), [src/dstack/_internal/core/backends/nebius/compute.py:126-136]().

## Offer Selection and Planning

The server-side planning logic (`get_job_plans`) orchestrates the aggregation of offers:

1.  **Candidate Selection**: Identifies candidate fleets or backends based on the `RunSpec`.
2.  **Aggregation**: Calls `get_offers_by_requirements` which iterates over all configured backends.
3.  **Merging**: Uses `merge_offer_iterables` to combine offers from multiple sources, often sorting by price.
4.  **Selection**: The orchestrator selects the "optimal" fleet or instance based on cost and availability status.

Sources: [src/dstack/_internal/server/services/runs/plan.py:85-131](), [src/dstack/_internal/server/services/offers.py:59-62]().

---

# Page: Resource Provisioning

# Resource Provisioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-artifacts.yml](.github/workflows/build-artifacts.yml)
- [.github/workflows/vm-images.yml](.github/workflows/vm-images.yml)
- [runner/.justfile](runner/.justfile)
- [runner/README.md](runner/README.md)
- [runner/internal/shim/backends/aws.go](runner/internal/shim/backends/aws.go)
- [runner/internal/shim/backends/backends.go](runner/internal/shim/backends/backends.go)
- [runner/internal/shim/backends/base.go](runner/internal/shim/backends/base.go)
- [runner/internal/shim/backends/gcp.go](runner/internal/shim/backends/gcp.go)
- [runner/internal/shim/volumes.go](runner/internal/shim/volumes.go)
- [src/dstack/_internal/core/backends/aws/compute.py](src/dstack/_internal/core/backends/aws/compute.py)
- [src/dstack/_internal/core/backends/azure/compute.py](src/dstack/_internal/core/backends/azure/compute.py)
- [src/dstack/_internal/core/backends/base/compute.py](src/dstack/_internal/core/backends/base/compute.py)
- [src/dstack/_internal/core/backends/base/offers.py](src/dstack/_internal/core/backends/base/offers.py)
- [src/dstack/_internal/core/backends/gcp/compute.py](src/dstack/_internal/core/backends/gcp/compute.py)
- [src/dstack/_internal/core/backends/gcp/resources.py](src/dstack/_internal/core/backends/gcp/resources.py)
- [src/dstack/_internal/core/backends/lambdalabs/compute.py](src/dstack/_internal/core/backends/lambdalabs/compute.py)
- [src/dstack/_internal/core/backends/nebius/compute.py](src/dstack/_internal/core/backends/nebius/compute.py)
- [src/dstack/_internal/core/backends/oci/compute.py](src/dstack/_internal/core/backends/oci/compute.py)
- [src/dstack/_internal/core/models/instances.py](src/dstack/_internal/core/models/instances.py)
- [src/dstack/_internal/server/services/backends/provisioning.py](src/dstack/_internal/server/services/backends/provisioning.py)
- [src/tests/_internal/server/services/backends/test_provisioning.py](src/tests/_internal/server/services/backends/test_provisioning.py)

</details>



## Purpose and Scope

This page documents the resource provisioning system in dstack, which is responsible for creating and configuring cloud instances to run jobs. It covers the instance creation workflow, user data generation for cloud-init, backend-specific provisioning logic, and networking features like EFA and RoCE.

For information about selecting which instance to provision (offer selection), see [Instance Offering System](#3.4). For information about monitoring instances after provisioning, see [Instance Lifecycle Management](#2.5).

---

## Provisioning Overview

Resource provisioning transforms an `InstanceOffer` and `InstanceConfiguration` into a running instance with `JobProvisioningData`. The process is handled by background tasks that continuously process pending instances.

### Main Provisioning Entry Points

```mermaid
graph TB
    ProcessInstances["process_instances()<br/>background task"]
    CreateInstance["_create_instance()"]
    AddRemote["_add_remote()"]
    
    ProcessInstances -->|"status=PENDING<br/>remote_connection_info=None"| CreateInstance
    ProcessInstances -->|"status=PENDING<br/>remote_connection_info!=None"| AddRemote
    
    CreateInstance --> GetOffers["get_create_instance_offers()"]
    CreateInstance --> TryOffers["Try offers in order"]
    TryOffers --> BackendCreate["backend.compute().<br/>create_instance()"]
    
    AddRemote --> DeploySSH["_deploy_instance()"]
    DeploySSH --> InstallShim["Install dstack-shim<br/>via SSH"]
    
    BackendCreate --> JPD["JobProvisioningData"]
    InstallShim --> JPD
    
    JPD --> UpdateStatus["instance.status =<br/>PROVISIONING"]
```

**Sources:**
- `process_instances` logic: [src/dstack/_internal/core/backends/base/compute.py:140-156]()
- Provisioning entry points: [src/dstack/_internal/core/backends/aws/compute.py:217-230]()
- Remote instance handling: [src/dstack/_internal/core/backends/lambdalabs/compute.py:93-114]()

---

## Instance Creation Workflow

### Cloud Provider Provisioning

The `_create_instance` function orchestrates cloud instance provisioning with retry logic across multiple offers. VM-based backends implement `create_instance` to handle provider-specific API calls.

```mermaid
sequenceDiagram
    participant BG as Background Task
    participant Backend as Compute Backend
    participant Cloud as Cloud Provider API
    
    loop For each offer
        BG->>Backend: create_instance(offer, config, placement_group)
        Backend->>Cloud: Provision VM/instance
        
        alt Success
            Cloud-->>Backend: Instance created
            Backend-->>BG: JobProvisioningData
            Note over BG: Break loop on success
        else No Capacity/Quota
            Cloud-->>Backend: Error (LimitExceeded/NoCapacity)
            Backend-->>BG: Raise NoCapacityError
            Note over BG: Continue to next offer
        end
    end
```

**Key Implementation Details:**

| Component | Responsibility |
|-----------|---------------|
| `ComputeWithCreateInstanceSupport` | Interface for VM-based backends (AWS, GCP, Azure, OCI, Nebius). |
| `JobProvisioningData` | Data model containing `instance_id`, `hostname`, `ssh_port`, and `backend_data`. |
| `NoCapacityError` | Standardized error for resource unavailability. |

**Sources:**
- `create_instance` interface: [src/dstack/_internal/core/backends/base/compute.py:255-271]()
- `JobProvisioningData` model: [src/dstack/_internal/core/models/runs.py:43-43]()
- AWS Implementation: [src/dstack/_internal/core/backends/aws/compute.py:217-250]()
- GCP Implementation: [src/dstack/_internal/core/backends/gcp/compute.py:182-210]()

---

## User Data Generation

### Cloud-Init Script Creation

User data bootstraps instances with `dstack-shim`. The base `Compute` class provides utilities to generate these scripts.

```mermaid
graph TB
    GetUserData["get_user_data()"]
    
    GetUserData --> ShimCmds["get_shim_commands()"]
    GetUserData --> SetupCmds["get_setup_cloud_instance_commands()"]
    
    ShimCmds --> Download["Download dstack-shim"]
    ShimCmds --> Env["Set DSTACK_SHIM_* env vars"]
    
    SetupCmds --> Firewall["Configure Firewall (UFW)"]
    SetupCmds --> Docker["Restart Docker with NVIDIA support"]
```

**Setup Command Variants:**
- **Nebius:** Configures Docker daemon with `nvidia-container-runtime` and restarts services [src/dstack/_internal/core/backends/nebius/compute.py:68-78]().
- **Lambda Labs:** Installs `nvidia-container-toolkit` and configures cgroup driver [src/dstack/_internal/core/backends/lambdalabs/compute.py:189-200]().
- **Base:** Configures UFW to allow `DSTACK_RUNNER_SSH_PORT` (22) and `DSTACK_SHIM_HTTP_PORT` (10998) [src/dstack/_internal/core/backends/base/compute.py:24-28]().

**Sources:**
- Base user data: [src/dstack/_internal/core/backends/base/compute.py:629-650]()
- Shim commands: [src/dstack/_internal/core/backends/base/compute.py:806-830]()
- Setup commands: [src/dstack/_internal/core/backends/base/compute.py:773-780]()

---

## Backend-Specific Provisioning

### AWS Provisioning
AWS uses `boto3` to create EC2 instances. It supports Elastic Fabric Adapter (EFA) for high-performance networking on specific instance types (e.g., p4d, p5).

- **EFA Detection:** Uses regex patterns to identify EFA-enabled instances [src/dstack/_internal/server/services/backends/provisioning.py:14-30]().
- **Network Interfaces:** Configures multiple ENIs for EFA-enabled nodes [src/dstack/_internal/core/backends/aws/compute.py:102-105]().

### GCP Provisioning
GCP supports both standard VMs and TPU nodes.

- **TPU Support:** Uses `tpu_v2.TpuClient` to manage TPU nodes [src/dstack/_internal/core/backends/gcp/compute.py:127-127]().
- **Networking (RoCE):** Supports TCPX and RoCE subnetworks for A3 instance types [src/dstack/_internal/core/backends/gcp/resources.py:149-149]().
- **Mounts:** Provides instance-specific mount points for TCPX/Aperture devices on A3 megagpu nodes [src/dstack/_internal/server/services/backends/provisioning.py:37-52]().

### Nebius Provisioning
Nebius provisioning involves a two-step process: creating a boot disk and then launching the instance.

- **Disk Creation:** Calls `resources.create_disk` and waits for completion [src/dstack/_internal/core/backends/nebius/compute.py:176-187]().
- **InfiniBand Clusters:** If a placement group is provided, it attaches the instance to a specific cluster ID [src/dstack/_internal/core/backends/nebius/compute.py:156-162]().

**Sources:**
- AWS Compute: [src/dstack/_internal/core/backends/aws/compute.py:116-128]()
- GCP Compute: [src/dstack/_internal/core/backends/gcp/compute.py:105-117]()
- Nebius Compute: [src/dstack/_internal/core/backends/nebius/compute.py:92-99]()

---

## Placement Groups and Clusters

Placement groups ensure that instances are physically close in the data center to maximize networking performance.

| Backend | Implementation | Strategy |
|---------|----------------|----------|
| **AWS** | `ec2_client.create_placement_group` | `cluster`, `partition`, or `spread` [src/dstack/_internal/core/models/placement.py:70-70]() |
| **GCP** | `resource_policies_client` | `COLLOCATED` [src/dstack/_internal/core/backends/gcp/compute.py:129-131]() |
| **Nebius** | Cluster ID | Static assignment to InfiniBand fabric [src/dstack/_internal/core/backends/nebius/compute.py:156-163]() |

**Sources:**
- Placement Group Model: [src/dstack/_internal/core/models/placement.py:41-41]()
- AWS Placement: [src/dstack/_internal/core/backends/aws/compute.py:30-30]()
- GCP Placement: [src/dstack/_internal/core/backends/gcp/compute.py:70-70]()

---

## Volume Attachment

Volumes are attached during or after instance creation depending on the backend's capabilities.

- **AWS:** Uses `ComputeWithInstanceVolumesSupport` to manage EBS attachments [src/dstack/_internal/core/backends/aws/compute.py:120-120]().
- **GCP:** Supports attaching disks to both VMs and TPU nodes. TPU nodes use `data_disks` in the creation struct [src/dstack/_internal/core/backends/gcp/resources.py:178-184]().
- **OCI:** Configures block volumes during instance launch [src/dstack/_internal/core/backends/oci/compute.py:59-59]().

**Sources:**
- Volume Provisioning Data: [src/dstack/_internal/core/models/volumes.py:78-78]()
- GCP Disk Struct: [src/dstack/_internal/core/backends/gcp/resources.py:165-176]()

---

## Provisioning Data Updates

If a backend cannot provide the IP address or hostname immediately after the creation call, it implements `update_provisioning_data`.

```mermaid
graph LR
    RunJob["run_job() / create_instance()"] --> JPD_Partial["Partial JobProvisioningData<br/>(hostname=None)"]
    JPD_Partial --> Poll["update_provisioning_data()"]
    Poll --> CloudAPI["Cloud Provider API (Check Status)"]
    CloudAPI --> Success["Full JobProvisioningData<br/>(IP, Hostname)"]
    CloudAPI --> Fail["ProvisioningError"]
```

**Implementation Examples:**
- **Lambda Labs:** Polls `list_instances()` until the IP is available [src/dstack/_internal/core/backends/lambdalabs/compute.py:93-102]().
- **Base Interface:** Defined in `Compute.update_provisioning_data` [src/dstack/_internal/core/backends/base/compute.py:174-188]().

**Sources:**
- Update Interface: [src/dstack/_internal/core/backends/base/compute.py:174-188]()
- Lambda Implementation: [src/dstack/_internal/core/backends/lambdalabs/compute.py:93-114]()

---

# Page: Kubernetes Backend

# Kubernetes Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mkdocs/docs/concepts/backends.md](mkdocs/docs/concepts/backends.md)
- [mkdocs/docs/reference/dstack.yml/volume.md](mkdocs/docs/reference/dstack.yml/volume.md)
- [mkdocs/docs/reference/server/config.yml.md](mkdocs/docs/reference/server/config.yml.md)
- [mkdocs/snippets/kubernetes/dstack-backend-clusterrole.yaml](mkdocs/snippets/kubernetes/dstack-backend-clusterrole.yaml)
- [mkdocs/snippets/kubernetes/dstack-backend-role.yaml](mkdocs/snippets/kubernetes/dstack-backend-role.yaml)
- [pyproject.toml](pyproject.toml)
- [scripts/merge_kubeconfigs.sh](scripts/merge_kubeconfigs.sh)
- [scripts/setup_kubernetes.py](scripts/setup_kubernetes.py)
- [src/dstack/_internal/core/backends/kubernetes/api_client.py](src/dstack/_internal/core/backends/kubernetes/api_client.py)
- [src/dstack/_internal/core/backends/kubernetes/compute.py](src/dstack/_internal/core/backends/kubernetes/compute.py)
- [src/dstack/_internal/core/backends/kubernetes/configurator.py](src/dstack/_internal/core/backends/kubernetes/configurator.py)
- [src/dstack/_internal/core/backends/kubernetes/models.py](src/dstack/_internal/core/backends/kubernetes/models.py)
- [src/dstack/_internal/core/backends/kubernetes/resources.py](src/dstack/_internal/core/backends/kubernetes/resources.py)
- [src/dstack/_internal/core/backends/kubernetes/utils.py](src/dstack/_internal/core/backends/kubernetes/utils.py)
- [src/tests/_internal/core/backends/kubernetes/test_compute.py](src/tests/_internal/core/backends/kubernetes/test_compute.py)
- [src/tests/_internal/core/backends/kubernetes/test_configurator.py](src/tests/_internal/core/backends/kubernetes/test_configurator.py)
- [src/tests/_internal/core/backends/kubernetes/test_resources.py](src/tests/_internal/core/backends/kubernetes/test_resources.py)
- [src/tests/_internal/core/backends/kubernetes/test_utils.py](src/tests/_internal/core/backends/kubernetes/test_utils.py)

</details>



The Kubernetes backend allows `dstack` to orchestrate container-based runs by delegating provisioning and pod management to one or more Kubernetes clusters. Unlike VM-based backends that provision raw instances, the Kubernetes backend interacts with the Kubernetes API to schedule pods, manage Persistent Volume Claims (PVCs), and handle networking via proxy jumps.

## Architecture and Data Flow

The Kubernetes backend is designed to support multi-context environments, where a single `dstack` project can span multiple Kubernetes clusters (mapped to `dstack` regions) [src/dstack/_internal/core/backends/kubernetes/compute.py:145-147]().

### Core Components

*   **`KubernetesCompute`**: The main entry point for the backend, implementing interfaces for volumes, gateways, multinode runs, and privileged execution [src/dstack/_internal/core/backends/kubernetes/compute.py:134-142]().
*   **`Cluster`**: A data class representing a specific Kubernetes context, including its `ApiClient`, namespace, and proxy jump configuration [src/dstack/_internal/core/backends/kubernetes/utils.py:46-51]().
*   **`KubernetesConfigurator`**: Handles the validation of `kubeconfig` data and ensures the server can connect to the specified clusters before the backend is initialized [src/dstack/_internal/core/backends/kubernetes/configurator.py:24-32]().
*   **`ApiClient`**: A specialized wrapper around the Kubernetes Python client that handles exceptions and request timeouts [src/dstack/_internal/core/backends/kubernetes/api_client.py]().

### Natural Language to Code Entity Space

The following diagram maps high-level Kubernetes concepts to their specific implementation classes and functions within the `dstack` codebase.

```mermaid
graph TD
    subgraph "Kubernetes Backend Entities"
        Config["Backend Configuration"] -- "Validated by" --> Configurator["KubernetesConfigurator"]
        Configurator -- "Creates" --> Backend["KubernetesBackend"]
        Backend -- "Uses" --> Compute["KubernetesCompute"]
        
        Compute -- "Manages" --> Clusters["Cluster Object"]
        Clusters -- "Wraps" --> K8sClient["ApiClient"]
        
        Compute -- "Fetches" --> Offers["get_instance_offers()"]
        Compute -- "Schedules" --> Pods["run_job() / PodPhase"]
        Compute -- "Watches" --> Events["watch_events()"]
    end

    subgraph "Code Symbols"
        Configurator["KubernetesConfigurator\n(configurator.py)"]
        Compute["KubernetesCompute\n(compute.py)"]
        K8sClient["ApiClient\n(api_client.py)"]
        Offers["get_instance_offers\n(resources.py)"]
        Events["watch_events\n(utils.py)"]
    end
```
Sources: [src/dstack/_internal/core/backends/kubernetes/compute.py:134-147](), [src/dstack/_internal/core/backends/kubernetes/configurator.py:24-32](), [src/dstack/_internal/core/backends/kubernetes/resources.py:61](), [src/dstack/_internal/core/backends/kubernetes/utils.py:75]()

## Cluster Connectivity and Multi-Context Support

`dstack` can be configured to use multiple Kubernetes contexts simultaneously. Each context is treated as a separate "region" in the `dstack` resource model [src/dstack/_internal/core/backends/kubernetes/models.py:32-37]().

### Configuration Flow
1.  **Parsing**: The `get_clusters_from_backend_config` function parses the `kubeconfig` data and extracts context information [src/dstack/_internal/core/backends/kubernetes/utils.py:75-80]().
2.  **Validation**: The `check_cluster` function verifies connectivity by calling the Kubernetes `VersionApi` [src/dstack/_internal/core/backends/kubernetes/utils.py:64-72]().
3.  **Mapping**: `KubernetesCompute` initializes a `region_cluster_map` to route job requests to the correct cluster API [src/dstack/_internal/core/backends/kubernetes/compute.py:147]().

Sources: [src/dstack/_internal/core/backends/kubernetes/utils.py:64-155](), [src/dstack/_internal/core/backends/kubernetes/compute.py:145-149]()

## Resource Mapping and Scheduling

Kubernetes nodes are mapped to `dstack` `InstanceOffer` objects. The backend inspects node labels to identify hardware capabilities, specifically for GPUs.

### GPU Detection
The backend supports both NVIDIA and AMD GPUs by looking for specific labels and taints:
*   **NVIDIA**: Uses `nvidia.com/gpu.product` [src/dstack/_internal/core/backends/kubernetes/resources.py:51]().
*   **AMD**: Uses `beta.amd.com/gpu.device-id.*` to identify hardware like MI300X [src/dstack/_internal/core/backends/kubernetes/resources.py:60]().

### Resource Requests and Limits
`dstack` translates `ResourcesSpec` (CPU, Memory, GPU, Disk) into Kubernetes `ResourceRequirements` [src/dstack/_internal/core/backends/kubernetes/resources.py:151-179]().

| dstack Resource | Kubernetes Resource Name | Implementation Detail |
| :--- | :--- | :--- |
| CPU | `cpu` | Uses `Decimal` for precision [src/dstack/_internal/core/backends/kubernetes/resources.py:92]() |
| Memory | `memory` | Formatted as `Mi` strings [src/dstack/_internal/core/backends/kubernetes/resources.py:93]() |
| Disk | `ephemeral-storage` | Mapped to pod storage limits [src/dstack/_internal/core/backends/kubernetes/resources.py:94]() |
| GPU | `nvidia.com/gpu` or `amd.com/gpu` | Assigned based on `AcceleratorVendor` [src/dstack/_internal/core/backends/kubernetes/resources.py:95-96]() |

Sources: [src/dstack/_internal/core/backends/kubernetes/resources.py:49-107](), [src/dstack/_internal/core/backends/kubernetes/resources.py:151-198]()

## Pod Management and Lifecycle

When a job is submitted, `KubernetesCompute.run_job` creates several Kubernetes objects:
1.  **Jump Pod**: A persistent SSH proxy pod used to access job pods within the cluster [src/dstack/_internal/core/backends/kubernetes/compute.py:206-207]().
2.  **Job Pod**: The actual container running the workload.
3.  **Secrets**: Used to store `dockerconfigjson` for private registry access [src/dstack/_internal/core/backends/kubernetes/resources.py:56]().

### Pod State Tracking
The backend monitors pod transitions using `watch_events` [src/dstack/_internal/core/backends/kubernetes/utils.py:75](). Pod phases are mapped to `dstack` job states:

```mermaid
stateDiagram-v2
    [*] --> Pending: run_job()
    Pending --> Running: Pod Scheduled
    Running --> Succeeded: Container Exit 0
    Running --> Failed: Container Exit >0
    Pending --> Failed: Scheduling Timeout
```
Sources: [src/dstack/_internal/core/backends/kubernetes/resources.py:71-83](), [src/dstack/_internal/core/backends/kubernetes/compute.py:184-210]()

## Volume Management (PVCs)

The Kubernetes backend implements `ComputeWithVolumeSupport` using **PersistentVolumeClaims (PVCs)**. 

*   **Creation**: When a volume is requested, `dstack` creates a PVC in the cluster namespace [mkdocs/snippets/kubernetes/dstack-backend-role.yaml:17-18]().
*   **Mounting**: Volumes are attached to pods via `volumeMounts` and `volumes` in the Pod spec [src/dstack/_internal/core/backends/kubernetes/compute.py:100-106]().
*   **Lifecycle**: Volumes can be managed independently of jobs, allowing data persistence across runs.

Sources: [src/dstack/_internal/core/backends/kubernetes/compute.py:138](), [mkdocs/snippets/kubernetes/dstack-backend-role.yaml:17-18]()

## RBAC and Security

For `dstack` to manage resources, the service account used by the backend requires specific permissions. A helper script `scripts/setup_kubernetes.py` is provided to automate the creation of these resources [scripts/setup_kubernetes.py:8-12]().

The required permissions include:
*   `pods`: get, watch, create, delete [mkdocs/snippets/kubernetes/dstack-backend-role.yaml:7-9]()
*   `services`: get, create, delete [mkdocs/snippets/kubernetes/dstack-backend-role.yaml:10-12]()
*   `secrets`: create, delete [mkdocs/snippets/kubernetes/dstack-backend-role.yaml:13-15]()
*   `persistentvolumeclaims`: get, create, delete [mkdocs/snippets/kubernetes/dstack-backend-role.yaml:16-18]()

Sources: [mkdocs/snippets/kubernetes/dstack-backend-role.yaml:1-19](), [scripts/setup_kubernetes.py:86-193]()

---

# Page: Execution Layer

# Execution Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runner/.justfile](runner/.justfile)
- [runner/README.md](runner/README.md)
- [runner/cmd/runner/main.go](runner/cmd/runner/main.go)
- [runner/cmd/shim/main.go](runner/cmd/shim/main.go)
- [runner/go.mod](runner/go.mod)
- [runner/go.sum](runner/go.sum)
- [runner/internal/runner/api/http.go](runner/internal/runner/api/http.go)
- [runner/internal/runner/api/server.go](runner/internal/runner/api/server.go)
- [runner/internal/shim/backends/aws.go](runner/internal/shim/backends/aws.go)
- [runner/internal/shim/backends/backends.go](runner/internal/shim/backends/backends.go)
- [runner/internal/shim/backends/base.go](runner/internal/shim/backends/base.go)
- [runner/internal/shim/backends/gcp.go](runner/internal/shim/backends/gcp.go)
- [runner/internal/shim/docker.go](runner/internal/shim/docker.go)
- [runner/internal/shim/docker_test.go](runner/internal/shim/docker_test.go)
- [runner/internal/shim/models.go](runner/internal/shim/models.go)
- [runner/internal/shim/volumes.go](runner/internal/shim/volumes.go)
- [src/dstack/_internal/server/schemas/runner.py](src/dstack/_internal/server/schemas/runner.py)
- [src/dstack/_internal/server/services/runner/client.py](src/dstack/_internal/server/services/runner/client.py)

</details>



## Purpose and Scope

The Execution Layer is the Go-based runtime system responsible for executing dstack jobs within Docker containers. It consists of two main components written in Go:

- **dstack-shim**: Manages Docker containers, handles instance-level operations, and provides an HTTP API for task management and resource allocation.
- **dstack-runner**: Executes job commands inside containers, manages repository setup, handles PTY for interactive sessions, and streams logs.

This page provides an overview of the execution layer architecture and how these components interact. For detailed information about specific subsystems, see:
- Runner implementation and job lifecycle: [Runner Architecture](#4.1)
- Job execution details and environment setup: [Job Execution](#4.2)
- Shim design and Docker management: [Shim Architecture](#4.3)
- Container lifecycle and GPU configuration: [Docker Integration](#4.4)
- Communication protocols between components: [Runner-Shim Communication](#4.5)

For information about how the Python server interacts with the execution layer, see [Job Processing Pipeline](#2.4) and [Instance Lifecycle Management](#2.5).

---

## Component Architecture

The execution layer operates as a two-tier system where the shim manages containers and the runner executes jobs within those containers.

```mermaid
graph TB
    subgraph "Host System"
        Shim["dstack-shim<br/>(Go Binary)"]
        Docker["Docker Daemon"]
        HostFS["Host Filesystem<br/>~/.dstack/"]
        
        Shim -->|"Container API"| Docker
        Shim -->|"Manages"| HostFS
    end
    
    subgraph "Container"
        Runner["dstack-runner<br/>(Go Binary)"]
        ContainerFS["/tmp/runner/"]
        Job["User Job Process"]
        
        Runner -->|"Executes"| Job
        Runner -->|"Writes logs"| ContainerFS
    end
    
    Server["dstack-server<br/>(Python)"] -->|"HTTP: Task Submit<br/>POST /api/tasks"| Shim
    Server -->|"HTTP: Job Submit<br/>POST /api/submit"| Runner
    
    Docker -->|"Starts"| Container
    HostFS -->|"Volume mount"| ContainerFS
    
    style Shim fill:none
    style Runner fill:none
    style Server fill:none
```

**Sources**: [runner/cmd/shim/main.go:60-192](), [runner/cmd/runner/main.go:58-116](), [runner/internal/shim/docker.go:150-208]()

---

## Binary Structure and Deployment

Both execution layer binaries are compiled from the same Go module but serve different roles.

### Binary Locations

| Component | Host Path | Container Path | Purpose |
|-----------|-----------|----------------|---------|
| `dstack-shim` | `/usr/local/bin/dstack-shim` | N/A (runs on host) | Container orchestrator |
| `dstack-runner` | `/usr/local/bin/dstack-runner` | `/usr/local/bin/dstack-runner` | Job executor |

**Shim and Runner Initialization**

The shim is typically pre-installed during instance provisioning. It can be configured with a download URL for the runner binary via the `--runner-download-url` flag [runner/cmd/shim/main.go:97-102]().

```mermaid
graph LR
    Provision["Instance Provisioning"] -->|"Install"| ShimBinary["dstack-shim<br/>/usr/local/bin/"]
    ShimBinary -->|"--runner-download-url"| Download["Download dstack-runner"]
    Download -->|"HTTP GET"| RunnerURL["Binary URL"]
    Download -->|"Save to"| RunnerBinary["/usr/local/bin/dstack-runner"]
    
    style ShimBinary fill:none
    style RunnerBinary fill:none
```

**Sources**: [runner/cmd/shim/main.go:97-110](), [runner/internal/shim/models.go:25-32]()

---

## Runtime Directory Structure

The execution layer uses specific directories for logs, state, and temporary files.

- **`~/.dstack/`**: Shim home directory, configurable via `--shim-home` [runner/cmd/shim/main.go:66-73]().
- **`/tmp/runner/`**: Runner temporary directory, contains logs and execution artifacts [runner/cmd/runner/main.go:63-69]().
- **`/dstack/`**: Runner data directory for SSH and configuration [runner/cmd/runner/main.go:179-180]().

**Sources**: [runner/cmd/shim/main.go:66-73](), [runner/cmd/runner/main.go:63-69](), [runner/cmd/runner/main.go:179-180]()

---

## Communication Flow

The execution layer uses HTTP APIs for all communication between components.

```mermaid
sequenceDiagram
    participant Server as dstack-server (Python)
    participant Shim as dstack-shim (Go)
    participant Docker as Docker Daemon
    participant Runner as dstack-runner (Go)
    
    Server->>Shim: POST /api/tasks (TaskSubmitRequest)
    Shim->>Docker: Pull image & Create container
    Docker-->>Shim: Container created
    Shim->>Docker: Start container
    Docker->>Runner: Launch dstack-runner start
    
    Runner->>Runner: Start HTTP server (:10999)
    
    Server->>Runner: POST /api/submit (SubmitBody)
    Runner-->>Server: 200 OK
    
    Server->>Runner: POST /api/upload_code (Repo Blob)
    Runner-->>Server: 200 OK
    
    Server->>Runner: POST /api/run
    Runner->>Runner: Execute job [async]
    Runner-->>Server: 200 OK (JobInfoResponse)
    
    loop Log polling
        Server->>Runner: GET /api/pull?timestamp=T
        Runner-->>Server: PullResponse (logs, states)
    end
```

**Sources**: [src/dstack/_internal/server/services/runner/client.py:60-200](), [runner/internal/runner/api/server.go:63-71](), [runner/internal/runner/api/http.go:43-176]()

---

## Process Lifecycle

### Shim Task States

The shim tracks the lifecycle of containers through the `TaskStatus` enum [runner/internal/shim/docker.go:228-233]().

| Status | Description |
|--------|-------------|
| `pending` | Task created but not yet started |
| `preparing` | Resources (volumes, GPUs) being allocated |
| `pulling` | Docker image pull in progress [runner/internal/shim/docker.go:89-148]() |
| `creating` | Container being created |
| `running` | Container is active |
| `terminated` | Container has exited or been removed |

**Sources**: [runner/internal/shim/docker.go:228-233](), [src/dstack/_internal/server/schemas/runner.py:192-198]()

### Runner Execution States

The runner operates as a state machine managed by the `RunExecutor` [runner/internal/runner/api/server.go:126-133]().

1. **WaitSubmit**: Initial state, waiting for `POST /api/submit` [runner/internal/runner/api/http.go:43-64]().
2. **WaitRun**: Configuration received, waiting for code upload or `POST /api/run` [runner/internal/runner/api/http.go:150-158]().
3. **ServeLogs**: Job is executing, logs are being collected [runner/internal/runner/api/http.go:156]().
4. **WaitLogsFinished**: Job completed, waiting for server to fetch remaining logs [runner/internal/runner/api/server.go:132]().

**Sources**: [runner/internal/runner/api/http.go:43-176](), [runner/internal/runner/api/server.go:126-133]()

---

## State Management and Recovery

The shim is designed to be stateless across restarts by recovering its state from the Docker daemon.

```mermaid
graph TB
    [NewDockerRunner] --> [restoreStateFromContainers]
    [restoreStateFromContainers] --> List["Docker List (label=ai.dstack.shim.is-task)"]
    List --> Loop["For each container"]
    Loop --> TaskStorage["Rebuild TaskStorage"]
    Loop --> GpuLock["Rebuild GpuLock from container device config"]
```

The shim uses Docker labels (`ai.dstack.shim.is-task` and `ai.dstack.shim.task-id`) to identify and recover managed containers [runner/internal/shim/docker.go:43-51]().

**Sources**: [runner/internal/shim/docker.go:210-245](), [runner/internal/shim/docker.go:161-207]()

---

## Configuration Parameters

Both components accept configuration via CLI flags and environment variables.

### Shim Parameters
- `--shim-http-port`: Default `10998` [runner/cmd/shim/main.go:82-88]().
- `--pass-env`: Comma-separated list of host env vars to pass to containers [runner/cmd/shim/main.go:162-168]().
- `--privileged`: Enables Docker privileged mode [runner/cmd/shim/main.go:169-174]().

### Runner Parameters
- `--http-port`: Default `10999` [runner/cmd/runner/main.go:78-82]().
- `--ssh-port`: Default `10022` [runner/cmd/runner/main.go:83-88]().
- `--ssh-authorized-key`: Keys for the internal SSH server [runner/cmd/runner/main.go:89-93]().

**Sources**: [runner/cmd/shim/main.go:64-188](), [runner/cmd/runner/main.go:50-106]()

---

## Execution Layer APIs

### Shim API
The shim provides endpoints for task lifecycle and hardware monitoring.
- `POST /api/tasks`: Submit a new task configuration.
- `GET /api/tasks/{id}`: Get task status and image pull progress [runner/internal/shim/models.go:121-131]().
- `GET /api/metrics`: System-level metrics (CPU, RAM, GPU) [src/dstack/_internal/server/schemas/runner.py:171-177]().

### Runner API
The runner provides endpoints for job execution within the container.
- `POST /api/submit`: Send `JobSpec` and `RunSpec` [src/dstack/_internal/server/schemas/runner.py:57-123]().
- `POST /api/upload_code`: Stream repository archives or blobs [runner/internal/runner/api/http.go:131-148]().
- `GET /api/pull`: Fetch job logs and state transitions (`JobStateEvent`) [src/dstack/_internal/server/schemas/runner.py:43-50]().

**Sources**: [runner/internal/runner/api/server.go:63-71](), [src/dstack/_internal/server/schemas/runner.py:1-251](), [runner/internal/runner/api/http.go:23-39]()

---

# Page: Runner Architecture

# Runner Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runner/.justfile](runner/.justfile)
- [runner/README.md](runner/README.md)
- [runner/cmd/runner/main.go](runner/cmd/runner/main.go)
- [runner/cmd/shim/main.go](runner/cmd/shim/main.go)
- [runner/go.mod](runner/go.mod)
- [runner/go.sum](runner/go.sum)
- [runner/internal/runner/api/http.go](runner/internal/runner/api/http.go)
- [runner/internal/runner/api/server.go](runner/internal/runner/api/server.go)
- [runner/internal/shim/backends/aws.go](runner/internal/shim/backends/aws.go)
- [runner/internal/shim/backends/backends.go](runner/internal/shim/backends/backends.go)
- [runner/internal/shim/backends/base.go](runner/internal/shim/backends/base.go)
- [runner/internal/shim/backends/gcp.go](runner/internal/shim/backends/gcp.go)
- [runner/internal/shim/docker.go](runner/internal/shim/docker.go)
- [runner/internal/shim/docker_test.go](runner/internal/shim/docker_test.go)
- [runner/internal/shim/models.go](runner/internal/shim/models.go)
- [runner/internal/shim/volumes.go](runner/internal/shim/volumes.go)
- [src/dstack/_internal/server/schemas/runner.py](src/dstack/_internal/server/schemas/runner.py)
- [src/dstack/_internal/server/services/runner/client.py](src/dstack/_internal/server/services/runner/client.py)

</details>



## Purpose and Scope

This document describes the architecture of **dstack-runner**, the Go-based job executor that runs inside Docker containers. The runner is responsible for preparing the execution environment, managing job state, setting up repositories, and executing user commands with proper isolation and logging.

The runner operates as a state-managed HTTP server within the container, communicating with the **dstack-shim** to receive job specifications and stream execution history back to the **dstack-server**.

---

## RunExecutor Overview

The core component of dstack-runner is the `RunExecutor` struct, which orchestrates all aspects of job execution. It maintains job state, manages the repository, handles credentials, and executes commands.

### RunExecutor Structure

```mermaid
graph TB
    subgraph "RunExecutor Core State"
        State["state: string<br/>(WaitSubmit → WaitRun → ServeLogs → WaitLogsFinished)"]
        JobStateHistory["jobStateHistory: []JobStateEvent"]
        Timestamp["timestamp: int64"]
    end
    
    subgraph "Directory Management"
        TempDir["tempDir: string"]
        DstackDir["dstackDir: string"]
        RepoDir["repoDir: string"]
        CodePath["codePath: string"]
        JobWorkingDir["jobWorkingDir: string"]
    end
    
    subgraph "Job Specification"
        SubmitBody["body: schemas.SubmitBody"]
        JobSpec["jobSpec: schemas.JobSpec"]
        ClusterInfo["clusterInfo: schemas.ClusterInfo"]
        Secrets["secrets: map[string]string"]
    end
    
    subgraph "User Context"
        CurrentUser["currentUser: linuxuser.User"]
        JobUid["jobUid: int"]
        JobGid["jobGid: int"]
    end
    
    subgraph "Log Writers"
        JobLogs["jobLogs: *appendWriter"]
        JobWsLogs["jobWsLogs: *appendWriter"]
        RunnerLogs["runnerLogs: *appendWriter"]
    end
    
    subgraph "Concurrency Control"
        Mutex["mu: *sync.RWMutex"]
    end
    
    State --> Mutex
    JobLogs --> Mutex
    JobWsLogs --> Mutex
    RunnerLogs --> Mutex
```

**Sources:** `RunExecutor` definition in [runner/internal/executor/executor.go:53-83]().

The `RunExecutor` is constructed via `NewRunExecutor`, which initializes the state machine and log writers. It also takes a `linuxuser.User` representing the process owner (usually root) and an `ssh.Sshd` instance for managing remote access.

**Sources:** `NewRunExecutor` in [runner/internal/executor/executor.go:92-142]().

---

## Runner State Machine

The runner transitions through specific states defined in `executor/executor.go`. These states control which HTTP API endpoints are accessible and how the runner responds to the server's lifecycle commands.

### State Transitions

| State | Description | Trigger |
|-------|-------------|---------|
| `WaitSubmit` | Initial state. Waiting for job metadata. | `NewRunExecutor` |
| `WaitRun` | Metadata received. Waiting for code upload or start signal. | `submitPostHandler` |
| `ServeLogs` | Job is actively running or has finished; logs are available. | `runPostHandler` |
| `WaitLogsFinished` | Final state. Signals that the shim has collected all logs. | `stopPostHandler` or `Run` completion |

```mermaid
stateDiagram-v2
    [*] --> WaitSubmit
    WaitSubmit --> WaitRun: /api/submit
    WaitRun --> WaitRun: /api/upload_code
    WaitRun --> ServeLogs: /api/run
    ServeLogs --> WaitLogsFinished: /api/stop OR Job Finish
    WaitLogsFinished --> [*]
```

**Sources:** State constants in [runner/internal/executor/executor.go:285-298](). Transition logic in [runner/internal/runner/api/http.go:43-176]().

---

## HTTP API

The runner exposes a Go-based HTTP server using a custom router. This API is consumed by the `RunnerClient` in the Python server and by the shim.

### Core Endpoints

| Route | Method | Function | Handler |
|-------|--------|----------|---------|
| `/api/submit` | POST | Submits the `SubmitBody` (JobSpec, RunSpec, etc.) | `submitPostHandler` |
| `/api/upload_code` | POST | Uploads the repository blob (tarball/diff) | `uploadCodePostHandler` |
| `/api/run` | POST | Starts the execution of the job commands | `runPostHandler` |
| `/api/pull` | GET | Polls for `PullResponse` (logs and state events) | `pullGetHandler` |
| `/api/metrics` | GET | Returns CPU, memory, and GPU utilization | `metricsGetHandler` |
| `/logs_ws` | GET | WebSocket endpoint for real-time log streaming | `logsWsGetHandler` |

**Sources:** Router registration in [runner/internal/runner/api/server.go:63-71](). Handler implementations in [runner/internal/runner/api/http.go:23-200]().

### Data Flow: Server to Runner

The Python `RunnerClient` initiates the execution by calling `submit_job`, `upload_code`, and finally `run_job`.

```mermaid
sequenceDiagram
    participant S as dstack-server
    participant R as dstack-runner
    participant E as RunExecutor
    
    S->>R: POST /api/submit (SubmitBody)
    R->>E: SetJob(body), SetRunnerState(WaitRun)
    S->>R: POST /api/upload_code (Repo Archive)
    R->>E: WriteRepoBlob(Body)
    S->>R: POST /api/run
    R->>E: SetRunnerState(ServeLogs)
    R->>E: Run(ctx) in goroutine
    E->>E: execJob()
    R-->>S: 200 OK (JobInfoResponse)
```

**Sources:** Python client calls in [src/dstack/_internal/server/services/runner/client.py:115-186](). Go handler logic in [runner/internal/runner/api/http.go:43-176]().

---

## Job Execution Flow

The `Run()` method in `RunExecutor` is the central orchestration point. It handles the environment setup, repository extraction, and process execution.

### Execution Sequence

1.  **Environment Preparation**: Resolves the job user (`fillUser`) and creates necessary directories (`prepareJobWorkingDir`).
2.  **Repository Setup**: Calls `setupRepo()` to extract the code archive uploaded via `/api/upload_code`.
3.  **Credential Setup**: Writes SSH keys and repository credentials to the container filesystem.
4.  **State Transition**: Sets job state to `RUNNING`.
5.  **Process Execution**: Calls `execJob()` which spawns the command in a PTY (Pseudo-Terminal).
6.  **Log Streaming**: Captures PTY output and writes it to `jobLogs` (stripped) and `jobWsLogs` (raw ANSI).
7.  **Finalization**: Captures the exit status and sets the job state to `DONE` or `FAILED`.

**Sources:** `Run` implementation in [runner/internal/executor/executor.go:145-283](). `execJob` in [runner/internal/executor/executor.go:398-554]().

### Log Management

The runner uses an `appendWriter` to store log events in memory, allowing clients to poll for new logs using a timestamp.

```go
type LogEvent struct {
    Timestamp int64  `json:"timestamp"`
    Message   []byte `json:"message"`
}
```

**Sources:** `LogEvent` schema in [runner/internal/schemas/schemas.go:17-21](). Log polling logic in [runner/internal/runner/api/http.go:178-194]().

---

## Metrics Collection

The runner includes a `MetricsCollector` that gathers system utilization data, including GPU metrics via DCGM (Data Center GPU Manager) if available.

### Supported Metrics
- **CPU**: Total usage in microseconds.
- **Memory**: Usage and working set bytes.
- **GPU**: Memory usage and utilization percentage per device.

**Sources:** `MetricsResponse` schema in [runner/internal/schemas/schemas.go:69-75](). Collector initialization in [runner/internal/runner/api/server.go:38-41]().

---

## User Context and Isolation

The runner executes commands as the user specified in the `JobSpec`. It uses `linuxuser.FromCurrentProcess()` to identify its own capabilities and `os/user` to resolve job-specific users.

- **Root Requirement**: The runner must start as `root` to manage users and PTY ownership.
- **PTY Handling**: The slave PTY device ownership is changed to the job user's UID to allow standard I/O operations.
- **Supplementary Groups**: The job process is started with the supplementary groups of the target user.

**Sources:** User resolution in [runner/internal/executor/executor.go:648-733](). PTY ownership logic in [runner/internal/executor/executor.go:778-782](). Root check in [runner/cmd/runner/main.go:151-157]().

---

## Repository and Archive Handling

The runner handles repository code and file archives separately:
- **Repo Blob**: Uploaded via `/api/upload_code`, typically containing the project source.
- **File Archives**: Uploaded via `/api/upload_archive`, used for large assets or specific task files.

Archives are written to a temporary directory and extracted during the `Run()` sequence.

**Sources:** `uploadArchivePostHandler` in [runner/internal/runner/api/http.go:68-127](). `WriteFileArchive` in [runner/internal/executor/executor.go:900-912]().

---

# Page: Job Execution

# Job Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mkdocs/docs/concepts/tasks.md](mkdocs/docs/concepts/tasks.md)
- [mkdocs/docs/examples.md](mkdocs/docs/examples.md)
- [mkdocs/docs/examples/training/miles.md](mkdocs/docs/examples/training/miles.md)
- [runner/cmd/runner/main.go](runner/cmd/runner/main.go)
- [runner/cmd/shim/main.go](runner/cmd/shim/main.go)
- [runner/go.mod](runner/go.mod)
- [runner/go.sum](runner/go.sum)
- [runner/internal/runner/api/http.go](runner/internal/runner/api/http.go)
- [runner/internal/runner/api/server.go](runner/internal/runner/api/server.go)
- [runner/internal/shim/docker.go](runner/internal/shim/docker.go)
- [runner/internal/shim/docker_test.go](runner/internal/shim/docker_test.go)
- [runner/internal/shim/models.go](runner/internal/shim/models.go)
- [src/dstack/_internal/core/consts.py](src/dstack/_internal/core/consts.py)
- [src/dstack/_internal/server/schemas/runner.py](src/dstack/_internal/server/schemas/runner.py)
- [src/dstack/_internal/server/services/runner/client.py](src/dstack/_internal/server/services/runner/client.py)
- [src/tests/_internal/server/services/runner/test_client.py](src/tests/_internal/server/services/runner/test_client.py)

</details>



This page describes how the `RunExecutor` in `dstack-runner` executes jobs, focusing on environment setup, user credential resolution, PTY (pseudo-terminal) handling, log streaming, and state tracking. For the overall runner architecture, see [Runner Architecture]().

## Execution Overview

The `RunExecutor` struct in [runner/internal/runner/executor/executor.go:53-83]() manages job execution. After receiving a job submission via `SetJob()` and code via `SetCodePath()`, the `Run()` method executes the job through these stages:

1.  **User credential resolution** - Resolve user/group IDs and prepare home directory.
2.  **Working directory preparation** - Create and configure the job working directory.
3.  **Repository setup** - Clone git repo or extract code archive.
4.  **File setup** - Extract file archives to specified paths.
5.  **Credential setup** - Configure SSH keys or OAuth tokens for repository access.
6.  **Environment preparation** - Set environment variables and configure SSH.
7.  **Command execution** - Execute job commands in a PTY with proper credentials.
8.  **State tracking** - Record state transitions and collect logs.

### Execution Flow Diagram

```mermaid
flowchart TD
    SetJob["SetJob(SubmitBody)"] --> SetCodePath["SetCodePath(codePath)"]
    SetCodePath --> Run["Run(ctx)"]
    
    Run --> FillUser["fillUser(jobSpec.User)"]
    FillUser --> PrepWorkDir["prepareJobWorkingDir()"]
    PrepWorkDir --> SetupRepo["setupRepo()"]
    SetupRepo --> SetupFiles["setupFiles()"]
    SetupFiles --> SetupCreds["setupCredentials()"]
    SetupCreds --> SetRunning["SetJobState(RUNNING)"]
    SetRunning --> ExecJob["execJob(ctx, logFile)"]
    
    ExecJob --> BuildEnv["Build environment map"]
    BuildEnv --> PrepSSH["Prepare SSH directories"]
    PrepSSH --> WriteMPI["Write MPI hostfile"]
    WriteMPI --> StartCmd["startCommand(cmd)"]
    StartCmd --> CopyOutput["Copy PTY output to logs"]
    CopyOutput --> Wait["cmd.Wait()"]
    
    Wait --> Success{"Exit\nCode?"}
    Success -->|0| Done["SetJobState(DONE)"]
    Success -->|non-zero| Failed["SetJobState(FAILED)"]
    Success -->|timeout| Terminated["SetJobState(TERMINATED)"]
```

**Sources:**
- [runner/internal/runner/executor/executor.go:145-283]()
- [runner/internal/runner/executor/executor.go:285-298]()

## State Tracking

The `RunExecutor` tracks job state changes through the `jobStateHistory` field, recording `JobStateEvent` entries with timestamps.

| Method | Description |
| :--- | :--- |
| `SetJobState(ctx, state)` | Records a simple state transition. |
| `SetJobStateWithTerminationReason(...)` | Records termination with reason/message. |
| `SetJobStateWithExitStatus(...)` | Records completion with exit code. |

### JobStateEvent Schema
The `JobStateEvent` struct [runner/internal/runner/schemas/schemas.go:9-15]() (and its Python equivalent [src/dstack/_internal/server/schemas/runner.py:23-29]()) contains:
- `State`: Current status (RUNNING, DONE, FAILED, etc.).
- `Timestamp`: Monotonic timestamp in milliseconds.
- `TerminationReason`: Optional machine-readable reason.
- `ExitStatus`: Optional process exit code.

### Runner State Machine
The `RunExecutor.state` field tracks the internal runner state:

```mermaid
stateDiagram-v2
    [*] --> WaitSubmit
    WaitSubmit --> WaitRun: "submitPostHandler"
    WaitRun --> ServeLogs: "runPostHandler"
    ServeLogs --> WaitLogsFinished: "Execution complete"
    WaitLogsFinished --> [*]
```

**Sources:**
- [runner/internal/runner/executor/executor.go:73-79]()
- [runner/internal/runner/api/http.go:43-64]()
- [runner/internal/runner/api/http.go:150-176]()
- [runner/internal/runner/schemas/schemas.go:9-15]()

## User Credentials

The `RunExecutor` resolves user credentials to ensure job commands execute with appropriate permissions. User information is specified in `jobSpec.User` [runner/internal/runner/schemas/schemas.go:114-121]().

### User Resolution
The `fillUser()` function [runner/internal/runner/executor/executor.go:648-733]() handles resolution:
1.  **Resolve UID/GID**: Lookups via `os/user` package.
2.  **Home Directory**: Sets the user's home or defaults to `/root` if running as root without a home dir [runner/cmd/runner/main.go:158-161]().
3.  **Supplementary Groups**: Fetches groups from the OS user database.

### Applying Credentials
1.  **Process Credentials**: If the runner is root, it sets `cmd.SysProcAttr.Credential` to the target user [runner/internal/runner/executor/executor.go:437-454]().
2.  **Directory Ownership**: The runner fixes ownership of `/dstack` and SSH directories to ensure `sshd` strict modes pass [runner/cmd/runner/main.go:187-196]().

**Sources:**
- [runner/internal/runner/executor/executor.go:648-733]()
- [runner/cmd/runner/main.go:151-175]()
- [runner/internal/runner/executor/executor.go:341-354]()

## Environment Setup

The `execJob()` method [runner/internal/runner/executor/executor.go:390-554]() builds the job environment:

### DSTACK_* Variables
The runner injects several metadata variables [runner/internal/runner/executor/executor.go:398-412]():
- `DSTACK_RUN_ID`: Run identifier.
- `DSTACK_JOB_ID`: Job submission identifier.
- `DSTACK_NODE_RANK`: Current node rank (0-indexed).
- `DSTACK_GPUS_NUM`: Total GPUs available across nodes.

### Profile Configuration
The executor writes environment variables to `/dstack/profile` [runner/internal/runner/executor/executor.go:871-897]() and sources it in `/etc/profile` [runner/internal/runner/executor/executor.go:899-912](). This ensures variables persist for SSH sessions.

### SSH Configuration
For multi-node jobs, the executor configures internal SSH [runner/internal/runner/executor/executor.go:505-513]():
1.  **Private Key**: Written to `~/.ssh/dstack_job` [runner/internal/runner/executor/executor.go:914-927]().
2.  **Authorized Keys**: Appends the job's public key to `~/.ssh/authorized_keys` [runner/internal/runner/executor/executor.go:928-939]().
3.  **SSH Config**: Generates a config with `StrictHostKeyChecking no` for all cluster peers [runner/internal/runner/executor/executor.go:941-962]().

**Sources:**
- [runner/internal/runner/executor/executor.go:398-535]()
- [runner/internal/runner/executor/executor.go:871-912]()
- [runner/internal/runner/executor/executor.go:914-962]()

## Container Management (Shim)

The `dstack-shim` manages the Docker lifecycle for tasks. It uses a `DockerRunner` [runner/internal/shim/docker.go:150-159]() to interface with the Docker Engine.

### Task Lifecycle in Shim
Tasks in the shim follow a state machine defined in `TaskStatus` [runner/internal/shim/models.go:121-131]():
- `PENDING` -> `PREPARING` -> `PULLING` -> `RUNNING` -> `TERMINATED`.

### GPU Allocation and Locking
The shim manages GPU devices via a `GpuLock` [runner/internal/shim/docker.go:187-190](). It inspects the host for NVIDIA or AMD GPUs [runner/internal/shim/docker.go:181-186]() and configures container device requests [runner/internal/shim/docker.go:1030-1045]().

### Image Pull Tracking
The `PullTracker` [runner/internal/shim/docker.go:89-92]() monitors Docker pull progress by parsing JSON stream messages from the Docker API [runner/internal/shim/docker.go:61-68](), calculating `DownloadedBytes` and `ExtractedBytes` [runner/internal/shim/docker.go:132-148]().

**Sources:**
- [runner/internal/shim/docker.go:150-208]()
- [runner/internal/shim/docker.go:89-148]()
- [runner/internal/shim/models.go:85-107]()

## Communication Protocol

The server and runner/shim communicate via a structured HTTP API.

### Runner API Endpoints
Defined in `NewServer` [runner/internal/runner/api/server.go:35-73]():
- `POST /api/submit`: Submit job specification [runner/internal/runner/api/http.go:43-64]().
- `POST /api/upload_code`: Upload repository binary blob [runner/internal/runner/api/http.go:131-148]().
- `POST /api/run`: Trigger execution [runner/internal/runner/api/http.go:150-176]().
- `GET /api/pull`: Stream logs and state events [runner/internal/runner/api/http.go:178-194]().

### Shim API Endpoints
The shim provides a similar API but focused on container tasks:
- `POST /api/tasks/submit`: Register a Docker task.
- `GET /api/tasks/{id}`: Get task status and image pull progress [runner/internal/shim/models.go:121-131]().

**Sources:**
- [runner/internal/runner/api/server.go:63-72]()
- [runner/internal/runner/api/http.go:43-199]()
- [src/dstack/_internal/server/services/runner/client.py:60-124]()

## Summary Table: Execution Entities

| Entity | Code Symbol | Role |
| :--- | :--- | :--- |
| **Job Spec** | `SubmitBody` | Contains commands, env, and repo metadata [runner/internal/runner/schemas/schemas.go:100-128](). |
| **Process** | `RunExecutor` | Orchestrates local Linux process execution [runner/internal/runner/executor/executor.go:53](). |
| **Container** | `DockerRunner` | Orchestrates Docker container execution [runner/internal/shim/docker.go:150](). |
| **SSH Server** | `Sshd` | Manages the runner's SSH daemon for user access [runner/internal/runner/ssh/sshd.go](). |
| **Metrics** | `MetricsCollector` | Collects CPU/Memory/GPU usage during execution [runner/internal/runner/metrics/collector.go](). |

**Sources:**
- [runner/internal/runner/executor/executor.go:53-83]()
- [runner/internal/shim/docker.go:150-159]()
- [runner/internal/runner/schemas/schemas.go:100-128]()

---

# Page: Shim Architecture

# Shim Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runner/cmd/runner/main.go](runner/cmd/runner/main.go)
- [runner/cmd/shim/main.go](runner/cmd/shim/main.go)
- [runner/docs/shim.openapi.yaml](runner/docs/shim.openapi.yaml)
- [runner/go.mod](runner/go.mod)
- [runner/go.sum](runner/go.sum)
- [runner/internal/runner/api/http.go](runner/internal/runner/api/http.go)
- [runner/internal/runner/api/server.go](runner/internal/runner/api/server.go)
- [runner/internal/shim/api/api_test.go](runner/internal/shim/api/api_test.go)
- [runner/internal/shim/api/handlers.go](runner/internal/shim/api/handlers.go)
- [runner/internal/shim/api/handlers_test.go](runner/internal/shim/api/handlers_test.go)
- [runner/internal/shim/api/schemas.go](runner/internal/shim/api/schemas.go)
- [runner/internal/shim/api/server.go](runner/internal/shim/api/server.go)
- [runner/internal/shim/docker.go](runner/internal/shim/docker.go)
- [runner/internal/shim/docker_test.go](runner/internal/shim/docker_test.go)
- [runner/internal/shim/models.go](runner/internal/shim/models.go)
- [runner/internal/shim/task.go](runner/internal/shim/task.go)
- [src/dstack/_internal/server/schemas/runner.py](src/dstack/_internal/server/schemas/runner.py)
- [src/dstack/_internal/server/services/runner/client.py](src/dstack/_internal/server/services/runner/client.py)

</details>



The dstack Shim (`dstack-shim`) is a Go-based middleware component that bridges the dstack server and Docker. It implements the `DockerRunner` which manages container lifecycle, GPU allocation via `GpuLock`, task state through `TaskStorage`, and exposes an HTTP API via `ShimServer`. The shim handles task submission, image pulling, container creation/execution, and resource cleanup.

For information about the Runner component that executes inside containers, see [Runner Architecture](#4.1).

## Core Components

The shim consists of four main components:

| Component | Type | Purpose |
|-----------|------|---------|
| `ShimServer` | HTTP API Server | Exposes REST endpoints for task management |
| `DockerRunner` | Container Manager | Orchestrates Docker containers and manages task lifecycle |
| `TaskStorage` | State Manager | Thread-safe in-memory storage for task state |
| `GpuLock` | Resource Allocator | Prevents GPU oversubscription across tasks |

Sources:
- [runner/internal/shim/api/server.go:29-49]()
- [runner/internal/shim/docker.go:150-159]()
- [runner/internal/shim/task.go:145-149]()

## System Architecture

**Component interaction diagram showing code entities**

```mermaid
graph TB
    ShimClient["RunnerClient\n(Python SDK)"] -->|"POST /api/tasks"| ShimServer["ShimServer\n(api/server.go)"]
    ShimClient -->|"GET /api/healthcheck"| ShimServer
    
    ShimServer -->|"Submit(TaskConfig)"| DockerRunner["DockerRunner\n(shim/docker.go)"]
    ShimServer -->|"Run(taskID)"| DockerRunner
    ShimServer -->|"Terminate(taskID)"| DockerRunner
    
    DockerRunner -->|"Add(task)"| TaskStorage["TaskStorage\n(shim/task.go)"]
    DockerRunner -->|"Update(task)"| TaskStorage
    TaskStorage -->|"map[string]Task"| TaskMap["tasks\n(in-memory)"]
    
    DockerRunner -->|"Acquire(count)"| GpuLock["GpuLock\n(shim/gpu.go)"]
    DockerRunner -->|"Release(ids)"| GpuLock
    
    DockerRunner -->|"ImagePull()"| DockerClient["docker.Client\n(API Negotiation)"]
    DockerRunner -->|"ContainerCreate()"| DockerClient
    DockerRunner -->|"ContainerStart()"| DockerClient
    DockerClient -->|"Creates"| Container["Docker Container"]
    
    Container -->|"Runs"| Runner["dstack-runner\n(inside container)"]
    
    DockerRunner -->|"prepareVolumes()"| VolumeBackend["backends.Backend\n(AWS/GCP)"]
    VolumeBackend -->|"GetRealDeviceName()"| BlockDevice["/dev/nvme*\n/dev/sd*"]
    DockerRunner -->|"mountDisk()"| MountPoint["/mnt/disks/dstack-volumes/{name}"]
```

Sources:
- [runner/cmd/shim/main.go:205-230]()
- [runner/internal/shim/api/server.go:85-95]()
- [runner/internal/shim/docker.go:161-208]()
- [runner/internal/shim/task.go:145-216]()
- [src/dstack/_internal/server/services/runner/client.py:60-113]()

## DockerRunner Design

**Class diagram showing DockerRunner structure and dependencies**

```mermaid
classDiagram
    class DockerRunner {
        +client *docker.Client
        +dockerParams DockerParameters
        +dockerInfo dockersystem.Info
        +gpus []host.GpuInfo
        +gpuVendor common.GpuVendor
        +gpuLock *GpuLock
        +tasks TaskStorage
        +Submit(ctx, TaskConfig) error
        +Run(ctx, taskID) error
        +Terminate(ctx, taskID, timeout, reason, message) error
        +Remove(ctx, taskID) error
        +Resources(ctx) Resources
        +TaskList() []*TaskListItem
        +TaskInfo(taskID) TaskInfo
        +restoreStateFromContainers(ctx) error
        -createContainer(ctx, *Task) error
        -startContainer(ctx, *Task) error
        -waitContainer(ctx, *Task) error
        -terminate(ctx, *Task, timeout, reason, message) error
        -remove(ctx, *Task) error
    }
    
    class TaskStorage {
        -tasks map[string]Task
        -mu sync.RWMutex
        +List() []Task
        +Get(id) (Task, bool)
        +Add(task Task) bool
        +Update(task Task) error
        +Delete(id)
    }
    
    class Task {
        +ID string
        +Status TaskStatus
        +TerminationReason string
        +TerminationMessage string
        -config TaskConfig
        -containerName string
        -containerID string
        -cancelPull context.CancelFunc
        -gpuIDs []string
        -ports []PortMapping
        -runnerDir string
        -mu *sync.Mutex
        +Lock(ctx)
        +Release(ctx)
        +IsTransitionAllowed(TaskStatus) bool
        +SetStatusPreparing()
        +SetStatusPulling(cancelPull)
        +SetStatusCreating()
        +SetStatusRunning()
        +SetStatusTerminated(reason, message)
    }
    
    class GpuLock {
        -gpuIndexToID map[int]string
        -lockedGpuIDs map[string]bool
        -mu sync.Mutex
        +Acquire(ctx, count) ([]string, error)
        +Lock(ctx, ids) []string
        +Release(ctx, ids) []string
    }
    
    DockerRunner --> TaskStorage : manages
    DockerRunner --> GpuLock : allocates
    TaskStorage --> Task : stores
```

The `DockerRunner` is initialized via `NewDockerRunner()` which:
1. Creates a Docker client with `WithAPIVersionNegotiation()` [runner/internal/shim/docker.go:162-165]().
2. Detects GPU vendor and available GPUs via `host.GetGpuInfo()` [runner/internal/shim/docker.go:181-186]().
3. Initializes `GpuLock` to track GPU allocation [runner/internal/shim/docker.go:187-190]().
4. Calls `restoreStateFromContainers()` to recover state after shim restarts [runner/internal/shim/docker.go:203-205]().

Sources:
- [runner/internal/shim/docker.go:150-208]()
- [runner/internal/shim/task.go:31-63]()
- [runner/internal/shim/task.go:145-216]()

## Task State Management

### Task State Machine

**Task lifecycle state transitions**

```mermaid
stateDiagram-v2
    [*] --> pending: "Submit(TaskConfig)"
    pending --> preparing: "Run(taskID)\nSetStatusPreparing()"
    preparing --> pulling: "pullImage()\nSetStatusPulling(cancelPull)"
    pulling --> creating: "createContainer()\nSetStatusCreating()"
    creating --> running: "startContainer()\nSetStatusRunning()"
    running --> terminated: "waitContainer() exits\nSetStatusTerminated(reason, msg)"
    
    pending --> terminated: "Terminate()\ntimeout/cancel"
    preparing --> terminated: "Terminate()\ntimeout/cancel"
    pulling --> terminated: "Terminate()\ncancelPull()"
    creating --> terminated: "Terminate()\ntimeout/cancel"
    running --> terminated: "Terminate()\nContainerStop()"
    
    terminated --> [*]: "Remove()\nContainerRemove()"
```

The state machine is enforced by `Task.IsTransitionAllowed()` which validates transitions before `TaskStorage.Update()` commits them [runner/internal/shim/task.go:65-91]().

### State Restoration

On shim restart, `restoreStateFromContainers()` reconstructs `TaskStorage` by:
1. Listing all Docker containers with label `ai.dstack.shim.is-task=true` [runner/internal/shim/docker.go:213-217]().
2. Inspecting containers to determine status (`exited` → `terminated`, else → `running`) [runner/internal/shim/docker.go:229-233]().
3. Reconstructing `Task` objects and locking GPUs for running tasks via `GpuLock.Lock()` [runner/internal/shim/docker.go:212-243]().

Sources:
- [runner/internal/shim/task.go:14-25]()
- [runner/internal/shim/task.go:65-91]()
- [runner/internal/shim/docker.go:212-243]()

## HTTP API

### API Endpoints

The `ShimServer` exposes these HTTP endpoints via `api.NewRouter()` [runner/internal/shim/api/server.go:60-96]():

| Method | Path | Handler | Purpose |
|--------|------|---------|---------|
| GET | `/api/healthcheck` | `HealthcheckHandler` | Version negotiation and health check |
| GET | `/api/instance/health` | `InstanceHealthHandler` | DCGM health incidents (if available) |
| GET | `/api/tasks` | `TaskListHandler` | List all tasks with IDs and statuses |
| GET | `/api/tasks/{id}` | `TaskInfoHandler` | Get detailed info for specific task |
| POST | `/api/tasks` | `TaskSubmitHandler` | Submit and run new task |
| POST | `/api/tasks/{id}/terminate` | `TaskTerminateHandler` | Stop running task |
| POST | `/api/tasks/{id}/remove` | `TaskRemoveHandler` | Remove terminated task |
| GET | `/metrics/tasks/{id}` | `TaskMetricsHandler` | GPU metrics from DCGM Exporter |

Sources:
- [runner/internal/shim/api/server.go:85-95]()
- [runner/internal/shim/api/handlers.go:14-158]()

### Version Negotiation

The server uses `RunnerClient._negotiate()` to determine API compatibility. The version string is defined in [runner/cmd/shim/main.go:33]().

The client compares the shim's version against `_OPTIONAL_CODE_UPLOAD_MIN_VERSION` (0, 20, 17) to determine if code upload is mandatory [src/dstack/_internal/server/services/runner/client.py:61-62]().

Sources:
- [src/dstack/_internal/server/services/runner/client.py:85-97]()
- [runner/cmd/shim/main.go:33]()

## Docker Integration

### Image Pulling and Tracking

The `PullTracker` tracks the progress of Docker image pulls by parsing JSON lines from the Docker Engine API [runner/internal/shim/docker.go:89-96]().

1. **Update**: The `Update()` method parses `PullMessage` records (e.g., "Downloading", "Extracting", "Pull complete") and updates `layerProgress` [runner/internal/shim/docker.go:98-130]().
2. **Progress**: The `Progress()` method aggregates layer data into an `ImagePullProgress` object, including total, downloaded, and extracted bytes [runner/internal/shim/docker.go:132-148]().
3. **Unit Negotiation**: It defaults to "bytes" if the unit field is empty, matching Docker's internal behavior [runner/internal/shim/docker.go:76-80]().

Sources:
- [runner/internal/shim/docker.go:57-148]()
- [runner/internal/shim/docker_test.go:204-260]()

### GPU Passthrough and Capabilities

The shim handles specialized GPU capabilities, specifically for NVIDIA:

- **Nvidia Capabilities**: Default capabilities include `gpu`, `utility`, `compute`, `graphics`, `video`, `display`, and `compat32` [runner/internal/shim/docker_test.go:115-120]().
- **Modeset Recovery**: If a container fails to start due to a missing `/dev/nvidia-modeset` device, the shim can retry without the `display` capability [runner/internal/shim/docker_test.go:128-136]().
- **Device Mapping**: Supports explicit mapping of host device paths to container paths via `GPUDevice` configuration [runner/internal/shim/models.go:80-83]().

Sources:
- [runner/internal/shim/docker_test.go:98-136]()
- [runner/internal/shim/models.go:101-103]()

## Shared Memory (shm) Handling

The shim manages `/dev/shm` behavior for high-performance computing:

- **Default**: By default, `/dev/shm` is mounted with `noexec` [runner/internal/shim/docker_test.go:47-56]().
- **Execution Support**: If a specific `ShmSize` is requested in the `TaskConfig`, the shim ensures the mount allows execution (removes `noexec`), which is critical for some AI frameworks [runner/internal/shim/docker_test.go:72-80]().

Sources:
- [runner/internal/shim/docker_test.go:47-96]()
- [runner/internal/shim/models.go:96]()

---

# Page: Docker Integration

# Docker Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runner/cmd/runner/main.go](runner/cmd/runner/main.go)
- [runner/cmd/shim/main.go](runner/cmd/shim/main.go)
- [runner/go.mod](runner/go.mod)
- [runner/go.sum](runner/go.sum)
- [runner/internal/runner/api/http.go](runner/internal/runner/api/http.go)
- [runner/internal/runner/api/server.go](runner/internal/runner/api/server.go)
- [runner/internal/shim/docker.go](runner/internal/shim/docker.go)
- [runner/internal/shim/docker_test.go](runner/internal/shim/docker_test.go)
- [runner/internal/shim/host/gpu.go](runner/internal/shim/host/gpu.go)
- [runner/internal/shim/host/host.go](runner/internal/shim/host/host.go)
- [runner/internal/shim/host_info.go](runner/internal/shim/host_info.go)
- [runner/internal/shim/models.go](runner/internal/shim/models.go)
- [runner/internal/shim/resources.go](runner/internal/shim/resources.go)
- [runner/internal/shim/resources_test.go](runner/internal/shim/resources_test.go)
- [src/dstack/_internal/server/schemas/runner.py](src/dstack/_internal/server/schemas/runner.py)
- [src/dstack/_internal/server/services/runner/client.py](src/dstack/_internal/server/services/runner/client.py)
- [src/dstack/_internal/utils/gpu.py](src/dstack/_internal/utils/gpu.py)
- [src/tests/_internal/utils/test_gpu.py](src/tests/_internal/utils/test_gpu.py)

</details>



This page documents how Docker is integrated within the dstack system, focusing on how the runner and shim components interact with Docker to manage containerized workloads, resource allocation, and hardware acceleration.

## Docker Integration Overview

dstack leverages Docker containers to provide isolated, reproducible environments for running AI workloads. The integration is primarily handled by two components:

1.  **dstack-shim**: A Go-based daemon that manages the Docker container lifecycle, volume mounting, and GPU device mapping via the Docker Engine API.
2.  **dstack-runner**: A Go-based component that handles job execution, repository synchronization, and log streaming inside or alongside the container.

### System Interaction Diagram

The following diagram illustrates the relationship between code entities across the server, shim, and Docker.

```mermaid
graph TD
    subgraph "dstack Server"
        RunnerClient["RunnerClient (Python)"]
    end

    subgraph "Instance (Host)"
        Shim["dstack-shim (Go)"]
        DockerRunner["DockerRunner (Go)"]
        GpuLock["GpuLock (Go)"]
        DCGM["DCGM Exporter"]
        DockerAPI["Docker Engine API"]
    end

    subgraph "Docker Containers"
        UserContainer["User Task Container"]
    end

    RunnerClient -->|"TaskSubmitRequest"| Shim
    Shim -->|"NewDockerRunner"| DockerRunner
    DockerRunner -->|"ContainerCreate"| DockerAPI
    DockerRunner -->|"Lock/Unlock"| GpuLock
    DockerAPI -->|"Spawn"| UserContainer
    DCGM -->|"Monitor"| UserContainer
```

Sources: [runner/internal/shim/docker.go:150-159](), [src/dstack/_internal/server/services/runner/client.py:60-74](), [runner/cmd/shim/main.go:205-215]()

## Docker Task Lifecycle

The Docker integration follows a state-driven lifecycle managed by the `DockerRunner`.

```mermaid
stateDiagram-v2
    [*] --> Pending: "Submit()"
    Pending --> Pulling: "Run() -> client.ImagePull"
    Pulling --> Creating: "Image pulled"
    Creating --> Running: "client.ContainerStart"
    Running --> Terminated: "client.ContainerWait / Stop"
    Terminated --> [*]: "Remove()"
```

Sources: [runner/internal/shim/docker.go:231-447](), [src/dstack/_internal/server/schemas/runner.py:192-199]()

### Image Pull Tracking
The `PullTracker` monitors Docker's JSON-line stream during `ImagePull` operations to provide granular progress updates (downloaded vs. extracted bytes) to the server.

Sources: [runner/internal/shim/docker.go:89-148]()

## Hardware Acceleration and GPU Mapping

dstack supports NVIDIA, AMD, Tenstorrent, and Intel (Habana) GPUs through specialized device mapping in the `DockerRunner`.

### NVIDIA Integration
For NVIDIA GPUs, dstack uses the `nvidia-container-toolkit`. The shim detects available GPUs using `host.GetGpuInfo` and configures `DeviceRequests` in the Docker `HostConfig`.

- **Capabilities**: Includes `gpu`, `compute`, `utility`, `graphics`, `video`, and `display`.
- **Display Fallback**: If `nvidia-modeset` is missing, the shim retries container creation without the `display` capability to ensure compatibility with various driver installations.

Sources: [runner/internal/shim/docker.go:181-191](), [runner/internal/shim/docker_test.go:98-114](), [runner/internal/shim/docker.go:50-55]()

### Vendor Support Matrix

| Vendor | Code Entity / Constant | Mapping Mechanism |
| :--- | :--- | :--- |
| **NVIDIA** | `gpu.GpuVendorNvidia` | `DeviceRequests` with UUIDs |
| **AMD** | `gpu.GpuVendorAmd` | Bind-mounting `/dev/dri/renderD*` |
| **Intel** | `gpu.GpuVendorIntel` | `HABANA_VISIBLE_DEVICES` env var |
| **Tenstorrent** | `gpu.GpuVendorTenstorrent` | Bind-mounting `/dev/tenstorrent/*` |

Sources: [runner/internal/shim/docker.go:180-186](), [runner/internal/shim/docker_test.go:128-136](), [src/dstack/_internal/utils/gpu.py:4-49]()

## Resource Limits and Networking

The shim translates `TaskSubmitRequest` parameters into Docker-native resource constraints.

- **CPU/Memory**: Configures `Resources.NanoCPUs` and `Resources.Memory` in `container.HostConfig`.
- **Shared Memory**: If `ShmSize` is specified, it sets `HostConfig.ShmSize`. By default, `/dev/shm` is mounted with `noexec` unless a custom size is provided.
- **Networking**: Supports `host` and `bridge` modes via `NetworkMode`.

Sources: [runner/internal/shim/models.go:85-107](), [runner/internal/shim/docker_test.go:47-70](), [runner/internal/shim/docker_test.go:72-96]()

## DCGM and Monitoring

For NVIDIA hardware, dstack integrates with the Data Center GPU Manager (DCGM).

1.  **DCGM Exporter**: A background component started by the shim (`dstack-shim --dcgm-exporter-http-port`) that collects metrics at a configurable interval (default 5000ms).
2.  **Metrics Collection**: The `RunnerClient` on the server fetches these metrics via `/api/metrics`, returning GPU memory usage and utilization percentages.

Sources: [runner/cmd/shim/main.go:139-152](), [src/dstack/_internal/server/schemas/runner.py:166-177](), [src/dstack/_internal/server/services/runner/client.py:108-113]()

## Container SSH Integration

To support `dstack shell` and IDE integrations (like VS Code), the shim can inject an SSH server into the container.

- **Injection**: The shim generates a set of shell commands (`getSSHShellCommands`) to install `openssh-server`, configure authorized keys, and start `sshd` on a custom port.
- **Security**: SSH keys provided in `TaskSubmitRequest` (`ContainerSshKeys`) are written to the container's `.ssh/authorized_keys`.

Sources: [runner/internal/shim/docker_test.go:19-45](), [runner/internal/shim/models.go:104-106](), [runner/cmd/runner/main.go:201-210]()

## Implementation Details: DockerRunner

The `DockerRunner` struct coordinates the Docker client and internal task storage.

```mermaid
classDiagram
    class DockerRunner {
        -client *docker.Client
        -gpuLock *GpuLock
        -tasks TaskStorage
        +NewDockerRunner(ctx, params)
        +Submit(ctx, config)
        +Run(ctx, taskID)
        +Terminate(ctx, taskID, req)
        +restoreStateFromContainers(ctx)
    }
    class TaskStorage {
        -tasks map[string]*TaskInfo
        +Get(id)
        +Add(info)
    }
    DockerRunner --> TaskStorage : manages
```

### State Recovery
On restart, the shim calls `restoreStateFromContainers`. It inspects all running containers with the label `ai.dstack.shim.is-task=true` to rebuild its internal `TaskStorage` and `GpuLock` state, ensuring continuity across shim updates or crashes.

Sources: [runner/internal/shim/docker.go:150-159](), [runner/internal/shim/docker.go:212-228](), [runner/internal/shim/docker.go:43-48]()

---

# Page: Runner-Shim Communication

# Runner-Shim Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-artifacts.yml](.github/workflows/build-artifacts.yml)
- [.github/workflows/vm-images.yml](.github/workflows/vm-images.yml)
- [runner/cmd/runner/main.go](runner/cmd/runner/main.go)
- [runner/cmd/shim/main.go](runner/cmd/shim/main.go)
- [runner/docs/shim.openapi.yaml](runner/docs/shim.openapi.yaml)
- [runner/go.mod](runner/go.mod)
- [runner/go.sum](runner/go.sum)
- [runner/internal/runner/api/http.go](runner/internal/runner/api/http.go)
- [runner/internal/runner/api/server.go](runner/internal/runner/api/server.go)
- [runner/internal/shim/api/api_test.go](runner/internal/shim/api/api_test.go)
- [runner/internal/shim/api/handlers.go](runner/internal/shim/api/handlers.go)
- [runner/internal/shim/api/handlers_test.go](runner/internal/shim/api/handlers_test.go)
- [runner/internal/shim/api/schemas.go](runner/internal/shim/api/schemas.go)
- [runner/internal/shim/api/server.go](runner/internal/shim/api/server.go)
- [runner/internal/shim/docker.go](runner/internal/shim/docker.go)
- [runner/internal/shim/docker_test.go](runner/internal/shim/docker_test.go)
- [runner/internal/shim/models.go](runner/internal/shim/models.go)
- [runner/internal/shim/task.go](runner/internal/shim/task.go)
- [src/dstack/_internal/server/schemas/runner.py](src/dstack/_internal/server/schemas/runner.py)
- [src/dstack/_internal/server/services/backends/provisioning.py](src/dstack/_internal/server/services/backends/provisioning.py)
- [src/dstack/_internal/server/services/runner/client.py](src/dstack/_internal/server/services/runner/client.py)
- [src/tests/_internal/server/services/backends/test_provisioning.py](src/tests/_internal/server/services/backends/test_provisioning.py)

</details>



This document describes the HTTP-based communication protocols between the dstack server and its execution components: the shim and the runner. It covers API protocols, task submission, termination, metrics collection, and health checks.

**Scope**: This page focuses on the HTTP APIs and communication patterns. For details on the internal job execution logic within the runner, see [Job Execution](). For the shim's Docker container management, see [Docker Integration](). For the server's overall job processing pipeline, see [Job Processing Pipeline]().

---

## Architecture Overview

The dstack execution layer uses a two-tier communication model where the Python server interacts with Go-based binaries on the target instance.

### Bridge: Natural Language to Code Entity Space

The following diagram maps high-level components to their specific Go and Python implementations.

```mermaid
graph TB
    subgraph "dstack Server (Python)"
        ShimClient["ShimClient<br/>(src/dstack/_internal/server/services/runner/client.py)"]
        RunnerClient["RunnerClient<br/>(src/dstack/_internal/server/services/runner/client.py)"]
    end
    
    subgraph "Host Machine (Go)"
        Shim["dstack-shim binary<br/>(runner/cmd/shim/main.go)"]
        ShimAPI["api.Server<br/>(runner/internal/shim/api/server.go)"]
        Docker["Docker Daemon"]
        
        Shim --> ShimAPI
        Shim --> Docker
    end
    
    subgraph "Docker Container (Go)"
        Runner["dstack-runner binary<br/>(runner/cmd/runner/main.go)"]
        RunnerAPI["api.Server<br/>(runner/internal/runner/api/server.go)"]
        RunExecutor["executor.RunExecutor<br/>(runner/internal/runner/executor/executor.go)"]
        
        Runner --> RunnerAPI
        Runner --> RunExecutor
    end
    
    ShimClient -->|"HTTP :10998"| ShimAPI
    RunnerClient -->|"HTTP :10999"| RunnerAPI
```

**Sources**: [src/dstack/_internal/server/services/runner/client.py:60-74](), [runner/cmd/shim/main.go:82-88](), [runner/cmd/runner/main.go:78-82](), [runner/internal/shim/api/server.go:26-34](), [runner/internal/runner/api/server.go:16-33]()

---

## Communication Layers

### Layer 1: Server-Shim Communication
The server communicates with the shim to manage task lifecycle at the container level. This includes provisioning the container environment and managing hardware resources like GPUs.

- **Submit tasks**: Request container creation via `TaskSubmitRequest`.
- **Monitor tasks**: Query status through `TaskInfoResponse`.
- **Terminate tasks**: Stop containers via `TaskTerminateRequest`.
- **Health checks**: Passive hardware monitoring (DCGM).

**Client**: `ShimClient` at [src/dstack/_internal/server/services/runner/client.py:184-210]()  
**Server**: `api.Server` at [runner/internal/shim/api/server.go:26-34]()

### Layer 2: Server-Runner Communication
The server communicates with the runner (inside the container) to manage job execution logic.

- **Submit jobs**: Provide `SubmitBody` containing `JobSpec` and `RunSpec`.
- **Pull state**: Retrieve `PullResponse` containing `JobStateEvent` and `LogEvent`.
- **Upload code**: Transfer repository archives via `upload_archive` or `upload_code`.

**Client**: `RunnerClient` at [src/dstack/_internal/server/services/runner/client.py:60-74]()  
**Server**: `api.Server` at [runner/internal/runner/api/server.go:16-33]()

**Sources**: [src/dstack/_internal/server/services/runner/client.py:108-164](), [runner/internal/runner/api/server.go:63-71]()

---

## API Protocols and Endpoints

### Shim API Endpoints (Port 10998)

The shim provides RESTful endpoints for container orchestration.

| Method | Endpoint | Description | Handler |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/healthcheck` | Returns shim version and service name. | [runner/internal/shim/api/handlers.go:14-22]() |
| `POST` | `/api/tasks` | Submits and starts a new container task. | [runner/internal/shim/api/handlers.go:52-92]() |
| `GET` | `/api/tasks/{id}` | Retrieves status, ports, and GPU allocation. | [runner/internal/shim/api/handlers.go:43-49]() |
| `POST` | `/api/tasks/{id}/terminate` | Stops the task container. | [runner/internal/shim/api/handlers.go:94-120]() |
| `GET` | `/api/instance/health` | Hardware health (e.g., DCGM incidents). | [runner/internal/shim/api/handlers.go:24-36]() |

**Sources**: [runner/internal/shim/api/server.go:56-65](), [runner/internal/shim/api/handlers.go:1-139]()

### Runner API Endpoints (Port 10999)

The runner handles job-specific lifecycle within the container.

| Method | Endpoint | Description | Handler |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/submit` | Accepts `SubmitBody` with job/run specs. | [runner/internal/runner/api/http.go:43-64]() |
| `POST` | `/api/upload_code` | Receives repository blob for execution. | [runner/internal/runner/api/http.go:131-148]() |
| `POST` | `/api/run` | Transitions runner to `ServeLogs` and starts job. | [runner/internal/runner/api/http.go:150-176]() |
| `GET` | `/api/pull` | Returns logs and state events since `timestamp`. | [runner/internal/runner/api/http.go:178-194]() |
| `GET` | `/api/metrics` | Returns CPU, memory, and GPU usage metrics. | [runner/internal/runner/api/http.go:30-39]() |

**Sources**: [runner/internal/runner/api/server.go:63-71](), [runner/internal/runner/api/http.go:1-205]()

---

## Data Flow and Submission

### Job Submission Flow
The submission process follows a strict sequence to ensure the environment is ready before execution starts.

```mermaid
sequenceDiagram
    participant Server as dstack Server
    participant Shim as dstack-shim
    participant Runner as dstack-runner
    
    Note over Server, Shim: Phase 1: Provisioning
    Server->>Shim: POST /api/tasks (TaskSubmitRequest)
    Shim->>Shim: DockerRunner.Submit()
    Shim->>Shim: DockerRunner.Run()
    Shim-->>Server: 200 OK (TaskInfo: running)
    
    Note over Server, Runner: Phase 2: Job Submission
    Server->>Runner: POST /api/submit (SubmitBody)
    Runner->>Runner: executor.SetJob()
    Runner-->>Server: 200 OK
    
    Server->>Runner: POST /api/upload_code (Binary Blob)
    Runner->>Runner: executor.WriteRepoBlob()
    Runner-->>Server: 200 OK
    
    Server->>Runner: POST /api/run
    Runner->>Runner: executor.Run() starts job process
    Runner-->>Server: JobInfoResponse
```

**Sources**: [src/dstack/_internal/server/services/runner/client.py:115-185](), [runner/internal/runner/api/http.go:150-176](), [runner/internal/shim/docker.go:254-282]()

---

## Metrics Collection and Health Checks

### Metrics Collection
The `RunnerClient` retrieves system and GPU metrics from the runner, which are collected by a background `MetricsCollector`.

- **CPU/Memory**: Collected via `procfs` and `gopsutil`.
- **GPU Metrics**: Collected via DCGM (NVIDIA) or vendor-specific tools.
- **Endpoint**: `GET /api/metrics` returns `MetricsResponse` containing `GPUMetrics`.

**Sources**: [src/dstack/_internal/server/services/runner/client.py:108-113](), [src/dstack/_internal/server/schemas/runner.py:166-177](), [runner/internal/runner/api/http.go:30-39]()

### Health Checks
The shim performs hardware-level health checks using the `dcgm` package to detect GPU incidents.

- **DCGM Health**: The shim monitors for incidents like thermal issues or memory errors.
- **Endpoint**: `GET /api/instance/health` returns `InstanceHealthResponse`.

**Sources**: [runner/internal/shim/api/handlers.go:24-36](), [src/dstack/_internal/server/schemas/runner.py:130-132]()

---

## Implementation Details

### Shim Task Storage and Recovery
The shim maintains an in-memory `TaskStorage` but can recover its state if restarted by inspecting existing Docker containers.

- **State Recovery**: `DockerRunner.restoreStateFromContainers` looks for containers with the label `ai.dstack.shim.is-task=true`.
- **GPU Locking**: The `GpuLock` ensures that GPU resources are not over-allocated across multiple tasks.

**Sources**: [runner/internal/shim/docker.go:43-48](), [runner/internal/shim/docker.go:212-230](), [runner/internal/shim/docker.go:187-190]()

### Python-to-Go Bridge
The Python server uses `requests` and `requests_unixsocket` to communicate with the Go binaries.

- **Session Management**: `_make_session_and_base_url` handles both TCP (cloud instances) and Unix Domain Sockets (local execution).
- **Timeout Management**: `REQUEST_TIMEOUT` is set to 9 seconds, while `UPLOAD_CODE_REQUEST_TIMEOUT` is 60 seconds to accommodate large transfers.

**Sources**: [src/dstack/_internal/server/services/runner/client.py:51-52](), [src/dstack/_internal/server/services/runner/client.py:74-83]()

### Image Pull Tracking
The shim tracks Docker image pulling progress using a `PullTracker` to provide feedback to the server.

- **Progress Tracking**: Parses JSON stream from Docker daemon into `ImagePullProgress`.
- **Fields**: `downloaded_bytes`, `extracted_bytes`, and `total_bytes`.

**Sources**: [runner/internal/shim/docker.go:89-96](), [runner/internal/shim/models.go:114-119](), [runner/internal/shim/docker.go:132-148]()

---

# Page: Client

# Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dstack/_internal/cli/commands/__init__.py](src/dstack/_internal/cli/commands/__init__.py)
- [src/dstack/_internal/cli/commands/attach.py](src/dstack/_internal/cli/commands/attach.py)
- [src/dstack/_internal/cli/commands/completion.py](src/dstack/_internal/cli/commands/completion.py)
- [src/dstack/_internal/cli/commands/delete.py](src/dstack/_internal/cli/commands/delete.py)
- [src/dstack/_internal/cli/commands/logs.py](src/dstack/_internal/cli/commands/logs.py)
- [src/dstack/_internal/cli/commands/server.py](src/dstack/_internal/cli/commands/server.py)
- [src/dstack/_internal/cli/commands/stop.py](src/dstack/_internal/cli/commands/stop.py)
- [src/dstack/_internal/cli/main.py](src/dstack/_internal/cli/main.py)
- [src/dstack/_internal/core/services/configs/__init__.py](src/dstack/_internal/core/services/configs/__init__.py)
- [src/dstack/api/__init__.py](src/dstack/api/__init__.py)

</details>



The Client component of `dstack` represents the primary interface for users to interact with the system. It encompasses the Command-Line Interface (CLI), the Python SDK, and the underlying configuration management system. The Client translates user intent—defined in YAML or Python—into server-side orchestration plans to manage computational resources across cloud and on-premise backends.

## Client Architecture

The dstack Client is built on a layered architecture that separates command-line parsing, high-level user abstractions (SDK), and low-level server communication.

### Code-to-System Mapping
The following diagram maps user-facing concepts to the specific code entities that implement them.

```mermaid
graph TD
    subgraph "User Interface Layer"
        CLI["dstack CLI\n(main.py)"]
        SDK["Python SDK\n(dstack.api)"]
    end

    subgraph "Command Implementation"
        BaseCmd["BaseCommand\n(_internal/cli/commands/__init__.py)"]
        ApplyCmd["ApplyCommand\n(_internal/cli/commands/apply.py)"]
        ServerCmd["ServerCommand\n(_internal/cli/commands/server.py)"]
    end

    subgraph "Programmatic Interface"
        PublicClient["Client\n(api/_public/__init__.py)"]
        RunColl["RunCollection\n(api/_public/runs.py)"]
    end

    subgraph "Server API Wrapper"
        SrvClient["APIClient\n(api/server/__init__.py)"]
        RunsAPI["RunsAPIClient\n(api/server/_runs.py)"]
    end

    CLI --> BaseCmd
    BaseCmd --> ApplyCmd
    BaseCmd --> ServerCmd
    SDK --> PublicClient
    PublicClient --> RunColl
    ApplyCmd --> RunColl
    RunColl --> RunsAPI
    RunsAPI --> SrvClient
    SrvClient -->|"REST API"| Server["dstack Server"]
```

**Sources:** [src/dstack/_internal/cli/main.py:39-90](), [src/dstack/_internal/cli/commands/__init__.py:15-81](), [src/dstack/api/__init__.py:24-26](), [src/dstack/_internal/cli/commands/server.py:17-106]()

## CLI and Commands

The CLI is the entry point for most users. It is implemented using `argparse` and a custom command registration system. Each command (e.g., `apply`, `run`, `stop`) inherits from `BaseCommand` or `APIBaseCommand` [src/dstack/_internal/cli/commands/__init__.py:15-81]().

*   **Registration**: Commands register themselves with the main parser in `main.py` [src/dstack/_internal/cli/main.py:68-89]().
*   **Context**: `APIBaseCommand` automatically initializes a `Client` instance from the local configuration based on the `--project` flag or environment variables [src/dstack/_internal/cli/commands/__init__.py:70-81]().
*   **Execution**: Commands like `dstack attach` handle complex interactions like SSH tunneling and log streaming [src/dstack/_internal/cli/commands/attach.py:78-144]().

For details, see [CLI Commands](#5.1).

## Configuration and Project Management

The client manages local state and project configurations via the `ConfigManager`. This handles the `~/.dstack/config.yml` file, which stores project URLs, access tokens, and default settings [src/dstack/_internal/core/services/configs/__init__.py:18-86]().

*   **Global Config**: Manages the list of projects and the currently active one [src/dstack/_internal/core/services/configs/__init__.py:44-50]().
*   **YAML Processing**: Configurations (like `dstack.yml`) are parsed, validated against Pydantic models, and interpolated before being sent to the server.

For details, see [Configuration System](#5.2) and [Repository Management](#5.3).

## Python API Client (SDK)

The Python SDK provides programmatic access to `dstack`. It consists of a high-level public API (`dstack.api`) and a low-level server wrapper (`dstack.api.server`).

| Component | Responsibility | Code Reference |
| :--- | :--- | :--- |
| `Client` | Main entry point for the SDK | [src/dstack/api/__init__.py:24]() |
| `RunCollection` | High-level methods for managing runs, tasks, and services | [src/dstack/api/_public/runs.py:51-371]() |
| `RunsAPIClient` | Low-level REST calls for run operations | [src/dstack/api/server/_runs.py:26-86]() |

For details, see [Python API Client](#5.4).

## The Plan-Apply Workflow

The client implements a "Plan-Apply" pattern for resource management. This ensures users can preview changes (such as instance costs and types) before they are provisioned.

```mermaid
sequenceDiagram
    participant User
    participant CLI as Client (CLI/SDK)
    participant Server as dstack Server

    User->>CLI: dstack apply -f task.yml
    CLI->>Server: get_run_plan(RunSpec)
    Server-->>CLI: RunPlan (Offers, Diff)
    CLI->>User: Display Plan & Request Confirmation
    User->>CLI: Confirm (Yes)
    CLI->>Server: apply_plan(RunPlan)
    Server-->>CLI: Run (Provisioning Started)
    CLI->>User: Stream Logs / Attach
```

**Sources:** [src/dstack/_internal/cli/commands/apply.py](), [src/dstack/_internal/cli/commands/attach.py:85-95]()

For details, see [Plan-Apply Pattern](#5.5).

## Core User Operations

| Command | Functionality | Key Logic |
| :--- | :--- | :--- |
| `attach` | Forwards ports and connects to a running job via SSH | [src/dstack/_internal/cli/commands/attach.py:102-123]() |
| `logs` | Streams logs from a specific replica and job | [src/dstack/_internal/cli/commands/logs.py:51-60]() |
| `stop` | Gracefully stops or aborts a run | [src/dstack/_internal/cli/commands/stop.py:21-26]() |
| `server` | Starts the dstack server as a local process | [src/dstack/_internal/cli/commands/server.py:98-106]() |

**Sources:** [src/dstack/_internal/cli/main.py:68-89](), [src/dstack/_internal/cli/commands/attach.py:25-76](), [src/dstack/_internal/cli/commands/logs.py:13-42]()

---

# Page: CLI Commands

# CLI Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dstack/_internal/cli/commands/__init__.py](src/dstack/_internal/cli/commands/__init__.py)
- [src/dstack/_internal/cli/commands/attach.py](src/dstack/_internal/cli/commands/attach.py)
- [src/dstack/_internal/cli/commands/completion.py](src/dstack/_internal/cli/commands/completion.py)
- [src/dstack/_internal/cli/commands/delete.py](src/dstack/_internal/cli/commands/delete.py)
- [src/dstack/_internal/cli/commands/fleet.py](src/dstack/_internal/cli/commands/fleet.py)
- [src/dstack/_internal/cli/commands/gateway.py](src/dstack/_internal/cli/commands/gateway.py)
- [src/dstack/_internal/cli/commands/logs.py](src/dstack/_internal/cli/commands/logs.py)
- [src/dstack/_internal/cli/commands/server.py](src/dstack/_internal/cli/commands/server.py)
- [src/dstack/_internal/cli/commands/stop.py](src/dstack/_internal/cli/commands/stop.py)
- [src/dstack/_internal/cli/commands/volume.py](src/dstack/_internal/cli/commands/volume.py)
- [src/dstack/_internal/cli/main.py](src/dstack/_internal/cli/main.py)
- [src/dstack/_internal/cli/utils/fleet.py](src/dstack/_internal/cli/utils/fleet.py)
- [src/dstack/_internal/core/models/common.py](src/dstack/_internal/core/models/common.py)
- [src/dstack/_internal/core/services/configs/__init__.py](src/dstack/_internal/core/services/configs/__init__.py)
- [src/dstack/_internal/server/routers/gateways.py](src/dstack/_internal/server/routers/gateways.py)
- [src/dstack/_internal/server/schemas/gateways.py](src/dstack/_internal/server/schemas/gateways.py)
- [src/dstack/api/server/_gateways.py](src/dstack/api/server/_gateways.py)
- [src/tests/_internal/cli/utils/test_fleet.py](src/tests/_internal/cli/utils/test_fleet.py)
- [src/tests/_internal/core/models/test_common.py](src/tests/_internal/core/models/test_common.py)

</details>



## Overview

The `dstack` CLI provides a comprehensive set of commands for managing GPU infrastructure, orchestrating workloads, and deploying services. The CLI is implemented in Python and follows a modular architecture where a central entry point registers command classes that interact with the server via an API client.

This page covers the architecture and implementation of CLI commands. For specific command usage, see the [CLI Reference](../reference/cli/dstack/server.md).

## Command Architecture

### Command Registration and Entry Point

The CLI entry point is defined in `main()`, which uses `argparse` to manage subcommands. It configures global styles using `RichHelpFormatter` and registers each command class [src/dstack/_internal/cli/main.py:39-90]().

```mermaid
graph TD
    Main["main() Entry Point"]
    Parser["argparse.ArgumentParser"]
    Subparsers["subparsers (COMMAND)"]
    
    Main --> Parser
    Parser --> Subparsers
    Subparsers --> Apply["ApplyCommand.register()"]
    Subparsers --> Run["RunCommand.register()"]
    Subparsers --> Fleet["FleetCommand.register()"]
    Subparsers --> Gateway["GatewayCommand.register()"]
    Subparsers --> Server["ServerCommand.register()"]
    
    Main --> ParseArgs["parse_known_args()"]
    ParseArgs --> Execute["args.func(args)"]
```
**Sources:** [src/dstack/_internal/cli/main.py:39-107]()

### Command Class Hierarchy

Commands inherit from a base hierarchy that separates simple utility commands from those requiring server communication.

*   **`BaseCommand`**: The abstract base class for all commands. It defines the registration interface (`_register`) and the execution hook (`_command`) [src/dstack/_internal/cli/commands/__init__.py:15-65]().
*   **`APIBaseCommand`**: Inherits from `BaseCommand`. It automatically adds a `--project` argument and instantiates a `Client` object to communicate with the `dstack` server [src/dstack/_internal/cli/commands/__init__.py:67-81]().

**Sources:** [src/dstack/_internal/cli/commands/__init__.py:15-81]()

## Core Commands Implementation

### Server Management

**`dstack server`** - Starts the dstack server locally.
The `ServerCommand` checks for `uvicorn` dependencies and translates CLI arguments (host, port, token) into environment variables before launching the FastAPI application [src/dstack/_internal/cli/commands/server.py:65-106]().

| Argument | Env Var Mapping | Default |
| :--- | :--- | :--- |
| `--host` | `DSTACK_SERVER_HOST` | `127.0.0.1` |
| `--port` | `DSTACK_SERVER_PORT` | `3000` |
| `--token` | `DSTACK_SERVER_ADMIN_TOKEN` | None |
| `--debug` | `DSTACK_SERVER_LOG_LEVEL` | `DEBUG` |

**Sources:** [src/dstack/_internal/cli/commands/server.py:17-106]()

### Fleet Management

**`dstack fleet`** - Manages fleets of instances.
Implemented in `FleetCommand`, it supports `list`, `get`, and `delete` actions [src/dstack/_internal/cli/commands/fleet.py:21-180](). 

The CLI uses a specialized utility `print_fleets_table` to render complex fleet information, including nested instance rows for cloud or SSH-based nodes [src/dstack/_internal/cli/utils/fleet.py:18-137]().

```mermaid
sequenceDiagram
    participant CLI as FleetCommand
    participant API as FleetsAPIClient
    participant Util as Fleet Utils
    
    CLI->>API: list(project, include_imported=True)
    API-->>CLI: List[Fleet]
    CLI->>Util: get_fleets_table(fleets)
    Note over Util: Formats Nodes, GPU, Backend, Price
    Util-->>CLI: rich.table.Table
    CLI->>CLI: console.print(table)
```
**Sources:** [src/dstack/_internal/cli/commands/fleet.py:98-115](), [src/dstack/_internal/cli/utils/fleet.py:23-137]()

### Gateway Management

**`dstack gateway`** - Configures ingress gateways.
`GatewayCommand` allows users to list, update, and delete gateways. It utilizes the `gateways` service in the API client [src/dstack/_internal/cli/commands/gateway.py:29-198]().

**Key implementation details:**
*   **Watch Mode**: Uses `rich.live.Live` to refresh the gateway table in real-time [src/dstack/_internal/cli/commands/gateway.py:137-150]().
*   **Plan-Apply Compatibility**: While `gateway` has its own command, most updates are now routed through the `apply` workflow using `gateways.apply_plan` on the server [src/dstack/api/server/_gateways.py:46-59](), [src/dstack/_internal/server/routers/gateways.py:97-117]().

**Sources:** [src/dstack/_internal/cli/commands/gateway.py:109-150](), [src/dstack/_internal/server/routers/gateways.py:36-117]()

### Run and Log Operations

**`dstack attach`** - Connects to a running job.
`AttachCommand` manages the lifecycle of attaching to a run. If a run is still provisioning, it shows a live progress table until the run is ready [src/dstack/_internal/cli/commands/attach.py:85-94](). It establishes an SSH tunnel and optionally streams logs [src/dstack/_internal/cli/commands/attach.py:102-134]().

**`dstack logs`** - Retrieves logs.
`LogsCommand` fetches logs from the API. It supports specifying a `replica` and `job` number for multi-node runs and filtering by time using `--since` [src/dstack/_internal/cli/commands/logs.py:13-63]().

**Sources:** [src/dstack/_internal/cli/commands/attach.py:78-144](), [src/dstack/_internal/cli/commands/logs.py:44-62]()

## Configuration Management

The CLI relies on `ConfigManager` to handle local state in `~/.dstack/config.yml`. This includes managing project configurations (URLs and tokens) and SSH directory paths [src/dstack/_internal/core/services/configs/__init__.py:18-86]().

### Configuration Data Flow

```mermaid
graph LR
    User["User"]
    CLI["CLI Command"]
    CM["ConfigManager"]
    File["~/.dstack/config.yml"]
    API["API Client"]

    User -->|"dstack login/project"| CLI
    CLI --> CM
    CM -->|"save()"| File
    CM -->|"load()"| File
    CM -->|"get_project_config()"| CLI
    CLI -->|"Client.from_config()"| API
```
**Sources:** [src/dstack/_internal/core/services/configs/__init__.py:21-50](), [src/dstack/_internal/cli/commands/__init__.py:78-80]()

## Argument Parsing and Output Formatting

### Custom Argument Types
The CLI uses specialized parsers for domain-specific arguments:
*   **`EntityReference.parse`**: Parses names in the format `[project]/name` [src/dstack/_internal/core/models/common.py:160-173]().
*   **`Duration.parse`**: Handles strings like `10s`, `5m`, `1d` and converts them to seconds [src/dstack/_internal/core/models/common.py:98-120]().

### Output Utilities
*   **Rich Integration**: Commands use `rich.console` for colored output and `rich.table` for structured data [src/dstack/_internal/cli/utils/common.py:29-30]().
*   **JSON Output**: Many commands support a `--json` flag, implemented using `pydantic_orjson_dumps_with_indent` for consistent serialization [src/dstack/_internal/cli/commands/fleet.py:179](), [src/dstack/_internal/cli/commands/gateway.py:130]().

**Sources:** [src/dstack/_internal/core/models/common.py:89-173](), [src/dstack/_internal/cli/commands/fleet.py:156-180]()

## Summary of Commands

| Command | Implementation Class | Purpose |
| :--- | :--- | :--- |
| `apply` | `ApplyCommand` | Create or update resources (runs, fleets, etc.) |
| `attach` | `AttachCommand` | Attach to a run and forward ports |
| `fleet` | `FleetCommand` | List and manage compute fleets |
| `gateway` | `GatewayCommand` | Manage service ingress and domains |
| `logs` | `LogsCommand` | Stream or fetch run logs |
| `server` | `ServerCommand` | Start the dstack controller |
| `stop` | `StopCommand` | Stop running jobs |
| `delete` | `DeleteCommand` | Remove resources |

**Sources:** [src/dstack/_internal/cli/main.py:68-90]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/dstack/SKILL.md](skills/dstack/SKILL.md)
- [src/dstack/_internal/cli/commands/apply.py](src/dstack/_internal/cli/commands/apply.py)
- [src/dstack/_internal/cli/services/configurators/base.py](src/dstack/_internal/cli/services/configurators/base.py)
- [src/dstack/_internal/cli/services/configurators/fleet.py](src/dstack/_internal/cli/services/configurators/fleet.py)
- [src/dstack/_internal/cli/services/configurators/gateway.py](src/dstack/_internal/cli/services/configurators/gateway.py)
- [src/dstack/_internal/cli/services/configurators/run.py](src/dstack/_internal/cli/services/configurators/run.py)
- [src/dstack/_internal/cli/services/configurators/volume.py](src/dstack/_internal/cli/services/configurators/volume.py)
- [src/dstack/_internal/cli/services/profile.py](src/dstack/_internal/cli/services/profile.py)
- [src/dstack/_internal/cli/utils/run.py](src/dstack/_internal/cli/utils/run.py)
- [src/dstack/_internal/cli/utils/volume.py](src/dstack/_internal/cli/utils/volume.py)
- [src/dstack/_internal/core/compatibility/runs.py](src/dstack/_internal/core/compatibility/runs.py)
- [src/dstack/_internal/core/models/configurations.py](src/dstack/_internal/core/models/configurations.py)
- [src/dstack/_internal/core/models/runs.py](src/dstack/_internal/core/models/runs.py)
- [src/dstack/_internal/server/services/jobs/configurators/base.py](src/dstack/_internal/server/services/jobs/configurators/base.py)
- [src/dstack/_internal/server/services/jobs/configurators/dev.py](src/dstack/_internal/server/services/jobs/configurators/dev.py)
- [src/dstack/_internal/server/services/jobs/configurators/service.py](src/dstack/_internal/server/services/jobs/configurators/service.py)
- [src/dstack/_internal/server/services/jobs/configurators/task.py](src/dstack/_internal/server/services/jobs/configurators/task.py)
- [src/dstack/api/_public/runs.py](src/dstack/api/_public/runs.py)
- [src/tests/_internal/cli/services/configurators/test_run.py](src/tests/_internal/cli/services/configurators/test_run.py)
- [src/tests/_internal/core/models/test_configurations.py](src/tests/_internal/core/models/test_configurations.py)
- [src/tests/_internal/server/routers/test_runs.py](src/tests/_internal/server/routers/test_runs.py)
- [src/tests/_internal/server/services/jobs/configurators/test_service.py](src/tests/_internal/server/services/jobs/configurators/test_service.py)
- [src/tests/_internal/server/services/jobs/configurators/test_task.py](src/tests/_internal/server/services/jobs/configurators/test_task.py)

</details>



## Purpose and Scope

The Configuration System is responsible for parsing, validating, and processing user-defined YAML configuration files that describe **dstack** resources (runs, fleets, gateways, volumes). This page covers:

- Configuration file format and discovery.
- Configuration loading and parsing using Pydantic.
- The configurator pattern and type-specific configurators.
- Configuration processing pipeline (profiles, interpolation, validation).
- Repository integration and credential resolution.

For information about the plan-apply execution flow after configuration processing, see [Plan-Apply Pattern](5.5). For configuration data models, see [Configuration Models](7.3).

---

## Configuration File Format

### File Naming Convention

Configuration files must end with `.dstack.yml`. Valid filenames include `.dstack.yml`, `task.dstack.yml`, `service.dstack.yml`, and `fleet.dstack.yml`. The CLI searches for these files in the current directory when running `dstack apply`.

### Configuration Types

All configurations specify a `type` field which maps to a specific `RunConfigurationType` [src/dstack/_internal/core/models/configurations.py:77-80]().

| Type | Purpose | Configurator Class |
|------|---------|-------------------|
| `dev-environment` | Interactive development environments | `DevEnvironmentJobConfigurator` |
| `task` | Batch jobs and training workloads | `TaskJobConfigurator` |
| `service` | Model deployments and web services | `ServiceJobConfigurator` |
| `fleet` | Instance pools and provisioning templates | `FleetConfigurator` |
| `gateway` | Ingress and load balancing | `GatewayConfigurator` |

Sources: [src/dstack/_internal/core/models/configurations.py:77-80](), [src/dstack/_internal/cli/services/configurators/run.py:49-59](), [src/dstack/_internal/server/services/jobs/configurators/base.py:97-98]()

---

## Configuration Loading and Parsing

### Configuration Discovery Flow

The system uses Pydantic for strict schema validation and `orjson` for high-performance serialization [src/dstack/_internal/core/models/configurations.py:8-9]().

```mermaid
graph TD
    CLI["dstack apply -f FILE"]
    LoadConfig["load_apply_configuration()"]
    ReadYAML["Read YAML file"]
    ParseType["Parse 'type' field"]
    GetConfigurator["get_apply_configurator_class(type)"]
    ParseRunConfig["parse_run_configuration()"]
    Configurator["Type-specific Configurator"]
    
    CLI --> LoadConfig
    LoadConfig --> ReadYAML
    ReadYAML --> ParseType
    ParseType --> GetConfigurator
    GetConfigurator --> ParseRunConfig
    ParseRunConfig --> Configurator
```

**Configuration Loading Process**

1. **File Reading**: `load_apply_configuration` reads YAML from a file path or stdin.
2. **Type Detection**: Parses the `type` field to determine the configuration kind.
3. **Model Parsing**: `parse_run_configuration` [src/dstack/_internal/core/models/configurations.py:12-13]() uses Pydantic's `parse_obj_as` to deserialize the YAML into a specific model like `TaskConfiguration` or `ServiceConfiguration`.
4. **Validation**: Pydantic validates all fields, including `ResourcesSpec` and `PortMapping` [src/dstack/_internal/core/models/configurations.py:91-113]().

Sources: [src/dstack/_internal/core/models/configurations.py:1-113](), [src/dstack/_internal/cli/services/configurators/run.py:35-59]()

---

## The Configurator Pattern

### Configurator Class Hierarchy

```mermaid
graph TD
    BaseApplyConfigurator["BaseApplyConfigurator[T]"]
    RunMixin["ApplyEnvVarsConfiguratorMixin"]
    BaseRunConfigurator["BaseRunConfigurator[RunConfigurationT]"]
    JobConfigurator["JobConfigurator (Server-side)"]
    
    DevEnvConf["DevEnvironmentJobConfigurator"]
    TaskConf["TaskJobConfigurator"]
    ServiceConf["ServiceJobConfigurator"]
    
    BaseApplyConfigurator --> BaseRunConfigurator
    RunMixin --> BaseRunConfigurator
    BaseRunConfigurator --> DevEnvConf
    BaseRunConfigurator --> TaskConf
    BaseRunConfigurator --> ServiceConf
    
    JobConfigurator --> DevEnvConf
    JobConfigurator --> TaskConf
    JobConfigurator --> ServiceConf
```

### Server-Side JobConfigurator

While the CLI handles user-facing parsing, the `JobConfigurator` [src/dstack/_internal/server/services/jobs/configurators/base.py:97-112]() on the server transforms a `RunSpec` into specific `JobSpec` objects.

| Method | Purpose |
|--------|---------|
| `get_job_specs()` | Generates a list of `JobSpec` for a replica [src/dstack/_internal/server/services/jobs/configurators/base.py:114-116](). |
| `_get_job_spec()` | Constructs a detailed `JobSpec` including requirements, commands, and repo data [src/dstack/_internal/server/services/jobs/configurators/base.py:163-200](). |
| `_get_image_config()` | Fetches Docker image metadata and handles `RegistryAuth` [src/dstack/_internal/server/services/jobs/configurators/base.py:141-161](). |

Sources: [src/dstack/_internal/server/services/jobs/configurators/base.py:97-200]()

---

## Configuration Processing Pipeline

### Pipeline Stages

1. **CLI Argument Application**: Overlays CLI-provided values (e.g., `--gpu`, `--cpu`) onto the configuration using `apply_args` [src/dstack/_internal/cli/services/configurators/run.py:120]().
2. **Profile Merging**: Loads profiles using `load_profile_from_args` [src/dstack/_internal/cli/services/configurators/run.py:138]() and merges them into the `RunSpec`.
3. **Variable Interpolation**: Resolves `${{ env.VAR }}` placeholders using `VariablesInterpolator` [src/dstack/_internal/utils/interpolator.py]().
4. **Validation**: Performs vendor-specific checks like `validate_gpu_vendor_and_image` [src/dstack/_internal/cli/services/configurators/run.py:121]().

### Environment Variable Interpolation

dstack supports interpolation in specific fields such as `registry_auth` and service `probes`. The `VariablesInterpolator` [src/dstack/_internal/server/services/jobs/configurators/base.py:62]() processes these variables using a provided context (e.g., secrets).

```python
interpolate = VariablesInterpolator({"secrets": self.secrets}).interpolate_or_error
# Interpolating registry credentials
registry_auth = RegistryAuth(
    username=interpolate(registry_auth.username),
    password=interpolate(registry_auth.password),
)
```

Sources: [src/dstack/_internal/server/services/jobs/configurators/base.py:144-153](), [src/dstack/_internal/core/models/configurations.py:13-18]()

---

## Validation and Defaults

### GPU and Image Validation

The system ensures that the requested hardware matches the software environment. `validate_gpu_vendor_and_image` [src/dstack/_internal/cli/services/configurators/run.py:121]() checks if the specified Docker image is compatible with the GPU vendor (NVIDIA, AMD, Tenstorrent).

- **Vendor Inference**: Uses `gpuhunt` to map GPU names (e.g., "A100") to vendors [src/dstack/_internal/cli/services/configurators/run.py:76-79]().
- **Default Images**: If no image is specified, `get_default_image()` [src/dstack/_internal/server/services/jobs/configurators/base.py:85-94]() provides a standard Ubuntu-based image with optional `devel` variants for NVCC support.

### Service Probes

For `ServiceConfiguration`, the system automatically generates health probes if not explicitly defined [src/tests/_internal/core/models/test_configurations.py:58-69]().
- **Default Probe**: Usually a `GET` request to `/` [src/dstack/_internal/server/services/jobs/configurators/base.py:19-25]().
- **OpenAI Models**: Services with a `model` field default to longer probe timeouts [src/dstack/_internal/server/services/jobs/configurators/base.py:27]().

Sources: [src/dstack/_internal/server/services/jobs/configurators/base.py:18-35](), [src/dstack/_internal/cli/services/configurators/run.py:431-490]()

---

## Repository Integration

The configuration system resolves repository data to ensure the runner can clone the correct code.

| Class | Purpose |
|-------|---------|
| `RepoSpec` | Pydantic model for YAML repository definitions [src/dstack/_internal/core/models/configurations.py:123-169](). |
| `RepoHeadWithCreds` | Model containing repo URL, branch, hash, and resolved credentials [src/dstack/_internal/core/models/repos/__init__.py](). |
| `init_default_virtual_repo` | Creates a temporary local repo if the user is not in a Git repository [src/dstack/_internal/cli/services/configurators/run.py:137](). |

**Repository Parsing Rules** [src/dstack/_internal/core/models/configurations.py:171-194]():
- Supports local paths (`./code`) and Git URLs (`https://github.com/...`).
- Validates that `local_path` and `url` are mutually exclusive [src/dstack/_internal/core/models/configurations.py:197-202]().
- Handles Windows and POSIX path normalization.

Sources: [src/dstack/_internal/core/models/configurations.py:123-210](), [src/dstack/_internal/cli/services/configurators/run.py:135-137]()

---

## Configuration Compatibility

To maintain backward compatibility between CLI and Server versions, the system uses `IncludeExcludeDictType` to filter fields when sending requests [src/dstack/_internal/core/compatibility/runs.py:29-38]().

- **Field Exclusion**: New configuration fields (like `probes` or `router`) are excluded if they are set to default values when communicating with older servers [src/dstack/_internal/core/compatibility/runs.py:101-118]().
- **Profile Patching**: Ensures profile parameters are correctly mapped across versions [src/dstack/_internal/core/compatibility/runs.py:3-4]().

Sources: [src/dstack/_internal/core/compatibility/runs.py:1-151]()

---

# Page: Repository Management

# Repository Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dstack/_internal/cli/commands/init.py](src/dstack/_internal/cli/commands/init.py)
- [src/dstack/_internal/cli/services/repos.py](src/dstack/_internal/cli/services/repos.py)
- [src/dstack/_internal/core/models/repos/base.py](src/dstack/_internal/core/models/repos/base.py)
- [src/dstack/_internal/core/models/repos/local.py](src/dstack/_internal/core/models/repos/local.py)
- [src/dstack/_internal/core/models/repos/remote.py](src/dstack/_internal/core/models/repos/remote.py)
- [src/dstack/_internal/core/models/repos/virtual.py](src/dstack/_internal/core/models/repos/virtual.py)
- [src/dstack/_internal/core/services/repos.py](src/dstack/_internal/core/services/repos.py)
- [src/dstack/_internal/core/services/ssh/attach.py](src/dstack/_internal/core/services/ssh/attach.py)
- [src/dstack/_internal/core/services/ssh/ports.py](src/dstack/_internal/core/services/ssh/ports.py)
- [src/dstack/_internal/core/services/ssh/tunnel.py](src/dstack/_internal/core/services/ssh/tunnel.py)
- [src/dstack/_internal/server/services/runner/ssh.py](src/dstack/_internal/server/services/runner/ssh.py)
- [src/dstack/_internal/utils/ssh.py](src/dstack/_internal/utils/ssh.py)
- [src/dstack/api/_public/__init__.py](src/dstack/api/_public/__init__.py)
- [src/dstack/api/_public/repos.py](src/dstack/api/_public/repos.py)
- [src/tests/_internal/cli/commands/test_project.py](src/tests/_internal/cli/commands/test_project.py)
- [src/tests/_internal/core/models/repos/test_local.py](src/tests/_internal/core/models/repos/test_local.py)
- [src/tests/_internal/core/services/ssh/test_tunnel.py](src/tests/_internal/core/services/ssh/test_tunnel.py)
- [src/tests/_internal/utils/test_ssh.py](src/tests/_internal/utils/test_ssh.py)

</details>



## Purpose and Scope

This document describes how dstack manages Git repositories for runs, including repository detection, credential resolution, initialization, and code synchronization. Repository management enables dstack to mount code from local Git repositories or remote Git URLs into running containers.

For information about configuring runs that use repositories, see [Configuration System](#5.2). For the Python SDK's programmatic repository API, see [Python API Client](#5.4).

---

## Repository Types

dstack supports three repository types, each serving different use cases. These are defined in the `dstack._internal.core.models.repos` package.

### Repository Type Hierarchy

```mermaid
graph TB
    Repo["Repo (base class)"]
    RemoteRepo["RemoteRepo<br/>Git repositories"]
    LocalRepo["LocalRepo<br/>DEPRECATED"]
    VirtualRepo["VirtualRepo<br/>No code mounting"]
    
    Repo --> RemoteRepo
    Repo --> LocalRepo
    Repo --> VirtualRepo
    
    RemoteRepo -.->|"from_url()"| URL["Git URL"]
    RemoteRepo -.->|"from_dir()"| GitDir["Local Git directory"]
    LocalRepo -.->|"from_dir()"| AnyDir["Any local directory"]
    VirtualRepo -.->|"No source"| None["No code"]
```

**Sources:** [src/dstack/_internal/core/models/repos/remote.py:70-107](), [src/dstack/_internal/core/models/repos/local.py:27-39](), [src/dstack/_internal/core/models/repos/virtual.py:22-42]()

| Type | Description | Use Case | Status |
|------|-------------|----------|--------|
| `RemoteRepo` | Git repository (local or remote) | Mount Git-tracked code into runs | Active |
| `LocalRepo` | Arbitrary local directory | Mount any local files via tarball | Deprecated |
| `VirtualRepo` | Programmatic file mounting | Runs with code defined in Python | Active |

### RemoteRepo

`RemoteRepo` is the primary mechanism for code management. It tracks repository metadata such as `repo_url`, `repo_branch`, and `repo_hash` in the `RemoteRunRepoData` model. It can detect tracking branches and remotes when initialized from a local directory via `git.Repo`.

**Sources:** [src/dstack/_internal/core/models/repos/remote.py:58-69](), [src/dstack/_internal/core/models/repos/remote.py:200-221]()

### VirtualRepo

`VirtualRepo` allows adding files programmatically using `add_file` or `add_file_from_package`. It is often used for small scripts or configuration files that don't belong in a dedicated Git repository.

**Sources:** [src/dstack/_internal/core/models/repos/virtual.py:52-74]()

---

## Repository Initialization Flow

### End-to-End Initialization Process

The initialization flow ensures the server has the necessary metadata and credentials to clone the repository on the runner.

```mermaid
sequenceDiagram
    participant User
    participant CLI["InitCommand<br/>(cli/commands/init.py)"]
    participant RepoServices["repos.py<br/>(core/services)"]
    participant APIClient["RepoCollection<br/>(api/_public/repos.py)"]
    participant Server["FastAPI Server"]
    
    User->>CLI: dstack init --repo <url>
    CLI->>CLI: get_repo_from_url()
    
    CLI->>RepoServices: get_repo_creds_and_default_branch()
    RepoServices->>RepoServices: _get_repo_creds_and_default_branch_ssh()
    RepoServices->>RepoServices: _get_repo_creds_and_default_branch_https()
    RepoServices-->>CLI: RemoteRepoCreds + default_branch
    
    CLI->>APIClient: init(repo, creds)
    APIClient->>Server: POST /api/project/{project}/repos/init
    Server-->>APIClient: Success
```

**Sources:** [src/dstack/_internal/cli/commands/init.py:40-75](), [src/dstack/api/_public/repos.py:34-88](), [src/dstack/_internal/core/services/repos.py:24-142]()

### Initialization Methods

#### 1. Via `dstack init`

The `InitCommand` handles explicit repository setup. It resolves the repository source (local path or URL) and attempts to find valid credentials before calling the server's initialization endpoint.

**Sources:** [src/dstack/_internal/cli/commands/init.py:43-73]()

#### 2. Programmatic Initialization

The `RepoCollection.init` method in the public API is the gateway for both CLI and SDK users. It validates that `LocalRepo` is no longer supported and automatically resolves credentials if they aren't provided.

**Sources:** [src/dstack/api/_public/repos.py:74-88]()

---

## Credential Resolution

dstack implements a robust credential resolution waterfall in `get_repo_creds_and_default_branch` to handle private repositories.

### Credential Resolution Waterfall

```mermaid
graph TD
    Start["Start: Resolve Git Credentials"]
    
    HTTPS["Try HTTPS (Public)"]
    HTTPSCheck{Success?}
    
    SSHProvided["Try Provided SSH Key<br/>(identity_file)"]
    SSHProvidedCheck{Success?}
    
    TokenProvided["Try Provided OAuth Token"]
    TokenProvidedCheck{Success?}
    
    SSHConfig["Try SSH Config<br/>(get_host_config)"]
    SSHConfigCheck{IdentityFile found?}
    
    GHConfig["Try GH CLI Config<br/>(~/.config/gh/hosts.yml)"]
    GHConfigCheck{Token found?}
    
    DefaultSSH["Try Default SSH Key<br/>(~/.ssh/id_rsa)"]
    
    Success["✓ RemoteRepoCreds"]
    Fail["✗ RepoInvalidCredentialsError"]
    
    Start --> HTTPS
    HTTPS --> HTTPSCheck
    HTTPSCheck -->|Yes| Success
    HTTPSCheck -->|No| SSHProvided
    
    SSHProvided --> SSHProvidedCheck
    SSHProvidedCheck -->|Yes| Success
    SSHProvidedCheck -->|No| TokenProvided
    
    TokenProvided --> TokenProvidedCheck
    TokenProvidedCheck -->|Yes| Success
    TokenProvidedCheck -->|No| SSHConfig
    
    SSHConfig --> SSHConfigCheck
    SSHConfigCheck -->|Yes| Success
    SSHConfigCheck -->|No| GHConfig
    
    GHConfig --> GHConfigCheck
    GHConfigCheck -->|Yes| Success
    GHConfigCheck -->|No| DefaultSSH
    
    DefaultSSH --> Success
    DefaultSSH -.->|Exception| Fail
```

**Sources:** [src/dstack/_internal/core/services/repos.py:29-142]()

### Credential Details

| Source | Implementation Detail | File Reference |
|--------|-----------------------|----------------|
| **SSH Config** | Uses `paramiko.config.SSHConfig` to lookup host-specific identity files. | [src/dstack/_internal/utils/ssh.py:35-40]() |
| **GH CLI** | Parses `~/.config/gh/hosts.yml` for OAuth tokens indexed by hostname. | [src/dstack/_internal/core/services/repos.py:106-125]() |
| **Git Environment** | `make_git_env` creates the `GIT_SSH_COMMAND` to force specific identity files. | [src/dstack/_internal/utils/ssh.py:53-77]() |

---

## Code Synchronization and Upload

For repositories with local changes (untracked files or uncommitted changes), dstack synchronizes the code by creating a diff/archive and uploading it to the server.

### Code Packaging

The `write_code_file` method handles the serialization of the repository state:
- **RemoteRepo**: Writes the `repo_diff` (bytes) which includes changes relative to the remote branch.
- **LocalRepo/VirtualRepo**: Creates a `tarfile` containing the files.

**Sources:** [src/dstack/_internal/core/models/repos/remote.py:192-195](), [src/dstack/_internal/core/models/repos/local.py:80-95](), [src/dstack/_internal/core/models/repos/virtual.py:79-85]()

### SSH Tunneling for Runner Communication

The server uses SSH tunnels to communicate with runners for task submission and log streaming. This is managed by `SSHTunnel` and the `runner_ssh_tunnel` decorator.

```mermaid
graph LR
    Server["dstack-server"]
    SSHTunnel["SSHTunnel<br/>(core/services/ssh/tunnel.py)"]
    Runner["dstack-runner"]
    
    Server -->|"runner_ssh_tunnel()"| SSHTunnel
    SSHTunnel -->|"ControlMaster=auto"| Runner
    SSHTunnel -.->|"Port Forwarding"| RunnerPorts["Runner/Shim Ports"]
```

**Sources:** [src/dstack/_internal/server/services/runner/ssh.py:22-41](), [src/dstack/_internal/core/services/ssh/tunnel.py:61-117]()

---

## SSH Key and Configuration Utilities

dstack includes a suite of utilities in `dstack._internal.utils.ssh` for managing system SSH configurations and keys.

### Key Features:
- **SSH Config Inclusion**: `include_ssh_config` adds an `Include` directive to `~/.ssh/config` to allow dstack-managed hosts to be accessible via standard SSH clients. [src/dstack/_internal/utils/ssh.py:147-179]()
- **Path Normalization**: `normalize_path` ensures SSH paths are compatible across Windows (slashes) and POSIX, and handles `~` expansion. [src/dstack/_internal/utils/ssh.py:93-130]()
- **Fingerprint Extraction**: `get_public_key_fingerprint` uses `paramiko` to extract fingerprints from public key blobs. [src/dstack/_internal/utils/ssh.py:29-32]()

### SSH Attach and Tunnels
The `SSHAttach` class (and its base `BaseSSHAttach`) manages the lifecycle of an SSH connection to a run, including port re-use via `PortsLock` and control socket management.

**Sources:** [src/dstack/_internal/core/services/ssh/attach.py:31-98](), [src/dstack/_internal/core/services/ssh/attach.py:152-182]()

---

## Repository API Reference

### RepoCollection Class

The programmatic interface for repository operations.

| Method | Description |
|--------|-------------|
| `init` | Configures a repository and its credentials in the project. |
| `load` | Deprecated. Loads a repo from a local directory and initializes it. |
| `is_initialized` | Checks if a repository ID exists in the project. |
| `get` | Retrieves repository metadata (optionally with credentials). |

**Sources:** [src/dstack/api/_public/repos.py:34-211]()

---

# Page: Python API Client

# Python API Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dstack/_internal/cli/services/configurators/run.py](src/dstack/_internal/cli/services/configurators/run.py)
- [src/dstack/_internal/cli/utils/run.py](src/dstack/_internal/cli/utils/run.py)
- [src/dstack/_internal/core/compatibility/__init__.py](src/dstack/_internal/core/compatibility/__init__.py)
- [src/dstack/_internal/core/compatibility/runs.py](src/dstack/_internal/core/compatibility/runs.py)
- [src/dstack/_internal/core/models/configurations.py](src/dstack/_internal/core/models/configurations.py)
- [src/dstack/_internal/core/models/runs.py](src/dstack/_internal/core/models/runs.py)
- [src/dstack/_internal/server/routers/fleets.py](src/dstack/_internal/server/routers/fleets.py)
- [src/dstack/_internal/server/routers/runs.py](src/dstack/_internal/server/routers/runs.py)
- [src/dstack/_internal/server/schemas/fleets.py](src/dstack/_internal/server/schemas/fleets.py)
- [src/dstack/_internal/server/schemas/runs.py](src/dstack/_internal/server/schemas/runs.py)
- [src/dstack/_internal/server/services/jobs/configurators/base.py](src/dstack/_internal/server/services/jobs/configurators/base.py)
- [src/dstack/_internal/server/services/jobs/configurators/dev.py](src/dstack/_internal/server/services/jobs/configurators/dev.py)
- [src/dstack/_internal/server/services/jobs/configurators/service.py](src/dstack/_internal/server/services/jobs/configurators/service.py)
- [src/dstack/_internal/server/services/jobs/configurators/task.py](src/dstack/_internal/server/services/jobs/configurators/task.py)
- [src/dstack/api/__init__.py](src/dstack/api/__init__.py)
- [src/dstack/api/_public/runs.py](src/dstack/api/_public/runs.py)
- [src/dstack/api/server/_fleets.py](src/dstack/api/server/_fleets.py)
- [src/dstack/api/server/_runs.py](src/dstack/api/server/_runs.py)
- [src/dstack/api/server/_volumes.py](src/dstack/api/server/_volumes.py)
- [src/dstack/api/utils.py](src/dstack/api/utils.py)
- [src/dstack/plugins/builtin/rest_plugin/_plugin.py](src/dstack/plugins/builtin/rest_plugin/_plugin.py)
- [src/tests/_internal/cli/services/configurators/test_run.py](src/tests/_internal/cli/services/configurators/test_run.py)
- [src/tests/_internal/core/models/test_configurations.py](src/tests/_internal/core/models/test_configurations.py)
- [src/tests/_internal/server/routers/test_runs.py](src/tests/_internal/server/routers/test_runs.py)
- [src/tests/_internal/server/services/jobs/configurators/test_service.py](src/tests/_internal/server/services/jobs/configurators/test_service.py)
- [src/tests/_internal/server/services/jobs/configurators/test_task.py](src/tests/_internal/server/services/jobs/configurators/test_task.py)
- [src/tests/api/__init__.py](src/tests/api/__init__.py)
- [src/tests/api/test_utils.py](src/tests/api/test_utils.py)

</details>



The `dstack` Python API provides programmatic access to the dstack server, allowing developers to manage runs, fleets, volumes, and gateways. It consists of a high-level public API for common workflows and a low-level server API wrapper that maps directly to the FastAPI backend endpoints.

## API Architecture

The Python SDK is structured into two main layers: the public API (`dstack.api._public`) which provides a user-friendly interface, and the server API (`dstack.api.server`) which handles raw HTTP communication and schema validation.

### Component Relationship

The following diagram shows how high-level entities interact with the low-level API clients and the dstack server.

```mermaid
graph TD
    subgraph "Public API Layer"
        Client["dstack.api.Client"]
        RunObj["dstack.api.Run"]
        RunColl["dstack.api.RunCollection"]
    end

    subgraph "Server API Wrapper (Low-Level)"
        APIClient["dstack.api.server.APIClient"]
        RunsAPI["RunsAPIClient"]
        FleetsAPI["FleetsAPIClient"]
        VolumesAPI["VolumesAPIClient"]
    end

    subgraph "Server Space (FastAPI)"
        ServerRouter["/api/project/{project_name}/runs"]
        JobConfig["JobConfigurator Pipeline"]
    end

    Client -->|"manages"| APIClient
    Client -->|"exposes"| RunColl
    RunColl -->|"uses"| RunsAPI
    
    RunsAPI -->|"POST /apply"| ServerRouter
    ServerRouter -->|"triggers"| JobConfig
    
    RunObj -->|"logs()"| RunsAPI
    RunObj -->|"attach()"| SSHAttach["SSHAttach (via Runner API)"]
    
    APIClient -->|"groups"| RunsAPI
    APIClient -->|"groups"| FleetsAPI
    APIClient -->|"groups"| VolumesAPI
```

Sources: [src/dstack/api/server/_runs.py:31-121](), [src/dstack/api/_public/runs.py:53-78](), [src/dstack/api/server/_group.py:1-28]()

## High-Level Public API

The public API simplifies the plan-apply pattern used in the CLI.

### Run Management
The `Run` class [src/dstack/api/_public/runs.py:58-371]() encapsulates a `RunModel` and provides methods for lifecycle management:
- `logs()`: Streams logs via WebSockets or polling [src/dstack/api/_public/runs.py:198-267]().
- `attach()`: Establishes an SSH tunnel to the instance using `SSHAttach` or `SSHProxyAttach` [src/dstack/api/_public/runs.py:284-332]().
- `stop()` and `delete()`: Sends termination requests to the server [src/dstack/api/_public/runs.py:347-360]().

### RunCollection
`RunCollection` [src/dstack/api/_public/runs.py:392-750]() provides the primary interface for creating runs:
- `get_run_plan()`: Submits a `RunSpec` to get a `RunPlan` [src/dstack/api/_public/runs.py:465-498]().
- `apply_plan()`: Executes a previously generated plan [src/dstack/api/_public/runs.py:500-554]().
- `apply_configuration()`: A shortcut that performs both planning and applying [src/dstack/api/_public/runs.py:556-591]().

## Low-Level Server API Clients

The `dstack.api.server` package contains specialized clients for different resource groups. These clients inherit from `APIClientGroup` [src/dstack/api/server/_group.py:28]() and use `pydantic` for request/response validation.

### RunsAPIClient
Wraps the `/api/runs` and `/api/project/{project}/runs` endpoints [src/dstack/api/server/_runs.py:31-121]().

| Method | Endpoint | Purpose |
| :--- | :--- | :--- |
| `list` | `/api/runs/list` | List runs with filters like `only_active` or `repo_id`. |
| `get` | `/api/project/.../runs/get` | Fetch a single run by name or UUID. |
| `get_plan` | `/api/project/.../runs/get_plan` | Generate a `RunPlan` for a given `RunSpec`. |
| `apply_plan` | `/api/project/.../runs/apply` | Submit an `ApplyRunPlanRequest` to start/update a run. |
| `stop` | `/api/project/.../runs/stop` | Stop one or more runs (supports `abort` for forceful stop). |

Sources: [src/dstack/api/server/_runs.py:31-121](), [src/dstack/_internal/server/routers/runs.py:49-180]()

### FleetsAPIClient
Manages compute fleets [src/dstack/api/server/_fleets.py:26-94]().

- `get_plan(project_name, spec)`: Generates a plan for fleet scaling or creation [src/dstack/api/server/_fleets.py:46-56]().
- `apply_plan(project_name, plan)`: Applies the `FleetPlan` [src/dstack/api/server/_fleets.py:58-72]().
- `delete_instances()`: Targeted termination of specific instances within a fleet [src/dstack/api/server/_fleets.py:78-80]().

## Data Flow: Configuration to JobSpec

When the Python client submits a run, the server transforms the high-level `RunConfiguration` into executable `JobSpec` objects.

```mermaid
graph LR
    subgraph "Client Space"
        AnyRunConfig["AnyRunConfiguration (Task/Service/Dev)"]
        RunSpec["RunSpec"]
    end

    subgraph "Server Orchestration"
        ApplyPlan["runs.apply_plan()"]
        Configurator["JobConfigurator (Base/Task/Service/Dev)"]
        JobSpec["JobSpec (per replica/node)"]
    end

    subgraph "Execution Layer"
        Runner["dstack-runner"]
    end

    AnyRunConfig --> RunSpec
    RunSpec --> ApplyPlan
    ApplyPlan --> Configurator
    Configurator -->|"_get_job_spec()"| JobSpec
    JobSpec -->|"provisioned to"| Runner
```

Sources: [src/dstack/_internal/server/services/jobs/configurators/base.py:163-200](), [src/dstack/_internal/core/models/configurations.py:77-80](), [src/dstack/_internal/server/routers/runs.py:150-179]()

### Job Configurators
The server uses specific configurators based on the run type:
- `TaskConfigurator`: Handles multi-node tasks and MPI/distributed settings [src/dstack/_internal/server/services/jobs/configurators/task.py]().
- `ServiceConfigurator`: Configures ports, gateways, and probes [src/dstack/_internal/server/services/jobs/configurators/service.py]().
- `DevEnvironmentConfigurator`: Sets up IDEs (VS Code/Jupyter) and inactivity timeouts [src/dstack/_internal/server/services/jobs/configurators/dev.py]().

## Compatibility and Patching

The Python API includes a compatibility layer to ensure that older clients can communicate with newer servers and vice versa.

- **Request Patching**: The `RunsAPIClient` uses `get_apply_plan_excludes` and `get_get_plan_excludes` to strip fields that the target server version might not understand [src/dstack/api/server/_runs.py:8-13]().
- **Spec Patching**: `patch_run_spec` is called before sending requests to adjust internal model representations for backward compatibility [src/dstack/api/server/_runs.py:89, 105]().

Sources: [src/dstack/_internal/core/compatibility/runs.py:29-80](), [src/dstack/api/server/_runs.py:1-27]()

## Usage Patterns

### Programmatic Run Submission
The client handles the complexity of repository initialization and credential resolution.

```python
from dstack.api import Client
from dstack._internal.core.models.configurations import TaskConfiguration

client = Client()
config = TaskConfiguration(
    commands=["echo 'hello'"],
    image="python:3.11"
)

# Plan and Apply in one step
run = client.runs.apply_configuration(config)
print(f"Run {run.name} is {run.status}")
```

Sources: [src/dstack/api/_public/runs.py:556-591](), [src/dstack/_internal/core/models/configurations.py:447-490]()

### Log Streaming
Logs are processed through a `URLReplacer` [src/dstack/_internal/core/services/logs.py]() to ensure that any local ports or internal dstack URLs in the logs are rewritten to be accessible from the user's machine [src/dstack/api/_public/runs.py:163-186]().

Sources: [src/dstack/api/_public/runs.py:133-197]()

---

# Page: Plan-Apply Pattern

# Plan-Apply Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dstack/_internal/cli/commands/apply.py](src/dstack/_internal/cli/commands/apply.py)
- [src/dstack/_internal/cli/commands/offer.py](src/dstack/_internal/cli/commands/offer.py)
- [src/dstack/_internal/cli/services/configurators/base.py](src/dstack/_internal/cli/services/configurators/base.py)
- [src/dstack/_internal/cli/services/configurators/fleet.py](src/dstack/_internal/cli/services/configurators/fleet.py)
- [src/dstack/_internal/cli/services/configurators/gateway.py](src/dstack/_internal/cli/services/configurators/gateway.py)
- [src/dstack/_internal/cli/services/configurators/volume.py](src/dstack/_internal/cli/services/configurators/volume.py)
- [src/dstack/_internal/cli/utils/volume.py](src/dstack/_internal/cli/utils/volume.py)
- [src/dstack/_internal/core/compatibility/gpus.py](src/dstack/_internal/core/compatibility/gpus.py)
- [src/dstack/_internal/core/services/diff.py](src/dstack/_internal/core/services/diff.py)
- [src/dstack/_internal/server/routers/gpus.py](src/dstack/_internal/server/routers/gpus.py)
- [src/dstack/_internal/server/schemas/gpus.py](src/dstack/_internal/server/schemas/gpus.py)
- [src/dstack/_internal/server/services/gpus.py](src/dstack/_internal/server/services/gpus.py)
- [src/dstack/_internal/server/services/runs/plan.py](src/dstack/_internal/server/services/runs/plan.py)
- [src/dstack/api/server/_gpus.py](src/dstack/api/server/_gpus.py)
- [src/tests/_internal/core/services/test_diff.py](src/tests/_internal/core/services/test_diff.py)
- [src/tests/_internal/server/routers/test_gpus.py](src/tests/_internal/server/routers/test_gpus.py)
- [src/tests/_internal/server/services/runs/test_plan.py](src/tests/_internal/server/services/runs/test_plan.py)

</details>



## Purpose and Scope

The Plan-Apply Pattern is a two-phase resource provisioning workflow in `dstack` that allows users to preview resource allocation, pricing, and configuration changes before committing to them. This pattern is used across all major resource types including runs, fleets, gateways, and volumes. It ensures that users have visibility into the cost and infrastructure impact of their requests.

---

## Overview

The Plan-Apply Pattern separates resource provisioning into two distinct phases:

1.  **Plan Phase**: Generates a preview showing what resources will be created or updated, including instance offers, pricing, and configuration diffs.
2.  **Apply Phase**: Executes the plan after user confirmation, creating or updating resources in the system.

**Plan-Apply Flow**

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI Configurator"
    participant API as "APIClient"
    participant Server as "Server (plan.py / runs.py)"
    participant Backends as "Backend Services"
    
    User->>CLI: "dstack apply -f config.yaml"
    CLI->>CLI: "load_apply_configuration()"
    CLI->>API: "runs.get_plan(run_spec)"
    API->>Server: "POST /api/runs/get_plan"
    Server->>Server: "get_job_plans()"
    Server->>Backends: "get_offers_by_requirements()"
    Backends-->>Server: "Instance offers + pricing"
    Server->>Server: "Build RunPlan"
    Server-->>API: "RunPlan"
    API-->>CLI: "RunPlan"
    CLI->>User: "Display plan table & diff"
    User->>CLI: "Confirm? (yes/no)"
    alt User confirms
        CLI->>API: "runs.apply_plan(plan)"
        API->>Server: "POST /api/runs/apply_plan"
        Server->>Server: "Create/update RunModel"
        Server-->>API: "Run"
        API-->>CLI: "Run"
        CLI->>User: "Run submitted"
    else User declines
        CLI->>User: "Exiting..."
    end
```

Sources: [src/dstack/_internal/cli/services/configurators/run.py:85-296](), [src/dstack/_internal/server/services/runs/plan.py:85-105]()

---

## Plan Generation

The planning phase analyzes the requested configuration and generates a preview without committing any changes.

### Server-Side Plan Generation

The `get_job_plans` function in `plan.py` orchestrates the discovery of resources for a given `RunSpec`.

**Plan Generation Components**

```mermaid
graph TB
    Request["GetRunPlanRequest<br/>(RunSpec, max_offers)"]
    GetJobPlans["get_job_plans()<br/>plan.py:85-212"]
    
    Request --> GetJobPlans
    
    GetJobPlans --> SelectFleets["_select_candidate_fleet_models()<br/>Find suitable fleets"]
    GetJobPlans --> FindOptimal["find_optimal_fleet_with_offers()<br/>Select best fleet candidate"]
    
    FindOptimal --> PoolOffers["get_pool_instances()<br/>Find reusable instances"]
    FindOptimal --> BackendOffers["get_offers_by_requirements()<br/>Query cloud backends"]
    
    BackendOffers --> Backend["Backend.get_offers()"]
    
    GetJobPlans --> BuildJobPlans["JobPlan for each job<br/>offers, max_price"]
    GetJobPlans --> BuildRunPlan["RunPlan<br/>effective_run_spec,<br/>job_plans"]
    
    BuildRunPlan --> Response["Return RunPlan"]
```

Sources: [src/dstack/_internal/server/services/runs/plan.py:85-212](), [src/dstack/_internal/server/services/runs/plan.py:151-163]()

### Plan Structure

The `RunPlan` and `JobPlan` models contain the data necessary for user review:

| Model | Field | Description |
| :--- | :--- | :--- |
| `RunPlan` | `job_plans` | List of `JobPlan` objects for the run [src/dstack/_internal/core/models/runs.py:575-584]() |
| `JobPlan` | `offers` | List of `InstanceOfferWithAvailability` [src/dstack/_internal/core/models/runs.py:564-573]() |
| `JobPlan` | `job_spec` | The actual job specification to be executed [src/dstack/_internal/core/models/runs.py:564-573]() |

Sources: [src/dstack/_internal/core/models/runs.py:564-584]()

### Offer Discovery

Plan generation queries multiple sources for instance offers, primarily handled in `find_optimal_fleet_with_offers`:

1.  **Pool Offers**: Existing idle instances in fleets that match requirements [src/dstack/_internal/server/services/instances.py:46-50]().
2.  **Backend Offers**: New instances available from cloud providers [src/dstack/_internal/server/services/offers.py:59-62]().

The server uses `_should_select_best_fleet_candidate()` to decide whether to pick a specific fleet or aggregate offers across multiple backends (common for `dstack offer`) [src/dstack/_internal/server/services/runs/plan.py:122-130]().

---

## Diff Calculation and Confirmation

The CLI configurators use `diff_models` to calculate changes between the current state and the proposed plan.

### Diff Engine

The `diff_models` function in `diff.py` recursively compares two Pydantic models and returns a `ModelDiff` mapping [src/dstack/_internal/core/services/diff.py:34-60]().

```python
# Example of diff usage in configurators
diff = diff_models(plan.current_resource.spec, effective_spec)
```

Sources: [src/dstack/_internal/core/services/diff.py:34-60](), [src/dstack/_internal/cli/services/configurators/fleet.py:90-91]()

### ApplyAction Enum

The `ApplyAction` enum determines how the CLI should present the plan to the user:

| Value | Meaning |
| :--- | :--- |
| `CREATE` | A new resource will be created [src/dstack/_internal/core/models/common.py:27-30]() |
| `UPDATE` | The resource exists and can be updated in-place [src/dstack/_internal/core/models/common.py:27-30]() |

If a change is detected that cannot be updated in-place, the configurator typically suggests re-creating the resource (e.g., deleting and creating a fleet) [src/dstack/_internal/cli/services/configurators/fleet.py:103-115]().

---

## Plan Application

After user confirmation, the `apply_plan` API is called.

### Apply Logic

The server-side `apply_plan` function (e.g., in `runs.py`) handles the final validation and persistence of the `RunModel`.

**Apply Decision Logic**
- **Validation**: Re-validates the `RunSpec` and applies plugin policies [src/dstack/_internal/server/services/runs.py:410-430]().
- **Staleness Check**: If `force` is `False`, the server verifies that the `current_resource` in the plan matches the actual resource in the database [src/dstack/_internal/server/services/runs.py:456-466]().
- **Persistence**: Updates the existing `RunModel` or creates a new one via `submit_run` [src/dstack/_internal/server/services/runs.py:486-500]().

Sources: [src/dstack/_internal/server/services/runs.py:410-484]()

---

## Specialized Planning: GPU Offers

The `dstack offer` command utilizes a specialized planning flow to list available GPUs without necessarily intending to run a job immediately.

**GPU Offering Logic**
- **Entry Point**: `OfferCommand._list_offers` calls `runs.get_plan` [src/dstack/_internal/cli/commands/offer.py:86-94]().
- **Grouping**: The `list_gpus_grouped` service allows aggregating offers by backend, region, or GPU count [src/dstack/_internal/server/services/gpus.py:24-62]().
- **Offer Transformation**: `_process_offers_into_backend_gpus` converts raw `InstanceOfferWithAvailability` into structured `BackendGpus` for display [src/dstack/_internal/server/services/gpus.py:114-181]().

Sources: [src/dstack/_internal/cli/commands/offer.py:86-111](), [src/dstack/_internal/server/services/gpus.py:24-181]()

---

## Implementation Summary by Resource

| Resource | Configurator | Plan Model | Apply API |
| :--- | :--- | :--- | :--- |
| **Run** | `RunConfigurator` | `RunPlan` | `runs.apply_plan` |
| **Fleet** | `FleetConfigurator` | `FleetPlan` | `fleets.apply_plan` |
| **Gateway** | `GatewayConfigurator` | `GatewayPlan` | `gateways.apply_plan` |
| **Volume** | `VolumeConfigurator` | `VolumePlan` | `volumes.create` |

Sources: [src/dstack/_internal/cli/services/configurators/fleet.py:47-50](), [src/dstack/_internal/cli/services/configurators/gateway.py:37-40](), [src/dstack/_internal/cli/services/configurators/volume.py:28-31]()

---

# Page: Resources

# Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mkdocs/docs/concepts/gateways.md](mkdocs/docs/concepts/gateways.md)
- [scripts/docs/gen_schema_reference.py](scripts/docs/gen_schema_reference.py)
- [src/dstack/_internal/cli/utils/gateway.py](src/dstack/_internal/cli/utils/gateway.py)
- [src/dstack/_internal/core/compatibility/fleets.py](src/dstack/_internal/core/compatibility/fleets.py)
- [src/dstack/_internal/core/compatibility/gateways.py](src/dstack/_internal/core/compatibility/gateways.py)
- [src/dstack/_internal/core/compatibility/volumes.py](src/dstack/_internal/core/compatibility/volumes.py)
- [src/dstack/_internal/core/models/gateways.py](src/dstack/_internal/core/models/gateways.py)
- [src/dstack/_internal/core/models/volumes.py](src/dstack/_internal/core/models/volumes.py)
- [src/dstack/_internal/server/compatibility/gateways.py](src/dstack/_internal/server/compatibility/gateways.py)
- [src/dstack/_internal/server/models.py](src/dstack/_internal/server/models.py)
- [src/dstack/_internal/server/routers/volumes.py](src/dstack/_internal/server/routers/volumes.py)
- [src/dstack/_internal/server/services/gateways/__init__.py](src/dstack/_internal/server/services/gateways/__init__.py)
- [src/dstack/_internal/server/services/jobs/__init__.py](src/dstack/_internal/server/services/jobs/__init__.py)
- [src/dstack/_internal/server/services/volumes.py](src/dstack/_internal/server/services/volumes.py)
- [src/dstack/_internal/server/testing/common.py](src/dstack/_internal/server/testing/common.py)
- [src/tests/_internal/server/compatibility/test_gateways.py](src/tests/_internal/server/compatibility/test_gateways.py)
- [src/tests/_internal/server/routers/test_gateways.py](src/tests/_internal/server/routers/test_gateways.py)
- [src/tests/_internal/server/routers/test_volumes.py](src/tests/_internal/server/routers/test_volumes.py)

</details>



This page provides an overview of the core resource types in `dstack`, their properties, lifecycles, and relationships. These resources represent the fundamental managed entities that users can create, configure, and control within the `dstack` platform for orchestrating AI container workloads.

## Resource Types Overview

`dstack` manages several primary resource types that work together to enable containerized workloads across different environments. The system uses a plan-apply pattern where configurations are submitted to the server and then realized as physical resources.

```mermaid
graph TB
    subgraph "dstack Resources"
        Runs["Runs (RunModel)
        workload definitions"]
        Jobs["Jobs (JobModel)
        execution units"]
        Fleets["Fleets (FleetModel)
        instance groups"]
        Volumes["Volumes (VolumeModel)
        persistent storage"]
        Gateways["Gateways (GatewayModel)
        network access"]
        Instances["Instances (InstanceModel)
        compute resources"]
    end
    
    Runs -->|"contains"| Jobs
    Jobs -->|"run on"| Instances
    Fleets -->|"manages"| Instances
    Volumes -->|"attach to"| Instances
    Instances -->|"expose services via"| Gateways
```

Sources:
- [src/dstack/_internal/server/models.py:200-814]()
- [src/dstack/_internal/core/models/runs.py:40-44]()
- [src/dstack/_internal/core/models/volumes.py:19-27]()
- [src/dstack/_internal/core/models/gateways.py:17-30]()

## Common Resource Characteristics

All `dstack` resources share common characteristics:
1.  **Lifecycle States**: Resources progress through defined states (e.g., `SUBMITTED` -> `PROVISIONING` -> `RUNNING`).
2.  **Configuration Models**: Resources are defined using Pydantic models (e.g., `RunSpec`, `VolumeConfiguration`) for validation.
3.  **Database Persistence**: Resource state is stored in SQLAlchemy models (e.g., `RunModel`, `JobModel`) inheriting from `BaseModel` [src/dstack/_internal/server/models.py:200-202]().
4.  **Pipeline Management**: Many resources use a `PipelineModelMixin` to handle distributed locking and background processing [src/dstack/_internal/server/models.py:204-207]().

### Resource Models and Database Representation

```mermaid
classDiagram
    class BaseModel {
        metadata: MetaData
    }
    
    class RunModel {
        id: UUID
        project_id: UUID
        status: RunStatus
        run_spec: RunSpec
    }
    
    class JobModel {
        id: UUID
        run_id: UUID
        status: JobStatus
        instance_id: UUID
    }
    
    class VolumeModel {
        id: UUID
        project_id: UUID
        status: VolumeStatus
        configuration: VolumeConfiguration
    }
    
    class GatewayModel {
        id: UUID
        project_id: UUID
        status: GatewayStatus
        wildcard_domain: str
    }
    
    class FleetModel {
        id: UUID
        project_id: UUID
        status: FleetStatus
    }
    
    BaseModel <|-- RunModel
    BaseModel <|-- JobModel
    BaseModel <|-- VolumeModel
    BaseModel <|-- GatewayModel
    BaseModel <|-- FleetModel
    
    RunModel "1" --> "*" JobModel : contains
    VolumeModel "1" --> "*" VolumeAttachmentModel : attaches
    GatewayModel "1" --> "*" GatewayComputeModel : computes
```

Sources:
- [src/dstack/_internal/server/models.py:200-202]()
- [src/dstack/_internal/server/testing/common.py:102-132]()

## Runs and Jobs

Runs and Jobs are the primary resources for executing workloads. A `Run` is a logical grouping of one or more `Jobs`.

### Runs
A Run represents a high-level workload definition, which can be a `task`, `dev-environment`, or `service`. It is defined by a `RunSpec` [src/dstack/_internal/core/models/runs.py:32-33]().
For details, see [Runs](#6.1).

### Jobs
Jobs are the individual execution units that run on compute instances. Each job is defined by a `JobSpec` and tracked via `JobModel` [src/dstack/_internal/server/models.py:119-119](). Status transitions are managed by `switch_job_status` [src/dstack/_internal/server/services/jobs/__init__.py:74-79]().
For details, see [Jobs](#6.2).

## Fleets

Fleets manage groups of compute instances. They abstract the underlying cloud providers and handle instance provisioning based on a `FleetSpec` [src/dstack/_internal/core/models/fleets.py:41-41](). `dstack` supports both standard cloud fleets and `SSH` fleets for on-premise servers.
For details, see [Fleets](#6.3).

## Volumes

Volumes provide persistent storage for jobs. `dstack` supports various backend-specific configurations, such as `AWSVolumeConfiguration` (EBS) and `KubernetesVolumeConfiguration` (PVC) [src/dstack/_internal/core/models/volumes.py:113-172](). Volumes transition through `SUBMITTED`, `PROVISIONING`, and `ACTIVE` statuses [src/dstack/_internal/core/models/volumes.py:19-26]().
For details, see [Volumes](#6.4).

## Gateways

Gateways provide network access and load balancing for services. They manage `wildcard_domain` resolution and HTTPS termination using certificates like `LetsEncryptGatewayCertificate` [src/dstack/_internal/core/models/gateways.py:32-35](). A `GatewayModel` can have multiple replicas represented by `GatewayComputeModel` [src/dstack/_internal/server/services/gateways/__init__.py:187-214]().
For details, see [Gateways](#6.5).

## Service Scaling and Deployment

This resource logic handles the lifecycle of services, including auto-scaling based on Request Per Second (RPS) and rolling deployments. Scaling is managed via the `GATEWAY_SCALING` feature flag and the `GatewayConfiguration.replicas` field [src/dstack/_internal/core/models/gateways.py:104-110]().
For details, see [Service Scaling and Deployment](#6.6).

## Resource APIs and Management

All resources follow a consistent management pattern via the server's service layer.

| Operation | Service Module | Primary Model |
| :--- | :--- | :--- |
| **Runs** | `dstack._internal.server.services.runs` | `RunModel` |
| **Jobs** | `dstack._internal.server.services.jobs` | `JobModel` |
| **Volumes** | `dstack._internal.server.services.volumes` | `VolumeModel` |
| **Gateways** | `dstack._internal.server.services.gateways` | `GatewayModel` |

Sources:
- [src/dstack/_internal/server/services/jobs/__init__.py:1-42]()
- [src/dstack/_internal/server/services/volumes.py:1-37]()
- [src/dstack/_internal/server/services/gateways/__init__.py:1-65]()

## Resource Relationships and Flow

The realization of resources typically involves background pipelines that monitor the database and interact with cloud backends.

```mermaid
sequenceDiagram
    participant Client
    participant Server (API)
    participant Database (SQLAlchemy)
    participant Pipeline (Background)
    participant Backend (AWS/GCP/K8s)

    Client->>Server (API): apply(Configuration)
    Server (API)->>Database (SQLAlchemy): Create Model (SUBMITTED)
    Pipeline (Background)->>Database (SQLAlchemy): Fetch SUBMITTED models
    Pipeline (Background)->>Backend: Provision Resources
    Backend-->>Pipeline (Background): Success/Instance Data
    Pipeline (Background)->>Database (SQLAlchemy): Update Model (RUNNING/ACTIVE)
    Client->>Server (API): get(Resource)
    Server (API)->>Database (SQLAlchemy): Query State
    Server (API)-->>Client: Resource Status
```

Sources:
- [src/dstack/_internal/server/services/volumes.py:54-59]()
- [src/dstack/_internal/server/services/gateways/__init__.py:96-101]()
- [src/dstack/_internal/server/services/jobs/__init__.py:74-79]()

---

# Page: Runs

# Runs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dstack/_internal/cli/services/configurators/run.py](src/dstack/_internal/cli/services/configurators/run.py)
- [src/dstack/_internal/cli/utils/run.py](src/dstack/_internal/cli/utils/run.py)
- [src/dstack/_internal/core/compatibility/__init__.py](src/dstack/_internal/core/compatibility/__init__.py)
- [src/dstack/_internal/core/compatibility/runs.py](src/dstack/_internal/core/compatibility/runs.py)
- [src/dstack/_internal/core/models/configurations.py](src/dstack/_internal/core/models/configurations.py)
- [src/dstack/_internal/core/models/runs.py](src/dstack/_internal/core/models/runs.py)
- [src/dstack/_internal/server/routers/fleets.py](src/dstack/_internal/server/routers/fleets.py)
- [src/dstack/_internal/server/routers/runs.py](src/dstack/_internal/server/routers/runs.py)
- [src/dstack/_internal/server/schemas/fleets.py](src/dstack/_internal/server/schemas/fleets.py)
- [src/dstack/_internal/server/schemas/runs.py](src/dstack/_internal/server/schemas/runs.py)
- [src/dstack/_internal/server/services/jobs/configurators/base.py](src/dstack/_internal/server/services/jobs/configurators/base.py)
- [src/dstack/_internal/server/services/jobs/configurators/dev.py](src/dstack/_internal/server/services/jobs/configurators/dev.py)
- [src/dstack/_internal/server/services/jobs/configurators/service.py](src/dstack/_internal/server/services/jobs/configurators/service.py)
- [src/dstack/_internal/server/services/jobs/configurators/task.py](src/dstack/_internal/server/services/jobs/configurators/task.py)
- [src/dstack/api/_public/runs.py](src/dstack/api/_public/runs.py)
- [src/dstack/api/server/_fleets.py](src/dstack/api/server/_fleets.py)
- [src/dstack/api/server/_runs.py](src/dstack/api/server/_runs.py)
- [src/dstack/api/server/_volumes.py](src/dstack/api/server/_volumes.py)
- [src/dstack/plugins/builtin/rest_plugin/_plugin.py](src/dstack/plugins/builtin/rest_plugin/_plugin.py)
- [src/tests/_internal/cli/services/configurators/test_run.py](src/tests/_internal/cli/services/configurators/test_run.py)
- [src/tests/_internal/core/models/test_configurations.py](src/tests/_internal/core/models/test_configurations.py)
- [src/tests/_internal/core/models/test_runs.py](src/tests/_internal/core/models/test_runs.py)
- [src/tests/_internal/server/routers/test_runs.py](src/tests/_internal/server/routers/test_runs.py)
- [src/tests/_internal/server/services/jobs/configurators/test_service.py](src/tests/_internal/server/services/jobs/configurators/test_service.py)
- [src/tests/_internal/server/services/jobs/configurators/test_task.py](src/tests/_internal/server/services/jobs/configurators/test_task.py)

</details>



Runs are the top-level workload entities in dstack. When you submit a configuration file via `dstack apply`, the server creates a run that manages the execution of your workload across provisioned instances.

A run encapsulates:
- Configuration (task, dev-environment, or service)
- Resource requirements and constraints
- Repository and code to execute
- Runtime state and execution history

## Run Configuration Types

dstack supports three types of run configurations, each optimized for different use cases:

| Type | Use Case | Key Characteristics |
|------|----------|-------------------|
| **dev-environment** | Interactive development | IDE integration, persistent session, manual lifecycle |
| **task** | Batch jobs, training | One-time execution, can be distributed, automatic termination |
| **service** | Model deployment, web apps | Auto-scaling, load balancing, persistent endpoints |

Sources: [src/dstack/_internal/core/models/configurations.py:77-80](), [src/dstack/_internal/core/models/configurations.py:399-823]()

### Dev Environments

Dev environments provide on-demand cloud instances accessible through desktop IDEs like VS Code or JetBrains.

**Configuration Model**: `DevEnvironmentConfiguration` [src/dstack/_internal/core/models/configurations.py:399]()

#### Title: Dev Environment Configuration Structure

```mermaid
classDiagram
    class DevEnvironmentConfiguration {
        type: "dev-environment"
        ide: str
        python: Optional[str]
        image: Optional[str]
        entrypoint: Optional[str]
        home_dir: str
        registry_auth: Optional[RegistryAuth]
        resources: ResourcesSpec
        volumes: List[MountPoint]
        inactivity_duration: Optional[int]
    }
    
    class ResourcesSpec {
        cpu: Range
        memory: Range
        gpu: Optional[GPUSpec]
        disk: Optional[DiskSpec]
        shm_size: Optional[Memory]
    }
    
    DevEnvironmentConfiguration --> ResourcesSpec
```

Sources: [src/dstack/_internal/core/models/configurations.py:399-474]()

**Key Properties**:
- `ide`: Specifies IDE type (`vscode`, `cursor`, etc.) [src/dstack/_internal/core/models/configurations.py:406]()
- `python`: Python version to use (creates virtual environment) [src/dstack/_internal/core/models/configurations.py:417]()
- `inactivity_duration`: Time in seconds after which the environment stops if no activity is detected [src/dstack/_internal/core/models/configurations.py:405]()
- `setup`: Commands to run on each startup [src/dstack/_internal/core/models/configurations.py:421]()
- `registry_auth`: Docker registry credentials for private images [src/dstack/_internal/core/models/configurations.py:420]()

Sources: [src/dstack/_internal/core/models/configurations.py:399-474]()

### Tasks

Tasks execute arbitrary commands on one or more nodes, suitable for training jobs, batch processing, or running applications.

**Configuration Model**: `TaskConfiguration` [src/dstack/_internal/core/models/configurations.py:477]()

#### Title: Task Configuration Structure

```mermaid
classDiagram
    class TaskConfiguration {
        type: "task"
        nodes: int
        commands: List[str]
        image: Optional[str]
        python: Optional[str]
        entrypoint: Optional[str]
        env: Dict[str, str]
        resources: ResourcesSpec
        volumes: List[MountPoint]
        ports: List[PortMapping]
    }
    
    class PortMapping {
        local_port: Optional[int]
        container_port: int
    }
    
    TaskConfiguration --> PortMapping
```

Sources: [src/dstack/_internal/core/models/configurations.py:477-608]()

**Key Properties**:
- `nodes`: Number of nodes for distributed execution (default: 1) [src/dstack/_internal/core/models/configurations.py:479]()
- `commands`: Shell commands to execute [src/dstack/_internal/core/models/configurations.py:483]()
- `ports`: Port mappings for exposing applications [src/dstack/_internal/core/models/configurations.py:495]()
- `env`: Environment variables (supports interpolation) [src/dstack/_internal/core/models/configurations.py:484]()

Sources: [src/dstack/_internal/core/models/configurations.py:477-608]()

### Services

Services deploy applications as persistent, auto-scaling endpoints with optional gateway integration.

**Configuration Model**: `ServiceConfiguration` [src/dstack/_internal/core/models/configurations.py:696]()

#### Title: Service Configuration Structure

```mermaid
classDiagram
    class ServiceConfiguration {
        type: "service"
        port: int
        commands: List[str]
        image: Optional[str]
        python: Optional[str]
        env: Dict[str, str]
        resources: ResourcesSpec
        replicas: Union[int, List[ReplicaGroup], ScalingSpec]
        model: Optional[AnyModel]
        gateway: Optional[Union[bool, str]]
        auth: bool
        https: bool
    }
    
    class ScalingSpec {
        min: int
        max: Optional[int]
        metric: str
        target: float
        window: Optional[int]
    }
    
    ServiceConfiguration --> ScalingSpec
```

Sources: [src/dstack/_internal/core/models/configurations.py:696-823]()

**Key Properties**:
- `port`: The port the service listens on [src/dstack/_internal/core/models/configurations.py:698]()
- `replicas`: Auto-scaling configuration or static replica count [src/dstack/_internal/core/models/configurations.py:714]()
- `model`: Model registration for OpenAI-compatible API [src/dstack/_internal/core/models/configurations.py:724]()
- `gateway`: Gateway name or boolean for HTTPS endpoint [src/dstack/_internal/core/models/configurations.py:723]()
- `auth`: Enable token-based authentication [src/dstack/_internal/core/models/configurations.py:722]()
- `probes`: Configurable health checks for readiness detection [src/dstack/_internal/core/models/configurations.py:719]()

Sources: [src/dstack/_internal/core/models/configurations.py:696-823]()

## Run Specification

A `RunSpec` combines the user's configuration with additional context needed for execution.

#### Title: RunSpec Data Model

```mermaid
classDiagram
    class RunSpec {
        run_name: Optional[str]
        configuration: AnyRunConfiguration
        profile: Profile
        repo_id: Optional[str]
        repo_data: Optional[AnyRunRepoData]
        repo_code_hash: Optional[str]
        repo_dir: Optional[str]
        ssh_key_pub: str
        working_dir: Optional[str]
        file_archives: List[FileArchiveMapping]
    }
    
    class Profile {
        name: str
        backends: List[BackendType]
        regions: List[str]
        spot_policy: SpotPolicy
        retry: Optional[ProfileRetryPolicy]
        max_price: Optional[float]
        max_duration: Optional[Duration]
    }
    
    RunSpec --> Profile
```

Sources: [src/dstack/_internal/core/models/runs.py:402-474]()

## Run Lifecycle

Runs progress through a series of states.

#### Title: Run Status State Machine

```mermaid
stateDiagram-v2
    [*] --> PENDING: Scheduled run
    [*] --> SUBMITTED: User submits run
    PENDING --> SUBMITTED: Schedule triggers
    SUBMITTED --> PROVISIONING: Jobs start provisioning
    PROVISIONING --> PULLING: Instance ready, pulling image
    PULLING --> RUNNING: Container started
    RUNNING --> TERMINATING: Stop requested or completion
    TERMINATING --> TERMINATED: Stopped by user
    TERMINATING --> FAILED: Execution error
    TERMINATING --> DONE: Successful completion
```

Sources: [src/dstack/_internal/core/models/runs.py:390-407]()

**Run States**:

| State | Description |
|-------|-------------|
| `PENDING` | Waiting for trigger time [src/dstack/_internal/core/models/runs.py:391]() |
| `SUBMITTED` | Run created, waiting for job provisioning [src/dstack/_internal/core/models/runs.py:392]() |
| `PROVISIONING` | Allocating instances and resources [src/dstack/_internal/core/models/runs.py:393]() |
| `PULLING` | Pulling Docker images on instances [src/dstack/_internal/core/models/runs.py:394]() |
| `RUNNING` | Actively executing workload [src/dstack/_internal/core/models/runs.py:395]() |
| `TERMINATING` | Stopping execution [src/dstack/_internal/core/models/runs.py:396]() |
| `TERMINATED` | Stopped by user [src/dstack/_internal/core/models/runs.py:397]() |
| `FAILED` | Terminated due to error [src/dstack/_internal/core/models/runs.py:398]() |
| `DONE` | Completed successfully [src/dstack/_internal/core/models/runs.py:399]() |

Sources: [src/dstack/_internal/core/models/runs.py:390-407]()

## Run Creation and Planning

Creating a run follows a plan-apply pattern.

#### Title: Run Submission Code Flow

```mermaid
sequenceDiagram
    participant CLI as "dstack CLI"
    participant Router as "src/dstack/_internal/server/routers/runs.py"
    participant Service as "src/dstack/_internal/server/services/runs/__init__.py"
    
    CLI->>Router: POST /api/project/{project}/runs/get_plan (GetRunPlanRequest)
    Router->>Service: get_plan(run_spec)
    Service-->>Router: RunPlan
    Router-->>CLI: RunPlan
    
    Note over CLI: User reviews plan
    
    CLI->>Router: POST /api/project/{project}/runs/apply (ApplyRunPlanRequest)
    Router->>Service: apply_plan(plan)
    Service-->>Router: RunModel
    Router-->>CLI: Run
```

Sources: [src/dstack/_internal/server/routers/runs.py:122-178](), [src/dstack/api/server/_runs.py:74-112]()

## Retry Logic

dstack implements retry logic for jobs based on specific termination reasons.

**Termination Reasons**:
- `INTERRUPTED_BY_NO_CAPACITY`: Spot instance interruption [src/dstack/_internal/core/models/runs.py:137]()
- `INSTANCE_UNREACHABLE`: Network or hardware failure [src/dstack/_internal/core/models/runs.py:138]()
- `CONTAINER_EXITED_WITH_ERROR`: Application failure [src/dstack/_internal/core/models/runs.py:152]()

**Retry Policy**:
Defined in `Retry` model, specifying `on_events` (e.g., `spot_interruption`, `instance_failure`) and `duration` for the retry window.

Sources: [src/dstack/_internal/core/models/runs.py:81-88](), [src/dstack/_internal/core/models/runs.py:134-181]()

## Inactivity Duration

For `dev-environment` runs, dstack can automatically terminate instances if they are idle.

- **Configuration**: `inactivity_duration` in seconds [src/dstack/_internal/core/models/configurations.py:405]()
- **Implementation**: The runner monitors activity (SSH connections, process activity). If no activity is detected for the specified duration, the job is terminated with `INACTIVITY_DURATION_EXCEEDED`.

Sources: [src/dstack/_internal/core/models/configurations.py:405](), [src/dstack/_internal/core/models/runs.py:149]()

## Run Management

### Stopping and Aborting
- **Stop**: Graceful shutdown. Termination reason set to `STOPPED_BY_USER`. [src/dstack/_internal/core/models/runs.py:95]()
- **Abort**: Immediate termination. Termination reason set to `ABORTED_BY_USER`. [src/dstack/_internal/core/models/runs.py:96]()

Sources: [src/dstack/_internal/server/routers/runs.py:181-201](), [src/dstack/_internal/core/models/runs.py:91-112]()

### Deletion
Deleting a run removes it from active listings and triggers cleanup of associated cloud resources.

Sources: [src/dstack/_internal/server/routers/runs.py:204-216](), [src/dstack/api/server/_runs.py:118-120]()

---

# Page: Jobs

# Jobs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dstack/_internal/cli/services/configurators/run.py](src/dstack/_internal/cli/services/configurators/run.py)
- [src/dstack/_internal/cli/utils/run.py](src/dstack/_internal/cli/utils/run.py)
- [src/dstack/_internal/core/compatibility/runs.py](src/dstack/_internal/core/compatibility/runs.py)
- [src/dstack/_internal/core/models/configurations.py](src/dstack/_internal/core/models/configurations.py)
- [src/dstack/_internal/core/models/routers.py](src/dstack/_internal/core/models/routers.py)
- [src/dstack/_internal/core/models/runs.py](src/dstack/_internal/core/models/runs.py)
- [src/dstack/_internal/proxy/lib/const.py](src/dstack/_internal/proxy/lib/const.py)
- [src/dstack/_internal/server/background/pipeline_tasks/instances/__init__.py](src/dstack/_internal/server/background/pipeline_tasks/instances/__init__.py)
- [src/dstack/_internal/server/background/pipeline_tasks/jobs_running.py](src/dstack/_internal/server/background/pipeline_tasks/jobs_running.py)
- [src/dstack/_internal/server/background/pipeline_tasks/jobs_submitted.py](src/dstack/_internal/server/background/pipeline_tasks/jobs_submitted.py)
- [src/dstack/_internal/server/background/pipeline_tasks/jobs_terminating.py](src/dstack/_internal/server/background/pipeline_tasks/jobs_terminating.py)
- [src/dstack/_internal/server/background/pipeline_tasks/runs/__init__.py](src/dstack/_internal/server/background/pipeline_tasks/runs/__init__.py)
- [src/dstack/_internal/server/background/pipeline_tasks/service_router_worker_sync.py](src/dstack/_internal/server/background/pipeline_tasks/service_router_worker_sync.py)
- [src/dstack/_internal/server/services/jobs/configurators/base.py](src/dstack/_internal/server/services/jobs/configurators/base.py)
- [src/dstack/_internal/server/services/jobs/configurators/dev.py](src/dstack/_internal/server/services/jobs/configurators/dev.py)
- [src/dstack/_internal/server/services/jobs/configurators/service.py](src/dstack/_internal/server/services/jobs/configurators/service.py)
- [src/dstack/_internal/server/services/jobs/configurators/task.py](src/dstack/_internal/server/services/jobs/configurators/task.py)
- [src/dstack/_internal/server/services/proxy/services/service_proxy.py](src/dstack/_internal/server/services/proxy/services/service_proxy.py)
- [src/dstack/_internal/server/services/runs/__init__.py](src/dstack/_internal/server/services/runs/__init__.py)
- [src/dstack/_internal/server/services/runs/replicas.py](src/dstack/_internal/server/services/runs/replicas.py)
- [src/dstack/_internal/server/services/runs/service_router_worker_sync.py](src/dstack/_internal/server/services/runs/service_router_worker_sync.py)
- [src/dstack/_internal/server/services/runs/spec.py](src/dstack/_internal/server/services/runs/spec.py)
- [src/dstack/api/_public/runs.py](src/dstack/api/_public/runs.py)
- [src/tests/_internal/cli/services/configurators/test_run.py](src/tests/_internal/cli/services/configurators/test_run.py)
- [src/tests/_internal/core/models/test_configurations.py](src/tests/_internal/core/models/test_configurations.py)
- [src/tests/_internal/server/background/pipeline_tasks/test_running_jobs.py](src/tests/_internal/server/background/pipeline_tasks/test_running_jobs.py)
- [src/tests/_internal/server/background/pipeline_tasks/test_submitted_jobs.py](src/tests/_internal/server/background/pipeline_tasks/test_submitted_jobs.py)
- [src/tests/_internal/server/background/pipeline_tasks/test_terminating_jobs.py](src/tests/_internal/server/background/pipeline_tasks/test_terminating_jobs.py)
- [src/tests/_internal/server/routers/test_runs.py](src/tests/_internal/server/routers/test_runs.py)
- [src/tests/_internal/server/services/jobs/configurators/test_service.py](src/tests/_internal/server/services/jobs/configurators/test_service.py)
- [src/tests/_internal/server/services/jobs/configurators/test_task.py](src/tests/_internal/server/services/jobs/configurators/test_task.py)
- [src/tests/_internal/server/services/runs/test_spec.py](src/tests/_internal/server/services/runs/test_spec.py)

</details>



Jobs are the fundamental units of execution within dstack. When a [Runs](#6.1) is submitted, dstack creates one or more Jobs to execute the workload. Each Job represents a single task running on a specific instance, with its own lifecycle, resource allocation, and execution state.

## Overview

A Job is derived from a Run configuration and defines the actual execution on a single instance. For distributed workloads (multi-node training), a Run creates multiple Jobs that coordinate as a cluster.

### Code Entity Relationship

The following diagram bridges the conceptual "Job" with the specific models used in the Python codebase.

```mermaid
graph TB
    RunModel["RunModel<br/>(sqlalchemy)"]
    JobModel["JobModel<br/>(sqlalchemy)"]
    JobSubmission["JobSubmission<br/>(pydantic)"]
    
    JobSpec["JobSpec<br/>(pydantic)"]
    JobProvisioningData["JobProvisioningData<br/>(pydantic)"]
    JobRuntimeData["JobRuntimeData<br/>(pydantic)"]
    
    RunModel -->|"has many"| JobModel
    JobModel -->|"latest state"| JobSubmission
    
    JobSubmission --> JobSpec
    JobSubmission --> JobProvisioningData
    JobSubmission --> JobRuntimeData
```

**Sources:** [src/dstack/_internal/server/models.py:633-686](), [src/dstack/_internal/core/models/runs.py:358-393]()

## Job Specification

The `JobSpec` defines what a Job executes. It is generated by the server's configurator pipeline and contains all details needed by the [Runner Architecture](#4.1) and [Shim Architecture](#4.3).

### Key Components

| Field | Type | Description |
|-------|------|-------------|
| `job_name` | `str` | Unique identifier: `{run_name}-{job_num}-{replica_num}` [src/dstack/_internal/server/services/jobs/configurators/base.py:172-172]() |
| `replica_num` | `int` | Replica index for services (0 for single-replica runs) |
| `job_num` | `int` | Node index within a replica (0 for master, 1+ for workers) |
| `commands` | `List[str]` | Shell commands to execute |
| `image_name` | `str` | Docker image to use |
| `requirements` | `Requirements` | Resource requirements (CPU, memory, GPU) |
| `volumes` | `List[MountPoint]` | Volume mount points [src/dstack/_internal/core/models/runs.py:277-277]() |
| `probes` | `List[ProbeSpec]` | Health check probes for services [src/dstack/_internal/core/models/runs.py:285-285]() |

**Sources:** [src/dstack/_internal/core/models/runs.py:248-285](), [src/dstack/_internal/server/services/jobs/configurators/base.py:163-200]()

### Job Configurators

`JobSpec` objects are created by `JobConfigurator` subclasses. These convert high-level `RunConfiguration` (Dev-Environments, Tasks, or Services) into low-level job instructions.

*   **`TaskConfigurator`**: Handles multi-node task logic and MPI/distributed environment variables.
*   **`ServiceConfigurator`**: Sets up replicas, probes, and router environment variables.
*   **`DevEnvironmentConfigurator`**: Configures IDEs (VS Code, Jupyter), inactivity timeouts, and persistent volumes.

**Sources:** [src/dstack/_internal/server/services/jobs/configurators/base.py:97-116](), [src/dstack/_internal/server/services/jobs/configurators/task.py:1-50](), [src/dstack/_internal/server/services/jobs/configurators/service.py:1-50]()

## Job Lifecycle and State Management

Jobs progress through a state machine managed by background [Job Processing Pipeline](#2.4).

### State Machine

```mermaid
stateDiagram-v2
    [*] --> SUBMITTED
    SUBMITTED --> PROVISIONING: Instance assigned
    PROVISIONING --> PULLING: Shim connected
    PULLING --> RUNNING: Container started
    RUNNING --> TERMINATING: Completion/Failure/Stop
    TERMINATING --> TERMINATED: User stopped
    TERMINATING --> FAILED: Error
    TERMINATING --> DONE: Success
```

**Sources:** [src/dstack/_internal/core/models/runs.py:62-71]()

### Pipeline Tasks

Three primary background tasks drive the job lifecycle:

1.  **`JobSubmittedPipeline`**: 
    *   Fetches jobs in `SUBMITTED` state.
    *   Finds or creates an `InstanceModel`.
    *   Assigns `JobProvisioningData`.
    *   **Source:** [src/dstack/_internal/server/background/pipeline_tasks/jobs_submitted.py:155-210]()
2.  **`JobRunningPipeline`**:
    *   Monitors `PROVISIONING`, `PULLING`, and `RUNNING` jobs.
    *   Communicates with the `dstack-shim` to submit tasks and track container status.
    *   Updates `JobRuntimeData` (ports, network mode).
    *   **Source:** [src/dstack/_internal/server/background/pipeline_tasks/jobs_running.py:138-193]()
3.  **`JobTerminatingPipeline`**:
    *   Handles cleanup for jobs in `TERMINATING`.
    *   Detaches volumes and stops the [Runner Architecture](#4.1).
    *   **Source:** [src/dstack/_internal/server/background/pipeline_tasks/jobs_terminating.py:91-147]()

## Multi-Node and Distributed Training

For multi-node tasks, dstack uses a "Master-Worker" pattern where the master job (index 0) acts as the coordination point.

### Environment Variables for Coordination

The configurator injects several `DSTACK_*` variables to facilitate distributed setup (e.g., for `torchrun` or `MPI`):

| Variable | Source Logic |
|----------|--------------|
| `DSTACK_MASTER_NODE_IP` | IP of the master job (job_num=0) [src/dstack/_internal/server/services/jobs/configurators/base.py:313-313]() |
| `DSTACK_NODE_RANK` | The index of the current node [src/dstack/_internal/server/services/jobs/configurators/base.py:312-312]() |
| `DSTACK_NODES_NUM` | Total nodes in the replica group [src/dstack/_internal/server/services/jobs/configurators/base.py:311-311]() |
| `DSTACK_GPUS_PER_NODE` | Number of GPUs allocated to each node [src/dstack/_internal/server/services/jobs/configurators/base.py:316-316]() |

**Sources:** [src/dstack/_internal/server/services/jobs/configurators/base.py:270-328]()

## Job Termination Reasons

The `JobTerminationReason` enum provides granular detail on why a job ended, which is used to decide if a [Runs](#6.1) should be retried.

### Common Reasons and Status Mapping

| Reason | Final Status | Retry Event |
|--------|--------------|-------------|
| `FAILED_TO_START_DUE_TO_NO_CAPACITY` | `FAILED` | `NO_CAPACITY` |
| `INTERRUPTED_BY_NO_CAPACITY` | `FAILED` | `INTERRUPTION` |
| `INSTANCE_UNREACHABLE` | `FAILED` | `ERROR` |
| `DONE_BY_RUNNER` | `DONE` | `None` |
| `CONTAINER_EXITED_WITH_ERROR` | `FAILED` | `ERROR` |
| `MAX_DURATION_EXCEEDED` | `TERMINATED` | `None` |

**Sources:** [src/dstack/_internal/core/models/runs.py:134-183](), [src/dstack/_internal/core/models/runs.py:185-202]()

## Data Models

### JobProvisioningData
Contains the hardware and network context established during the `SUBMITTED` -> `PROVISIONING` transition.
*   `instance_id`: Cloud provider ID or internal UUID.
*   `hostname`: The IP or DNS name of the instance.
*   `backend`: The provider type (e.g., `aws`, `gcp`).
*   **Source:** [src/dstack/_internal/core/models/runs.py:287-319]()

### JobRuntimeData
Contains dynamic information populated once the container starts on the instance.
*   `ports`: Map of container ports to host-assigned ports.
*   `network_mode`: `HOST` or `BRIDGE`.
*   `gpu`: Specific GPU device indices allocated to the container.
*   **Source:** [src/dstack/_internal/core/models/runs.py:321-346]()

### JobSubmission
Wraps the spec, provisioning data, and runtime data. A `JobModel` can have multiple submissions if it is retried.
*   **Source:** [src/dstack/_internal/core/models/runs.py:358-389]()

---

# Page: Fleets

# Fleets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/types/fleet.d.ts](frontend/src/types/fleet.d.ts)
- [src/dstack/_internal/cli/commands/fleet.py](src/dstack/_internal/cli/commands/fleet.py)
- [src/dstack/_internal/cli/commands/run.py](src/dstack/_internal/cli/commands/run.py)
- [src/dstack/_internal/cli/commands/volume.py](src/dstack/_internal/cli/commands/volume.py)
- [src/dstack/_internal/cli/utils/fleet.py](src/dstack/_internal/cli/utils/fleet.py)
- [src/dstack/_internal/core/models/common.py](src/dstack/_internal/core/models/common.py)
- [src/dstack/_internal/core/models/fleets.py](src/dstack/_internal/core/models/fleets.py)
- [src/dstack/_internal/core/models/profiles.py](src/dstack/_internal/core/models/profiles.py)
- [src/dstack/_internal/core/models/resources.py](src/dstack/_internal/core/models/resources.py)
- [src/dstack/_internal/server/background/pipeline_tasks/compute_groups.py](src/dstack/_internal/server/background/pipeline_tasks/compute_groups.py)
- [src/dstack/_internal/server/background/pipeline_tasks/fleets.py](src/dstack/_internal/server/background/pipeline_tasks/fleets.py)
- [src/dstack/_internal/server/background/pipeline_tasks/instances/common.py](src/dstack/_internal/server/background/pipeline_tasks/instances/common.py)
- [src/dstack/_internal/server/background/pipeline_tasks/placement_groups.py](src/dstack/_internal/server/background/pipeline_tasks/placement_groups.py)
- [src/dstack/_internal/server/background/pipeline_tasks/volumes.py](src/dstack/_internal/server/background/pipeline_tasks/volumes.py)
- [src/dstack/_internal/server/services/fleets.py](src/dstack/_internal/server/services/fleets.py)
- [src/dstack/_internal/server/services/instances.py](src/dstack/_internal/server/services/instances.py)
- [src/tests/_internal/cli/utils/test_fleet.py](src/tests/_internal/cli/utils/test_fleet.py)
- [src/tests/_internal/core/models/test_common.py](src/tests/_internal/core/models/test_common.py)
- [src/tests/_internal/core/models/test_resources.py](src/tests/_internal/core/models/test_resources.py)
- [src/tests/_internal/server/background/pipeline_tasks/test_fleets.py](src/tests/_internal/server/background/pipeline_tasks/test_fleets.py)
- [src/tests/_internal/server/routers/test_fleets.py](src/tests/_internal/server/routers/test_fleets.py)
- [src/tests/_internal/server/services/test_instances.py](src/tests/_internal/server/services/test_instances.py)

</details>



Fleets are a core resource type in `dstack` that manage groups of computational instances. They provide a way to create, configure, and manage multiple instances as a cohesive unit, supporting both dynamic cloud provisioning and static SSH host integration.

## Fleet Architecture

Fleets function as a resource abstraction layer. A fleet consists of a `FleetSpec` and a collection of `InstanceModel` entities provisioned according to that configuration.

```mermaid
graph TD
    subgraph "Fleet Architecture"
        FleetModel["FleetModel (DB)"]
        InstanceModel["InstanceModel (DB)"]
        
        FleetModel -->|"contains"| InstanceModel
        
        subgraph "Fleet Configuration"
            FleetSpec["FleetSpec"]
            FleetConfiguration["FleetConfiguration"]
            
            FleetSpec -->|"contains"| FleetConfiguration
            FleetModel -->|"represented by"| FleetSpec
        end
        
        subgraph "Backend Types"
            CloudBackends["AWS, GCP, Azure, etc."]
            RemoteBackend["SSH (REMOTE)"]
            
            InstanceModel -->|"managed by"| CloudBackends
            InstanceModel -->|"managed by"| RemoteBackend
        end
    end
```

Sources: [src/dstack/_internal/core/models/fleets.py:247-308](), [src/dstack/_internal/server/models.py:59-60]()

### Core Fleet Models

A fleet is defined by several nested data structures that handle configuration and state:

| Class | Description |
| :--- | :--- |
| `FleetModel` | SQLAlchemy model representing the fleet in the database. [src/dstack/_internal/server/models.py:59-60]() |
| `FleetSpec` | The complete specification including configuration and merged profiles. [src/dstack/_internal/core/models/fleets.py:247-265]() |
| `FleetConfiguration` | User-provided YAML configuration (nodes, resources, backends). [src/dstack/_internal/core/models/fleets.py:167-245]() |
| `FleetStatus` | Enum for lifecycle states: `SUBMITTED`, `ACTIVE`, `TERMINATING`, `TERMINATED`, `FAILED`. [src/dstack/_internal/core/models/fleets.py:34-41]() |

```mermaid
classDiagram
    class FleetModel {
        +UUID id
        +String name
        +FleetStatus status
        +DateTime last_processed_at
        +UUID lock_token
    }
    
    class FleetSpec {
        +FleetConfiguration configuration
        +Profile profile
        +Profile merged_profile
    }
    
    class FleetConfiguration {
        +FleetNodesSpec nodes
        +ResourcesSpec resources
        +List~BackendType~ backends
        +SSHParams ssh_config
        +InstanceGroupPlacement placement
    }
    
    class FleetNodesSpec {
        +int min
        +int target
        +int max
    }
    
    FleetModel --|> FleetSpec : serializes to
    FleetSpec --|> FleetConfiguration : contains
    FleetConfiguration --|> FleetNodesSpec : defines scaling
```

Sources: [src/dstack/_internal/core/models/fleets.py:34-41](), [src/dstack/_internal/core/models/fleets.py:150-190](), [src/dstack/_internal/server/models.py:59-60]()

## Fleet Types

### Standard (Cloud) Fleets
Standard fleets dynamically provision instances from supported cloud backends. The number of instances is controlled by `FleetNodesSpec` [src/dstack/_internal/core/models/fleets.py:150-190]().

- **Scaling**: `min` defines the floor, `target` is the initial goal, and `max` is the ceiling.
- **Placement**: `InstanceGroupPlacement` [src/dstack/_internal/core/models/fleets.py:44-47]() determines if nodes should be spread (`ANY`) or co-located (`CLUSTER`).

### SSH Fleets
SSH fleets (referenced as `REMOTE` backend in code) manage a fixed set of pre-existing hosts.

- **Configuration**: Uses `SSHParams` [src/dstack/_internal/core/models/fleets.py:108-148]() which contains a list of `SSHHostParams`.
- **Blocks**: SSH hosts can be split into `blocks` [src/dstack/_internal/core/models/fleets.py:82-93](). This allows `dstack` to treat one large physical server as multiple logical instances for job scheduling.

## Fleet Lifecycle and Consolidation

The `FleetPipeline` is a background task system that reconciles the desired state of fleets with the actual state of instances.

```mermaid
graph LR
    subgraph "FleetPipeline src/dstack/_internal/server/background/pipeline_tasks/fleets.py"
        Fetcher["FleetFetcher"] -->|"locks & fetches"| Queue["asyncio.Queue"]
        Queue --> Worker["FleetWorker"]
        Worker -->|"reconciles"| DB[("Database")]
    end
```

Sources: [src/dstack/_internal/server/background/pipeline_tasks/fleets.py:66-123]()

### The Consolidation Process
The `FleetWorker` performs consolidation in its `_process_item` method:

1. **Reconciliation**: Compares `fleet_model.nodes.min` and `fleet_model.nodes.target` with the count of active `InstanceModel` entries.
2. **Scaling Up**: If active instances < target, it creates new `InstanceModel` entries in `InstanceStatus.SUBMITTED`. [src/dstack/_internal/server/background/pipeline_tasks/fleets.py:310-380]()
3. **Scaling Down**: If active instances > max, or if instances are idle and the fleet is terminating, it marks instances for termination.
4. **SSH Reconciliation**: For SSH fleets, it ensures each host defined in `SSHParams` has a corresponding `InstanceModel`. Unlike cloud fleets, SSH fleets do not "scale" dynamically; they reconcile to the fixed list of hosts. [src/dstack/_internal/server/background/pipeline_tasks/fleets.py:191-210]()

Sources: [src/dstack/_internal/server/background/pipeline_tasks/fleets.py:238-300](), [src/dstack/_internal/server/services/fleets.py:105-127]()

## Fleet Apply Lifecycle

When a user runs `dstack apply` for a fleet, the following flow occurs:

1. **Planning**: `FleetsService.get_plan` calculates the `ModelDiff` between the existing fleet and the new configuration. [src/dstack/_internal/server/services/fleets.py:400-450]()
2. **Apply**: `FleetsService.apply_plan` executes the changes.
    - If `ApplyAction.CREATE`, it creates a new `FleetModel`. [src/dstack/_internal/core/models/common.py:136-138]()
    - If `ApplyAction.UPDATE`, it updates the existing model and triggers the `FleetPipeline` to reconcile instances. [src/dstack/_internal/core/models/common.py:139-141]()
3. **Event Emission**: Status changes (e.g., `ACTIVE` -> `TERMINATING`) trigger `emit_fleet_status_change_event`. [src/dstack/_internal/server/services/fleets.py:129-145]()

Sources: [src/dstack/_internal/server/services/fleets.py:310-380](), [src/dstack/_internal/server/services/fleets.py:105-127]()

## Instance Selection and Placement

For cloud fleets, instance selection is handled by `offers_services`. The fleet configuration requirements (GPU, CPU, RAM) are translated into queries against the `InstanceOffer` catalog.

- **Placement Groups**: If `InstanceGroupPlacement.CLUSTER` is requested, the system attempts to provision all instances within a `PlacementGroupModel`. [src/dstack/_internal/server/background/pipeline_tasks/fleets.py:40]()
- **Blocks Configuration**: The `blocks` parameter in `FleetConfiguration` allows partitioning instances. For example, an 8-GPU node with `blocks: 8` will be represented as 8 logical instances, each with 1 GPU. [src/dstack/_internal/core/models/fleets.py:228-238]()

Sources: [src/dstack/_internal/core/models/fleets.py:44-47](), [src/dstack/_internal/server/services/offers.py:62-63]()

## CLI Interaction

The `FleetCommand` in the CLI provides the user interface for managing these resources.

- **List**: `dstack fleet list` calls `FleetsAPIClient.list`. [src/dstack/_internal/cli/commands/fleet.py:98-113]()
- **Delete**: `dstack fleet delete` can delete an entire fleet or specific instances by `instance_num`. [src/dstack/_internal/cli/commands/fleet.py:117-154]()
- **Table Formatting**: The CLI uses `get_fleets_table` to render a nested view of fleets and their constituent instances, including backend, region, and spot status. [src/dstack/_internal/cli/utils/fleet.py:23-137]()

Sources: [src/dstack/_internal/cli/commands/fleet.py:21-24](), [src/dstack/_internal/cli/utils/fleet.py:18-21]()

---

# Page: Volumes

# Volumes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mkdocs/docs/reference/dstack.yml/volume.md](mkdocs/docs/reference/dstack.yml/volume.md)
- [pyproject.toml](pyproject.toml)
- [scripts/docs/gen_schema_reference.py](scripts/docs/gen_schema_reference.py)
- [scripts/merge_kubeconfigs.sh](scripts/merge_kubeconfigs.sh)
- [src/dstack/_internal/core/backends/kubernetes/api_client.py](src/dstack/_internal/core/backends/kubernetes/api_client.py)
- [src/dstack/_internal/core/backends/kubernetes/configurator.py](src/dstack/_internal/core/backends/kubernetes/configurator.py)
- [src/dstack/_internal/core/backends/kubernetes/models.py](src/dstack/_internal/core/backends/kubernetes/models.py)
- [src/dstack/_internal/core/backends/kubernetes/utils.py](src/dstack/_internal/core/backends/kubernetes/utils.py)
- [src/dstack/_internal/core/compatibility/fleets.py](src/dstack/_internal/core/compatibility/fleets.py)
- [src/dstack/_internal/core/compatibility/gateways.py](src/dstack/_internal/core/compatibility/gateways.py)
- [src/dstack/_internal/core/compatibility/volumes.py](src/dstack/_internal/core/compatibility/volumes.py)
- [src/dstack/_internal/core/models/volumes.py](src/dstack/_internal/core/models/volumes.py)
- [src/dstack/_internal/server/routers/volumes.py](src/dstack/_internal/server/routers/volumes.py)
- [src/dstack/_internal/server/services/volumes.py](src/dstack/_internal/server/services/volumes.py)
- [src/tests/_internal/core/backends/kubernetes/test_configurator.py](src/tests/_internal/core/backends/kubernetes/test_configurator.py)
- [src/tests/_internal/core/backends/kubernetes/test_utils.py](src/tests/_internal/core/backends/kubernetes/test_utils.py)
- [src/tests/_internal/server/routers/test_volumes.py](src/tests/_internal/server/routers/test_volumes.py)

</details>



Volumes in dstack enable data persistence between runs of dev environments, tasks, and services. They allow users to maintain state and data across different run instances without manual data management.

## Types of Volumes

dstack supports two types of volumes:

1.  **Network volumes** - Provisioned through cloud backends (EBS, GCP PD) or Kubernetes PVCs and mounted to specific container directories. Ideal for persistent storage across runs.
2.  **Instance volumes** - Bind directories on the host instance to container directories. Useful as a cache for cloud fleets or for persistent storage with SSH fleets.

```mermaid
graph TD
    subgraph "Volume Types"
        NetworkVol["Network Volumes"]
        InstanceVol["Instance Volumes"]
    end
    
    subgraph "Backend Support"
        AWS["AWS"]
        GCP["GCP"]
        RunPod["RunPod"]
        K8s["Kubernetes"]
        OtherBackends["Other Backends"]
    end
    
    subgraph "Usage"
        DevEnv["Dev Environment"]
        Task["Task"]
        Service["Service"]
    end
    
    NetworkVol -->|"supported by"| AWS
    NetworkVol -->|"supported by"| GCP
    NetworkVol -->|"supported by"| RunPod
    NetworkVol -->|"supported by"| K8s
    
    InstanceVol -->|"supported by"| AWS
    InstanceVol -->|"supported by"| GCP
    InstanceVol -->|"supported by"| OtherBackends
    
    NetworkVol -->|"attached to"| DevEnv
    NetworkVol -->|"attached to"| Task
    NetworkVol -->|"attached to"| Service
    
    InstanceVol -->|"mapped to"| DevEnv
    InstanceVol -->|"mapped to"| Task
    InstanceVol -->|"mapped to"| Service
```

Sources:
- `dstack/_internal/core/models/volumes.py:36-184`
- `dstack/_internal/core/backends/features.py:11`

## Network Volumes

Network volumes are provisioned through backend-specific cloud storage mechanisms or existing cluster resources and provide persistent storage that can be attached to runs.

### Supported Backends
Network volumes are supported by backends implementing `ComputeWithVolumeSupport` [src/dstack/_internal/core/backends/base/compute.py:10]():
- **AWS**: EBS volumes.
- **GCP**: Persistent Disks.
- **RunPod**: Network volumes.
- **Kubernetes**: PersistentVolumeClaims (PVCs).

### Volume Lifecycle
The lifecycle is managed via `VolumeStatus` [src/dstack/_internal/core/models/volumes.py:19-33]().

```mermaid
stateDiagram-v2
    [*] --> SUBMITTED: "User creates volume"
    SUBMITTED --> PROVISIONING: "Backend starts creation"
    PROVISIONING --> ACTIVE: "Volume ready (ACTIVE)"
    SUBMITTED --> FAILED: "Error in provisioning"
    PROVISIONING --> FAILED: "Error in provisioning"
    ACTIVE --> [*]: "Volume deleted"
    FAILED --> [*]: "Volume deleted"
```

Sources:
- `dstack/_internal/core/models/volumes.py:19-33`
- `dstack/_internal/server/services/volumes.py:54-72`

### Creating and Registering Volumes
Users can either create new volumes or register existing ones using `AnyVolumeConfiguration` [src/dstack/_internal/core/models/volumes.py:179-184]().

| Backend | New Volume Fields | Register Existing Fields |
| :--- | :--- | :--- |
| **AWS** | `size`, `region`, `availability_zone` | `volume_id` |
| **GCP** | `size`, `region`, `availability_zone` | `volume_id` |
| **Kubernetes** | `size`, `storage_class_name`, `access_modes` | `claim_name` |
| **RunPod** | `size`, `region` | `volume_id` |

Sources:
- `dstack/_internal/core/models/volumes.py:113-178`

## Kubernetes Volume Implementation

The Kubernetes backend handles volumes via `PersistentVolumeClaims`. It supports both dynamic provisioning and the use of existing claims.

### Configuration
The `KubernetesVolumeConfiguration` [src/dstack/_internal/core/models/volumes.py:137-173]() includes:
- `claim_name`: If provided, dstack attaches to an existing PVC.
- `storage_class_name`: Used when creating a new PVC.
- `read_only`: Enforces read-only mounting [src/dstack/_internal/core/models/volumes.py:170-172]().

### Compatibility Layer
To ensure backward compatibility with older servers, `get_volume_spec_excludes` [src/dstack/_internal/core/compatibility/volumes.py:9-17]() strips new fields like `read_only` if they are set to default values before sending requests to the server.

Sources:
- `dstack/_internal/core/models/volumes.py:137-178`
- `dstack/_internal/core/compatibility/volumes.py:1-43`

## Data Models and Code Entities

The relationship between the database models, API schemas, and backend configurations is centralized in `volumes.py`.

```mermaid
classDiagram
    class VolumeModel {
        id: UUID
        name: String
        project_id: UUID
        status: VolumeStatus
        configuration: JSON
    }
    class Volume {
        id: UUID
        name: str
        status: VolumeStatus
        configuration: AnyVolumeConfiguration
    }
    class VolumeAttachmentModel {
        volume_id: UUID
        instance_id: UUID
    }
    class VolumeService {
        list_volumes()
        create_volume()
        delete_volume()
    }

    VolumeModel "1" -- "*" VolumeAttachmentModel : attachments
    VolumeService ..> VolumeModel : manages
    Volume ..> VolumeModel : serializes from
```

Sources:
- `dstack/_internal/server/models.py:35-36` (VolumeModel, VolumeAttachmentModel)
- `dstack/_internal/server/services/volumes.py:1-294` (VolumeService logic)
- `dstack/_internal/core/models/volumes.py:214-255` (Volume core model)

## Volume Management Logic

### Listing Volumes
The `list_volumes` function [src/dstack/_internal/server/services/volumes.py:104-131]() supports filtering by project and pagination using `prev_created_at` and `prev_id`. It performs a joined load on `attachments`, `instance`, and `fleet` to provide a complete view of volume usage [src/dstack/_internal/server/services/volumes.py:176-180]().

### Deletion and Cleanup
Volumes can be deleted manually or automatically.
- **Manual**: `delete_volume` [src/dstack/_internal/server/services/volumes.py:244]() marks the volume as deleted in the DB and triggers backend resource removal.
- **Auto-cleanup**: Managed via `auto_cleanup_duration` [src/dstack/_internal/core/models/volumes.py:49-58](). This defines the time to wait after a volume is no longer used by any job before it is deleted.

Sources:
- `dstack/_internal/server/services/volumes.py:104-183`
- `dstack/_internal/core/models/volumes.py:49-58`

## Backend Abstraction

Backends supporting volumes must implement `ComputeWithVolumeSupport`. The `BACKENDS_WITH_VOLUMES_SUPPORT` list [src/dstack/_internal/core/backends/features.py:11]() is used by the server to validate if a requested volume backend is available.

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserReq["User requests Volume"]
    end

    subgraph "Code Entity Space"
        VS["volumes.py:create_volume"]
        AV["volumes.py:AnyVolumeConfiguration"]
        KVC["volumes.py:KubernetesVolumeConfiguration"]
        KBC["configurator.py:KubernetesConfigurator"]
    end

    UserReq --> VS
    VS --> AV
    AV -- "backend=='kubernetes'" --> KVC
    KVC --> KBC
```

Sources:
- `dstack/_internal/server/services/volumes.py:1-50`
- `dstack/_internal/core/backends/kubernetes/configurator.py:24-92`
- `dstack/_internal/core/models/volumes.py:179-184`

## Limitations and Constraints

1.  **Regional Boundaries**: Cloud network volumes (EBS, PD) are strictly tied to the region and availability zone defined in their configuration [src/dstack/_internal/core/models/volumes.py:92-101]().
2.  **Instance Volumes**: Supported by VM-based backends but not by RunPod, VastAI, or Kubernetes [docs/docs/concepts/volumes.md:224-314]().
3.  **Read-Only Enforcements**: Specifically supported in `KubernetesVolumeConfiguration` [src/dstack/_internal/core/models/volumes.py:170-172]().

Sources:
- `dstack/_internal/core/models/volumes.py:92-172`
- `dstack/_internal/core/compatibility/volumes.py:36-41`

---

# Page: Gateways

# Gateways

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mkdocs/docs/concepts/gateways.md](mkdocs/docs/concepts/gateways.md)
- [src/dstack/_internal/cli/commands/gateway.py](src/dstack/_internal/cli/commands/gateway.py)
- [src/dstack/_internal/cli/utils/gateway.py](src/dstack/_internal/cli/utils/gateway.py)
- [src/dstack/_internal/core/models/gateways.py](src/dstack/_internal/core/models/gateways.py)
- [src/dstack/_internal/server/compatibility/gateways.py](src/dstack/_internal/server/compatibility/gateways.py)
- [src/dstack/_internal/server/models.py](src/dstack/_internal/server/models.py)
- [src/dstack/_internal/server/routers/gateways.py](src/dstack/_internal/server/routers/gateways.py)
- [src/dstack/_internal/server/schemas/gateways.py](src/dstack/_internal/server/schemas/gateways.py)
- [src/dstack/_internal/server/services/gateways/__init__.py](src/dstack/_internal/server/services/gateways/__init__.py)
- [src/dstack/_internal/server/services/gateways/connection.py](src/dstack/_internal/server/services/gateways/connection.py)
- [src/dstack/_internal/server/services/gateways/pool.py](src/dstack/_internal/server/services/gateways/pool.py)
- [src/dstack/_internal/server/services/jobs/__init__.py](src/dstack/_internal/server/services/jobs/__init__.py)
- [src/dstack/_internal/server/testing/common.py](src/dstack/_internal/server/testing/common.py)
- [src/dstack/_internal/utils/path.py](src/dstack/_internal/utils/path.py)
- [src/dstack/api/server/_gateways.py](src/dstack/api/server/_gateways.py)
- [src/tests/_internal/server/compatibility/test_gateways.py](src/tests/_internal/server/compatibility/test_gateways.py)
- [src/tests/_internal/server/routers/test_gateways.py](src/tests/_internal/server/routers/test_gateways.py)
- [src/tests/_internal/utils/test_path.py](src/tests/_internal/utils/test_path.py)

</details>



Gateways provide secure HTTPS endpoints for [services](6.1) with custom domains, enabling features like load balancing, auto-scaling, and rate limiting. A gateway consists of one or more cloud instances acting as reverse proxies, routing traffic to service replicas and handling SSL termination.

## Gateway Configuration

Gateways are defined using YAML configuration. The configuration specifies the cloud backend, region, wildcard domain, and SSL certificate settings.

### Configuration Properties

| Property | Type | Description |
|----------|------|-------------|
| `type` | string | Must be `gateway` |
| `name` | string | Optional gateway name (generated if not specified) |
| `backend` | string | Cloud backend to use (e.g., `aws`, `gcp`, `azure`) |
| `region` | string | Region where the gateway instance will be deployed |
| `instance_type`| string | Optional backend-specific instance type |
| `domain` | string | Wildcard domain name for the gateway (e.g., `example.com`) |
| `public_ip` | boolean | Whether to allocate a public IP address (default: `true`) |
| `certificate` | object | SSL certificate configuration (defaults to `lets-encrypt`) |
| `replicas` | integer | Number of gateway replicas (default: 1, max: 3) |
| `default` | boolean | Whether this is the default gateway for the project |

Example configuration:

```yaml
type: gateway
name: my-gateway
backend: aws
region: us-west-2
domain: example.com
replicas: 2
```

Sources: [src/dstack/_internal/core/models/gateways.py:59-121](), [src/dstack/_internal/server/services/gateways/__init__.py:144-151]()

### Certificate Configuration

Gateways support two certificate types for SSL termination:

**Let's Encrypt** (default): Automatically issues and renews certificates.
```yaml
certificate:
  type: lets-encrypt
```

**AWS Certificate Manager (ACM)**: For AWS backends, using an existing wildcard certificate ARN.
```yaml
certificate:
  type: acm
  arn: arn:aws:acm:region:account:certificate/id
```

Sources: [src/dstack/_internal/core/models/gateways.py:32-58]()

## Architecture and Data Models

### Gateway Entity Relationships

The system uses `GatewayModel` to persist the high-level resource and `GatewayComputeModel` to track the underlying cloud instances (replicas).

```mermaid
classDiagram
    class GatewayModel {
        +uuid id
        +str name
        +GatewayStatus status
        +str wildcard_domain
        +bool is_default
        +JSON configuration
    }
    class GatewayComputeModel {
        +uuid id
        +uuid gateway_id
        +uuid backend_id
        +str instance_id
        +str ip_address
        +GatewayReplicaStatus status
        +int replica_num
    }
    class ProjectModel {
        +uuid id
        +uuid default_gateway_id
    }
    GatewayModel "1" *-- "many" GatewayComputeModel : has replicas
    ProjectModel "1" o-- "0..1" GatewayModel : default_gateway
```

Sources: [src/dstack/_internal/server/models.py:1086-1144](), [src/dstack/_internal/server/models.py:1147-1200]()

### Gateway Lifecycle States

Gateways and their replicas transition through states to coordinate provisioning and health.

| State (`GatewayStatus`) | Description |
|-------|-------------|
| `SUBMITTED` | Resource created in DB, waiting for background worker |
| `PROVISIONING` | Cloud instances are being created or configured |
| `RUNNING` | Gateway is operational and serving traffic |
| `FAILED` | Terminal error state during provisioning |

Sources: [src/dstack/_internal/core/models/gateways.py:17-30](), [src/dstack/_internal/server/services/gateways/__init__.py:96-115]()

## Provisioning and Multi-Replica Support

### Multi-Replica Gateways
Starting from version 0.20.25, `dstack` supports multi-replica gateways for high availability. The server manages a pool of `GatewayComputeModel` records, each representing a single instance.

```mermaid
sequenceDiagram
    participant User
    participant API as "FastAPI: apply_plan"
    participant Service as "gateways.apply_plan"
    participant DB as "SQLAlchemy / DB"
    participant BG as "Background Pipeline"

    User->>API: dstack apply (gateway)
    API->>Service: apply_plan(GatewayPlan)
    Service->>DB: Create/Update GatewayModel
    Service->>DB: Create GatewayComputeModel (per replica)
    Service-->>User: Gateway (SUBMITTED)
    
    loop Every Tick
        BG->>DB: Fetch SUBMITTED GatewayComputeModel
        BG->>BG: Provision Cloud Instance
        BG->>BG: Install Gateway Wheel & Config
        BG->>DB: Update status to RUNNING
    end
```

Sources: [src/dstack/_internal/server/services/gateways/__init__.py:448-523](), [src/dstack/_internal/server/services/gateways/__init__.py:187-211]()

### Connection Management
The server communicates with gateway instances over SSH tunnels. The `GatewayConnection` class manages these tunnels and provides a `GatewayClient` to interact with the proxy software running on the gateway.

- **Local Tunnel**: Used for gateway management (registering services, collecting stats).
- **Reverse Tunnel**: Used by the gateway to authorize `dstack` tokens against the server.

Sources: [src/dstack/_internal/server/services/gateways/connection.py:29-70](), [src/dstack/_internal/server/services/gateways/connection.py:88-105]()

## Service Integration

### Traffic Flow and DNS
When a service is published via a gateway, traffic flows as follows:
1. User accesses `https://<run_name>.<gateway_domain>/`.
2. DNS resolves the wildcard domain to the gateway replica IP(s) or a load balancer hostname.
3. The gateway terminates HTTPS and routes traffic to the service replica.

Sources: [src/dstack/_internal/cli/utils/gateway.py:86-98](), [src/dstack/_internal/utils/common.py:85-88]()

### Stats and Scaling
The gateway collects metrics (Requests Per Second) for every active service. The server periodically calls `try_collect_stats()` on each `GatewayConnection` to fetch these metrics, which are then used by the `RPSAutoscaler` to scale service replicas.

Sources: [src/dstack/_internal/server/services/gateways/connection.py:112-127](), [src/dstack/_internal/proxy/gateway/const.py:53-54]()

## Management Operations

### CLI Usage
The `dstack gateway` command group allows users to manage the gateway lifecycle.

```bash
dstack gateway list              # Lists gateways and their replica status
dstack gateway get <name> --json # Detailed gateway information
dstack gateway delete <name>     # Deletes gateway and underlying instances
dstack gateway set-default <name># Configures project default gateway
```

Sources: [src/dstack/_internal/cli/commands/gateway.py:33-103](), [src/dstack/_internal/cli/utils/gateway.py:59-139]()

### Backend Support Matrix
Gateways require backends that implement `ComputeWithGatewaySupport`.

| Backend Type | Public Gateway | Private Gateway |
|--------------|----------------|-----------------|
| AWS          | Supported      | Supported       |
| GCP          | Supported      | Supported       |
| Azure        | Supported      | Not Supported   |
| Others       | Not Supported  | Not Supported   |

Sources: [src/dstack/_internal/core/backends/features.py:21-24](), [src/dstack/_internal/server/services/gateways/__init__.py:21-24]()

## Data Flow: Server to Gateway

The following diagram illustrates how the server configures a gateway replica.

```mermaid
graph TD
    subgraph "dstack Server"
        GPool["gateway_connections_pool"]
        GConn["GatewayConnection"]
        GClient["GatewayClient (UDS)"]
    end

    subgraph "Gateway Instance"
        Proxy["Gateway Proxy Software"]
        SSHD["SSHD"]
    end

    GPool -->|get_or_add| GConn
    GConn -->|SSHTunnel| SSHD
    GConn -->|forwarded_socket| GClient
    GClient -->|HTTP over UDS| Proxy
    Proxy -->|Reverse Tunnel| GConn
```

Sources: [src/dstack/_internal/server/services/gateways/connection.py:52-68](), [src/dstack/_internal/server/services/gateways/pool.py:1-20]()

---

# Page: Service Scaling and Deployment

# Service Scaling and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contributing/AUTOSCALING.md](contributing/AUTOSCALING.md)
- [mkdocs/blog/posts/amd-pd-disaggregation.md](mkdocs/blog/posts/amd-pd-disaggregation.md)
- [mkdocs/blog/posts/nvidia-dynamo.md](mkdocs/blog/posts/nvidia-dynamo.md)
- [mkdocs/docs/concepts/services.md](mkdocs/docs/concepts/services.md)
- [mkdocs/docs/examples/clusters/nccl-rccl-tests.md](mkdocs/docs/examples/clusters/nccl-rccl-tests.md)
- [mkdocs/docs/examples/inference/dynamo.md](mkdocs/docs/examples/inference/dynamo.md)
- [mkdocs/docs/examples/inference/sglang.md](mkdocs/docs/examples/inference/sglang.md)
- [mkdocs/docs/examples/inference/vllm.md](mkdocs/docs/examples/inference/vllm.md)
- [src/dstack/_internal/proxy/gateway/app.py](src/dstack/_internal/proxy/gateway/app.py)
- [src/dstack/_internal/proxy/gateway/const.py](src/dstack/_internal/proxy/gateway/const.py)
- [src/dstack/_internal/proxy/gateway/deps.py](src/dstack/_internal/proxy/gateway/deps.py)
- [src/dstack/_internal/proxy/gateway/resources/nginx/00-log-format.conf](src/dstack/_internal/proxy/gateway/resources/nginx/00-log-format.conf)
- [src/dstack/_internal/proxy/gateway/resources/nginx/service.jinja2](src/dstack/_internal/proxy/gateway/resources/nginx/service.jinja2)
- [src/dstack/_internal/proxy/gateway/routers/registry.py](src/dstack/_internal/proxy/gateway/routers/registry.py)
- [src/dstack/_internal/proxy/gateway/schemas/registry.py](src/dstack/_internal/proxy/gateway/schemas/registry.py)
- [src/dstack/_internal/proxy/gateway/services/nginx.py](src/dstack/_internal/proxy/gateway/services/nginx.py)
- [src/dstack/_internal/proxy/gateway/services/registry.py](src/dstack/_internal/proxy/gateway/services/registry.py)
- [src/dstack/_internal/proxy/gateway/services/stats.py](src/dstack/_internal/proxy/gateway/services/stats.py)
- [src/dstack/_internal/proxy/lib/deps.py](src/dstack/_internal/proxy/lib/deps.py)
- [src/dstack/_internal/proxy/lib/models.py](src/dstack/_internal/proxy/lib/models.py)
- [src/dstack/_internal/proxy/lib/routers/model_proxy.py](src/dstack/_internal/proxy/lib/routers/model_proxy.py)
- [src/dstack/_internal/proxy/lib/services/service_connection.py](src/dstack/_internal/proxy/lib/services/service_connection.py)
- [src/dstack/_internal/proxy/lib/testing/common.py](src/dstack/_internal/proxy/lib/testing/common.py)
- [src/dstack/_internal/server/services/gateways/client.py](src/dstack/_internal/server/services/gateways/client.py)
- [src/dstack/_internal/server/services/proxy/deps.py](src/dstack/_internal/server/services/proxy/deps.py)
- [src/dstack/_internal/server/services/proxy/repo.py](src/dstack/_internal/server/services/proxy/repo.py)
- [src/dstack/_internal/server/services/proxy/routers/service_proxy.py](src/dstack/_internal/server/services/proxy/routers/service_proxy.py)
- [src/dstack/_internal/server/services/services/__init__.py](src/dstack/_internal/server/services/services/__init__.py)
- [src/dstack/_internal/server/services/services/autoscalers.py](src/dstack/_internal/server/services/services/autoscalers.py)
- [src/dstack/_internal/server/services/ssh.py](src/dstack/_internal/server/services/ssh.py)
- [src/tests/_internal/proxy/gateway/conftest.py](src/tests/_internal/proxy/gateway/conftest.py)
- [src/tests/_internal/proxy/gateway/routers/test_registry.py](src/tests/_internal/proxy/gateway/routers/test_registry.py)
- [src/tests/_internal/proxy/gateway/services/test_stats.py](src/tests/_internal/proxy/gateway/services/test_stats.py)
- [src/tests/_internal/proxy/gateway/test_app.py](src/tests/_internal/proxy/gateway/test_app.py)
- [src/tests/_internal/proxy/lib/routers/test_model_proxy.py](src/tests/_internal/proxy/lib/routers/test_model_proxy.py)
- [src/tests/_internal/server/services/proxy/routers/test_service_proxy.py](src/tests/_internal/server/services/proxy/routers/test_service_proxy.py)
- [src/tests/_internal/server/services/services/test_autoscalers.py](src/tests/_internal/server/services/services/test_autoscalers.py)

</details>



This page describes how `dstack` manages service scaling, rolling deployments, health probes, and authorization for the `service` run configuration type. It covers the interaction between the server's background tasks, the auto-scaling logic, and the proxy architecture used for both in-server and gateway modes.

## Overview

Services in `dstack` support dynamic scaling through replica management, zero-downtime rolling deployments, and HTTP-based health probes. The system architecture supports two primary routing modes:
1.  **In-server Proxy**: Used when no gateway is configured. Traffic flows through the `dstack` server.
2.  **Gateway Proxy**: Used for production deployments, supporting custom domains, HTTPS, and advanced load balancing via Nginx.

## Replica Configuration and Auto-scaling

### Scaling Models

Service scaling is governed by the `ScalingSpec` and `RPSAutoscaler`. Replicas can be fixed or dynamic based on Requests Per Second (RPS).

| Component | Role |
| :--- | :--- |
| `ManualScaler` | Maintains a fixed number of replicas within `min` and `max` bounds. |
| `RPSAutoscaler` | Calculates `desired_count` based on `rps / target`, respecting `scale_up_delay` and `scale_down_delay`. |
| `BaseServiceScaler` | Abstract base class for scaling implementations. |

Sources: [src/dstack/_internal/server/services/services/autoscalers.py:12-30](), [src/dstack/_internal/server/services/services/autoscalers.py:56-71]()

### Scaling Flow

The `process_runs` background task evaluates the desired state of every service run.

```mermaid
graph TD
    subgraph "Scaling Decision (process_runs)"
        A["Get Stats (PerWindowStats)"] --> B["Calculate desired_count via RPSAutoscaler"]
        B --> C{"desired > current?"}
        C -->|Yes| D["Scale Up: Create JobModel (SUBMITTED)"]
        C -->|No| E{"desired < current?"}
        E -->|Yes| F["Scale Down: Mark Job TERMINATING"]
    end
    
    subgraph "Entities"
        G["RPSAutoscaler.get_desired_count()"]
        H["process_runs.py"]
        I["JobModel"]
    end
    
    B --- G
    A --- H
    D --- I
```

Sources: [src/dstack/_internal/server/background/tasks/process_runs.py:1-50](), [src/dstack/_internal/server/services/services/autoscalers.py:73-108]()

## Proxy Architecture

`dstack` uses a unified proxy architecture where a `BaseProxyRepo` provides the metadata needed to route traffic to replicas.

### In-Server vs. Gateway Mode

1.  **ServerProxyRepo**: Reads directly from the `dstack` database via SQLAlchemy. It maps `JobModel` and `InstanceModel` to `Replica` objects.
2.  **GatewayProxyRepo**: A specialized repository used by the standalone gateway component.

### Service Connection Management

To reach replicas (which may be behind NAT or in private clouds), the proxy establishes SSH tunnels.

```mermaid
sequenceDiagram
    participant Proxy as ServerProxyRepo / Nginx
    participant Pool as ServiceConnectionPool
    participant Conn as ServiceConnection
    participant SSH as SSHTunnel
    participant Replica as Service Replica (Runner/Shim)

    Proxy->>Pool: get_or_add(replica)
    Pool->>Conn: __init__(replica)
    Conn->>SSH: aopen() (SSH Tunnel to app_port)
    SSH-->>Conn: Tunnel Established
    Conn-->>Pool: Connection Ready
    Pool-->>Proxy: ServiceClient (via Unix Socket)
```

Sources: [src/dstack/_internal/proxy/lib/services/service_connection.py:38-79](), [src/dstack/_internal/proxy/lib/services/service_connection.py:100-121](), [src/dstack/_internal/server/services/proxy/repo.py:38-45]()

## Gateway and Nginx Integration

When a gateway is used, `dstack` configures Nginx dynamically. The `Nginx` class in the gateway service renders configuration templates and manages process lifecycles.

### Service Registration

When a service is applied with a gateway, the server calls `GatewayClient.register_service`, which triggers the gateway to:
1.  Generate an Nginx site config using `service.jinja2`.
2.  Issue SSL certificates via Certbot if HTTPS is enabled.
3.  Allocate ports for model routers (e.g., SGLang, vLLM).

Sources: [src/dstack/_internal/server/services/gateways/client.py:37-51](), [src/dstack/_internal/proxy/gateway/services/nginx.py:88-106](), [src/dstack/_internal/proxy/gateway/services/registry.py:37-52]()

### Model Routers (PD Disaggregation)

For advanced AI deployments like Prefill-Decode (PD) disaggregation, the gateway manages specialized routers (e.g., SGLang's Shepherd Model Gateway).

```mermaid
graph LR
    Client["Client Request"] --> Nginx["Nginx (Gateway)"]
    Nginx --> Router["SGLang Router (SMG)"]
    Router --> P["Prefill Replicas"]
    Router --> D["Decode Replicas"]

    subgraph "Code Entities"
        N["Nginx.register()"]
        R["SGLangServiceRouterConfig"]
        W["ReplicaConfig (internal_ip)"]
    end

    Nginx --- N
    Router --- R
    P --- W
```

Sources: [src/dstack/_internal/proxy/gateway/services/nginx.py:114-152](), [src/dstack/_internal/core/models/routers.py:23-27]()

## Health Probes and Readiness

Health probes ensure traffic is only routed to healthy replicas.

*   **Probe Types**: Currently supports `http` probes.
*   **Logic**: The `process_running_jobs` task executes probes. A replica is marked "ready" after `ready_after` consecutive successes.
*   **Routing**: The `ServerProxyRepo` filters for `JobStatus.RUNNING` and `JobModel.registered == True`.

Sources: [src/dstack/_internal/server/background/tasks/process_running_jobs.py:600-700](), [src/dstack/_internal/server/services/proxy/repo.py:47-59]()

## Authorization

Service authorization is enforced at the proxy layer.

*   **Enforcement**: If `ServiceConfiguration.auth` is `True`, the proxy validates the `Authorization: Bearer <token>` header against the `dstack` user database.
*   **CORS**: For OpenAI-compatible models, the gateway automatically enables CORS to allow browser-based chat UIs to connect.

Sources: [src/dstack/_internal/proxy/gateway/services/registry.py:53-66](), [src/dstack/_internal/server/services/proxy/repo.py:130-141]()

## Deployment Lifecycle

Rolling deployments are handled by incrementing `RunModel.deployment_num`.

1.  **Apply**: `dstack apply` updates the `RunSpec`.
2.  **Scale Up**: `process_runs` notices the new `deployment_num` and creates new jobs.
3.  **Readiness**: New replicas start and pass health probes.
4.  **Scale Down**: Once new replicas are ready, old replicas (with the previous `deployment_num`) are terminated.

Sources: [src/dstack/_internal/server/background/tasks/process_runs.py:400-500](), [src/dstack/_internal/server/services/runs.py:469-477]()

---

# Page: Data Models

# Data Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mkdocs/docs/concepts/gateways.md](mkdocs/docs/concepts/gateways.md)
- [src/dstack/_internal/cli/utils/gateway.py](src/dstack/_internal/cli/utils/gateway.py)
- [src/dstack/_internal/core/backends/aws/compute.py](src/dstack/_internal/core/backends/aws/compute.py)
- [src/dstack/_internal/core/backends/azure/compute.py](src/dstack/_internal/core/backends/azure/compute.py)
- [src/dstack/_internal/core/backends/base/compute.py](src/dstack/_internal/core/backends/base/compute.py)
- [src/dstack/_internal/core/backends/base/offers.py](src/dstack/_internal/core/backends/base/offers.py)
- [src/dstack/_internal/core/backends/gcp/compute.py](src/dstack/_internal/core/backends/gcp/compute.py)
- [src/dstack/_internal/core/backends/gcp/resources.py](src/dstack/_internal/core/backends/gcp/resources.py)
- [src/dstack/_internal/core/backends/lambdalabs/compute.py](src/dstack/_internal/core/backends/lambdalabs/compute.py)
- [src/dstack/_internal/core/backends/nebius/compute.py](src/dstack/_internal/core/backends/nebius/compute.py)
- [src/dstack/_internal/core/backends/oci/compute.py](src/dstack/_internal/core/backends/oci/compute.py)
- [src/dstack/_internal/core/models/gateways.py](src/dstack/_internal/core/models/gateways.py)
- [src/dstack/_internal/core/models/instances.py](src/dstack/_internal/core/models/instances.py)
- [src/dstack/_internal/server/compatibility/gateways.py](src/dstack/_internal/server/compatibility/gateways.py)
- [src/dstack/_internal/server/models.py](src/dstack/_internal/server/models.py)
- [src/dstack/_internal/server/services/gateways/__init__.py](src/dstack/_internal/server/services/gateways/__init__.py)
- [src/dstack/_internal/server/services/jobs/__init__.py](src/dstack/_internal/server/services/jobs/__init__.py)
- [src/dstack/_internal/server/testing/common.py](src/dstack/_internal/server/testing/common.py)
- [src/tests/_internal/server/compatibility/test_gateways.py](src/tests/_internal/server/compatibility/test_gateways.py)
- [src/tests/_internal/server/routers/test_gateways.py](src/tests/_internal/server/routers/test_gateways.py)

</details>



## Purpose and Scope

This page provides an overview of dstack's data model architecture, covering the core data structures used throughout the system for representing runs, jobs, instances, configurations, and other resources. It explains the dual-model design pattern (Pydantic for API/business logic, SQLAlchemy for persistence) and how models transform as they flow through different layers of the system.

For specific details on individual model categories:
- Instance-related models: see [Instance Models](#7.1)
- Run and job execution models: see [Run and Job Models](#7.2)
- Configuration parsing and validation: see [Configuration Models](#7.3)

## Dual-Model Architecture

dstack employs a dual-model architecture to separate concerns between API/business logic and database persistence:

| Model Type | Location | Purpose | Framework |
|------------|----------|---------|-----------|
| **Core Models** | `src/dstack/_internal/core/models/` | API contracts, business logic, type safety | Pydantic |
| **Database Models** | `src/dstack/_internal/server/models.py` | Persistence, relationships, queries | SQLAlchemy |

The separation allows:
- **Type-safe API contracts** using Pydantic's validation.
- **Flexible serialization** for client-server communication.
- **Database-agnostic persistence** via SQLAlchemy ORM using `BaseModel` [src/dstack/_internal/server/models.py:200-202]().
- **Clear transformation boundaries** between layers.

Sources: [src/dstack/_internal/server/models.py:200-202](), [src/dstack/_internal/core/models/common.py:27-27]()

## Core Model Hierarchy

```mermaid
graph TB
    subgraph "Pydantic Core Models"
        RunSpec["RunSpec<br/>(runs.py)"]
        Run["Run<br/>(runs.py)"]
        Job["Job<br/>(runs.py)"]
        JobSpec["JobSpec<br/>(runs.py)"]
        JobSubmission["JobSubmission<br/>(runs.py)"]
        JobProvisioningData["JobProvisioningData<br/>(runs.py)"]
        JobRuntimeData["JobRuntimeData<br/>(runs.py)"]
        
        InstanceOffer["InstanceOfferWithAvailability<br/>(instances.py)"]
        InstanceType["InstanceType<br/>(instances.py)"]
        Resources["Resources<br/>(instances.py)"]
        
        RunConfiguration["AnyRunConfiguration<br/>(configurations.py)"]
        Profile["Profile<br/>(profiles.py)"]
    end
    
    subgraph "SQLAlchemy Database Models"
        RunModel["RunModel<br/>(models.py)"]
        JobModel["JobModel<br/>(models.py)"]
        InstanceModel["InstanceModel<br/>(models.py)"]
        ProjectModel["ProjectModel<br/>(models.py)"]
    end
    
    RunSpec -->|"contains"| RunConfiguration
    Run -->|"run_spec"| RunSpec
    Run -->|"jobs[]"| Job
    Job -->|"job_spec"| JobSpec
    Job -->|"job_submissions[]"| JobSubmission
    JobSubmission -->|"job_provisioning_data"| JobProvisioningData
    JobSubmission -->|"job_runtime_data"| JobRuntimeData
    
    JobProvisioningData -->|"instance_type"| InstanceType
    InstanceType -->|"resources"| Resources
    JobRuntimeData -->|"offer"| InstanceOffer
```

**Core Model Transformation Pattern**

The system transforms models as they flow through different layers:
1. **User Input** → `RunSpec` (parsed from YAML/API).
2. **Planning** → `RunPlan` with `JobPlan[]` (offers discovery).
3. **Submission** → `RunModel` + `JobModel[]` (database persistence).
4. **Execution** → `JobProvisioningData` + `JobRuntimeData` (runtime state).
5. **API Response** → `Run` with `Job[]` and `JobSubmission[]` (client representation).

Sources: [src/dstack/_internal/core/models/runs.py:248-346](), [src/dstack/_internal/server/models.py:354-461]()

## State Management Models

### Run State Model

```mermaid
stateDiagram-v2
    [*] --> PENDING: Schedule set
    [*] --> SUBMITTED: Direct submission
    
    PENDING --> SUBMITTED: Schedule triggered
    SUBMITTED --> PROVISIONING: Instance assigned
    PROVISIONING --> RUNNING: All jobs running
    RUNNING --> TERMINATING: Stop requested
    TERMINATING --> TERMINATED: Jobs stopped
    TERMINATING --> FAILED: Job failed
    TERMINATING --> DONE: Jobs completed
    
    SUBMITTED --> FAILED: No capacity
    PROVISIONING --> FAILED: Provisioning timeout
    RUNNING --> FAILED: Job error
```

**RunStatus Enum**: [src/dstack/_internal/core/models/runs.py:42-43]()
- `PENDING`: Scheduled run waiting for trigger.
- `SUBMITTED`: Jobs created, awaiting provisioning.
- `PROVISIONING`: Instance provisioning in progress.
- `RUNNING`: Jobs executing.
- `TERMINATING`: Shutdown in progress.
- `TERMINATED`, `FAILED`, `DONE`: Terminal states.

Sources: [src/dstack/_internal/core/models/runs.py:42-43]()

### Job State Model

```mermaid
stateDiagram-v2
    [*] --> SUBMITTED
    SUBMITTED --> PROVISIONING: Instance provisioning
    PROVISIONING --> PULLING: Shim ready
    PULLING --> RUNNING: Image pulled
    PROVISIONING --> RUNNING: No shim
    
    RUNNING --> TERMINATING: Stop/error
    SUBMITTED --> TERMINATING: No capacity
    PROVISIONING --> TERMINATING: Timeout
    PULLING --> TERMINATING: Pull failed
    
    TERMINATING --> TERMINATED: Stopped
    TERMINATING --> ABORTED: User abort
    TERMINATING --> FAILED: Error occurred
    TERMINATING --> DONE: Completed successfully
```

**JobStatus Enum**: [src/dstack/_internal/core/models/runs.py:40-40]()
- `SUBMITTED`: Job created, awaiting provisioning.
- `PROVISIONING`: Instance being provisioned.
- `PULLING`: Docker image being pulled (shim-based backends only).
- `RUNNING`: Job executing.
- `TERMINATING`: Shutdown initiated.
- Terminal states: `TERMINATED`, `ABORTED`, `FAILED`, `DONE`.

Sources: [src/dstack/_internal/core/models/runs.py:40-40]()

## Key Pydantic Models

### JobSpec Model

The `JobSpec` contains all information needed to execute a job. It is generated by configurators like `TaskJobConfigurator` [src/dstack/_internal/server/services/jobs/configurators/task.py]().

**Structure**: [src/dstack/_internal/core/models/runs.py:248-285]()
- `replica_num`: Index of the replica.
- `commands`: List of shell commands to execute.
- `requirements`: `Requirements` object defining hardware needs.
- `image_name`: Docker image to use.

Sources: [src/dstack/_internal/core/models/runs.py:248-285]()

### JobProvisioningData Model

The `JobProvisioningData` captures instance provisioning information, such as the cloud provider and instance ID.

**Structure**: [src/dstack/_internal/core/models/runs.py:287-319]()
- `backend`: `BackendType` (e.g., AWS, GCP).
- `instance_id`: Unique identifier from the cloud provider.
- `hostname`: IP or DNS name of the provisioned instance.
- `ssh_port`: Port for runner communication.

Sources: [src/dstack/_internal/core/models/runs.py:287-319]()

## SQLAlchemy Database Models

Database models inherit from `BaseModel` [src/dstack/_internal/server/models.py:200-202]() and utilize custom type decorators for specialized storage.

### Encrypted and Special Field Types

| Type | Purpose | File Pointer |
|------|---------|--------------|
| `EncryptedString` | Encrypts/decrypts strings (e.g., tokens) at rest. | [src/dstack/_internal/server/models.py:107-112]() |
| `NaiveDateTime` | Ensures UTC datetimes are stored as naive in DB. | [src/dstack/_internal/server/models.py:57-65]() |
| `EnumAsString` | Persists Python enums as their name strings. | [src/dstack/_internal/server/models.py:152-158]() |

### InstanceModel

The `InstanceModel` represents a provisioned compute instance in the database.

**Schema**: [src/dstack/_internal/server/models.py:117-117]() (referencing `InstanceModel` definition)
- `status`: Current state via `InstanceStatus` [src/dstack/_internal/core/models/instances.py:212-218]().
- `offer`: JSON blob of the `InstanceOfferWithAvailability`.
- `health_status`: Monitored health via `HealthStatus` [src/dstack/_internal/core/models/health.py:15-15]().

Sources: [src/dstack/_internal/server/models.py:117-117](), [src/dstack/_internal/core/models/instances.py:212-218]()

## Summary

dstack's data model architecture provides:

1. **Type Safety**: Pydantic models enforce validation at API boundaries.
2. **Persistence**: SQLAlchemy models map to database schema.
3. **Separation of Concerns**: Clear boundaries between API contracts and storage.
4. **State Tracking**: Enums track resource lifecycle (e.g., `JobStatus`, `RunStatus`).
5. **Security**: `EncryptedString` protects sensitive data like backend credentials.

For more details on specific models, refer to the child pages:
- [Instance Models](#7.1)
- [Run and Job Models](#7.2)
- [Configuration Models](#7.3)

---

# Page: Instance Models

# Instance Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dstack/_internal/cli/commands/run.py](src/dstack/_internal/cli/commands/run.py)
- [src/dstack/_internal/core/backends/aws/compute.py](src/dstack/_internal/core/backends/aws/compute.py)
- [src/dstack/_internal/core/backends/azure/compute.py](src/dstack/_internal/core/backends/azure/compute.py)
- [src/dstack/_internal/core/backends/base/compute.py](src/dstack/_internal/core/backends/base/compute.py)
- [src/dstack/_internal/core/backends/base/offers.py](src/dstack/_internal/core/backends/base/offers.py)
- [src/dstack/_internal/core/backends/gcp/compute.py](src/dstack/_internal/core/backends/gcp/compute.py)
- [src/dstack/_internal/core/backends/gcp/resources.py](src/dstack/_internal/core/backends/gcp/resources.py)
- [src/dstack/_internal/core/backends/lambdalabs/compute.py](src/dstack/_internal/core/backends/lambdalabs/compute.py)
- [src/dstack/_internal/core/backends/nebius/compute.py](src/dstack/_internal/core/backends/nebius/compute.py)
- [src/dstack/_internal/core/backends/oci/compute.py](src/dstack/_internal/core/backends/oci/compute.py)
- [src/dstack/_internal/core/models/fleets.py](src/dstack/_internal/core/models/fleets.py)
- [src/dstack/_internal/core/models/instances.py](src/dstack/_internal/core/models/instances.py)
- [src/dstack/_internal/core/models/profiles.py](src/dstack/_internal/core/models/profiles.py)
- [src/dstack/_internal/core/models/resources.py](src/dstack/_internal/core/models/resources.py)
- [src/dstack/_internal/server/services/fleets.py](src/dstack/_internal/server/services/fleets.py)
- [src/dstack/_internal/server/services/instances.py](src/dstack/_internal/server/services/instances.py)
- [src/dstack/_internal/utils/common.py](src/dstack/_internal/utils/common.py)
- [src/tests/_internal/core/models/test_resources.py](src/tests/_internal/core/models/test_resources.py)
- [src/tests/_internal/server/routers/test_fleets.py](src/tests/_internal/server/routers/test_fleets.py)
- [src/tests/_internal/server/services/test_instances.py](src/tests/_internal/server/services/test_instances.py)
- [src/tests/_internal/utils/test_common.py](src/tests/_internal/utils/test_common.py)

</details>



This document describes the core data models that represent compute instances, their specifications, and lifecycle states in dstack. These models are defined in [src/dstack/_internal/core/models/instances.py:1-240]() and serve as the foundation for instance provisioning, configuration, and management throughout the system.

## Overview

The instance models in dstack can be categorized into three groups:

1.  **Resource Specification Models**: Define compute resources (CPU, GPU, memory, disk) in [src/dstack/_internal/core/models/instances.py:23-130]().
2.  **Offer Models**: Represent available instance types discovered from cloud providers via `gpuhunt` in [src/dstack/_internal/core/models/instances.py:190-210]().
3.  **Instance State Models**: Track actual provisioned instances and their lifecycle transitions in [src/dstack/_internal/core/models/instances.py:212-240]().

All models inherit from `CoreModel` or `FrozenCoreModel` (Pydantic base classes) and are designed to be serializable for API transmission and database storage.

## Model Hierarchy

```mermaid
graph TB
    Resources["Resources<br/>(cpus, memory, gpus, disk)"]
    Gpu["Gpu<br/>(name, memory, vendor)"]
    Disk["Disk<br/>(size_mib)"]
    InstanceType["InstanceType<br/>(name, resources)"]
    InstanceOffer["InstanceOffer<br/>(backend, instance, region, price)"]
    InstanceOfferWithAvailability["InstanceOfferWithAvailability<br/>(+ availability, zones, runtime)"]
    Instance["InstanceModel (SQLAlchemy)<br/>(id, status, backend, instance_type)"]
    InstanceConfiguration["InstanceConfiguration<br/>(ssh_keys, volumes, tags)"]
    
    Resources -->|contains| Gpu
    Resources -->|contains| Disk
    InstanceType -->|contains| Resources
    InstanceOffer -->|contains| InstanceType
    InstanceOfferWithAvailability -->|extends| InstanceOffer
    Instance -->|references| InstanceType
    Instance -->|configured by| InstanceConfiguration
```

Sources: [src/dstack/_internal/core/models/instances.py:23-240](), [src/dstack/_internal/server/models.py:62-62]()

## Resource Specification Models

### Gpu
The `Gpu` model represents GPU specifications for an instance. It includes automatic vendor detection based on the GPU name.

| Field | Type | Description |
| :--- | :--- | :--- |
| `name` | `str` | GPU model name (e.g., "A100", "H100") |
| `memory_mib` | `int` | GPU memory in MiB |
| `vendor` | `Optional[gpuhunt.AcceleratorVendor]` | GPU vendor (NVIDIA, AMD, GOOGLE) |

The model includes a `root_validator` that automatically sets the vendor based on the GPU name. TPU names (prefixed with `tpu-`) are assigned to `GOOGLE`, while others default to `NVIDIA` [src/dstack/_internal/core/models/instances.py:31-46]().

Sources: [src/dstack/_internal/core/models/instances.py:23-48]()

### Resources
The `Resources` model aggregates all compute resources for an instance and provides human-readable formatting via `pretty_format`.

| Field | Type | Description |
| :--- | :--- | :--- |
| `cpus` | `int` | Number of CPU cores |
| `memory_mib` | `int` | Memory in MiB |
| `gpus` | `List[Gpu]` | List of GPU specifications |
| `spot` | `bool` | Whether this is a spot/preemptible instance |
| `disk` | `Disk` | Disk specification (default: 100GB) [src/dstack/_internal/core/models/instances.py:59-60]() |
| `cpu_arch` | `Optional[gpuhunt.CPUArchitecture]` | CPU architecture (x86, ARM) |

Sources: [src/dstack/_internal/core/models/instances.py:54-124]()

## Connection and Configuration Models

### SSH and Remote Connection
Instances are managed via SSH. The following models define connection parameters:

*   **`SSHKey`**: Represents a key pair [src/dstack/_internal/core/models/instances.py:137-140]().
*   **`SSHConnectionParams`**: Frozen model for connection details (hostname, user, port) [src/dstack/_internal/core/models/instances.py:131-135]().
*   **`RemoteConnectionInfo`**: Aggregates host, port, user, and keys, including optional proxy jumps [src/dstack/_internal/core/models/instances.py:142-150]().

### InstanceConfiguration
The `InstanceConfiguration` model contains parameters needed to provision an instance, including volumes and metadata tags.

| Field | Type | Description |
| :--- | :--- | :--- |
| `project_name` | `str` | dstack project name |
| `instance_name` | `str` | Name for the instance |
| `user` | `str` | dstack username |
| `ssh_keys` | `List[SSHKey]` | SSH keys to install on instance |
| `volumes` | `Optional[List[Volume]]` | Volumes to attach |
| `tags` | `Optional[Dict[str, str]]` | Custom cloud tags |

Sources: [src/dstack/_internal/core/models/instances.py:152-165]()

## Offer Models

### InstanceOffer and Availability
`InstanceOffer` represents an available instance type from a backend (e.g., AWS, GCP). `InstanceOfferWithAvailability` extends this with real-time capacity information.

| Field | Type | Description |
| :--- | :--- | :--- |
| `backend` | `BackendType` | Cloud provider backend type |
| `instance` | `InstanceType` | Instance type specification |
| `region` | `str` | Geographic region |
| `availability` | `InstanceAvailability` | Enum: `AVAILABLE`, `NO_QUOTA`, `UNKNOWN`, etc. |
| `instance_runtime` | `InstanceRuntime` | Enum: `SHIM` or `RUNNER` |

Sources: [src/dstack/_internal/core/models/instances.py:190-210]()

### Offer Discovery Pipeline
Backend implementations (e.g., `AWSCompute`, `GCPCompute`) use `get_catalog_offers` to fetch data from the `gpuhunt` catalog and then append availability data.

```mermaid
graph TB
    Requirements["Requirements<br/>(User Specs)"]
    QueryFilter["gpuhunt.QueryFilter"]
    Catalog["gpuhunt.Catalog"]
    
    Requirements -->|"requirements_to_query_filter()"| QueryFilter
    QueryFilter -->|"catalog.query()"| Catalog
    Catalog -->|"catalog_item_to_offer()"| InstanceOffer["InstanceOffer"]
    InstanceOffer -->|"Backend.get_all_offers_with_availability()"| OfferWithAvail["InstanceOfferWithAvailability"]
```

Sources: [src/dstack/_internal/core/backends/base/offers.py:45-83](), [src/dstack/_internal/core/backends/aws/compute.py:160-184](), [src/dstack/_internal/core/backends/gcp/compute.py:137-171]()

## Instance State Machine

The lifecycle of an instance is tracked via `InstanceStatus` [src/dstack/_internal/core/models/instances.py:212-233]().

### Status Transitions
Transitions are managed by `switch_instance_status` in the service layer [src/dstack/_internal/server/services/instances.py:76-77]().

| Status | Description |
| :--- | :--- |
| `PENDING` | Request received, not yet sent to backend. |
| `PROVISIONING` | Backend is creating the VM (e.g., `run_job` or `create_instance` called). |
| `IDLE` | Instance is running and healthy, but no job is assigned. |
| `BUSY` | Instance is executing a job. |
| `TERMINATING` | Termination command sent to backend. |
| `TERMINATED` | Instance no longer exists in the backend. |

### Health Status
The `health_status` field (using `HealthStatus` enum) tracks the connectivity and shim/runner status of the instance [src/dstack/_internal/core/models/instances.py:231-231]().

## Database Schema (InstanceModel)
The `InstanceModel` is the SQLAlchemy representation used for persistence.

| Column | Type | Description |
| :--- | :--- | :--- |
| `id` | `UUID` | Primary Key. |
| `status` | `InstanceStatus` | Current state machine status. |
| `backend` | `BackendType` | The provider (AWS, GCP, etc.). |
| `instance_type` | `JSON` | Serialized `InstanceType` model. |
| `fleet_id` | `UUID` | Optional reference to a `FleetModel`. |
| `termination_reason` | `InstanceTerminationReason` | Why the instance was stopped (e.g., `IDLE_TIMEOUT`). |

Sources: [src/dstack/_internal/server/models.py:62-62](), [src/dstack/_internal/core/models/instances.py:219-240]()

## Backend-Specific Implementation
Backends implement the `Compute` interface to handle the actual creation of instances based on these models.

*   **AWS**: Uses `boto3` to launch EC2 instances [src/dstack/_internal/core/backends/aws/compute.py:130-158]().
*   **GCP**: Uses `google-cloud-compute` to launch Compute Engine VMs [src/dstack/_internal/core/backends/gcp/compute.py:118-135]().
*   **Azure**: Uses `azure-mgmt-compute` for Virtual Machines [src/dstack/_internal/core/backends/azure/compute.py:94-104]().

Each backend maps the generic `InstanceConfiguration` to provider-specific structures (e.g., `compute_v1.Instance` for GCP [src/dstack/_internal/core/backends/gcp/resources.py:154-190]()).

Sources: [src/dstack/_internal/core/backends/base/compute.py:105-156]()

---

# Page: Run and Job Models

# Run and Job Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mkdocs/docs/concepts/gateways.md](mkdocs/docs/concepts/gateways.md)
- [src/dstack/_internal/cli/services/configurators/run.py](src/dstack/_internal/cli/services/configurators/run.py)
- [src/dstack/_internal/cli/utils/gateway.py](src/dstack/_internal/cli/utils/gateway.py)
- [src/dstack/_internal/cli/utils/run.py](src/dstack/_internal/cli/utils/run.py)
- [src/dstack/_internal/core/compatibility/runs.py](src/dstack/_internal/core/compatibility/runs.py)
- [src/dstack/_internal/core/models/configurations.py](src/dstack/_internal/core/models/configurations.py)
- [src/dstack/_internal/core/models/gateways.py](src/dstack/_internal/core/models/gateways.py)
- [src/dstack/_internal/core/models/runs.py](src/dstack/_internal/core/models/runs.py)
- [src/dstack/_internal/server/compatibility/gateways.py](src/dstack/_internal/server/compatibility/gateways.py)
- [src/dstack/_internal/server/models.py](src/dstack/_internal/server/models.py)
- [src/dstack/_internal/server/services/gateways/__init__.py](src/dstack/_internal/server/services/gateways/__init__.py)
- [src/dstack/_internal/server/services/jobs/__init__.py](src/dstack/_internal/server/services/jobs/__init__.py)
- [src/dstack/_internal/server/services/jobs/configurators/base.py](src/dstack/_internal/server/services/jobs/configurators/base.py)
- [src/dstack/_internal/server/services/jobs/configurators/dev.py](src/dstack/_internal/server/services/jobs/configurators/dev.py)
- [src/dstack/_internal/server/services/jobs/configurators/service.py](src/dstack/_internal/server/services/jobs/configurators/service.py)
- [src/dstack/_internal/server/services/jobs/configurators/task.py](src/dstack/_internal/server/services/jobs/configurators/task.py)
- [src/dstack/_internal/server/testing/common.py](src/dstack/_internal/server/testing/common.py)
- [src/dstack/api/_public/runs.py](src/dstack/api/_public/runs.py)
- [src/tests/_internal/cli/services/configurators/test_run.py](src/tests/_internal/cli/services/configurators/test_run.py)
- [src/tests/_internal/core/models/test_configurations.py](src/tests/_internal/core/models/test_configurations.py)
- [src/tests/_internal/core/models/test_runs.py](src/tests/_internal/core/models/test_runs.py)
- [src/tests/_internal/server/compatibility/test_gateways.py](src/tests/_internal/server/compatibility/test_gateways.py)
- [src/tests/_internal/server/routers/test_gateways.py](src/tests/_internal/server/routers/test_gateways.py)
- [src/tests/_internal/server/routers/test_runs.py](src/tests/_internal/server/routers/test_runs.py)
- [src/tests/_internal/server/services/jobs/configurators/test_service.py](src/tests/_internal/server/services/jobs/configurators/test_service.py)
- [src/tests/_internal/server/services/jobs/configurators/test_task.py](src/tests/_internal/server/services/jobs/configurators/test_task.py)

</details>



This document describes the core data models representing runs and jobs in dstack. These models define the structure of workloads from user configuration through execution lifecycle. For information about the database schema and persistence, see the [Storage Models](7.1) section.

## Overview

In dstack, a **run** represents a user-submitted workload (task, dev-environment, or service) that may consist of one or more **jobs**. Each job represents an individual execution unit that runs on a specific instance. The relationship between runs and jobs supports multi-node distributed training, service replicas, and retry logic.

Key characteristics:
- A `Run` contains configuration (`RunSpec`), status, and a list of `Job` objects [src/dstack/_internal/core/models/runs.py:535-562]()
- Each `Job` has a `JobSpec` (executable specification) and one or more `JobSubmission` objects (retry attempts) [src/dstack/_internal/core/models/runs.py:390-393]()
- Jobs are independent execution units that can be provisioned on different instances [src/dstack/_internal/core/models/runs.py:287-319]()
- Multi-node runs create multiple jobs that coordinate through cluster information [src/dstack/_internal/core/models/runs.py:348-352]()
- Service runs create replica jobs for horizontal scaling [src/dstack/_internal/core/models/configurations.py:314-365]()

**Sources:** [src/dstack/_internal/core/models/runs.py:1-50](), [src/dstack/_internal/core/models/runs.py:535-562](), [src/dstack/_internal/core/models/runs.py:390-393]()

## Core Data Model Hierarchy

The following diagram shows the primary model hierarchy from user configuration to execution:

```mermaid
graph TB
    subgraph "User Configuration"
        RunSpec["RunSpec<br/>(run configuration)"]
        Configuration["AnyRunConfiguration<br/>(task/dev/service)"]
        Profile["Profile<br/>(resources, backends)"]
    end
    
    subgraph "Run Models"
        Run["Run<br/>(runtime state)"]
        RunStatus["RunStatus<br/>(enum)"]
    end
    
    subgraph "Job Models"
        Job["Job"]
        JobSpec["JobSpec<br/>(execution spec)"]
        JobSubmission["JobSubmission<br/>(single attempt)"]
        JobStatus["JobStatus<br/>(enum)"]
    end
    
    subgraph "Provisioning & Runtime"
        JobProvData["JobProvisioningData<br/>(instance details)"]
        JobRuntimeData["JobRuntimeData<br/>(ports, resources)"]
    end
    
    RunSpec --> Configuration
    RunSpec --> Profile
    RunSpec --> Run
    
    Run --> Job
    Run --> RunStatus
    
    Job --> JobSpec
    Job --> JobSubmission
    
    JobSubmission --> JobStatus
    JobSubmission --> JobProvData
    JobSubmission --> JobRuntimeData
```

**Sources:** [src/dstack/_internal/core/models/runs.py:395-555](), [src/dstack/_internal/core/models/runs.py:248-393]()

## RunSpec: User Configuration Model

`RunSpec` is the primary input model representing a complete run configuration. It combines user-specified configuration with profile parameters and repository information.

### RunSpec Structure

```mermaid
classDiagram
    class RunSpec {
        +run_name: Optional[str]
        +repo_id: Optional[str]
        +repo_data: Optional[AnyRunRepoData]
        +repo_code_hash: Optional[str]
        +repo_dir: Optional[str]
        +file_archives: list[FileArchiveMapping]
        +working_dir: Optional[str]
        +configuration_path: Optional[str]
        +configuration: AnyRunConfiguration
        +profile: Optional[Profile]
        +ssh_key_pub: str
        +merged_profile: Profile
    }
    
    class AnyRunConfiguration {
        <<discriminator: type>>
    }
    
    class Profile {
        +backends: Optional[list[str]]
        +regions: Optional[list[str]]
        +spot_policy: Optional[SpotPolicy]
        +creation_policy: Optional[CreationPolicy]
        +retry: Optional[ProfileRetry]
        +max_duration: Optional[int]
        +max_price: Optional[float]
    }
    
    RunSpec --> AnyRunConfiguration
    RunSpec --> Profile
```

Key fields:
- `run_name`: User-provided or auto-generated unique identifier [src/dstack/_internal/core/models/runs.py:403]()
- `configuration`: The actual run configuration (`DevEnvironmentConfiguration`, `TaskConfiguration`, or `ServiceConfiguration`) [src/dstack/_internal/core/models/runs.py:412]()
- `profile`: Optional profile overrides [src/dstack/_internal/core/models/runs.py:413]()
- `merged_profile`: Computed profile combining `profile` and `configuration` fields [src/dstack/_internal/core/models/runs.py:416]()
- `repo_data`: Repository metadata (branch, commit, etc.) [src/dstack/_internal/core/models/runs.py:405]()
- `ssh_key_pub`: SSH public key for accessing the run [src/dstack/_internal/core/models/runs.py:415]()

**Sources:** [src/dstack/_internal/core/models/runs.py:402-493](), [src/dstack/_internal/core/models/configurations.py:77-80]()

## Run: Runtime State Model

`Run` represents the runtime state of a submitted run, including status, jobs, and computed metadata.

### Run Model Structure

| Field | Type | Description |
|-------|------|-------------|
| `id` | `UUID4` | Unique run identifier [src/dstack/_internal/core/models/runs.py:536]() |
| `project_name` | `str` | Project name [src/dstack/_internal/core/models/runs.py:537]() |
| `user` | `str` | User who submitted the run [src/dstack/_internal/core/models/runs.py:538]() |
| `submitted_at` | `datetime` | Submission timestamp [src/dstack/_internal/core/models/runs.py:540]() |
| `status` | `RunStatus` | Current run status [src/dstack/_internal/core/models/runs.py:542]() |
| `termination_reason` | `Optional[str]` | Reason for termination [src/dstack/_internal/core/models/runs.py:544]() |
| `run_spec` | `RunSpec` | Original run specification [src/dstack/_internal/core/models/runs.py:545]() |
| `jobs` | `List[Job]` | Jobs belonging to this run [src/dstack/_internal/core/models/runs.py:546]() |
| `latest_job_submission` | `Optional[JobSubmission]` | Most recent job submission [src/dstack/_internal/core/models/runs.py:547]() |

**Sources:** [src/dstack/_internal/core/models/runs.py:535-562]()

## JobSpec: Execution Specification

`JobSpec` defines what needs to be executed for a single job. It is generated from the `RunSpec` by specialized configurators.

### JobSpec Key Fields

```mermaid
graph LR
    subgraph "Execution Configuration"
        commands["commands: List[str]"]
        env["env: Dict[str, str]"]
        working_dir["working_dir: str"]
        image_name["image_name: str"]
        privileged["privileged: bool"]
    end
    
    subgraph "Identity & Coordination"
        job_name["job_name: str"]
        job_num["job_num: int"]
        replica_num["replica_num: int"]
        jobs_per_replica["jobs_per_replica: int"]
    end
    
    subgraph "Resources & Requirements"
        requirements["requirements: Requirements"]
        volumes["volumes: List[MountPoint]"]
        ssh_key["ssh_key: JobSSHKey"]
    end
    
    JobSpec["JobSpec"] --> commands
    JobSpec --> job_name
    JobSpec --> requirements
```

**Identity Fields:**
- `job_num`: Index of this job within a replica [src/dstack/_internal/core/models/runs.py:250]()
- `replica_num`: Replica number for service scaling [src/dstack/_internal/core/models/runs.py:249]()
- `jobs_per_replica`: Number of jobs per replica [src/dstack/_internal/core/models/runs.py:252]()
- `job_name`: Computed as `{run_name}-{replica_num}-{job_num}` [src/dstack/_internal/core/models/runs.py:251]()

**Sources:** [src/dstack/_internal/core/models/runs.py:248-285](), [src/dstack/_internal/server/services/jobs/configurators/base.py:163-200]()

## Job and JobSubmission Models

A `Job` aggregates the specification and all submission attempts. A `JobSubmission` represents a single execution attempt.

### Job Model
The `Job` class wraps a `JobSpec` and a list of `JobSubmission` objects [src/dstack/_internal/core/models/runs.py:390-393]().

### JobSubmission Model
| Field | Type | Description |
|-------|------|-------------|
| `id` | `UUID4` | Unique submission identifier [src/dstack/_internal/core/models/runs.py:359]() |
| `submission_num` | `int` | Sequential attempt number [src/dstack/_internal/core/models/runs.py:360]() |
| `status` | `JobStatus` | Current attempt status [src/dstack/_internal/core/models/runs.py:366]() |
| `job_provisioning_data` | `Optional[JobProvisioningData]` | Instance details [src/dstack/_internal/core/models/runs.py:372]() |
| `job_runtime_data` | `Optional[JobRuntimeData]` | Runtime port/resource info [src/dstack/_internal/core/models/runs.py:373]() |

**Sources:** [src/dstack/_internal/core/models/runs.py:358-393]()

## JobProvisioningData: Instance Details

`JobProvisioningData` captures the details of the provisioned instance where the job runs. It is set when an instance is allocated [src/dstack/_internal/core/models/runs.py:287-319]().

| Field | Type | Description |
|-------|------|-------------|
| `backend` | `BackendType` | Cloud provider [src/dstack/_internal/core/models/runs.py:288]() |
| `instance_type` | `InstanceType` | Hardware specification [src/dstack/_internal/core/models/runs.py:290]() |
| `hostname` | `Optional[str]` | Public IP or DNS [src/dstack/_internal/core/models/runs.py:292]() |
| `region` | `str` | Cloud region [src/dstack/_internal/core/models/runs.py:296]() |
| `price` | `float` | Price per hour [src/dstack/_internal/core/models/runs.py:299]() |

**Sources:** [src/dstack/_internal/core/models/runs.py:287-319]()

## Status Enums and State Machines

### RunStatus Lifecycle
Run statuses track the high-level workload lifecycle [src/dstack/_internal/core/models/runs.py:512-528]().

```mermaid
stateDiagram-v2
    [*] --> SUBMITTED
    SUBMITTED --> PROVISIONING
    PROVISIONING --> RUNNING
    RUNNING --> TERMINATING
    TERMINATING --> DONE
    TERMINATING --> FAILED
    TERMINATING --> TERMINATED
```

### JobStatus Lifecycle
Job statuses track individual execution attempts [src/dstack/_internal/core/models/runs.py:62-71]().

```mermaid
stateDiagram-v2
    [*] --> SUBMITTED
    SUBMITTED --> PROVISIONING
    PROVISIONING --> PULLING
    PULLING --> RUNNING
    RUNNING --> TERMINATING
    TERMINATING --> DONE
    TERMINATING --> FAILED
```

**Sources:** [src/dstack/_internal/core/models/runs.py:57-74](), [src/dstack/_internal/core/models/runs.py:512-528]()

## Database Models

The server persists runs and jobs using SQLAlchemy models defined in `src/dstack/_internal/server/models.py`.

### RunModel and JobModel

```mermaid
erDiagram
    "RunModel [src/dstack/_internal/server/models.py:262]" {
        uuid id PK
        string run_name
        string status
        json run_spec
    }
    
    "JobModel [src/dstack/_internal/server/models.py:314]" {
        uuid id PK
        uuid run_id FK
        int replica_num
        int job_num
        string status
        json job_spec_data
        json job_provisioning_data
    }
    
    "RunModel" ||--o{ "JobModel" : "contains"
```

**Sources:** [src/dstack/_internal/server/models.py:262-312](), [src/dstack/_internal/server/models.py:314-406]()

## Job Configurator Pipeline

When a run is submitted, the server uses a `JobConfigurator` to transform the `RunSpec` into `JobSpec` objects.

| Configurator | Target Type | Logic Location |
|--------------|-------------|----------------|
| `TaskJobConfigurator` | `task` | [src/dstack/_internal/server/services/jobs/configurators/task.py]() |
| `DevEnvironmentJobConfigurator` | `dev-environment` | [src/dstack/_internal/server/services/jobs/configurators/dev.py]() |
| `ServiceJobConfigurator` | `service` | [src/dstack/_internal/server/services/jobs/configurators/service.py]() |

**Sources:** [src/dstack/_internal/server/services/jobs/__init__.py:165-167](), [src/dstack/_internal/server/services/jobs/configurators/base.py:97-200]()

## RunPlan and JobPlan

A `RunPlan` is generated during the `dstack apply` process to show the user what will happen [src/dstack/_internal/core/models/runs.py:571-584]().

- **RunPlan**: Contains the `RunSpec`, the action (CREATE/UPDATE), and `JobPlan`s [src/dstack/_internal/core/models/runs.py:571-584]().
- **JobPlan**: Contains the `JobSpec` and a list of `InstanceOfferWithAvailability` [src/dstack/_internal/core/models/runs.py:564-569]().

**Sources:** [src/dstack/_internal/core/models/runs.py:564-584](), [src/dstack/_internal/cli/services/configurators/run.py:110-150]()

## Code Entity Reference Map

| Entity | Definition | Primary Usage |
|--------|------------|---------------|
| `RunSpec` | [src/dstack/_internal/core/models/runs.py:402]() | Run submission input |
| `JobSpec` | [src/dstack/_internal/core/models/runs.py:248]() | Runner execution input |
| `RunPlan` | [src/dstack/_internal/core/models/runs.py:571]() | CLI plan-apply phase |
| `RunModel` | [src/dstack/_internal/server/models.py:262]() | DB persistence for runs |
| `JobModel` | [src/dstack/_internal/server/models.py:314]() | DB persistence for jobs |
| `switch_job_status` | [src/dstack/_internal/server/services/jobs/__init__.py:74]() | State transitions |

**Sources:** All files cited in table.

---

# Page: Configuration Models

# Configuration Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/docs/gen_schema_reference.py](scripts/docs/gen_schema_reference.py)
- [src/dstack/_internal/cli/commands/run.py](src/dstack/_internal/cli/commands/run.py)
- [src/dstack/_internal/cli/services/configurators/run.py](src/dstack/_internal/cli/services/configurators/run.py)
- [src/dstack/_internal/cli/utils/run.py](src/dstack/_internal/cli/utils/run.py)
- [src/dstack/_internal/core/compatibility/fleets.py](src/dstack/_internal/core/compatibility/fleets.py)
- [src/dstack/_internal/core/compatibility/gateways.py](src/dstack/_internal/core/compatibility/gateways.py)
- [src/dstack/_internal/core/compatibility/runs.py](src/dstack/_internal/core/compatibility/runs.py)
- [src/dstack/_internal/core/compatibility/volumes.py](src/dstack/_internal/core/compatibility/volumes.py)
- [src/dstack/_internal/core/models/configurations.py](src/dstack/_internal/core/models/configurations.py)
- [src/dstack/_internal/core/models/fleets.py](src/dstack/_internal/core/models/fleets.py)
- [src/dstack/_internal/core/models/profiles.py](src/dstack/_internal/core/models/profiles.py)
- [src/dstack/_internal/core/models/resources.py](src/dstack/_internal/core/models/resources.py)
- [src/dstack/_internal/core/models/runs.py](src/dstack/_internal/core/models/runs.py)
- [src/dstack/_internal/core/models/volumes.py](src/dstack/_internal/core/models/volumes.py)
- [src/dstack/_internal/server/routers/volumes.py](src/dstack/_internal/server/routers/volumes.py)
- [src/dstack/_internal/server/services/fleets.py](src/dstack/_internal/server/services/fleets.py)
- [src/dstack/_internal/server/services/instances.py](src/dstack/_internal/server/services/instances.py)
- [src/dstack/_internal/server/services/jobs/configurators/base.py](src/dstack/_internal/server/services/jobs/configurators/base.py)
- [src/dstack/_internal/server/services/jobs/configurators/dev.py](src/dstack/_internal/server/services/jobs/configurators/dev.py)
- [src/dstack/_internal/server/services/jobs/configurators/service.py](src/dstack/_internal/server/services/jobs/configurators/service.py)
- [src/dstack/_internal/server/services/jobs/configurators/task.py](src/dstack/_internal/server/services/jobs/configurators/task.py)
- [src/dstack/_internal/server/services/volumes.py](src/dstack/_internal/server/services/volumes.py)
- [src/dstack/api/_public/runs.py](src/dstack/api/_public/runs.py)
- [src/tests/_internal/cli/services/configurators/test_run.py](src/tests/_internal/cli/services/configurators/test_run.py)
- [src/tests/_internal/core/models/test_configurations.py](src/tests/_internal/core/models/test_configurations.py)
- [src/tests/_internal/core/models/test_resources.py](src/tests/_internal/core/models/test_resources.py)
- [src/tests/_internal/server/routers/test_fleets.py](src/tests/_internal/server/routers/test_fleets.py)
- [src/tests/_internal/server/routers/test_runs.py](src/tests/_internal/server/routers/test_runs.py)
- [src/tests/_internal/server/routers/test_volumes.py](src/tests/_internal/server/routers/test_volumes.py)
- [src/tests/_internal/server/services/jobs/configurators/test_service.py](src/tests/_internal/server/services/jobs/configurators/test_service.py)
- [src/tests/_internal/server/services/jobs/configurators/test_task.py](src/tests/_internal/server/services/jobs/configurators/test_task.py)
- [src/tests/_internal/server/services/test_instances.py](src/tests/_internal/server/services/test_instances.py)

</details>



Configuration models define the schemas and validation logic for all resource types in dstack. These models are implemented as Pydantic classes that parse YAML configuration files and enforce type safety, validation rules, and property constraints throughout the system.

For information about the data models used during execution (runs, jobs, instances), see [Run and Job Models](7.2). For instance-level data structures, see [Instance Models](7.1).

## Overview

The configuration system in dstack follows a hierarchical structure where users define resources in YAML files (with `.dstack.yml` extension), which are then parsed into strongly-typed Pydantic models. These models provide validation, type coercion, and property interpolation before being transformed into execution specifications.

Title: Configuration Processing Flow
```mermaid
graph LR
    YAML["YAML Configuration<br/>.dstack.yml"]
    Parser["parse_run_configuration()"]
    Models["Configuration Models<br/>AnyRunConfiguration"]
    Validator["validate_run_spec_and_set_defaults()"]
    Spec["Execution Specs<br/>RunSpec, JobSpec, etc."]
    
    YAML --> Parser
    Parser --> Models
    Models --> Validator
    Validator --> Spec
```
Sources: [src/dstack/_internal/core/models/configurations.py:1-50](), [src/dstack/_internal/server/services/runs/spec.py:58-58]()

## Configuration Type Hierarchy

dstack supports primary configuration types, each represented by a distinct model class. The type system is defined by `RunConfigurationType` enum for execution resources and specialized classes for infra resources:

| Configuration Type | Model Class | Purpose | File Reference |
|-------------------|-------------|---------|----------------|
| `dev-environment` | `DevEnvironmentConfiguration` | Interactive development with IDE | [src/dstack/_internal/core/models/configurations.py:54-54]() |
| `task` | `TaskConfiguration` | Job execution and batch processing | [src/dstack/_internal/core/models/configurations.py:58-58]() |
| `service` | `ServiceConfiguration` | Model/app deployment as endpoints | [src/dstack/_internal/core/models/configurations.py:57-57]() |
| `fleet` | `FleetConfiguration` | Instance pool management | [src/dstack/_internal/core/models/fleets.py:25-25]() |
| `gateway` | `GatewayConfiguration` | Ingress and load balancing | [src/dstack/_internal/core/models/gateways.py:24-24]() |
| `volume` | `VolumeConfiguration` | Persistent storage | [src/dstack/_internal/core/models/volumes.py:40-40]() |

Title: Code Entity Space - Configuration Hierarchy
```mermaid
graph TD
    AnyRunConfiguration["AnyRunConfiguration<br/>(Union)"]
    
    AnyRunConfiguration --> DevEnv["DevEnvironmentConfiguration"]
    AnyRunConfiguration --> Task["TaskConfiguration"]
    AnyRunConfiguration --> Service["ServiceConfiguration"]
    
    DevEnv --> RunConfig["RunConfiguration<br/>(Base Class)"]
    Task --> RunConfig
    Service --> RunConfig
    
    RunConfig --> CoreModel["CoreModel"]
    
    FleetConfiguration["FleetConfiguration"] --> CoreModel
    GatewayConfiguration["GatewayConfiguration"] --> CoreModel
    VolumeConfiguration["VolumeConfiguration"] --> CoreModel
```
Sources: [src/dstack/_internal/core/models/configurations.py:17-30](), [src/dstack/_internal/core/models/fleets.py:21-33](), [src/dstack/_internal/core/models/volumes.py:36-43]()

## Run Configuration Models

The three run-based configurations (`dev-environment`, `task`, `service`) share common properties and validation logic through the `AnyRunConfiguration` type and `BaseRunConfigurator` class.

### Common Properties

All run configurations support a standard set of parameters defined in `RunConfiguration`:

- **`image`**: Docker image name.
- **`python`**: Python version (`3.9` to `3.13`) for default image selection [src/dstack/_internal/core/models/configurations.py:83-89]().
- **`env`**: Environment variables as `Env` model [src/dstack/_internal/core/models/configurations.py:21-21]().
- **`registry_auth`**: `RegistryAuth` for private Docker registries [src/dstack/_internal/core/models/configurations.py:18-18]().
- **`working_dir`**: Absolute path in the container [src/dstack/_internal/cli/services/configurators/run.py:124-125]().
- **`resources`**: `ResourcesSpec` including CPU, GPU, memory, and disk [src/dstack/_internal/core/models/resources.py:37-37]().

Sources: [src/dstack/_internal/core/models/configurations.py:1-100](), [src/dstack/_internal/cli/services/configurators/run.py:120-135]()

### Configuration-Specific Properties

Each run type extends the base with specific properties:

**DevEnvironmentConfiguration:**
- `ide`: IDE type (e.g., `vscode`, `jupyter`).
- `inactivity_duration`: Idle timeout before termination [src/dstack/_internal/core/models/configurations.py:167-167]().

**TaskConfiguration:**
- `commands`: `CommandsList` for execution [src/dstack/_internal/core/models/configurations.py:52-52]().
- `nodes`: Number of nodes for multi-node execution.

**ServiceConfiguration:**
- `replicas`: Integer or range for scaling.
- `scaling`: `ScalingSpec` for auto-scaling windows [src/dstack/_internal/core/models/configurations.py:21-21]().
- `probes`: `ProbeConfig` for health checks [src/dstack/_internal/core/models/configurations.py:30-30]().
- `router`: Deprecated field for PD disaggregation [src/dstack/_internal/cli/services/configurators/run.py:127-133]().

Sources: [src/dstack/_internal/core/models/configurations.py:1-200](), [src/dstack/_internal/cli/services/configurators/run.py:127-133]()

## Configuration Validation

Validation occurs primarily in the `BaseRunConfigurator` during the planning phase and on the server via `validate_run_spec_and_set_defaults`.

Title: Natural Language to Code Entity - Run Validation
```mermaid
graph TD
    CLI_Input["CLI Args / YAML"] --> BaseRunConfigurator["BaseRunConfigurator.get_plan()"]
    BaseRunConfigurator --> GPU_Check["validate_gpu_vendor_and_image()"]
    BaseRunConfigurator --> CPU_Check["validate_cpu_arch_and_image()"]
    
    GPU_Check --> Vendor_Inference["Match against _KNOWN_AMD_GPUS,<br/>_KNOWN_NVIDIA_GPUS, etc."]
    
    BaseRunConfigurator --> API_Call["api.runs.get_run_plan()"]
    API_Call --> Server_Validation["validate_run_spec_and_set_defaults()"]
```
Sources: [src/dstack/_internal/cli/services/configurators/run.py:110-150](), [src/dstack/_internal/server/services/runs/spec.py:58-58]()

### GPU Vendor and Image Validation

The system performs vendor inference and image requirement checks:

1. **Vendor Inference**: If `gpu.vendor` is not set, it is inferred from `gpu.name` by matching against known sets like `_KNOWN_NVIDIA_GPUS` and `_KNOWN_AMD_GPUS` [src/dstack/_internal/cli/services/configurators/run.py:76-79]().
2. **Mandatory Images**: Non-NVIDIA backends (AMD, Tenstorrent) often require an explicit `image` unless `docker: true` is set [src/dstack/_internal/cli/services/configurators/run.py:121-121]().

Sources: [src/dstack/_internal/cli/services/configurators/run.py:76-122]()

## Fleet Configuration Model

`FleetConfiguration` defines instance pool templates with placement and scaling parameters.

### Core Properties

| Property | Type | Description |
|----------|------|-------------|
| `nodes` | `FleetNodesSpec` | Range or fixed count of nodes [src/dstack/_internal/core/models/fleets.py:18-18]() |
| `placement` | `InstanceGroupPlacement` | `cluster` for low-latency or `any` [src/dstack/_internal/core/models/fleets.py:20-20]() |
| `resources` | `ResourcesSpec` | Hardware requirements [src/dstack/_internal/core/models/resources.py:37-37]() |
| `ssh_params` | `SSHParams` | Parameters for SSH-based fleets [src/dstack/_internal/core/models/fleets.py:22-22]() |

Sources: [src/dstack/_internal/core/models/fleets.py:16-33]()

## Profile Merging

The `Profile` model allows users to define reusable configurations for spot policies, retry logic, and termination policies.

- **`CreationPolicy`**: `reuse` or `reuse-or-create` [src/dstack/_internal/core/models/profiles.py:37-40]().
- **`SpotPolicy`**: `spot`, `on-demand`, or `auto` [src/dstack/_internal/core/models/profiles.py:31-34]().
- **`Retry`**: `ProfileRetry` defines handling for `no-capacity`, `interruption`, or `error` [src/dstack/_internal/core/models/profiles.py:116-120]().
- **`Termination`**: `destroy-after-idle` or `dont-destroy` [src/dstack/_internal/core/models/profiles.py:42-44]().

Merging occurs when a run is planned. The `RunSpec` contains the `merged_profile` which is the result of applying project/user defaults and CLI overrides to the run's specific profile [src/dstack/_internal/core/models/runs.py:44-44]().

Sources: [src/dstack/_internal/core/models/profiles.py:1-160](), [src/dstack/_internal/core/models/runs.py:1-50]()

## Compatibility and Excludes

To maintain backward compatibility between CLI and Server versions, dstack uses "excludes" logic in `dstack._internal.core.compatibility`.

- **`get_run_spec_excludes`**: Identifies fields that should be omitted from JSON payloads if they are set to default values that older servers might not understand (e.g., `probes`, `router.pd_disaggregation`) [src/dstack/_internal/core/compatibility/runs.py:83-151]().
- **`get_apply_plan_excludes`**: Filters the `ApplyRunPlanInput` before submission [src/dstack/_internal/core/compatibility/runs.py:29-64]().

Sources: [src/dstack/_internal/core/compatibility/runs.py:1-160]()

---

# Page: Web UI

# Web UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [frontend/eslint.config.cjs](frontend/eslint.config.cjs)
- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [frontend/public/index.html](frontend/public/index.html)
- [frontend/public/logo-notext.svg](frontend/public/logo-notext.svg)
- [frontend/src/api.ts](frontend/src/api.ts)
- [frontend/src/components/Code/index.tsx](frontend/src/components/Code/index.tsx)
- [frontend/src/components/Tabs/index.tsx](frontend/src/components/Tabs/index.tsx)
- [frontend/src/components/form/Checkbox/index.tsx](frontend/src/components/form/Checkbox/index.tsx)
- [frontend/src/components/index.ts](frontend/src/components/index.ts)
- [frontend/src/index.tsx](frontend/src/index.tsx)
- [frontend/src/layouts/AppLayout/hooks.ts](frontend/src/layouts/AppLayout/hooks.ts)
- [frontend/src/layouts/AppLayout/index.module.scss](frontend/src/layouts/AppLayout/index.module.scss)
- [frontend/src/layouts/AppLayout/index.tsx](frontend/src/layouts/AppLayout/index.tsx)
- [frontend/src/locale/en.json](frontend/src/locale/en.json)
- [frontend/src/pages/Runs/Details/Logs/helpers.ts](frontend/src/pages/Runs/Details/Logs/helpers.ts)
- [frontend/src/router.tsx](frontend/src/router.tsx)
- [frontend/src/routes.ts](frontend/src/routes.ts)
- [frontend/src/store.ts](frontend/src/store.ts)
- [frontend/src/types/backend.d.ts](frontend/src/types/backend.d.ts)

</details>



The `dstack` Web UI is a modern, React-based single-page application (SPA) designed to provide a visual interface for managing AI infrastructure. It leverages **TypeScript**, **Redux Toolkit**, and the **Cloudscape Design System** to offer a consistent and responsive experience for orchestrating runs, fleets, and cloud resources.

### UI to Code Mapping

The following diagram bridges the high-level UI concepts to their primary implementations in the codebase.

**Frontend Conceptual Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Resource Dashboard"]
        B["Global State"]
        C["API Integration"]
        D["Navigation"]
    end

    subgraph "Code Entity Space"
        A --> E["pages/ (Runs, Fleets, etc.)"]
        B --> F["store.ts (Redux Toolkit)"]
        C --> G["services/ (RTK Query)"]
        D --> H["router.tsx (React Router)"]
    end

    E -- "Uses" --> G
    F -- "Manages" --> G
    H -- "Mounts" --> E
```
Sources: [frontend/src/router.tsx:40-180](), [frontend/src/store.ts:27-72](), [frontend/src/api.ts:3-150]()

---

## Application Structure

The frontend is structured as a standard React application with a clear separation between presentation, state management, and API communication.

| Directory / File | Purpose |
| :--- | :--- |
| `frontend/src/App/` | Root application component, global slices, and authentication wrappers. |
| `frontend/src/pages/` | Page-level components organized by resource type (Runs, Fleets, Projects). |
| `frontend/src/components/` | Shared UI components, primarily wrapping Cloudscape Design components. |
| `frontend/src/services/` | API service definitions using RTK Query for data fetching and caching. |
| `frontend/src/routes.ts` | Centralized route definitions and path builders. |

The application uses `AppLayout` as the primary structural wrapper, providing the top navigation bar and a side navigation drawer populated based on user permissions and the current environment (e.g., `sky` vs `enterprise` modes) [frontend/src/layouts/AppLayout/index.tsx:64-148]().

**Sources:** [frontend/src/layouts/AppLayout/index.tsx:1-148](), [frontend/src/routes.ts:3-180]()

---

## Routing and Navigation

Routing is handled by `react-router-dom` in `router.tsx`. The navigation structure is hierarchical, often nesting resource details (like Logs or Metrics) under specific project contexts.

**Primary Navigation Flow**
```mermaid
graph LR
    Root["/ (App)"] --> Runs["/runs (RunList)"]
    Root --> Fleets["/fleets (FleetList)"]
    Root --> Projects["/projects (ProjectList)"]
    
    Projects --> ProjectDetails["/projects/:projectName"]
    ProjectDetails --> RunDetails["/runs/:runId"]
    RunDetails --> Logs["/logs"]
    RunDetails --> Metrics["/metrics"]
```
Sources: [frontend/src/router.tsx:40-153](), [frontend/src/routes.ts:3-120]()

The `useSideNavigation` hook dynamically generates the sidebar links, including conditional items for global administrators such as the "Users" list [frontend/src/layouts/AppLayout/hooks.ts:14-40]().

For details, see [Frontend Architecture](#8.1).

---

## State Management and API

The application utilizes **Redux Toolkit** for global state and **RTK Query** for asynchronous data fetching. The store is configured in `store.ts`, aggregating reducers for UI state (notifications, confirmation dialogs) and various API services [frontend/src/store.ts:27-49]().

- **RTK Query Services**: Each major resource has a dedicated service (e.g., `runApi`, `fleetApi`, `instanceApi`) that interacts with the backend endpoints defined in `api.ts` [frontend/src/store.ts:6-21]().
- **Authentication**: Supports multiple providers including GitHub, Okta, EntraID, and Google, managed through specific callback routes [frontend/src/router.tsx:47-66]().
- **Localization**: UI strings are managed via `i18next`, with English translations stored in `en.json` [frontend/src/locale/en.json:1-100]().

**Sources:** [frontend/src/store.ts:1-76](), [frontend/src/api.ts:1-136](), [frontend/src/locale/en.json:1-91]()

---

## Resource Management Pages

The UI provides comprehensive views for managing the lifecycle of AI resources. These pages are located in the `pages/` directory and typically include list views with filtering, detail views with tabs, and creation wizards.

- **Runs and Jobs**: Monitoring execution, viewing real-time logs, and analyzing metrics [frontend/src/router.tsx:107-131]().
- **Infrastructure**: Managing `Fleets` (compute clusters), `Volumes` (storage), and `Instances` (individual VMs) [frontend/src/router.tsx:166-190]().
- **Marketplace**: Browsing `Offers` from different cloud providers to optimize cost and GPU availability [frontend/src/router.tsx:35-35]().

For details, see [Resource Pages](#8.2).

---

## Project and User Management

The Web UI includes administrative interfaces for configuring the `dstack` environment:
- **Project Settings**: Managing backends (AWS, GCP, Azure), gateways, and secrets within a specific project context [frontend/src/router.tsx:77-104]().
- **Identity**: User management, member permissions, and SSH public key configuration [frontend/src/router.tsx:30-31]().
- **Billing**: (Sky version) Managing payment methods and viewing credit history [frontend/src/api.ts:45-56]().

For details, see [Project and User Management UI](#8.3).

---
**Sources:**
- [frontend/src/router.tsx:1-190]()
- [frontend/src/store.ts:1-76]()
- [frontend/src/layouts/AppLayout/index.tsx:1-200]()
- [frontend/src/layouts/AppLayout/hooks.ts:14-101]()
- [frontend/src/api.ts:1-140]()
- [frontend/src/routes.ts:1-180]()
- [frontend/src/locale/en.json:1-100]()

---

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [frontend/eslint.config.cjs](frontend/eslint.config.cjs)
- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [frontend/public/index.html](frontend/public/index.html)
- [frontend/public/logo-notext.svg](frontend/public/logo-notext.svg)
- [frontend/src/App/Login/EntraID/LoginByEntraID/index.tsx](frontend/src/App/Login/EntraID/LoginByEntraID/index.tsx)
- [frontend/src/App/Login/EntraID/LoginByEntraIDCallback/index.tsx](frontend/src/App/Login/EntraID/LoginByEntraIDCallback/index.tsx)
- [frontend/src/App/helpers.ts](frontend/src/App/helpers.ts)
- [frontend/src/api.ts](frontend/src/api.ts)
- [frontend/src/components/Code/index.tsx](frontend/src/components/Code/index.tsx)
- [frontend/src/components/Tabs/index.tsx](frontend/src/components/Tabs/index.tsx)
- [frontend/src/components/form/Checkbox/index.tsx](frontend/src/components/form/Checkbox/index.tsx)
- [frontend/src/components/index.ts](frontend/src/components/index.ts)
- [frontend/src/index.tsx](frontend/src/index.tsx)
- [frontend/src/layouts/AppLayout/hooks.ts](frontend/src/layouts/AppLayout/hooks.ts)
- [frontend/src/layouts/AppLayout/index.module.scss](frontend/src/layouts/AppLayout/index.module.scss)
- [frontend/src/layouts/AppLayout/index.tsx](frontend/src/layouts/AppLayout/index.tsx)
- [frontend/src/locale/en.json](frontend/src/locale/en.json)
- [frontend/src/pages/Runs/Details/Logs/helpers.ts](frontend/src/pages/Runs/Details/Logs/helpers.ts)
- [frontend/src/router.tsx](frontend/src/router.tsx)
- [frontend/src/routes.ts](frontend/src/routes.ts)
- [frontend/src/services/auth.ts](frontend/src/services/auth.ts)
- [frontend/src/store.ts](frontend/src/store.ts)
- [frontend/src/types/backend.d.ts](frontend/src/types/backend.d.ts)

</details>



The `dstack` frontend is a modern Single Page Application (SPA) built with **React** and **TypeScript**. It utilizes the **Cloudscape Design System** for its UI components and **Redux Toolkit (RTK)** for state management and API communication. The architecture is designed to support two distinct flavors of the product: `sky` (SaaS) and `enterprise`, controlled via build-time environment variables [frontend/package.json:11-13]().

## System Structure and Build Workflow

The frontend build system is based on **Webpack** and **Babel**. It supports a development workflow with Hot Module Replacement (HMR) and a production build process that optimizes assets for deployment.

### Build Configuration
The build process is managed via `npm` scripts in `package.json` [frontend/package.json:9-20]().
*   **Development**: `npm run start` or `npm run start-sky` launches the `webpack-dev-server` [frontend/package.json:10-11]().
*   **Production**: `npm run build` generates optimized assets in the `dist` folder [frontend/package.json:12-13]().
*   **Linting**: Uses `eslint` with a custom configuration and `prettier` for code formatting [frontend/package.json:14-15]().

### Core Technologies
| Category | Technology |
| :--- | :--- |
| **Framework** | React 18 [frontend/package-lock.json:31]() |
| **Language** | TypeScript 5.7 [frontend/package-lock.json:116]() |
| **UI Library** | Cloudscape Design System [frontend/package-lock.json:15]() |
| **State/API** | Redux Toolkit & RTK Query [frontend/package-lock.json:19]() |
| **Routing** | React Router 6 [frontend/package-lock.json:39]() |
| **Internationalization** | i18next [frontend/package-lock.json:25]() |

**Sources:** [frontend/package.json:1-139](), [frontend/package-lock.json:1-123]()

## Routing and Navigation

Routing is implemented using `createBrowserRouter` from `react-router-dom`. The application structure follows a hierarchical pattern where the `App` component serves as the root, wrapping all authenticated routes.

### Route Definition
Routes are centralized in `routes.ts` as a nested object of templates and formatters [frontend/src/routes.ts:3-158](). This ensures type-safety when navigating between pages.

### Application Layout
The `AppLayout` component [frontend/src/layouts/AppLayout/index.tsx:64]() provides the primary shell, including:
*   **TopNavigation**: Handles identity, documentation links, theme toggling, and user profile actions [frontend/src/layouts/AppLayout/index.tsx:152-205]().
*   **SideNavigation**: Generated dynamically via the `useSideNavigation` hook [frontend/src/layouts/AppLayout/hooks.ts:14](). It filters links based on the user's `GlobalUserRole` and the `UI_VERSION` (e.g., hiding billing in enterprise mode) [frontend/src/layouts/AppLayout/hooks.ts:18-58]().

### Navigation Data Flow
The following diagram illustrates how route definitions in `routes.ts` are consumed by the `router.tsx` and the `AppLayout` to render the UI.

**Title: Navigation Entity Mapping**
```mermaid
graph TD
    subgraph "Code Entities"
        ROUTES["ROUTES (routes.ts)"]
        Router["router (router.tsx)"]
        SideNav["useSideNavigation (hooks.ts)"]
        AppLayout["AppLayout (index.tsx)"]
    end

    ROUTES -- "Template Strings" --> Router
    ROUTES -- "Formatters" --> SideNav
    SideNav -- "navLinks" --> AppLayout
    Router -- "Outlet" --> AppLayout
    
    subgraph "Page Components"
        RunList["RunList"]
        FleetList["FleetList"]
        ProjectSettings["ProjectSettings"]
    end
    
    Router --> RunList
    Router --> FleetList
    Router --> ProjectSettings
```
**Sources:** [frontend/src/routes.ts:1-158](), [frontend/src/router.tsx:1-174](), [frontend/src/layouts/AppLayout/index.tsx:1-205](), [frontend/src/layouts/AppLayout/hooks.ts:1-101]()

## State Management and API Layer

The frontend uses **Redux Toolkit** for both local state (slices) and remote data fetching (RTK Query).

### Redux Store
The store is configured in `store.ts` [frontend/src/store.ts:27-72](). It aggregates:
1.  **Local Slices**: `app` (general UI state), `notifications`, and `confirmation` [frontend/src/store.ts:29-31]().
2.  **API Services**: Multiple RTK Query services partitioned by resource type (e.g., `runApi`, `fleetApi`, `projectApi`) [frontend/src/store.ts:32-48]().

### API Service Layer
API endpoints are defined using a functional approach in `api.ts` [frontend/src/api.ts:3-140](). These functions generate the URLs used by RTK Query services.

#### Authentication Service Example
The `authApi` [frontend/src/services/auth.ts:6]() demonstrates the RTK Query pattern:
*   **Endpoints**: Defines mutations for OAuth callbacks (GitHub, Okta, EntraID, Google) [frontend/src/services/auth.ts:14-110]().
*   **Hooks**: Automatically exports hooks like `useGithubAuthorizeMutation` for use in components [frontend/src/services/auth.ts:113-126]().

**Title: API and State Data Flow**
```mermaid
graph LR
    subgraph "Server API"
        FastAPI["FastAPI Endpoints"]
    end

    subgraph "Frontend Service Layer"
        API_Definitions["API Constants (api.ts)"]
        RTK_Query["RTK Query Services (e.g. authApi.ts)"]
    end

    subgraph "Redux Store"
        Store["Store (store.ts)"]
        AppSlice["AppSlice (slice.ts)"]
    end

    FastAPI <--> RTK_Query
    API_Definitions --> RTK_Query
    RTK_Query --> Store
    AppSlice --> Store
    Store --> UI["React Components"]
```
**Sources:** [frontend/src/store.ts:1-76](), [frontend/src/api.ts:1-140](), [frontend/src/services/auth.ts:1-127]()

## Component Library and UI Patterns

The application heavily relies on the `@cloudscape-design/components` library, which is re-exported and extended in `frontend/src/components/index.ts` [frontend/src/components/index.ts:1-105]().

### Custom Component Extensions
Beyond the standard Cloudscape components, `dstack` implements several specialized UI patterns:
*   **Form Wrappers**: Simplified form components like `FormInput`, `FormSelect`, and `FormCodeEditor` that integrate with `react-hook-form` [frontend/src/components/index.ts:77-83]().
*   **Confirmation Logic**: A global `ConfirmationDialog` controlled via Redux to handle destructive actions like deleting runs or backends [frontend/src/components/index.ts:93]().
*   **Code and Logs**: Specialized components for rendering logs and code snippets with syntax highlighting [frontend/src/components/index.ts:94,102]().

### Internationalization (i18n)
All user-facing strings are managed via `i18next`. The primary locale file `en.json` contains translations organized by feature area: `common`, `auth`, `navigation`, `backend`, `gateway`, and `projects` [frontend/src/locale/en.json:1-194]().

**Sources:** [frontend/src/components/index.ts:1-105](), [frontend/src/locale/en.json:1-194]()

## Development Workflow

### Pre-commit Hooks
The project enforces code quality through `pre-commit` hooks defined in the root directory. For the frontend, it triggers `npm install` and `npm run pre-commit` whenever files in the `frontend/` directory are modified [.pre-commit-config.yaml:28-33]().

### Code Generation
The frontend uses `@rtk-query/codegen-openapi` to generate TypeScript types and API hooks from the backend's OpenAPI schema [frontend/package.json:18](). This ensures that the frontend data models stay in sync with the FastAPI server implementation.

**Sources:** [.pre-commit-config.yaml:1-34](), [frontend/package.json:1-139]()

---

# Page: Resource Pages

# Resource Pages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/hooks/useCheckingForFleetsInProjectsOfMember.ts](frontend/src/hooks/useCheckingForFleetsInProjectsOfMember.ts)
- [frontend/src/libs/filters.test.ts](frontend/src/libs/filters.test.ts)
- [frontend/src/libs/filters.ts](frontend/src/libs/filters.ts)
- [frontend/src/libs/run.ts](frontend/src/libs/run.ts)
- [frontend/src/pages/Fleets/List/hooks.tsx](frontend/src/pages/Fleets/List/hooks.tsx)
- [frontend/src/pages/Fleets/List/index.tsx](frontend/src/pages/Fleets/List/index.tsx)
- [frontend/src/pages/Fleets/List/styles.module.scss](frontend/src/pages/Fleets/List/styles.module.scss)
- [frontend/src/pages/Instances/List/hooks/useFilters.ts](frontend/src/pages/Instances/List/hooks/useFilters.ts)
- [frontend/src/pages/Instances/List/index.tsx](frontend/src/pages/Instances/List/index.tsx)
- [frontend/src/pages/Models/Details/helpers.ts](frontend/src/pages/Models/Details/helpers.ts)
- [frontend/src/pages/Models/Details/index.tsx](frontend/src/pages/Models/Details/index.tsx)
- [frontend/src/pages/Models/Details/styles.module.scss](frontend/src/pages/Models/Details/styles.module.scss)
- [frontend/src/pages/Models/List/hooks.tsx](frontend/src/pages/Models/List/hooks.tsx)
- [frontend/src/pages/Models/List/index.tsx](frontend/src/pages/Models/List/index.tsx)
- [frontend/src/pages/Models/List/types.ts](frontend/src/pages/Models/List/types.ts)
- [frontend/src/pages/Models/helpers.ts](frontend/src/pages/Models/helpers.ts)
- [frontend/src/pages/Offers/List/helpers.tsx](frontend/src/pages/Offers/List/helpers.tsx)
- [frontend/src/pages/Offers/List/hooks/useFilters.ts](frontend/src/pages/Offers/List/hooks/useFilters.ts)
- [frontend/src/pages/Offers/List/index.tsx](frontend/src/pages/Offers/List/index.tsx)
- [frontend/src/pages/Offers/ListPage.tsx](frontend/src/pages/Offers/ListPage.tsx)
- [frontend/src/pages/Project/Details/Settings/styles.module.scss](frontend/src/pages/Project/Details/Settings/styles.module.scss)
- [frontend/src/pages/Runs/Details/Jobs/Details/JobDetails/index.tsx](frontend/src/pages/Runs/Details/Jobs/Details/JobDetails/index.tsx)
- [frontend/src/pages/Runs/Details/Jobs/Details/index.tsx](frontend/src/pages/Runs/Details/Jobs/Details/index.tsx)
- [frontend/src/pages/Runs/Details/Jobs/List/helpers.ts](frontend/src/pages/Runs/Details/Jobs/List/helpers.ts)
- [frontend/src/pages/Runs/Details/Jobs/List/hooks.tsx](frontend/src/pages/Runs/Details/Jobs/List/hooks.tsx)
- [frontend/src/pages/Runs/Details/Jobs/List/index.tsx](frontend/src/pages/Runs/Details/Jobs/List/index.tsx)
- [frontend/src/pages/Runs/Details/RunDetails/index.tsx](frontend/src/pages/Runs/Details/RunDetails/index.tsx)
- [frontend/src/pages/Runs/Details/index.tsx](frontend/src/pages/Runs/Details/index.tsx)
- [frontend/src/pages/Runs/Launch/helpers/templateResources.test.ts](frontend/src/pages/Runs/Launch/helpers/templateResources.test.ts)
- [frontend/src/pages/Runs/Launch/helpers/templateResources.ts](frontend/src/pages/Runs/Launch/helpers/templateResources.ts)
- [frontend/src/pages/Runs/Launch/hooks/useGenerateYaml.ts](frontend/src/pages/Runs/Launch/hooks/useGenerateYaml.ts)
- [frontend/src/pages/Runs/Launch/index.tsx](frontend/src/pages/Runs/Launch/index.tsx)
- [frontend/src/pages/Runs/List/Preferences/consts.ts](frontend/src/pages/Runs/List/Preferences/consts.ts)
- [frontend/src/pages/Runs/List/Preferences/index.tsx](frontend/src/pages/Runs/List/Preferences/index.tsx)
- [frontend/src/pages/Runs/List/helpers.ts](frontend/src/pages/Runs/List/helpers.ts)
- [frontend/src/pages/Runs/List/hooks/useColumnsDefinitions.tsx](frontend/src/pages/Runs/List/hooks/useColumnsDefinitions.tsx)
- [frontend/src/pages/Runs/List/hooks/useFilters.ts](frontend/src/pages/Runs/List/hooks/useFilters.ts)
- [frontend/src/pages/Runs/List/index.tsx](frontend/src/pages/Runs/List/index.tsx)
- [frontend/src/pages/Runs/List/styles.module.scss](frontend/src/pages/Runs/List/styles.module.scss)
- [frontend/src/pages/Runs/index.ts](frontend/src/pages/Runs/index.ts)
- [frontend/src/pages/Runs/utils.ts](frontend/src/pages/Runs/utils.ts)
- [frontend/src/pages/Volumes/List/hooks.tsx](frontend/src/pages/Volumes/List/hooks.tsx)
- [frontend/src/pages/Volumes/List/index.tsx](frontend/src/pages/Volumes/List/index.tsx)
- [frontend/src/services/fleet.ts](frontend/src/services/fleet.ts)
- [frontend/src/services/run.ts](frontend/src/services/run.ts)
- [frontend/src/services/volume.ts](frontend/src/services/volume.ts)
- [frontend/src/types/gpu.d.ts](frontend/src/types/gpu.d.ts)
- [frontend/src/types/run.d.ts](frontend/src/types/run.d.ts)

</details>



Resource pages in the `dstack` Web UI provide comprehensive interfaces for managing and monitoring the lifecycle of AI orchestration entities, including **Runs**, **Fleets**, **Volumes**, **Models**, **Instances**, and **Offers**. These pages utilize a standardized pattern of list views with advanced filtering and detail views with real-time state updates.

## Core Resource Pattern

Most resource pages follow a structured implementation pattern using the `@cloudscape-design/components` library:
1.  **List View**: Implemented using `Table` or `Cards` components, powered by `useCollection` and `useInfiniteScroll` hooks [frontend/src/pages/Runs/List/index.tsx:55-82]().
2.  **Filtering**: Property-based filtering via `PropertyFilter`, which translates UI tokens into API request parameters [frontend/src/libs/filters.ts:1-19]().
3.  **Detail View**: Multi-tab interfaces (Details, Logs, Metrics, Events) driven by React Router and RTK Query polling [frontend/src/pages/Runs/Details/index.tsx:173-200]().

### UI to Code Entity Mapping

The following diagram bridges user-facing resource names to their corresponding frontend implementations and data structures.

**UI Component to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        RUNS["Runs List/Details"]
        FLEETS["Fleets List"]
        MODELS["Model Playground"]
        OFFERS["GPU Offers"]
    end

    subgraph "Code Entity Space (Frontend)"
        RUN_COMP["RunList Component"]
        RUN_HOOK["useColumnsDefinitions"]
        FLEET_COMP["FleetList Component"]
        MODEL_DETAILS["ModelDetails Component"]
        OFFER_LIST["OfferList Component"]
        
        API_RUN["useLazyGetRunsQuery"]
        API_FLEET["useLazyGetFleetsQuery"]
        API_GPU["useGetGpusListQuery"]
    end

    RUNS --> RUN_COMP
    RUN_COMP --> RUN_HOOK
    RUN_COMP --> API_RUN
    
    FLEETS --> FLEET_COMP
    FLEET_COMP --> API_FLEET
    
    MODELS --> MODEL_DETAILS
    MODELS --> API_RUN
    
    OFFERS --> OFFER_LIST
    OFFER_LIST --> API_GPU
```
Sources: [frontend/src/pages/Runs/List/index.tsx:11-24](), [frontend/src/pages/Fleets/List/index.tsx:10-15](), [frontend/src/pages/Models/Details/index.tsx:32-40](), [frontend/src/pages/Offers/List/index.tsx:7-10]().

---

## Runs

The Runs page is the primary interface for tracking workloads. It supports various run types: `task`, `dev-environment`, and `service` [frontend/src/types/run.d.ts:160-171]().

### List View and Filtering
The `RunList` component uses `useFilters` to manage state for `only_active`, `project_name`, and `username` [frontend/src/pages/Runs/List/hooks/useFilters.ts:18-23]().
*   **Real-time Updates**: Data is fetched using `useInfiniteScroll` which wraps `useLazyGetRunsQuery` [frontend/src/pages/Runs/List/index.tsx:55-59]().
*   **Actions**: Supports bulk `stop` and `abort` operations [frontend/src/pages/Runs/List/index.tsx:97-107]().

### Details View
The `RunDetails` component displays metadata including backend, region, resources, and price [frontend/src/pages/Runs/Details/RunDetails/index.tsx:104-160]().
*   **Status Logic**: Run status is derived from the latest job submission if the run is in a finished state [frontend/src/pages/Runs/Details/RunDetails/index.tsx:70-76]().
*   **Tabs**: Organized into `Details`, `Logs`, `Metrics`, and `Events` [frontend/src/pages/Runs/Details/index.tsx:174-196]().

**Run State Data Flow**
```mermaid
sequenceDiagram
    participant UI as RunDetails Component
    participant RTK as useGetRunQuery
    participant API as dstack Server API
    participant BUS as react-bus (RUN_DETAILS_REFRESH_LIST_EVENT)

    UI->>RTK: Mount with runId & projectName
    RTK->>API: GET /projects/{p}/runs/{id}
    API-->>RTK: Returns IRun object
    RTK-->>UI: Update runData
    Note over UI: Polling every 10s
    BUS->>UI: Event: Refresh Requested
    UI->>RTK: refetch()
```
Sources: [frontend/src/pages/Runs/Details/index.tsx:32-42](), [frontend/src/pages/Runs/Details/RunDetails/index.tsx:51-56]().

---

## Fleets and Volumes

### Fleets
Fleets represent clusters of instances. The `FleetList` displays the status, backend, and resource capacity of each fleet [frontend/src/pages/Fleets/List/hooks.tsx:66-100]().
*   **Resource Formatting**: Uses `formatFleetResources` and `formatFleetBackend` to prettify technical specs [frontend/src/pages/Fleets/List/hooks.tsx:91-99]().
*   **Instance Linking**: Provides a direct link to filtered instances belonging to the fleet [frontend/src/pages/Fleets/List/hooks.tsx:105-108]().

### Volumes
The Volumes page manages persistent storage.
*   **Columns**: Includes `name`, `project`, `backend`, `region`, and `status` [frontend/src/pages/Volumes/List/hooks.tsx:60-95]().
*   **Cost Tracking**: Displays both the unit price and total accumulated cost [frontend/src/pages/Volumes/List/hooks.tsx:107-119]().

---

## Models (Playground)

The Model Details page provides an interactive chat interface for runs configured as services with a `model` specification [frontend/src/pages/Models/Details/index.tsx:139-148]().

*   **OpenAI Integration**: Uses the `openai` JS client to communicate with the `dstack` gateway, utilizing the run's base URL and user auth token [frontend/src/pages/Models/Details/index.tsx:124-129]().
*   **Streaming**: Supports real-time token streaming for assistant responses [frontend/src/pages/Models/Details/index.tsx:183-201]().
*   **Code Generation**: Provides snippets for `curl` and `python` to help users integrate the model into their own applications [frontend/src/pages/Models/Details/index.tsx:52-55]().

---

## Offers and Instances

### GPU Offers
The Offers page (`OfferList`) acts as a search engine for cloud GPU availability.
*   **Query Construction**: Translates UI filters (GPU count, memory range, backends) into a `TGpusListQueryParams` object [frontend/src/pages/Offers/List/index.tsx:15-72]().
*   **Grouping**: Supports grouping by `gpu_name`, `backend`, or `region` to compare prices across providers [frontend/src/pages/Offers/List/index.tsx:108-120]().

### Instances
The Instances page provides a low-level view of virtual machines provisioned by `dstack`.
*   **Filtering**: Advanced filtering by `fleet_ids`, `status`, and `project_name` [frontend/src/pages/Instances/List/hooks/useFilters.ts:1-20]().

---

## Helper Functions and Utilities

| Function | Purpose | Location |
| :--- | :--- | :--- |
| `getStatusIconType` | Maps resource status to Cloudscape status types (`success`, `error`, `in-progress`) | [frontend/src/libs/run.ts:12-39]() |
| `formatResources` | Converts raw resource specs (CPUs, MiB) into human-readable strings | [frontend/src/libs/run.ts:5]() |
| `getRunListItemPrice` | Calculates total price for multi-job runs | [frontend/src/pages/Runs/List/helpers.ts:44-60]() |
| `tokensToRequestParams` | Converts UI property filter tokens into API-compatible query parameters | [frontend/src/libs/filters.ts:17]() |

Sources: [frontend/src/libs/run.ts:1-40](), [frontend/src/pages/Runs/List/helpers.ts:1-111](), [frontend/src/libs/filters.ts:1-20]().

---

# Page: Project and User Management UI

# Project and User Management UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/App/Login/EnterpriseLogin/index.tsx](frontend/src/App/Login/EnterpriseLogin/index.tsx)
- [frontend/src/App/Login/EnterpriseLogin/styles.module.scss](frontend/src/App/Login/EnterpriseLogin/styles.module.scss)
- [frontend/src/App/Login/EntraID/LoginByEntraID/styles.module.scss](frontend/src/App/Login/EntraID/LoginByEntraID/styles.module.scss)
- [frontend/src/App/Login/LoginByGithub/index.tsx](frontend/src/App/Login/LoginByGithub/index.tsx)
- [frontend/src/App/Login/LoginByGithub/styles.module.scss](frontend/src/App/Login/LoginByGithub/styles.module.scss)
- [frontend/src/App/Login/LoginByGoogle/index.tsx](frontend/src/App/Login/LoginByGoogle/index.tsx)
- [frontend/src/App/Login/LoginByGoogle/styles.module.scss](frontend/src/App/Login/LoginByGoogle/styles.module.scss)
- [frontend/src/App/Login/LoginByGoogleCallback/index.tsx](frontend/src/App/Login/LoginByGoogleCallback/index.tsx)
- [frontend/src/App/index.tsx](frontend/src/App/index.tsx)
- [frontend/src/assets/icons/entraID.svg](frontend/src/assets/icons/entraID.svg)
- [frontend/src/assets/icons/google.svg](frontend/src/assets/icons/google.svg)
- [frontend/src/components/FileUploader/FileEntry/index.tsx](frontend/src/components/FileUploader/FileEntry/index.tsx)
- [frontend/src/hooks/usePermissionGuard.ts](frontend/src/hooks/usePermissionGuard.ts)
- [frontend/src/layouts/AppLayout/TutorialPanel/constants.tsx](frontend/src/layouts/AppLayout/TutorialPanel/constants.tsx)
- [frontend/src/layouts/AppLayout/TutorialPanel/hooks.ts](frontend/src/layouts/AppLayout/TutorialPanel/hooks.ts)
- [frontend/src/libs/fetchBaseQueryHeaders.ts](frontend/src/libs/fetchBaseQueryHeaders.ts)
- [frontend/src/libs/serverErrors.ts](frontend/src/libs/serverErrors.ts)
- [frontend/src/pages/Fleets/Add/FleetFormFields/constants.tsx](frontend/src/pages/Fleets/Add/FleetFormFields/constants.tsx)
- [frontend/src/pages/Fleets/Add/FleetFormFields/index.tsx](frontend/src/pages/Fleets/Add/FleetFormFields/index.tsx)
- [frontend/src/pages/Fleets/Add/FleetFormFields/type.ts](frontend/src/pages/Fleets/Add/FleetFormFields/type.ts)
- [frontend/src/pages/Fleets/Add/index.tsx](frontend/src/pages/Fleets/Add/index.tsx)
- [frontend/src/pages/Project/Add/index.tsx](frontend/src/pages/Project/Add/index.tsx)
- [frontend/src/pages/Project/CreateWizard/constants.ts](frontend/src/pages/Project/CreateWizard/constants.ts)
- [frontend/src/pages/Project/CreateWizard/index.tsx](frontend/src/pages/Project/CreateWizard/index.tsx)
- [frontend/src/pages/Project/Details/Settings/index.tsx](frontend/src/pages/Project/Details/Settings/index.tsx)
- [frontend/src/pages/Project/List/index.tsx](frontend/src/pages/Project/List/index.tsx)
- [frontend/src/pages/Project/Members/index.tsx](frontend/src/pages/Project/Members/index.tsx)
- [frontend/src/pages/Project/Members/types.ts](frontend/src/pages/Project/Members/types.ts)
- [frontend/src/pages/Project/hooks/useCheckAvailableProjectPermission.ts](frontend/src/pages/Project/hooks/useCheckAvailableProjectPermission.ts)
- [frontend/src/pages/Project/hooks/useConfigProjectCliComand.ts](frontend/src/pages/Project/hooks/useConfigProjectCliComand.ts)
- [frontend/src/pages/User/Details/Billing/index.tsx](frontend/src/pages/User/Details/Billing/index.tsx)
- [frontend/src/pages/User/Details/Payments/index.tsx](frontend/src/pages/User/Details/Payments/index.tsx)
- [frontend/src/pages/User/Details/Projects/index.tsx](frontend/src/pages/User/Details/Projects/index.tsx)
- [frontend/src/pages/User/Details/Settings/index.tsx](frontend/src/pages/User/Details/Settings/index.tsx)
- [frontend/src/pages/User/Details/index.tsx](frontend/src/pages/User/Details/index.tsx)
- [frontend/src/pages/User/Details/types.ts](frontend/src/pages/User/Details/types.ts)
- [frontend/src/pages/User/Edit/index.tsx](frontend/src/pages/User/Edit/index.tsx)
- [frontend/src/pages/User/Form/index.tsx](frontend/src/pages/User/Form/index.tsx)
- [frontend/src/pages/User/Form/types.ts](frontend/src/pages/User/Form/types.ts)
- [frontend/src/pages/User/List/index.tsx](frontend/src/pages/User/List/index.tsx)
- [frontend/src/services/user.ts](frontend/src/services/user.ts)
- [frontend/src/types/index.ts](frontend/src/types/index.ts)
- [frontend/src/types/project.d.ts](frontend/src/types/project.d.ts)
- [frontend/src/types/user.d.ts](frontend/src/types/user.d.ts)
- [mkdocs/terms.md](mkdocs/terms.md)
- [src/dstack/_internal/cli/commands/ps.py](src/dstack/_internal/cli/commands/ps.py)
- [src/tests/_internal/server/services/runs/test_runs.py](src/tests/_internal/server/services/runs/test_runs.py)
- [src/tests/api/test_runs.py](src/tests/api/test_runs.py)

</details>



The Project and User Management UI provides the frontend interface for orchestrating multi-tenant environments, managing authentication flows, and configuring project-specific resources like secrets and member permissions. It is built using React and the Cloudscape Design System, interacting with the FastAPI backend via Redux Toolkit (RTK) Query.

## Project Management

Projects in `dstack` serve as the primary container for runs, fleets, and secrets. The UI supports the full lifecycle from creation via a wizard to fine-grained permission management.

### Project Creation Wizard
The `CreateProjectWizard` `[frontend/src/pages/Project/CreateWizard/index.tsx:78-78]()` facilitates a multi-step setup process:
1.  **Project Details**: Selection of project name and visibility `[frontend/src/pages/Project/CreateWizard/index.tsx:51-56]()`.
2.  **Backend Configuration**: Choosing between "GPU Marketplace" (using `dstack` managed backends) or "Own Cloud" (AWS, GCP, Azure, etc.) `[frontend/src/pages/Project/CreateWizard/index.tsx:147-156]()`.
3.  **Default Fleet**: Optional configuration of a default fleet, including min/max instances and idle duration `[frontend/src/pages/Project/CreateWizard/index.tsx:61-75]()`.

### Project Settings and Configuration
The `ProjectSettings` component `[frontend/src/pages/Project/Details/Settings/index.tsx:60-60]()` acts as the central hub for modifying existing projects. It includes:
*   **CLI Configuration**: A dedicated section providing the `dstack config` command tailored to the specific project `[frontend/src/pages/Project/Details/Settings/index.tsx:67-67]()`.
*   **Backend Management**: Integration with `BackendsTable` to add or edit cloud provider credentials `[frontend/src/pages/Project/Details/Settings/index.tsx:142-147]()`.
*   **Secrets**: Interface for managing project-level environment secrets via `ProjectSecrets` `[frontend/src/pages/Project/Details/Settings/index.tsx:50-50]()`.
*   **Danger Zone**: Functionality for deleting projects, governed by the `useDeleteProject` hook `[frontend/src/pages/Project/Details/Settings/index.tsx:77-77]()`.

### Member Permissions
Project access is controlled through roles: `admin`, `manager`, and `user` `[frontend/src/types/project.d.ts:55-55]()`. The `ProjectMembers` component `[frontend/src/pages/Project/Members/index.tsx:32-32]()` handles:
*   **Invitation**: Adding users by username using `UserAutosuggest` `[frontend/src/pages/Project/Members/index.tsx:24-24]()`.
*   **Role Assignment**: Mapping project-specific roles to users `[frontend/src/pages/Project/Members/index.tsx:81-85]()`.
*   **Self-Service**: UI for joining or leaving public projects `[frontend/src/pages/Project/Members/index.tsx:141-175]()`.

**Sources:**
*   `frontend/src/pages/Project/CreateWizard/index.tsx`
*   `frontend/src/pages/Project/Details/Settings/index.tsx`
*   `frontend/src/pages/Project/Members/index.tsx`
*   `frontend/src/types/project.d.ts`

## User Management and Authentication

`dstack` supports multiple authentication providers, including GitHub, Google, Okta, and Microsoft Entra ID.

### Authentication Flows
The UI dynamically renders login options based on the server's configuration.
*   **GitHub Auth**: Uses `useGithubAuthorizeMutation` to retrieve an authorization URL and redirects the user `[frontend/src/App/Login/LoginByGithub/index.tsx:125-134]()`.
*   **Enterprise Login**: The `EnterpriseLogin` component `[frontend/src/App/Login/EnterpriseLogin/index.tsx:18-18]()` checks for enabled providers (Okta, Entra ID, Google) and renders the respective login buttons `[frontend/src/App/Login/EnterpriseLogin/index.tsx:39-42]()`.
*   **Token-based Auth**: Fallback for CLI-based or manual token entry `[frontend/src/App/Login/EnterpriseLogin/index.tsx:46-46]()`.

### User Administration
Admin users can manage the global user list via `UserList` `[frontend/src/pages/User/List/index.tsx:17-17]()`.
*   **Lifecycle**: Creation, editing, and deletion of user accounts `[frontend/src/pages/User/List/index.tsx:86-106]()`.
*   **Global Roles**: Assigning `admin` or `user` roles at the system level `[frontend/src/pages/User/List/index.tsx:112-118]()`.
*   **Token Refresh**: Admins can force-refresh a user's API token via the `UserEdit` page `[frontend/src/pages/User/Edit/index.tsx:54-79]()`.

**Sources:**
*   `frontend/src/App/Login/LoginByGithub/index.tsx`
*   `frontend/src/App/Login/EnterpriseLogin/index.tsx`
*   `frontend/src/pages/User/List/index.tsx`
*   `frontend/src/pages/User/Edit/index.tsx`

## Data Flow and Logic

The frontend utilizes a "Service Layer" pattern where React components interact with the backend through auto-generated hooks from RTK Query.

### System Entity Mapping
| UI Component | Backend Service / Hook | Data Model |
| :--- | :--- | :--- |
| `ProjectSettings` | `useGetProjectQuery` `[frontend/src/services/project.ts]()` | `IProject` `[frontend/src/types/project.d.ts:25-34]()` |
| `ProjectMembers` | `useUpdateProjectMembersMutation` `[frontend/src/services/project.ts]()` | `IProjectMember` `[frontend/src/types/project.d.ts:41-45]()` |
| `UserList` | `useLazyGetUserListQuery` `[frontend/src/services/user.ts]()` | `IUser` `[frontend/src/types/user.d.ts]()` |
| `CreateProjectWizard` | `useCreateWizardProjectMutation` `[frontend/src/services/project.ts]()` | `TCreateWizardProjectParams` `[frontend/src/types/project.d.ts:1-8]()` |

### Project Permission Logic
The UI implements client-side permission checks to enable/disable actions before they reach the backend.

**Diagram: Project Permission Resolution**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["Current User"]
        Action["Can Delete Project?"]
    end

    subgraph "Code Entity Space"
        Hook["useCheckAvailableProjectPermission"]
        Model["IProject"]
        Role["TProjectRole"]
        GlobalRole["global_role"]
    end

    User --> Hook
    Hook --> Model
    Model --> Role
    User --> GlobalRole
    
    Hook -- "check isAvailableDeletingPermission" --> Action
    Role -- "admin/manager" --> Hook
    GlobalRole -- "admin" --> Hook
```
**Sources:**
*   `frontend/src/pages/Project/hooks/useCheckAvailableProjectPermission.ts`
*   `frontend/src/types/project.d.ts`
*   `frontend/src/pages/Project/Details/Settings/index.tsx`

### User Management Workflow
The following diagram illustrates the interaction between the User Management UI and the underlying API services.

**Diagram: User Management Data Flow**
```mermaid
sequenceDiagram
    participant UI as UserList (frontend)
    participant Hook as useInfiniteScroll
    participant API as useLazyGetUserListQuery
    participant Backend as FastAPI /users/

    UI->>Hook: Initialize with name_pattern
    Hook->>API: trigger(args)
    API->>Backend: GET /users?limit=50
    Backend-->>API: IUser[] + total_count
    API-->>Hook: data
    Hook-->>UI: items
    
    Note over UI, Backend: User Deletion Flow
    UI->>UI: deleteSelectedUserHandler()
    UI->>API: useDeleteUsersMutation(usernames)
    API->>Backend: DELETE /users
    Backend-->>API: 204 No Content
    API->>UI: refreshList()
```
**Sources:**
*   `frontend/src/pages/User/List/index.tsx:28-35]()`
*   `frontend/src/pages/User/List/index.tsx:86-100]()`
*   `frontend/src/services/user.ts`

## Onboarding and Tutorials
The UI includes a `TutorialPanel` to guide new users through the initial setup. The `useTutorials` hook `[frontend/src/layouts/AppLayout/TutorialPanel/hooks.ts:30-30]()` tracks completion of:
1.  **Project Creation**: Checked via `useGetProjectsQuery` `[frontend/src/layouts/AppLayout/TutorialPanel/hooks.ts:91-99]()`.
2.  **CLI Configuration**: Checked by detecting if any runs have been submitted via `useGetRunsQuery` `[frontend/src/layouts/AppLayout/TutorialPanel/hooks.ts:64-64]()`.
3.  **Billing Setup**: (In Sky version) Checked via `useGetUserBillingInfoQuery` `[frontend/src/layouts/AppLayout/TutorialPanel/hooks.ts:63-63]()`.

**Sources:**
*   `frontend/src/layouts/AppLayout/TutorialPanel/hooks.ts`
*   `frontend/src/layouts/AppLayout/TutorialPanel/constants.tsx`

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/docs.yaml](.github/workflows/docs.yaml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE.md](LICENSE.md)
- [contributing/ARCHITECTURE.md](contributing/ARCHITECTURE.md)
- [contributing/BACKENDS.md](contributing/BACKENDS.md)
- [contributing/DEVELOPMENT.md](contributing/DEVELOPMENT.md)
- [contributing/FRONTEND.md](contributing/FRONTEND.md)
- [contributing/LOCKING.md](contributing/LOCKING.md)
- [contributing/MIGRATIONS.md](contributing/MIGRATIONS.md)
- [contributing/RELEASE.md](contributing/RELEASE.md)
- [contributing/RUNS-AND-JOBS.md](contributing/RUNS-AND-JOBS.md)
- [docker/base/Dockerfile](docker/base/Dockerfile)
- [docker/base/README.md](docker/base/README.md)
- [docker/server/README.md](docker/server/README.md)
- [docker/server/docker-compose.yml](docker/server/docker-compose.yml)
- [scripts/build_frontend.sh](scripts/build_frontend.sh)
- [src/dstack/_internal/server/services/placement.py](src/dstack/_internal/server/services/placement.py)
- [src/dstack/version.py](src/dstack/version.py)

</details>



This page provides comprehensive information for developers who want to contribute to the `dstack` project. It covers building, testing, and understanding the CI/CD infrastructure that powers the project.

For deep dives into specific areas, see the child pages:
- **[Build System](#9.1)** — Details on building Python packages, Go binaries, and Docker images.
- **[CI/CD Pipeline](#9.2)** — Explanation of GitHub Actions workflows and artifact management.
- **[Testing](#9.3)** — Comprehensive guide to the Python and Go test suites.
- **[Documentation System](#9.4)** — How the MkDocs-based documentation is structured and generated.
- **[Release Process](#9.5)** — The lifecycle of a release from versioning to publication.

## Development Environment Setup

Setting up the development environment involves cloning the repository, installing required dependencies, and configuring the necessary tools.

### Prerequisites

Before setting up the development environment, ensure you have:
- **Python 3.11+**: The primary language for the server and CLI.
- **Go 1.23.0+**: Used for the `runner` and `shim` components.
- **Node.js & npm**: Required for building the React-based Web UI.
- **uv**: The recommended package manager for Python dependencies.

### Setup Steps

1.  **Clone the repository**:
    ```shell
    git clone https://github.com/dstackai/dstack
    cd dstack
    ```
2.  **Install uv**:
    ```shell
    curl -LsSf https://astral.sh/uv/install.sh | sh
    ```
3.  **Install dependencies**:
    Install `dstack` with all extras and development dependencies using `uv sync` [CONTRIBUTING.md:19-21]().
    ```shell
    uv sync --all-extras
    ```
4.  **Install pre-commits**:
    `dstack` uses `ruff` for formatting and linting [CONTRIBUTING.md:42-47]().
    ```shell
    uv run pre-commit install
    ```

Sources: [CONTRIBUTING.md:1-75](), [.github/workflows/release.yml:18-24]()

## Repository Structure

The following diagram maps the logical components to their locations in the codebase.

### Codebase Entity Map
```mermaid
graph TD
    subgraph "Python Core (src/dstack/_internal)"
        Server["server/"]
        CoreModels["core/models/"]
        Backends["core/backends/"]
        Services["server/services/"]
    end

    subgraph "Execution Layer (runner/)"
        RunnerBin["cmd/runner/"]
        ShimBin["cmd/shim/"]
    end

    subgraph "Frontend (frontend/)"
        WebUI["src/"]
    end

    subgraph "Infrastructure"
        Workflows[".github/workflows/"]
        Docker["docker/"]
    end

    Server --- Services
    Services --- CoreModels
    Backends --- CoreModels
    RunnerBin -.-> ShimBin
```
Sources: [contributing/BACKENDS.md:106-112](), [.github/workflows/release.yml:84-85]()

## Building and Testing

### Python and Server
The server and CLI are tested using `pytest`. By default, tests use SQLite, but Postgres can be tested using the `--runpostgres` flag [CONTRIBUTING.md:59-64]().
*   **Run tests**: `uv run pytest src/tests` [CONTRIBUTING.md:55-57]().
*   **Linting**: `uv run ruff check --fix` [CONTRIBUTING.md:44-44]().

### Execution Layer (Go)
The `runner` and `shim` are Go binaries. The build process is handled in CI via `build-artifacts.yml` and `release.yml`.
*   **Runner**: Manages job execution inside the container.
*   **Shim**: Manages the container lifecycle on the host.

### Database Migrations
`dstack` uses **Alembic** for database migrations [contributing/MIGRATIONS.md:3-5](). Developers must follow the "expand and contract" pattern to maintain compatibility with multi-replica server deployments [contributing/MIGRATIONS.md:16-19]().

Sources: [CONTRIBUTING.md:49-64](), [contributing/MIGRATIONS.md:1-20]()

## CI/CD and Release

The project uses GitHub Actions to automate testing and distribution.

### Workflow Pipeline
```mermaid
graph LR
    Push["git push"] --> Build["build.yml"]
    Tag["git tag"] --> Release["release.yml"]
    
    subgraph "build.yml (Test Build)"
        TestPy["pytest"]
        TestGo["go test"]
        Artifacts["build-artifacts.yml"]
    end
    
    subgraph "release.yml (Production)"
        PyPI["uv publish"]
        Docker["DockerHub Upload"]
        S3["S3 Artifacts"]
    end

    Build --> Artifacts
    Release --> PyPI
    PyPI --> Docker
```
Sources: [.github/workflows/build.yml:1-33](), [.github/workflows/release.yml:51-70]()

### Key Release Artifacts
- **PyPI**: The `dstack` Python package [release.yml:67-69]().
- **DockerHub**: Multi-arch images (`linux/amd64`, `linux/arm64`) for the server [release.yml:101-102]().
- **S3**: Pre-built binaries for the `runner` and `shim`.

## Documentation

The documentation is built using **MkDocs** [build.yml:65-70](). The site includes the React landing page, MkDocs documentation, and the blog [.github/workflows/docs.yaml:3-4]().

Sources: [.github/workflows/build.yml:65-70](), [.github/workflows/docs.yaml:1-30]()

## Contributing Guidelines

1.  **AI Disclosure**: Any use of AI assistance (e.g., Claude, ChatGPT) must be disclosed in the PR description [CONTRIBUTING.md:5-16]().
2.  **Feature Proposals**: For non-trivial changes, create an issue to discuss the proposal before submitting a PR [CONTRIBUTING.md:36-38]().
3.  **Backends**: Adding a new cloud provider requires updates to both `gpuhunt` and the `dstack` backend modules [contributing/BACKENDS.md:7-9]().

Sources: [CONTRIBUTING.md:5-39](), [contributing/BACKENDS.md:1-9]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/docs.yaml](.github/workflows/docs.yaml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [docker/base/Dockerfile](docker/base/Dockerfile)
- [docker/base/README.md](docker/base/README.md)
- [docker/server/README.md](docker/server/README.md)
- [docker/server/docker-compose.yml](docker/server/docker-compose.yml)
- [docker/server/entrypoint.sh](docker/server/entrypoint.sh)
- [docker/server/release/Dockerfile](docker/server/release/Dockerfile)
- [docker/server/stgn/Dockerfile](docker/server/stgn/Dockerfile)
- [mkdocs/docs/reference/dstack.yml/volume.md](mkdocs/docs/reference/dstack.yml/volume.md)
- [pyproject.toml](pyproject.toml)
- [scripts/merge_kubeconfigs.sh](scripts/merge_kubeconfigs.sh)
- [src/dstack/_internal/cli/utils/updates.py](src/dstack/_internal/cli/utils/updates.py)
- [src/dstack/_internal/core/backends/kubernetes/api_client.py](src/dstack/_internal/core/backends/kubernetes/api_client.py)
- [src/dstack/_internal/core/backends/kubernetes/configurator.py](src/dstack/_internal/core/backends/kubernetes/configurator.py)
- [src/dstack/_internal/core/backends/kubernetes/models.py](src/dstack/_internal/core/backends/kubernetes/models.py)
- [src/dstack/_internal/core/backends/kubernetes/utils.py](src/dstack/_internal/core/backends/kubernetes/utils.py)
- [src/dstack/_internal/server/migrations/__init__.py](src/dstack/_internal/server/migrations/__init__.py)
- [src/dstack/_internal/server/migrations/versions/__init__.py](src/dstack/_internal/server/migrations/versions/__init__.py)
- [src/dstack/version.py](src/dstack/version.py)
- [src/tests/_internal/cli/utils/test_updates.py](src/tests/_internal/cli/utils/test_updates.py)
- [src/tests/_internal/core/backends/kubernetes/test_configurator.py](src/tests/_internal/core/backends/kubernetes/test_configurator.py)
- [src/tests/_internal/core/backends/kubernetes/test_utils.py](src/tests/_internal/core/backends/kubernetes/test_utils.py)

</details>



This document describes the build system for dstack, including how Python packages, Go binaries, frontend assets, Docker images, and documentation are built from source. It covers the build workflows, artifact types, version management, and distribution channels.

## Overview

The dstack build system is implemented through GitHub Actions workflows and produces multiple types of artifacts:

- **Python package** (`dstack`) - Main CLI and server package.
- **Go binaries** - `dstack-runner` and `dstack-shim` for Linux (amd64, arm64).
- **Gateway package** (`dstack-gateway`) - Separate Python package for gateway functionality.
- **Frontend assets** - React application bundled into static files.
- **Docker images** - Multi-architecture server containers.
- **Documentation** - MkDocs-generated static site.
- **JSON schemas** - Configuration validation schemas.

The build system supports both **staging builds** (from master branch commits) and **production builds** (from version tags), with different versioning and distribution strategies for each.

**Sources:** [.github/workflows/build.yml:1-70](), [.github/workflows/release.yml:1-122](), [pyproject.toml:1-147]()

## Build Workflow Architecture

### Build Pipeline Flow

```mermaid
graph TB
    subgraph "Trigger Events"
        PushMaster["Push to master"]
        PullRequest["Pull Request"]
        TagPush["Version Tag Push"]
        Manual["workflow_dispatch"]
    end
    
    subgraph "Version Calculation"
        ComputeVersion["compute-version job"]
        BuildNumber["Build Number<br/>(run_number + 150)"]
        TagVersion["Tag-based Version"]
    end
    
    subgraph "Build Jobs"
        CodeLint["code-lint<br/>pre-commit/ruff"]
        FrontendBuild["frontend-build<br/>npm build"]
        PythonTest["python-test<br/>pytest matrix"]
        RunnerTest["runner-test<br/>go test"]
        RunnerCompile["runner-compile<br/>CGO builds"]
        GatewayBuild["gateway-build<br/>uv build"]
        PythonBuild["python-build<br/>uv build"]
        SchemaGen["generate-json-schema"]
    end
    
    subgraph "Artifact Upload"
        PrePyPI["upload-pre-pypi-artifacts<br/>S3: runner, gateway"]
        PyPIUpload["pypi-upload<br/>uv publish"]
        PostPyPI["upload-post-pypi-artifacts<br/>S3: schemas, version"]
        DockerUpload["server-docker-upload<br/>DockerHub multi-arch"]
    end
    
    PushMaster --> ComputeVersion
    PullRequest --> ComputeVersion
    Manual --> ComputeVersion
    TagPush --> ComputeVersion
    
    ComputeVersion --> BuildNumber
    ComputeVersion --> TagVersion
    
    BuildNumber --> CodeLint
    TagVersion --> CodeLint
    
    CodeLint --> FrontendBuild
    CodeLint --> SchemaGen
    
    FrontendBuild --> PythonTest
    FrontendBuild --> PythonBuild
    
    CodeLint --> RunnerTest
    RunnerTest --> RunnerCompile
    
    CodeLint --> GatewayBuild
    
    PythonBuild --> PrePyPI
    RunnerCompile --> PrePyPI
    GatewayBuild --> PrePyPI
    SchemaGen --> PostPyPI
    
    PrePyPI --> PyPIUpload
    PyPIUpload --> PostPyPI
    PyPIUpload --> DockerUpload
```

**Sources:** [.github/workflows/build.yml:24-70](), [.github/workflows/release.yml:11-78]()

### Version Management

The build system uses different versioning strategies based on the event:

| Build Type | Version Source | Logic |
|------------|---------------|-------|
| Staging (master) | `github.run_number + 150` | [.github/workflows/build.yml:32-32]() |
| Release | Git tag | [.github/workflows/release.yml:27-27]() |

The `latest` flag for Docker and S3 is determined by checking if the version is a pre-release using the `packaging` library.

**Sources:** [.github/workflows/build.yml:25-32](), [.github/workflows/release.yml:25-33](), [src/dstack/version.py:1-11]()

## Build Components

### Python Package Build

The main `dstack` Python package is built using `hatchling` as the backend, configured in `pyproject.toml`.

#### Build Configuration
The build includes static assets and specific resource files like skills:
- **Statics**: `src/dstack/_internal/server/statics/**` [pyproject.toml:63-63]()
- **Skills**: `skills/dstack/SKILL.md` is force-included in wheels [pyproject.toml:76-77]()

#### Build Process

```mermaid
graph LR
    subgraph "Input Files"
        SourceCode["src/dstack/**/*.py"]
        VersionTemplate["src/dstack/version.py"]
        FrontendArtifact["frontend/build/**"]
        README["README.md"]
    end
    
    subgraph "Build Steps"
        UV_Sync["uv sync --extra all"]
        SetVersion["Inject Version to version.py"]
        HatchBuild["hatchling.build"]
    end
    
    subgraph "Output Artifacts"
        Wheel["dstack-VERSION-py3-none-any.whl"]
        Tarball["dstack-VERSION.tar.gz"]
    end
    
    FrontendArtifact --> HatchBuild
    VersionTemplate --> SetVersion
    SetVersion --> HatchBuild
    SourceCode --> HatchBuild
    HatchBuild --> Wheel
    HatchBuild --> Tarball
```

**Sources:** [pyproject.toml:51-78](), [src/dstack/version.py:1-11]()

### Go Binaries Build

Go binaries `dstack-runner` and `dstack-shim` are compiled for multiple architectures.

| Binary | Feature |
|--------|---------|
| `dstack-runner` | Main executor, static linking. |
| `dstack-shim` | Docker/GPU management, requires CGO for Docker SDK. |

**Sources:** [.github/workflows/release.yml:35-42]()

### Docker Images Build

dstack uses multi-stage Docker builds for both the base images (used by runs) and the server image.

#### Server Image (`dstackai/dstack`)
The server image is based on `python:3.11-slim`. It includes `litestream` for SQLite replication and installs dstack via `uv tool`.

```mermaid
graph TD
    Base["python:3.11-slim"]
    Tools["Install: curl, git, sqlite3, tini"]
    Litestream["Install Litestream"]
    UV["Install UV"]
    Dstack["uv tool install dstack[all]==VERSION"]
    Entry["entrypoint.sh"]
    
    Base --> Tools --> Litestream --> UV --> Dstack --> Entry
```

**Sources:** [docker/server/release/Dockerfile:1-32](), [docker/server/entrypoint.sh:1-21]()

#### Base Image (`dstackai/base`)
The base image used for AI workloads is built from `nvidia/cuda:13.0.3-base-ubuntu`. It includes:
- **Common Layer**: Basic tools, SSH server, and `uv`. [docker/base/Dockerfile:8-57]()
- **Builder Layer**: Compiles `NCCL` and `nccl-tests` from source. [docker/base/Dockerfile:63-104]()
- **Base/Devel Flavors**: Adds OpenMPI and CUDA development libraries. [docker/base/Dockerfile:109-140]()
- **EFA Flavor**: Specialized build for AWS EFA (Elastic Fabric Adapter). [docker/base/Dockerfile:144-187]()

**Sources:** [docker/base/Dockerfile:1-188](), [src/dstack/version.py:8-10]()

### Documentation Build

Documentation is built using `mkdocs` and deployed to GitHub Pages.

#### Tooling and Plugins
- `mkdocs-material`: Base theme.
- `mkdocstrings[python]`: Auto-generation of API docs from source.
- `mkdocs-render-swagger-plugin`: For OpenAPI specs.

**Sources:** [.github/workflows/docs.yaml:1-30](), [pyproject.toml:169-181]()

## Artifact Distribution

### Distribution Flow

```mermaid
graph TB
    subgraph "GitHub Actions"
        Build["Build Artifacts"]
    end
    
    subgraph "Storage & Registry"
        PyPI["PyPI (dstack)"]
        DockerHub["DockerHub (dstackai/dstack)"]
        S3_Runner["S3 (Runner/Shim Binaries)"]
        S3_Gateway["S3 (Gateway Wheel)"]
    end
    
    Build --> PyPI
    PyPI --> DockerHub
    Build --> S3_Runner
    Build --> S3_Gateway
```

**Sources:** [.github/workflows/release.yml:51-115](), [.github/workflows/build.yml:44-63]()

### Multi-Architecture Manifests
For Docker releases, dstack creates a manifest to support both `amd64` and `arm64` under a single tag. It also builds specialized `nebius` images.

**Sources:** [.github/workflows/release.yml:100-114]()

## Development Environment

### Dependency Management
dstack uses `uv` for dependency management. `pyproject.toml` defines several optional dependency groups:
- `server`: FastAPI, SQLAlchemy, Alembic, Docker. [pyproject.toml:193-216]()
- `gateway`: FastAPI, uvicorn, httpx. [pyproject.toml:184-192]()
- `aws`/`azure`/`gcp`: Cloud-specific SDKs. [pyproject.toml:217-241]()
- `dev`: Testing and linting tools (pytest, ruff, pre-commit). [pyproject.toml:149-168]()

### Build Tool Matrix

| Task | Tool | Reference |
|------|------|-----------|
| Python Build | `uv` / `hatchling` | [pyproject.toml:51-53]() |
| Linting | `ruff` | [pyproject.toml:93-106]() |
| Type Checking | `pyright` | [pyproject.toml:107-125]() |
| Testing | `pytest` | [pyproject.toml:126-147]() |

**Sources:** [pyproject.toml:1-253]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-artifacts.yml](.github/workflows/build-artifacts.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/docs.yaml](.github/workflows/docs.yaml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/vm-images.yml](.github/workflows/vm-images.yml)
- [docker/base/Dockerfile](docker/base/Dockerfile)
- [docker/base/README.md](docker/base/README.md)
- [docker/server/README.md](docker/server/README.md)
- [docker/server/docker-compose.yml](docker/server/docker-compose.yml)
- [scripts/packer/aws-image-cuda.json](scripts/packer/aws-image-cuda.json)
- [scripts/packer/aws-image.json](scripts/packer/aws-image.json)
- [scripts/packer/azure-image-cuda.json](scripts/packer/azure-image-cuda.json)
- [scripts/packer/azure-image-grid.json](scripts/packer/azure-image-grid.json)
- [scripts/packer/azure-image.json](scripts/packer/azure-image.json)
- [scripts/packer/gcp-image-cuda.json](scripts/packer/gcp-image-cuda.json)
- [scripts/packer/gcp-image.json](scripts/packer/gcp-image.json)
- [scripts/packer/oci-image-cuda.json](scripts/packer/oci-image-cuda.json)
- [scripts/packer/oci-image.json](scripts/packer/oci-image.json)
- [src/dstack/_internal/server/services/backends/provisioning.py](src/dstack/_internal/server/services/backends/provisioning.py)
- [src/dstack/version.py](src/dstack/version.py)
- [src/tests/_internal/server/services/backends/test_provisioning.py](src/tests/_internal/server/services/backends/test_provisioning.py)

</details>



This page documents the continuous integration and continuous deployment (CI/CD) pipeline for the `dstack` project. The pipeline automates building, testing, and deploying the Python package, Go binaries (runner and shim), frontend assets, Docker images, and cloud-specific VM images.

## Overview

The `dstack` CI/CD infrastructure is built on GitHub Actions, utilizing a modular approach with reusable workflows. It manages two primary lifecycles: the **Development/Staging** cycle (triggered by pushes to `master`) and the **Release** cycle (triggered by version tags).

### Pipeline Architecture

```mermaid
flowchart TD
    subgraph "Triggers"
        T1["Push to master\n(.github/workflows/build.yml)"]
        T2["Version Tag\n(.github/workflows/release.yml)"]
        T3["Manual Build\n(.github/workflows/docker.yml)"]
        T4["Manual Docs\n(.github/workflows/docs.yaml)"]
    end

    subgraph "Core Processing"
        BA["build-artifacts.yml\n(Lint, Test, Compile)"]
        UPP["upload-pre-pypi-artifacts.yml\n(S3 Uploads)"]
        UPI["upload-post-pypi-artifacts.yml\n(Version Updates)"]
    end

    subgraph "Distribution"
        PyPI["PyPI\n(uv publish)"]
        DH["Docker Hub\n(dstackai/dstack)"]
        S3["AWS S3\n(Runner/Shim Binaries)"]
        GHP["GitHub Pages\n(dstack.ai)"]
    end

    T1 --> BA
    T2 --> BA
    BA --> UPP
    UPP --> PyPI
    PyPI --> UPI
    T2 --> DH
    T4 --> GHP
    UPP --> S3
```

Sources: [.github/workflows/build.yml:1-70](), [.github/workflows/release.yml:1-122](), [.github/workflows/build-artifacts.yml:1-220]()

## Build and Testing Matrix

The `build-artifacts.yml` workflow serves as the central engine for validation. It implements a multi-language, multi-platform testing matrix.

### Python Validation
Python tests are executed across a matrix of operating systems and versions to ensure compatibility of the CLI and Server components.
*   **OS**: `macos-latest`, `ubuntu-latest`, `windows-latest` [[.github/workflows/build-artifacts.yml:66-66]()]
*   **Versions**: `3.10`, `3.11`, `3.12`, `3.13` [[.github/workflows/build-artifacts.yml:67-67]()]
*   **Tooling**: Uses `uv` for dependency management and `pytest` for execution [[.github/workflows/build-artifacts.yml:71-97]()]
*   **Static Analysis**: Runs `pyright` for type checking [[.github/workflows/build-artifacts.yml:76-79]()]

### Go Validation (Runner & Shim)
The Go-based execution layer is validated before compilation:
*   **Linting**: Uses `golangci-lint` [[.github/workflows/build-artifacts.yml:113-118]()]
*   **Testing**: Runs `go test` with the `-race` detector. Integration tests are toggled via the `go-integration-tests` input [[.github/workflows/build-artifacts.yml:121-129]()]
*   **Compilation**: Cross-compiles `dstack-runner` and `dstack-shim` for `linux/amd64` and `linux/arm64` [[.github/workflows/build-artifacts.yml:138-157]()]

Sources: [.github/workflows/build-artifacts.yml:61-98](), [.github/workflows/build-artifacts.yml:99-165]()

## Release Process

The release process is triggered by tags matching specific patterns (e.g., `X.Y.Z`, `X.Y.ZaN`) [[.github/workflows/release.yml:4-9]()].

### Version Management
Version numbers are handled differently depending on the context:
1.  **Staging**: Versions are calculated as `github.run_number + 150` [[.github/workflows/build.yml:22-32]()].
2.  **Release**: Versions are extracted directly from the Git tag [[.github/workflows/release.yml:25-27]()].
3.  **Code Injection**: The version is injected into `src/dstack/version.py` [[src/dstack/version.py:6-6]()] during the build to ensure the `dstack --version` command reflects the CI build [[.github/workflows/build-artifacts.yml:211-215]()].

### Docker Artifacts
The release workflow builds and pushes multi-arch manifests to Docker Hub:
*   **Server Image**: Built from `docker/server/release/Dockerfile` for `linux/amd64` and `linux/arm64/v8` [[.github/workflows/release.yml:101-102]()].
*   **Nebius Flavor**: A specialized server image built on top of the base server image [[.github/workflows/release.yml:103-104]()].
*   **Tagging**: Images are tagged with the version and `latest` (if not a pre-release) [[.github/workflows/release.yml:109-114]()].

Sources: [.github/workflows/release.yml:80-122](), [src/dstack/version.py:1-11]()

## VM Image Building (Packer)

`dstack` maintains custom VM images for various cloud providers to ensure a consistent environment for the `runner` and `shim`. These are built using HashiCorp Packer via the `docker.yml` workflow [[.github/workflows/docker.yml:1-56]()].

### Image Flavors and Provisioning
Images are built for different hardware capabilities:
*   **Base/Devel**: Standard Ubuntu images with Docker and basic utilities [[scripts/packer/azure-image.json:22-25]()].
*   **CUDA**: Images pre-configured with NVIDIA drivers and the NVIDIA Container Toolkit [[scripts/packer/oci-image-cuda.json:56-63]()].
*   **GRID**: Specialized Azure images for NVIDIA GRID drivers [[scripts/packer/azure-image-grid.json:76-81]()].

### Provisioning Logic
The Packer templates execute a series of shell scripts located in `provisioners/`:
1.  **Kernel Tuning**: Optimizing the OS for high-performance AI workloads [[scripts/packer/oci-image-cuda.json:32-35]()].
2.  **Docker Installation**: Installing specific versions of the Docker engine [[scripts/packer/oci-image-cuda.json:49-54]()].
3.  **GPU Drivers**: Installing CUDA or GRID drivers based on the template [[scripts/packer/azure-image-grid.json:76-77]()].

Sources: [scripts/packer/oci-image-cuda.json:1-66](), [scripts/packer/azure-image-grid.json:1-90](), [.github/workflows/docker.yml:19-56]()

## GPU Base Images (Docker)

The `docker/base/Dockerfile` defines the environment where user tasks actually run. It uses a multi-stage build to support different hardware accelerators.

| Flavor | Target | Purpose |
| :--- | :--- | :--- |
| `common` | `common` | Shared base with `uv`, `openssh-server`, and basic tools [[docker/base/Dockerfile:8-57]()]. |
| `base` | `base` | Adds `NCCL` and `OpenMPI` for distributed training [[docker/base/Dockerfile:109-122]()]. |
| `devel` | `devel` | Adds `cuda-nvcc` and development headers [[docker/base/Dockerfile:128-136]()]. |
| `devel-efa` | `devel-efa` | Specialized flavor for AWS EFA (Elastic Fabric Adapter) [[docker/base/Dockerfile:144-187]()]. |

### Automatic Image Patching
The server automatically patches the requested image name if the job is running on specific hardware. For example, `_patch_base_image_for_aws_efa` detects if an AWS instance type supports EFA and switches the image from `-base` or `-devel` to `-devel-efa` [[src/dstack/_internal/server/services/backends/provisioning.py:111-136]()].

Sources: [docker/base/Dockerfile:1-188](), [src/dstack/_internal/server/services/backends/provisioning.py:13-30](), [src/dstack/_internal/server/services/backends/provisioning.py:111-136]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE.md](LICENSE.md)
- [contributing/ARCHITECTURE.md](contributing/ARCHITECTURE.md)
- [contributing/BACKENDS.md](contributing/BACKENDS.md)
- [contributing/DEVELOPMENT.md](contributing/DEVELOPMENT.md)
- [contributing/FRONTEND.md](contributing/FRONTEND.md)
- [contributing/LOCKING.md](contributing/LOCKING.md)
- [contributing/MIGRATIONS.md](contributing/MIGRATIONS.md)
- [contributing/RELEASE.md](contributing/RELEASE.md)
- [contributing/RUNS-AND-JOBS.md](contributing/RUNS-AND-JOBS.md)
- [scripts/build_frontend.sh](scripts/build_frontend.sh)
- [src/dstack/_internal/core/models/server.py](src/dstack/_internal/core/models/server.py)
- [src/dstack/_internal/server/routers/server.py](src/dstack/_internal/server/routers/server.py)
- [src/dstack/_internal/server/services/placement.py](src/dstack/_internal/server/services/placement.py)
- [src/dstack/_internal/server/testing/conf.py](src/dstack/_internal/server/testing/conf.py)
- [src/dstack/_internal/utils/common.py](src/dstack/_internal/utils/common.py)
- [src/tests/_internal/server/conftest.py](src/tests/_internal/server/conftest.py)
- [src/tests/_internal/server/routers/test_public_keys.py](src/tests/_internal/server/routers/test_public_keys.py)
- [src/tests/_internal/server/routers/test_server.py](src/tests/_internal/server/routers/test_server.py)
- [src/tests/_internal/server/routers/test_templates.py](src/tests/_internal/server/routers/test_templates.py)
- [src/tests/_internal/utils/test_common.py](src/tests/_internal/utils/test_common.py)

</details>



This document describes the testing infrastructure, test organization, and testing practices in the `dstack` codebase. For information about the build system that executes tests, see [Build System](#9.1). For CI/CD pipeline details, see [CI/CD Pipeline](#9.2).

## Overview

The `dstack` codebase employs a comprehensive testing strategy with multiple layers:

- **Unit tests**: Test individual components (utilities, services, configurators) in isolation.
- **Integration tests**: Test interactions between components (API endpoints, background tasks, database operations).
- **Go integration tests**: Test Docker runtime, runner, and shim functionality.
- **Database compatibility tests**: Ensure functionality across SQLite and PostgreSQL backends.
- **Mock-based testing**: Extensive use of mocks to isolate components and test edge cases.

Tests are written in Python using `pytest` for the server and client code, and in Go using the standard `testing` package for the runner and shim components.

Sources: [CONTRIBUTING.md:49-65](), [src/tests/_internal/utils/test_common.py:1-20]()

## Testing Architecture

```mermaid
graph TB
    subgraph "Test Layers"
        UnitTests["Unit Tests<br/>Common Utils/Models"]
        IntegrationTests["Integration Tests<br/>FastAPI Routers/Pipelines"]
        GoTests["Go Integration Tests<br/>DockerRunner/Shim"]
    end
    
    subgraph "Test Infrastructure"
        Pytest["pytest Framework"]
        AsyncSupport["pytest-asyncio"]
        Fixtures["conftest.py Fixtures<br/>client, session, test_db"]
        TestHelpers["testing.common<br/>Data Factories"]
        
        Pytest --> AsyncSupport
        Pytest --> Fixtures
        Fixtures --> TestHelpers
    end
    
    subgraph "Database Testing"
        SQLiteTests["SQLite (In-memory)"]
        PostgresTests["PostgreSQL (Test Container)"]
        DBParametrize["@pytest.mark.parametrize<br/>test_db"]
        
        DBParametrize --> SQLiteTests
        DBParametrize --> PostgresTests
    end
    
    subgraph "Mock Infrastructure"
        ImageConfigMock["image_config_mock"]
        GatewayMock["mock_gateway_connection"]
        ComputeMock["ComputeMockSpec"]
        
        ImageConfigMock --> IntegrationTests
    end
    
    UnitTests --> Pytest
    IntegrationTests --> Pytest
    IntegrationTests --> DBParametrize
    
    GoTests --> GoTestFramework["Go testing Package"]
```

**Testing Architecture Overview**: This diagram shows the layered testing structure, infrastructure components, and their relationships.

Sources: [src/tests/_internal/server/conftest.py:20-57](), [src/tests/_internal/utils/test_common.py:23-32](), [CONTRIBUTING.md:59-64]()

## Python Testing Framework

### Test Organization

Python tests are organized in the `src/tests/` directory, mirroring the structure of the source code. Utility tests verify the core logic in `dstack._internal.utils`.

```
src/tests/
├── _internal/
│   ├── utils/
│   │   └── test_common.py       # Tests for common.py utilities
│   └── server/
│       ├── conftest.py          # Server-wide fixtures
│       └── routers/
│           ├── test_server.py   # API endpoint tests
│           └── test_templates.py
```

Sources: [src/tests/_internal/utils/test_common.py:8-20](), [src/tests/_internal/server/conftest.py:8-17]()

### Pytest Configuration and Fixtures

The server tests utilize `conftest.py` to define shared fixtures used across multiple test modules.

| Fixture | Purpose | Implementation |
|---------|---------|----------------|
| `client` | Provides an async HTTP client for testing the FastAPI `app`. | [src/tests/_internal/server/conftest.py:20-24]() |
| `test_db` | Parametrizes tests to run against SQLite or Postgres. | [src/tests/_internal/server/conftest.py:13-17]() |
| `test_log_storage` | Sets up a temporary directory for `FileLogStorage`. | [src/tests/_internal/server/conftest.py:26-32]() |
| `image_config_mock` | Mocks Docker image configuration fetching. | [src/tests/_internal/server/conftest.py:35-46]() |
| `mock_gateway_connection` | Mocks gateway client connections using `AsyncMock`. | [src/tests/_internal/server/conftest.py:49-57]() |

### Database Testing Infrastructure

dstack supports both SQLite and PostgreSQL. The testing infrastructure ensures compatibility by running the same test suite against both dialects.

- **SQLite**: Used by default for local development and fast test execution.
- **PostgreSQL**: Triggered using the `--runpostgres` flag. It uses a `postgres_container` fixture to spin up a temporary database instance.

Sources: [CONTRIBUTING.md:59-64](), [src/tests/_internal/server/conftest.py:13-17]()

## Unit Testing Utilities

Core utilities in `src/dstack/_internal/utils/common.py` are heavily unit-tested to ensure reliability in formatting, parsing, and time manipulation.

### Time and Date Utilities
Tests for `pretty_date` use `freezegun` to freeze the system clock, ensuring consistent output for relative time strings like "1 hour ago" or "yesterday".

```python
@freeze_time(datetime(2023, 10, 4, 12, 0, tzinfo=timezone.utc))
class TestPrettyDate:
    def test_now(self):
        now = datetime.now(tz=timezone.utc)
        assert pretty_date(now) == "now"
```

Sources: [src/tests/_internal/utils/test_common.py:34-38](), [src/dstack/_internal/utils/common.py:78-117]()

### Resource and Duration Formatting
Utilities for human-readable output are verified with extensive parametrization.

| Function | Input Example | Output Example |
|----------|---------------|----------------|
| `format_duration_multiunit` | `61` | `"1m 1s"` |
| `local_time` | `datetime` | `"12:34"` |
| `parse_memory` | `"2Gi", "M"` | `2048` |
| `batched` | `[1, 2, 3], 2`| `[[1, 2], [3]]`|

Sources: [src/tests/_internal/utils/test_common.py:111-130](), [src/tests/_internal/utils/test_common.py:169-191](), [src/dstack/_internal/utils/common.py:220-229]()

## Concurrency and Locking Tests

Testing the locking mechanism is critical for ensuring data integrity across SQLite (in-memory locking) and Postgres (DB-level locking).

```mermaid
graph TD
    subgraph "Natural Language Space"
        LockingReq["Ensure concurrent access to resources is safe"]
    end
    
    subgraph "Code Entity Space"
        LockSet["Lockset (In-memory)"]
        AdvLock["pg_advisory_xact_lock"]
        ForUpdate["SELECT FOR UPDATE"]
        
        SQLite["SQLite Backend"] --> LockSet
        Postgres["Postgres Backend"] --> AdvLock
        Postgres --> ForUpdate
    end
    
    LockingReq --> SQLite
    LockingReq --> Postgres
```

**Locking Implementation Bridge**: This diagram maps high-level concurrency requirements to specific code entities used in dstack's locking implementation.

Sources: [contributing/LOCKING.md:1-33](), [contributing/LOCKING.md:94-107]()

## Integration Testing: Backends

When adding a new cloud provider, developers are required to add "Data Quality Tests" to the `gpuhunt` repository to ensure the integrity of collected catalogs.

In the `dstack` repository, backend integration involves:
1. **Mocking Compute**: Using `Compute` class mocks to simulate instance provisioning without incurring cloud costs.
2. **Configurator Validation**: Testing the `Configurator` class in `configurator.py` to ensure backend configurations are correctly validated and stored.

Sources: [contributing/BACKENDS.md:62-68](), [contributing/BACKENDS.md:109-111]()

## Go Integration Tests

The execution layer (Runner and Shim) includes Go tests that interact with the Docker daemon.

- **DockerRunner Tests**: Verify container lifecycle, GPU mapping, and resource limits.
- **SSH Server Tests**: Test the ability to establish SSH tunnels into running containers for log streaming and command execution.
- **Environment Setup**: Tests often require a local Docker environment and are skipped in CI if specific platform requirements (like macOS Docker limitations) are met.

Sources: [contributing/ARCHITECTURE.md:45-47](), [src/dstack/_internal/server/services/docker.py:11-12]()

## Best Practices for Contributing Tests

1. **Disclose AI Usage**: If AI assistance (e.g., Claude Code) is used to write tests, it must be disclosed in the PR. [CONTRIBUTING.md:5-16]()
2. **Format and Lint**: Before running tests, code must be formatted using `ruff`.
   - `uv run ruff check --fix`
   - `uv run ruff format`
   [CONTRIBUTING.md:42-47]()
3. **Parametrize for DBs**: Always use the `test_db` fixture for any test that interacts with the database layer to ensure cross-dialect compatibility. [CONTRIBUTING.md:59-64]()
4. **Use `AsyncExitStack`**: When testing complex locking scenarios, use `AsyncExitStack` to manage multiple context managers and ensure locks are released only after `session.commit()`. [contributing/LOCKING.md:129-142]()

Sources: [CONTRIBUTING.md:5-16](), [CONTRIBUTING.md:42-47](), [contributing/LOCKING.md:129-142]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [contributing/RUNNER-AND-SHIM.md](contributing/RUNNER-AND-SHIM.md)
- [mkdocs.yml](mkdocs.yml)
- [scripts/docs/gen_openapi_reference.py](scripts/docs/gen_openapi_reference.py)
- [scripts/docs/gen_rest_plugin_spec_reference.py](scripts/docs/gen_rest_plugin_spec_reference.py)
- [scripts/docs/gen_schema_reference.py](scripts/docs/gen_schema_reference.py)
- [src/dstack/_internal/core/compatibility/fleets.py](src/dstack/_internal/core/compatibility/fleets.py)
- [src/dstack/_internal/core/compatibility/gateways.py](src/dstack/_internal/core/compatibility/gateways.py)
- [src/dstack/_internal/core/compatibility/volumes.py](src/dstack/_internal/core/compatibility/volumes.py)
- [src/dstack/_internal/core/models/volumes.py](src/dstack/_internal/core/models/volumes.py)
- [src/dstack/_internal/server/routers/volumes.py](src/dstack/_internal/server/routers/volumes.py)
- [src/dstack/_internal/server/services/volumes.py](src/dstack/_internal/server/services/volumes.py)
- [src/tests/_internal/server/routers/test_volumes.py](src/tests/_internal/server/routers/test_volumes.py)

</details>



The `dstack` documentation system is a multi-layered infrastructure designed to provide high-quality, synchronized technical documentation for the CLI, Python API, REST API, and YAML configuration schemas. It leverages **MkDocs** as the core engine, supplemented by custom Python-based generators that extract metadata directly from the codebase to ensure the documentation remains consistent with the implementation.

## Overview

The documentation is built using [MkDocs](https://www.mkdocs.org/) with the [Material for MkDocs](https://squidfunk.github.io/mkdocs-material/) theme. The configuration is defined in `mkdocs.yml` [mkdocs.yml:1-70](). The system serves both the main product documentation at [dstack.ai/docs](https://dstack.ai/docs) and the project blog.

### System Architecture

The following diagram illustrates how the documentation system bridges the "Natural Language Space" (Markdown) and the "Code Entity Space" (Python classes and FastAPI routes).

**Documentation Data Flow**
```mermaid
graph TD
    subgraph "Code Entity Space"
        PydanticModels["Pydantic Models\n(e.g., VolumeConfiguration)"]
        FastAPIApp["FastAPI Application\n(dstack._internal.server.main:app)"]
        CLIMetadata["CLI Command Registry"]
    end

    subgraph "Generator Layer"
        GenSchema["gen_schema_reference.py"]
        GenOpenAPI["gen_openapi_reference.py"]
        GenCLI["gen_cli_reference.py"]
    end

    subgraph "Natural Language Space"
        MkDocsDir["/mkdocs directory"]
        ManualMD["Manual Markdown Files\n(concepts, guides)"]
        GeneratedMD["Generated Markdown\n(reference/)"]
        MkDocsConfig["mkdocs.yml"]
    end

    PydanticModels -->|Extracted by| GenSchema
    FastAPIApp -->|Extracted by| GenOpenAPI
    CLIMetadata -->|Extracted by| GenCLI

    GenSchema -->|Output| GeneratedMD
    GenOpenAPI -->|Output| GeneratedMD
    GenCLI -->|Output| GeneratedMD
    
    ManualMD --> MkDocs
    GeneratedMD --> MkDocs
    MkDocsConfig --> MkDocs
    
    MkDocs -->|Build| StaticSite["Static HTML Site"]
```
Sources: [mkdocs.yml:17-20](), [scripts/docs/gen_schema_reference.py:22-25](), [scripts/docs/gen_openapi_reference.py:14-21]()

## MkDocs Configuration

The `mkdocs.yml` file serves as the central configuration point for the documentation site.

### Key Configuration Elements
- **Theme**: Uses `material` with custom overrides located in `mkdocs/overrides` [mkdocs.yml:23-25]().
- **Color Palette**: Supports light and dark modes, synchronized with the main website's `localStorage` via custom JavaScript in `main.html` [mkdocs.yml:35-51]().
- **Plugins**: 
    - `blog`: Manages the technical blog in the `/blog` directory [mkdocs.yml:71-78]().
    - `search`: Provides full-text search [mkdocs.yml:87]().
    - `redirects`: Maintains backward compatibility for moved pages [mkdocs.yml:88-150]().
- **Hooks**: A custom hook script at `scripts/docs/hooks.py` is used for pre-processing [mkdocs.yml:19-20]().

Sources: [mkdocs.yml:1-90]()

## Reference Generation

A significant portion of the `dstack` documentation is generated automatically to prevent drift between code and docs.

### Schema Reference Generation
The script `scripts/docs/gen_schema_reference.py` uses Python's `inspect` and Pydantic's internal metadata to generate documentation for YAML configuration models (e.g., `VolumeConfiguration`, `FleetSpec`).

**Key Functions:**
- `get_friendly_type(annotation)`: Translates complex Python type hints (Unions, Literals, Pydantic Models) into user-friendly strings like `int | str` or `"vscode" | "cursor"` [scripts/docs/gen_schema_reference.py:60-163]().
- `_is_linkable_type(annotation)`: Determines if a type should be cross-referenced to another part of the schema documentation [scripts/docs/gen_schema_reference.py:28-41]().

### OpenAPI Reference Generation
The `scripts/docs/gen_openapi_reference.py` script exports the `FastAPI` application's schema and generates interactive documentation pages.

**Implementation Details:**
- It imports the main `app` from `dstack._internal.server.main` [scripts/docs/gen_openapi_reference.py:14]().
- It generates a JSON schema and saves it to `mkdocs/docs/reference/http/openapi.json` [scripts/docs/gen_openapi_reference.py:19-21]().
- It creates individual Markdown files for each API tag (e.g., `runs`, `fleets`, `volumes`) containing a `!!swagger!!` directive for the Material theme's Swagger UI integration [scripts/docs/gen_openapi_reference.py:70-76]().

Sources: [scripts/docs/gen_schema_reference.py:1-163](), [scripts/docs/gen_openapi_reference.py:1-115]()

## Documentation Structure

The source files are located in the `mkdocs` directory [mkdocs.yml:17]().

| Path | Purpose |
| :--- | :--- |
| `mkdocs/docs/concepts/` | High-level explanations of Runs, Jobs, Fleets, etc. |
| `mkdocs/docs/guides/` | Step-by-step tutorials (e.g., Server deployment). |
| `mkdocs/docs/reference/` | Auto-generated CLI, YAML, and API references. |
| `mkdocs/assets/` | Static images, CSS, and JS. |
| `mkdocs/overrides/` | Custom HTML templates (e.g., `main.html`). |

Sources: [mkdocs.yml:17-38](), [README.md:100-118]()

## Build and Deployment Process

The documentation build is integrated into the project's development workflow.

1. **Local Preview**: Developers run `mkdocs serve` to view changes in real-time.
2. **Schema Update**: If Pydantic models in `dstack._internal.core.models` are changed (e.g., adding a field to `KubernetesVolumeConfiguration` [src/dstack/_internal/core/models/volumes.py:137-172]()), the generation scripts must be run to update the reference files.
3. **CI/CD**: GitHub Actions trigger a build on every push to the `master` branch. The process involves:
    - Installing dependencies via `uv`.
    - Running generation scripts (`gen_schema_reference.py`, etc.).
    - Executing `mkdocs build`.
    - Deploying the resulting `/site` directory to the production environment.

**Model-to-Doc Association**
```mermaid
classDiagram
    class VolumeConfiguration {
        +String backend
        +String name
        +Memory size
    }
    class gen_schema_reference {
        +get_friendly_type(Type)
        +enrich_type_from_schema()
    }
    class volume_md {
        <<Markdown>>
        # volume
        **size**: str
    }

    VolumeConfiguration --> gen_schema_reference : "Source Code"
    gen_schema_reference --> volume_md : "Generates"
```
Sources: [scripts/docs/gen_schema_reference.py:60-125](), [src/dstack/_internal/core/models/volumes.py:36-69](), [.gitignore:8-33]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/docs.yaml](.github/workflows/docs.yaml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [docker/base/Dockerfile](docker/base/Dockerfile)
- [docker/base/README.md](docker/base/README.md)
- [docker/server/README.md](docker/server/README.md)
- [docker/server/docker-compose.yml](docker/server/docker-compose.yml)
- [docker/server/entrypoint.sh](docker/server/entrypoint.sh)
- [docker/server/release/Dockerfile](docker/server/release/Dockerfile)
- [docker/server/stgn/Dockerfile](docker/server/stgn/Dockerfile)
- [src/dstack/_internal/cli/utils/updates.py](src/dstack/_internal/cli/utils/updates.py)
- [src/dstack/_internal/server/migrations/__init__.py](src/dstack/_internal/server/migrations/__init__.py)
- [src/dstack/_internal/server/migrations/versions/__init__.py](src/dstack/_internal/server/migrations/versions/__init__.py)
- [src/dstack/version.py](src/dstack/version.py)
- [src/tests/_internal/cli/utils/test_updates.py](src/tests/_internal/cli/utils/test_updates.py)

</details>



This document describes the versioning scheme, build pipeline, and distribution mechanisms for releasing `dstack`. It covers how releases are triggered, what artifacts are built, and where they are published.

For information about the CI/CD pipeline used for testing and validation, see [CI/CD Pipeline](#9.2). For details on building artifacts during development, see [Build System](#9.1).

## Overview

The `dstack` release process is automated through GitHub Actions workflows and supports multiple release types (alpha, release candidate, stable, post-release). A single tag push triggers a multi-stage pipeline that builds, tests, and distributes artifacts across PyPI, DockerHub, and AWS S3.

**Release Components:**
- Python package (`dstack`) published to PyPI.
- Go binaries (`dstack-runner`, `dstack-shim`) for Linux amd64/arm64.
- Gateway wheel (`dstack-gateway`) stored in S3.
- Docker images (`dstackai/dstack`) for server deployment, including specialized flavors like Nebius.
- JSON configuration schemas for IDE integration.
- Documentation published to GitHub Pages.

**Distribution Channels:**
- **PyPI**: Primary Python package distribution.
- **DockerHub**: Multi-platform server images and base images.
- **AWS S3**: Binary downloads and gateway packages.
- **GitHub Pages**: Documentation site.

## Versioning and Identification

The release process supports semantic versioning with pre-release and post-release variants. Tags follow specific patterns that determine release type and artifact distribution behavior.

### Supported Tag Formats

| Tag Pattern | Example | Release Type | PyPI Classifier |
|------------|---------|--------------|-----------------|
| `[0-9]+.[0-9]+.[0-9]+a[0-9]+` | `0.18.0a1` | Alpha | Pre-release |
| `[0-9]+.[0-9]+.[0-9]+rc[0-9]+` | `0.18.0rc2` | Release Candidate | Pre-release |
| `[0-9]+.[0-9]+.[0-9]+` | `0.18.0` | Stable Release | Stable |
| `[0-9]+.[0-9]+.[0-9]+.post[0-9]+` | `0.18.0.post1` | Post Release | Stable |

Pre-release versions (alpha, rc) are not tagged as `latest` in distribution channels, while stable and post releases receive the `latest` tag.

**Sources:** [.github/workflows/release.yml:5-9]()

### Version Detection and Metadata

The `compute-version` job extracts the version from the Git tag and determines whether to apply `latest` tags. It uses the `packaging` library to differentiate between stable and pre-releases.

```yaml
- id: set-latest
  run: |
    uv pip install packaging
    VERSION=${{ steps.set-version.outputs.version }}
    LATEST=$(python -c "from packaging import version as pkg_version; print('' if pkg_version.parse('$VERSION').is_prerelease else '1', end='')")
    echo "latest=$LATEST" >> "$GITHUB_OUTPUT"
```

Within the codebase, `src/dstack/version.py` serves as the source of truth for versioning and base image references. This file is dynamically overwritten during CI builds to reflect the current release version and build state.

**Sources:** [.github/workflows/release.yml:12-33](), [src/dstack/version.py:1-11]()

## Release Workflow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant GH as "GitHub Actions"
    participant Build as "build-artifacts.yml"
    participant PrePyPI as "upload-pre-pypi-artifacts.yml"
    participant PyPI as "PyPI Registry"
    participant PostPyPI as "upload-post-pypi-artifacts.yml"
    participant Docker as "DockerHub"
    
    Dev->>GH: "git push --tags 0.18.0"
    GH->>GH: "compute-version job"
    GH->>GH: "Extract version, detect latest"
    
    GH->>Build: "Trigger build-artifacts"
    Build->>Build: "python-build (uv build)"
    Build->>Build: "runner-compile (Go amd64/arm64)"
    Build->>Build: "gateway-build"
    Build->>Build: "generate-json-schema"
    Build-->>GH: "Artifacts uploaded"
    
    GH->>PrePyPI: "Trigger upload-pre-pypi"
    PrePyPI->>PrePyPI: "Upload runner/shim to S3"
    PrePyPI->>PrePyPI: "Upload gateway wheel to S3"
    
    GH->>PyPI: "pypi-upload job (uv publish)"
    PyPI-->>GH: "Package published"
    
    GH->>PostPyPI: "Trigger upload-post-pypi"
    PostPyPI->>PostPyPI: "Upload JSON schemas to S3"
    PostPyPI->>PostPyPI: "Write latest-version marker"
    
    GH->>Docker: "server-docker-upload job"
    Docker->>Docker: "Build multi-arch images"
    Docker->>Docker: "Create/Push manifest"
    Docker-->>GH: "Images published"
```

**Release Workflow Stages:**
1. **Version Computation**: Extract version from tag, determine if it's a pre-release.
2. **Artifact Building**: Compile all binaries, packages, and schemas.
3. **Pre-PyPI Upload**: Publish runner/gateway to S3 (required before PyPI installation as `dstack` package pulls these).
4. **PyPI Publication**: Upload Python package to PyPI registry using `uv publish`.
5. **Post-PyPI Upload**: Publish schemas and version markers to S3.
6. **Docker Upload**: Build and publish multi-platform server images.

**Sources:** [.github/workflows/release.yml:12-115](), [.github/workflows/build-artifacts.yml:1-261]()

## Artifact Building Pipeline

The `build-artifacts.yml` workflow is a reusable workflow that builds all release components.

### Build Jobs Dependency Graph

```mermaid
graph TB
    subgraph "Build Phase"
        FrontendBuild["frontend-build<br/>(React statics)"]
        PythonBuild["python-build<br/>(src/dstack)"]
        RunnerCompile["runner-compile<br/>(Go binaries)"]
        GatewayBuild["gateway-build<br/>(src/dstack/gateway)"]
        GenerateSchema["generate-json-schema<br/>(Pydantic)"]
    end

    subgraph "Verification"
        PythonTest["python-test<br/>(pytest)"]
        RunnerTest["runner-test<br/>(go test)"]
    end

    FrontendBuild --> PythonBuild
    RunnerTest --> RunnerCompile
    PythonBuild --> PythonTest
```

**Sources:** [.github/workflows/build-artifacts.yml:16-261]()

### Go Binary Compilation
The runner and shim are compiled for Linux on both `amd64` and `arm64` architectures. The version is injected via `ldflags` into the `main.Version` variable during the build process.

**Sources:** [.github/workflows/build-artifacts.yml:139-172]()

### Python Package Build
The Python package build varies between staging and release. For release builds (`staging: false`), `src/dstack/version.py` is updated with `__is_release__ = True`.

**Sources:** [.github/workflows/build-artifacts.yml:201-239](), [src/dstack/version.py:1-11]()

## Docker Image Distribution

The `server-docker-upload` job builds multi-platform Docker images for the server.

### Multi-Arch Manifests
`dstack` uses Docker manifests to support `linux/amd64` and `linux/arm64/v8` under a single tag.

```bash
docker manifest create dstackai/dstack:$VERSION --amend dstackai/dstack:$VERSION-arm64 --amend dstackai/dstack:$VERSION-amd64
docker manifest push dstackai/dstack:$VERSION
```

### Docker Flavors
- **Standard**: The default server image based on `python:3.11-slim` using `docker/server/release/Dockerfile`.
- **Nebius**: A specialized image for Nebius environments, using `docker/server/Dockerfile.nebius`.
- **Base Images**: Images for runner instances containing CUDA, NCCL, and EFA drivers, defined in `docker/base/Dockerfile`.

**Sources:** [.github/workflows/release.yml:101-113](), [docker/server/release/Dockerfile:1-33](), [docker/base/Dockerfile:1-188]()

## Staging vs Production

The build system supports two modes controlled by the `staging` input parameter:

| Aspect | Staging (`staging: true`) | Production (`staging: false`) |
|---|---|---|
| **Trigger** | Push to `master`, PRs | Git tag push |
| **Python Version** | `0.0.0` (incremented by 150) | Actual tag version |
| **Runner S3 Bucket** | `dstack-runner-downloads-stgn` | `dstack-runner-downloads` |
| **Gateway Channel** | `stgn` | `release` |
| **Latest Tag** | Never applied | Applied for stable releases |

**Sources:** [.github/workflows/build.yml:21-63](), [.github/workflows/release.yml:35-78]()

## Update Check Mechanism

The CLI includes a mechanism to check for available updates by querying a version marker stored in S3.

```python
def get_latest_version() -> Optional[str]:
    latest_version_url = f"https://get.dstack.ai/{_get_channel()}/latest-version"
    # ... performs GET request with installation ID and current version
```

The channel is determined by the `__is_release__` flag in `src/dstack/version.py`. If `True`, it uses the `cli` channel; otherwise, it uses `stgn-cli`.

**Sources:** [src/dstack/_internal/cli/utils/updates.py:29-45](), [src/dstack/_internal/cli/utils/updates.py:85-86]()

## Documentation Release

Documentation is built using `MkDocs` and deployed to the `gh-pages` branch of the `dstackai/dstackai.github.io` repository. This process is triggered manually or via specific documentation workflows.

**Sources:** [.github/workflows/docs.yaml:1-30](), [.github/workflows/build-docs.yml]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mkdocs.yml](mkdocs.yml)
- [src/dstack/_internal/proxy/gateway/resources/nginx/service.jinja2](src/dstack/_internal/proxy/gateway/resources/nginx/service.jinja2)
- [src/dstack/_internal/proxy/gateway/routers/registry.py](src/dstack/_internal/proxy/gateway/routers/registry.py)
- [src/dstack/_internal/proxy/gateway/schemas/registry.py](src/dstack/_internal/proxy/gateway/schemas/registry.py)
- [src/dstack/_internal/proxy/gateway/services/nginx.py](src/dstack/_internal/proxy/gateway/services/nginx.py)
- [src/dstack/_internal/proxy/gateway/services/registry.py](src/dstack/_internal/proxy/gateway/services/registry.py)
- [src/dstack/_internal/proxy/lib/models.py](src/dstack/_internal/proxy/lib/models.py)
- [src/dstack/_internal/proxy/lib/services/service_connection.py](src/dstack/_internal/proxy/lib/services/service_connection.py)
- [src/dstack/_internal/server/services/gateways/client.py](src/dstack/_internal/server/services/gateways/client.py)
- [src/dstack/_internal/server/services/proxy/repo.py](src/dstack/_internal/server/services/proxy/repo.py)
- [src/dstack/_internal/server/services/services/__init__.py](src/dstack/_internal/server/services/services/__init__.py)
- [src/dstack/_internal/server/services/ssh.py](src/dstack/_internal/server/services/ssh.py)
- [src/tests/_internal/proxy/gateway/routers/test_registry.py](src/tests/_internal/proxy/gateway/routers/test_registry.py)

</details>



This page covers advanced usage patterns and optimization techniques in dstack, including multi-node distributed training, production model serving, on-premise infrastructure management, and GPU-level optimization.

For foundational concepts, see:
- [Runs](#6.1) for basic run configurations
- [Runs](#6.1) for single-node job submission  
- [Jobs](#6.2) for service deployment basics
- [Fleets](#6.3) for standard fleet configuration

---

## Distributed Training

Distributed training in dstack enables multi-node jobs for training large models across multiple GPUs and instances. The system automatically handles cluster formation, network configuration, and environment variable injection for distributed frameworks.

### Multi-Node Job Configuration

Multi-node jobs are specified using the `nodes` field in task configurations. Each node becomes a separate job within the same replica, coordinated during provisioning.

**Key Configuration Fields:**

| Field | Purpose | Example |
|-------|---------|---------|
| `nodes` | Number of nodes in the cluster | `4` |
| `jobs_per_replica` | Derived from nodes count | Set to `nodes` value |
| `replica_num` | Identifies job replicas | `0`, `1`, etc. |
| `job_num` | Node index within replica | `0` (master), `1`, `2`, etc. |

The `JobSpec` model stores the job structure with `jobs_per_replica` indicating multi-node setups and `job_num` identifying individual nodes within the cluster.

Sources: [src/dstack/_internal/core/models/runs.py:248-285](), [src/dstack/_internal/core/models/configurations.py:400-450]()

### Cluster Formation and Synchronization

**Cluster Formation Process:**

```mermaid
sequenceDiagram
    participant BG as "process_submitted_jobs"
    participant Master as "Master Job (job_num=0)"
    participant Worker as "Worker Job (job_num>0)"
    participant Fleet as "FleetModel"
    
    BG->>Master: "Process first (job_num=0)"
    Master->>Fleet: "Assign to/create fleet"
    Master->>Master: "Provision instance"
    Master->>Master: "Set job_provisioning_data"
    
    BG->>Worker: "Process worker"
    Worker->>Worker: "Check master provisioning"
    alt "Master not provisioned"
        Worker->>Worker: "Wait, update last_processed_at"
    else "Master provisioned"
        Worker->>Fleet: "Use same fleet as run"
        Worker->>Worker: "Provision with master_job_provisioning_data"
        Worker->>Worker: "Configure cluster networking"
    end
```

Sources: [src/dstack/_internal/server/background/tasks/process_submitted_jobs.py:192-217]()

The master job (`job_num=0`) is always processed first. Worker jobs wait for the master's `job_provisioning_data` to be available before provisioning. This ensures all nodes have the master's network information for cluster setup.

**Implementation Details:**

In `process_submitted_jobs._process_submitted_job()`:

1. **Master Job Selection**: Jobs with `job_num != 0` check for master job provisioning data.
2. **Fleet Assignment**: Worker jobs inherit `fleet_id` from `run_model.fleet_id` set by master.
3. **Synchronization**: Workers poll until master's `job_provisioning_data` is non-None.

Sources: [src/dstack/_internal/server/background/tasks/process_submitted_jobs.py:192-217]()

### Cluster Networking and Environment Variables

**Cluster Information Structure:**

```mermaid
graph TB
    ClusterInfo["ClusterInfo"]
    ClusterInfo --> job_ips["job_ips: List[str]<br/>All node IPs in order"]
    ClusterInfo --> master_job_ip["master_job_ip: str<br/>Master node IP"]
    ClusterInfo --> gpus_per_job["gpus_per_job: int<br/>GPUs per node"]
    
    JobRuntimeData["JobRuntimeData"]
    JobRuntimeData --> network_mode["network_mode: NetworkMode<br/>HOST or BRIDGE"]
    JobRuntimeData --> gpu["gpu: Optional[int]<br/>GPU count for container"]
```

Sources: [src/dstack/_internal/core/models/runs.py:348-352](), [src/dstack/_internal/core/models/runs.py:321-346]()

The `ClusterInfo` object is constructed in `process_running_jobs._get_cluster_info()` and contains private IPs of all nodes and the master node. Standard distributed training environment variables like `DSTACK_NODE_RANK` and `DSTACK_MASTER_NODE_IP` are automatically set.

Sources: [src/dstack/_internal/server/background/tasks/process_running_jobs.py:191-196]()

---

## Model Serving

Model serving in dstack deploys models as production endpoints with auto-scaling, health checks, and optional OpenAI-compatible APIs.

### Service Architecture and Proxying

Services use a proxy architecture to route traffic to replicas. This can happen either via an in-server proxy or a standalone gateway.

**Proxy Component Interaction:**

```mermaid
graph TB
    subgraph "Server Space"
        RunModel["RunModel"]
        JobModel["JobModel"]
        ServerProxyRepo["ServerProxyRepo"]
    end

    subgraph "Proxy Space"
        ServiceConnectionPool["ServiceConnectionPool"]
        SSHTunnel["SSHTunnel"]
        ServiceClient["ServiceClient"]
    end

    ServerProxyRepo -- "select(JobModel)" --> JobModel
    ServiceConnectionPool -- "get_or_add" --> SSHTunnel
    SSHTunnel -- "forwarded_sockets" --> ServiceClient
```

Sources: [src/dstack/_internal/server/services/proxy/repo.py:38-42](), [src/dstack/_internal/proxy/lib/services/service_connection.py:38-72](), [src/dstack/_internal/proxy/lib/services/service_connection.py:108-115]()

### Gateway Integration

When a service is registered with a gateway, the server communicates with the gateway's API to manage routing and SSL certificates.

**Gateway Registration Flow:**

1. `register_service` in the server determines if a gateway is required [src/dstack/_internal/server/services/services/__init__.py:49-86]().
2. The `GatewayClient` calls the gateway's `/api/registry/{project}/services/register` endpoint [src/dstack/_internal/server/services/gateways/client.py:37-70]().
3. The gateway uses `Nginx` to update site configurations and `certbot` for HTTPS [src/dstack/_internal/proxy/gateway/services/nginx.py:107-112]().

Sources: [src/dstack/_internal/server/services/services/__init__.py:87-97](), [src/dstack/_internal/proxy/gateway/routers/registry.py:20-44](), [src/dstack/_internal/proxy/gateway/services/nginx.py:88-106]()

### Model Routers (SGLang)

For advanced model serving, dstack supports specialized routers like `SGLang`. The gateway can allocate specific ports and manage worker URLs for these routers, supporting features like PD disaggregation [src/dstack/_internal/proxy/gateway/services/nginx.py:153-163]().

Sources: [src/dstack/_internal/proxy/gateway/services/nginx.py:114-146](), [src/dstack/_internal/core/models/routers.py:23-27]()

---

## SSH Fleet Management

SSH fleets allow `dstack` to orchestrate workloads on pre-existing servers (on-prem or other clouds) by connecting via SSH.

### SSH Connectivity and Tunnels

The proxy layer uses `SSHTunnel` to establish secure connections to service replicas. It supports multiple proxy hops, including a "head proxy" (bastion) and an instance-level proxy [src/dstack/_internal/proxy/lib/services/service_connection.py:51-72]().

**Replica Connection Model:**
- **ssh_destination**: The final target (e.g., `root@localhost` for dockerized jobs) [src/dstack/_internal/proxy/lib/models.py:24-25]().
- **ssh_proxy**: The intermediate jump host [src/dstack/_internal/proxy/lib/models.py:26]().
- **ssh_head_proxy**: An optional top-level bastion host [src/dstack/_internal/proxy/lib/models.py:30]().

Sources: [src/dstack/_internal/proxy/lib/services/service_connection.py:38-79](), [src/dstack/_internal/proxy/lib/models.py:21-33]()

---

## GPU Optimization

dstack supports `NVIDIA`, `AMD`, `Google TPU`, and `Tenstorrent` accelerators [README.md:21-23](). Optimization involves hardware-specific device mapping and monitoring.

### DCGM and Metrics

For NVIDIA GPUs, the system can monitor health and performance using DCGM. The `ServiceStats` and `StatsCollector` in the gateway/proxy layers help track service-level metrics which can be used for auto-scaling decisions.

Sources: [src/dstack/_internal/server/services/gateways/client.py:14-15](), [src/dstack/_internal/proxy/gateway/services/registry.py:32-33]()

---

## Proxy Architecture

The `dstack-proxy` is a core component that facilitates communication between the user/gateway and the service replicas running on instances.

### Connection Pooling

The `ServiceConnectionPool` manages active `ServiceConnection` objects. It prevents leaking resources by clearing cookies and reusing tunnels for requests to the same replica [src/dstack/_internal/proxy/lib/services/service_connection.py:32-35]().

**Proxy Logic Flow:**
1. A request arrives for a service.
2. The proxy looks up the service and its replicas in the `BaseProxyRepo` [src/dstack/_internal/proxy/lib/repo.py:29-30]().
3. A connection is retrieved or created in the `ServiceConnectionPool` [src/dstack/_internal/proxy/lib/services/service_connection.py:108-115]().
4. The request is forwarded over a Unix socket that is tunneled to the replica's app port [src/dstack/_internal/proxy/lib/services/service_connection.py:65-70]().

Sources: [src/dstack/_internal/proxy/lib/services/service_connection.py:100-139](), [src/dstack/_internal/proxy/lib/services/service_connection.py:140-163](), [src/dstack/_internal/server/services/proxy/repo.py:38-45]()

For more details, see the child pages:
- [Distributed Training](#10.1)
- [Model Serving](#10.2)
- [SSH Fleet Management](#10.3)
- [GPU Optimization](#10.4)
- [Proxy Architecture](#10.5)

---

# Page: Distributed Training

# Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mkdocs/blog/posts/amd-pd-disaggregation.md](mkdocs/blog/posts/amd-pd-disaggregation.md)
- [mkdocs/blog/posts/nvidia-dynamo.md](mkdocs/blog/posts/nvidia-dynamo.md)
- [mkdocs/docs/concepts/services.md](mkdocs/docs/concepts/services.md)
- [mkdocs/docs/examples/clusters/nccl-rccl-tests.md](mkdocs/docs/examples/clusters/nccl-rccl-tests.md)
- [mkdocs/docs/examples/inference/dynamo.md](mkdocs/docs/examples/inference/dynamo.md)
- [mkdocs/docs/examples/inference/sglang.md](mkdocs/docs/examples/inference/sglang.md)
- [mkdocs/docs/examples/inference/vllm.md](mkdocs/docs/examples/inference/vllm.md)
- [src/dstack/_internal/core/backends/aws/compute.py](src/dstack/_internal/core/backends/aws/compute.py)
- [src/dstack/_internal/core/backends/azure/compute.py](src/dstack/_internal/core/backends/azure/compute.py)
- [src/dstack/_internal/core/backends/base/compute.py](src/dstack/_internal/core/backends/base/compute.py)
- [src/dstack/_internal/core/backends/base/offers.py](src/dstack/_internal/core/backends/base/offers.py)
- [src/dstack/_internal/core/backends/gcp/compute.py](src/dstack/_internal/core/backends/gcp/compute.py)
- [src/dstack/_internal/core/backends/gcp/resources.py](src/dstack/_internal/core/backends/gcp/resources.py)
- [src/dstack/_internal/core/backends/lambdalabs/compute.py](src/dstack/_internal/core/backends/lambdalabs/compute.py)
- [src/dstack/_internal/core/backends/nebius/compute.py](src/dstack/_internal/core/backends/nebius/compute.py)
- [src/dstack/_internal/core/backends/oci/compute.py](src/dstack/_internal/core/backends/oci/compute.py)
- [src/dstack/_internal/core/models/instances.py](src/dstack/_internal/core/models/instances.py)
- [src/dstack/_internal/core/models/routers.py](src/dstack/_internal/core/models/routers.py)
- [src/dstack/_internal/proxy/lib/const.py](src/dstack/_internal/proxy/lib/const.py)
- [src/dstack/_internal/server/background/pipeline_tasks/service_router_worker_sync.py](src/dstack/_internal/server/background/pipeline_tasks/service_router_worker_sync.py)
- [src/dstack/_internal/server/services/proxy/services/service_proxy.py](src/dstack/_internal/server/services/proxy/services/service_proxy.py)
- [src/dstack/_internal/server/services/runs/replicas.py](src/dstack/_internal/server/services/runs/replicas.py)
- [src/dstack/_internal/server/services/runs/service_router_worker_sync.py](src/dstack/_internal/server/services/runs/service_router_worker_sync.py)
- [src/dstack/_internal/server/services/runs/spec.py](src/dstack/_internal/server/services/runs/spec.py)
- [src/tests/_internal/server/services/runs/test_spec.py](src/tests/_internal/server/services/runs/test_spec.py)

</details>



This page documents how `dstack` handles workloads that span multiple compute nodes. Distributed training and multi-node workloads are essential for large AI models that exceed the capacity of a single machine or require specialized networking like EFA/RoCE for collective communications.

## Overview

`dstack` supports multi-node workloads through its task and service configuration systems. The platform automates the complex lifecycle of distributed clusters:

1.  **Provisioning**: Creating multiple instances simultaneously across supported backends.
2.  **Cluster Placement**: Utilizing placement groups (e.g., AWS Cluster Placement Groups) to minimize network latency between nodes.
3.  **Coordination**: Injecting environment variables (rank, world size, master IP) and establishing internal networking.
4.  **Runtime Support**: Integrating with `torchrun`, Ray, and MPI-based frameworks.

Sources:
- [src/dstack/_internal/core/models/runs.py:185-365]()
- [src/dstack/_internal/server/services/runs/spec.py:66-135]()

## Distributed Architecture

```mermaid
graph TB
    subgraph "Server Orchestration"
        RunSpec["RunSpec (nodes > 1)"]
        JobConfig["JobConfigurator"]
        RunSpec --> JobConfig
        JobConfig --> Job0["Job (Rank 0/Master)"]
        JobConfig --> JobN["Job (Rank N/Worker)"]
    end
    
    subgraph "Backend Layer"
        Compute["ComputeWithMultinodeSupport"]
        Placement["ComputeWithPlacementGroupSupport"]
        Placement --> PG["PlacementGroup (Strategy: CLUSTER)"]
        Compute --> Instances["Fleet Instances"]
    end
    
    subgraph "Node Runtime"
        Rank0["Master Node (DSTACK_NODE_RANK=0)"]
        RankN["Worker Node (DSTACK_NODE_RANK=n)"]
        Rank0 -- "NCCL/RCCL (EFA/RoCE)" --> RankN
    end

    Job0 --> Rank0
    JobN --> RankN
    PG -.-> Instances
```

In a distributed run, `dstack` generates one `Job` per node. The first job (`job_num=0`) is designated as the master. The server ensures all nodes are part of the same `Fleet` and, if supported by the backend, the same `PlacementGroup`.

Sources:
- [src/dstack/_internal/core/backends/base/compute.py:121-156]()
- [src/dstack/_internal/core/models/placement.py:67-71]()

## Cluster Placement Strategies

To achieve the high bandwidth required for distributed training (e.g., NCCL), `dstack` utilizes backend-specific placement groups.

| Backend | Implementation | Strategy |
|---------|----------------|----------|
| **AWS** | `AWSCompute` | Uses `PlacementGroup` with `Strategy="cluster"` to ensure instances are physically close in the same Availability Zone. [src/dstack/_internal/core/backends/aws/compute.py:116-128]() |
| **GCP** | `GCPCompute` | Supports `PlacementGroup` for compact placement and TCPX networking for A3/H100 instances. [src/dstack/_internal/core/backends/gcp/compute.py:105-117]() |
| **Nebius** | `NebiusCompute` | Uses `PlacementGroup` to allocate nodes within the same high-speed InfiniBand/RoCE fabric. [src/dstack/_internal/core/backends/nebius/compute.py:92-100]() |

Sources:
- [src/dstack/_internal/core/models/placement.py:70-71]()
- [src/dstack/_internal/core/backends/aws/compute.py:116-128]()
- [src/dstack/_internal/core/backends/gcp/compute.py:105-117]()

## Environment Variables

`dstack` automatically injects variables into every container to facilitate distributed coordination (e.g., for `torchrun` or MPI):

| Variable | Description |
|----------|-------------|
| `DSTACK_NODE_RANK` | The rank of the current node (0 for master). |
| `DSTACK_NODES_NUM` | Total number of nodes in the cluster (World Size). |
| `DSTACK_NODES_IPS` | Space-separated list of internal IPs of all nodes. |
| `DSTACK_MASTER_NODE_IP` | Internal IP address of the node where rank is 0. |
| `DSTACK_GPUS_NUM` | Total number of GPUs across the entire cluster. |
| `DSTACK_GPUS_PER_NODE` | Number of GPUs on the local node. |

Sources:
- [src/dstack/_internal/core/models/runs.py:185-240]()
- [mkdocs/docs/concepts/services.md:23-38]()

## Implementation: Multinode Support in Backends

The `Compute` interface is extended by `ComputeWithMultinodeSupport` to enable cluster-aware provisioning.

```mermaid
classDiagram
    class Compute {
        <<interface>>
        +run_job()
    }
    class ComputeWithMultinodeSupport {
        <<interface>>
    }
    class ComputeWithPlacementGroupSupport {
        <<interface>>
        +create_placement_group()
    }
    
    Compute <|-- ComputeWithMultinodeSupport
    ComputeWithMultinodeSupport <|-- ComputeWithPlacementGroupSupport
    
    class AWSCompute {
        +create_instance()
    }
    class GCPCompute {
        +create_instance()
    }
    
    ComputeWithPlacementGroupSupport <|-- AWSCompute
    ComputeWithMultinodeSupport <|-- GCPCompute
    ComputeWithMultinodeSupport <|-- AzureCompute
    ComputeWithMultinodeSupport <|-- OCICompute
```

### AWS Implementation
`AWSCompute` implements `ComputeWithPlacementGroupSupport`. When `nodes > 1`, the server calls the backend to create a placement group before launching instances. This ensures that if the cloud provider cannot fulfill the cluster request in a single AZ/Placement Group, the run fails early rather than creating a fragmented cluster.

Sources:
- [src/dstack/_internal/core/backends/aws/compute.py:116-128]()
- [src/dstack/_internal/core/backends/base/compute.py:121-156]()

### GCP Implementation
`GCPCompute` handles multi-node setups by configuring `Instance` structures with `network_performance_configs` and specific `machine_type` logic for TPU or A3 nodes.

Sources:
- [src/dstack/_internal/core/backends/gcp/compute.py:105-117]()
- [src/dstack/_internal/core/backends/gcp/resources.py:153-163]()

## Integration Examples

### 1. PyTorch Distributed (torchrun)
Users can leverage `DSTACK_MASTER_NODE_IP` and `DSTACK_NODE_RANK` to initialize `torchrun` without manual IP discovery.

```bash
torchrun --nnodes=$DSTACK_NODES_NUM \
         --node_rank=$DSTACK_NODE_RANK \
         --master_addr=$DSTACK_MASTER_NODE_IP \
         --master_port=29500 \
         train.py
```

### 2. MPI (NCCL/RCCL Tests)
For MPI-based workloads, the `DSTACK_NODES_IPS` variable is used to construct a `hostfile` on the fly.

```bash
# On Rank 0
for ip in $DSTACK_NODES_IPS; do
  echo "$ip slots=$DSTACK_GPUS_PER_NODE" >> hostfile
done
mpirun --hostfile hostfile ./all_reduce_perf ...
```

Sources:
- [mkdocs/docs/examples/clusters/nccl-rccl-tests.md:1-50]()
- [mkdocs/docs/concepts/services.md:28-38]()

## PD Disaggregation and Inference
In advanced scenarios like **PD Disaggregation** (Prefill-Decode disaggregation), `dstack` uses replica groups within a `ServiceConfiguration`. One group may handle prefill (compute-heavy) while another handles decoding (memory-bandwidth heavy), coordinated via a internal router.

Sources:
- [mkdocs/blog/posts/amd-pd-disaggregation.md:1-40]()
- [src/dstack/_internal/server/services/runs/spec.py:158-171]()

## Summary of Key Entities

| Entity | Role | File Reference |
|--------|------|----------------|
| `ComputeWithMultinodeSupport` | Mixin for backends that support multi-node provisioning. | [src/dstack/_internal/core/backends/base/compute.py:121-156]() |
| `PlacementGroup` | Model representing a logical grouping of nodes for low latency. | [src/dstack/_internal/core/models/placement.py:67-71]() |
| `JobProvisioningData` | Contains the `internal_ip` used to populate `DSTACK_NODES_IPS`. | [src/dstack/_internal/core/models/runs.py:43-48]() |
| `DSTACK_NODE_RANK` | Injected environment variable for distributed rank. | [src/dstack/_internal/core/models/runs.py:185-240]() |

Sources:
- [src/dstack/_internal/core/backends/base/compute.py:121-156]()
- [src/dstack/_internal/core/models/placement.py:67-71]()
- [src/dstack/_internal/core/models/runs.py:43-48]()

---

# Page: Model Serving

# Model Serving

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mkdocs/blog/posts/amd-pd-disaggregation.md](mkdocs/blog/posts/amd-pd-disaggregation.md)
- [mkdocs/blog/posts/nvidia-dynamo.md](mkdocs/blog/posts/nvidia-dynamo.md)
- [mkdocs/docs/concepts/services.md](mkdocs/docs/concepts/services.md)
- [mkdocs/docs/examples/clusters/nccl-rccl-tests.md](mkdocs/docs/examples/clusters/nccl-rccl-tests.md)
- [mkdocs/docs/examples/inference/dynamo.md](mkdocs/docs/examples/inference/dynamo.md)
- [mkdocs/docs/examples/inference/sglang.md](mkdocs/docs/examples/inference/sglang.md)
- [mkdocs/docs/examples/inference/vllm.md](mkdocs/docs/examples/inference/vllm.md)
- [src/dstack/_internal/proxy/gateway/resources/nginx/service.jinja2](src/dstack/_internal/proxy/gateway/resources/nginx/service.jinja2)
- [src/dstack/_internal/proxy/gateway/routers/registry.py](src/dstack/_internal/proxy/gateway/routers/registry.py)
- [src/dstack/_internal/proxy/gateway/schemas/registry.py](src/dstack/_internal/proxy/gateway/schemas/registry.py)
- [src/dstack/_internal/proxy/gateway/services/nginx.py](src/dstack/_internal/proxy/gateway/services/nginx.py)
- [src/dstack/_internal/proxy/gateway/services/registry.py](src/dstack/_internal/proxy/gateway/services/registry.py)
- [src/dstack/_internal/proxy/lib/models.py](src/dstack/_internal/proxy/lib/models.py)
- [src/dstack/_internal/proxy/lib/services/service_connection.py](src/dstack/_internal/proxy/lib/services/service_connection.py)
- [src/dstack/_internal/server/background/scheduled_tasks/probes.py](src/dstack/_internal/server/background/scheduled_tasks/probes.py)
- [src/dstack/_internal/server/services/gateways/client.py](src/dstack/_internal/server/services/gateways/client.py)
- [src/dstack/_internal/server/services/jobs/job_replica_grpc_client.py](src/dstack/_internal/server/services/jobs/job_replica_grpc_client.py)
- [src/dstack/_internal/server/services/jobs/job_replica_http_client.py](src/dstack/_internal/server/services/jobs/job_replica_http_client.py)
- [src/dstack/_internal/server/services/jobs/job_replica_tunnel.py](src/dstack/_internal/server/services/jobs/job_replica_tunnel.py)
- [src/dstack/_internal/server/services/proxy/repo.py](src/dstack/_internal/server/services/proxy/repo.py)
- [src/dstack/_internal/server/services/runs/router_worker_sync.py](src/dstack/_internal/server/services/runs/router_worker_sync.py)
- [src/dstack/_internal/server/services/services/__init__.py](src/dstack/_internal/server/services/services/__init__.py)
- [src/dstack/_internal/server/services/ssh.py](src/dstack/_internal/server/services/ssh.py)
- [src/tests/_internal/proxy/gateway/routers/test_registry.py](src/tests/_internal/proxy/gateway/routers/test_registry.py)
- [src/tests/_internal/server/background/scheduled_tasks/test_probes.py](src/tests/_internal/server/background/scheduled_tasks/test_probes.py)
- [src/tests/_internal/server/services/runs/test_router_worker_sync.py](src/tests/_internal/server/services/runs/test_router_worker_sync.py)

</details>



This page explains how to deploy models as scalable services using `dstack`. It covers service configuration, OpenAI-compatible endpoints, gateway integration, and advanced architectures like Prefill-Decode (PD) disaggregation with SGLang and Dynamo.

## Architecture Overview

`dstack` orchestrates service deployments by bridging high-level `ServiceConfiguration` with low-level execution on compute instances. When a service is deployed, the server registers it within its internal proxy or an external gateway.

**Service Registration and Proxy Architecture**

```mermaid
graph TD
    subgraph "Server Space"
        RunModel["RunModel"]
        ProjectModel["ProjectModel"]
        JobModel["JobModel"]
        ServerProxyRepo["ServerProxyRepo"]
    end

    subgraph "Proxy Logic"
        ServiceConnectionPool["ServiceConnectionPool"]
        ServiceConnection["ServiceConnection"]
        SSHTunnel["SSHTunnel"]
    end

    subgraph "Execution Layer"
        Instance["InstanceModel"]
        Runner["dstack-runner"]
        Container["LLM Container (vLLM/SGLang)"]
    end

    RunModel -->|"references"| ProjectModel
    JobModel -->|"belongs to"| RunModel
    ServerProxyRepo -->|"queries"| JobModel
    ServerProxyRepo -->|"constructs"| Service["proxy.lib.models.Service"]
    
    ServiceConnectionPool -->|"manages"| ServiceConnection
    ServiceConnection -->|"establishes"| SSHTunnel
    SSHTunnel -->|"connects to"| Runner
    Runner -->|"proxies to"| Container
```

Sources:
- [src/dstack/_internal/server/services/proxy/repo.py:38-141]()
- [src/dstack/_internal/proxy/lib/services/service_connection.py:38-79]()
- [src/dstack/_internal/server/services/services/__init__.py:49-97]()

## Service Registration

The `register_service` function in `dstack` handles the logic of attaching a service to a gateway or the server's internal proxy.

| Function | File | Description |
|----------|------|-------------|
| `register_service` | `services/services/__init__.py` | Main entry point for registering a service run. It determines if a gateway should be used. |
| `_register_service_in_gateway` | `services/services/__init__.py` | Configures the service on a `GatewayModel`, including domain interpolation and HTTPS settings. |
| `register_replica` | `proxy/gateway/services/registry.py` | Registers an individual job (replica) within a gateway's proxy registry. |

### Data Flow for Gateway Registration
1. **Validation**: The server checks if the gateway is `RUNNING` and accepts new services [src/dstack/_internal/server/services/services/__init__.py:107-111]().
2. **Domain Mapping**: It generates a service URL based on the `wildcard_domain` (e.g., `https://run-name.example.com`) [src/dstack/_internal/server/services/services/__init__.py:168]().
3. **Registry Update**: The `GatewayClient` calls the gateway's API to register the service and its replicas [src/dstack/_internal/server/services/gateways/client.py:37-75]().

Sources:
- [src/dstack/_internal/server/services/services/__init__.py:49-180]()
- [src/dstack/_internal/server/services/gateways/client.py:37-140]()

## OpenAI-Compatible Endpoints

`dstack` provides built-in support for OpenAI-compatible APIs. When a `model` is specified in the `ServiceConfiguration`, the proxy (server-side or gateway) configures an entrypoint that emulates the OpenAI API structure.

**OpenAI Registry Logic**
- **Model Specification**: The `ServiceSpec` stores model details which are used by `ServerProxyRepo.list_models` to expose available models via the proxy [src/dstack/_internal/server/services/proxy/repo.py:143-170]().
- **Gateway Entrypoints**: On a gateway, the `GatewayClient` registers an OpenAI entrypoint that maps the gateway's base domain to the model serving logic [src/dstack/_internal/server/services/gateways/client.py:52-54]().

Sources:
- [src/dstack/_internal/server/services/proxy/repo.py:143-170]()
- [src/dstack/_internal/server/services/gateways/client.py:52-54]()
- [src/dstack/_internal/proxy/lib/models.py:112-118]()

## Advanced Serving: Prefill-Decode Disaggregation

For high-performance LLM serving, `dstack` supports Prefill-Decode (PD) disaggregation using frameworks like **SGLang** and **NVIDIA Dynamo**. This involves splitting the workload across different replica groups: a router/gateway, prefill workers, and decode workers.

### SGLang PD Disaggregation
In this mode, a central router (often Shepherd Model Gateway - SMG) manages the distribution of requests.

```yaml
type: service
replicas:
  - count: 1
    commands: [ "smg launch --pd-disaggregation ..." ]
    router: { type: sglang }
  - count: 1..4
    commands: [ "python -m sglang.launch_server --disaggregation-mode prefill ..." ]
  - count: 1..8
    commands: [ "python -m sglang.launch_server --disaggregation-mode decode ..." ]
```

**Router-Worker Synchronization**
The server runs a reconciliation loop (`router_worker_sync.py`) that ensures the SGLang router is aware of all `RUNNING` dstack worker replicas. It uses both HTTP and gRPC (via `smg_grpc_proto`) to update the router's worker list [src/dstack/_internal/server/services/runs/router_worker_sync.py:127-145]().

Sources:
- [mkdocs/docs/examples/inference/sglang.md:138-212]()
- [src/dstack/_internal/server/services/runs/router_worker_sync.py:1-45]()

### NVIDIA Dynamo Integration
Dynamo uses an `etcd`/`NATS` stack for discovery. `dstack` injects the `DSTACK_ROUTER_INTERNAL_IP` into worker replicas so they can connect to the router's discovery backend [mkdocs/docs/examples/inference/dynamo.md:57-60]().

Sources:
- [mkdocs/docs/examples/inference/dynamo.md:17-112]()

## Gateway Proxy Implementation

The gateway uses **Nginx** as its primary data plane. The `Nginx` class manages configuration generation using Jinja2 templates.

**Nginx Configuration Mapping**

```mermaid
graph LR
    subgraph "Nginx Config (service.jinja2)"
        Upstream["upstream {domain}.upstream"]
        ServerBlock["server { server_name domain; }"]
        AuthLoc["location = /_dstack_auth"]
    end

    subgraph "Code Entities"
        ServiceConfig["ServiceConfig (Pydantic)"]
        ReplicaConfig["ReplicaConfig (Pydantic)"]
        NginxClass["Nginx (nginx.py)"]
    end

    ServiceConfig -->|"renders"| ServerBlock
    ReplicaConfig -->|"defines"| Upstream
    NginxClass -->|"calls"| ServiceConfig
```

**Key Features:**
- **Load Balancing**: Replicas are added as `server unix:path` or `server ip:port` entries in an Nginx `upstream` block [src/dstack/_internal/proxy/gateway/resources/nginx/service.jinja2:5-14]().
- **Authentication**: Nginx uses `auth_request` to validate tokens against the `dstack` server or gateway's local auth handler [src/dstack/_internal/proxy/gateway/resources/nginx/service.jinja2:102-114]().
- **SSL**: Integration with Certbot/ACME for automated HTTPS certificate management [src/dstack/_internal/proxy/gateway/services/nginx.py:111-112]().

Sources:
- [src/dstack/_internal/proxy/gateway/services/nginx.py:88-182]()
- [src/dstack/_internal/proxy/gateway/resources/nginx/service.jinja2:1-134]()

## Connection Management

`ServiceConnectionPool` maintains active tunnels to service replicas. 

- **Tunnels**: It uses `SSHTunnel` to forward local Unix sockets to the `app_port` on the remote instance [src/dstack/_internal/proxy/lib/services/service_connection.py:60-72]().
- **Clients**: Each connection provides a `ServiceClient` (extending `httpx.AsyncClient`) configured to communicate over the UDS (Unix Domain Socket) [src/dstack/_internal/proxy/lib/services/service_connection.py:73-79]().
- **Load Balancing**: The `get_service_replica_client` function performs simple random selection among available replicas when Nginx is not used [src/dstack/_internal/proxy/lib/services/service_connection.py:140-163]().

Sources:
- [src/dstack/_internal/proxy/lib/services/service_connection.py:38-163]()
- [src/dstack/_internal/proxy/lib/models.py:21-33]()

---

# Page: SSH Fleet Management

# SSH Fleet Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mkdocs/docs/concepts/exports.md](mkdocs/docs/concepts/exports.md)
- [mkdocs/docs/concepts/fleets.md](mkdocs/docs/concepts/fleets.md)
- [mkdocs/docs/concepts/snippets/manage-fleets.ext](mkdocs/docs/concepts/snippets/manage-fleets.ext)
- [mkdocs/docs/examples/accelerators/tenstorrent.md](mkdocs/docs/examples/accelerators/tenstorrent.md)
- [mkdocs/docs/guides/protips.md](mkdocs/docs/guides/protips.md)
- [mkdocs/docs/guides/tenant-isolation.md](mkdocs/docs/guides/tenant-isolation.md)
- [mkdocs/docs/guides/troubleshooting.md](mkdocs/docs/guides/troubleshooting.md)
- [mkdocs/docs/reference/plugins/python/index.md](mkdocs/docs/reference/plugins/python/index.md)
- [runner/internal/shim/host/gpu_test.go](runner/internal/shim/host/gpu_test.go)
- [runner/internal/shim/host/testdata/tenstorrent/README.md](runner/internal/shim/host/testdata/tenstorrent/README.md)
- [runner/internal/shim/host/testdata/tenstorrent/blackhole_8xp150.json](runner/internal/shim/host/testdata/tenstorrent/blackhole_8xp150.json)
- [runner/internal/shim/host/testdata/tenstorrent/blackhole_boards.json](runner/internal/shim/host/testdata/tenstorrent/blackhole_boards.json)
- [src/dstack/_internal/cli/commands/run.py](src/dstack/_internal/cli/commands/run.py)
- [src/dstack/_internal/core/models/fleets.py](src/dstack/_internal/core/models/fleets.py)
- [src/dstack/_internal/core/models/profiles.py](src/dstack/_internal/core/models/profiles.py)
- [src/dstack/_internal/core/models/resources.py](src/dstack/_internal/core/models/resources.py)
- [src/dstack/_internal/core/services/ssh/attach.py](src/dstack/_internal/core/services/ssh/attach.py)
- [src/dstack/_internal/core/services/ssh/ports.py](src/dstack/_internal/core/services/ssh/ports.py)
- [src/dstack/_internal/core/services/ssh/tunnel.py](src/dstack/_internal/core/services/ssh/tunnel.py)
- [src/dstack/_internal/server/services/fleets.py](src/dstack/_internal/server/services/fleets.py)
- [src/dstack/_internal/server/services/instances.py](src/dstack/_internal/server/services/instances.py)
- [src/dstack/_internal/server/services/runner/ssh.py](src/dstack/_internal/server/services/runner/ssh.py)
- [src/dstack/_internal/utils/ssh.py](src/dstack/_internal/utils/ssh.py)
- [src/tests/_internal/core/models/test_resources.py](src/tests/_internal/core/models/test_resources.py)
- [src/tests/_internal/core/services/ssh/test_tunnel.py](src/tests/_internal/core/services/ssh/test_tunnel.py)
- [src/tests/_internal/server/routers/test_fleets.py](src/tests/_internal/server/routers/test_fleets.py)
- [src/tests/_internal/server/services/test_instances.py](src/tests/_internal/server/services/test_instances.py)
- [src/tests/_internal/utils/test_ssh.py](src/tests/_internal/utils/test_ssh.py)

</details>



SSH fleet management enables `dstack` to orchestrate on-prem servers and bare-metal machines without requiring cloud backend configurations. This document covers the technical implementation of SSH fleets, including configuration, provisioning, deployment, and lifecycle management.

For information about standard cloud-based fleets, see [Fleets](#6.3). For general backend configuration, see [Backend Architecture](#3.1).

## Overview

SSH fleets allow users to register existing servers (on-prem, bare-metal, or any SSH-accessible machines) as `dstack` instances. Unlike standard fleets that provision instances through cloud APIs, SSH fleets connect to pre-existing machines via SSH and deploy the `dstack-shim` runtime to manage workloads.

Key characteristics:
- **On-prem Integration**: No cloud backend configuration required.
- **SSH Protocol**: Uses SSH for remote access, deployment, and health monitoring.
- **Jump Hosts**: Supports SSH proxies (`proxy_jump`) for accessing machines behind firewalls.
- **Manual Fleet Scaling**: Instances are manually defined in the fleet configuration rather than automatically provisioned via cloud APIs.
- **Backend Abstraction**: Primarily uses `BackendType.REMOTE` (often referred to as `remote` in code) throughout the system.

Sources: `[src/dstack/_internal/core/models/fleets.py:108-149]()`, `[src/dstack/_internal/core/models/instances.py:18-35]()`

## Architecture

### System Components and Code Entities

The following diagram maps natural language components to specific code entities within the `dstack` server and execution layer.

```mermaid
graph TB
    subgraph "User Interface & CLI"
        CLI["RunCommand / ApplyCommand"]
        Config["FleetConfiguration / SSHParams"]
    end
    
    subgraph "dstack Server Services"
        FleetService["fleets.py: list_fleets / apply_fleet_plan"]
        InstanceService["instances.py: switch_instance_status"]
        RunnerSSH["runner/ssh.py: runner_ssh_tunnel"]
    end
    
    subgraph "Data Models (DB)"
        FleetModel["FleetModel"]
        InstanceModel["InstanceModel"]
        SSHConnection["SSHConnectionParams"]
    end
    
    subgraph "Remote Execution"
        Shim["dstack-shim (Go)"]
        Tunnel["tunnel.py: SSHTunnel"]
        Attach["attach.py: SSHAttach"]
    end
    
    Config --> CLI
    CLI --> FleetService
    FleetService --> FleetModel
    FleetModel --> InstanceModel
    InstanceModel --> SSHConnection
    
    InstanceService --> RunnerSSH
    RunnerSSH --> Tunnel
    Tunnel --> Shim
    Attach --> Tunnel
```

Sources: `[src/dstack/_internal/server/services/fleets.py:105-126]()`, `[src/dstack/_internal/server/services/instances.py:71-101]()`, `[src/dstack/_internal/core/services/ssh/tunnel.py:61-113]()`, `[src/dstack/_internal/core/services/ssh/attach.py:152-182]()`

### Data Flow: SSH Tunnel and Attach Subsystem

When a user attaches to a run or when the server communicates with a runner on an SSH fleet, the `SSHTunnel` and `SSHAttach` classes coordinate the connection.

```mermaid
sequenceDiagram
    participant CLI as CLI (BaseSSHAttach)
    participant Tunnel as SSHTunnel
    participant SSH as Remote SSH Host
    participant Shim as dstack-shim (Port 10998)

    CLI->>Tunnel: init(destination, identity, forwarded_sockets)
    CLI->>Tunnel: open()
    Tunnel->>SSH: ssh -i identity -L local:remote -N -f -S control.sock
    SSH-->>Tunnel: Connection established (Background)
    
    Note over CLI,Shim: Tunnel active via ControlMaster
    
    CLI->>Shim: HTTP Request via Forwarded Port
    Shim-->>CLI: Response
    
    CLI->>Tunnel: close()
    Tunnel->>SSH: ssh -S control.sock -O exit
    SSH-->>Tunnel: Tunnel closed
```

Sources: `[src/dstack/_internal/core/services/ssh/tunnel.py:118-165]()`, `[src/dstack/_internal/core/services/ssh/attach.py:109-126]()`

## Configuration

### SSH Fleet Schema

SSH fleets are defined using `SSHParams` and `SSHHostParams`. Unlike cloud fleets, they require an explicit list of hosts.

| Class | Field | Description |
|-------|-------|-------------|
| `SSHParams` | `hosts` | List of `SSHHostParams` or hostnames. |
| `SSHParams` | `user` | Default SSH user for all hosts. |
| `SSHParams` | `identity_file` | Path to the private key for all hosts. |
| `SSHHostParams` | `hostname` | IP address or domain to connect to. |
| `SSHHostParams` | `proxy_jump` | Optional `SSHProxyParams` for jump host configuration. |
| `SSHHostParams` | `blocks` | Resource subdivision (e.g., `auto` or integer). |

Sources: `[src/dstack/_internal/core/models/fleets.py:57-148]()`

### Resource Subdivision (Blocks)

SSH hosts can be split into multiple "blocks" to allow multiple jobs to share a single physical server.
- **Manual**: Specify an integer in `SSHHostParams.blocks`.
- **Auto**: Set `blocks: auto`. The system calculates blocks based on CPU and GPU counts.
- **Validation**: The number of GPUs and CPUs must be divisible by the number of blocks.

Sources: `[src/dstack/_internal/core/models/fleets.py:82-93]()`, `[src/dstack/_internal/core/models/resources.py:141-215]()`

## Implementation Details

### SSH Tunneling and Port Forwarding

The `SSHTunnel` class handles the low-level `ssh` command execution. It uses `ControlMaster` to manage persistent connections.

**Key Features:**
- **Control Sockets**: Uses `-S` to specify a control socket path, allowing the tunnel to be closed cleanly without killing the process by PID. `[src/dstack/_internal/core/services/ssh/tunnel.py:140-153]()`
- **Identity Handling**: Supports both file paths and raw private key content (via temporary files). `[src/dstack/_internal/core/services/ssh/tunnel.py:103-112]()`
- **Batch Mode**: Optionally enables `BatchMode=yes` to disable interactive prompts. `[src/dstack/_internal/core/services/ssh/tunnel.py:158-165]()`
- **Forwarding**: Supports both local (`-L`) and reverse (`-R`) port forwarding via `SocketPair`. `[src/dstack/_internal/core/services/ssh/tunnel.py:56-60]()`

### SSH Attach Subsystem

The `SSHAttach` class (and its base `BaseSSHAttach`) manages the user's local SSH configuration to facilitate seamless `ssh <run_name>` commands.

**Logic Flow:**
1. **Config Update**: `include_ssh_config` adds a `dstack` specific config to the user's `~/.ssh/config`. `[src/dstack/_internal/utils/ssh.py:147-180]()`
2. **Host Management**: `_add_hosts_to_ssh_config` writes temporary host entries (e.g., `Host <run_name>`) to redirect SSH traffic through the tunnel. `[src/dstack/_internal/core/services/ssh/attach.py:137-142]()`
3. **Port Locking**: Uses `PortsLock` to ensure local ports used for tunneling do not conflict. `[src/dstack/_internal/core/services/ssh/attach.py:44-63]()`

Sources: `[src/dstack/_internal/core/services/ssh/attach.py:109-150]()`, `[src/dstack/_internal/utils/ssh.py:181-210]()`

### Server-Side Connection Pooling

To optimize performance, the server maintains a pool of SSH connections to fleet instances via `instance_connection_pool`.

**Decorator Pattern**:
The `runner_ssh_tunnel` decorator is used in `src/dstack/_internal/server/services/runner/ssh.py` to wrap API calls to runners.
- It checks if `SERVER_SSH_POOL_ENABLED` is set. `[src/dstack/_internal/server/services/runner/ssh.py:60-64]()`
- It attempts to reuse a cached connection from `instance_connection_pool.get_or_open`. `[src/dstack/_internal/server/services/runner/ssh.py:88-93]()`
- If a connection is dead, it drops the key and retries once. `[src/dstack/_internal/server/services/runner/ssh.py:98-102]()`

Sources: `[src/dstack/_internal/server/services/runner/ssh.py:22-104]()`

## Host Reconciliation

When a fleet is applied, the `FleetsService` reconciles the desired state (from YAML) with the current state in the database.

1. **Plan Generation**: `get_fleet_plan` calculates the diff between `FleetConfiguration` and the existing `FleetModel`. `[src/dstack/_internal/server/services/fleets.py:350-400]()` (estimated range based on imports)
2. **SSH Key Management**: Private keys provided in the configuration are validated using `pkey_from_str`. `[src/dstack/_internal/server/services/fleets.py:100]()`
3. **Instance Mapping**: Each host in the `SSHParams` is mapped to an `InstanceModel`. If a host is removed from the YAML, the corresponding instance is marked for termination.

Sources: `[src/dstack/_internal/server/services/fleets.py:21-33]()`, `[src/dstack/_internal/core/models/fleets.py:150-189]()`

---

# Page: GPU Optimization

# GPU Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runner/internal/shim/host/gpu.go](runner/internal/shim/host/gpu.go)
- [runner/internal/shim/host/host.go](runner/internal/shim/host/host.go)
- [runner/internal/shim/host_info.go](runner/internal/shim/host_info.go)
- [runner/internal/shim/resources.go](runner/internal/shim/resources.go)
- [runner/internal/shim/resources_test.go](runner/internal/shim/resources_test.go)
- [scripts/packer/provisioners/cuda.sh](scripts/packer/provisioners/cuda.sh)
- [scripts/packer/provisioners/downgrade-azure-kernel.sh](scripts/packer/provisioners/downgrade-azure-kernel.sh)
- [scripts/packer/provisioners/install-nvidia-grid-driver-for-azure.sh](scripts/packer/provisioners/install-nvidia-grid-driver-for-azure.sh)
- [scripts/packer/versions.json](scripts/packer/versions.json)
- [src/dstack/_internal/utils/gpu.py](src/dstack/_internal/utils/gpu.py)
- [src/tests/_internal/core/backends/azure/test_compute.py](src/tests/_internal/core/backends/azure/test_compute.py)
- [src/tests/_internal/utils/test_gpu.py](src/tests/_internal/utils/test_gpu.py)

</details>



## Purpose and Scope

This document describes dstack's GPU optimization mechanisms, including vendor detection, device allocation, hardware-specific driver configurations, and health monitoring. It covers how dstack configures GPU access for NVIDIA, AMD, Intel Gaudi, and Tenstorrent devices, manages GPU resources via locking mechanisms, and integrates with NVIDIA's DCGM for monitoring.

For general instance provisioning, see [Instance Lifecycle Management](2.5). For Docker integration details, see [Docker Integration](4.4).

---

## GPU Vendor Detection and Support

dstack's shim detects GPU vendors at startup and configures device access. The system normalizes vendor-specific names into a consistent format for the dstack server and catalog.

### GPU Name Normalization

dstack provides utility functions to convert raw SMI (System Management Interface) output into short, standardized names used for resource matching.

| Vendor | Source SMI | Logic | Example |
|--------|------------|-------|---------|
| **NVIDIA** | `nvidia-smi` | Strips "NVIDIA", "GeForce", "Tesla"; handles "Ada Generation" and "Ti" suffixes. | `NVIDIA GeForce RTX 4060 Ti` -> `RTX4060Ti` |
| **AMD** | `amd-smi` | Extracts market name from `asic.market_name` regex. | `MI300X-O` -> `MI300X` |
| **Intel** | `hl-smi` | Maps hardware IDs (HL-225, HL-325) to market names (Gaudi2, Gaudi3). | `HL-225` -> `Gaudi2` |
| **Tenstorrent** | `tt-smi` | Normalizes board types and identifies architecture (e.g., Blackhole). | `bh-scrappy` -> `p100a` |

Sources: [src/dstack/_internal/utils/gpu.py:4-60](), [runner/internal/shim/host/gpu.go:228-265]()

### Vendor Detection Flow

```mermaid
graph TB
    subgraph "Code Entity: runner/internal/shim/host/gpu.go"
        GetGpuInfo["GetGpuInfo(ctx)"]
        Nvidia["getNvidiaGpuInfo()"]
        Amd["getAmdGpuInfo()"]
        Intel["getIntelGpuInfo()"]
        TT["getTenstorrentGpuInfo()"]
    end

    subgraph "Hardware Tools"
        NV_SMI["nvidia-smi --query-gpu"]
        AMD_SMI["docker run amd-smi:latest"]
        HL_SMI["hl-smi -Q index"]
        TT_SMI["docker run tt-smi:latest"]
    end

    GetGpuInfo --> Nvidia
    GetGpuInfo --> Amd
    GetGpuInfo --> Intel
    GetGpuInfo --> TT

    Nvidia --> NV_SMI
    Amd --> AMD_SMI
    Intel --> HL_SMI
    TT --> TT_SMI
```

Sources: [runner/internal/shim/host/gpu.go:46-60](), [runner/internal/shim/host/gpu.go:62-110]()

---

## GPU Device Allocation and Locking

dstack implements a `GpuLock` mechanism in the shim to ensure tasks receive exclusive access to physical GPU devices and prevent over-allocation.

### GpuLock Implementation

The `GpuLock` struct tracks resource IDs which vary by vendor:
- **NVIDIA**: Uses the UUID (e.g., `GPU-2b7966...`).
- **AMD**: Uses the render node path (e.g., `/dev/dri/renderD128`).
- **Intel/Tenstorrent**: Uses the device index.

```mermaid
graph LR
    subgraph "Entity: GpuLock (runner/internal/shim/resources.go)"
        LockMap["lock: map[string]bool"]
        Mu["mu: sync.Mutex"]
        Acquire["Acquire(count)"]
        Release["Release(ids)"]
    end

    Acquire -->|Check Availability| LockMap
    LockMap -->|Update State| Release
```

The `Acquire` function supports a count of `-1`, which signifies "all available GPUs" on the host.

Sources: [runner/internal/shim/resources.go:24-59](), [runner/internal/shim/resources.go:66-94]()

### Host Information Persistence

After detecting resources and initializing locks, the shim writes a `host_info.json` file. This file caches the `gpu_vendor`, `gpu_name`, `gpu_memory` (in MiB), and `gpu_count` for the server to consume.

Sources: [runner/internal/shim/host_info.go:13-51]()

---

## Hardware-Specific Driver Configuration

dstack uses Packer to build VM images with pre-installed drivers. Different instance types (especially on Azure) require specific driver variants.

### Azure VM Image Variants

Azure instances are categorized into three variants based on the GPU type:

| Variant | Description | Target Instance Examples |
|---------|-------------|--------------------------|
| `GRID` | NVIDIA GRID drivers for vGPU/Workstation | `NV6ads_A10_v5` |
| `CUDA` | Standard NVIDIA Data Center drivers | `NV4as_v4` (Tesla T4) |
| `STANDARD` | No GPU drivers | `DS1_v2` |

Sources: [src/tests/_internal/core/backends/azure/test_compute.py:8-49]()

### Provisioning Scripts

- **NVIDIA CUDA**: Installs `nvidia-driver`, `nvidia-fabricmanager`, and `datacenter-gpu-manager` (DCGM). It enables the fabric manager service by default to support multi-GPU NVLink configurations. [scripts/packer/provisioners/cuda.sh:18-25]()
- **NVIDIA GRID (Azure)**: Downloads the specific GRID driver from Microsoft's mirrors and configures `/etc/nvidia/gridd.conf` to disable UI and SP features. [scripts/packer/provisioners/install-nvidia-grid-driver-for-azure.sh:10-23]()
- **Kernel Management**: On Azure, dstack may downgrade or pin the kernel (e.g., to `6.8.0-*-azure`) to ensure compatibility with specific NVIDIA driver versions. [scripts/packer/provisioners/downgrade-azure-kernel.sh:11-28]()

---

## DCGM and Health Monitoring

For NVIDIA hardware, dstack integrates with the Data Center GPU Manager (DCGM) for health checks and telemetry.

### DCGM Components

1. **DCGM Exporter**: A background process providing Prometheus-compatible metrics on port `10997`.
2. **Health Checks**: The shim calls DCGM APIs to detect incidents like thermal throttling or memory errors.
3. **Fabric Manager**: Required for NVSwitch systems (like H100/A100 clusters) to coordinate GPU communication.

Sources: [scripts/packer/provisioners/cuda.sh:22-25](), [runner/internal/shim/host/gpu.go:21-24]()

### Multi-GPU Networking (EFA)

For distributed training, dstack configures Elastic Fabric Adapter (EFA) on AWS. This involves:
1. Detecting EFA support via instance metadata.
2. Attaching EFA-enabled network interfaces.
3. Setting environment variables (e.g., `FI_PROVIDER=efa`) inside the task container.

---

## Summary of GPU Data Flow

```mermaid
sequenceDiagram
    participant OS as Linux Kernel/SMI
    participant Shim as dstack-shim
    participant Lock as GpuLock
    participant Disk as host_info.json

    Shim->>OS: Exec nvidia-smi / amd-smi
    OS-->>Shim: Raw GPU Strings & VRAM
    Shim->>Shim: Normalize via dstack._internal.utils.gpu
    Shim->>Lock: NewGpuLock(GpuInfo)
    Shim->>Disk: Write JSON (Vendor, Name, Count)
    Note over Shim, Disk: Ready for Task Submission
```

Sources: [runner/internal/shim/host/gpu.go:46-60](), [runner/internal/shim/resources.go:32-59](), [runner/internal/shim/host_info.go:24-51]()

---

# Page: Proxy Architecture

# Proxy Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dstack/_internal/proxy/gateway/app.py](src/dstack/_internal/proxy/gateway/app.py)
- [src/dstack/_internal/proxy/gateway/deps.py](src/dstack/_internal/proxy/gateway/deps.py)
- [src/dstack/_internal/proxy/gateway/resources/nginx/service.jinja2](src/dstack/_internal/proxy/gateway/resources/nginx/service.jinja2)
- [src/dstack/_internal/proxy/gateway/routers/registry.py](src/dstack/_internal/proxy/gateway/routers/registry.py)
- [src/dstack/_internal/proxy/gateway/schemas/registry.py](src/dstack/_internal/proxy/gateway/schemas/registry.py)
- [src/dstack/_internal/proxy/gateway/services/nginx.py](src/dstack/_internal/proxy/gateway/services/nginx.py)
- [src/dstack/_internal/proxy/gateway/services/registry.py](src/dstack/_internal/proxy/gateway/services/registry.py)
- [src/dstack/_internal/proxy/lib/deps.py](src/dstack/_internal/proxy/lib/deps.py)
- [src/dstack/_internal/proxy/lib/models.py](src/dstack/_internal/proxy/lib/models.py)
- [src/dstack/_internal/proxy/lib/routers/model_proxy.py](src/dstack/_internal/proxy/lib/routers/model_proxy.py)
- [src/dstack/_internal/proxy/lib/services/service_connection.py](src/dstack/_internal/proxy/lib/services/service_connection.py)
- [src/dstack/_internal/proxy/lib/testing/common.py](src/dstack/_internal/proxy/lib/testing/common.py)
- [src/dstack/_internal/server/services/gateways/client.py](src/dstack/_internal/server/services/gateways/client.py)
- [src/dstack/_internal/server/services/gateways/connection.py](src/dstack/_internal/server/services/gateways/connection.py)
- [src/dstack/_internal/server/services/gateways/pool.py](src/dstack/_internal/server/services/gateways/pool.py)
- [src/dstack/_internal/server/services/proxy/deps.py](src/dstack/_internal/server/services/proxy/deps.py)
- [src/dstack/_internal/server/services/proxy/repo.py](src/dstack/_internal/server/services/proxy/repo.py)
- [src/dstack/_internal/server/services/proxy/routers/service_proxy.py](src/dstack/_internal/server/services/proxy/routers/service_proxy.py)
- [src/dstack/_internal/server/services/services/__init__.py](src/dstack/_internal/server/services/services/__init__.py)
- [src/dstack/_internal/server/services/ssh.py](src/dstack/_internal/server/services/ssh.py)
- [src/dstack/_internal/utils/path.py](src/dstack/_internal/utils/path.py)
- [src/tests/_internal/proxy/gateway/conftest.py](src/tests/_internal/proxy/gateway/conftest.py)
- [src/tests/_internal/proxy/gateway/routers/test_registry.py](src/tests/_internal/proxy/gateway/routers/test_registry.py)
- [src/tests/_internal/proxy/gateway/test_app.py](src/tests/_internal/proxy/gateway/test_app.py)
- [src/tests/_internal/proxy/lib/routers/test_model_proxy.py](src/tests/_internal/proxy/lib/routers/test_model_proxy.py)
- [src/tests/_internal/server/services/proxy/routers/test_service_proxy.py](src/tests/_internal/server/services/proxy/routers/test_service_proxy.py)
- [src/tests/_internal/utils/test_path.py](src/tests/_internal/utils/test_path.py)

</details>



The `dstack` proxy architecture facilitates secure, authenticated access to AI services and models. It operates in two primary modes: **In-Server Proxy** (for development and direct server access) and **Gateway Proxy** (for production-grade load balancing, HTTPS termination, and custom domains).

## Proxy Modes

### In-Server Proxy
The in-server proxy is integrated directly into the `dstack-server` FastAPI application. It is primarily used when a service is started without a dedicated gateway.

*   **Traffic Flow**: Client → `dstack-server` (Port 8000) → `ServiceConnection` (SSH Tunnel) → Runner/Service.
*   **Routing**: Handled by the `service_proxy` router [src/dstack/_internal/server/services/proxy/routers/service_proxy.py:19-19]().
*   **Repository**: Uses `ServerProxyRepo` to fetch service metadata directly from the server's SQLAlchemy database [src/dstack/_internal/server/services/proxy/repo.py:38-42]().

### Gateway Proxy
A standalone component deployed on a separate instance that manages Nginx for high-performance traffic routing.

*   **Traffic Flow**: Client → Nginx (80/443) → `ServiceConnection` (SSH Tunnel) → Runner/Service.
*   **Management**: The server communicates with the gateway via a `GatewayClient` over a Unix Domain Socket (UDS) forwarded through an SSH tunnel [src/dstack/_internal/server/services/gateways/connection.py:52-70]().
*   **HTTPS**: Automatically manages SSL certificates using Certbot/ACME [src/dstack/_internal/proxy/gateway/services/nginx.py:111-112]().

## System Components and Data Flow

The following diagram illustrates the relationship between the server, gateways, and the underlying connection logic.

### Proxy Logic and Code Entities
```mermaid
graph TD
    subgraph "Server Space (dstack-server)"
        SRV_APP["FastAPI App"]
        SRV_REPO["ServerProxyRepo"]
        SRV_POOL["ServiceConnectionPool"]
        GTW_CONN["GatewayConnection"]
        GTW_CLIENT["GatewayClient"]
    end

    subgraph "Gateway Space (dstack-gateway)"
        GTW_APP["Gateway App"]
        GTW_REPO["GatewayProxyRepo"]
        NGINX["Nginx Service"]
        REG_SVC["registry.py"]
    end

    subgraph "Execution Space (Runner)"
        REPLICA["Service Replica"]
    end

    SRV_APP -- "queries" --> SRV_REPO
    SRV_APP -- "manages" --> SRV_POOL
    GTW_CONN -- "holds" --> GTW_CLIENT
    GTW_CLIENT -- "UDS over SSH" --> GTW_APP
    GTW_APP -- "calls" --> REG_SVC
    REG_SVC -- "updates" --> GTW_REPO
    REG_SVC -- "configures" --> NGINX
    SRV_POOL -- "SSHTunnel" --> REPLICA
    NGINX -- "Unix Socket" --> SRV_POOL
```
**Sources:** [src/dstack/_internal/server/services/proxy/repo.py:38-45](), [src/dstack/_internal/server/services/gateways/connection.py:29-71](), [src/dstack/_internal/proxy/gateway/services/registry.py:37-52](), [src/dstack/_internal/proxy/lib/services/service_connection.py:100-121]()

## Service Connection Management

The `ServiceConnectionPool` is the core mechanism for maintaining persistent tunnels to remote replicas.

1.  **Tunneling**: Each `ServiceConnection` creates an `SSHTunnel` [src/dstack/_internal/proxy/lib/services/service_connection.py:60-72]().
2.  **Socket Mapping**: Remote application ports are forwarded to local Unix sockets [src/dstack/_internal/proxy/lib/services/service_connection.py:65-69]().
3.  **Client Abstraction**: A `ServiceClient` (extending `httpx.AsyncClient`) wraps the Unix socket to provide a standard HTTP interface [src/dstack/_internal/proxy/lib/services/service_connection.py:73-79]().

### Connection Pool Implementation
| Class | Responsibility |
| :--- | :--- |
| `ServiceConnection` | Manages the lifecycle of a single SSH tunnel and HTTP client for one replica [src/dstack/_internal/proxy/lib/services/service_connection.py:38-40](). |
| `ServiceConnectionPool` | A registry of active connections, preventing redundant tunnel creation [src/dstack/_internal/proxy/lib/services/service_connection.py:100-103](). |
| `GatewayConnection` | Specifically manages the management tunnel between the Server and a Gateway instance [src/dstack/_internal/server/services/gateways/connection.py:29-38](). |

**Sources:** [src/dstack/_internal/proxy/lib/services/service_connection.py:1-163](), [src/dstack/_internal/server/services/gateways/connection.py:29-71]()

## OpenAI API Emulation

`dstack` provides an OpenAI-compatible interface for model serving. This is implemented via the `model_proxy` router.

*   **Model Discovery**: The proxy queries the repository (either `ServerProxyRepo` or `GatewayProxyRepo`) to list available models associated with running services [src/dstack/_internal/server/services/proxy/repo.py:143-170]().
*   **Request Translation**: Incoming OpenAI-format requests are routed to the appropriate service based on the `model` field [src/dstack/_internal/proxy/lib/routers/model_proxy.py:14-14]().
*   **CORS**: Gateways automatically enable CORS for OpenAI-compatible endpoints to support browser-based chat UIs [src/dstack/_internal/proxy/gateway/services/registry.py:53-66]().

## Gateway Registration Flow

When a service is registered on a gateway, the following sequence occurs:

1.  **Server-to-Gateway Request**: `dstack-server` calls `GatewayClient.register_service` [src/dstack/_internal/server/services/gateways/client.py:37-51]().
2.  **Registry Update**: The gateway's `register_service` function updates its local `GatewayProxyRepo` [src/dstack/_internal/proxy/gateway/services/registry.py:37-91]().
3.  **Nginx Configuration**: The `Nginx` class renders a Jinja2 template (`service.jinja2`) and reloads the Nginx service [src/dstack/_internal/proxy/gateway/services/nginx.py:107-112]().
4.  **Auth Validation**: Nginx is configured with `auth_request /_dstack_auth`, which points back to the gateway app to validate `dstack` tokens against the server [src/dstack/_internal/proxy/gateway/resources/nginx/service.jinja2:102-114]().

### Gateway Nginx Configuration Mapping
```mermaid
graph LR
    subgraph "Nginx Config (service.jinja2)"
        UPSTREAM["upstream {{ domain }}.upstream"]
        SERVER_BLOCK["server { server_name {{ domain }}; }"]
        AUTH_LOC["location = /_dstack_auth"]
    end

    subgraph "Code Entities"
        SVC_MODEL["models.Service"]
        REP_MODEL["models.Replica"]
        NGINX_CLASS["Nginx.register()"]
    end

    SVC_MODEL -- "domain" --> SERVER_BLOCK
    REP_MODEL -- "socket path" --> UPSTREAM
    NGINX_CLASS -- "renders" --> UPSTREAM
    NGINX_CLASS -- "renders" --> SERVER_BLOCK
```
**Sources:** [src/dstack/_internal/proxy/gateway/resources/nginx/service.jinja2:6-14](), [src/dstack/_internal/proxy/gateway/services/nginx.py:107-182](), [src/dstack/_internal/proxy/lib/models.py:54-66]()

## Security and Authentication

*   **Auth Provider**: The `BaseProxyAuthProvider` interface defines how tokens are validated [src/dstack/_internal/proxy/lib/auth.py]().
*   **Token Verification**: In gateway mode, Nginx intercepts requests and calls the `/api/auth/{project_name}` endpoint on the gateway app [src/dstack/_internal/proxy/gateway/resources/nginx/service.jinja2:108-108](). The gateway app then verifies the token with the central `dstack-server`.
*   **SSH Isolation**: All traffic between the proxy and replicas is encrypted via SSH tunnels using project-specific private keys [src/dstack/_internal/proxy/lib/services/service_connection.py:64-64]().

**Sources:** [src/dstack/_internal/proxy/gateway/resources/nginx/service.jinja2:102-114](), [src/dstack/_internal/proxy/lib/services/service_connection.py:38-72]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mkdocs.yml](mkdocs.yml)
- [mkdocs/docs/concepts/gateways.md](mkdocs/docs/concepts/gateways.md)
- [runner/cmd/runner/main.go](runner/cmd/runner/main.go)
- [runner/cmd/shim/main.go](runner/cmd/shim/main.go)
- [runner/go.mod](runner/go.mod)
- [runner/go.sum](runner/go.sum)
- [runner/internal/runner/api/http.go](runner/internal/runner/api/http.go)
- [runner/internal/runner/api/server.go](runner/internal/runner/api/server.go)
- [runner/internal/shim/docker.go](runner/internal/shim/docker.go)
- [runner/internal/shim/docker_test.go](runner/internal/shim/docker_test.go)
- [runner/internal/shim/models.go](runner/internal/shim/models.go)
- [src/dstack/_internal/cli/commands/run.py](src/dstack/_internal/cli/commands/run.py)
- [src/dstack/_internal/cli/services/configurators/run.py](src/dstack/_internal/cli/services/configurators/run.py)
- [src/dstack/_internal/cli/utils/gateway.py](src/dstack/_internal/cli/utils/gateway.py)
- [src/dstack/_internal/cli/utils/run.py](src/dstack/_internal/cli/utils/run.py)
- [src/dstack/_internal/core/backends/aws/compute.py](src/dstack/_internal/core/backends/aws/compute.py)
- [src/dstack/_internal/core/backends/azure/compute.py](src/dstack/_internal/core/backends/azure/compute.py)
- [src/dstack/_internal/core/backends/base/compute.py](src/dstack/_internal/core/backends/base/compute.py)
- [src/dstack/_internal/core/backends/base/offers.py](src/dstack/_internal/core/backends/base/offers.py)
- [src/dstack/_internal/core/backends/gcp/compute.py](src/dstack/_internal/core/backends/gcp/compute.py)
- [src/dstack/_internal/core/backends/gcp/resources.py](src/dstack/_internal/core/backends/gcp/resources.py)
- [src/dstack/_internal/core/backends/lambdalabs/compute.py](src/dstack/_internal/core/backends/lambdalabs/compute.py)
- [src/dstack/_internal/core/backends/nebius/compute.py](src/dstack/_internal/core/backends/nebius/compute.py)
- [src/dstack/_internal/core/backends/oci/compute.py](src/dstack/_internal/core/backends/oci/compute.py)
- [src/dstack/_internal/core/compatibility/runs.py](src/dstack/_internal/core/compatibility/runs.py)
- [src/dstack/_internal/core/models/configurations.py](src/dstack/_internal/core/models/configurations.py)
- [src/dstack/_internal/core/models/fleets.py](src/dstack/_internal/core/models/fleets.py)
- [src/dstack/_internal/core/models/gateways.py](src/dstack/_internal/core/models/gateways.py)
- [src/dstack/_internal/core/models/instances.py](src/dstack/_internal/core/models/instances.py)
- [src/dstack/_internal/core/models/profiles.py](src/dstack/_internal/core/models/profiles.py)
- [src/dstack/_internal/core/models/resources.py](src/dstack/_internal/core/models/resources.py)
- [src/dstack/_internal/core/models/runs.py](src/dstack/_internal/core/models/runs.py)
- [src/dstack/_internal/server/compatibility/gateways.py](src/dstack/_internal/server/compatibility/gateways.py)
- [src/dstack/_internal/server/models.py](src/dstack/_internal/server/models.py)
- [src/dstack/_internal/server/schemas/runner.py](src/dstack/_internal/server/schemas/runner.py)
- [src/dstack/_internal/server/services/fleets.py](src/dstack/_internal/server/services/fleets.py)
- [src/dstack/_internal/server/services/gateways/__init__.py](src/dstack/_internal/server/services/gateways/__init__.py)
- [src/dstack/_internal/server/services/instances.py](src/dstack/_internal/server/services/instances.py)
- [src/dstack/_internal/server/services/jobs/__init__.py](src/dstack/_internal/server/services/jobs/__init__.py)
- [src/dstack/_internal/server/services/jobs/configurators/base.py](src/dstack/_internal/server/services/jobs/configurators/base.py)
- [src/dstack/_internal/server/services/jobs/configurators/dev.py](src/dstack/_internal/server/services/jobs/configurators/dev.py)
- [src/dstack/_internal/server/services/jobs/configurators/service.py](src/dstack/_internal/server/services/jobs/configurators/service.py)
- [src/dstack/_internal/server/services/jobs/configurators/task.py](src/dstack/_internal/server/services/jobs/configurators/task.py)
- [src/dstack/_internal/server/services/runner/client.py](src/dstack/_internal/server/services/runner/client.py)
- [src/dstack/_internal/server/testing/common.py](src/dstack/_internal/server/testing/common.py)
- [src/dstack/api/_public/runs.py](src/dstack/api/_public/runs.py)
- [src/tests/_internal/cli/services/configurators/test_run.py](src/tests/_internal/cli/services/configurators/test_run.py)
- [src/tests/_internal/core/models/test_configurations.py](src/tests/_internal/core/models/test_configurations.py)
- [src/tests/_internal/core/models/test_resources.py](src/tests/_internal/core/models/test_resources.py)
- [src/tests/_internal/server/compatibility/test_gateways.py](src/tests/_internal/server/compatibility/test_gateways.py)
- [src/tests/_internal/server/routers/test_fleets.py](src/tests/_internal/server/routers/test_fleets.py)
- [src/tests/_internal/server/routers/test_gateways.py](src/tests/_internal/server/routers/test_gateways.py)
- [src/tests/_internal/server/routers/test_runs.py](src/tests/_internal/server/routers/test_runs.py)
- [src/tests/_internal/server/services/jobs/configurators/test_service.py](src/tests/_internal/server/services/jobs/configurators/test_service.py)
- [src/tests/_internal/server/services/jobs/configurators/test_task.py](src/tests/_internal/server/services/jobs/configurators/test_task.py)
- [src/tests/_internal/server/services/test_instances.py](src/tests/_internal/server/services/test_instances.py)

</details>



This glossary defines codebase-specific terms, jargon, and abbreviations used throughout the `dstack` project. It serves as a technical reference for onboarding engineers to bridge the gap between high-level concepts and their implementation in the code.

## Core Concepts

### Run
A **Run** is the top-level unit of workload orchestration. It represents a user's request to execute a configuration (Task, Service, or Dev Environment). A single Run can consist of multiple Jobs (e.g., multi-node training).
*   **Code Entity:** `RunSpec` [src/dstack/_internal/core/models/runs.py:44](), `RunModel` [src/dstack/_internal/server/models.py:126]()
*   **State Machine:** Managed by `RunStatus` [src/dstack/_internal/core/models/runs.py:45]() (SUBMITTED, RUNNING, DONE, FAILED, etc.).

### Job
A **Job** is a single unit of execution within a Run that maps to a specific compute resource (e.g., a single VM or a Pod).
*   **Code Entity:** `JobSpec` [src/dstack/_internal/core/models/runs.py:40](), `JobModel` [src/dstack/_internal/server/models.py:119]()
*   **Provisioning:** `JobProvisioningData` contains the metadata required to connect to the allocated resource, such as `instance_id` and `ip_address` [src/dstack/_internal/core/models/runs.py:83]().

### Fleet
A **Fleet** is a pool of compute resources (instances) managed as a single entity. Fleets can be cloud-based (automatically provisioned) or SSH-based (on-prem servers added manually).
*   **Code Entity:** `FleetSpec` [src/dstack/_internal/core/models/fleets.py:41](), `FleetModel` [src/dstack/_internal/server/models.py:112]()
*   **Logic:** Fleets handle the reconciliation of desired instance counts versus actual running instances.

### Gateway
A **Gateway** acts as a load balancer and HTTPS terminator for Services. It routes external traffic to the appropriate Run instances.
*   **Code Entity:** `GatewayConfiguration` [src/dstack/_internal/core/models/gateways.py:50](), `GatewayModel` [src/dstack/_internal/server/models.py:114]()

---
**Sources:** [src/dstack/_internal/core/models/runs.py:40-90](), [src/dstack/_internal/server/models.py:112-126](), [src/dstack/_internal/core/models/fleets.py:41-46](), [src/dstack/_internal/core/models/gateways.py:50-55]()

## Execution Layer Jargon

### Runner
The **Runner** is a Go-based binary (`dstack-runner`) that executes inside the provisioned instance. It is responsible for cloning repositories, setting up environment variables, and managing the lifecycle of the actual user command.
*   **Code Entity:** `runner/cmd/runner/main.go`(), `RunExecutor` (internal logic).
*   **Communication:** Listens on `DSTACK_RUNNER_HTTP_PORT` (default 3000) [src/dstack/_internal/core/backends/base/compute.py:25]().

### Shim
The **Shim** is a Go-based binary (`dstack-shim`) that manages Docker containers on the instance. It abstracts the container runtime, handles GPU device mapping, and provides an API for the Runner to start/stop tasks.
*   **Code Entity:** `DockerRunner` [runner/internal/shim/docker.go:150](), `runner/cmd/shim/main.go`().
*   **Key Function:** `restoreStateFromContainers` [runner/internal/shim/docker.go:212]() allows the shim to recover its internal state (task tracking) if the process restarts.

### Task (Shim Context)
In the context of the Shim, a **Task** usually refers to a specific Docker container managed by the `DockerRunner`.
*   **Code Entity:** `LabelKeyIsTask` [runner/internal/shim/docker.go:46](), `TaskStorage` [runner/internal/shim/docker.go:159]().

### GPU Lock
A mechanism within the Shim to ensure that GPU devices are not over-subscribed when multiple containers (tasks) are launched on the same instance.
*   **Code Entity:** `GpuLock` [runner/internal/shim/docker.go:187]().

---
**Sources:** [runner/internal/shim/docker.go:40-230](), [src/dstack/_internal/core/backends/base/compute.py:25-57]()

## Architecture Mapping Diagrams

### From Configuration to Provisioning
The following diagram bridges the "Natural Language Space" (YAML/CLI) to the "Code Entity Space" (Models/Services).

```mermaid
graph TD
    subgraph "Natural Language Space"
        YAML["dstack.yml (Task/Service)"]
        CLI["dstack apply"]
    end

    subgraph "Code Entity Space (Python Server)"
        Parser["parse_run_configuration()"]
        Configurator["BaseRunConfigurator"]
        Plan["RunPlan"]
        RunSpec["RunSpec"]
        JobSpec["JobSpec"]
    end

    subgraph "Backend Space"
        Compute["AWSCompute / GCPCompute"]
        ProvData["JobProvisioningData"]
    end

    YAML --> Parser
    CLI --> Configurator
    Parser --> Configurator
    Configurator --> Plan
    Plan --> RunSpec
    RunSpec --> JobSpec
    JobSpec --> Compute
    Compute --> ProvData
```
**Sources:** [src/dstack/_internal/cli/services/configurators/run.py:87-150](), [src/dstack/_internal/core/models/runs.py:40-88](), [src/dstack/_internal/core/backends/base/compute.py:140-156]()

### Instance Lifecycle: Server to Runner
This diagram shows how system components interact using specific code identifiers.

```mermaid
graph LR
    subgraph "dstack Server"
        Orchestrator["JobProcessor"]
        DB[("SQLAlchemy: RunModel/JobModel")]
    end

    subgraph "Cloud VM"
        Shim["dstack-shim (DockerRunner)"]
        Runner["dstack-runner (RunExecutor)"]
        Docker["Docker Engine"]
    end

    Orchestrator -- "HTTP / API" --> Runner
    Runner -- "ShimClient" --> Shim
    Shim -- "Docker API" --> Docker
    Orchestrator -- "Update Status" --> DB
    Runner -- "Heartbeat" --> Orchestrator
```
**Sources:** [runner/internal/shim/docker.go:150-200](), [src/dstack/_internal/server/models.py:119-126](), [src/dstack/_internal/core/backends/base/compute.py:55-58]()

## Technical Terms & Abbreviations

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Backend** | Abstraction layer for cloud providers (AWS, GCP, etc.) or K8s. | `Compute` [src/dstack/_internal/core/backends/base/compute.py:105]() |
| **Offer** | A specific hardware configuration (CPU, RAM, GPU) and its price. | `InstanceOffer` [src/dstack/_internal/core/models/instances.py:37]() |
| **Catalog** | The global database of GPU instances provided by `gpuhunt`. | `get_catalog_offers` [src/dstack/_internal/core/backends/base/offers.py:45]() |
| **PD Disaggregation** | Pattern where a Service router is separated from its replicas. | `ReplicaGroupRouterConfig` [src/dstack/_internal/core/models/configurations.py:33]() |
| **Placement Group** | Strategy for instance locality (e.g., `CLUSTER` for low latency). | `PlacementGroup` [src/dstack/_internal/core/models/placement.py:41]() |
| **Spot Policy** | Logic for handling preemptible/spot instances. | `SpotPolicy` [src/dstack/_internal/core/models/profiles.py:42]() |
| **User Data** | The cloud-init script used to bootstrap the `dstack-shim`. | `get_user_data` [src/dstack/_internal/core/backends/base/compute.py:40]() |

---
**Sources:** [src/dstack/_internal/core/backends/base/compute.py:105-130](), [src/dstack/_internal/core/models/configurations.py:33-70](), [src/dstack/_internal/core/models/runs.py:40-85]()