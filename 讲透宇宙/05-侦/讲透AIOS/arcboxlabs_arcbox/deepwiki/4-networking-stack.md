<!-- source: DeepWiki mcp.deepwiki.com · repo arcboxlabs/arcbox · page 4 Networking Stack · fetched 2026-11-16 -->

# Networking Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/splicetcp/Cargo.toml](common/splicetcp/Cargo.toml)
- [common/splicetcp/README.md](common/splicetcp/README.md)
- [common/splicetcp/src/direct_rx.rs](common/splicetcp/src/direct_rx.rs)
- [common/splicetcp/src/tcp_bridge/fast_path.rs](common/splicetcp/src/tcp_bridge/fast_path.rs)
- [common/splicetcp/src/tcp_bridge/handshake.rs](common/splicetcp/src/tcp_bridge/handshake.rs)
- [common/splicetcp/src/tcp_bridge/mod.rs](common/splicetcp/src/tcp_bridge/mod.rs)
- [common/splicetcp/src/tcp_bridge/tests.rs](common/splicetcp/src/tcp_bridge/tests.rs)
- [virt/arcbox-net-inject/Cargo.toml](virt/arcbox-net-inject/Cargo.toml)
- [virt/arcbox-net-inject/src/inject.rs](virt/arcbox-net-inject/src/inject.rs)
- [virt/arcbox-net-inject/src/inline_conn.rs](virt/arcbox-net-inject/src/inline_conn.rs)
- [virt/arcbox-net/Cargo.toml](virt/arcbox-net/Cargo.toml)
- [virt/arcbox-net/src/darwin/mod.rs](virt/arcbox-net/src/darwin/mod.rs)
- [virt/arcbox-net/src/dns.rs](virt/arcbox-net/src/dns.rs)
- [virt/arcbox-net/src/dns/cache.rs](virt/arcbox-net/src/dns/cache.rs)
- [virt/arcbox-net/src/lib.rs](virt/arcbox-net/src/lib.rs)
- [virt/arcbox-net/src/timer_wheel.rs](virt/arcbox-net/src/timer_wheel.rs)
- [virt/arcbox-vmm/src/vmm/darwin_hv/inline_sink.rs](virt/arcbox-vmm/src/vmm/darwin_hv/inline_sink.rs)

</details>



ArcBox implements a high-performance, multi-layer networking stack designed to provide seamless connectivity for containers and sandboxes while maintaining isolation. On macOS (Darwin), ArcBox has evolved from a `smoltcp`-based model to a custom high-performance TCP shim (`splicetcp`) and a dedicated zero-copy injection thread (`arcbox-net-inject`), enabling fine-grained control over traffic, DNS interception, and port forwarding without requiring root privileges for the main datapath.

## System Architecture

The networking stack bridges the Guest VM's VirtIO network device to the host's network resources through a series of specialized components that prioritize throughput and low latency.

### Network Datapath Overview
The datapath follows a tiered approach to frame processing:
1.  **L2 Interface**: The Guest VM communicates via a `socketpair(2)` FD or a `vmnet` interface [virt/arcbox-net/src/darwin/mod.rs:10-13]().
2.  **Frame Classification**: The `TcpBridge` and classifier logic reads raw Ethernet frames and separates them into handshake requests, fast-path data, or auxiliary services (DHCP, DNS, UDP) [common/splicetcp/src/tcp_bridge/mod.rs:1-8]().
3.  **TCP Shim (splicetcp)**: Replaces full TCP stacks with a "handshake synthesizer" that promotes connections to a fast-path state once the 3-way handshake completes [common/splicetcp/src/tcp_bridge/mod.rs:3-8]().
4.  **Zero-Copy Injection**: The `RxInjectThread` reads directly from host TCP sockets into guest descriptor buffers, eliminating intermediate copies [virt/arcbox-net-inject/src/inject.rs:3-7]().

### Code Entity Map: Datapath Flow
The following diagram maps the logical flow of packets to the specific Rust structs and files responsible for processing them.

