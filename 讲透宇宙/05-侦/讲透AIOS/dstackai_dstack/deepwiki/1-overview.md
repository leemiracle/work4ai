<!-- source: DeepWiki mcp.deepwiki.com · repo dstackai/dstack · page 1 Overview · fetched 2026-11-16 -->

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

