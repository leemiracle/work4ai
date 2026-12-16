<!-- source: DeepWiki mcp.deepwiki.com · repo firecracker-microvm/firecracker · extra page Block Devices · fetched 2026-11-16 -->

# Block Devices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [src/vmm/src/io_uring/mod.rs](src/vmm/src/io_uring/mod.rs)
- [src/vmm/src/io_uring/operation/cqe.rs](src/vmm/src/io_uring/operation/cqe.rs)
- [src/vmm/src/io_uring/operation/mod.rs](src/vmm/src/io_uring/operation/mod.rs)
- [src/vmm/src/io_uring/operation/sqe.rs](src/vmm/src/io_uring/operation/sqe.rs)
- [src/vmm/src/io_uring/probe.rs](src/vmm/src/io_uring/probe.rs)
- [src/vmm/src/io_uring/queue/completion.rs](src/vmm/src/io_uring/queue/completion.rs)
- [src/vmm/src/io_uring/queue/submission.rs](src/vmm/src/io_uring/queue/submission.rs)
- [src/vmm/src/io_uring/restriction.rs](src/vmm/src/io_uring/restriction.rs)
- [src/vmm/tests/devices.rs](src/vmm/tests/devices.rs)
- [src/vmm/tests/io_uring.rs](src/vmm/tests/io_uring.rs)
- [tests/framework/utils_drive.py](tests/framework/utils_drive.py)
- [tests/host_tools/cpu_load.py](tests/host_tools/cpu_load.py)
- [tests/host_tools/metrics.py](tests/host_tools/metrics.py)
- [tests/integration_tests/functional/test_drive_vhost_user.py](tests/integration_tests/functional/test_drive_vhost_user.py)
- [tests/integration_tests/functional/test_drive_virtio.py](tests/integration_tests/functional/test_drive_virtio.py)
- [tests/integration_tests/performance/test_vhost_user_metrics.py](tests/integration_tests/performance/test_vhost_user_metrics.py)

</details>



This document covers Firecracker's block device implementations, including both VirtIO and vhost-user variants. Block devices provide virtual storage to guest VMs through emulation of VirtIO block devices. For network device implementations, see [Network Devices](4.3.2), and for other VirtIO device types, see [Vsock and Other Devices](4.3.4).

## Block Device Architecture

Firecracker supports two types of block devices: native VirtIO block devices that handle I/O directly within the VMM process, and vhost-user block devices that delegate I/O operations to external backend processes. The `Block` enum [src/vmm/src/devices/virtio/block/device.rs:26-29]() serves as the common interface.

Firecracker recently added support for advanced VirtIO features including `VIRTIO_BLK_F_BLK_SIZE` and `VIRTIO_BLK_F_TOPOLOGY` [src/vmm/src/devices/virtio/block/virtio/device.rs:31-34](). These allow the guest to optimize I/O by understanding the physical and logical block characteristics of the host storage.

```mermaid
graph TB
    subgraph "Block Device Interface [src/vmm/src/devices/virtio/block/device.rs]"
        BlockEnum["Block enum"]
        BlockEnum -->|"Virtio variant"| VirtioBlock["VirtioBlock"]
        BlockEnum -->|"VhostUser variant"| VhostUserBlock["VhostUserBlock"]
    end
    
    subgraph "VirtIO Implementation [src/vmm/src/devices/virtio/block/virtio/device.rs]"
        VirtioBlock --> DiskProperties["DiskProperties"]
        VirtioBlock --> FileEngine["FileEngine"]
        VirtioBlock --> RateLimiter["RateLimiter"]
        DiskProperties --> HostFile["Host backing file"]
    end
    
    subgraph "Vhost-User Implementation [src/vmm/src/devices/virtio/block/vhost_user/device.rs]"  
        VhostUserBlock --> VhostHandle["VhostUserHandleImpl"]
        VhostUserBlock --> UnixSocket["Unix socket"]
        VhostHandle --> BackendProcess["External backend process"]
    end
    
    subgraph "Guest Interface [src/vmm/src/devices/virtio/queue.rs]"
        VirtioQueue["Queue"] --> BlockEnum
        GuestDriver["Guest block driver"] --> VirtioQueue
    end
```

