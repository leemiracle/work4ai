<!-- source: DeepWiki mcp.deepwiki.com · repo firecracker-microvm/firecracker · extra page Device Persistence · fetched 2026-11-16 -->

# Device Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/vmm/src/devices/virtio/balloon/mod.rs](src/vmm/src/devices/virtio/balloon/mod.rs)
- [src/vmm/src/devices/virtio/balloon/persist.rs](src/vmm/src/devices/virtio/balloon/persist.rs)
- [src/vmm/src/devices/virtio/block/mod.rs](src/vmm/src/devices/virtio/block/mod.rs)
- [src/vmm/src/devices/virtio/block/persist.rs](src/vmm/src/devices/virtio/block/persist.rs)
- [src/vmm/src/devices/virtio/block/virtio/persist.rs](src/vmm/src/devices/virtio/block/virtio/persist.rs)
- [src/vmm/src/devices/virtio/block/virtio/test_utils.rs](src/vmm/src/devices/virtio/block/virtio/test_utils.rs)
- [src/vmm/src/devices/virtio/iov_deque.rs](src/vmm/src/devices/virtio/iov_deque.rs)
- [src/vmm/src/devices/virtio/mod.rs](src/vmm/src/devices/virtio/mod.rs)
- [src/vmm/src/devices/virtio/net/persist.rs](src/vmm/src/devices/virtio/net/persist.rs)
- [src/vmm/src/devices/virtio/persist.rs](src/vmm/src/devices/virtio/persist.rs)
- [src/vmm/src/devices/virtio/rng/persist.rs](src/vmm/src/devices/virtio/rng/persist.rs)
- [src/vmm/src/devices/virtio/vsock/persist.rs](src/vmm/src/devices/virtio/vsock/persist.rs)
- [src/vmm/src/vmm_config/balloon.rs](src/vmm/src/vmm_config/balloon.rs)
- [src/vmm/src/vmm_config/vsock.rs](src/vmm/src/vmm_config/vsock.rs)

</details>



Device persistence enables Firecracker microVMs to save and restore the complete state of all virtual devices, supporting snapshot/restore operations for live migration, fast startup, and disaster recovery. This document describes the architecture and implementation of device state serialization/deserialization.

