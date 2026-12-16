<!-- source: DeepWiki mcp.deepwiki.com · repo daytonaio/daytona · page 5 Snapshot Management · fetched 2026-11-13 -->

# Snapshot Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/organization/services/organization.service.ts](apps/api/src/organization/services/organization.service.ts)
- [apps/api/src/sandbox/controllers/snapshot.controller.ts](apps/api/src/sandbox/controllers/snapshot.controller.ts)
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
- [libs/api-client-go/api_snapshots.go](libs/api-client-go/api_snapshots.go)
- [libs/api-client-python-async/daytona_api_client_async/api/snapshots_api.py](libs/api-client-python-async/daytona_api_client_async/api/snapshots_api.py)
- [libs/api-client-python/daytona_api_client/api/snapshots_api.py](libs/api-client-python/daytona_api_client/api/snapshots_api.py)
- [libs/api-client/src/api/snapshots-api.ts](libs/api-client/src/api/snapshots-api.ts)

</details>



## Purpose and Scope

Snapshot Management encompasses the creation, distribution, validation, and lifecycle management of Docker/OCI-compatible container images that serve as templates for sandbox creation. Snapshots capture a fully configured environment—including the base OS, installed packages, dependencies, and configuration—to ensure consistent and reproducible sandbox provisioning. In the Daytona architecture, snapshots are represented by the `Snapshot` entity [apps/api/src/sandbox/entities/snapshot.entity.ts:25-25](), which links a template to specific resource requirements like CPU, memory, and GPU [apps/api/src/sandbox/entities/snapshot.entity.ts:74-95]().

