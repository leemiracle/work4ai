<!-- source: DeepWiki mcp.deepwiki.com · repo arcboxlabs/arcbox · page 5 VM Lifecycle & Runtime Management · fetched 2026-11-16 -->

# VM Lifecycle & Runtime Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/arcbox-core/Cargo.toml](app/arcbox-core/Cargo.toml)
- [app/arcbox-core/src/lib.rs](app/arcbox-core/src/lib.rs)
- [app/arcbox-core/src/machine.rs](app/arcbox-core/src/machine.rs)
- [app/arcbox-core/src/persistence.rs](app/arcbox-core/src/persistence.rs)
- [app/arcbox-core/src/runtime.rs](app/arcbox-core/src/runtime.rs)
- [app/arcbox-core/src/vm.rs](app/arcbox-core/src/vm.rs)
- [app/arcbox-core/src/vm_lifecycle/mod.rs](app/arcbox-core/src/vm_lifecycle/mod.rs)
- [virt/arcbox-vmm/Cargo.toml](virt/arcbox-vmm/Cargo.toml)

</details>



ArcBox manages a default system Virtual Machine (VM) that serves as the primary execution environment for containers and Kubernetes. This management layer abstracts the complexity of VM creation, boot asset synchronization, and health monitoring, providing a "transparent" experience where the VM is automatically provisioned and managed in response to user commands.

## Overview

The runtime management system is split into three primary domains:
1.  **Orchestration**: The `VmLifecycleManager` and `Runtime` struct coordinate the state of the VM, handling transitions from "Not Created" to "Running" and managing resource optimization (like memory ballooning).
2.  **Boot Assets**: The delivery and validation of the Linux kernel, the read-only EROFS root filesystem, and the guest binaries (agent, dockerd, k3s) required to bootstrap the environment.
3.  **Platform Specifics**: Specialized management for standard Linux guests and native macOS guest VMs (Apple Silicon).

### Code Entity Relationship
The following diagram illustrates how high-level lifecycle concepts map to specific implementation entities in the `arcbox-core` crate.

**Diagram: Runtime Orchestration to Code Mapping**
```mermaid
graph TD
    subgraph "Host Space (arcbox-core)"
        R["Runtime"] -- "owns" --> LCM["VmLifecycleManager"]
        R -- "owns" --> MM["MachineManager"]
        R -- "owns" --> MAC["MacMachineManager"]
        
        LCM -- "manages" --> MM
        LCM -- "uses" --> BAP["BootAssetProvider"]
        
        subgraph "VmLifecycleManager State Machine (statig)"
            S1["VmLifecycleState::NotExist"]
            S2["VmLifecycleState::Starting"]
            S3["VmLifecycleState::Running"]
            S4["VmLifecycleState::Idle"]
        end
        
        MM -- "drives" --> VM["VmManager"]
        VM -- "spawns" --> VMM["Vmm (arcbox-vmm)"]
    end

    subgraph "Guest Space (arcbox-agent)"
        A["arcbox-agent (PID 1)"]
    end

    LCM -- "RPC (Vsock)" --> A
    VMM -- "Hypervisor" --> A
```
**Sources:** [app/arcbox-core/src/runtime.rs:70-129](), [app/arcbox-core/src/vm_lifecycle/mod.rs:14-29](), [app/arcbox-core/src/machine.rs:1-15]()

---

## VmLifecycleManager & Runtime Orchestration

The `VmLifecycleManager` is responsible for the "Transparent VM" experience. It ensures that whenever a container command is issued, a healthy VM is available to service it. It uses an event-driven hierarchical state machine built on the `statig` crate [app/arcbox-core/src/vm_lifecycle/mod.rs:14-21]().

### Key Responsibilities:
*   **State Management**: Tracks the VM through states including `NotExist`, `Creating`, `Starting`, `Running`, and `Idle` [app/arcbox-core/src/vm_lifecycle/mod.rs:97-97]().
*   **Resource Optimization**: When the VM enters the `Idle` state (default 5 minutes), the manager triggers memory ballooning to reclaim host RAM [app/arcbox-core/src/vm_lifecycle/mod.rs:68-78]().
*   **Health & Recovery**: Implements a `HealthMonitor` that periodically checks the guest agent's responsiveness and triggers `RecoveryAction` if the VM crashes [app/arcbox-core/src/vm_lifecycle/mod.rs:34-36]().
*   **Activity Tracking**: Uses `ActivityScope` to hold the VM out of idle while host-side operations (like `docker pull`) are in flight [app/arcbox-core/src/vm_lifecycle/mod.rs:104-113]().