Sources: [src/vmm/src/devices/virtio/block/device.rs:26-32](), [src/vmm/src/devices/virtio/block/virtio/device.rs:244-269](), [src/vmm/src/devices/virtio/block/vhost_user/device.rs:112-135](), [src/vmm/src/devices/virtio/queue.rs:199-215]()

## VirtIO Block Device Implementation

The `VirtioBlock` struct in [src/vmm/src/devices/virtio/block/virtio/device.rs]() implements native block device functionality. It handles I/O requests directly by reading from and writing to backing files on the host filesystem using a `FileEngine`.

### Core Structure

```mermaid
graph TB
    subgraph "VirtioBlock struct components [src/vmm/src/devices/virtio/block/virtio/device.rs]"
        VirtioBlock["VirtioBlock"]
        VirtioBlock --> id["id: String"]
        VirtioBlock --> DiskProps["disk: DiskProperties"]
        VirtioBlock --> ConfigSpace["config_space: ConfigSpace"]
        VirtioBlock --> Queues["queues: Vec<Queue>"]
        VirtioBlock --> QueueEvents["queue_evts: Vec<EventFd>"]
        VirtioBlock --> DevState["device_state: DeviceState"]
        VirtioBlock --> RateLimit["rate_limiter: RateLimiter"]
        
        DiskProps --> FilePath["file_path: String"]
        DiskProps --> FileEngine["file_engine: FileEngine"]
        DiskProps --> NSectors["nsectors: u64"]
        DiskProps --> ImageId["image_id: [u8; 20]"]
        
        ConfigSpace --> Capacity["capacity: u64"]
    end
```

Sources: [src/vmm/src/devices/virtio/block/virtio/device.rs:244-269](), [src/vmm/src/devices/virtio/block/virtio/device.rs:56-61](), [src/vmm/src/devices/virtio/block/virtio/device.rs:164-166]()

### File Engine Types

The block device supports two I/O processing modes through the `FileEngine` abstraction:

| Engine Type | Implementation | Use Case | Performance Characteristics |
|-------------|----------------|----------|----------------------------|
| `FileEngineType::Sync` | Blocking system calls | Default mode, stable | Simpler code path, thread blocking on I/O |
| `FileEngineType::Async` | `io_uring`-based | High-throughput scenarios | Non-blocking, kernel polling, higher CPU efficiency |

The engine type is specified via the `FileEngineType` enum [src/vmm/src/devices/virtio/block/virtio/device.rs:46-52]() and determines the execution path for operations like `read`, `write`, and `flush`. Firecracker ensures `io_uring` support by checking for required opcodes [src/vmm/src/io_uring/mod.rs:29]().

Sources: [src/vmm/src/devices/virtio/block/virtio/device.rs:46-52](), [src/vmm/src/io_uring/mod.rs:29]()

### Request Processing Flow

Block I/O requests are processed through `process_virtio_queues()`, which iterates over available descriptor chains [src/vmm/src/devices/virtio/block/virtio/device.rs:361-365]():

```mermaid
sequenceDiagram
    participant EventLoop as "EventManager"
    participant Device as "VirtioBlock"
    participant Queue as "Queue"
    participant RateLimit as "RateLimiter"
    participant FileEng as "FileEngine"
    participant Host as "Host File"
    
    EventLoop->>Device: process_virtio_queues()
    Device->>Queue: pop()
    Queue-->>Device: DescriptorChain
    
    Device->>Device: parse_request(mem, head)
    Note over Device: Creates VirtioBlockRequest
    
    Device->>RateLimit: consume(bytes, Ops/Bytes tokens)
    alt Rate limited
        RateLimit-->>Device: false
        Device->>Queue: undo_pop()
        Note over Device: Request left in queue
    else Tokens available
        RateLimit-->>Device: true
        Device->>FileEng: read()/write()/flush()
        
        alt FileEngine::Async
            FileEng->>Host: io_uring submit
            FileEng-->>Device: Submitted
        else FileEngine::Sync
            FileEng->>Host: pread/pwrite/fsync
            Host-->>FileEng: Immediate return
            FileEng-->>Device: Executed
        end
        
        Device->>Queue: add_used(index, bytes)
        Device->>Device: signal_used_queue()
    end
```

