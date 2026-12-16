<!-- source: DeepWiki mcp.deepwiki.com · repo smol-machines/smolvm · page 6 Networking · fetched 2026-11-16 -->

# Networking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/smolvm-network/src/egress.rs](crates/smolvm-network/src/egress.rs)
- [crates/smolvm-network/src/lib.rs](crates/smolvm-network/src/lib.rs)
- [crates/smolvm-network/src/stack.rs](crates/smolvm-network/src/stack.rs)
- [crates/smolvm-network/src/tcp_relay.rs](crates/smolvm-network/src/tcp_relay.rs)
- [src/network/launch.rs](src/network/launch.rs)
- [src/network/mod.rs](src/network/mod.rs)

</details>



This page provides an overview of the `smolvm` networking subsystem, designed for low-latency microVM execution while maintaining strict isolation. It leverages **Transparent Socket Impersonation (TSI)** and a dedicated **virtio-net** runtime to bridge guest network traffic to the host [src/network/launch.rs:110-148](). This architecture supports egress filtering, DNS proxying for secure hostname resolution, and `virtiofs`-based host mounts.

### Network Architecture Overview

The networking subsystem operates across control and data planes, selecting between TSI and `smoltcp`-backed virtio-net via `plan_launch_network` [src/network/launch.rs:110-148]().

#### Host-Guest Network Components

| Component | Technology | Role |
| :--- | :--- | :--- |
| **Control Plane** | `AF_VSOCK` | RPC communication between `AgentClient` and `smolvm-agent`. |
| **Virtio-Net Runtime** | `smoltcp` | In-process userspace TCP/IP stack acting as a guest gateway [crates/smolvm-network/src/stack.rs:1-52](). |
| **TCP Relay** | Userspace Proxy | Relays guest TCP streams to host `TcpStream`s via `TcpRelayTable` [crates/smolvm-network/src/tcp_relay.rs:87-118](). |
| **UDP Relay** | Userspace NAT | Relays non-DNS UDP datagrams to host sockets [crates/smolvm-network/src/stack.rs:30-42](). |
| **Port Forwarding** | Host Listeners | Accepts host TCP/UDP connections for published ports and forwards them into guest flows [crates/smolvm-network/src/tcp_listeners.rs:62-75](). |

Sources: [src/network/launch.rs:110-148](), [crates/smolvm-network/src/stack.rs:1-52](), [crates/smolvm-network/src/tcp_relay.rs:87-118](), [crates/smolvm-network/src/tcp_listeners.rs:62-75]()

---

### Egress Filtering and DNS Proxy

`smolvm` provides fine-grained control over outbound network access using an `EgressPolicy` [crates/smolvm-network/src/egress.rs:92-122]() combined with host-side DNS interception and guest proxies.

For deep technical details on CIDR rules, hostname resolution, the `dns-filter.sock` Unix socket, and the host `dns_filter` listener, see **[Egress Filtering and DNS Proxy](#6.1)**.

Sources: [crates/smolvm-network/src/egress.rs:92-122]()

---

### Virtio-Net Stack and Port Forwarding

The `smolvm-network` crate provides a host-side `smoltcp` Ethernet stack that manages raw frames (`FrameStreamBridge`), terminates TCP connections (`TcpRelayTable`), handles ICMP traffic, and supports Kubernetes pod networking via `netns_tap` [crates/smolvm-network/src/lib.rs:60-77]().

For details on the frame-level transport, TCP/UDP relays, fabric routing, and port mapping via `PortMapping`, see **[Virtio-Net Stack and Port Forwarding](#6.2)**.

Sources: [crates/smolvm-network/src/lib.rs:60-77]()

---

### Code Entity Map: Networking Subsystem Architecture

The following diagram bridges the high-level network subsystems to their corresponding code components and file locations across the codebase.

**Networking Subsystem Code Entities**
```mermaid
graph TD
    subgraph "Launcher Planning"
        NLP["plan_launch_network\n(src/network/launch.rs)"] --> LNP["LaunchNetworkPlan\n(src/network/launch.rs)"]
    end

    subgraph "Host-Side Smoltcp Runtime"
        SNS["start_network_stack\n(crates/smolvm-network/src/stack.rs)"] --> TRT["TcpRelayTable\n(crates/smolvm-network/src/tcp_relay.rs)"]
        SNS --> TPL["TcpPortListeners\n(crates/smolvm-network/src/tcp_listeners.rs)"]
        SNS --> EP["EgressPolicy\n(crates/smolvm-network/src/egress.rs)"]
    end

    LNP -.->|VirtioNet| SNS
```

Sources: [src/network/launch.rs:71-87](), [crates/smolvm-network/src/stack.rs:1-52](), [crates/smolvm-network/src/tcp_relay.rs:87-118](), [crates/smolvm-network/src/tcp_listeners.rs:62-75](), [crates/smolvm-network/src/egress.rs:92-122]()

---

### Component Interaction: Virtio-Net Data Flow

The following sequence illustrates how guest network frames are processed by the host-side `smolvm-network` stack.

**Virtio-Net Data Flow Architecture**
```mermaid
graph TD
    subgraph "Guest Space"
        GA["Guest Application"] --> GK["Guest Linux Kernel"]
        GK --> VN["Virtio-Net NIC"]
    end

    subgraph "Host-Side Stack (smolvm-network)"
        FSB["FrameStreamBridge\n(crates/smolvm-network/src/frame_stream.rs)"] --> Q["NetworkFrameQueues\n(crates/smolvm-network/src/queues.rs)"]
        Q --> ST["start_network_stack\n(crates/smolvm-network/src/stack.rs)"]
        ST --> TR["TcpRelayTable\n(crates/smolvm-network/src/tcp_relay.rs)"]
        TR --> HS["Host TcpStream"]
    end

    VN <== "AF_UNIX Stream" ==> FSB
    HS <== "Host OS Network Stack" ==> EXT["External Network"]
```

Sources: [crates/smolvm-network/src/lib.rs:8-18](), [crates/smolvm-network/src/stack.rs:30-52](), [crates/smolvm-network/src/tcp_relay.rs:87-118]()

---
**Sources:**
- [src/network/launch.rs:71-148]()
- [crates/smolvm-network/src/lib.rs:1-77]()
- [crates/smolvm-network/src/stack.rs:1-52]()
- [crates/smolvm-network/src/tcp_relay.rs:87-118]()
- [crates/smolvm-network/src/tcp_listeners.rs:62-75]()
- [crates/smolvm-network/src/egress.rs:92-122]()

---