This document covers the high-level architecture of the snapshot system. For detailed implementation details, refer to the following child pages:
- [Creating and Publishing Snapshots](#5.1) — Methods for creating snapshots from registries or declarative builders.
- [Snapshot Distribution and Propagation](#5.2) — How snapshots reach runners across different regions.
- [Snapshot Lifecycle and Cleanup](#5.3) — State management and automatic resource reclamation.

**Sources:** [apps/api/src/sandbox/entities/snapshot.entity.ts:25-130](), [apps/api/src/sandbox/services/snapshot.service.ts:19-25]()

---

## Snapshot Architecture Overview

The snapshot system is orchestrated by the `SnapshotManager` and `SnapshotService`. The `SnapshotManager` handles background tasks such as scaling snapshots across runners and cleaning up inactive templates [apps/api/src/sandbox/managers/snapshot.manager.ts:69-75](). The `SnapshotService` provides the primary API for creating snapshots, whether by pulling from external registries or persisting an existing sandbox as a new template [apps/api/src/sandbox/services/snapshot.service.ts:71-93]().

### Component Relationships

```mermaid
graph TB
    subgraph "Interface Plane"
        SDK["Daytona SDK"]
        CLI["Daytona CLI"]
        Dash["Dashboard"]
    end
    
    subgraph "Control Plane (API Service)"
        SC["SnapshotController"]
        SS["SnapshotService"]
        SM["SnapshotManager"]
    end
    
    subgraph "Compute Plane"
        RA["RunnerAdapter"]
        Runners["Sandbox Runners"]
        DRS["DockerRegistryService"]
    end
    
    SDK & CLI & Dash --> SC
    SC --> SS
    SS --> SM
    SS --> DRS
    SM --> RA
    RA --> Runners
```

**Diagram: Snapshot System Architecture**

**Sources:** [apps/api/src/sandbox/controllers/snapshot.controller.ts:70-76](), [apps/api/src/sandbox/services/snapshot.service.ts:74-93](), [apps/api/src/sandbox/managers/snapshot.manager.ts:77-94]()

---

## Snapshot Lifecycle

A snapshot transitions through several states defined in `SnapshotState` [apps/api/src/sandbox/enums/snapshot-state.enum.ts:1-10](). The `SnapshotManager` monitors these states to ensure snapshots are available on the appropriate runners.

| State | Description |
| :--- | :--- |
| **PENDING** | Initial state when a snapshot is registered in the database [apps/api/src/sandbox/enums/snapshot-state.enum.ts:7-7](). |
| **PULLING** | The image is currently being pulled by runners from a registry [apps/api/src/sandbox/enums/snapshot-state.enum.ts:8-8](). |
| **ACTIVE** | The snapshot is fully propagated and ready for sandbox creation [apps/api/src/sandbox/enums/snapshot-state.enum.ts:9-9](). |
| **INACTIVE** | The snapshot has been deactivated (e.g., due to organization suspension) [apps/api/src/sandbox/enums/snapshot-state.enum.ts:10-10](). |
| **ERROR** | A failure occurred during pulling or validation [apps/api/src/sandbox/enums/snapshot-state.enum.ts:11-11](). |

For a detailed breakdown of state transitions and cleanup policies, see [Snapshot Lifecycle and Cleanup](#5.3).

**Sources:** [apps/api/src/sandbox/enums/snapshot-state.enum.ts:1-12](), [apps/api/src/sandbox/managers/snapshot.manager.ts:121-126]()

---

## Snapshot Creation and Publishing

Snapshots are created via the `SnapshotController` [apps/api/src/sandbox/controllers/snapshot.controller.ts:62-70](). Daytona supports two primary creation paths:
1.  **Pull from Registry**: Using `createFromPull` to import an existing OCI image [apps/api/src/sandbox/services/snapshot.service.ts:133-133]().
2.  **Persist from Sandbox**: Converting a running or stopped sandbox into a reusable snapshot template [apps/api/src/sandbox/utils/persist-snapshot-from-sandbox.util.ts:61-64]().

### Code-to-System Mapping

```mermaid
graph LR
    subgraph "Natural Language Space"
        Req["'Create Snapshot from Image'"]
    end

    subgraph "Code Entity Space"
        DTO["CreateSnapshotDto"]
        Controller["SnapshotController.createSnapshot"]
        Service["SnapshotService.createFromPull"]
        Entity["Snapshot Entity"]
    end

    Req --> DTO
    DTO --> Controller
    Controller --> Service
    Service --> Entity
```

**Diagram: Snapshot Creation Flow (User to API)**

For implementation examples in Python, TypeScript, and Go, see [Creating and Publishing Snapshots](#5.1).

**Sources:** [apps/api/src/sandbox/controllers/snapshot.controller.ts:113-135](), [apps/api/src/sandbox/services/snapshot.service.ts:130-134]()

---

## Distribution and Propagation

Snapshots must be propagated to runners before they can be used to start sandboxes. The `SnapshotManager` uses a propagation algorithm to ensure that an `ACTIVE` snapshot is present on a sufficient number of runners within a region [apps/api/src/sandbox/managers/snapshot.manager.ts:136-144](). 

The `SnapshotRunner` entity tracks the state of a specific snapshot on a specific runner [apps/api/src/sandbox/entities/snapshot-runner.entity.ts:17-17](). If a runner is missing a required snapshot, the manager triggers a pull operation via the `RunnerAdapter` [apps/api/src/sandbox/managers/snapshot.manager.ts:33-33]().

For details on how images are propagated across regions and runners, see [Snapshot Distribution and Propagation](#5.2).

**Sources:** [apps/api/src/sandbox/managers/snapshot.manager.ts:108-155](), [apps/api/src/sandbox/entities/snapshot-runner.entity.ts:17-45]()

---

## Default Sandbox Image

Daytona provides a default sandbox image that is optimized for AI-driven development. This image is defined via the `daytonaio/sandbox` Dockerfile and includes:
- **Runtimes**: Pre-configured environments for Python, Node.js, and Go.
- **Tools**: Essential CLI utilities and the Daytona Toolbox for computer use and LSP integration.
- **Resource Defaults**: Default allocations of 2 CPU, 4GB RAM, and 10GB Disk [apps/api/src/sandbox/entities/sandbox.entity.ts:168-185]().

**Sources:** [apps/api/src/sandbox/entities/sandbox.entity.ts:168-185](), [apps/api/src/sandbox/services/sandbox.service.ts:119-122]()

---

