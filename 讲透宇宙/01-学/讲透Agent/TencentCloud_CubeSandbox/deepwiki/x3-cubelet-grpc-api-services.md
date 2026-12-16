<!-- source: DeepWiki mcp.deepwiki.com · repo TencentCloud/CubeSandbox · extra page Cubelet gRPC API & Services · fetched 2026-11-13 -->

# Cubelet gRPC API & Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/run-dev/SKILL.md](.claude/skills/run-dev/SKILL.md)
- [.github/workflows/unit-test-check.yml](.github/workflows/unit-test-check.yml)
- [CubeAPI/src/error/mod.rs](CubeAPI/src/error/mod.rs)
- [CubeMaster/Makefile](CubeMaster/Makefile)
- [CubeMaster/pkg/base/queueworker/queue_test.go](CubeMaster/pkg/base/queueworker/queue_test.go)
- [CubeMaster/pkg/base/recov/runtime_test.go](CubeMaster/pkg/base/recov/runtime_test.go)
- [CubeMaster/pkg/service/httpservice/cube/cubeboxutil.go](CubeMaster/pkg/service/httpservice/cube/cubeboxutil.go)
- [CubeMaster/pkg/service/httpservice/cube/sandbox_preview.go](CubeMaster/pkg/service/httpservice/cube/sandbox_preview.go)
- [CubeMaster/pkg/service/httpservice/cube/sandbox_preview_test.go](CubeMaster/pkg/service/httpservice/cube/sandbox_preview_test.go)
- [CubeMaster/pkg/service/httpservice/cube/snapshot_test.go](CubeMaster/pkg/service/httpservice/cube/snapshot_test.go)
- [CubeMaster/pkg/service/httpservice/cube/volume_test.go](CubeMaster/pkg/service/httpservice/cube/volume_test.go)
- [CubeMaster/pkg/service/sandbox/hostdir_mount.go](CubeMaster/pkg/service/sandbox/hostdir_mount.go)
- [CubeMaster/pkg/service/sandbox/hostdir_mount_test.go](CubeMaster/pkg/service/sandbox/hostdir_mount_test.go)
- [CubeMaster/pkg/service/sandbox/plugin_volume_annotation_test.go](CubeMaster/pkg/service/sandbox/plugin_volume_annotation_test.go)
- [CubeMaster/pkg/templatecenter/job_dto.go](CubeMaster/pkg/templatecenter/job_dto.go)
- [CubeMaster/pkg/templatecenter/job_dto_test.go](CubeMaster/pkg/templatecenter/job_dto_test.go)
- [CubeMaster/pkg/templatecenter/snapshot_ops.go](CubeMaster/pkg/templatecenter/snapshot_ops.go)
- [CubeMaster/pkg/templatecenter/snapshot_ops_test.go](CubeMaster/pkg/templatecenter/snapshot_ops_test.go)
- [CubeMaster/pkg/templatecenter/snapshot_reconciler.go](CubeMaster/pkg/templatecenter/snapshot_reconciler.go)
- [CubeMaster/pkg/templatecenter/snapshot_reconciler_test.go](CubeMaster/pkg/templatecenter/snapshot_reconciler_test.go)
- [Cubelet/Makefile](Cubelet/Makefile)
- [Cubelet/pkg/utils/resourcelock.go](Cubelet/pkg/utils/resourcelock.go)
- [Cubelet/pkg/utils/resourcelock_test.go](Cubelet/pkg/utils/resourcelock_test.go)
- [Cubelet/plugins/cube/images/plugin_test.go](Cubelet/plugins/cube/images/plugin_test.go)
- [Cubelet/plugins/snapshots/overlay/patchoverlay/overlay_test.go](Cubelet/plugins/snapshots/overlay/patchoverlay/overlay_test.go)
- [Cubelet/services/cubebox/delete_resume.go](Cubelet/services/cubebox/delete_resume.go)
- [Cubelet/services/cubebox/delete_resume_test.go](Cubelet/services/cubebox/delete_resume_test.go)
- [Cubelet/services/cubebox/events.go](Cubelet/services/cubebox/events.go)
- [Cubelet/services/cubebox/probe_test.go](Cubelet/services/cubebox/probe_test.go)
- [Cubelet/services/cubebox/release_paused_resources_test.go](Cubelet/services/cubebox/release_paused_resources_test.go)
- [Cubelet/services/cubebox/resume_reconcile_test.go](Cubelet/services/cubebox/resume_reconcile_test.go)
- [Cubelet/services/cubebox/rollback_test.go](Cubelet/services/cubebox/rollback_test.go)
- [Cubelet/services/cubebox/service.go](Cubelet/services/cubebox/service.go)
- [Cubelet/services/cubebox/service_test.go](Cubelet/services/cubebox/service_test.go)
- [Cubelet/services/cubebox/update.go](Cubelet/services/cubebox/update.go)
- [Cubelet/storage/local_test.go](Cubelet/storage/local_test.go)
- [Cubelet/storage/shell.go](Cubelet/storage/shell.go)
- [Cubelet/storage/shell_test.go](Cubelet/storage/shell_test.go)
- [pkgs/proto/services/images/v1/images_utils.go](pkgs/proto/services/images/v1/images_utils.go)
- [tests/unittest/run.sh](tests/unittest/run.sh)

