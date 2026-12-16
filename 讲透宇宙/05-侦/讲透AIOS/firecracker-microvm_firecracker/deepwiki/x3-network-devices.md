<!-- source: DeepWiki mcp.deepwiki.com · repo firecracker-microvm/firecracker · extra page Network Devices · fetched 2026-11-16 -->

# Network Devices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resources/seccomp/aarch64-unknown-linux-musl.json](resources/seccomp/aarch64-unknown-linux-musl.json)
- [resources/seccomp/x86_64-unknown-linux-musl.json](resources/seccomp/x86_64-unknown-linux-musl.json)
- [src/vmm/src/devices/virtio/balloon/device.rs](src/vmm/src/devices/virtio/balloon/device.rs)
- [src/vmm/src/devices/virtio/block/device.rs](src/vmm/src/devices/virtio/block/device.rs)
- [src/vmm/src/devices/virtio/block/vhost_user/device.rs](src/vmm/src/devices/virtio/block/vhost_user/device.rs)
- [src/vmm/src/devices/virtio/block/virtio/device.rs](src/vmm/src/devices/virtio/block/virtio/device.rs)
- [src/vmm/src/devices/virtio/device.rs](src/vmm/src/devices/virtio/device.rs)
- [src/vmm/src/devices/virtio/mem/device.rs](src/vmm/src/devices/virtio/mem/device.rs)
- [src/vmm/src/devices/virtio/mem/persist.rs](src/vmm/src/devices/virtio/mem/persist.rs)
- [src/vmm/src/devices/virtio/net/device.rs](src/vmm/src/devices/virtio/net/device.rs)
- [src/vmm/src/devices/virtio/net/mod.rs](src/vmm/src/devices/virtio/net/mod.rs)
- [src/vmm/src/devices/virtio/net/tap.rs](src/vmm/src/devices/virtio/net/tap.rs)
- [src/vmm/src/devices/virtio/pmem/device.rs](src/vmm/src/devices/virtio/pmem/device.rs)
- [src/vmm/src/devices/virtio/pmem/persist.rs](src/vmm/src/devices/virtio/pmem/persist.rs)
- [src/vmm/src/devices/virtio/rng/device.rs](src/vmm/src/devices/virtio/rng/device.rs)
- [src/vmm/src/devices/virtio/transport/mmio.rs](src/vmm/src/devices/virtio/transport/mmio.rs)
- [src/vmm/src/devices/virtio/vsock/device.rs](src/vmm/src/devices/virtio/vsock/device.rs)
- [src/vmm/src/vmm_config/mod.rs](src/vmm/src/vmm_config/mod.rs)
- [src/vmm/src/vmm_config/net.rs](src/vmm/src/vmm_config/net.rs)

</details>



## Purpose and Scope

This document describes the `virtio-net` network device implementation in Firecracker, including its configuration, TAP backend integration, rate limiting mechanisms, and internal data flow. It details how Firecracker handles Ethernet frame exchange between the guest and the host, including MTU advertisement and RX/TX buffer management.

---

## Architecture Overview

Firecracker implements `virtio-net` devices using a TAP (network tunnel) backend on the host. Each network device connects the guest to a TAP interface, enabling Layer 2 Ethernet frame exchange. The implementation includes configurable rate limiters for both receive (RX) and transmit (TX) paths to prevent resource exhaustion and provide multi-tenant isolation.

### Network Device Architecture