```mermaid
graph TD
    subgraph "Guest Space (Linux)"
        G_ETH["eth0 (VirtIO-Net)"]
    end

    subgraph "Host Space (macOS / arcbox-daemon)"
        FD["socketpair / vmnet"]
        
        subgraph "splicetcp (common/splicetcp)"
            TB["TcpBridge (mod.rs)"]
            HS["Handshake (handshake.rs)"]
            FP["FastPath (fast_path.rs)"]
        end

        subgraph "arcbox-net-inject"
            RI["RxInjectThread (inject.rs)"]
            IC["InlineConn (inline_conn.rs)"]
        end
        
        subgraph "Protocol Proxies"
            DF["DnsForwarder (dns.rs)"]
            DH["DhcpServer (dhcp.rs)"]
        end
    end

    G_ETH <--> FD
    FD -- "SYN" --> HS
    HS -- "Success" --> FP
    FP -- "Promote" --> IC
    RI -- "Direct Read" --> IC
    IC <--> H_TCP["Host TCP Stack"]
    
    FD -- "UDP:53" --> DF
    FD -- "UDP:67" --> DH
    
    DF <--> H_DNS["Host Resolver"]
```
Sources: [common/splicetcp/src/tcp_bridge/mod.rs:1-31](), [virt/arcbox-net-inject/src/inject.rs:1-12](), [virt/arcbox-net/src/dns.rs:1-8]()

## Key Components

### User-Space Network Datapath (arcbox-net & splicetcp)
The core engine utilizes a custom TCP shim to avoid the overhead of a full user-space stack like `smoltcp`.

*   **TCP Bridge**: Synthesizes SYN-ACK/ACK frames to complete handshakes with the guest kernel, then promotes the flow to `FastPathConn` [common/splicetcp/src/tcp_bridge/mod.rs:3-8]().
*   **Fast Path Intercept**: Monitors guest frames for ACKs and window updates to maintain flow control without re-implementing congestion control [common/splicetcp/src/tcp_bridge/fast_path.rs:77-120]().
*   **Inline Injection**: Promoted connections (`PromotedConn`) are handed to a dedicated thread that uses `readv` to pull data from the host socket directly into guest memory [virt/arcbox-net-inject/src/inject.rs:3-12](), [virt/arcbox-net-inject/src/inline_conn.rs:3-12]().

For details, see [User-Space Network Datapath (arcbox-net)](#4.1).

### Host Networking: DNS, Routes & Port Forwarding
This layer manages host-side visibility and name resolution.

*   **DNS Forwarding**: The `DnsForwarder` handles queries for `arcbox.local` and can detect system upstreams from `/etc/resolv.conf` [virt/arcbox-net/src/dns.rs:35-59](), [virt/arcbox-net/src/dns.rs:177-182]().
*   **Local Hosts Table**: A shared `LocalHostsTable` allows the daemon to register VM and container names that are immediately resolvable within the guest [virt/arcbox-net/src/dns.rs:248-251]().
*   **Port Forwarding**: Leverages `InboundListenerManager` (managed via `NetworkManager`) to listen on host interfaces and bridge traffic into the user-space datapath [virt/arcbox-net/src/lib.rs:134-142]().

For details, see [Host Networking: DNS, Routes & Port Forwarding](#4.2).

## Performance Features

| Feature | Implementation | Benefit |
| :--- | :--- | :--- |
| **Zero-Copy RX** | `RxInjectThread` | Host socket → Guest memory via 1 syscall and 1 copy [virt/arcbox-net-inject/src/inline_conn.rs:1-12](). |
| **TCP Fast-Path** | `TcpBridge` | Bypasses complex state machines for established flows [common/splicetcp/src/tcp_bridge/fast_path.rs:77-85](). |
| **IRQ Coalescing** | `COALESCE_TIMEOUT` | Batches guest interrupts (200µs) to reduce vCPU exits [virt/arcbox-net-inject/src/inject.rs:34-41](). |
| **GSO Offload** | `VIRTIO_NET_HDR_GSO_TCPV4` | Allows the guest to receive large (up to 64KB) segments [virt/arcbox-net-inject/src/inline_conn.rs:134-140](). |

### Datapath Promotion Entity Map
This diagram shows the transition of a connection from the slow-path (handshake) to the high-performance inline path.

```mermaid
graph TD
    subgraph "TcpBridge (common/splicetcp)"
        HS["HandshakeConn (handshake.rs)"]
        FP["FastPathConn (fast_path.rs)"]
        PC["PromotedConn (direct_rx.rs)"]
    end

    subgraph "arcbox-net-inject"
        IC["InlineConn (inline_conn.rs)"]
        RT["RxInjectThread (inject.rs)"]
    end

    HS -- "Handshake Complete" --> FP
    FP -- "Promotion Logic" --> PC
    PC -- "ConnSink::send_conn" --> IC
    IC -- "Managed by" --> RT
```
Sources: [common/splicetcp/src/tcp_bridge/handshake.rs:157-162](), [common/splicetcp/src/direct_rx.rs:63-109](), [virt/arcbox-net-inject/src/inject.rs:103-112]()

## Sub-pages
- [User-Space Network Datapath (arcbox-net)](#4.1)
- [Host Networking: DNS, Routes & Port Forwarding](#4.2)

---