</details>



The Cubelet gRPC API serves as the primary node-local control plane interface for sandbox lifecycle management, image handling, and network configuration. It is the fundamental channel through which CubeMaster, CLI tools (`cubecli`), and other management components orchestrate sandbox MicroVMs efficiently on each cluster node.

This page provides a comprehensive technical overview of the gRPC services exposed by Cubelet, detailing the **CubeBox** sandbox management service, **Images**, **Node Binary Interface (NBI)**, **Volume Plugin**, and **Garbage Collection (GC)** services. It also references the central protobuf message schema documented in `cubelet-api.md`, providing schema details and gRPC method contracts.

---

## Service Architecture & Key Interfaces

Cubelet comprises multiple discrete gRPC services, each designed for specific operational domains like sandbox lifecycle, image management, node-level maintenance, and volume plugin integrations. These services are implemented in Go, leveraging protobuf-generated interfaces.

| Service Name         | Description                                              | Protobuf Package                      | Main Proto File & Lines                                        |
|----------------------|----------------------------------------------------------|-------------------------------------|----------------------------------------------------------------|
| **CubeboxMgr**        | Sandbox lifecycle operations (CreateSandbox, DestroySandbox, ExecSandbox, CommitSandbox, AppSnapshot) | `cubelet.services.cubebox.v1`       | [Cubelet/api/services/cubebox/v1/cubebox.proto:16-51]()             |
| **Images**            | Image management (pull, list, destroy, volume utilities) | `cubelet.services.images.v1`         | [Cubelet/api/services/images/v1/images.proto:14-36]()               |
| **CubeLet (NBI)**     | Node Binary Interface: Host init and administrative tasks | `cubelet.services.nbi.v1`            | [Cubelet/api/services/nbi/v1/cubelet_api.proto:14-22]()             |
| **VolumePlugin**      | RPC storage plugin interface for attach/detach calls     | `cubelet.services.volumeplugin.v1`  | [Cubelet/api/services/volumeplugin/v1/volumeplugin_grpc.pb.go:33-43]() |

### gRPC Service Registration & Implementation Mapping

Cubelet’s main gRPC server registers each service using generated registration functions linking the protocol definition to the concrete Go server implementations.

```mermaid
graph TD
    subgraph "gRPC Service Interfaces"
        CubeboxMgr["CubeboxMgrServer"]
        ImagesSvc["ImagesServer"]
        NBISvc["CubeLetServer (NBI)"]
        VolPlugin["VolumePluginServiceServer"]
    end

    subgraph "Register Functions"
        RegCubebox["RegisterCubeboxMgrServer()"]
        RegImages["RegisterImagesServer()"]
        RegNBI["RegisterCubeLetServer()"]
        RegVolPlugin["RegisterVolumePluginServiceServer()"]
    end

    CubeboxMgr --> RegCubebox
    ImagesSvc --> RegImages
    NBISvc --> RegNBI
    VolPlugin --> RegVolPlugin

    subgraph "Cubelet Runtime gRPC Server"
        RuntimeServer["Cubelet gRPC Server Implementation"]
    end

    RegCubebox -.-> RuntimeServer
    RegImages -.-> RuntimeServer
    RegNBI -.-> RuntimeServer
    RegVolPlugin -.-> RuntimeServer
```

This registration enables CubeMaster and other clients to invoke node-local sandbox operations through these well-defined RPCs.

