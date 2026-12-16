<!-- source: DeepWiki mcp.deepwiki.com · repo daytonaio/daytona · page 4 Sandbox Management · fetched 2026-11-13 -->

# Sandbox Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/organization/services/organization.service.ts](apps/api/src/organization/services/organization.service.ts)
- [apps/api/src/sandbox/entities/sandbox.entity.ts](apps/api/src/sandbox/entities/sandbox.entity.ts)
- [apps/api/src/sandbox/managers/backup.manager.ts](apps/api/src/sandbox/managers/backup.manager.ts)
- [apps/api/src/sandbox/managers/sandbox-actions/sandbox-archive.action.ts](apps/api/src/sandbox/managers/sandbox-actions/sandbox-archive.action.ts)
- [apps/api/src/sandbox/managers/sandbox-actions/sandbox-destroy.action.ts](apps/api/src/sandbox/managers/sandbox-actions/sandbox-destroy.action.ts)
- [apps/api/src/sandbox/managers/sandbox-actions/sandbox-start.action.ts](apps/api/src/sandbox/managers/sandbox-actions/sandbox-start.action.ts)
- [apps/api/src/sandbox/managers/sandbox-actions/sandbox-stop.action.ts](apps/api/src/sandbox/managers/sandbox-actions/sandbox-stop.action.ts)
- [apps/api/src/sandbox/managers/sandbox-actions/sandbox.action.ts](apps/api/src/sandbox/managers/sandbox-actions/sandbox.action.ts)
- [apps/api/src/sandbox/managers/sandbox.manager.ts](apps/api/src/sandbox/managers/sandbox.manager.ts)
- [apps/api/src/sandbox/managers/snapshot.manager.ts](apps/api/src/sandbox/managers/snapshot.manager.ts)
- [apps/api/src/sandbox/services/runner.service.ts](apps/api/src/sandbox/services/runner.service.ts)
- [apps/api/src/sandbox/services/sandbox.service.ts](apps/api/src/sandbox/services/sandbox.service.ts)
- [apps/api/src/sandbox/services/snapshot.service.ts](apps/api/src/sandbox/services/snapshot.service.ts)
- [apps/docs/src/assets/docs/sandbox-states.drawio.xml](apps/docs/src/assets/docs/sandbox-states.drawio.xml)
- [apps/docs/src/assets/docs/sandbox-states.svg](apps/docs/src/assets/docs/sandbox-states.svg)
- [apps/docs/src/components/SandboxDiagram.astro](apps/docs/src/components/SandboxDiagram.astro)
- [apps/docs/src/content/docs/en/sandboxes.mdx](apps/docs/src/content/docs/en/sandboxes.mdx)
- [apps/docs/src/content/docs/en/snapshots.mdx](apps/docs/src/content/docs/en/snapshots.mdx)
- [images/sandbox/Dockerfile](images/sandbox/Dockerfile)
- [images/sandbox/README.md](images/sandbox/README.md)

</details>



Sandbox management encompasses the creation, lifecycle orchestration, and operational control of isolated development environments (sandboxes) within the Daytona platform. This page provides an overview of the core sandbox management architecture, state reconciliation mechanisms, and management operations. For detailed information about specific aspects, refer to the child pages:

