<!-- source: DeepWiki mcp.deepwiki.com · repo dstackai/dstack · page 7 Data Models · fetched 2026-11-16 -->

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

