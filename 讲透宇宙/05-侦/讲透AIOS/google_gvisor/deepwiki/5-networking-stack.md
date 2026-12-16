<!-- source: DeepWiki mcp.deepwiki.com · repo google/gvisor · page 5 Networking Stack · fetched 2026-11-16 -->

# Networking Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/sentry/socket/netstack/netstack.go](pkg/sentry/socket/netstack/netstack.go)
- [pkg/tcpip/checker/checker.go](pkg/tcpip/checker/checker.go)
- [pkg/tcpip/network/arp/arp.go](pkg/tcpip/network/arp/arp.go)
- [pkg/tcpip/network/arp/arp_test.go](pkg/tcpip/network/arp/arp_test.go)
- [pkg/tcpip/network/ip_test.go](pkg/tcpip/network/ip_test.go)
- [pkg/tcpip/network/ipv4/BUILD](pkg/tcpip/network/ipv4/BUILD)
- [pkg/tcpip/network/ipv4/icmp.go](pkg/tcpip/network/ipv4/icmp.go)
- [pkg/tcpip/network/ipv4/ipv4.go](pkg/tcpip/network/ipv4/ipv4.go)
- [pkg/tcpip/network/ipv4/ipv4_test.go](pkg/tcpip/network/ipv4/ipv4_test.go)
- [pkg/tcpip/network/ipv6/BUILD](pkg/tcpip/network/ipv6/BUILD)
- [pkg/tcpip/network/ipv6/icmp.go](pkg/tcpip/network/ipv6/icmp.go)
- [pkg/tcpip/network/ipv6/icmp_test.go](pkg/tcpip/network/ipv6/icmp_test.go)
- [pkg/tcpip/network/ipv6/ipv6.go](pkg/tcpip/network/ipv6/ipv6.go)
- [pkg/tcpip/network/ipv6/ipv6_test.go](pkg/tcpip/network/ipv6/ipv6_test.go)
- [pkg/tcpip/network/ipv6/ndp.go](pkg/tcpip/network/ipv6/ndp.go)
- [pkg/tcpip/network/ipv6/ndp_test.go](pkg/tcpip/network/ipv6/ndp_test.go)
- [pkg/tcpip/socketops.go](pkg/tcpip/socketops.go)
- [pkg/tcpip/stack/ndp_test.go](pkg/tcpip/stack/ndp_test.go)
- [pkg/tcpip/stack/nic.go](pkg/tcpip/stack/nic.go)
- [pkg/tcpip/stack/registration.go](pkg/tcpip/stack/registration.go)
- [pkg/tcpip/stack/route.go](pkg/tcpip/stack/route.go)
- [pkg/tcpip/stack/stack.go](pkg/tcpip/stack/stack.go)
- [pkg/tcpip/stack/stack_test.go](pkg/tcpip/stack/stack_test.go)
- [pkg/tcpip/stack/transport_test.go](pkg/tcpip/stack/transport_test.go)
- [pkg/tcpip/tcpip.go](pkg/tcpip/tcpip.go)
- [pkg/tcpip/transport/icmp/endpoint.go](pkg/tcpip/transport/icmp/endpoint.go)
- [pkg/tcpip/transport/packet/endpoint.go](pkg/tcpip/transport/packet/endpoint.go)
- [pkg/tcpip/transport/raw/endpoint.go](pkg/tcpip/transport/raw/endpoint.go)
- [pkg/tcpip/transport/tcp/BUILD](pkg/tcpip/transport/tcp/BUILD)
- [pkg/tcpip/transport/tcp/accept.go](pkg/tcpip/transport/tcp/accept.go)
- [pkg/tcpip/transport/tcp/connect.go](pkg/tcpip/transport/tcp/connect.go)
- [pkg/tcpip/transport/tcp/dispatcher.go](pkg/tcpip/transport/tcp/dispatcher.go)
- [pkg/tcpip/transport/tcp/endpoint.go](pkg/tcpip/transport/tcp/endpoint.go)
- [pkg/tcpip/transport/tcp/endpoint_state.go](pkg/tcpip/transport/tcp/endpoint_state.go)
- [pkg/tcpip/transport/tcp/forwarder.go](pkg/tcpip/transport/tcp/forwarder.go)
- [pkg/tcpip/transport/tcp/protocol.go](pkg/tcpip/transport/tcp/protocol.go)
- [pkg/tcpip/transport/tcp/rack.go](pkg/tcpip/transport/tcp/rack.go)
- [pkg/tcpip/transport/tcp/rcv.go](pkg/tcpip/transport/tcp/rcv.go)
- [pkg/tcpip/transport/tcp/segment.go](pkg/tcpip/transport/tcp/segment.go)
- [pkg/tcpip/transport/tcp/snd.go](pkg/tcpip/transport/tcp/snd.go)
- [pkg/tcpip/transport/tcp/test/e2e/tcp_test.go](pkg/tcpip/transport/tcp/test/e2e/tcp_test.go)
- [pkg/tcpip/transport/tcp/testing/context/context.go](pkg/tcpip/transport/tcp/testing/context/context.go)
- [pkg/tcpip/transport/udp/endpoint.go](pkg/tcpip/transport/udp/endpoint.go)
- [pkg/tcpip/transport/udp/udp_test.go](pkg/tcpip/transport/udp/udp_test.go)