- For sandbox creation methods from snapshots and build contexts, see [Creating Sandboxes](#4.1)
- For state machine details and transitions, see [Sandbox Lifecycle and States](#4.2)
- For automated policies (auto-stop, archive, delete), see [Auto-Management Policies](#4.3)
- For backup mechanisms and restoration, see [Backup and Archive](#4.4)
- For persistent volumes and S3 storage, see [Volumes and Storage](#4.5)
- For egress limiting and network isolation, see [Network Configuration](#4.6)
- For CPU, memory, and GPU allocation, see [Resource Management and Resizing](#4.7)
- For warm pool mechanics and fast provisioning, see [Warm Pool and Fast Provisioning](#4.8)
- For declarative image definition via SDK, see [Declarative Image Builder](#4.9)

## Core Architecture

### Service Layer Components

The sandbox management system is organized into distinct layers for API handling, business logic, and background orchestration.

```mermaid
graph TB
    SandboxController["SandboxController<br/>(sandbox.controller.ts)"]
    SandboxService["SandboxService<br/>(sandbox.service.ts)"]
    SandboxManager["SandboxManager<br/>(sandbox.manager.ts)"]
    BackupManager["BackupManager<br/>(backup.manager.ts)"]
    SnapshotManager["SnapshotManager<br/>(snapshot.manager.ts)"]
    
    SandboxRepository["SandboxRepository<br/>(sandbox.repository.ts)"]
    RunnerService["RunnerService<br/>(runner.service.ts)"]
    VolumeService["VolumeService<br/>(volume.service.ts)"]
    SnapshotService["SnapshotService<br/>(snapshot.service.ts)"]
    
    Actions["Action Classes"]
    SandboxStartAction["SandboxStartAction"]
    SandboxStopAction["SandboxStopAction"]
    SandboxArchiveAction["SandboxArchiveAction"]
    SandboxDestroyAction["SandboxDestroyAction"]
    
    SandboxController --> SandboxService
    SandboxService --> SandboxRepository
    SandboxService --> RunnerService
    SandboxService --> VolumeService
    SandboxService --> SnapshotService
    
    SandboxManager --> Actions
    SandboxManager --> SandboxRepository
    SandboxManager --> BackupManager
    
    Actions --> SandboxStartAction
    Actions --> SandboxStopAction
    Actions --> SandboxArchiveAction
    Actions --> SandboxDestroyAction
```

**Sources:** [apps/api/src/sandbox/services/sandbox.service.ts:124-150](), [apps/api/src/sandbox/managers/sandbox.manager.ts:62-87](), [apps/api/src/sandbox/managers/snapshot.manager.ts:67-92]()

| Layer | Component | Responsibility |
|-------|-----------|----------------|
| **API Layer** | `SandboxController` | Handles HTTP requests, input DTO validation, and organization context. |
| **Service Layer** | `SandboxService` | Orchestrates high-level business logic, quota validation, and CRUD operations [apps/api/src/sandbox/services/sandbox.service.ts:124-160](). |
| **Orchestration Layer** | `SandboxManager` | Executes the reconciliation loop, enforcing `desiredState` and lifecycle policies via background crons [apps/api/src/sandbox/managers/sandbox.manager.ts:97-105](). |

## Sandbox Entity Model

The `Sandbox` entity is the primary record of truth for an environment's configuration and current status.

```mermaid
erDiagram
    Sandbox {
        uuid id PK
        uuid organizationId FK
        string name
        string region
        uuid runnerId FK
        enum state
        enum desiredState
        string snapshot
        int cpu
        int mem
        int disk
        jsonb volumes
        enum backupState
        int autoStopInterval
        int autoArchiveInterval
        int autoDeleteInterval
        boolean pending
        string authToken
    }
    
    BuildInfo {
        string snapshotRef PK
        text dockerfileContent
        timestamp lastUsedAt
    }
    
    Runner {
        uuid id PK
        string region
        string name
        enum state
        boolean draining
    }
    
    Sandbox ||--o| BuildInfo : "linked via buildInfo"
    Sandbox }o--|| Runner : "assigned to runnerId"
```

**Sources:** [apps/api/src/sandbox/entities/sandbox.entity.ts:58-242](), [apps/api/src/sandbox/services/runner.service.ts:101-132]()

Key fields include `state` (current actual status) and `desiredState` (target status), which the `SandboxManager` uses to determine necessary actions [apps/api/src/sandbox/entities/sandbox.entity.ts:93-105](). The `pending` flag prevents concurrent operations on the same sandbox [apps/api/src/sandbox/entities/sandbox.entity.ts:221-222]().

## Sandbox Creation and Snapshots

Sandboxes are provisioned using `Snapshots` as templates.

### Snapshot Management
The `SnapshotManager` handles the propagation of images to runners. It ensures that required images are available on runners within a region before a sandbox is started [apps/api/src/sandbox/managers/snapshot.manager.ts:158-180]().

### Provisioning Path
When a sandbox is created via `SandboxService.create`, the system:
1. Validates organization resource quotas [apps/api/src/sandbox/services/sandbox.service.ts:95-97]().
2. Selects an appropriate `Runner` based on availability and region [apps/api/src/sandbox/services/runner.service.ts:148-160]().
3. Sets the initial state to `PULLING_SNAPSHOT` or `PENDING_BUILD` [apps/api/src/sandbox/managers/sandbox-actions/sandbox-start.action.ts:64-74]().

## Sandbox State Machine

The lifecycle is driven by a reconciliation loop that moves the actual `state` toward the `desiredState`.

```mermaid
stateDiagram-v2
    direction LR
    [*] --> PENDING_BUILD: "Declarative Build"
    [*] --> PULLING_SNAPSHOT: "Image/Snapshot"
    
    PENDING_BUILD --> BUILDING_SNAPSHOT: "Runner assigned"
    BUILDING_SNAPSHOT --> UNKNOWN: "Build complete"
    
    PULLING_SNAPSHOT --> UNKNOWN: "Snapshot ready"
    UNKNOWN --> STARTING: "Runner creates container"
    STARTING --> STARTED: "Daemon healthy"
    
    STARTED --> STOPPING: "desiredState=STOPPED"
    STOPPED --> STARTING: "desiredState=STARTED"
    
    STOPPED --> ARCHIVING: "desiredState=ARCHIVED"
    ARCHIVED --> RESTORING: "desiredState=STARTED"
```

**Sources:** [apps/api/src/sandbox/managers/sandbox-actions/sandbox-start.action.ts:64-96](), [apps/docs/src/content/docs/en/sandboxes.mdx:9-20]()

## State Reconciliation System

The `SandboxManager` performs periodic maintenance and reconciliation:

- **Auto-Stop**: `autostopCheck()` monitors activity via `SandboxLastActivity` and transitions idle sandboxes to `STOPPED` [apps/api/src/sandbox/managers/sandbox.manager.ts:97-132]().
- **Instance Sync**: `syncInstanceState()` identifies sandboxes where `state != desiredState` and triggers the appropriate `SandboxAction` [apps/api/src/sandbox/managers/sandbox.manager.ts:156-157]().
- **Runner Draining**: If a runner is marked as `draining`, the manager assists in identifying and migrating sandboxes [apps/api/src/sandbox/managers/backup.manager.ts:77-85]().

### Action Pattern
Reconciliation logic is encapsulated in action classes (e.g., `SandboxStartAction`, `SandboxStopAction`). These classes communicate with the `Runner API` and perform container-level operations [apps/api/src/sandbox/managers/sandbox-actions/sandbox.action.ts:21-31]().

## Backup and Persistence

### Backup Manager
The `BackupManager` handles ad-hoc and scheduled backups of the sandbox filesystem. It uses the `RunnerAdapter` to commit container changes and push them to a `DockerRegistry` [apps/api/src/sandbox/managers/backup.manager.ts:120-150]().

### Archive Process
Archiving is a specialized backup where the sandbox is stopped, its full state is pushed to storage, and the container is removed from the runner. This optimizes costs by freeing up runner resources while preserving work [apps/api/src/sandbox/entities/sandbox.entity.ts:212-213]().

## Resource and Quota Management

`SandboxService` enforces strict resource allocations:
- **Defaults**: Sandboxes default to 1 vCPU, 1GB RAM, and 3GB Disk [apps/api/src/sandbox/services/sandbox.service.ts:119-122]().
- **Limits**: Maximum allocations (e.g., 4 vCPUs, 8GB RAM) are governed by organization-level policies [apps/docs/src/content/docs/en/sandboxes.mdx:11-12]().
- **Quota Checks**: The system prevents sandbox creation if the organization's aggregate region quota is exceeded [apps/api/src/organization/services/organization.service.ts:85-86]().

**Sources:** [apps/api/src/sandbox/services/sandbox.service.ts:119-122](), [apps/api/src/organization/services/organization.service.ts:85-89]()

---

