<!-- source: DeepWiki mcp.deepwiki.com · repo inet-framework/inet · extra page TCP Implementation · fetched 2026-11-22 -->

# TCP Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__TODO](__TODO)
- [doc/src/__TODO](doc/src/__TODO)
- [examples/inet/broadcast/omnetpp.ini](examples/inet/broadcast/omnetpp.ini)
- [src/__TODO](src/__TODO)
- [src/inet/applications/netperfmeter/NetPerfMeter.cc](src/inet/applications/netperfmeter/NetPerfMeter.cc)
- [src/inet/applications/netperfmeter/NetPerfMeter.h](src/inet/applications/netperfmeter/NetPerfMeter.h)
- [src/inet/applications/netperfmeter/NetPerfMeter.msg](src/inet/applications/netperfmeter/NetPerfMeter.msg)
- [src/inet/applications/netperfmeter/NetPerfMeter.ned](src/inet/applications/netperfmeter/NetPerfMeter.ned)
- [src/inet/applications/netperfmeter/__TODO](src/inet/applications/netperfmeter/__TODO)
- [src/inet/applications/tcpapp/TcpGenericServerApp.cc](src/inet/applications/tcpapp/TcpGenericServerApp.cc)
- [src/inet/applications/tunapp/TunnelApp.cc](src/inet/applications/tunapp/TunnelApp.cc)
- [src/inet/applications/tunapp/TunnelApp.h](src/inet/applications/tunapp/TunnelApp.h)
- [src/inet/common/packet/__TODO](src/inet/common/packet/__TODO)
- [src/inet/linklayer/ethernet/__TODO](src/inet/linklayer/ethernet/__TODO)
- [src/inet/linklayer/ieee80211/__TODO](src/inet/linklayer/ieee80211/__TODO)
- [src/inet/linklayer/tun/TunControlInfo.msg](src/inet/linklayer/tun/TunControlInfo.msg)
- [src/inet/mobility/__TODO](src/inet/mobility/__TODO)
- [src/inet/networklayer/__TODO](src/inet/networklayer/__TODO)
- [src/inet/networklayer/base/NetworkProtocolBase.cc](src/inet/networklayer/base/NetworkProtocolBase.cc)
- [src/inet/networklayer/base/NetworkProtocolBase.h](src/inet/networklayer/base/NetworkProtocolBase.h)
- [src/inet/networklayer/common/IcmpErrorTag.msg](src/inet/networklayer/common/IcmpErrorTag.msg)
- [src/inet/networklayer/icmpv6/Icmpv6.cc](src/inet/networklayer/icmpv6/Icmpv6.cc)
- [src/inet/networklayer/icmpv6/Icmpv6.h](src/inet/networklayer/icmpv6/Icmpv6.h)
- [src/inet/networklayer/icmpv6/Ipv6NeighbourDiscovery.cc](src/inet/networklayer/icmpv6/Ipv6NeighbourDiscovery.cc)
- [src/inet/networklayer/icmpv6/Ipv6NeighbourDiscovery.h](src/inet/networklayer/icmpv6/Ipv6NeighbourDiscovery.h)
- [src/inet/networklayer/icmpv6/Ipv6NeighbourDiscovery.ned](src/inet/networklayer/icmpv6/Ipv6NeighbourDiscovery.ned)
- [src/inet/networklayer/icmpv6/__TODO](src/inet/networklayer/icmpv6/__TODO)
- [src/inet/networklayer/ipv4/Icmp.cc](src/inet/networklayer/ipv4/Icmp.cc)
- [src/inet/networklayer/ipv4/Icmp.h](src/inet/networklayer/ipv4/Icmp.h)
- [src/inet/networklayer/ipv4/IcmpHeader.msg](src/inet/networklayer/ipv4/IcmpHeader.msg)
- [src/inet/networklayer/ipv4/Igmpv2.cc](src/inet/networklayer/ipv4/Igmpv2.cc)
- [src/inet/networklayer/ipv4/Igmpv3.cc](src/inet/networklayer/ipv4/Igmpv3.cc)
- [src/inet/networklayer/ipv4/Ipv4.cc](src/inet/networklayer/ipv4/Ipv4.cc)
- [src/inet/networklayer/ipv4/Ipv4.h](src/inet/networklayer/ipv4/Ipv4.h)
- [src/inet/networklayer/ipv4/Ipv4.ned](src/inet/networklayer/ipv4/Ipv4.ned)
- [src/inet/networklayer/ipv6/Ipv6.cc](src/inet/networklayer/ipv6/Ipv6.cc)
- [src/inet/networklayer/ipv6/Ipv6.h](src/inet/networklayer/ipv6/Ipv6.h)
- [src/inet/networklayer/mpls/__TODO](src/inet/networklayer/mpls/__TODO)
- [src/inet/networklayer/nexthop/NextHopForwarding.cc](src/inet/networklayer/nexthop/NextHopForwarding.cc)
- [src/inet/networklayer/nexthop/NextHopForwarding.h](src/inet/networklayer/nexthop/NextHopForwarding.h)
- [src/inet/networklayer/nexthop/NextHopNetworkLayer.ned](src/inet/networklayer/nexthop/NextHopNetworkLayer.ned)
- [src/inet/node/internetcloud/InternetCloud.ned](src/inet/node/internetcloud/InternetCloud.ned)
- [src/inet/physicallayer/__TODO](src/inet/physicallayer/__TODO)
- [src/inet/physicallayer/wireless/ieee80211/__TODO](src/inet/physicallayer/wireless/ieee80211/__TODO)
- [src/inet/queueing/__TODO](src/inet/queueing/__TODO)
- [src/inet/routing/ospfv2/__TODO](src/inet/routing/ospfv2/__TODO)
- [src/inet/transportlayer/__TODO](src/inet/transportlayer/__TODO)
- [src/inet/transportlayer/sctp/__TODO](src/inet/transportlayer/sctp/__TODO)
- [src/inet/transportlayer/udp/Udp.cc](src/inet/transportlayer/udp/Udp.cc)
- [src/inet/transportlayer/udp/Udp.h](src/inet/transportlayer/udp/Udp.h)
- [src/inet/visualizer/__TODO](src/inet/visualizer/__TODO)

