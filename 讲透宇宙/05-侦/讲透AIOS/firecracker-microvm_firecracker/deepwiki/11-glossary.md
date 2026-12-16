<!-- source: DeepWiki mcp.deepwiki.com · repo firecracker-microvm/firecracker · page 11 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [FAQ.md](FAQ.md)
- [README.md](README.md)
- [docs/getting-started.md](docs/getting-started.md)
- [docs/kernel-policy.md](docs/kernel-policy.md)
- [docs/network-setup.md](docs/network-setup.md)
- [docs/rootfs-and-kernel-setup.md](docs/rootfs-and-kernel-setup.md)
- [docs/snapshotting/snapshot-support.md](docs/snapshotting/snapshot-support.md)
- [src/acpi-tables/Cargo.toml](src/acpi-tables/Cargo.toml)
- [src/clippy-tracing/Cargo.toml](src/clippy-tracing/Cargo.toml)
- [src/cpu-template-helper/Cargo.toml](src/cpu-template-helper/Cargo.toml)
- [src/firecracker/Cargo.toml](src/firecracker/Cargo.toml)
- [src/jailer/Cargo.toml](src/jailer/Cargo.toml)
- [src/log-instrument-macros/Cargo.toml](src/log-instrument-macros/Cargo.toml)
- [src/rebase-snap/Cargo.toml](src/rebase-snap/Cargo.toml)
- [src/seccompiler/Cargo.toml](src/seccompiler/Cargo.toml)
- [src/snapshot-editor/Cargo.toml](src/snapshot-editor/Cargo.toml)
- [src/utils/Cargo.toml](src/utils/Cargo.toml)
- [src/vmm/Cargo.toml](src/vmm/Cargo.toml)
- [src/vmm/src/builder.rs](src/vmm/src/builder.rs)
- [src/vmm/src/device_manager/legacy.rs](src/vmm/src/device_manager/legacy.rs)
- [src/vmm/src/device_manager/mmio.rs](src/vmm/src/device_manager/mmio.rs)
- [src/vmm/src/device_manager/mod.rs](src/vmm/src/device_manager/mod.rs)
- [src/vmm/src/device_manager/persist.rs](src/vmm/src/device_manager/persist.rs)
- [src/vmm/src/devices/virtio/balloon/device.rs](src/vmm/src/devices/virtio/balloon/device.rs)
- [src/vmm/src/devices/virtio/block/device.rs](src/vmm/src/devices/virtio/block/device.rs)
- [src/vmm/src/devices/virtio/block/vhost_user/device.rs](src/vmm/src/devices/virtio/block/vhost_user/device.rs)
- [src/vmm/src/devices/virtio/block/virtio/device.rs](src/vmm/src/devices/virtio/block/virtio/device.rs)
- [src/vmm/src/devices/virtio/device.rs](src/vmm/src/devices/virtio/device.rs)
- [src/vmm/src/devices/virtio/mem/device.rs](src/vmm/src/devices/virtio/mem/device.rs)
- [src/vmm/src/devices/virtio/mem/persist.rs](src/vmm/src/devices/virtio/mem/persist.rs)
- [src/vmm/src/devices/virtio/net/device.rs](src/vmm/src/devices/virtio/net/device.rs)
- [src/vmm/src/devices/virtio/pmem/device.rs](src/vmm/src/devices/virtio/pmem/device.rs)
- [src/vmm/src/devices/virtio/pmem/persist.rs](src/vmm/src/devices/virtio/pmem/persist.rs)
- [src/vmm/src/devices/virtio/rng/device.rs](src/vmm/src/devices/virtio/rng/device.rs)
- [src/vmm/src/devices/virtio/transport/mmio.rs](src/vmm/src/devices/virtio/transport/mmio.rs)
- [src/vmm/src/devices/virtio/vsock/device.rs](src/vmm/src/devices/virtio/vsock/device.rs)
- [src/vmm/src/lib.rs](src/vmm/src/lib.rs)
- [src/vmm/src/persist.rs](src/vmm/src/persist.rs)
- [src/vmm/src/resources.rs](src/vmm/src/resources.rs)
- [src/vmm/src/rpc_interface.rs](src/vmm/src/rpc_interface.rs)
- [src/vmm/src/vmm_config/drive.rs](src/vmm/src/vmm_config/drive.rs)
- [src/vmm/tests/integration_tests.rs](src/vmm/tests/integration_tests.rs)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the Firecracker project. It serves as a technical reference for engineers to map high-level concepts to specific Rust structs and implementation files.

## Core System Concepts

### MicroVM
The fundamental unit of isolation in Firecracker. Unlike a traditional VM, a microVM is designed for minimal overhead and fast boot times by stripping away legacy hardware emulation. In the codebase, a microVM's runtime state is primarily encapsulated by the `Vmm` struct [src/vmm/src/lib.rs:125-126]().