```mermaid
graph TB
    subgraph "Guest VM"
        GuestDriver["virtio-net Driver"]
        GuestStack["Network Stack"]
    end
    
    subgraph "VMM Device Layer"
        NetDevice["Net Struct<br/>(src/vmm/src/devices/virtio/net/device.rs)"]
        RxRateLimiter["rx_rate_limiter<br/>(RateLimiter)"]
        TxRateLimiter["tx_rate_limiter<br/>(RateLimiter)"]
        VirtioQueue["VirtIO Queues<br/>(RX_INDEX, TX_INDEX)"]
        RxBuffers["RxBuffers<br/>(src/vmm/src/devices/virtio/net/device.rs)"]
    end
    
    subgraph "Host Backend"
        TapDevice["Tap Struct<br/>(src/vmm/src/devices/virtio/net/tap.rs)"]
        HostNetwork["Host TAP Interface"]
    end
    
    subgraph "Configuration"
        NetworkInterfaceConfig["NetworkInterfaceConfig<br/>iface_id, host_dev_name"]
        NetBuilder["NetBuilder<br/>build(), create_net()"]
    end
    
    GuestDriver --> VirtioQueue
    VirtioQueue --> RxBuffers
    RxBuffers --> NetDevice
    NetDevice --> RxRateLimiter
    NetDevice --> TxRateLimiter
    NetDevice --> TapDevice
    TapDevice --> HostNetwork
    
    NetworkInterfaceConfig --> NetBuilder
    NetBuilder --> NetDevice
    
    GuestStack --> GuestDriver
```

**Sources:** [src/vmm/src/vmm_config/net.rs:20-138](), [src/vmm/src/devices/virtio/net/device.rs:113-124](), [src/vmm/src/devices/virtio/net/tap.rs:115-151]()

---

## Configuration and MTU Advertisement

### NetworkInterfaceConfig

The `NetworkInterfaceConfig` structure represents the strongly typed equivalent of the JSON body from network interface related API requests [src/vmm/src/vmm_config/net.rs:18-20]().

| Field | Type | Description |
|-------|------|-------------|
| `iface_id` | `String` | Unique identifier for the network interface [src/vmm/src/vmm_config/net.rs:22](). |
| `host_dev_name` | `String` | Host level path (name) for the guest network interface [src/vmm/src/vmm_config/net.rs:24](). |
| `guest_mac` | `Option<MacAddr>` | MAC address visible to the guest [src/vmm/src/vmm_config/net.rs:26](). |
| `mtu` | `Option<u16>` | Maximum Transmission Unit to advertise to the guest [src/vmm/src/vmm_config/net.rs:28](). |
| `rx_rate_limiter` | `Option<RateLimiterConfig>` | Rate limiter for received packets [src/vmm/src/vmm_config/net.rs:30](). |
| `tx_rate_limiter` | `Option<RateLimiterConfig>` | Rate limiter for transmitted packets [src/vmm/src/vmm_config/net.rs:32](). |

**Sources:** [src/vmm/src/vmm_config/net.rs:18-33]()

### MTU Support

Firecracker supports MTU advertisement to the guest via the `VIRTIO_NET_F_MTU` feature flag [src/vmm/src/devices/virtio/net/device.rs:25](). The MTU value is stored in the `ConfigSpace` struct at offset 10 [src/vmm/src/devices/virtio/net/device.rs:97]().

```rust
#[repr(C)]
pub struct ConfigSpace {
    pub guest_mac: MacAddr,
    // Padding fields to match the virtio_net_config layout:
    _status: u16,
    _max_virtqueue_pairs: u16,
    pub mtu: u16, // offset 10: mtu (u16, advertised via VIRTIO_NET_F_MTU)
}
```
**Sources:** [src/vmm/src/devices/virtio/net/device.rs:89-98]()

---

## NetBuilder and Device Construction

The `NetBuilder` manages the list of network devices during the microVM configuration phase [src/vmm/src/vmm_config/net.rs:81-84]().

### Key Implementation Details

- **`NetBuilder::build()`**: Validates that the requested `guest_mac` is not already in use by another interface [src/vmm/src/vmm_config/net.rs:111-125](). If the `iface_id` matches an existing device, it replaces the old configuration [src/vmm/src/vmm_config/net.rs:128-134]().
- **`NetBuilder::create_net()`**: Instantiates the `Net` struct by calling `Net::new()`. This involves opening the TAP device on the host and initializing the `RateLimiter` instances [src/vmm/src/vmm_config/net.rs:144-166]().
- **Resource Uniqueness**: `NetBuilder` maintains a internal list of `Arc<Mutex<Net>>` to track built devices [src/vmm/src/vmm_config/net.rs:83]().

