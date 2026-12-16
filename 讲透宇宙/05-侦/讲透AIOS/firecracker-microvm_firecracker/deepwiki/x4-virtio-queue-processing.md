<!-- source: DeepWiki mcp.deepwiki.com · repo firecracker-microvm/firecracker · extra page VirtIO Queue Processing · fetched 2026-11-16 -->

# VirtIO Queue Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/vmm/benches/block_request.rs](src/vmm/benches/block_request.rs)
- [src/vmm/benches/queue.rs](src/vmm/benches/queue.rs)
- [src/vmm/src/devices/virtio/block/virtio/io/async_io.rs](src/vmm/src/devices/virtio/block/virtio/io/async_io.rs)
- [src/vmm/src/devices/virtio/block/virtio/io/mod.rs](src/vmm/src/devices/virtio/block/virtio/io/mod.rs)
- [src/vmm/src/devices/virtio/block/virtio/io/sync_io.rs](src/vmm/src/devices/virtio/block/virtio/io/sync_io.rs)
- [src/vmm/src/devices/virtio/block/virtio/request.rs](src/vmm/src/devices/virtio/block/virtio/request.rs)
- [src/vmm/src/devices/virtio/iovec.rs](src/vmm/src/devices/virtio/iovec.rs)
- [src/vmm/src/devices/virtio/queue.rs](src/vmm/src/devices/virtio/queue.rs)
- [src/vmm/src/devices/virtio/vhost_user.rs](src/vmm/src/devices/virtio/vhost_user.rs)
- [src/vmm/src/devices/virtio/vsock/csm/connection.rs](src/vmm/src/devices/virtio/vsock/csm/connection.rs)
- [src/vmm/src/devices/virtio/vsock/csm/txbuf.rs](src/vmm/src/devices/virtio/vsock/csm/txbuf.rs)
- [src/vmm/src/devices/virtio/vsock/event_handler.rs](src/vmm/src/devices/virtio/vsock/event_handler.rs)
- [src/vmm/src/devices/virtio/vsock/mod.rs](src/vmm/src/devices/virtio/vsock/mod.rs)
- [src/vmm/src/devices/virtio/vsock/packet.rs](src/vmm/src/devices/virtio/vsock/packet.rs)
- [src/vmm/src/devices/virtio/vsock/test_utils.rs](src/vmm/src/devices/virtio/vsock/test_utils.rs)
- [src/vmm/src/devices/virtio/vsock/unix/muxer.rs](src/vmm/src/devices/virtio/vsock/unix/muxer.rs)
- [src/vmm/src/test_utils/mod.rs](src/vmm/src/test_utils/mod.rs)
- [src/vmm/src/vstate/memory.rs](src/vmm/src/vstate/memory.rs)

</details>



## Purpose and Scope

This document details the low-level mechanics of VirtIO queue processing in Firecracker, including queue structure, descriptor chains, available/used rings, and event notification mechanisms via `eventfd`. This covers how guest and host communicate through shared memory structures to transfer data for VirtIO devices using the `vmm` crate implementation.