**Sources:**  
- [Cubelet/api/services/cubebox/v1/cubebox.proto:16-51]()  
- [Cubelet/api/services/volumeplugin/v1/volumeplugin_grpc.pb.go:113-122]()  

---

## CubeBox Service (`CubeboxMgr`)

The **CubeboxMgr** service is Cubelet’s core sandbox lifecycle management API. It manages MicroVM sandbox states—from creation, command execution inside sandboxes, snapshotting (commit), application-specific snapshots, to destruction.

### Primary RPC Methods

| RPC Method           | Description                                                  | Request Type                     | Notes/Comments                                                                         |
|----------------------|--------------------------------------------------------------|---------------------------------|----------------------------------------------------------------------------------------|
| `Create`             | Create and start a sandbox instance                           | `RunCubeSandboxRequest`          | Accepts detailed sandbox specs. [cubebox.proto:16]()                                  |
| `Destroy`            | Tear down sandbox and clean resources                         | `DestroyCubeSandboxRequest`      | Graceful shutdown, resource release. [cubebox.proto:17]()                            |
| `Exec`               | Execute commands or attach to a running sandbox               | `ExecCubeSandboxRequest`         | Exec attach support for runtime exec. [cubebox.proto:20]()                           |
| `AppSnapshot`        | App snapshot lifecycle: create, snapshot backup, destroy     | `AppSnapshotRequest`             | Orchestrates app-related snapshots. [cubebox.proto:25]()                             |
| `CommitSandbox`      | Commit sandbox writable layer snapshot                        | `CommitSandboxRequest`           | Persist sandbox state as a new template snapshot. [cubebox.proto:27]()               |
| `RollbackSandbox`    | Rollback sandbox to prior committed snapshot                  | `RollbackSandboxRequest`         | Restore sandbox writable layer. [cubebox.proto:29]()                                 |
| `List`               | List sandboxes with optional filters                          | `ListCubeSandboxRequest`         | Used by CubeMaster for caching and discovery. [cubebox.proto:18]()                   |

### Data Flow: Sandbox Listing & Discovery

The `List` RPC is frequently used by CubeMaster to aggregate node-local sandbox state for scheduling and status display.

```mermaid
sequenceDiagram
    participant CubeMaster as "CubeMaster (sandbox_list.go)"
    participant CubeletSvc as "Cubelet CubeboxMgr.List RPC"
    participant Store as "cubeboxstore (BoltDB storage)"
    participant Cache as "Local cache in CubeMaster"

    CubeMaster->>CubeletSvc: ListCubeSandboxRequest(filter=LabelSelector)
    CubeletSvc->>Store: Query sandbox records with filter
    Store-->>CubeletSvc: Return matching sandbox entries
    CubeletSvc-->>CubeMaster: ListCubeSandboxResponse(items)
    CubeMaster->>Cache: Cache sandbox info by SandboxID & NodeIP
```

This flow supports distributed sandbox state visibility and efficient scheduling decisions.

**Sources:**  
- [Cubelet/api/services/cubebox/v1/cubebox.proto:18-18]()  
- [CubeMaster/pkg/service/httpservice/cube/cubeboxutil.go:38-91]()  

---

## Images Service

The **Images** service exposes node-local container image management capabilities to pull, list, and manage sandbox base images and volume images.

### Key Responsibilities

- Pulling OCI or engine-compatible images from registries, supporting authentication.
- Listing local images to inform scheduling and lifecycle decisions.
- Removing unwanted images to reclaim storage.
- Utility volume functions to assist volume/image integration.

| RPC Method       | Description                                              |
|------------------|----------------------------------------------------------|
| `CreateImage`    | Pull or prepare an image, optionally forcing pull policy |
| `ListImages`     | List local images metadata                                |
| `DestroyImage`   | Remove specific image blobs and metadata                  |
| `VolumeUtils`    | Utility operations on image volumes                       |

The protobuf messages and RPC contracts for image operations are defined in [images.proto](Cubelet/api/services/images/v1/images.proto:14-36) under the `cubelet.services.images.v1` package.

**Sources:**  
- [Cubelet/api/services/images/v1/images.proto:14-36]()  

---

## Node Binary Interface (NBI) Service

The **CubeLet (NBI)** service covers node-level operations that require privileged host access, mostly about node initialization and cluster health maintenance.

