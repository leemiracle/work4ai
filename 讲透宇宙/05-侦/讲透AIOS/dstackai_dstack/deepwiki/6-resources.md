<!-- source: DeepWiki mcp.deepwiki.com · repo dstackai/dstack · page 6 Resources · fetched 2026-11-16 -->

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

