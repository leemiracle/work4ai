<!-- source: DeepWiki mcp.deepwiki.com · repo firecracker-microvm/firecracker · page 3 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.toml](Cargo.toml)
- [FAQ.md](FAQ.md)
- [README.md](README.md)
- [docs/getting-started.md](docs/getting-started.md)
- [docs/kernel-policy.md](docs/kernel-policy.md)
- [docs/network-setup.md](docs/network-setup.md)
- [docs/rootfs-and-kernel-setup.md](docs/rootfs-and-kernel-setup.md)
- [docs/snapshotting/snapshot-support.md](docs/snapshotting/snapshot-support.md)
- [src/vmm/src/builder.rs](src/vmm/src/builder.rs)
- [src/vmm/src/device_manager/legacy.rs](src/vmm/src/device_manager/legacy.rs)
- [src/vmm/src/device_manager/mmio.rs](src/vmm/src/device_manager/mmio.rs)
- [src/vmm/src/device_manager/mod.rs](src/vmm/src/device_manager/mod.rs)
- [src/vmm/src/device_manager/persist.rs](src/vmm/src/device_manager/persist.rs)
- [src/vmm/src/lib.rs](src/vmm/src/lib.rs)
- [src/vmm/src/persist.rs](src/vmm/src/persist.rs)
- [src/vmm/src/resources.rs](src/vmm/src/resources.rs)
- [src/vmm/src/rpc_interface.rs](src/vmm/src/rpc_interface.rs)
- [src/vmm/src/vmm_config/drive.rs](src/vmm/src/vmm_config/drive.rs)
- [src/vmm/tests/integration_tests.rs](src/vmm/tests/integration_tests.rs)

</details>



This page provides a high-level architectural overview of Firecracker's design, focusing on the main processes, core components, and their interactions during runtime. It serves as a roadmap for understanding how the VMM orchestrates virtualization, device management, and security isolation.

## Process Architecture

Firecracker's runtime consists of two main processes that work together to provide secure microVM execution:

### Dual-Process Model

```mermaid
graph TB
    subgraph "Host_Environment"
        [USER_TOOL]("User/Management Tool")
        [JAILER_BIN]("jailer binary<br/>src/jailer/")
        [FC_BIN]("firecracker binary<br/>src/firecracker/")
    end
    
    subgraph "Guest_Environment"
        [GUEST_OS]("Guest OS & Applications")
    end
    
    subgraph "Linux_Kernel"
        [KVM_DEV]("/dev/kvm<br/>KVM Hypervisor")
        [SECCOMP_MOD]("Seccomp BPF Filters<br/>src/vmm/src/seccomp/")
        [CGROUPS_MOD]("cgroups v1/v2<br/>CPU/Memory Limits")
        [NAMESPACES_MOD]("Namespaces<br/>PID, Net, Mount")
    end
    
    [USER_TOOL] -->|"HTTP over Unix Socket"| [FC_BIN]
    [USER_TOOL] -->|"exec with --id, --chroot"| [JAILER_BIN]
    [JAILER_BIN] -->|"execve() into"| [FC_BIN]
    [JAILER_BIN] -->|"apply_filter()"| [SECCOMP_MOD]
    [JAILER_BIN] -->|"cgroup_write()"| [CGROUPS_MOD]  
    [JAILER_BIN] -->|"chroot(), setns()"| [NAMESPACES_MOD]
    
    [FC_BIN] -->|"KVM ioctls<br/>ioctl(KVM_CREATE_VM)"| [KVM_DEV]
    [KVM_DEV] -->|"Hardware-assisted<br/>virtualization"| [GUEST_OS]
    
    [SECCOMP_MOD] -->|"Filter syscalls"| [FC_BIN]
    [CGROUPS_MOD] -->|"Enforce limits"| [FC_BIN]
    [NAMESPACES_MOD] -->|"Isolate resources"| [FC_BIN]
```

**Jailer Process**: The `jailer` binary is a security wrapper that establishes isolation boundaries before `execve()` into the Firecracker process. Key responsibilities include creating namespaces, chrooting, and dropping privileges [README.md:129-132](). It handles platform-specific fixes, such as the aarch64 TOCTOU race fix for CPU cache file ownership [CHANGELOG.md:82-84]().

**Firecracker Process**: The main VMM process that runs within the jailer's security constraints. It initializes the `EventManager` for event-driven operation [src/vmm/src/lib.rs:170-171](), sets up the HTTP API server over a Unix domain socket [src/firecracker/swagger/firecracker.yaml:1-20](), and creates the `Vmm` struct which manages the KVM interface, devices, and vCPUs [src/vmm/src/lib.rs:218-245]().