### Key RPCs

- **`InitHost`**: Fully cleans the node from all sandbox containers, and resets containerd metadata as part of node preparation or recovery [cubelet_api.proto:16-16].

This service is intended as a powerful admin tool for node maintenance workflows during startup or repair scenarios.

**Sources:**  
- [Cubelet/api/services/nbi/v1/cubelet_api.proto:14-22]()  

---

## Volume Plugin Service

The **VolumePluginService** enables external RPC volume plugins to be called directly by Cubelet for volume lifecycle management. This replaces the traditional exec-based plugin model with an RPC approach.

| RPC Method | Description |
|------------|-------------|
| `Attach`   | Attach and provision a storage volume to the host, returning metadata [volumeplugin_grpc.pb.go:37-40] |
| `Detach`   | Detach and cleanup a previously attached storage volume [volumeplugin_grpc.pb.go:41-42] |

This RPC-driven plugin approach offers more control and flexibility for integrating third-party or custom storage solutions in the Cubelet lifecycle.

**Sources:**  
- [Cubelet/api/services/volumeplugin/v1/volumeplugin_grpc.pb.go:33-43]()  

---

## Garbage Collection (GC) & Storage Services

Cubelet includes special RPC calls for managing orphan storage files and inspecting node-local storage health:

| RPC Method                  | Description                                                             |
|-----------------------------|-------------------------------------------------------------------------|
| `GetStorageMetrics`         | Returns internal `cubecow` storage pool metrics for monitoring          |
| `InspectStorageVolumes`     | Lists detailed sandbox volume records, performing device path re-resolution |
| `CleanupOrphanStorageFiles` | Scans and deletes unused storage files to reclaim space and prevent leak |

These calls are part of the cubebox service and complement sandbox lifecycle by keeping storage consistent and performant.

**Sources:**  
- [Cubelet/api/services/cubebox/v1/cubebox.proto:41-50]()  

---

## Protobuf Message Schema & Documentation

To understand the gRPC message structures and schema details, refer to the auto-generated documentation file `cubelet-api.md`. It documents all messages including:

- **RunCubeSandboxRequest and related types**, which encapsulate container configs, networks, volumes, and annotations.
- **VolumeSource** types supporting host directories, empty dirs, and sandbox-level path volumes.
- **ContainerConfig** with fields for security, sysctls, resources, mounts, and lifecycle hooks.
- **Snapshot and commit requests** and responses for persistent sandbox state.
- **Annotations and metadata** conventions used inside request objects.

Example excerpt location for container-related message documentation: [Cubelet/doc/cubelet-api.md:15-45]().

**Sources:**  
- [Cubelet/doc/cubelet-api.md:1-100]()  
- [Cubelet/api/services/cubebox/v1/cubebox.pb.go:30-60]()


---

# Summary

Cubelet's gRPC API provides a multi-service architecture supporting sandbox lifecycle management (**CubeBox**), image operations, node-level privileged tasks (NBI), volume plugin lifecycle handling, and garbage collection. These services expose fine-grained control and high integration with CubeMaster and the cluster ecosystem, enabling efficient MicroVM management, reproducible snapshots, and robust node local storage handling.

---

# References and Sources

- CubeBox service protobuf: [Cubelet/api/services/cubebox/v1/cubebox.proto:15-51]()
- Images service protobuf: [Cubelet/api/services/images/v1/images.proto:14-36]()
- NBI service protobuf: [Cubelet/api/services/nbi/v1/cubelet_api.proto:14-22]()
- Volume Plugin service protobuf: [Cubelet/api/services/volumeplugin/v1/volumeplugin_grpc.pb.go:33-43]()
- CubeBox Go service implementation: [Cubelet/services/cubebox/service.go:33-125]()
- CubeBox update handler: [Cubelet/services/cubebox/update.go:33-125]()
- HostDir mount injection: [CubeMaster/pkg/service/sandbox/hostdir_mount.go:29-130]()
- Snapshot handling and tests: [CubeMaster/pkg/service/httpservice/cube/snapshot_test.go:31-96]()
- Protobuf message schema docs: [Cubelet/doc/cubelet-api.md:1-100]()

---

This technical page should fully inform developers and integrators on Cubelet's gRPC interface design, data flow, RPC contracts, and message schema for robust node-local sandbox management within CubeSandbox.

---

