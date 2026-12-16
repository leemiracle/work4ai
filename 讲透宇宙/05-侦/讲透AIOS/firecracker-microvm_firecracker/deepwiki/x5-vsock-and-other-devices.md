<!-- source: DeepWiki mcp.deepwiki.com · repo firecracker-microvm/firecracker · extra page Vsock and Other Devices · fetched 2026-11-16 -->

# Vsock and Other Devices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/memory-hotplug.md](docs/memory-hotplug.md)
- [src/firecracker/src/api_server/request/hotplug/memory.rs](src/firecracker/src/api_server/request/hotplug/memory.rs)
- [src/vmm/src/devices/legacy/rtc_pl031.rs](src/vmm/src/devices/legacy/rtc_pl031.rs)
- [src/vmm/src/devices/legacy/serial.rs](src/vmm/src/devices/legacy/serial.rs)
- [src/vmm/src/devices/virtio/balloon/device.rs](src/vmm/src/devices/virtio/balloon/device.rs)
- [src/vmm/src/devices/virtio/block/device.rs](src/vmm/src/devices/virtio/block/device.rs)
- [src/vmm/src/devices/virtio/block/vhost_user/device.rs](src/vmm/src/devices/virtio/block/vhost_user/device.rs)
- [src/vmm/src/devices/virtio/block/virtio/device.rs](src/vmm/src/devices/virtio/block/virtio/device.rs)
- [src/vmm/src/devices/virtio/device.rs](src/vmm/src/devices/virtio/device.rs)
- [src/vmm/src/devices/virtio/iovec.rs](src/vmm/src/devices/virtio/iovec.rs)
- [src/vmm/src/devices/virtio/mem/device.rs](src/vmm/src/devices/virtio/mem/device.rs)
- [src/vmm/src/devices/virtio/mem/metrics.rs](src/vmm/src/devices/virtio/mem/metrics.rs)
- [src/vmm/src/devices/virtio/mem/mod.rs](src/vmm/src/devices/virtio/mem/mod.rs)
- [src/vmm/src/devices/virtio/mem/persist.rs](src/vmm/src/devices/virtio/mem/persist.rs)
- [src/vmm/src/devices/virtio/mem/request.rs](src/vmm/src/devices/virtio/mem/request.rs)
- [src/vmm/src/devices/virtio/net/device.rs](src/vmm/src/devices/virtio/net/device.rs)
- [src/vmm/src/devices/virtio/pmem/device.rs](src/vmm/src/devices/virtio/pmem/device.rs)
- [src/vmm/src/devices/virtio/pmem/persist.rs](src/vmm/src/devices/virtio/pmem/persist.rs)
- [src/vmm/src/devices/virtio/rng/device.rs](src/vmm/src/devices/virtio/rng/device.rs)
- [src/vmm/src/devices/virtio/transport/mmio.rs](src/vmm/src/devices/virtio/transport/mmio.rs)
- [src/vmm/src/devices/virtio/vsock/csm/connection.rs](src/vmm/src/devices/virtio/vsock/csm/connection.rs)
- [src/vmm/src/devices/virtio/vsock/csm/txbuf.rs](src/vmm/src/devices/virtio/vsock/csm/txbuf.rs)
- [src/vmm/src/devices/virtio/vsock/device.rs](src/vmm/src/devices/virtio/vsock/device.rs)
- [src/vmm/src/devices/virtio/vsock/event_handler.rs](src/vmm/src/devices/virtio/vsock/event_handler.rs)
- [src/vmm/src/devices/virtio/vsock/mod.rs](src/vmm/src/devices/virtio/vsock/mod.rs)
- [src/vmm/src/devices/virtio/vsock/packet.rs](src/vmm/src/devices/virtio/vsock/packet.rs)
- [src/vmm/src/devices/virtio/vsock/test_utils.rs](src/vmm/src/devices/virtio/vsock/test_utils.rs)
- [src/vmm/src/devices/virtio/vsock/unix/muxer.rs](src/vmm/src/devices/virtio/vsock/unix/muxer.rs)
- [src/vmm/src/utils/mod.rs](src/vmm/src/utils/mod.rs)
- [src/vmm/src/vmm_config/memory_hotplug.rs](src/vmm/src/vmm_config/memory_hotplug.rs)
- [tests/host_tools/vmclock-abi.h](tests/host_tools/vmclock-abi.h)
- [tests/host_tools/vmclock.c](tests/host_tools/vmclock.c)
- [tests/integration_tests/functional/test_vmclock.py](tests/integration_tests/functional/test_vmclock.py)

</details>



## Purpose and Scope

