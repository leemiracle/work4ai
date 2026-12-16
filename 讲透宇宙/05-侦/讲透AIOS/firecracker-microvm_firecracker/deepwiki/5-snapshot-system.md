<!-- source: DeepWiki mcp.deepwiki.com · repo firecracker-microvm/firecracker · page 5 Snapshot System · fetched 2026-11-16 -->

# Snapshot System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/vmm/src/builder.rs](src/vmm/src/builder.rs)
- [src/vmm/src/device_manager/legacy.rs](src/vmm/src/device_manager/legacy.rs)
- [src/vmm/src/device_manager/mmio.rs](src/vmm/src/device_manager/mmio.rs)
- [src/vmm/src/device_manager/mod.rs](src/vmm/src/device_manager/mod.rs)
- [src/vmm/src/device_manager/persist.rs](src/vmm/src/device_manager/persist.rs)
- [src/vmm/src/lib.rs](src/vmm/src/lib.rs)
- [src/vmm/src/persist.rs](src/vmm/src/persist.rs)
- [src/vmm/src/resources.rs](src/vmm/src/resources.rs)
- [src/vmm/src/rpc_interface.rs](src/vmm/src/rpc_interface.rs)
- [src/vmm/src/snapshot/crc.rs](src/vmm/src/snapshot/crc.rs)
- [src/vmm/src/snapshot/mod.rs](src/vmm/src/snapshot/mod.rs)
- [src/vmm/src/vmm_config/drive.rs](src/vmm/src/vmm_config/drive.rs)
- [src/vmm/tests/integration_tests.rs](src/vmm/tests/integration_tests.rs)

</details>



## Purpose and Scope

This document describes Firecracker's snapshot system, which enables serializing a running microVM's complete state to disk and later restoring it in a new Firecracker process. The snapshot system captures guest memory, vCPU state, KVM state, and emulated device state, allowing for fast microVM cloning and migration.

