<!-- source: DeepWiki mcp.deepwiki.com · repo TencentCloud/CubeSandbox · extra page Cubelet Plugin System & Container Runtime · fetched 2026-11-13 -->

# Cubelet Plugin System & Container Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cubelet/integration/nested_hostdir_restore_test.go](Cubelet/integration/nested_hostdir_restore_test.go)
- [Cubelet/internal/cube/server/images/ext4image/utils.go](Cubelet/internal/cube/server/images/ext4image/utils.go)
- [Cubelet/internal/cube/server/images/ext4image/utils_test.go](Cubelet/internal/cube/server/images/ext4image/utils_test.go)
- [Cubelet/internal/cube/server/images/image_distribution_handler.go](Cubelet/internal/cube/server/images/image_distribution_handler.go)
- [Cubelet/internal/cube/server/images/image_distribution_handler_test.go](Cubelet/internal/cube/server/images/image_distribution_handler_test.go)
- [Cubelet/pkg/constants/const.go](Cubelet/pkg/constants/const.go)
- [Cubelet/pkg/container/pmem/kernel_sync.go](Cubelet/pkg/container/pmem/kernel_sync.go)
- [Cubelet/pkg/container/pmem/kernel_sync_test.go](Cubelet/pkg/container/pmem/kernel_sync_test.go)
- [Cubelet/pkg/container/pmem/pmem.go](Cubelet/pkg/container/pmem/pmem.go)
- [Cubelet/pkg/container/virtiofs/virtiofs.go](Cubelet/pkg/container/virtiofs/virtiofs.go)
- [Cubelet/pkg/cubelet/cubelet.go](Cubelet/pkg/cubelet/cubelet.go)
- [Cubelet/pkg/cubelet/node_status.go](Cubelet/pkg/cubelet/node_status.go)
- [Cubelet/pkg/masterclient/client.go](Cubelet/pkg/masterclient/client.go)
- [Cubelet/pkg/utils/dentry.go](Cubelet/pkg/utils/dentry.go)
- [Cubelet/pkg/utils/dentry_test.go](Cubelet/pkg/utils/dentry_test.go)
- [Cubelet/plugins/cbri/cubeboxcbri/create_sandbox_kernel_test.go](Cubelet/plugins/cbri/cubeboxcbri/create_sandbox_kernel_test.go)
- [Cubelet/plugins/cbri/cubeboxcbri/cubebox.go](Cubelet/plugins/cbri/cubeboxcbri/cubebox.go)
- [Cubelet/plugins/cbri/cubeboxcbri/virtiofs.go](Cubelet/plugins/cbri/cubeboxcbri/virtiofs.go)
- [Cubelet/plugins/cbri/cubeboxcbri/virtiofs_test.go](Cubelet/plugins/cbri/cubeboxcbri/virtiofs_test.go)
- [Cubelet/plugins/controller/cubelet_plugin.go](Cubelet/plugins/controller/cubelet_plugin.go)
- [Cubelet/plugins/controller/resource_manager_plugins.go](Cubelet/plugins/controller/resource_manager_plugins.go)
- [Cubelet/plugins/cube/internals/appsnapshot/appsnapshot_plugin.go](Cubelet/plugins/cube/internals/appsnapshot/appsnapshot_plugin.go)
- [hypervisor/virtiofsd/src/filesystem.rs](hypervisor/virtiofsd/src/filesystem.rs)
- [hypervisor/virtiofsd/src/passthrough/mod.rs](hypervisor/virtiofsd/src/passthrough/mod.rs)
- [hypervisor/virtiofsd/src/passthrough/read_only.rs](hypervisor/virtiofsd/src/passthrough/read_only.rs)
- [hypervisor/virtiofsd/src/server.rs](hypervisor/virtiofsd/src/server.rs)

</details>



This page provides an in-depth technical overview of Cubelet's internal plugin architecture designed to manage MicroVM-backed containers. It details how the `cbri` (Cube Box Runtime Interface) abstracts container runtime interactions, how the `chi` plugin integrates with `containerd`, and the roles of cube plugins, snapshot plugins, workflow plugins, and mount/transfer plugins in orchestrating sandbox lifecycles atop MicroVMs.