This page documents the Vsock device, Balloon device, Memory Hotplug (`virtio-mem`), Entropy (RNG) device, Persistent Memory (`virtio-pmem`), and legacy devices implemented in Firecracker. For network devices, see [Network Devices](4.3.2). For block devices, see [Block Devices](4.3.3). For general VirtIO framework concepts, see [VirtIO Device Framework](4.3).

This page covers:
- **Vsock device**: AF_VSOCK communication between guest and host via Unix domain sockets, including throughput optimizations and UDS path overriding.
- **Balloon device**: Dynamic memory reclamation from the guest via PFN reporting.
- **Virtio-mem**: Memory hotplugging and resizing support using KVM memory slots.
- **Entropy (RNG) device**: Cryptographically secure random data for guests with rate limiting.
- **Virtio-pmem**: Persistent memory support with rate limiting and RAII-based memory slot management.
- **Legacy Devices**: Serial (UART) with rate limiting and i8042 (keyboard controller).
- **ACPI Devices**: VMGenID and VMClock for guest time and state management.
- **Virtio Reset**: Support for `VIRTIO_F_VERSION_1` compliant device resets.

---

## Vsock Device

### Overview

The Vsock device bridges guest `AF_VSOCK` sockets to host `AF_UNIX` sockets. It implements the `virtio-vsock` specification to enable high-performance communication between the microVM and host processes.

**Device ID**: `VSOCK_DEV_ID = "vsock"` [src/vmm/src/devices/virtio/vsock/mod.rs:41]()  
**Queues**: 
- `RXQ_INDEX = 0`: Host-to-guest data [src/vmm/src/devices/virtio/vsock/device.rs:44]()
- `TXQ_INDEX = 1`: Guest-to-host data [src/vmm/src/devices/virtio/vsock/device.rs:45]()
- `EVQ_INDEX = 2`: Event notifications [src/vmm/src/devices/virtio/vsock/device.rs:46]()

### Architecture and Data Flow

The `Vsock` device relies on a `VsockBackend` (typically `VsockUnixBackend`) to handle the host-side Unix Domain Sockets (UDS). The `VsockMuxer` within the backend handles the mapping between CID/Port pairs and host FDs.

**Vsock Code Entity Space**
```mermaid
graph TB
    subgraph "Vsock[B]" ["Vsock<B: VsockBackend>"]
        BACKEND["backend: B (VsockUnixBackend)"]
        QUEUES["queues: Vec<VirtQueue>"]
        EVT_FD["activate_evt: EventFd"]
        RX_PKT["rx_packet: VsockPacketRx"]
        TX_PKT["tx_packet: VsockPacketTx"]
    end

    subgraph "VsockUnixBackend" ["VsockUnixBackend"]
        MUXER["muxer: VsockMuxer"]
    end

    subgraph "VsockMuxer" ["VsockMuxer"]
        CONN_MAP["conn_map: HashMap<ConnMapKey, MuxerConnection>"]
        RX_Q["rxq: MuxerRxQ"]
        LISTENER_MAP["listener_map: HashMap<RawFd, EpollListener>"]
    end

    subgraph "Packet Handling" ["Vsock Packet Objects"]
        VP_TX["VsockPacketTx"]
        VP_RX["VsockPacketRx"]
    end

    BACKEND --> MUXER
    MUXER --> CONN_MAP
    MUXER --> RX_Q
    MUXER --> LISTENER_MAP
    VP_TX -- "parse()" --> BACKEND
    BACKEND -- "recv_pkt()" --> VP_RX
```
Sources: [src/vmm/src/devices/virtio/vsock/device.rs:62-82](), [src/vmm/src/devices/virtio/vsock/packet.rs:189-197](), [src/vmm/src/devices/virtio/vsock/unix/muxer.rs:84-117]()

### Multiplexing and Connection State
The `VsockMuxer` manages multiple concurrent connections using a `ConnMapKey` (local_port, peer_port) [src/vmm/src/devices/virtio/vsock/unix/muxer.rs:53-57](). It uses a nested epoll loop to route events between the host Unix sockets and the VirtIO queues. Host-initiated connections are accepted via a `UnixListener` [src/vmm/src/devices/virtio/vsock/unix/muxer.rs:98-99]().

**Key Functions**:
- `Vsock::process_rx()`: Fetches data from the backend into `VsockPacketRx` and places it into guest RX buffers. It includes an optimization that drains the backend stream as much as possible to fill guest buffers [src/vmm/src/devices/virtio/vsock/device.rs:160-207]().
- `Vsock::process_tx()`: Iterates through the TX queue, parses `VsockPacketTx` from guest memory, and forwards it to the backend [src/vmm/src/devices/virtio/vsock/device.rs:209-259]().
- `VsockPacketTx::parse()`: Validates descriptor chains and populates the header [src/vmm/src/devices/virtio/vsock/packet.rs:212-250]().
- `handle_txq_event()`: Triggered by the EventManager when the guest writes to the TX queue [src/vmm/src/devices/virtio/vsock/event_handler.rs:69-93]().