**Sources:** [src/vmm/src/vmm_config/net.rs:81-176]()

---

## Implementation Details: TAP and RxBuffers

### TAP Interface Management

The `Tap` struct provides an abstraction over the Linux TAP interface. It uses the `TUNSETIFF` ioctl to create or open a named interface and enables `IFF_VNET_HDR` to allow passing VirtIO network headers between the kernel and Firecracker [src/vmm/src/devices/virtio/net/tap.rs:137-144]().

- **Header Management**: Network devices use `virtio_net_hdr_v1` [src/vmm/src/devices/virtio/net/device.rs:25](). The length is determined by `vnet_hdr_len()` [src/vmm/src/devices/virtio/net/device.rs:52-54]().
- **I/O Operations**: Data transfer uses `libc::writev` for TX and `libc::readv` for RX to avoid unnecessary memory copies [src/vmm/src/devices/virtio/net/tap.rs:184-210]().

### RX Buffer Management

The `RxBuffers` struct maintains the map of guest-provided memory for receiving frames [src/vmm/src/devices/virtio/net/device.rs:113-124]().

- **`add_buffer()`**: Appends a new `DescriptorChain` from the guest's RX queue to the internal `iovec` [src/vmm/src/devices/virtio/net/device.rs:152-165](). It verifies that the buffer size is sufficient [src/vmm/src/devices/virtio/net/device.rs:159-162]().
- **`mark_used()`**: Updates the used ring of the VirtIO queue after data has been written into the buffers, indicating to the guest that new packets are available [src/vmm/src/devices/virtio/net/device.rs:180-191]().

**Sources:** [src/vmm/src/devices/virtio/net/device.rs:113-191](), [src/vmm/src/devices/virtio/net/tap.rs:115-210]()

---

## Rate Limiting Mechanism

Network devices support independent rate limiting for RX and TX paths using a token bucket algorithm provided by the `RateLimiter` crate [src/vmm/src/devices/virtio/net/device.rs:45]().

### I/O Throttling Flow

```mermaid
sequenceDiagram
    participant Tap as "Host TAP"
    participant Net as "Net Device"
    participant RL as "RateLimiter"
    participant Queue as "VirtIO Queue"

    Note over Net,RL: RX Path Example
    Tap->>Net: Packet Available
    Net->>RL: consume(bytes, ops)
    alt Budget Available
        RL-->>Net: Allowed
        Net->>Queue: Push to Guest
    else Throttled
        RL-->>Net: Denied
        Net->>Net: Register TimerFd
        Note right of Net: Stop processing until refill
    end
```

The `RateLimiter` consumes tokens for both the number of operations (`TokenType::Ops`) and the number of bytes (`TokenType::Bytes`) [src/vmm/src/devices/virtio/rng/device.rs:101-110](). If a request exceeds the current budget, the device stops processing the queue and sets a `TimerFd` to wake up once the bucket has refilled.

**Sources:** [src/vmm/src/devices/virtio/net/device.rs:45](), [src/vmm/src/vmm_config/net.rs:30-32](), [src/vmm/src/devices/virtio/rng/device.rs:101-110]()

---

## Seccomp Filtering

The network device requires specific system calls to interact with the host TAP backend. These are strictly enforced by the VMM seccomp filters.

| Syscall | Purpose |
|---------|---------|
| `readv` | Reading multiple descriptors from TAP into guest memory [resources/seccomp/x86_64-unknown-linux-musl.json:39-41]() |
| `writev` | Writing guest descriptor chains to the TAP device [resources/seccomp/x86_64-unknown-linux-musl.json:35-37]() |

**Sources:** [resources/seccomp/x86_64-unknown-linux-musl.json:35-41](), [resources/seccomp/aarch64-unknown-linux-musl.json:35-41]()

---

