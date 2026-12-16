<!-- source: DeepWiki mcp.deepwiki.com · repo arcboxlabs/arcbox · page 10 Container & OCI Runtime · fetched 2026-11-16 -->

# Container & OCI Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/arcbox-api/src/grpc/machine.rs](app/arcbox-api/src/grpc/machine.rs)
- [app/arcbox-cli/src/commands/boot.rs](app/arcbox-cli/src/commands/boot.rs)
- [app/arcbox-cli/src/commands/machine.rs](app/arcbox-cli/src/commands/machine.rs)
- [app/arcbox-core/src/container_backend/guest_docker.rs](app/arcbox-core/src/container_backend/guest_docker.rs)
- [app/arcbox-core/src/event.rs](app/arcbox-core/src/event.rs)
- [app/arcbox-core/src/machine/tests.rs](app/arcbox-core/src/machine/tests.rs)
- [common/arcbox-pty/Cargo.toml](common/arcbox-pty/Cargo.toml)
- [common/arcbox-pty/src/lib.rs](common/arcbox-pty/src/lib.rs)
- [guest/arcbox-agent/src/agent/linux/machine_exec.rs](guest/arcbox-agent/src/agent/linux/machine_exec.rs)
- [rpc/arcbox-protocol/proto/machine.proto](rpc/arcbox-protocol/proto/machine.proto)
- [rpc/arcbox-protocol/src/generated/arcbox.v1.rs](rpc/arcbox-protocol/src/generated/arcbox.v1.rs)

</details>



The Container and OCI Runtime layer provides the host-side orchestration for running containerized workloads and managing OCI (Open Container Initiative) images. This layer bridges the high-level user intent (e.g., "run a container") with the low-level virtualized execution environments, primarily by interacting with the `arcbox-agent` inside the Linux guest.

## System Architecture

ArcBox employs a split-runtime model where the management logic resides on the host, while the actual container execution is delegated to the guest VM. The `arcbox-container` crate serves as the primary entry point for container management, utilizing different backends depending on the target environment.

### Relationship to Code Entities

The following diagram maps the logical container components to their specific implementations in the codebase.

**Container & Runtime Entity Mapping**
```mermaid
graph TD
    subgraph "Host (macOS/Linux)"
        [abctl] -->|gRPC| [MachineServiceImpl]
        [MachineServiceImpl] -->|Manages| [MachineManager]
        [MachineManager] -->|Orchestrates| [GuestDockerBackend]
        
        subgraph "arcbox-core / runtime/"
            [ContainerManager] --> [GuestDockerBackend]
            [GuestDockerBackend] --> [VmLifecycleManager]
        end
    end

    subgraph "Guest (Linux VM)"
        [GuestDockerBackend] -.->|vsock RPC| [arcbox-agent]
        [arcbox-agent] -->|Manages| [dockerd/containerd]
        [dockerd/containerd] -->|Executes| [runc/OCI Containers]
    end

    style [MachineServiceImpl] stroke-dasharray: 5 5
    style [arcbox-agent] stroke-dasharray: 5 5
```
Sources: [app/arcbox-api/src/grpc/machine.rs:34-44](), [app/arcbox-core/src/container_backend/guest_docker.rs:12-17](), [app/arcbox-core/src/machine/mod.rs:1-20](), [guest/arcbox-agent/src/main.rs:1-30]()

## Container Management

Container management is handled by the `arcbox-container` crate, which defines the `ContainerManager` and the state machine for container lifecycles. For the default system VM, ArcBox primarily uses the `GuestDockerBackend` [app/arcbox-core/src/container_backend/guest_docker.rs:12-17]().

### Guest Docker Backend
The `GuestDockerBackend` proxies container operations to the `dockerd` instance running inside the VM. It ensures the VM is ready via `VmLifecycleManager` [app/arcbox-core/src/container_backend/guest_docker.rs:87-98]() and monitors the guest for runtime readiness via a vsock-based watch mechanism [app/arcbox-core/src/container_backend/guest_docker.rs:35-58]().

### Execution Support
Interactive sessions and command execution are facilitated through the `MachineExec` protocol. The host sends `MachineExecRequest` frames [rpc/arcbox-protocol/proto/machine.proto:49-54](), which the guest agent handles by spawning processes in the appropriate mount namespace [guest/arcbox-agent/src/agent/linux/machine_exec.rs:27-45](). Interactive TTY sessions leverage the `arcbox-pty` crate for secure privilege dropping and terminal allocation [common/arcbox-pty/src/lib.rs:121-153]().

For details, see **[Container Management (arcbox-container)](#10.1)**.

Sources: [app/arcbox-core/src/container_backend/guest_docker.rs:12-98](), [guest/arcbox-agent/src/agent/linux/machine_exec.rs:1-15](), [common/arcbox-pty/src/lib.rs:1-13]()

## OCI Image Handling

ArcBox manages OCI images through the `arcbox-oci` and `arcbox-image` crates. This subsystem is responsible for interacting with OCI registries (like Docker Hub), pulling image layers, and preparing OCI bundles for execution.

### Image Store and Layering
The system maintains an image store on the host to cache layers and manifests. Images are resolved using an `ImageSelector` [app/arcbox-api/src/grpc/machine.rs:69-73](), which allows the daemon to pull specific distributions (e.g., Ubuntu, Alpine) and architectures [app/arcbox-api/src/grpc/machine.rs:59-90]().

### Boot Assets & Shim
For Linux distributions, ArcBox uses a "Boot Shim" approach. This involves a specialized kernel and a small EROFS rootfs that contains the `arcbox-machine-init` binary [app/arcbox-api/src/grpc/machine.rs:92-106](). The OCI image management system ensures these assets are synchronized and valid before a machine is started.

**OCI Image Flow**
```mermaid
sequenceDiagram
    participant CLI as "abctl / API"
    participant MIM as "MachineImageManager"
    participant BAP as "BootAssetProvider"
    participant Reg as "OCI Registry"

    CLI->>MIM: Pull Distro (e.g. Ubuntu)
    MIM->>Reg: Fetch Manifest & Layers
    Reg-->>MIM: Image Data
    MIM->>MIM: Extract to rootfs_path
    CLI->>BAP: Get Boot Assets
    BAP-->>CLI: kernel + rootfs.erofs
    Note over CLI, BAP: Machine is now ready to Create/Start
```
Sources: [app/arcbox-api/src/grpc/machine.rs:74-90](), [app/arcbox-api/src/grpc/machine.rs:95-104](), [app/arcbox-cli/src/commands/boot.rs:141-163]()

For details, see **[OCI Image Handling (arcbox-oci & arcbox-image)](#10.2)**.

## Related Components

| Component | Role | Code Reference |
| :--- | :--- | :--- |
| **Machine Service** | gRPC interface for VM/Container management | [rpc/arcbox-protocol/proto/machine.proto]() |
| **Event Bus** | Publishes lifecycle events (Started, Stopped, etc.) | [app/arcbox-core/src/event.rs:28-30]() |
| **PTY Primitives** | Shared logic for interactive terminal sessions | [common/arcbox-pty/src/lib.rs]() |
| **Boot Commands** | CLI management for kernel/rootfs assets | [app/arcbox-cli/src/commands/boot.rs]() |

Sources: [app/arcbox-core/src/event.rs:7-24](), [app/arcbox-cli/src/commands/machine.rs:107-133](), [common/arcbox-pty/src/lib.rs:1-9]()

---