### Snapshot Restore and UDS Path Overriding
On snapshot restore, the `Vsock` device state is restored. Firecracker supports persisting the vsock configuration and state, including the backend's UDS path. During restoration, the UDS path can be updated to reflect the new environment on the host [src/vmm/src/devices/virtio/vsock/persist.rs:1-100](). To ensure correctness after pause/resume, the device includes a fix for the RX path to correctly resume processing pending packets [src/vmm/src/devices/virtio/vsock/device.rs:160-164]().

---

## Balloon Device

### Overview
The VirtIO balloon device allows the VMM to reclaim memory from the guest (inflation) or return it (deflation). It works by having the guest driver allocate pages and provide their addresses to the VMM.

**Queue Indices**:
- `INFLATE_INDEX = 0` [src/vmm/src/devices/virtio/balloon/mod.rs:18]()
- `DEFLATE_INDEX = 1` [src/vmm/src/devices/virtio/balloon/mod.rs:19]()
- `STATS_INDEX = 2` [src/vmm/src/devices/virtio/balloon/mod.rs:20]()

### Implementation Details
When the balloon inflates, the VMM receives Page Frame Numbers (PFNs) from the guest via the inflate queue. Firecracker uses `madvise(MADV_DONTNEED)` on the corresponding host memory to release the physical pages back to the host OS. The device supports `deflate_on_oom`, allowing the guest to reclaim ballooned memory under pressure [src/vmm/src/devices/virtio/balloon/device.rs:133-140]().

**Key Functions**:
- `Balloon::process_stats()`: Updates memory statistics if `VIRTIO_BALLOON_F_STATS_VQ` is enabled. Firecracker caps the stats descriptor length to `MAX_STATS_DESC_LEN` (calculated from `MAX_STATS_TAGS = 256`) to prevent unbounded iteration [src/vmm/src/devices/virtio/balloon/device.rs:47-51]().
- `compact_page_frame_numbers()`: Optimizes memory operations by grouping contiguous PFNs [src/vmm/src/devices/virtio/balloon/util.rs:16]().

Sources: [src/vmm/src/devices/virtio/balloon/device.rs:67-71](), [src/vmm/src/devices/virtio/balloon/device.rs:149-185]()

---

## Memory Hotplug (Virtio-mem)

### Overview
`virtio-mem` provides a flexible memory hotplug mechanism. It manages a large guest memory region divided into small blocks that can be plugged/unplugged dynamically.

**Device Structure**: `VirtioMem` [src/vmm/src/devices/virtio/mem/device.rs:78-95]()  
**State Tracking**: Uses a `BitVec` named `plugged_blocks` to track which memory segments are currently available to the guest [src/vmm/src/devices/virtio/mem/device.rs:93]().

### Request Processing
The guest sends requests via the `MEM_QUEUE` (index 0). Supported requests include `PLUG`, `UNPLUG`, and `UNPLUG ALL`. Firecracker updates the KVM memory slots dynamically to reflect the plugged state [src/vmm/src/devices/virtio/mem/device.rs:22-26]().

**Virtio-mem Interaction**
```mermaid
sequenceDiagram
    participant Guest as Guest Virtio-mem Driver
    participant VMM as VirtioMem Device
    participant KVM as KVM Kernel Module

    Guest->>VMM: VIRTIO_MEM_REQ_PLUG (Range)
    Note over VMM: Update plugged_blocks BitVec
    VMM->>KVM: KVM_SET_USER_MEMORY_REGION (Update Slot)
    VMM-->>Guest: VIRTIO_MEM_RESP_ACK
```
Sources: [src/vmm/src/devices/virtio/mem/device.rs:113-140](), [src/vmm/src/devices/virtio/mem/request.rs:10-50]()

---

## Entropy Device (Virtio-rng)

### Overview
The `Entropy` device provides high-quality random numbers to the guest, sourced from the host's entropy pool using `aws_lc_rs::rand`.

**Implementation**: The device fills guest-provided buffers with random bytes. To keep host memory usage bounded, it caps the per-request allocation to `MAX_ENTROPY_BYTES` (64 KiB) [src/vmm/src/devices/virtio/rng/device.rs:35]().
**Rate Limiting**: It includes a `RateLimiter` to prevent a guest from exhausting host entropy or consuming excessive CPU [src/vmm/src/devices/virtio/rng/device.rs:62]().