For deep technical details on the state machine and vsock communication, see **[VmLifecycleManager & Runtime Orchestration (#5.1)]**.

---

## Boot Assets & Guest Binaries

ArcBox uses a specialized boot sequence designed for speed and immutability. The system boots a monolithic Linux kernel with a read-only EROFS root filesystem provided by the `BootAssetProvider` [app/arcbox-core/src/vm_lifecycle/mod.rs:183-186]().

### Guest Initialization
When the VM boots, the `arcbox-agent` performs the following:
*   **Disk Provisioning**: For the default machine, it ensures a sparse block image (default 8 TiB) exists for persistent data [app/arcbox-core/src/vm_lifecycle/mod.rs:79-86]().
*   **Kernel Command Line**: The `MachineManager` generates the boot command line, including console settings (`hvc0` or `ttyS0`) and root filesystem mount options [app/arcbox-core/src/machine.rs:181-203]().
*   **Binary Delivery**: The `Runtime` ensures guest binaries (dockerd, k3s) are available before VM startup via `ensure_guest_binaries` [app/arcbox-core/src/runtime.rs:29-30]().

**Diagram: Boot Asset & Binary Flow**
```mermaid
graph LR
    subgraph "Host Persistence"
        BAP["BootAssetProvider"] -- "loads" --> K["Kernel (vmlinuz)"]
        BAP -- "loads" --> R["Rootfs (erofs)"]
        D["Data Dir"] -- "provisions" --> IMG["docker.img (Btrfs)"]
    end

    subgraph "VmManager / Vmm"
        CONF["VmConfig"] -- "vda" --> R
        CONF -- "vdb" --> IMG
        CONF -- "cmdline" --> K
    end

    K -- "exec" --> AGENT["arcbox-agent"]
```
**Sources:** [app/arcbox-core/src/vm_lifecycle/mod.rs:79-94](), [app/arcbox-core/src/machine.rs:117-157](), [app/arcbox-core/src/vm.rs:141-202]()

For details on the CDN layout, version pinning, and the EROFS manifest, see **[Boot Assets & Guest Binaries (#5.2)]**.

---

## macOS Guest VMs

On macOS (Apple Silicon), ArcBox supports running full macOS guest VMs in addition to the standard Linux container environment.

*   **Management**: Handled by the `MacMachineManager`, which manages IPSW-based images and VM instances [app/arcbox-core/src/runtime.rs:91-92]().
*   **Storage**: Uses APFS clonefile for copy-on-write cloning of base images to create new instances quickly [app/arcbox-core/src/lib.rs:64-68]().
*   **Licensing**: Enforces Apple's Virtualization.framework limits (typically 2 concurrent guests).

For details on macOS guest lifecycle and hardware identity, see **[macOS Guest VMs (#5.3)]**.

---

## Summary of Management Components

| Component | File Path | Responsibility |
| :--- | :--- | :--- |
| `Runtime` | [app/arcbox-core/src/runtime.rs]() | Top-level orchestration of network, migration, and machines. |
| `VmLifecycleManager` | [app/arcbox-core/src/vm_lifecycle/mod.rs]() | Transparent VM state transitions and idle/ballooning logic. |
| `MachineManager` | [app/arcbox-core/src/machine.rs]() | High-level Linux environment abstraction and config persistence. |
| `VmManager` | [app/arcbox-core/src/vm.rs]() | Low-level VMM lifecycle (start/stop/snapshot) and config building. |
| `PersistedMachine` | [app/arcbox-core/src/persistence.rs]() | Disk serialization of machine configurations and last-known state. |

**Sources:** [app/arcbox-core/src/runtime.rs:70-129](), [app/arcbox-core/src/vm_lifecycle/mod.rs:140-151](), [app/arcbox-core/src/persistence.rs:15-65]()

---