---

## Cube Box Runtime Interface (cbri)

The core runtime abstraction in Cubelet is the **Cube Box Runtime Interface (`cbri`)**. It provides a generic contract for container runtimes by defining lifecycle management methods such as sandbox creation, destruction, and execution.

### Runtime Abstractions

- The `Runtime` interface specifies key operations to interact with container sandboxes.
- Cubelet registers runtime implementations as plugins conforming to the plugin type `io.cubelet.cbri.v1` [Cubelet/pkg/constants/const.go:31-33]().

The main implementation for MicroVM-backed sandboxes is the **cubebox Instance Plugin** located in:

- `Cubelet/plugins/cbri/cubeboxcbri/cubebox.go`

This plugin includes methods like `CreateSandbox`, `DestroySandbox` and controls the MicroVM lifecycle with integration to the hypervisor and storage image management [Cubelet/plugins/cbri/cubeboxcbri/cubebox.go:100-175]().

Key runtime features include:

- Resolving kernel and image paths, using the PMEM (persistent memory) subsystem and ext4 image helpers for persistent VM artifacts.
- Injecting runtime annotations for snapshot and workflow plugins to operate correctly (e.g., `cube.master.appsnapshot.create`).
- Building OCI specs and configuring containerd containers to run MicroVMs via cube-shim.

---

### Data Flow: Sandbox Creation with `cbri`

The diagram below connects a high-level sandbox creation request through key Cubelet plugin layers down to the container runtime and hypervisor.

**Title: Sandbox Creation Flow (API to Hypervisor Runtime)**

```mermaid
flowchart TD
  subgraph "Service Layer"
    A["RunCubeSandbox (gRPC API)"] --> B["cubebox.local.Create"]
    B --> C["cubebox.local.createContainers"]
  end

  subgraph "Plugin Layer (cbri)"
    C --> D["cubeboxcbri.cubeboxInstancePlugin.CreateSandbox"]
    D --> E["cubeboxcbri.applySpecOpts"]
  end

  subgraph "Container Runtime (containerd)"
    E --> F["containerd.NewContainer"]
    F --> G["CubeShim (containerd v2 shim)"]
  end

  subgraph "Hypervisor Layer"
    G --> H["Cloud Hypervisor (KVM MicroVM)"]
  end

  %% Code References
  B --- [Cubelet/services/cubebox/cube_container_create.go:87-135]()
  D --- [Cubelet/plugins/cbri/cubeboxcbri/cubebox.go:101-108]()
  E --- [Cubelet/plugins/cbri/cubeboxcbri/cubebox.go:200-250]()
```

**Sources:**

- [Cubelet/pkg/constants/const.go:31-33]() — plugin type declaration for `cbri`
- [Cubelet/plugins/cbri/cubeboxcbri/cubebox.go:100-175]() — cubeboxPlugin CreateSandbox method
- [Cubelet/services/cubebox/cube_container_create.go:87-135]() — cubebox service container create flow

---

## Workflow & Plugin Architecture

Cubelet's sandbox lifecycle management is powered by a **workflow engine** and a suite of specialized plugins to modularize complex operations into composable units.

### Workflow Engine

- Centralized orchestration of multi-step workflows processed sequentially or conditionally.
- Each action in the lifecycle is a `Step` implementing lifecycle callbacks: `Init`, `Create`, `Destroy`, and `CleanUp`.
- Workflow plugins are registered using the type `io.cubelet.workflow.v1` [Cubelet/pkg/constants/const.go:23]().
- The engine supports extensions for snapshotting, mount handling, transfer management, and more, allowing isolation of concerns and easier future extensions.

### AppSnapshot Plugin & RunTemplate Integration

The **appsnapshotCompleter** plugin (internal plugin of type `io.cubelet.internal.v1`) handles:

- Resolving the snapshot template ID and ensuring the corresponding run template exists locally.
- If needed, fallback to local sandbox ID for cross-node snapshot recovery.
- Interfacing with the Cube Run Template manager (`runtemplate.Manager`) to guarantee the availability of the template before sandbox start [Cubelet/plugins/cube/internals/appsnapshot/appsnapshot_plugin.go:44-105]().