**Sources:** [docs/prod-host-setup.md:85-114](), [docs/design.md:71-80](), [src/vmm/src/lib.rs:8-10](), [CHANGELOG.md:82-84]()

## VMM Internal Architecture

The Firecracker process is built around a central `Vmm` struct that coordinates all virtualization activities:

### Core VMM Structure

```mermaid
graph TB
    subgraph "Firecracker_Process"
        [MAIN_RS]("main()<br/>src/firecracker/src/main.rs")
        [API_ADAPTER]("ApiServerAdapter<br/>src/firecracker/src/api_server_adapter.rs")
        [EVENT_MGR]("EventManager<br/>src/vmm/src/lib.rs")
        [VMM_STRUCT]("Vmm struct<br/>src/vmm/src/lib.rs")
        
        subgraph "Vmm_Fields"
            [INSTANCE_INFO]("instance_info: InstanceInfo")
            [VM_OBJ]("vm: Vm")
            [DEV_MGR]("device_manager: DeviceManager")
            [VCPU_HANDLES]("vcpus_handles: Mutex&lt;Vec&lt;VcpuHandle&gt;&gt;")
        end
        
        subgraph "DeviceManager_Components"
            [MMIO_MGR]("MMIOVirtioDevices<br/>src/vmm/src/device_manager/mmio.rs")
            [PCI_MGR]("PciManager")  
        end
        
        subgraph "VirtIO_Device_Registry"
            [VIRTIO_NET]("Net")
            [VIRTIO_BLOCK]("Block")
            [VIRTIO_VSOCK]("Vsock")
            [VIRTIO_BALLOON]("Balloon")
        end
    end
    
    [MAIN_RS] -->|"EventManager::new()"| [EVENT_MGR]
    [MAIN_RS] -->|"ApiServerAdapter::new()"| [API_ADAPTER]
    [API_ADAPTER] -->|"Manages lifecycle"| [VMM_STRUCT]
    
    [VMM_STRUCT] --> [INSTANCE_INFO]
    [VMM_STRUCT] --> [VM_OBJ]
    [VMM_STRUCT] --> [DEV_MGR]  
    [VMM_STRUCT] --> [VCPU_HANDLES]
    
    [DEV_MGR] --> [MMIO_MGR]
    [DEV_MGR] --> [PCI_MGR]
    
    [MMIO_MGR] --> [VIRTIO_NET]
    [MMIO_MGR] --> [VIRTIO_BLOCK]
    [MMIO_MGR] --> [VIRTIO_VSOCK]
    [MMIO_MGR] --> [VIRTIO_BALLOON]
```

The `Vmm` struct acts as the central coordinator. Each Firecracker process encapsulates exactly one microVM [src/vmm/src/lib.rs:8-10]().

| Component | Role | Source |
|-------|------|---------|
| **API Thread** | Responsible for the HTTP API server and control plane; not in the fast path. | [docs/design.md:72-73]() |
| **VMM Thread** | Exposes the machine model, MMDS, and VirtIO devices via an event loop. | [docs/design.md:73-76]() |
| **vCPU Threads** | Created via KVM; run the `KVM_RUN` main loop for guest execution. | [docs/design.md:77-79]() |
| **Device Manager** | Manages `MMIOVirtioDevices` and `PciManager` for device registration. | [src/vmm/src/device_manager/mmio.rs:123-126](), [src/vmm/src/lib.rs:125-125]() |

**Sources:** [src/vmm/src/lib.rs:218-245](), [src/vmm/src/builder.rs:143-148](), [docs/design.md:71-80]()

## Component Interaction Patterns

Firecracker uses an event-driven architecture built around an `EventManager` for coordinating asynchronous operations:

### Event-Driven Communication Model

```mermaid
graph TB
    subgraph "API_Layer"
        [API_REQ]("HTTP API Request<br/>Unix Domain Socket")
        [VMM_ACTION]("VmmAction enum<br/>src/vmm/src/rpc_interface.rs")
        [API_CONTROLLER]("Preboot/RuntimeApiController")
    end
    
    subgraph "Event_Management" 
        [EVENT_MANAGER]("EventManager<br/>src/vmm/src/lib.rs")
        [EPOLL_LOOP]("Linux epoll")
    end
    
    subgraph "Device_Event_Handling"
        [DUMBO_STACK]("Dumbo Network Stack<br/>src/vmm/src/dumbo/mod.rs")
        [VIRTIO_MODELS]("VirtIO Device Models")
    end
    
    subgraph "vCPU_Communication"
        [VCPU_THREAD]("Vcpu Thread<br/>src/vmm/src/vstate/vcpu.rs")
    end
    
    [API_REQ] -->|"Deserialize to"| [VMM_ACTION]
    [VMM_ACTION] --> [API_CONTROLLER]
    
    [EVENT_MANAGER] --> [EPOLL_LOOP]
    [EPOLL_LOOP] -->|"Process I/O"| [VIRTIO_MODELS]
    [EPOLL_LOOP] -->|"MMDS traffic"| [DUMBO_STACK]
    
    [VCPU_THREAD] -->|"Synchronous I/O"| [VIRTIO_MODELS]
```