### VMM (Virtual Machine Monitor)
The core engine that leverages the Linux Kernel-based Virtual Machine (KVM) to run a single lightweight microVM [src/vmm/src/lib.rs:8-10]().
*   **Implementation**: `Vmm` struct in `src/vmm/src/lib.rs`.
*   **Role**: Orchestrates vCPU threads, handles API requests via `VmmAction`, and manages the `DeviceManager` [src/vmm/src/lib.rs:125-151]().

### Jailer
A security wrapper binary that sets up a restrictive execution environment for the Firecracker process. It applies `chroot`, `cgroups`, and namespaces before dropping privileges and executing the Firecracker binary [src/firecracker/Cargo.toml:1-5]().
*   **TOCTOU Fix**: Includes a fix for a Time-of-Check to Time-of-Use race in the aarch64 jailer when setting ownership of CPU cache and `MIDR_EL1` information files copied into the chroot [CHANGELOG.md:82-84]().

### API Server
An HTTP server listening on a Unix Domain Socket that allows external configuration and control of the microVM. It converts HTTP requests into `VmmAction` enums for the VMM to process [src/vmm/src/rpc_interface.rs:50-53]().

## Architectural Components

### EventManager
A wrapper around `epoll` used to handle asynchronous events from devices, the API server, and timers.
*   **Type Alias**: `type EventManager = BaseEventManager<Arc<Mutex<dyn MutEventSubscriber>>>;` [src/vmm/src/lib.rs:171-171]().
*   **Source**: The `event-manager` crate [src/vmm/src/lib.rs:33-33]().

### DeviceManager
The component responsible for managing the lifecycle and resource allocation (MMIO addresses, IRQs) for all virtual devices.
*   **Implementation**: `MMIODeviceManager` (referred to as `DeviceManager` in the builder) [src/vmm/src/builder.rs:27-30]().
*   **Resource Allocation**: Uses `ResourceAllocator` to manage the 32-bit MMIO memory space and GSIs (Global System Interrupts) [src/vmm/src/device_manager/mmio.rs:164-186]().

### Vcpu (Virtual CPU)
A thread in the host process that executes guest code. Firecracker creates one host thread per vCPU.
*   **Implementation**: `Vcpu` struct [src/vmm/src/lib.rs:167-167]().
*   **Lifecycle**: vCPUs are created and started via `KvmVm::create_vcpus` [src/vmm/src/builder.rs:179-179]().

### GuestMemory
The abstraction for the physical memory seen by the guest. Firecracker uses `vm-memory` to map host file-backed memory into the guest address space.
*   **Implementation**: `GuestMemoryMmap` [src/vmm/src/lib.rs:164-164]().
*   **Transparent Huge Pages**: A configuration option where Firecracker uses `madvise(MADV_HUGEPAGE)` to enable THP for guest memory. Guest memory must be a multiple of 2MB for this option [CHANGELOG.md:20-24]().

## Code Entity Mapping

The following diagram illustrates how high-level microVM components map to specific structs and modules within the `vmm` crate.

**MicroVM Component Mapping**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        [A] ["MicroVM Instance"]
        [B] ["Virtual CPU"]
        [C] ["Memory"]
        [D] ["Virtual Device"]
        [E] ["Control Plane"]
        [F] ["Boot Loader"]
    end

    subgraph "Code_Entity_Space_vmm_crate"
        [A1] ["struct Vmm"]
        [B1] ["struct Vcpu"]
        [C1] ["struct GuestMemoryMmap"]
        [D1] ["trait VirtioDevice"]
        [D2] ["struct MmioTransport"]
        [E1] ["enum VmmAction"]
        [E2] ["type EventManager"]
        [F1] ["mod arch::load_kernel"]
    end

    [A] --- [A1]
    [B] --- [B1]
    [C] --- [C1]
    [D] --- [D1]
    [D] --- [D2]
    [E] --- [E1]
    [E] --- [E2]
    [F] --- [F1]