This mechanism ensures that snapshots are correctly restored or created with the relevant associated VM image artifacts.

---

**Sources:**

- [Cubelet/plugins/workflow/engine.go:274-281]() — workflow `Step` and `Engine` management
- [Cubelet/plugins/cube/internals/appsnapshot/appsnapshot_plugin.go:44-105]() — appsnapshot lifecycle plugin
- [Cubelet/pkg/constants/const.go:23-25]() — plugin types

---

## Snapshot & Storage Plugins

### Snapshot & Restore Workflow

To support rapid sandbox startup and E2B-compatible "instant boot":

- The snapshot flow refreshes the kernel artifact before creating a snapshot to ensure kernel consistency with the shared kernel on the host.
- The `cubeboxcbri` plugin triggers this kernel refresh when the `cube.master.appsnapshot.create` annotation is detected [Cubelet/plugins/cbri/cubeboxcbri/create_sandbox_kernel_test.go:29-69]().

### Log Forwarding Serialization in CubeShim

- CubeShim manages log forwarding in the containerd shim.
- To safely serialize this task across repeated pause/resume cycles, it uses a `LogForwardHandle` with a semaphore to ensure no concurrent re-invocations cause race conditions or data loss [CubeShim/shim/src/container/mod.rs:58-79]().

### Host Directory Mount Plugin (`hostdir`)

- Provides mounting of host directories into MicroVMs using `virtio-fs`.
- The plugin creates sandbox-specific share directories and uses `mount --rbind` to bind-host path to the sandbox share [Cubelet/storage/hostdir.go:76-88]().
- Upon sandbox termination, it recursively unmounts all virtio-fs mounts and removes the sandbox directory [Cubelet/storage/hostdir.go:169-234]().

---

**Sources:**

- [Cubelet/plugins/cbri/cubeboxcbri/create_sandbox_kernel_test.go:29-69]() — kernel refresh behavior test
- [CubeShim/shim/src/container/mod.rs:58-79]() — log forward serialization
- [Cubelet/storage/hostdir.go:76-88]() — hostdir mount implementation
- [Cubelet/storage/hostdir.go:169-234]() — hostdir cleanup and unmount

---

## Artifact Management: Kernels & Images

Persistent VM artifacts such as kernels and ext4 root filesystems are managed by the **PMEM plugin** and accompanying ext4 image helpers.

### Kernel Synchronization (pmem)

Cubelet enforces synchronized kernel artifact copies between a shared host kernel and per-sandbox raw kernel files:

- `EnsureKernelFilePresent` verifies the kernel exists and is valid before sandbox start [Cubelet/pkg/container/pmem/kernel_sync.go:30-49]().
- When a kernel refresh is required, `RefreshKernelFile` performs an atomic file copy from the shared kernel to the target file and writes a `version` file containing the SHA256 checksum [Cubelet/pkg/container/pmem/kernel_sync.go:52-88]().
- The atomic copy method uses a same-directory temporary file for safe overwrite [Cubelet/pkg/container/pmem/kernel_sync.go:206-235]().
- Unit tests validate that kernel refresh replaces stale kernel files correctly and cleans invalid kernels on verification failure [Cubelet/pkg/container/pmem/kernel_sync_test.go]().

### ext4 Image Handling

- The ext4 image plugin verifies presence of PMEM files, downloads them if missing, and ensures the rootfs is ready before VM start.
- It uses `EnsurePmemFile` and `EnsurePmemRootfs` calls to enforce availability and validation [Cubelet/internal/cube/server/images/ext4image/utils.go:28-68]().

---

**Title: Artifact Management and Kernel Sync**

```mermaid
flowchart TD
  subgraph "Image Management"
    A["ext4image.EnsurePmemFile"] --> B["ext4image.EnsurePmemRootfs"]
    B -- "on cache miss" --> C["tryDownloadPmemFile (HTTP)"]
    A --> D["ext4image.refreshKernelFile"]
  end

  subgraph "Kernel Sync (pmem)"
    D --> E["pmem.RefreshKernelFile"]
    E --> F["pmem.CopyFileAtomically"]
    E --> G["pmem.writeKernelVersionFile"]
  end

  subgraph "Verification"
    F --> H["SHA256 Checksum Validation"]
    G --> I["version file with sha256:<checksum>"]
  end

  %% Code References
  E --- [Cubelet/pkg/container/pmem/kernel_sync.go:52-88]()
  C --- [Cubelet/internal/cube/server/images/ext4image/utils.go:28-68]()
  H --- [Cubelet/pkg/container/pmem/kernel_sync.go:149-173]()
```