Sources: [src/vmm/src/devices/virtio/block/virtio/device.rs:361-420](), [src/vmm/src/devices/virtio/block/device.rs:83-88]()

## Live Updates and Configuration

Firecracker supports live updates to block devices via the `PATCH /drives` API endpoint. This allows changing the backing file or updating rate limiter settings without restarting the microVM.

### Update Disk Image
The `update_disk_image` method [src/vmm/src/devices/virtio/block/device.rs:53-60]() allows switching the host file backing a VirtIO block device. This triggers `DiskProperties::update` [src/vmm/src/devices/virtio/block/virtio/device.rs:112-128](), which opens the new file, validates its size, and updates the `FileEngine` to point to the new file descriptor.

### Block Caching Strategies
Caching is configured via `CacheType` [src/vmm/src/devices/virtio/block/vhost_user/device.rs:127]():
*   **Writeback**: Advertises `VIRTIO_BLK_F_FLUSH` [src/vmm/src/devices/virtio/block/vhost_user/device.rs:170](). The guest is responsible for sending flush requests to ensure data persistence.
*   **Unsafe**: Flushes from the guest are ignored or not advertised, improving performance at the risk of data loss on host failure.

Sources: [src/vmm/src/devices/virtio/block/device.rs:53-75](), [src/vmm/src/devices/virtio/block/virtio/device.rs:112-128](), [src/vmm/src/devices/virtio/block/vhost_user/device.rs:169-171]()

## Vhost-User Block Device Implementation  

The `VhostUserBlock` struct delegates I/O to external backends using the vhost-user protocol over a Unix socket. The implementation uses a `VhostUserHandleImpl` [src/vmm/src/devices/virtio/block/vhost_user/device.rs:132]() to manage the protocol frontend. Firecracker can interact with external backends like QEMU or Crosvm for vhost-user-blk [tests/framework/utils_drive.py:20-25]().

```mermaid
graph TB
    subgraph "VhostUserBlock Components [src/vmm/src/devices/virtio/block/vhost_user/device.rs]"
        VhostUserStruct["VhostUserBlockImpl"]
        VhostUserStruct --> VhostHandle["vu_handle: VhostUserHandleImpl"]
        VhostUserStruct --> DeviceQueues["queues: Vec<Queue>"]
        VhostUserStruct --> ConfigSpace["config_space: Vec<u8>"]
    end
    
    subgraph "Vhost-User Protocol [src/vmm/src/devices/virtio/vhost_user.rs]"
        VhostHandle --> Frontend["Frontend"]
        Frontend --> UnixSocket["Unix domain socket"]
    end
```

Sources: [src/vmm/src/devices/virtio/block/vhost_user/device.rs:112-135](), [src/vmm/src/devices/virtio/block/device.rs:28](), [tests/framework/utils_drive.py:20-25]()

## Device Hotplugging

Firecracker supports VirtIO device hotplugging and hot-unplugging. Block devices can be added after the VM has started or removed via `DELETE` requests. The `MmioTransport` [src/vmm/src/devices/virtio/transport/mmio.rs:53]() manages the interaction between the VMM and the guest driver for these events, including signaling interrupts for configuration changes via `VirtioInterruptType::Config` [src/vmm/src/devices/virtio/transport/mmio.rs:30]().

Sources: [src/vmm/src/devices/virtio/transport/mmio.rs:53-86](), [src/vmm/src/devices/virtio/device.rs:188-192](), [src/vmm/src/devices/virtio/transport/mmio.rs:30]()

## Persistence and Snapshots

Block devices support serialization for snapshot functionality. The `Block` enum implements `VirtioDevice`, which includes `prepare_save()` [src/vmm/src/devices/virtio/block/device.rs:224-229]().

| Device Type | Snapshot Support | State Tracked |
|-------------|------------------|---------------|
| `VirtioBlock` | Full | Queue state, `DiskProperties`, `RateLimiter` |
| `VhostUserBlock` | Partial | Protocol features, config space |

Sources: [src/vmm/src/devices/virtio/block/device.rs:210-216](), [src/vmm/src/devices/virtio/block/device.rs:224-230]()

---