```
Sources: [src/vmm/src/lib.rs:125-171](), [src/vmm/src/builder.rs:21-21](), [src/vmm/src/rpc_interface.rs:50-144]()

## Boot and Configuration Terms

### bzImage Boot
Firecracker supports booting compressed `bzImage` guest kernels on x86_64, in addition to uncompressed ELF (`vmlinux`) images. The kernel image format is detected automatically [CHANGELOG.md:29-32]().

### PVH Boot Mode
A direct boot mode for x86_64 that bypasses legacy BIOS/real-mode entry points, allowing for faster and more secure kernel initialization. Firecracker supports this via the `linux-loader` crate integration.

### PATCH /drives Live Update
An API operation that allows updating the backing file or rate limiter configuration of an existing block device while the microVM is running [src/vmm/src/rpc_interface.rs:84-86]().

### KVM_CAP_ARM_WRITABLE_IMP_ID_REGS
An aarch64 capability enabled when the host kernel offers it (Linux 6.15+). It allows custom CPU templates to modify implementation ID registers like `MIDR_EL1`, `REVIDR_EL1`, and `AIDR_EL1` [CHANGELOG.md:46-52]().

### AWS Graviton5 Support
Official support for AWS Graviton5 (m9g.metal-48xl) instances, ensuring compatibility with the latest ARM-based hardware [CHANGELOG.md:53-54]().

## Snapshot and Persistence Terms

### Snapshot
A serialized representation of the microVM state, including memory and device registers, used for fast cloning or restoration.
*   **MicrovmState**: The top-level container for all serialized state, including `VmInfo`, `KvmState`, and `DevicesState` [src/vmm/src/persist.rs:91-102]().
*   **Version**: Snapshots are versioned to ensure compatibility. The current version is `11.0.0` [src/vmm/src/persist.rs:166-166]().
*   **sync_snapshot_files**: An optional field in `PUT /snapshot/create` (default `true`) that controls whether state and memory files are `fsync`'d before the request returns [CHANGELOG.md:37-45]().
*   **huge_pages in Snapshot Load**: The `huge_pages` field in `PUT /snapshot/load` allows a restored microVM to reuse the snapshot's page configuration or select `None`, `Transparent`, or `2M` [CHANGELOG.md:33-36]().

### Diff Snapshot
A snapshot that only contains the memory pages modified (dirty) since the last snapshot. This is enabled via `track_dirty_pages` [src/vmm/src/persist.rs:189-193]().

### UFFD (Userfaultfd)
A Linux kernel feature used for lazy-loading guest memory from a snapshot. Firecracker can delegate page fault handling to an external process.
*   **Mapping**: Defined by `GuestRegionUffdMapping` [src/vmm/src/persist.rs:113-128]().

## Device-Specific Jargon

### Virtio Device Reset
Support for the guest to reset a virtio device, returning it to an uninitialized state [CHANGELOG.md:13-14]().

### Block Caching Strategies
Firecracker block devices support different host-side caching behaviors:
*   **Unsafe**: Fsync requests from the guest are ignored, providing maximum performance at the risk of data loss on host crash.
*   **Writeback**: Fsync requests are honored, ensuring data is flushed to physical storage.

### Block Device Features
*   **VIRTIO_BLK_F_BLK_SIZE**: Allows the device to report a specific block size to the guest [CHANGELOG.md:55-58]().
*   **VIRTIO_BLK_F_TOPOLOGY**: Allows the device to report physical block size and alignment to the guest [CHANGELOG.md:55-58]().

### Vsock Optimizations and Fixes
*   **Stream Draining**: The vsock device now drains the host stream fully across successive RX operations instead of one packet per event loop iteration, improving throughput by up to ~44% [CHANGELOG.md:94-103]().
*   **RX Fix after Pause/Resume**: Fixes a bug where host-to-guest delivery was suppressed after a pause/resume cycle due to the `TRANSPORT_RESET` gate being incorrectly armed [CHANGELOG.md:74-81]().

## Metrics and Logging

### emit_id
An optional metrics field that, when enabled, includes the microVM instance ID under a top-level `id` field in the metrics JSON output [CHANGELOG.md:15-18]().

### properties
An optional metrics field that allows operators to define custom key-value pairs to be emitted under a top-level `properties` field in metrics [CHANGELOG.md:15-18]().

## Data Flow: API to VMM

This diagram shows the path an external command takes from the Unix Socket to the internal VMM state.

**API Request Data Flow**
```mermaid
sequenceDiagram
    participant [U] as "Unix_Socket"
    participant [AS] as "ApiServer"
    participant [EM] as "EventManager"
    participant [V] as "Vmm"

    [U]->>[AS]: PATCH /drives/rootfs
    [AS]->>[AS]: Parse JSON to BlockDeviceUpdateConfig
    [AS]->>[EM]: Enqueue VmmAction::InsertBlockDevice
    [EM]->>[V]: vmm.handle_action(InsertBlockDevice)
    [V]->>[V]: DeviceManager::update_block_device()
    [V]-->>[AS]: Success/Failure
    [AS]-->>[U]: HTTP 204 No Content
```
Sources: [src/vmm/src/rpc_interface.rs:50-144](), [src/vmm/src/lib.rs:170-172](), [src/vmm/src/builder.rs:32-32]()

## Resource Management Table

| Term | Code Entity | Description |
| :--- | :--- | :--- |
| **Boot Source** | `BootSourceConfig` | Configures kernel path, initrd, and boot arguments [src/vmm/src/persist.rs:59-59](). |
| **Drive** | `BlockDeviceConfig` | Configuration for a backing file to be used as a virtio-blk device [src/vmm/src/rpc_interface.rs:32-32](). |
| **Rate Limiter** | `RateLimiter` | Throttles IOPS or bandwidth. Now supports per-callsite log rate limiting [CHANGELOG.md:107-115](). |
| **CPU Template** | `StaticCpuTemplate` | A collection of CPUID and MSR overrides to provide a specific CPU model to the guest [src/vmm/src/persist.rs:57-57](). |
| **VMClock** | `VmClock` | ACPI device providing snapshot safety and userspace notifications of loading snapshots [src/vmm/src/device_manager/persist.rs:16-16](). |

Sources: [src/vmm/src/rpc_interface.rs:50-144](), [src/vmm/src/persist.rs:51-62](), [CHANGELOG.md:13-115]()