**Key Function**:
- `Entropy::process_entropy_queue()`: Pops descriptors, applies rate limiting, and calls `handle_one()` to fill buffers [src/vmm/src/devices/virtio/rng/device.rs:139-178]().

Sources: [src/vmm/src/devices/virtio/rng/device.rs:50-65](), [src/vmm/src/devices/virtio/rng/device.rs:118-137]()

---

## Persistent Memory (Virtio-pmem)

### Overview
`VirtioPmem` provides a memory-mapped file to the guest as a persistent memory device.

**Device Structure**: `Pmem` [src/vmm/src/devices/virtio/pmem/device.rs:211-228]()  
**Mechanism**: The host file is mmap'd into the guest's physical address space via `PmemMmap` [src/vmm/src/devices/virtio/pmem/device.rs:172-176](). The guest uses the virtio-pmem protocol primarily for flush operations (`VIRTIO_PMEM_REQ_TYPE_FLUSH`) to ensure data persistence [src/vmm/src/devices/virtio/pmem/device.rs:66]().

**Memory Mapping and RAII**:
- `GuestPmemRegion`: RAII wrapper for guest address allocation in the `past_mmio64` range [src/vmm/src/devices/virtio/pmem/device.rs:84-88]().
- `KvmMemSlot`: RAII wrapper that manages the KVM user memory region for the pmem device via `set_user_memory_region` [src/vmm/src/devices/virtio/pmem/device.rs:126-155]().
- `RateLimiter`: Throttles flush requests to prevent I/O storms [src/vmm/src/devices/virtio/pmem/device.rs:225]().

Sources: [src/vmm/src/devices/virtio/pmem/device.rs:91-104](), [src/vmm/src/devices/virtio/pmem/device.rs:132-154]()

---

## ACPI Devices (VMGenID and VMClock)

### VMGenID
The VM Generation ID device provides a unique 128-bit identifier to the guest. This ID changes whenever the VM is restored from a snapshot, allowing the guest to detect "time-travel" or cloning events.

### VMClock
The `VmClock` device provides the guest with precise host clock information (UTC, TAI, Leap Seconds), helping to mitigate clock drift after a VM is paused or restored. It is implemented as an ACPI device and verified via functional tests [tests/integration_tests/functional/test_vmclock.py:1-50]().

---

## Legacy Devices

### Serial (UART)
Implements a standard 16550A UART.
- **Implementation**: `SerialWrapper` wraps the `vm_superio::Serial` implementation [src/vmm/src/devices/legacy/serial.rs:190-195]().
- **Rate Limiting**: Supports bandwidth throttling for serial output via `TokenBucket` to prevent log flooding [src/vmm/src/devices/legacy/serial.rs:138-142]().

### Keyboard Controller (i8042)
Minimal i8042 device used primarily for guest-initiated resets via the reset register [src/vmm/src/devices/legacy/i8042.rs:16]().

---

## Virtio Device Reset Support

Firecracker supports the standard VirtIO device reset mechanism. When a driver writes 0 to the `DeviceStatus` register, the transport calls the `VirtioDevice::reset()` method [src/vmm/src/devices/virtio/transport/mmio.rs:183-187]().

**Reset Logic**:
1. The transport calls `VirtioDevice::reset()`.
2. The device implementation (e.g., `Block`, `Net`, `Vsock`) performs backend-specific cleanup.
3. If successful, the transport resets its internal state (features, queues) [src/vmm/src/devices/virtio/transport/mmio.rs:144-156]().

---

## Helper Structures: IoVecBuffer

VirtIO devices use `IoVecBuffer` and `IoVecBufferMut` to manage scattered guest memory buffers efficiently without unnecessary copying.

- `IoVecBuffer`: A wrapper around `Vec<libc::iovec>` used for `readv`/`writev` [src/vmm/src/devices/virtio/iovec.rs:41-46]().
- `load_descriptor_chain()`: Populates the `iovec` array from a VirtIO `DescriptorChain` by mapping guest addresses to host pointers using `get_slice` and `ptr_guard_mut` [src/vmm/src/devices/virtio/iovec.rs:58-92]().
- `IoVecBufferMut`: Similar to `IoVecBuffer` but for writable guest memory, used extensively in `RxBuffers` for networking [src/vmm/src/devices/virtio/net/device.rs:112-123]().

Sources: [src/vmm/src/devices/virtio/iovec.rs:19-32](), [src/vmm/src/devices/virtio/vsock/packet.rs:189-197]()

---