**Event-Driven Model**: The VMM thread handles the machine model and VirtIO devices using an event-driven loop via the `EventManager` [src/vmm/src/lib.rs:170-171](). This loop processes events for devices like `Vsock`, which now implements host-stream draining for improved throughput [CHANGELOG.md:94-100]().

**API Request Flow**: Users interact with the Firecracker API to configure the microVM via `VmmAction` variants, such as `ConfigureBootSource` or `LoadSnapshot`, before issuing the `StartMicroVm` command [src/vmm/src/rpc_interface.rs:53-131]().

**vCPU Communication**: `Vcpu` threads execute synchronous I/O and memory-mapped I/O operations which trigger events handled by device models [src/vmm/src/vstate/vcpu.rs:1-20]().

**Sources:** [src/vmm/src/rpc_interface.rs:53-152](), [src/vmm/src/lib.rs:126-130](), [docs/design.md:71-80](), [CHANGELOG.md:94-100]()

## Data Flow Architecture: MMDS Example

The MicroVM Metadata Service (MMDS) illustrates how data flows between the host API and the guest:

```mermaid
graph TB
    subgraph "Host_Side"
        [PUT_MMDS]("PUT /mmds")
        [MMDS_DATASTORE]("Mmds Datastore<br/>src/vmm/src/mmds/data_store.rs")
    end
    
    subgraph "VMM_Internal"
        [MMDS_BACKEND]("MMDS Backend<br/>src/vmm/src/mmds/mod.rs")
        [DUMBO_NET]("Dumbo Network Stack<br/>src/vmm/src/dumbo/mod.rs")
    end
    
    subgraph "Guest_Side"
        [GUEST_REQ]("GET http://169.254.169.254/")
        [VIRTIO_NET_DRV]("virtio-net driver")
    end
    
    [PUT_MMDS] --> [MMDS_BACKEND]
    [MMDS_BACKEND] --> [MMDS_DATASTORE]
    [GUEST_REQ] --> [VIRTIO_NET_DRV]
    [VIRTIO_NET_DRV] --> [DUMBO_NET]
    [DUMBO_NET] --> [MMDS_DATASTORE]
    [MMDS_DATASTORE] --> [DUMBO_NET]
    [DUMBO_NET] --> [VIRTIO_NET_DRV]
```

**MMDS Components**:
- **Backend**: Part of the RPC interface; handles `PutMMDS` and `PatchMMDS` requests from the host [src/vmm/src/rpc_interface.rs:99-104]().
- **Data Store**: A structure representing the JSON metadata, now supporting versions V1 and V2 [src/vmm/src/mmds/data_store.rs:15-16]().
- **Dumbo**: A minimalist HTTP/TCP/IPv4 stack that intercepts guest traffic heading to the MMDS IP [src/vmm/src/lib.rs:85-85]().

**Sources:** [src/vmm/src/rpc_interface.rs:99-104](), [src/vmm/src/resources.rs:127-132](), [src/vmm/src/lib.rs:148-148]()

## Detailed Sub-Architectures

For deeper dives into specific architectural areas, refer to the following child pages:

- [Core Runtime Architecture](#3.1) — Explains the one-process-per-microVM model, threading architecture (API, VMM, vCPU threads), and KVM integration. Also covers supported boot formats like `vmlinux`, `bzImage` [CHANGELOG.md:29-32](), and `PVH`.
- [VMM Core and Builder](#3.2) — Details the `Vmm` struct, builder pattern for microVM construction using `build_microvm_for_boot` [src/vmm/src/builder.rs:143-143](), and resource initialization.
- [MicroVM Lifecycle](#3.3) — Documents the complete lifecycle: spawn, configure, start, pause, resume, snapshot, restore, and termination.
- [API Server and RPC Interface](#3.4) — Explains the Unix socket API, `VmmAction` enum [src/vmm/src/rpc_interface.rs:53-53](), and API state enforcement.
- [Event-Driven Runtime](#3.5) — Details the `EventManager`, `epoll` loop, event subscribers, and event handling patterns.
- [Memory Management](#3.6) — Explains guest memory allocation, huge pages (`None`, `2M`, and `Transparent` modes via `madvise(MADV_HUGEPAGE)`) [CHANGELOG.md:20-24](), and memory backends [src/vmm/src/persist.rs:39-40]().

---