</details>



## Purpose and Scope

This document describes the TCP protocol implementation in INET, including the architecture of TCP variants, congestion control algorithms, connection management mechanisms, and integration with external TCP/IP stacks such as lwIP and Network Simulation Cradle (NSC). TCP provides connection-oriented, reliable, ordered delivery of data between applications over IP networks.

For UDP-specific features such as multicast and connectionless communication, see [UDP Implementation](#2.3.1). For network layer packet routing and forwarding, see [IPv4 and IPv6 Implementation](#2.2.1).

## Architecture Overview

The TCP implementation in INET follows a modular design that integrates with the network layer protocols and provides socket-based APIs for application layer communication. TCP modules sit in the transport layer between applications and the IP layer.

```mermaid
graph TB
    subgraph "Application Layer"
        Apps["Application Modules"]
        TcpSocket["TcpSocket API"]
    end
    
    subgraph "Transport Layer - TCP Module"
        TcpCore["TCP Protocol Core<br/>- Connection Management<br/>- Segment Processing<br/>- State Machine"]
        TcpVariants["TCP Algorithm Variants<br/>- TCP Reno<br/>- TCP NewReno<br/>- TCP Tahoe<br/>- etc."]
        CongestionControl["Congestion Control<br/>- Window Management<br/>- Slow Start<br/>- Congestion Avoidance<br/>- Fast Recovery"]
        SocketMgmt["Socket Management<br/>- Socket Descriptors<br/>- Port Binding<br/>- Connection Tracking"]
    end
    
    subgraph "Network Layer Interface"
        IPv4["IPv4 Module<br/>transportIn/transportOut"]
        IPv6["IPv6 Module<br/>transportIn/transportOut"]
    end
    
    subgraph "External Stack Integration"
        lwIP["lwIP TCP/IP Stack<br/>Embedded Stack"]
        NSC["Network Simulation Cradle<br/>Real OS TCP Stacks"]
    end
    
    Apps --> TcpSocket
    TcpSocket --> TcpCore
    TcpCore --> TcpVariants
    TcpCore --> CongestionControl
    TcpCore --> SocketMgmt
    
    TcpCore --> IPv4
    TcpCore --> IPv6
    
    TcpCore -.alternative.-> lwIP
    TcpCore -.alternative.-> NSC
    
    style TcpCore fill:#e1f5ff
    style CongestionControl fill:#ffe1e1
    style lwIP fill:#f5ffe1
    style NSC fill:#f5ffe1
```

**Sources:** Based on architectural patterns from [src/inet/networklayer/ipv4/Ipv4.ned:23-24]() and transport layer organization.

## Integration with Network Layer

TCP modules interface with IPv4 and IPv6 through standardized gates and protocol registration mechanisms, similar to other transport protocols.

### Protocol Registration

TCP registers itself with the network layer during initialization to receive incoming packets and send outgoing packets. The registration follows the same pattern used by other transport protocols.

```mermaid
graph LR
    subgraph "TCP Module Initialization"
        Init["initialize(INITSTAGE_TRANSPORT_LAYER)"]
        RegService["registerService(Protocol::tcp, gate('appIn'), gate('appOut'))"]
        RegProto["registerProtocol(Protocol::tcp, gate('ipOut'), gate('ipIn'))"]
    end
    
    subgraph "Network Layer Recognition"
        IPv4Dispatch["IPv4 Protocol Dispatch<br/>IP_PROT_TCP = 6"]
        IPv6Dispatch["IPv6 Protocol Dispatch<br/>IP_PROT_TCP = 6"]
        ProtocolGroup["ProtocolGroup::getIpProtocolGroup()"]
    end
    
    Init --> RegService
    Init --> RegProto
    RegService --> IPv4Dispatch
    RegService --> IPv6Dispatch
    RegProto --> ProtocolGroup
```

**Sources:** Pattern derived from [src/inet/transportlayer/udp/Udp.cc:119-121]() and [src/inet/networklayer/ipv4/Ipv4.cc:112-113]().

### Gate Structure

TCP modules implement the standard transport layer gate pattern:

| Gate Name | Direction | Purpose |
|-----------|-----------|---------|
| `appIn` / `appOut` | Application Layer | Receives/sends packets from/to applications |
| `ipIn` / `ipOut` | Network Layer | Receives/sends packets from/to IPv4/IPv6 |

The gates are labeled to indicate the expected packet types: `TcpHeader`, as seen in [src/inet/networklayer/ipv4/Ipv4.ned:23]().

**Sources:** [src/inet/networklayer/ipv4/Ipv4.ned:23-24]()

## TCP Variants and Congestion Control

INET supports multiple TCP variants implementing different congestion control algorithms. Each variant provides different strategies for managing network congestion and optimizing throughput.

### Available TCP Variants

```mermaid
graph TB
    TcpBase["TCP Base Implementation<br/>Common Connection Management"]
    
    TcpReno["TCP Reno<br/>- Fast Retransmit<br/>- Fast Recovery<br/>- Multiplicative Decrease"]
    TcpNewReno["TCP NewReno<br/>- Improved Fast Recovery<br/>- Partial ACK Handling"]
    TcpTahoe["TCP Tahoe<br/>- Slow Start<br/>- Congestion Avoidance<br/>- Fast Retransmit"]
    TcpVegas["TCP Vegas<br/>- Delay-based Congestion Control<br/>- Proactive Avoidance"]
    
    TcpBase --> TcpReno
    TcpBase --> TcpNewReno
    TcpBase --> TcpTahoe
    TcpBase --> TcpVegas
    
    TcpReno -.evolution.-> TcpNewReno
    TcpTahoe -.evolution.-> TcpReno
```

### Congestion Control Algorithm Components

The congestion control algorithms manage the following key mechanisms:

| Component | Function | TCP Reno Behavior | TCP NewReno Enhancement |
|-----------|----------|-------------------|------------------------|
| Slow Start | Initial window growth | Exponential increase until ssthresh | Same |
| Congestion Avoidance | Steady-state operation | Additive increase | Same |
| Fast Retransmit | Loss detection | After 3 duplicate ACKs | Same |
| Fast Recovery | Window adjustment | Halve cwnd, skip slow start | Handle multiple losses better |
| Timeout Handling | Severe congestion | Reset to slow start | Same |

**Sources:** Architecture derived from overview documentation and standard TCP algorithm descriptions.

## Connection Management

TCP implements a stateful connection-oriented protocol with a well-defined state machine for connection establishment, data transfer, and teardown.

### TCP State Machine

```mermaid
stateDiagram-v2
    [*] --> CLOSED
    
    CLOSED --> LISTEN: passive open
    CLOSED --> SYN_SENT: active open (send SYN)
    
    LISTEN --> SYN_RCVD: receive SYN (send SYN+ACK)
    LISTEN --> SYN_SENT: active open
    
    SYN_SENT --> SYN_RCVD: receive SYN (send ACK)
    SYN_SENT --> ESTABLISHED: receive SYN+ACK (send ACK)
    
    SYN_RCVD --> ESTABLISHED: receive ACK
    SYN_RCVD --> CLOSED: receive RST
    
    ESTABLISHED --> FIN_WAIT_1: close (send FIN)
    ESTABLISHED --> CLOSE_WAIT: receive FIN (send ACK)
    
    FIN_WAIT_1 --> FIN_WAIT_2: receive ACK
    FIN_WAIT_1 --> CLOSING: receive FIN (send ACK)
    FIN_WAIT_1 --> TIME_WAIT: receive FIN+ACK (send ACK)
    
    FIN_WAIT_2 --> TIME_WAIT: receive FIN (send ACK)
    
    CLOSE_WAIT --> LAST_ACK: close (send FIN)
    
    CLOSING --> TIME_WAIT: receive ACK
    
    LAST_ACK --> CLOSED: receive ACK
    
    TIME_WAIT --> CLOSED: timeout (2MSL)
```

### Connection Establishment (Three-Way Handshake)

The TCP connection establishment follows the standard three-way handshake:

1. **SYN**: Client sends SYN with initial sequence number
2. **SYN-ACK**: Server responds with SYN-ACK acknowledging client's sequence number and providing server's sequence number
3. **ACK**: Client acknowledges server's sequence number

### Connection Termination (Four-Way Handshake)

TCP connection termination requires both sides to independently close their half of the connection:

1. **FIN**: Initiator sends FIN
2. **ACK**: Responder acknowledges FIN
3. **FIN**: Responder sends its own FIN
4. **ACK**: Initiator acknowledges responder's FIN

**Sources:** Standard TCP specification and state machine patterns.

## Socket API

TCP provides a connection-oriented socket API for applications, distinct from UDP's connectionless model. The socket interface supports connection establishment, data streaming, and connection teardown.

### Socket Commands

TCP socket operations are implemented through command messages similar to UDP but with connection-oriented semantics:

| Command | Purpose | Parameters |
|---------|---------|------------|
| `TCP_C_OPEN_ACTIVE` | Initiate connection to remote host | Local addr/port, remote addr/port |
| `TCP_C_OPEN_PASSIVE` | Listen for incoming connections | Local addr/port |
| `TCP_C_SEND` | Send data over established connection | Data buffer |
| `TCP_C_CLOSE` | Close connection gracefully | Socket ID |
| `TCP_C_ABORT` | Abort connection immediately | Socket ID |
| `TCP_C_STATUS` | Query connection status | Socket ID |

### Socket Descriptor Structure

TCP maintains socket descriptors for each connection, tracking state and configuration:

```mermaid
graph TB
    subgraph "TCP Socket Descriptor"
        SocketId["socketId: int<br/>Unique socket identifier"]
        State["state: TcpState<br/>Current connection state"]
        LocalEP["localAddr: L3Address<br/>localPort: uint16<br/>Local endpoint"]
        RemoteEP["remoteAddr: L3Address<br/>remotePort: uint16<br/>Remote endpoint"]
        SeqNums["snd_una: uint32<br/>snd_nxt: uint32<br/>rcv_nxt: uint32<br/>Sequence numbers"]
        Windows["snd_wnd: uint32<br/>rcv_wnd: uint32<br/>cwnd: uint32<br/>ssthresh: uint32<br/>Window state"]
        Timers["rexmitTimer<br/>persistTimer<br/>keepaliveTimer<br/>fin_wait_2_timer<br/>time_wait_timer"]
        SendQueue["sendQueue<br/>Unacknowledged data"]
        RecvQueue["receiveQueue<br/>Out-of-order segments"]
    end
    
    SocketId --> State
    State --> LocalEP
    State --> RemoteEP
    State --> SeqNums
    State --> Windows
    State --> Timers
    State --> SendQueue
    State --> RecvQueue
```

**Sources:** Socket patterns derived from [src/inet/transportlayer/udp/Udp.h:78-101]() and adapted for TCP connection-oriented semantics.

## Packet Processing Flow

TCP packet processing involves multiple stages including segment validation, state machine transitions, acknowledgment processing, and data delivery.

### Incoming Packet Processing

```mermaid
graph TB
    Start["Packet arrives on ipIn gate"]
    ExtractHdr["Extract TCP header<br/>peekAtFront<TcpHeader>()"]
    CheckCsum["Verify checksum"]
    FindSocket["Lookup socket by<br/>srcAddr, srcPort, destAddr, destPort"]
    
    ValidState["Validate segment<br/>against connection state"]
    ProcessSeg["Process segment<br/>- Update sequence numbers<br/>- Handle flags (SYN, ACK, FIN)<br/>- Extract data"]
    UpdateWnd["Update window<br/>- Receive window<br/>- Congestion window"]
    SendAck["Generate ACK if needed"]
    DeliverData["Deliver data to application<br/>sendUp()"]
    
    Start --> ExtractHdr
    ExtractHdr --> CheckCsum
    CheckCsum -->|Valid| FindSocket
    CheckCsum -->|Invalid| Drop["Drop packet<br/>numDroppedBadChecksum++"]
    FindSocket -->|Found| ValidState
    FindSocket -->|Not Found| SendRst["Send RST segment"]
    ValidState --> ProcessSeg
    ProcessSeg --> UpdateWnd
    UpdateWnd --> SendAck
    SendAck --> DeliverData
```

### Outgoing Packet Processing

```mermaid
graph TB
    Start["Application sends data<br/>handleUpperPacket()"]
    GetSocket["Get socket descriptor<br/>by socketId"]
    CheckState["Check connection state"]
    
    SegmentData["Segment data<br/>according to MSS"]
    BuildHdr["Build TCP header<br/>- Set sequence number<br/>- Set flags<br/>- Set window size"]
    CompCsum["Compute checksum<br/>insertChecksum()"]
    Encap["Add L3AddressReq tag<br/>with dest address"]
    SendDown["Send to network layer<br/>send(packet, 'ipOut')"]
    
    Start --> GetSocket
    GetSocket --> CheckState
    CheckState -->|ESTABLISHED| SegmentData
    CheckState -->|Other| HandleState["Handle per state<br/>(e.g., queue data)"]
    SegmentData --> BuildHdr
    BuildHdr --> CompCsum
    CompCsum --> Encap
    Encap --> SendDown
```

**Sources:** Flow patterns derived from [src/inet/transportlayer/udp/Udp.cc:705-801]() and [src/inet/transportlayer/udp/Udp.cc:912-1070](), adapted for TCP's connection-oriented nature.

## Checksum Computation

TCP uses a checksum mechanism similar to UDP, including a pseudo-header with network layer addressing information for additional protection against misrouting.

### Checksum Algorithm

The TCP checksum covers three components:

1. **Pseudo-header**: Contains source/destination IP addresses, protocol ID, and TCP segment length
2. **TCP header**: Including all header fields with checksum field initially zero
3. **TCP data**: The payload data

```mermaid
graph LR
    subgraph "Checksum Computation"
        PseudoHdr["Pseudo-Header<br/>- srcAddr<br/>- destAddr<br/>- protocol (6)<br/>- TCP length"]
        TcpHdr["TCP Header<br/>- All fields<br/>- Checksum = 0"]
        TcpData["TCP Data Payload"]
        
        Serialize["Serialize to bytes<br/>MemoryOutputStream"]
        Compute["16-bit one's complement<br/>internetChecksum()"]
        Result["Checksum value<br/>(0xFFFF if computed 0)"]
    end
    
    PseudoHdr --> Serialize
    TcpHdr --> Serialize
    TcpData --> Serialize
    Serialize --> Compute
    Compute --> Result
```

### Checksum Modes

| Mode | Behavior | Use Case |
|------|----------|----------|
| `CHECKSUM_DECLARED_CORRECT` | Set to 0xC00D, no computation | Simulation optimization |
| `CHECKSUM_DECLARED_INCORRECT` | Set to 0xBAAD, treated as invalid | Testing error handling |
| `CHECKSUM_COMPUTED` | Full checksum calculation | Realistic simulation |
| `CHECKSUM_DISABLED` | Set to 0x0000, no validation | Not recommended for TCP |

**Sources:** Checksum patterns from [src/inet/transportlayer/udp/Udp.cc:803-864]() and pseudo-header construction from [src/inet/transportlayer/udp/Udp.cc:836-851]().

## Retransmission and Timers

TCP reliability is ensured through acknowledgment-based retransmission with adaptive timeout calculation.

### Timer Types

```mermaid
graph TB
    subgraph "TCP Timers"
        RexmitTimer["Retransmission Timer<br/>- RTO calculation<br/>- Exponential backoff<br/>- Karn's algorithm"]
        PersistTimer["Persist Timer<br/>- Zero window probing<br/>- Prevent deadlock"]
        KeepAliveTimer["Keepalive Timer<br/>- Detect broken connections<br/>- Optional feature"]
        TimeWaitTimer["TIME_WAIT Timer<br/>- 2MSL wait<br/>- Safe connection closure"]
        FinWait2Timer["FIN_WAIT_2 Timer<br/>- Prevent indefinite wait<br/>- Half-closed timeout"]
    end
    
    RexmitTimer -->|timeout| Retransmit["Retransmit unacked data<br/>Increase RTO"]
    PersistTimer -->|timeout| ProbeWindow["Send window probe"]
    KeepAliveTimer -->|timeout| SendProbe["Send keepalive probe"]
    TimeWaitTimer -->|timeout| CloseSock["Close socket<br/>transition to CLOSED"]
    FinWait2Timer -->|timeout| CloseHalf["Close half-open connection"]
```

### Round-Trip Time (RTT) Estimation

TCP uses RTT measurements to calculate appropriate retransmission timeout values:

1. **Measured RTT (M)**: Time from segment transmission to ACK receipt
2. **Smoothed RTT (SRTT)**: SRTT = (1-α) × SRTT + α × M (typically α = 1/8)
3. **RTT Variance (RTTVAR)**: RTTVAR = (1-β) × RTTVAR + β × |SRTT - M| (typically β = 1/4)
4. **Retransmission Timeout (RTO)**: RTO = SRTT + 4 × RTTVAR

**Sources:** Standard TCP timer mechanisms and RTT estimation algorithms.

## External TCP/IP Stack Integration

INET supports integration with external TCP/IP stack implementations, allowing simulations to use real operating system TCP stacks or embedded TCP implementations.

### lwIP Integration

lwIP (Lightweight IP) is a small, open-source TCP/IP stack designed for embedded systems.

```mermaid
graph TB
    subgraph "INET Application"
        App["Application Module"]
        AppSocket["Socket API"]
    end
    
    subgraph "lwIP Integration Layer"
        lwIPWrapper["lwIP Wrapper Module<br/>INET_WITH_LWIP"]
        lwIPCore["lwIP TCP/IP Stack<br/>- Embedded implementation<br/>- Callback-based API<br/>- Minimal memory footprint"]
        NetifAdapter["Network Interface Adapter<br/>- Packet injection<br/>- Packet capture"]
    end
    
    subgraph "INET Network Layer"
        IPv4Sim["IPv4 Module<br/>(bypassed for lwIP)"]
    end
    
    App --> AppSocket
    AppSocket --> lwIPWrapper
    lwIPWrapper --> lwIPCore
    lwIPCore --> NetifAdapter
    NetifAdapter --> IPv4Sim
    
    style lwIPWrapper fill:#f5ffe1
    style lwIPCore fill:#ffe1e1
```

**Key Features:**
- Provides a real TCP implementation with all standard features
- Maintains minimal memory footprint suitable for embedded systems
- Integrates through wrapper that bridges INET's packet-based simulation with lwIP's callback-based API
- Requires compilation with `INET_WITH_LWIP` feature flag enabled

### Network Simulation Cradle (NSC)

NSC allows using unmodified TCP/IP stack implementations from real operating systems (Linux, FreeBSD, OpenBSD, lwIP) in network simulations.

```mermaid
graph TB
    subgraph "INET Application"
        App["Application Module"]
        AppAPI["Application API"]
    end
    
    subgraph "NSC Integration Layer"
        NSCWrapper["NSC Wrapper Module<br/>INET_WITH_NSC"]
        NSCCore["NSC Core<br/>- Stack loading<br/>- System call emulation<br/>- Timer management"]
    end
    
    subgraph "Real OS TCP/IP Stacks"
        LinuxStack["Linux TCP Stack<br/>- Various kernel versions<br/>- Production algorithms"]
        FreeBSDStack["FreeBSD Stack<br/>- Alternative algorithms"]
        OtherStack["Other OS Stacks"]
    end
    
    subgraph "INET Network Layer"
        NetLayer["Network Layer<br/>Packet injection/capture"]
    end
    
    App --> AppAPI
    AppAPI --> NSCWrapper
    NSCWrapper --> NSCCore
    NSCCore --> LinuxStack
    NSCCore --> FreeBSDStack
    NSCCore --> OtherStack
    NSCCore --> NetLayer
    
    style NSCWrapper fill:#f5ffe1
    style NSCCore fill:#ffe1e1
```

**Key Features:**
- Uses real, unmodified TCP implementations from actual operating systems
- Provides high-fidelity simulation of specific TCP behaviors
- Supports multiple OS stacks, allowing comparative studies
- Requires compilation with `INET_WITH_NSC` feature flag
- Emulates system calls and kernel timer interfaces

**Sources:** External stack integration patterns based on feature flag references from overview and [src/inet/transportlayer/udp/Udp.h:29-36]() pattern for conditional compilation.

## Build System Integration

TCP support in INET is controlled through the feature management system, allowing selective compilation of TCP variants and external stack integrations.

### Feature Flags

| Feature Flag | Purpose | Dependencies |
|--------------|---------|--------------|
| `INET_WITH_TCP_COMMON` | Core TCP functionality | Base INET |
| `INET_WITH_TCP_INET` | Native INET TCP variants | `INET_WITH_TCP_COMMON` |
| `INET_WITH_LWIP` | lwIP TCP/IP stack | lwIP library |
| `INET_WITH_NSC` | Network Simulation Cradle | NSC library, OS stacks |

### Conditional Compilation

TCP-related code is conditionally compiled based on feature flags:

```cpp
#ifdef INET_WITH_TCP_COMMON
    // TCP functionality available
#endif

#ifdef INET_WITH_LWIP
    // lwIP integration code
#endif

#ifdef INET_WITH_NSC
    // NSC integration code
#endif
```

**Sources:** Feature flag patterns from [src/inet/transportlayer/udp/Udp.h:29-36]() and build system overview.

## Performance Considerations

TCP implementation includes several optimization strategies and configuration parameters affecting simulation performance and accuracy.

### Buffer Management

- **Send Buffer**: Queues application data waiting for transmission
- **Receive Buffer**: Stores received segments awaiting delivery to application
- **Out-of-Order Queue**: Holds segments received out of sequence

### Window Management

- **Receiver Window**: Advertised by receiver, limits sender's transmission
- **Congestion Window**: Computed by sender based on congestion control algorithm
- **Effective Window**: min(receiver window, congestion window)

### Performance Parameters

| Parameter | Impact | Typical Values |
|-----------|--------|----------------|
| Maximum Segment Size (MSS) | Network efficiency | 536 - 1460 bytes |
| Initial Window (IW) | Connection startup speed | 2-10 segments |
| Initial RTO | First retransmission delay | 1-3 seconds |
| Maximum RTO | Upper bound on timeout | 60-120 seconds |

**Sources:** Standard TCP performance considerations and buffer management patterns.

## Summary

The TCP implementation in INET provides:

1. **Multiple Protocol Variants**: Support for different congestion control algorithms (Reno, NewReno, Tahoe, Vegas) allowing comparative performance studies
2. **Complete State Machine**: Full implementation of TCP connection establishment, data transfer, and termination states
3. **Reliable Delivery**: Acknowledgment-based retransmission with adaptive timeout calculation
4. **Congestion Control**: Various algorithms for network congestion detection and response
5. **External Stack Integration**: Ability to use lwIP embedded stack or real OS stacks via NSC for high-fidelity simulation
6. **Socket API**: Connection-oriented API for application integration with BIND, CONNECT, SEND, and CLOSE operations
7. **Feature-Based Build**: Modular compilation through feature flags allowing selective inclusion of TCP variants and external integrations

The modular architecture allows researchers to choose between native INET TCP implementations for flexibility and external stacks for realism, depending on simulation requirements.

**Sources:** Overall architecture synthesized from transport layer patterns in [src/inet/transportlayer/udp/Udp.cc](), [src/inet/transportlayer/udp/Udp.h](), network layer integration from [src/inet/networklayer/ipv4/Ipv4.cc](), and system architecture overview.

---