**Sources:**

- [Cubelet/pkg/container/pmem/kernel_sync.go:30-88]()
- [Cubelet/pkg/container/pmem/kernel_sync_test.go:16-183]()
- [Cubelet/internal/cube/server/images/ext4image/utils.go:28-68]()
- [Cubelet/internal/cube/server/images/ext4image/utils_test.go:47-82]()

---

## Summary of Plugin Components

| Component               | Code Entity                                         | Role                                                                             |
|------------------------|----------------------------------------------------|----------------------------------------------------------------------------------|
| **Workflow Engine**      | `workflow.Engine`                                   | Orchestrates lifecycle flows with Steps and Plugins [Cubelet/pkg/constants/const.go:23]()         |
| **CBRI Runtime Plugin**  | `cubeboxcbri.cubeboxInstancePlugin`                | MicroVM runtime abstraction: sandbox create/start/destroy, kernel/image handling [Cubelet/plugins/cbri/cubeboxcbri/cubebox.go]() |
| **AppSnapshot Plugin**   | `appsnapshot.appsnapshotCompleter`                  | Manages snapshot template resolution and recovery [Cubelet/plugins/cube/internals/appsnapshot/appsnapshot_plugin.go]() |
| **HostDir Storage Plugin** | `storage.local`                                  | Manages host directory mounts using virtio-fs [Cubelet/storage/hostdir.go]()                   |
| **PMEM Manager**         | `pmem` package                                      | Kernel/image file sync, verification and atomic updates [Cubelet/pkg/container/pmem/kernel_sync.go]() |
| **Cubelet Controller**   | `controller.cubelet_plugin`                         | Registers controller plugins integrating all Cubelet runtime/service plugins [Cubelet/plugins/controller/cubelet_plugin.go]() |
| **RunTemplate Manager**  | `controller.resource_manager_plugins.go`            | Manages run template metadata and lifecycle [Cubelet/plugins/controller/resource_manager_plugins.go]() |

---

References and supported extensions are registered using the standard Containerd plugin framework using plugin types defined in `Cubelet/pkg/constants/const.go` such as:

- `io.cubelet.cbri.v1` for runtime interface
- `io.cubelet.workflow.v1` for lifecycle workflows
- `io.cubelet.mount.v1` for mount managers
- `io.cubelet.cubebox-service.v1` for internal applications services

---

# Notes on Containerd Integration (`chi`)

While detailed in other sections, Cubelet also integrates containerd via the **chi** plugin (`io.cubelet.chi.v1`), which:

- Wraps containerd functionality to manage workloads.
- Interfaces tightly with `cbri` runtime plugins to start MicroVMs.
- Provides native containerd lifecycle semantics including snapshot, commit, and exec.

This multi-layer plugin architecture enables Cubelet to reuse containerd tooling while extending to hardware-isolated MicroVM-based sandbox environments.

---

**Sources:**

- [Cubelet/pkg/constants/const.go:12-40]()
- [Cubelet/plugins/controller/cubelet_plugin.go:26-117]()
- [Cubelet/plugins/controller/resource_manager_plugins.go:23-41]()
- [Cubelet/plugins/cbri/cubeboxcbri/cubebox.go]()
- [Cubelet/plugins/cube/internals/appsnapshot/appsnapshot_plugin.go]()
- [Cubelet/pkg/container/pmem/kernel_sync.go]()
- [Cubelet/internal/cube/server/images/ext4image/utils.go]()
- [Cubelet/storage/hostdir.go]()

---

This completes the detailed technical breakdown of Cubelet's plugin and container runtime system, illustrating how modular plugins collectively support the high-performance MicroVM container lifecycle with snapshot, image, and mount management.

---