For information about the API endpoints used to create and load snapshots, see [Snapshot APIs](#8.5). For details about the VMM builder patterns used during restoration, see [VMM Core and Builder](#3.2).

---

## Architecture Overview

The snapshot system consists of three main subsystems: state serialization, memory persistence, and VM restoration. State serialization captures the microVM configuration and device states into a microVM state file using the `bitcode` format [src/vmm/src/snapshot/mod.rs:9-11](). Memory persistence saves guest memory to a separate file using either full or differential strategies [src/vmm/src/persist.rs:189-193]().

### Snapshot Components and File Structure

```mermaid
graph TB
    subgraph "Snapshot Artifacts"
        VmStateFile["VmStateFile<br/>(magic_id, version, state, crc)"]
        MemFile["MemFile<br/>(guest memory dump)"]
    end
    
    subgraph "MicrovmState [src/vmm/src/persist.rs:91]"
        VmInfo["VmInfo [src/vmm/src/persist.rs:51]<br/>mem_size_mib<br/>smt<br/>cpu_template<br/>boot_source<br/>huge_pages"]
        KvmState["KvmState [src/vmm/src/vstate/kvm.rs]<br/>kvm_cap_modifiers"]
        VmState["VmState [src/vmm/src/vstate/vm.rs]<br/>memory regions<br/>architecture state"]
        VcpuStates["Vec&lt;VcpuState&gt;<br/>register state<br/>per-vCPU config"]
        DeviceStates["DeviceStates [src/vmm/src/device_manager/persist.rs:115]<br/>block_devices<br/>net_devices<br/>vsock_device<br/>balloon_device<br/>entropy_device<br/>pmem_devices"]
    end
    
    VmStateFile --> VmInfo
    VmStateFile --> KvmState
    VmStateFile --> VmState
    VmStateFile --> VcpuStates
    VmStateFile --> DeviceStates
    
    MemFile -.->|referenced by| VmState
```

**Sources:** [src/vmm/src/persist.rs:88-102](), [src/vmm/src/device_manager/persist.rs:115-132](), [src/vmm/src/snapshot/mod.rs:11-21](), [src/vmm/src/snapshot/mod.rs:74-80]()

---

## Snapshot Creation Flow

Creating a snapshot requires the microVM to be in the `Paused` state [src/vmm/src/rpc_interface.rs:65-67](). The creation process results in two primary files: the guest memory file and the microVM state file [src/vmm/src/persist.rs:168-194]().

### Create Snapshot Execution Path

```mermaid
graph TB
    VmmAction["VmmAction::CreateSnapshot<br/>(rpc_interface.rs:67)"]
    CreateSnapshotParams["CreateSnapshotParams [src/vmm/src/vmm_config/snapshot.rs:46]<br/>(snapshot_path, mem_file_path, snapshot_type)"]
    
    subgraph "VMM Persistence Logic"
        create_snapshot["create_snapshot() [src/vmm/src/persist.rs:169]"]
        VmmSaveState["Vmm::save_state() [src/vmm/src/lib.rs]"]
        snapshot_memory_to_file["KvmVm::snapshot_memory_to_file() [src/vmm/src/vstate/vm.rs]"]
        snapshot_state_to_file["snapshot_state_to_file() [src/vmm/src/persist.rs:252]"]
    end
    
    VmmAction --> CreateSnapshotParams
    VmmAction --> create_snapshot
    create_snapshot --> VmmSaveState
    create_snapshot --> snapshot_memory_to_file
    create_snapshot --> snapshot_state_to_file
```

**Sources:** [src/vmm/src/rpc_interface.rs:65-67](), [src/vmm/src/persist.rs:169-194](), [src/vmm/src/persist.rs:252-264](), [src/vmm/src/vmm_config/snapshot.rs:46-53]()

### Snapshot Types: Full vs Diff

Firecracker supports two snapshot types specified via `SnapshotType`:

| Type | Memory Contents | Requirement |
|------|----------------|-------------|
| `Full` | All guest memory pages | Default mode |
| `Diff` | Only dirty pages since last snapshot | `track_dirty_pages` must be enabled |

**Sources:** [src/vmm/src/vmm_config/snapshot.rs:14-21](), [src/vmm/src/persist.rs:189-193]()

For details, see [Snapshot Creation](#5.1).

---

## Snapshot Restoration Flow

Restoring a snapshot creates a new Firecracker process and rebuilds the microVM from serialized state. Firecracker performs basic sanity checks and CRC verification on the state file before loading [src/vmm/src/snapshot/mod.rs:182-206]().

### Restore Snapshot Execution Path

```mermaid
graph TB
    LoadSnapshotParams["LoadSnapshotParams [src/vmm/src/vmm_config/snapshot.rs:93]<br/>(snapshot_path, mem_backend, resume_vm)"]
    VmmAction["VmmAction::LoadSnapshot<br/>(rpc_interface.rs:98)"]
    
    subgraph "VMM Reconstruction Logic"
        restore_from_snapshot["restore_from_snapshot() [src/vmm/src/persist.rs:279]"]
        SnapshotLoad["Snapshot::load() [src/vmm/src/snapshot/mod.rs:182]"]
        build_microvm_from_snapshot["build_microvm_from_snapshot() [src/vmm/src/builder.rs:232]"]
        PersistRestore["Persist::restore() [src/vmm/src/snapshot/persist.rs]"]
    end
    
    LoadSnapshotParams --> VmmAction
    VmmAction --> restore_from_snapshot
    restore_from_snapshot --> SnapshotLoad
    restore_from_snapshot --> build_microvm_from_snapshot
    build_microvm_from_snapshot --> PersistRestore
```

**Sources:** [src/vmm/src/rpc_interface.rs:95-98](), [src/vmm/src/persist.rs:279-310](), [src/vmm/src/builder.rs:232-250](), [src/vmm/src/snapshot/mod.rs:182-206]()

For details, see [Snapshot Restoration](#5.2).

---

## Memory Backend Strategies

Firecracker supports two memory backend types for snapshot restoration, optimizing for different latency and resource requirements.

### Memory Backend Comparison

| Backend Type | Implementation | Runtime Semantics |
|-------------|----------------|-------------------|
| `File` | `MAP_PRIVATE` mmap | Standard file-backed mapping [src/vmm/src/vmm_config/snapshot.rs:30]() |
| `Uffd` | `userfaultfd` | On-demand page fetching from external handler [src/vmm/src/vmm_config/snapshot.rs:32]() |

**Sources:** [src/vmm/src/vmm_config/snapshot.rs:29-34](), [src/vmm/src/persist.rs:104-128]()

### Uffd Backend Architecture

The `Uffd` (userfaultfd) backend allows an external process to handle page faults.
- Firecracker connects to a Unix Domain Socket provided by the page fault handler [src/vmm/src/persist.rs:10-11]().
- The microVM state includes `GuestRegionUffdMapping` to help the handler locate memory contents [src/vmm/src/persist.rs:113-128]().

**Sources:** [src/vmm/src/persist.rs:17-18](), [src/vmm/src/persist.rs:113-128]()

For details, see [Memory Backends](#5.3).

---

## Versioning and Compatibility

Firecracker snapshots include version information to ensure the binary can safely deserialize the state [src/vmm/src/snapshot/mod.rs:74-80](). The format uses a `MAJOR.MINOR.PATCH` versioning scheme [src/vmm/src/snapshot/mod.rs:32]().

### Compatibility Constraints

- **Snapshot Version**: The current supported snapshot version is `11.0.0` [src/vmm/src/persist.rs:166]().
- **Magic ID**: Snapshots are architecture-specific, identified by a unique `SNAPSHOT_MAGIC_ID` for x86_64 (`0x0710_1984_8664_0000`) and aarch64 (`0x0710_1984_AAAA_0000`) [src/vmm/src/snapshot/mod.rs:40-44]().
- **CPU Templates**: To ensure cross-instance compatibility, CPU features should be normalized using CPU templates [src/vmm/src/persist.rs:57]().

For details, see [Cross-Instance and Cross-Kernel Compatibility](#5.4).

---

## Device State Persistence

All Firecracker devices implement the `Persist` trait, which defines the `State` type and `save`/`restore` methods [src/vmm/src/snapshot/mod.rs:38]().

### Restorable Device States
Firecracker persists the state of all virtualized components:
- **Virtio Devices**: Block, Net, Vsock, Balloon, Entropy, Pmem, and VirtioMem [src/vmm/src/device_manager/persist.rs:115-132]().
- **Platform Devices**: Serial (UART) and RTC [src/vmm/src/device_manager/persist.rs:180-187]().
- **ACPI Devices**: VMGenID and VmClock [src/vmm/src/device_manager/persist.rs:173-176]().

**Sources:** [src/vmm/src/device_manager/persist.rs:115-132](), [src/vmm/src/device_manager/persist.rs:189-206]()

---