For information about the overall snapshot system including memory and vCPU state, see [Snapshot System](#5). For details about specific VirtIO device implementations, see [VirtIO Device Framework](#4.3).

## Overview

Device persistence in Firecracker is built around the `Persist` trait, which provides a generic interface for saving and restoring device state. Each virtual device implements this trait to serialize its configuration, runtime state, and queue state into a format that can be written to disk and later restored in a different Firecracker process.

**Key Characteristics:**
- **Serialization-based**: Uses binary serialization of state structures via the `bitcode` crate [src/vmm/src/devices/virtio/net/persist.rs:158-158]().
- **Type-safe**: Each device type has its own strongly-typed state structure (e.g., `NetState` [src/vmm/src/devices/virtio/net/persist.rs:36-45](), `BalloonState` [src/vmm/src/devices/virtio/balloon/persist.rs:99-106](), `VsockState` [src/vmm/src/devices/virtio/vsock/persist.rs:18-24](), `VirtioBlockState` [src/vmm/src/devices/virtio/block/virtio/persist.rs:55-66]()).
- **Transport-aware**: Captures both device-specific state and transport-specific state (e.g., `MmioTransportState` [src/vmm/src/devices/virtio/persist.rs:195-204]()).
- **Manager Integration**: The `DeviceManager` coordinates the persistence of both MMIO and legacy devices.

Sources: [src/vmm/src/devices/virtio/net/persist.rs:36-45](), [src/vmm/src/devices/virtio/balloon/persist.rs:99-106](), [src/vmm/src/devices/virtio/vsock/persist.rs:18-24](), [src/vmm/src/devices/virtio/persist.rs:195-204](), [src/vmm/src/devices/virtio/block/virtio/persist.rs:55-66]()

## The Persist Trait

The `Persist` trait is the core abstraction for device state management. It defines how a device transforms itself into a serializable `State` and how it is reconstructed using `ConstructorArgs` [src/vmm/src/devices/virtio/persist.rs:18-18]().

Title: Persist Trait and Implementations
```mermaid
classDiagram
    class Persist {
        <<trait>>
        +type State
        +type ConstructorArgs
        +type Error
        +save() State
        +restore(args, state) Result~Self, Error~
    }
    
    class Net {
        +save() NetState
        +restore(NetConstructorArgs, NetState)
    }
    
    class Balloon {
        +save() BalloonState
        +restore(BalloonConstructorArgs, BalloonState)
    }
    
    class Vsock {
        +save() VsockFrontendState
        +restore(VsockConstructorArgs, VsockFrontendState)
    }

    class VirtioBlock {
        +save() VirtioBlockState
        +restore(BlockConstructorArgs, VirtioBlockState)
    }

    Persist <|-- Net
    Persist <|-- Balloon
    Persist <|-- Vsock
    Persist <|-- VirtioBlock
```

**Trait Components:**
- `State`: Associated type defining the serializable state structure (must implement `Serialize` and `Deserialize`).
- `ConstructorArgs`: Arguments needed to reconstruct the device from state, typically including a pointer to guest memory (`GuestMemoryMmap`) [src/vmm/src/devices/virtio/net/persist.rs:49-54](), [src/vmm/src/devices/virtio/block/persist.rs:28-30]().
- `Error`: Device-specific error type for persistence operations (e.g., `NetPersistError` [src/vmm/src/devices/virtio/net/persist.rs:58-69]()).
- `save()`: Captures current device state into the `State` struct.
- `restore()`: Reconstructs the device instance from a saved state and constructor arguments.

Sources: [src/vmm/src/devices/virtio/net/persist.rs:49-54](), [src/vmm/src/devices/virtio/net/persist.rs:71-94](), [src/vmm/src/devices/virtio/balloon/persist.rs:115-137](), [src/vmm/src/devices/virtio/block/persist.rs:28-30](), [src/vmm/src/devices/virtio/persist.rs:69-72]()

## Device State Structures

### VirtioDeviceState
This structure encapsulates common VirtIO state across all device types [src/vmm/src/devices/virtio/persist.rs:118-129]():
- `device_type`: The `VirtioDeviceType` (Net, Block, etc.) [src/vmm/src/devices/virtio/persist.rs:120-120]().
- `avail_features` / `acked_features`: Feature negotiation bitmasks [src/vmm/src/devices/virtio/persist.rs:122-124]().
- `queues`: A `Vec<QueueState>` representing the descriptor rings and indices [src/vmm/src/devices/virtio/persist.rs:126-126]().
- `activated`: Boolean flag indicating if the device was running [src/vmm/src/devices/virtio/persist.rs:128-128]().

### QueueState
Persists the runtime state of a VirtIO queue [src/vmm/src/devices/virtio/persist.rs:34-58]():
- `max_size` and `size`: Ring capacities [src/vmm/src/devices/virtio/persist.rs:36-38]().
- `desc_table`, `avail_ring`, `used_ring`: Guest physical addresses [src/vmm/src/devices/virtio/persist.rs:45-51]().
- `next_avail`, `next_used`: Current indices in the rings [src/vmm/src/devices/virtio/persist.rs:53-54]().

Sources: [src/vmm/src/devices/virtio/persist.rs:34-58](), [src/vmm/src/devices/virtio/persist.rs:118-129]()

## Save and Restore Flows

Title: VirtIO Device Restoration Logic (Code Entity Space)
```mermaid
sequenceDiagram
    participant VMM as "VmmBuilder"
    participant VSTATE as "VirtioDeviceState"
    participant DEV as "Device::restore"
    participant QUEUE as "Queue::restore"
    participant MEM as "GuestMemoryMmap"

    Note over VMM, MEM: Restore process for VirtIO Device
    VMM->>VSTATE: "build_queues_checked(mem, type, num, size)"
    loop For each QueueState
        VSTATE->>QUEUE: "Queue::restore(args, queue_state)"
        QUEUE->>MEM: "initialize(mem) if activated"
        MEM-->>QUEUE: "Host Pointers (desc_table_ptr, etc)"
        QUEUE-->>VSTATE: "Restored Queue Instance"
    end
    VSTATE-->>DEV: "Vec<Queue>"
    DEV->>DEV: "Apply features and runtime state"
```

**Key Logic:**
- **Sanity Checking**: `build_queues_checked` verifies that the restored state matches expected device types and queue counts [src/vmm/src/devices/virtio/persist.rs:145-161]().
- **Memory Mapping**: During `Queue::restore`, if the device was activated, the guest physical addresses are translated into host virtual pointers using the `GuestMemoryMmap` [src/vmm/src/devices/virtio/persist.rs:109-111]().

Sources: [src/vmm/src/devices/virtio/persist.rs:88-114](), [src/vmm/src/devices/virtio/persist.rs:145-191]()

## Device-Specific Persistence Details

### Network Device (`Net`)
- **State Components**: Persists `id`, `tap_if_name`, and configuration space (MAC, MTU) [src/vmm/src/devices/virtio/net/persist.rs:77-88]().
- **Rate Limiters**: Captures the state of both RX and TX token buckets using `RateLimiterState` [src/vmm/src/devices/virtio/net/persist.rs:80-81]().
- **MMDS**: The `MmdsNetworkStackState` is persisted to maintain metadata service connectivity [src/vmm/src/devices/virtio/net/persist.rs:42-42]().

### Block Device (`VirtioBlock`)
- **File Engine**: Persists the I/O engine type (`Sync` or `Async`) as `FileEngineTypeState` [src/vmm/src/devices/virtio/block/virtio/persist.rs:25-33]().
- **Disk Topology**: Saves block size and physical topology information [src/vmm/src/devices/virtio/block/virtio/persist.rs:64-65]().
- **Caching**: Persists the `CacheType` (Unsafe or Writeback) [src/vmm/src/devices/virtio/block/virtio/persist.rs:58-58]().

### Balloon Device (`Balloon`)
- **Config Space**: Saves `num_pages` (target) and `actual_pages` [src/vmm/src/devices/virtio/balloon/persist.rs:21-24]().
- **Statistics**: Persists `BalloonStatsState`, covering memory metrics like swap, faults, and free memory [src/vmm/src/devices/virtio/balloon/persist.rs:29-46]().
- **Timer Restoration**: If statistics polling was active, the `stats_timer` is re-armed during restoration [src/vmm/src/devices/virtio/balloon/persist.rs:194-196]().

### Vsock Device
- **Backend Persistence**: `VsockUnixBackend` persists the `uds_path` and `local_port_last` [src/vmm/src/devices/virtio/vsock/persist.rs:41-46]().
- **RX Gate State**: Persists `pending_event_ack` to ensure the RX delivery gate state is maintained across snapshots [src/vmm/src/devices/virtio/vsock/persist.rs:36-36]().

Sources: [src/vmm/src/devices/virtio/net/persist.rs:76-89](), [src/vmm/src/devices/virtio/block/virtio/persist.rs:73-87](), [src/vmm/src/devices/virtio/balloon/persist.rs:120-132](), [src/vmm/src/devices/virtio/vsock/persist.rs:94-100]()

---