For higher-level information about VirtIO device types and their configuration, see [VirtIO Device Framework](#4.3). For network-specific processing, see [Network Devices](#4.3.2). For block device I/O, see [Block Devices](#4.3.3).

---

## VirtIO Queue Architecture

VirtIO queues are the fundamental communication mechanism between the guest operating system and VirtIO devices in Firecracker. Each VirtIO device (net, block, vsock, balloon, etc.) uses one or more queues to transfer requests and responses. The queue is a shared memory structure that enables efficient, lock-free communication between guest and host.

### Queue Components

A VirtIO split virtqueue consists of three main memory structures defined in the `Queue` struct [src/vmm/src/devices/virtio/queue.rs:200-231]():

1.  **Descriptor Table**: An array of `Descriptor` structs [src/vmm/src/devices/virtio/queue.rs:66-71](), each pointing to a guest memory buffer.
2.  **Available Ring**: Written by the guest driver to indicate which descriptor chains are ready for processing.
3.  **Used Ring**: Written by the device (VMM) using `UsedElement` structs [src/vmm/src/devices/virtio/queue.rs:82-85]() to indicate which descriptor chains have been processed.

```mermaid
graph TB
    subgraph "GuestMemorySpace"
        DescTable["Descriptor Table<br/>[desc0, desc1, ..., descN]<br/>Each Descriptor: {addr, len, flags, next}"]
        AvailRing["Available Ring<br/>{flags, idx, ring[...]}"]
        UsedRing["Used Ring<br/>{flags, idx, ring[...]}"]
        
        Buffer1["Guest Buffer 1"]
        Buffer2["Guest Buffer 2"]
        BufferN["Guest Buffer N"]
    end
    
    subgraph "GuestDriver (vCPU Thread)"
        GuestWrite["1. Write Descriptor structs<br/>2. Update avail_idx<br/>3. Notify via MMIO write"]
    end
    
    subgraph "VMM (VMM Thread)"
        HostRead["1. Check AvailRing idx<br/>2. Process DescriptorChain<br/>3. Update UsedRing idx<br/>4. Inject VirtioInterrupt"]
    end
    
    GuestWrite -->|"Populate"| DescTable
    GuestWrite -->|"Update"| AvailRing
    DescTable -->|"Points to"| Buffer1
    DescTable -->|"Points to"| Buffer2
    DescTable -->|"Points to"| BufferN
    
    AvailRing -->|"References"| DescTable
    HostRead -->|"Read"| AvailRing
    HostRead -->|"Access via"| DescTable
    HostRead -->|"Update"| UsedRing
```

**Diagram: VirtIO Split Virtqueue Structure**

Sources: [src/vmm/src/devices/virtio/queue.rs:66-85](), [src/vmm/src/devices/virtio/queue.rs:200-231]()

---

## Descriptor Chains and I/O Vectors

### Descriptor Structure

Each descriptor in the descriptor table describes a single memory buffer. Descriptors can be chained together using the `VIRTQ_DESC_F_NEXT` flag [src/vmm/src/devices/virtio/queue.rs:16]() to represent a scatter-gather list for a single I/O operation. Firecracker represents these using the `DescriptorChain` struct [src/vmm/src/devices/virtio/queue.rs:92-113]().

A `Descriptor` contains:
*   **addr**: 64-bit guest physical address of the buffer [src/vmm/src/devices/virtio/queue.rs:67]().
*   **len**: 32-bit length of the buffer in bytes [src/vmm/src/devices/virtio/queue.rs:68]().
*   **flags**: 16-bit flags (NEXT, WRITE) [src/vmm/src/devices/virtio/queue.rs:69]().
*   **next**: 16-bit index of the next descriptor (if NEXT flag is set) [src/vmm/src/devices/virtio/queue.rs:70]().

### IoVec Abstractions

Firecracker provides safe wrappers for handling these descriptors to perform I/O:
*   `IoVecBuffer`: A wrapper of a `Vec<libc::iovec>` used for reading from guest memory [src/vmm/src/devices/virtio/iovec.rs:41-46]().
*   `IoVecBufferMut`: A specialized version for writing to guest memory [src/vmm/src/devices/virtio/iovec.rs:223-228]().
*   `IovDeque`: A ring buffer for `iovec` objects that ensures memory safety for `readv`/`writev` operations [src/vmm/src/devices/virtio/iovec.rs:14]().

```mermaid
graph LR
    subgraph "DescriptorTable"
        D0["Descriptor 0<br/>addr=0x1000<br/>len=4096<br/>flags=VIRTQ_DESC_F_NEXT<br/>next=5"]
        D5["Descriptor 5<br/>addr=0x2000<br/>len=8192<br/>flags=VIRTQ_DESC_F_NEXT+VIRTQ_DESC_F_WRITE<br/>next=12"]
        D12["Descriptor 12<br/>addr=0x3000<br/>len=4096<br/>flags=VIRTQ_DESC_F_WRITE<br/>next=N/A"]
    end
    
    D0 -->|"Chain link"| D5
    D5 -->|"Chain link"| D12
    
    subgraph "CodeEntities"
        DC["DescriptorChain"]
        IVB["IoVecBuffer"]
        IVBM["IoVecBufferMut"]
    end

    DC -.->|"head index"| D0
    IVB -.->|"load_descriptor_chain()"| DC
    IVBM -.->|"append_descriptor_chain()"| DC
```

**Diagram: Mapping Descriptor Chains to Code Entities**

Sources: [src/vmm/src/devices/virtio/queue.rs:92-113](), [src/vmm/src/devices/virtio/iovec.rs:58-92](), [src/vmm/src/devices/virtio/iovec.rs:239-273]()

---

## Available and Used Rings

### Ring Processing Flow

The interaction between the Guest Driver and the VMM follows the standard VirtIO split virtqueue protocol. The VMM pops descriptors using `Queue::pop()` [src/vmm/src/devices/virtio/queue.rs:276]() and adds them back to the used ring using `Queue::add_used()` [src/vmm/src/devices/virtio/queue.rs:326]().

```mermaid
sequenceDiagram
    participant GD as Guest Driver
    participant AR as Available Ring
    participant VMM as VMM Device Thread
    participant UR as Used Ring
    
    Note over GD: Prepare DescriptorChain
    GD->>AR: Write head index to ring[avail.idx % size]
    GD->>AR: Increment avail.idx (atomic fence)
    GD->>VMM: Kick via EventFd (ioeventfd)
    
    Note over VMM: Woken by EventManager
    VMM->>VMM: Queue::pop()
    VMM->>AR: Read avail_idx
    VMM->>AR: Read ring[last_avail_idx % size]
    Note over VMM: Device-specific processing
    
    VMM->>VMM: Queue::add_used(index, len)
    VMM->>UR: Write UsedElement to ring[used.idx % size]
    VMM->>UR: Increment used_idx (atomic fence)
    VMM->>GD: Inject VirtioInterrupt (irqfd)
```

**Diagram: Available and Used Ring Processing Flow**

Sources: [src/vmm/src/devices/virtio/queue.rs:276-350](), [src/vmm/src/devices/virtio/vhost_user.rs:17-18]()

---

## Event Notification

Firecracker uses `eventfd` for efficient signaling between the guest and host.

### ioeventfd (Guest-to-Host)

The guest notifies the VMM of new requests by writing to a notification register (e.g., in MMIO).
*   **Mechanism**: KVM intercepts the MMIO write and signals an `EventFd` [src/vmm/src/devices/virtio/vhost_user.rs:15]().
*   **Registration**: These events are registered with the `EventManager` during device activation [src/vmm/src/devices/virtio/vsock/event_handler.rs:138-167]().

### Event Handling in Code

VirtIO devices implement event handling in the VMM thread, often using data markers for epoll [src/vmm/src/devices/virtio/vsock/event_handler.rs:43-47]().

| Event Type | Handler Function | Logic |
| :--- | :--- | :--- |
| RX Queue Event | `handle_rxq_event` | Processes incoming packets/data [src/vmm/src/devices/virtio/vsock/event_handler.rs:49]() |
| TX Queue Event | `handle_txq_event` | Processes outgoing packets/data [src/vmm/src/devices/virtio/vsock/event_handler.rs:69]() |
| Event Queue Event | `handle_evq_event` | Processes device-specific events (e.g. transport reset) [src/vmm/src/devices/virtio/vsock/event_handler.rs:95]() |

Sources: [src/vmm/src/devices/virtio/vsock/event_handler.rs:49-120](), [src/vmm/src/devices/virtio/vhost_user.rs:118-128]()

---

## Example: Vsock Packet Processing

The `VsockPacketTx` and `VsockPacketRx` structs wrap descriptor chains to provide vsock-specific accessors.

1.  **Parsing**: The VMM calls `VsockPacketTx::parse()` to validate a descriptor chain from the guest [src/vmm/src/devices/virtio/vsock/packet.rs:218]().
2.  **Header Access**: The 44-byte `VsockPacketHeader` [src/vmm/src/devices/virtio/vsock/packet.rs:179]() is mirrored in hypervisor memory to minimize guest memory accesses.
3.  **Data Transfer**: Data is read from or written to the `IoVecBuffer` using `read_volatile_at` or `write_volatile_at` [src/vmm/src/devices/virtio/iovec.rs:168-201]().

```mermaid
graph TD
    subgraph "VsockLogic"
        Muxer["VsockMuxer"]
        Conn["VsockConnection"]
        Pkt["VsockPacketTx / VsockPacketRx"]
    end

    subgraph "VirtIOCore"
        Queue["Queue"]
        Chain["DescriptorChain"]
        Mem["GuestMemoryMmap"]
    end

    Muxer -->|"recv_pkt()"| Pkt
    Conn -->|"send_pkt()"| Pkt
    Pkt -->|"parse(mem, chain)"| Chain
    Chain -->|"belongs to"| Queue
    Pkt -->|"read/write"| Mem
```

**Diagram: Vsock Packet Processing Data Flow**

Sources: [src/vmm/src/devices/virtio/vsock/unix/muxer.rs:125-145](), [src/vmm/src/devices/virtio/vsock/packet.rs:189-216](), [src/vmm/src/devices/virtio/vsock/csm/connection.rs:108-126]()

---

## Key Implementation Entities

| Struct/Trait | Purpose | Location |
| :--- | :--- | :--- |
| `Queue` | Core VirtIO queue state and ring management. | [src/vmm/src/devices/virtio/queue.rs:200]() |
| `DescriptorChain` | Iterator over a chain of VirtIO descriptors. | [src/vmm/src/devices/virtio/queue.rs:92]() |
| `IoVecBuffer` | Safe abstraction for read-only guest buffers. | [src/vmm/src/devices/virtio/iovec.rs:41]() |
| `IoVecBufferMut` | Safe abstraction for writable guest buffers. | [src/vmm/src/devices/virtio/iovec.rs:223]() |
| `VsockPacketHeader` | C-packed representation of a vsock packet header. | [src/vmm/src/devices/virtio/vsock/packet.rs:50]() |
| `VhostUserHandleBackend` | Interface for vhost-user backend operations. | [src/vmm/src/devices/virtio/vhost_user.rs:64]() |

Sources: [src/vmm/src/devices/virtio/queue.rs](), [src/vmm/src/devices/virtio/iovec.rs](), [src/vmm/src/devices/virtio/vsock/packet.rs](), [src/vmm/src/devices/virtio/vhost_user.rs]()

---