</details>



## Purpose and Scope

This document describes gVisor's userspace TCP/IP networking stack implementation (netstack), which provides a complete, isolated network protocol stack for sandboxed applications. The netstack implements the full OSI model from the transport layer (TCP, UDP, ICMP) down to the link layer, allowing applications to perform network operations without direct access to the host's network stack.

For information about how the network stack integrates with the Sentry kernel and socket syscalls, see [Socket Implementation](#5.4). For details on network configuration and setup, see [Packet Filtering and Network Configuration](#5.5).

## Architecture Overview

The netstack is organized in layers mirroring the traditional TCP/IP stack, with each layer handling specific protocol responsibilities.

### Layered Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        App["Application<br/>System calls: socket, bind, connect, send, recv"]
    end
    
    subgraph "Socket Layer"
        NetstackSocket["netstack.socketOpsCommon<br/>pkg/sentry/socket/netstack"]
        EndpointInterface["tcpip.Endpoint<br/>Interface"]
    end
    
    subgraph "Transport Layer"
        TCPEndpoint["tcp.Endpoint<br/>pkg/tcpip/transport/tcp/endpoint.go"]
        UDPEndpoint["udp.endpoint<br/>pkg/tcpip/transport/udp/endpoint.go"]
        ICMPEndpoint["icmp.endpoint<br/>pkg/tcpip/transport/icmp"]
        RawEndpoint["raw.endpoint<br/>pkg/tcpip/transport/raw"]
    end
    
    subgraph "Network Layer"
        Stack["stack.Stack<br/>pkg/tcpip/stack/stack.go<br/>Protocol dispatch, routing"]
        IPv4["ipv4.endpoint<br/>pkg/tcpip/network/ipv4"]
        IPv6["ipv6.endpoint<br/>pkg/tcpip/network/ipv6"]
    end
    
    subgraph "Link Layer"
        NIC["nic<br/>pkg/tcpip/stack/nic.go<br/>Network interface abstraction"]
        LinkEndpoint["LinkEndpoint<br/>Interface"]
    end
    
    subgraph "Link Implementations"
        FDBased["fdbased.endpoint<br/>AF_PACKET, TAP"]
        XDP["xdp.endpoint<br/>AF_XDP high-performance"]
        Loopback["loopback.endpoint<br/>Local traffic"]
    end
    
    App --> NetstackSocket
    NetstackSocket --> EndpointInterface
    
    EndpointInterface --> TCPEndpoint
    EndpointInterface --> UDPEndpoint
    EndpointInterface --> ICMPEndpoint
    EndpointInterface --> RawEndpoint
    
    TCPEndpoint --> Stack
    UDPEndpoint --> Stack
    ICMPEndpoint --> Stack
    RawEndpoint --> Stack
    
    Stack --> IPv4
    Stack --> IPv6
    
    IPv4 --> NIC
    IPv6 --> NIC
    
    NIC --> LinkEndpoint
    LinkEndpoint --> FDBased
    LinkEndpoint --> XDP
    LinkEndpoint --> Loopback
```

**Sources:** [pkg/tcpip/stack/stack.go:75-194](), [pkg/tcpip/transport/tcp/endpoint.go:38-65](), [pkg/sentry/socket/netstack/netstack.go:15-69]()

### Core Stack Object

The `stack.Stack` is the central coordinator for all networking operations. It manages transport and network protocols, virtual NICs, and the global routing table [pkg/tcpip/stack/stack.go:75-194]().

**Key fields in stack.Stack:**

| Field | Type | Purpose |
|-------|------|---------|
| `transportProtocols` | `map[tcpip.TransportProtocolNumber]*transportProtocolState` | Registered transport protocols (TCP, UDP, etc.) [pkg/tcpip/stack/stack.go:76-76]() |
| `networkProtocols` | `map[tcpip.NetworkProtocolNumber]NetworkProtocol` | Network layer protocols (IPv4, IPv6) [pkg/tcpip/stack/stack.go:77-77]() |
| `nics` | `map[tcpip.NICID]*nic` | Network interfaces [pkg/tcpip/stack/nic.go:41-98]() |
| `routeTable` | `tcpip.RouteList` | Routing table entries [pkg/tcpip/stack/stack.go:93-93]() |
| `PortManager` | `*ports.PortManager` | Manages port reservations [pkg/tcpip/stack/stack.go:111-111]() |

**Sources:** [pkg/tcpip/stack/stack.go:75-194](), [pkg/tcpip/stack/nic.go:41-98]()

## Network Interface (NIC) Management

Each network interface is represented by a `nic` struct that abstracts physical or virtual network devices. It contains a `NetworkLinkEndpoint` and manages per-protocol `NetworkEndpoint` instances [pkg/tcpip/stack/nic.go:41-98]().

### NIC Structure

```mermaid
graph TB
    subgraph "nic Structure [pkg/tcpip/stack/nic.go]"
        NIC["nic"]
        
        subgraph "Per-Protocol State"
            NetEndpoints["networkEndpoints<br/>map[NetworkProtocolNumber]NetworkEndpoint"]
            LinkResolvers["linkAddrResolvers<br/>map[NetworkProtocolNumber]*linkResolver"]
        end
        
        subgraph "Link Layer"
            LinkEndpoint["NetworkLinkEndpoint<br/>Embedded link interface"]
            QDisc["qDisc QueueingDiscipline<br/>Packet scheduling"]
        end
        
        subgraph "Packet Endpoints"
            PacketEPs["packetEPs<br/>map[NetworkProtocolNumber]*packetEndpointList"]
        end
    end
    
    NIC --> NetEndpoints
    NIC --> LinkResolvers
    NIC --> LinkEndpoint
    NIC --> QDisc
    NIC --> PacketEPs
```

**Sources:** [pkg/tcpip/stack/nic.go:41-98](), [pkg/tcpip/stack/nic.go:169-224]()

For more details on NIC management and routing, see [Network Stack Architecture](#5.1).

## Transport Layer Protocols

### TCP Implementation

TCP is implemented as a full userspace state machine, including congestion control and loss recovery. It uses a `sender` to manage outgoing data and a `receiver` for incoming segments [pkg/tcpip/transport/tcp/snd.go:101-190]().

**TCP Endpoint States:**
The stack tracks standard TCP states such as `StateEstablished`, `StateSynSent`, and `StateTimeWait`, as well as internal states like `StateInitial` and `StateBound` [pkg/tcpip/transport/tcp/endpoint.go:44-65]().

**Sources:** [pkg/tcpip/transport/tcp/endpoint.go:38-65](), [pkg/tcpip/transport/tcp/snd.go:101-185]()

For details on TCP congestion control and the state machine, see [TCP Implementation](#5.2).

### UDP and ICMP

UDP provides a datagram service. The `udp.endpoint` manages a `rcvList` of `udpPacket` structures [pkg/tcpip/transport/udp/endpoint.go:36-106](). ICMP handles control messages for both IPv4 and IPv6 [pkg/tcpip/network/ipv4/ipv4.go:181-182]().

**Sources:** [pkg/tcpip/transport/udp/endpoint.go:36-106](), [pkg/tcpip/network/ipv4/ipv4.go:166-189]()

For more on UDP and ICMP, see [Transport and Network Layer Protocols](#5.3).

## Network Layer Protocols

### IPv4 and IPv6

The network layer handles packet fragmentation, reassembly, and routing. IPv4 reassembly uses a 30-second timeout [pkg/tcpip/network/ipv4/ipv4.go:48-48](), while IPv6 uses 60 seconds [pkg/tcpip/network/ipv6/ipv6.go:47-47]().

**Key Features:**
- **IPv4**: Forwarding, IGMP, and address management [pkg/tcpip/network/ipv4/ipv4.go:75-113]().
- **IPv6**: NDP (Neighbor Discovery), MLD (Multicast Listener Discovery), and DAD (Duplicate Address Detection) [pkg/tcpip/network/ipv6/ipv6.go:171-205]().

**Sources:** [pkg/tcpip/network/ipv4/ipv4.go:15-113](), [pkg/tcpip/network/ipv6/ipv6.go:15-230]()

## Socket Integration

The Sentry integrates with netstack through `pkg/sentry/socket/netstack`. It maps Linux socket system calls to `tcpip.Endpoint` operations [pkg/sentry/socket/netstack/netstack.go:15-69]().

For more details on the socket layer and netlink, see [Socket Implementation](#5.4).

## Configuration and Filtering

The stack supports packet filtering via `IPTables` and `NFTables` [pkg/tcpip/stack/stack.go:119-128](). These are integrated directly into the `stack.Stack` object.

For more details on filtering and network setup, see [Packet Filtering and Network Configuration](#5.5).

## Statistics

The stack maintains global and per-NIC statistics, including packet counts, errors, and protocol-specific metrics [pkg/sentry/socket/netstack/netstack.go:140-162]().

**Sources:** [pkg/sentry/socket/netstack/netstack.go:140-162](), [pkg/tcpip/stack/stack.go:86-86]()

---

