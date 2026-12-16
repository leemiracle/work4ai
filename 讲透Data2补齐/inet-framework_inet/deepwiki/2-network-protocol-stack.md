<!-- source: DeepWiki mcp.deepwiki.com · repo inet-framework/inet · page 2 Network Protocol Stack · fetched 2026-11-22 -->

# Network Protocol Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/inet/broadcast/omnetpp.ini](examples/inet/broadcast/omnetpp.ini)
- [src/inet/applications/tunapp/TunnelApp.cc](src/inet/applications/tunapp/TunnelApp.cc)
- [src/inet/applications/tunapp/TunnelApp.h](src/inet/applications/tunapp/TunnelApp.h)
- [src/inet/common/Protocol.cc](src/inet/common/Protocol.cc)
- [src/inet/common/Protocol.h](src/inet/common/Protocol.h)
- [src/inet/common/ProtocolGroup.cc](src/inet/common/ProtocolGroup.cc)
- [src/inet/common/TagBase.cc](src/inet/common/TagBase.cc)
- [src/inet/common/TagBase.h](src/inet/common/TagBase.h)
- [src/inet/common/TagBase.msg](src/inet/common/TagBase.msg)
- [src/inet/common/Units.h](src/inet/common/Units.h)
- [src/inet/common/socket/SocketBase.cc](src/inet/common/socket/SocketBase.cc)
- [src/inet/common/socket/SocketBase.h](src/inet/common/socket/SocketBase.h)
- [src/inet/common/socket/SocketCommand.msg](src/inet/common/socket/SocketCommand.msg)
- [src/inet/linklayer/acking/AckingMac.cc](src/inet/linklayer/acking/AckingMac.cc)
- [src/inet/linklayer/acking/AckingMac.h](src/inet/linklayer/acking/AckingMac.h)
- [src/inet/linklayer/base/MacProtocolBase.cc](src/inet/linklayer/base/MacProtocolBase.cc)
- [src/inet/linklayer/base/MacProtocolBase.h](src/inet/linklayer/base/MacProtocolBase.h)
- [src/inet/linklayer/bmac/BMac.cc](src/inet/linklayer/bmac/BMac.cc)
- [src/inet/linklayer/bmac/BMac.h](src/inet/linklayer/bmac/BMac.h)
- [src/inet/linklayer/bmac/BMac.ned](src/inet/linklayer/bmac/BMac.ned)
- [src/inet/linklayer/common/EtherType.msg](src/inet/linklayer/common/EtherType.msg)
- [src/inet/linklayer/common/MacAddress.cc](src/inet/linklayer/common/MacAddress.cc)
- [src/inet/linklayer/common/MacAddress.h](src/inet/linklayer/common/MacAddress.h)
- [src/inet/linklayer/csmaca/CsmaCaMac.cc](src/inet/linklayer/csmaca/CsmaCaMac.cc)
- [src/inet/linklayer/csmaca/CsmaCaMac.h](src/inet/linklayer/csmaca/CsmaCaMac.h)
- [src/inet/linklayer/csmaca/CsmaCaMac.ned](src/inet/linklayer/csmaca/CsmaCaMac.ned)
- [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.cc](src/inet/linklayer/ieee80211/mac/Ieee80211Mac.cc)
- [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.h](src/inet/linklayer/ieee80211/mac/Ieee80211Mac.h)
- [src/inet/linklayer/ieee80211/mac/protectionmechanism/OriginatorProtectionMechanism.cc](src/inet/linklayer/ieee80211/mac/protectionmechanism/OriginatorProtectionMechanism.cc)
- [src/inet/linklayer/ieee80211/mac/protectionmechanism/SingleProtectionMechanism.cc](src/inet/linklayer/ieee80211/mac/protectionmechanism/SingleProtectionMechanism.cc)
- [src/inet/linklayer/ieee80211/mgmt/Ieee80211AgentSta.cc](src/inet/linklayer/ieee80211/mgmt/Ieee80211AgentSta.cc)
- [src/inet/linklayer/ieee80211/mgmt/Ieee80211AgentSta.h](src/inet/linklayer/ieee80211/mgmt/Ieee80211AgentSta.h)
- [src/inet/linklayer/ieee80211/mgmt/Ieee80211AgentSta.ned](src/inet/linklayer/ieee80211/mgmt/Ieee80211AgentSta.ned)
- [src/inet/linklayer/ieee802154/Ieee802154Mac.cc](src/inet/linklayer/ieee802154/Ieee802154Mac.cc)
- [src/inet/linklayer/ieee802154/Ieee802154Mac.h](src/inet/linklayer/ieee802154/Ieee802154Mac.h)
- [src/inet/linklayer/ieee802154/Ieee802154Mac.ned](src/inet/linklayer/ieee802154/Ieee802154Mac.ned)
- [src/inet/linklayer/lmac/LMac.cc](src/inet/linklayer/lmac/LMac.cc)
- [src/inet/linklayer/lmac/LMac.h](src/inet/linklayer/lmac/LMac.h)
- [src/inet/linklayer/lmac/LMac.ned](src/inet/linklayer/lmac/LMac.ned)
- [src/inet/linklayer/loopback/Loopback.cc](src/inet/linklayer/loopback/Loopback.cc)
- [src/inet/linklayer/loopback/Loopback.h](src/inet/linklayer/loopback/Loopback.h)
- [src/inet/linklayer/ppp/Ppp.cc](src/inet/linklayer/ppp/Ppp.cc)
- [src/inet/linklayer/ppp/Ppp.h](src/inet/linklayer/ppp/Ppp.h)
- [src/inet/linklayer/ppp/Ppp.ned](src/inet/linklayer/ppp/Ppp.ned)
- [src/inet/linklayer/shortcut/ShortcutMac.cc](src/inet/linklayer/shortcut/ShortcutMac.cc)
- [src/inet/linklayer/shortcut/ShortcutMac.h](src/inet/linklayer/shortcut/ShortcutMac.h)
- [src/inet/linklayer/shortcut/ShortcutMac.ned](src/inet/linklayer/shortcut/ShortcutMac.ned)
- [src/inet/linklayer/tun/Tun.cc](src/inet/linklayer/tun/Tun.cc)
- [src/inet/linklayer/tun/Tun.h](src/inet/linklayer/tun/Tun.h)
- [src/inet/linklayer/tun/TunControlInfo.msg](src/inet/linklayer/tun/TunControlInfo.msg)
- [src/inet/linklayer/xmac/XMac.cc](src/inet/linklayer/xmac/XMac.cc)
- [src/inet/linklayer/xmac/XMac.h](src/inet/linklayer/xmac/XMac.h)
- [src/inet/linklayer/xmac/XMac.ned](src/inet/linklayer/xmac/XMac.ned)
- [src/inet/linklayer/xmac/XMacHeader.msg](src/inet/linklayer/xmac/XMacHeader.msg)
- [src/inet/networklayer/base/NetworkProtocolBase.cc](src/inet/networklayer/base/NetworkProtocolBase.cc)
- [src/inet/networklayer/base/NetworkProtocolBase.h](src/inet/networklayer/base/NetworkProtocolBase.h)
- [src/inet/networklayer/common/IcmpErrorTag.msg](src/inet/networklayer/common/IcmpErrorTag.msg)
- [src/inet/networklayer/common/IpProtocolId.msg](src/inet/networklayer/common/IpProtocolId.msg)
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
- [src/inet/networklayer/nexthop/NextHopForwarding.cc](src/inet/networklayer/nexthop/NextHopForwarding.cc)
- [src/inet/networklayer/nexthop/NextHopForwarding.h](src/inet/networklayer/nexthop/NextHopForwarding.h)
- [src/inet/networklayer/rsvpte/RsvpTe.cc](src/inet/networklayer/rsvpte/RsvpTe.cc)
- [src/inet/networklayer/ted/LinkStateRouting.cc](src/inet/networklayer/ted/LinkStateRouting.cc)
- [src/inet/networklayer/ted/Ted.cc](src/inet/networklayer/ted/Ted.cc)
- [src/inet/networklayer/ted/Ted.h](src/inet/networklayer/ted/Ted.h)
- [src/inet/networklayer/wiseroute/WiseRoute.h](src/inet/networklayer/wiseroute/WiseRoute.h)
- [src/inet/protocolelement/fragmentation/policy/LengthBasedFragmenterPolicy.cc](src/inet/protocolelement/fragmentation/policy/LengthBasedFragmenterPolicy.cc)
- [src/inet/transportlayer/sctp/SctpSendStream.cc](src/inet/transportlayer/sctp/SctpSendStream.cc)
- [src/inet/transportlayer/udp/Udp.cc](src/inet/transportlayer/udp/Udp.cc)
- [src/inet/transportlayer/udp/Udp.h](src/inet/transportlayer/udp/Udp.h)

</details>



## Purpose and Scope

This document describes INET's implementation of the network protocol stack, covering all layers from the physical radio up through transport protocols. It explains the layered architecture, how packets flow between layers, the specific protocol implementations at each layer, and the mechanisms for protocol identification and dispatch.

For information about protocol identification mechanisms and number mappings, see [Protocol Identification System](#3). For network configuration and routing, see [Network Configuration and Topology](#4). For application layer protocols and traffic generation, see [Application Layer](#2.4).

## Stack Architecture Overview

INET implements a complete network protocol stack organized into distinct layers following the OSI/TCP-IP model. Each layer communicates with adjacent layers through well-defined interfaces using gates for message passing and tags for metadata attachment.

### High-Level Layer Organization

```mermaid
graph TB
    APP["Application Layer<br/>UdpApp, TcpApp, NetPerfMeter"]
    TRANSPORT["Transport Layer<br/>Udp, Tcp, Sctp"]
    NETWORK["Network Layer<br/>Ipv4, Ipv6, Icmp"]
    LINK["Link Layer<br/>MacProtocolBase<br/>Ieee80211Mac, Ppp, etc."]
    PHY["Physical Layer<br/>IRadio interface"]
    
    APP -->|"gate: transportOut"| TRANSPORT
    TRANSPORT -->|"gate: ipOut"| NETWORK
    NETWORK -->|"gate: queueOut"| LINK
    LINK -->|"gate: lowerLayerOut"| PHY
    
    PHY -->|"gate: upperLayerIn"| LINK
    LINK -->|"gate: queueIn"| NETWORK
    NETWORK -->|"gate: ipIn"| TRANSPORT
    TRANSPORT -->|"gate: transportIn"| APP
```

**Sources:** [src/inet/transportlayer/udp/Udp.cc:119-121](), [src/inet/networklayer/ipv4/Ipv4.cc:112-114](), [src/inet/linklayer/base/MacProtocolBase.cc:39-48]()

### Protocol Stack Component Mapping

```mermaid
graph TB
    subgraph "Application Layer"
        NetPerfMeter["NetPerfMeter<br/>performance testing"]
        UdpApp["UdpBasicApp<br/>UdpSinkApp"]
        TcpApp["TcpServerApp<br/>TcpClientApp"]
    end
    
    subgraph "Transport Layer"
        Udp["Udp<br/>src/transportlayer/udp/Udp.cc"]
        Tcp["Tcp<br/>variants: Reno, Vegas, DcTcp"]
        Sctp["Sctp<br/>multi-streaming"]
    end
    
    subgraph "Network Layer"
        Ipv4["Ipv4<br/>src/networklayer/ipv4/Ipv4.cc"]
        Ipv6["Ipv6<br/>src/networklayer/ipv6/Ipv6.cc"]
        Icmp["Icmp<br/>src/networklayer/ipv4/Icmp.cc"]
        Icmpv6["Icmpv6"]
    end
    
    subgraph "Link Layer - Wired"
        Ppp["Ppp<br/>src/linklayer/ppp/Ppp.cc"]
        EtherMac["EtherMac<br/>CSMA/CD"]
    end
    
    subgraph "Link Layer - Wireless"
        Ieee80211Mac["Ieee80211Mac<br/>src/linklayer/ieee80211/mac/Ieee80211Mac.cc"]
        Ieee802154Mac["Ieee802154Mac<br/>src/linklayer/ieee802154/Ieee802154Mac.cc"]
        XMac["XMac<br/>src/linklayer/xmac/XMac.cc"]
        BMac["BMac<br/>src/linklayer/bmac/BMac.cc"]
        LMac["LMac<br/>src/linklayer/lmac/LMac.cc"]
        CsmaCaMac["CsmaCaMac<br/>src/linklayer/csmaca/CsmaCaMac.cc"]
    end
    
    subgraph "Link Layer - Special"
        AckingMac["AckingMac<br/>src/linklayer/acking/AckingMac.cc"]
        ShortcutMac["ShortcutMac<br/>zero-delay ideal"]
        Loopback["Loopback<br/>local echo"]
    end
    
    subgraph "Physical Layer"
        IRadio["IRadio interface<br/>setRadioMode<br/>transmissionStateChanged"]
    end
    
    NetPerfMeter --> Udp
    NetPerfMeter --> Tcp
    UdpApp --> Udp
    TcpApp --> Tcp
    
    Udp --> Ipv4
    Udp --> Ipv6
    Tcp --> Ipv4
    Tcp --> Ipv6
    Sctp --> Ipv4
    
    Ipv4 --> Icmp
    Ipv6 --> Icmpv6
    
    Ipv4 --> Ppp
    Ipv4 --> EtherMac
    Ipv4 --> Ieee80211Mac
    Ipv6 --> Ppp
    Ipv6 --> EtherMac
    Ipv6 --> Ieee80211Mac
    
    Ppp --> IRadio
    Ieee80211Mac --> IRadio
    Ieee802154Mac --> IRadio
    XMac --> IRadio
    BMac --> IRadio
    LMac --> IRadio
    CsmaCaMac --> IRadio
    AckingMac --> IRadio
```

**Sources:** [src/inet/common/Protocol.cc:88-160](), [src/inet/linklayer/base/MacProtocolBase.cc:1-86]()

## Transport Layer

### UDP Implementation

The `Udp` class at [src/inet/transportlayer/udp/Udp.cc]() implements the User Datagram Protocol with the following key capabilities:

**Socket Management:**
- Maintains `socketsByIdMap` mapping socket IDs to socket descriptors [src/inet/transportlayer/udp/Udp.cc:89]()
- Maintains `socketsByPortMap` for port-based lookups [src/inet/transportlayer/udp/Udp.cc:90]()
- Ephemeral port allocation from range 1024-5000 [src/inet/transportlayer/udp/Udp.h:61-63]()

**Key Operations:**
- `bind()`: Associate socket with local address/port [src/inet/transportlayer/udp/Udp.cc:295-328]()
- `connect()`: Set default remote address/port [src/inet/transportlayer/udp/Udp.cc:384-397]()
- `processUDPPacket()`: Handle incoming UDP packets [src/inet/transportlayer/udp/Udp.cc:912-1050]()
- `handleUpperPacket()`: Process packets from applications [src/inet/transportlayer/udp/Udp.cc:705-801]()

**Multicast Support:**
The UDP implementation provides comprehensive multicast functionality through the `MulticastMembership` structure [src/inet/transportlayer/udp/Udp.h:65-72]():

```mermaid
graph LR
    SockDesc["SockDesc<br/>socket descriptor"]
    MulticastMembership["MulticastMembership<br/>multicastAddress<br/>interfaceId<br/>filterMode<br/>sourceList"]
    NetworkInterface["NetworkInterface<br/>actual interface"]
    
    SockDesc -->|"multicastMembershipTable"| MulticastMembership
    MulticastMembership -->|"interfaceId"| NetworkInterface
    
    JoinOp["joinMulticastGroups()<br/>line 451-486"]
    LeaveOp["leaveMulticastGroups()<br/>line 507-539"]
    BlockOp["blockMulticastSources()<br/>line 541-569"]
    UnblockOp["unblockMulticastSources()<br/>line 571-600"]
    
    JoinOp --> MulticastMembership
    LeaveOp --> MulticastMembership
    BlockOp --> MulticastMembership
    UnblockOp --> MulticastMembership
```

**Checksum Computation:**
UDP checksums are computed using a pseudo-header containing network layer information [src/inet/transportlayer/udp/Udp.cc:836-864]():

```mermaid
graph LR
    TransportPseudoHeader["TransportPseudoHeader<br/>srcAddress<br/>destAddress<br/>networkProtocolId<br/>protocolId<br/>packetLength"]
    UdpHeader["UdpHeader<br/>sourcePort<br/>destinationPort<br/>totalLengthField"]
    UdpData["UDP payload data"]
    
    TransportPseudoHeader --> ChecksumCalc["internetChecksum()<br/>line 856"]
    UdpHeader --> ChecksumCalc
    UdpData --> ChecksumCalc
    ChecksumCalc --> Checksum["16-bit checksum<br/>0x0000 → 0xFFFF"]
```

**Sources:** [src/inet/transportlayer/udp/Udp.cc:50-864](), [src/inet/transportlayer/udp/Udp.h:56-186]()

### TCP Implementation

TCP is implemented with multiple congestion control variants. The base `Tcp` module provides connection management, while pluggable algorithms handle congestion control.

**Sources:** [src/inet/common/Protocol.cc:152]()

### SCTP Implementation

SCTP provides multi-streaming capabilities with configurable stream priorities and delivery guarantees.

**Sources:** [src/inet/common/Protocol.cc:148]()

## Network Layer

### IPv4 Implementation

The `Ipv4` class [src/inet/networklayer/ipv4/Ipv4.cc]() implements the Internet Protocol version 4 with the following architecture:

**Core Components:**
```mermaid
graph TB
    Ipv4["Ipv4<br/>main module"]
    IIpv4RoutingTable["IIpv4RoutingTable<br/>routing table"]
    IInterfaceTable["IInterfaceTable<br/>network interfaces"]
    IArp["IArp<br/>address resolution"]
    Icmp["Icmp<br/>error messaging"]
    
    NetfilterHooks["Netfilter Hooks<br/>PREROUTING<br/>LOCAL_IN<br/>FORWARD<br/>LOCAL_OUT<br/>POSTROUTING"]
    
    Ipv4 -->|"rt reference"| IIpv4RoutingTable
    Ipv4 -->|"ift reference"| IInterfaceTable
    Ipv4 -->|"arp reference"| IArp
    Ipv4 -->|"icmp reference"| Icmp
    Ipv4 -->|"implements"| NetfilterHooks
```

**Packet Processing Pipeline:**

The IPv4 module implements a multi-stage processing pipeline with netfilter hooks at strategic points [src/inet/networklayer/ipv4/Ipv4.cc:226-379]():

```mermaid
graph TB
    RxFromLower["handleIncomingDatagram()<br/>line 226"]
    Prerouting["datagramPreRoutingHook()<br/>line 274"]
    LocalCheck{"Local address?"}
    ForwardCheck{"Forwarding enabled?"}
    BroadcastCheck{"Broadcast?"}
    
    Reassemble["reassembleAndDeliver()<br/>line 1266-1352"]
    Forward["datagramForwardHook()<br/>line 625"]
    LocalOut["datagramLocalOutHook()<br/>line 414"]
    PostRouting["fragmentPostRouting()<br/>line 1074-1115"]
    
    RxFromLower --> Prerouting
    Prerouting --> LocalCheck
    LocalCheck -->|"Yes"| Reassemble
    LocalCheck -->|"No"| BroadcastCheck
    BroadcastCheck -->|"Yes"| Reassemble
    BroadcastCheck -->|"No"| ForwardCheck
    ForwardCheck -->|"Yes"| Forward
    Forward --> PostRouting
    
    TxFromUpper["handlePacketFromHL()<br/>line 382"]
    Encapsulate["encapsulate()<br/>line 1353-1434"]
    
    TxFromUpper --> Encapsulate
    Encapsulate --> LocalOut
    LocalOut --> PostRouting
    PostRouting --> SendToLink["send to link layer"]
```

**Fragmentation and Reassembly:**

IPv4 handles fragmentation when packets exceed the MTU [src/inet/networklayer/ipv4/Ipv4.cc:1074-1232]():

- `fragmentPostRouting()`: Splits large packets based on interface MTU [src/inet/networklayer/ipv4/Ipv4.cc:1074-1115]()
- `fragmentDatagram()`: Creates fragment packets with correct offset and MF flag [src/inet/networklayer/ipv4/Ipv4.cc:1117-1232]()
- `Ipv4FragBuf`: Reassembles fragments based on identification field [src/inet/networklayer/ipv4/Ipv4FragBuf.h]()

**Multicast Support:**

IPv4 supports multicast forwarding through `forwardMulticastPacket()` [src/inet/networklayer/ipv4/Ipv4.cc:683-762]():

```mermaid
graph LR
    MulticastPacket["Multicast packet<br/>destAddr.isMulticast()"]
    RouteTable["Ipv4MulticastRoute<br/>source, group<br/>inInterface<br/>outInterfaces[]"]
    RPF["RPF Check<br/>Reverse Path Forwarding"]
    Forward["Forward to<br/>each outInterface"]
    
    MulticastPacket --> RouteTable
    RouteTable --> RPF
    RPF -->|"pass"| Forward
    RPF -->|"fail"| Drop["Drop packet<br/>ipv4DataOnNonrpfSignal"]
```

**Sources:** [src/inet/networklayer/ipv4/Ipv4.cc:1-1584](), [src/inet/networklayer/ipv4/Ipv4.h:1-247]()

### IPv6 Implementation

The `Ipv6` class [src/inet/networklayer/ipv6/Ipv6.cc]() implements Internet Protocol version 6 with support for extension headers, neighbor discovery, and address autoconfiguration.

**Key Differences from IPv4:**
- No fragmentation by routers (only by source) [src/inet/networklayer/ipv6/Ipv6.cc:850-945]()
- Extension header chain processing [src/inet/networklayer/ipv6/Ipv6.cc:946-1090]()
- Mandatory neighbor discovery via ICMPv6 [src/inet/networklayer/icmpv6/Ipv6NeighbourDiscovery.cc]()

**Sources:** [src/inet/networklayer/ipv6/Ipv6.cc:1-1709]()

### ICMP Error Handling

The `Icmp` class generates error messages for IPv4 [src/inet/networklayer/ipv4/Icmp.cc]():

**Error Message Types:**
- `ICMP_DESTINATION_UNREACHABLE`: No route found [src/inet/networklayer/ipv4/Icmp.cc:154-186]()
- `ICMP_TIME_EXCEEDED`: TTL expired [src/inet/networklayer/ipv4/Icmp.cc:188-218]()
- `ICMP_PARAMETER_PROBLEM`: Header errors [src/inet/networklayer/ipv4/Icmp.cc:220-252]()

Each error message includes a quote from the original datagram (configurable via `quoteLength` parameter) [src/inet/networklayer/ipv4/Icmp.cc:40-45]().

**Sources:** [src/inet/networklayer/ipv4/Icmp.cc:1-407]()

## Link Layer (MAC Protocols)

All MAC protocols inherit from `MacProtocolBase` [src/inet/linklayer/base/MacProtocolBase.cc]() which provides:

- Interface registration [src/inet/linklayer/base/MacProtocolBase.cc:54-59]()
- Gate management (`upperLayerIn/Out`, `lowerLayerIn/Out`) [src/inet/linklayer/base/MacProtocolBase.cc:43-46]()
- Common lifecycle handling [src/inet/linklayer/base/MacProtocolBase.cc:80-151]()

### MAC Protocol Hierarchy

```mermaid
graph TB
    LayeredProtocolBase["LayeredProtocolBase<br/>lifecycle management"]
    MacProtocolBase["MacProtocolBase<br/>src/linklayer/base/MacProtocolBase.cc<br/>interface registration<br/>gate management"]
    
    LayeredProtocolBase --> MacProtocolBase
    
    MacProtocolBase --> Wired["Wired MACs"]
    MacProtocolBase --> Wireless["Wireless MACs"]
    MacProtocolBase --> Special["Special MACs"]
    
    Wired --> Ppp["Ppp<br/>point-to-point"]
    Wired --> EtherMac["EtherMac<br/>CSMA/CD"]
    
    Wireless --> Ieee80211Mac["Ieee80211Mac<br/>DCF/HCF/PCF/MCF"]
    Wireless --> Ieee802154Mac["Ieee802154Mac<br/>CSMA/CA"]
    Wireless --> LowPower["Low-Power MACs"]
    
    LowPower --> XMac["XMac<br/>preamble sampling"]
    LowPower --> BMac["BMac<br/>low-power listen"]
    LowPower --> LMac["LMac<br/>TDMA slots"]
    
    Wireless --> CsmaCaMac["CsmaCaMac<br/>generic CSMA/CA"]
    
    Special --> AckingMac["AckingMac<br/>ideal ACKs"]
    Special --> ShortcutMac["ShortcutMac<br/>zero delay"]
    Special --> Loopback["Loopback<br/>local echo"]
```

**Sources:** [src/inet/linklayer/base/MacProtocolBase.cc:16-151]()

### IEEE 802.11 MAC

The `Ieee80211Mac` class [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.cc]() implements the most complex MAC protocol with modular coordination functions:

**Module Structure:**
```mermaid
graph TB
    Ieee80211Mac["Ieee80211Mac<br/>main module<br/>line 36"]
    
    Mib["Ieee80211Mib<br/>MIB data<br/>qos, mode, address<br/>bssData, stationData"]
    
    Ds["IDs<br/>distribution service<br/>frame forwarding"]
    Rx["IRx<br/>reception handler<br/>frame validation"]
    Tx["ITx<br/>transmission handler<br/>frame transmission"]
    
    Dcf["Dcf<br/>Distributed Coordination<br/>basic CSMA/CA"]
    Hcf["Hcf<br/>Hybrid Coordination<br/>QoS support"]
    Pcf["Pcf<br/>Point Coordination<br/>contention-free"]
    Mcf["Mcf<br/>Mesh Coordination<br/>mesh networking"]
    
    Ieee80211Mac -->|"mib reference"| Mib
    Ieee80211Mac -->|"ds submodule"| Ds
    Ieee80211Mac -->|"rx submodule"| Rx
    Ieee80211Mac -->|"tx submodule"| Tx
    
    Ieee80211Mac -->|"dcf submodule"| Dcf
    Ieee80211Mac -->|"hcf submodule"| Hcf
    Ieee80211Mac -->|"pcf submodule"| Pcf
    Ieee80211Mac -->|"mcf submodule"| Mcf
    
    IRadio["IRadio<br/>physical layer"]
    Ieee80211Mac -->|"radio reference"| IRadio
```

**Frame Processing Flow:**

```mermaid
graph LR
    UpperPacket["handleUpperPacket()<br/>line 154-181"]
    Encapsulate["encapsulate()<br/>adds MAC header<br/>line 232-267"]
    ProcessUpper["processUpperFrame()<br/>line 376-386"]
    
    CoordFunc{"QoS enabled?"}
    DcfProcess["dcf->processUpperFrame()<br/>basic access"]
    HcfProcess["hcf->processUpperFrame()<br/>QoS access"]
    
    LowerPacket["handleLowerPacket()<br/>line 183-195"]
    RxCheck["rx->lowerFrameReceived()<br/>validation"]
    ProcessLower["processLowerFrame()<br/>line 388-397"]
    
    UpperPacket --> Encapsulate
    Encapsulate --> ProcessUpper
    ProcessUpper --> CoordFunc
    CoordFunc -->|"No"| DcfProcess
    CoordFunc -->|"Yes"| HcfProcess
    
    LowerPacket --> RxCheck
    RxCheck -->|"valid"| ProcessLower
    RxCheck -->|"corrupted"| CorruptedHandler["corruptedFrameReceived()"]
```

**Radio Mode Management:**

The MAC coordinates with the physical layer through radio mode changes [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.cc:306-327]():

- Subscribes to `radioModeChangedSignal`, `transmissionStateChangedSignal`, `receptionStateChangedSignal`
- Calls `configureRadioMode()` to switch between TRANSMITTER/RECEIVER [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.cc:329-338]()
- Handles `transmissionStateChanged`: switches to RECEIVER after transmission completes [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.cc:314-323]()

**Sources:** [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.cc:1-420](), [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.h:1-102]()

### PPP (Point-to-Point Protocol)

The `Ppp` class [src/inet/linklayer/ppp/Ppp.cc]() implements point-to-point links with the following characteristics:

**Connection Management:**
```mermaid
graph LR
    PhysOutGate["physOutGate<br/>output gate"]
    DatarateChannel["datarateChannel<br/>transmission channel"]
    Connected{"Connected?"}
    
    StartTx["startTransmitting()<br/>line 172-200"]
    EndTxEvent["endTransmissionEvent<br/>scheduled at finish time"]
    TxComplete["transmission complete<br/>line 216-226"]
    
    PhysOutGate --> Connected
    Connected -->|"Yes"| DatarateChannel
    Connected -->|"No"| NotConnected["carrier=false<br/>drop packets"]
    
    DatarateChannel --> StartTx
    StartTx --> EndTxEvent
    EndTxEvent --> TxComplete
```

**Dynamic Connection Handling:**

PPP handles dynamic connection/disconnection by subscribing to model change notifications [src/inet/linklayer/ppp/Ppp.cc:89-123]():

- `POST_MODEL_CHANGE`: Updates datarate when connection established [src/inet/linklayer/ppp/Ppp.cc:102-116]()
- `PRE_MODEL_CHANGE`: Aborts ongoing transmission when connection broken [src/inet/linklayer/ppp/Ppp.cc:117-122]()
- `refreshOutGateConnection()`: Updates interface carrier state and datarate [src/inet/linklayer/ppp/Ppp.cc:125-170]()

**Encapsulation:**

PPP frames include protocol identification [src/inet/linklayer/ppp/Ppp.cc:326-348]():
- `PppHeader` contains protocol number from `ProtocolGroup::getPppProtocolGroup()` [src/inet/linklayer/ppp/Ppp.cc:329]()
- `PppTrailer` for frame check sequence [src/inet/linklayer/ppp/Ppp.cc:331]()

**Sources:** [src/inet/linklayer/ppp/Ppp.cc:1-389](), [src/inet/linklayer/ppp/Ppp.h:1-81]()

### Low-Power MAC Protocols

Three specialized MAC protocols optimize for battery-constrained scenarios through duty-cycling:

#### X-MAC (Preamble Sampling)

The `XMac` class [src/inet/linklayer/xmac/XMac.cc]() uses preamble sampling with early acknowledgment:

**State Machine:**
```mermaid
graph TB
    INIT["INIT<br/>initial state"]
    SLEEP["SLEEP<br/>radio off"]
    CCA["CCA<br/>clear channel assessment"]
    SEND_PREAMBLE["SEND_PREAMBLE<br/>alternating TX/RX"]
    SEND_DATA["SEND_DATA<br/>transmit data"]
    WAIT_DATA["WAIT_DATA<br/>receive data"]
    SEND_ACK["SEND_ACK<br/>transmit ACK"]
    
    INIT -->|"XMAC_START"| SLEEP
    SLEEP -->|"XMAC_WAKE_UP<br/>periodic"| CCA
    CCA -->|"channel busy<br/>XMAC_PREAMBLE"| SEND_ACK
    CCA -->|"channel free<br/>has data"| SEND_PREAMBLE
    CCA -->|"channel free<br/>no data"| SLEEP
    SEND_PREAMBLE -->|"XMAC_ACK received"| SEND_DATA
    SEND_PREAMBLE -->|"timeout"| SEND_DATA
    SEND_DATA -->|"complete"| SLEEP
    WAIT_DATA -->|"XMAC_DATA"| SEND_ACK
    SEND_ACK -->|"complete"| SLEEP
```

**Key Innovation:**
X-MAC sends short preamble bursts instead of one long preamble. Receivers can interrupt the preamble by sending an early ACK [src/inet/linklayer/xmac/XMac.cc:329-378]().

**Sources:** [src/inet/linklayer/xmac/XMac.cc:1-753]()

#### B-MAC (Low-Power Listen)

The `BMac` class [src/inet/linklayer/bmac/BMac.cc]() uses low-power listening with long preambles:

**Duty-Cycling:**
- Periodic wakeup: `scheduleAfter(dblrand() * slotDuration, wakeup)` [src/inet/linklayer/bmac/BMac.cc:215]()
- CCA check duration: configurable `checkInterval` [src/inet/linklayer/bmac/BMac.cc:37]()
- Preamble duration: full `slotDuration` to ensure all neighbors wake during transmission [src/inet/linklayer/bmac/BMac.cc:252]()

**Sources:** [src/inet/linklayer/bmac/BMac.cc:1-709]()

#### L-MAC (TDMA Slots)

The `LMac` class [src/inet/linklayer/lmac/LMac.cc]() uses time-division multiple access with distributed slot selection:

**Slot Structure:**
```mermaid
graph LR
    Slot0["Slot 0<br/>node 0"]
    Slot1["Slot 1<br/>node 1"]
    SlotN["Slot N<br/>node N"]
    Frame["Frame<br/>repeats"]
    
    Slot0 --> Slot1
    Slot1 --> SlotN
    SlotN --> Frame
    Frame --> Slot0
    
    ControlPhase["Control Phase<br/>send occupancy info"]
    DataPhase["Data Phase<br/>send data packets"]
    
    Slot0 --> ControlPhase
    ControlPhase --> DataPhase
```

**Slot Selection Algorithm:**
Nodes automatically select free slots by listening to control packets announcing occupied slots [src/inet/linklayer/lmac/LMac.cc:236-344]().

**Sources:** [src/inet/linklayer/lmac/LMac.cc:1-628]()

### IEEE 802.15.4 MAC

The `Ieee802154Mac` class [src/inet/linklayer/ieee802154/Ieee802154Mac.cc]() implements CSMA/CA for wireless sensor networks:

**CSMA/CA with Backoff:**
```mermaid
graph TB
    IDLE["IDLE_1<br/>waiting for data"]
    BACKOFF["BACKOFF_2<br/>random delay"]
    CCA["CCA_3<br/>clear channel assessment"]
    TRANSMIT["TRANSMITFRAME_4<br/>send frame"]
    WAIT_ACK["WAITACK_5<br/>expecting ACK"]
    WAIT_SIFS["WAITSIFS_6<br/>short IFS"]
    TRANSMITACK["TRANSMITACK_7<br/>send ACK"]
    
    IDLE -->|"EV_SEND_REQUEST"| BACKOFF
    BACKOFF -->|"backoff expired"| CCA
    CCA -->|"channel idle"| TRANSMIT
    CCA -->|"channel busy"| BACKOFF
    TRANSMIT -->|"useMACAcks"| WAIT_ACK
    TRANSMIT -->|"no ACK needed"| IDLE
    WAIT_ACK -->|"ACK received"| IDLE
    WAIT_ACK -->|"timeout"| BACKOFF
    
    IDLE -->|"frame received"| WAIT_SIFS
    WAIT_SIFS -->|"SIFS expired"| TRANSMITACK
    TRANSMITACK -->|"ACK sent"| IDLE
```

**Backoff Methods:**
- Exponential: `macMinBE` to `macMaxBE` [src/inet/linklayer/ieee802154/Ieee802154Mac.cc:76-80]()
- Linear: increment by fixed amount [src/inet/linklayer/ieee802154/Ieee802154Mac.cc:82-84]()
- Constant: fixed contention window [src/inet/linklayer/ieee802154/Ieee802154Mac.cc:85-87]()

**Sources:** [src/inet/linklayer/ieee802154/Ieee802154Mac.cc:1-927]()

### Generic CSMA/CA MAC

The `CsmaCaMac` class [src/inet/linklayer/csmaca/CsmaCaMac.cc]() provides a flexible CSMA/CA implementation:

**FSM States:**
```mermaid
graph LR
    IDLE["IDLE"]
    DEFER["DEFER<br/>medium busy"]
    WAITDIFS["WAITDIFS<br/>DIFS timer"]
    BACKOFF["BACKOFF<br/>random backoff"]
    TRANSMIT["TRANSMIT<br/>send frame"]
    WAITACK["WAITACK<br/>wait for ACK"]
    RECEIVE["RECEIVE<br/>receiving frame"]
    WAITSIFS["WAITSIFS<br/>SIFS timer"]
    TRANSMITACK["TRANSMITACK<br/>send ACK"]
    
    IDLE --> DEFER
    IDLE --> WAITDIFS
    DEFER --> WAITDIFS
    WAITDIFS --> BACKOFF
    BACKOFF --> TRANSMIT
    TRANSMIT --> WAITACK
    WAITACK --> IDLE
    RECEIVE --> WAITSIFS
    WAITSIFS --> TRANSMITACK
    TRANSMITACK --> IDLE
```

**Configurable Parameters:**
- `sifsTime`: Short Inter-Frame Space [src/inet/linklayer/csmaca/CsmaCaMac.cc:61]()
- `difsTime`: DCF Inter-Frame Space [src/inet/linklayer/csmaca/CsmaCaMac.cc:62]()
- `cwMin`, `cwMax`: Contention window range [src/inet/linklayer/csmaca/CsmaCaMac.cc:63-64]()
- `retryLimit`: Maximum retransmission attempts [src/inet/linklayer/csmaca/CsmaCaMac.cc:66]()

**Sources:** [src/inet/linklayer/csmaca/CsmaCaMac.cc:1-476]()

### Ideal MACs

#### AckingMac

The `AckingMac` class [src/inet/linklayer/acking/AckingMac.cc]() provides perfect acknowledgments for testing:

**Features:**
- Optional ACK support via `useAck` parameter [src/inet/linklayer/acking/AckingMac.cc:46]()
- Configurable ACK timeout [src/inet/linklayer/acking/AckingMac.cc:47]()
- Full-duplex or half-duplex mode [src/inet/linklayer/acking/AckingMac.cc:45]()
- Link break detection [src/inet/linklayer/acking/AckingMac.cc:60]()

**Sources:** [src/inet/linklayer/acking/AckingMac.cc:1-215]()

## Protocol Identification and Dispatch

### Protocol Registry

The `Protocol` class [src/inet/common/Protocol.cc]() provides a global registry of all protocols:

**Registration Mechanism:**
```mermaid
graph LR
    Protocol["Protocol constructor<br/>line 24-34"]
    IdMap["idToProtocol map<br/>line 12-16"]
    NameMap["nameToProtocol map<br/>line 18-22"]
    
    Protocol -->|"register by ID"| IdMap
    Protocol -->|"register by name"| NameMap
    
    FindById["Protocol::getProtocol(id)<br/>line 49-56"]
    FindByName["Protocol::getProtocol(name)<br/>line 64-71"]
    
    IdMap --> FindById
    NameMap --> FindByName
```

Each protocol has:
- Unique auto-incrementing `id` [src/inet/common/Protocol.cc:25]()
- String `name` (e.g., "udp", "tcp") [src/inet/common/Protocol.cc:26]()
- Optional descriptive name [src/inet/common/Protocol.cc:27]()
- Layer assignment (Physical, Link, Network, Transport) [src/inet/common/Protocol.cc:28]()

**Standard Protocol Instances:**
```cpp
const Protocol Protocol::udp("udp", "UDP", Protocol::TransportLayer);      // line 157
const Protocol Protocol::tcp("tcp", "TCP", Protocol::TransportLayer);      // line 152
const Protocol Protocol::ipv4("ipv4", "IPv4", Protocol::NetworkLayer);     // line 128
const Protocol Protocol::ipv6("ipv6", "IPv6", Protocol::NetworkLayer);     // line 129
const Protocol Protocol::ieee80211Mac("ieee80211mac", "IEEE 802.11 MAC", Protocol::LinkLayer); // line 114
```

**Sources:** [src/inet/common/Protocol.cc:1-179](), [src/inet/common/Protocol.h:1-150]()

### Protocol Groups (Number Mappings)

The `ProtocolGroup` class [src/inet/common/ProtocolGroup.cc]() maps protocol numbers to Protocol instances for each encapsulation context:

**Protocol Number Mappings:**
```mermaid
graph TB
    ProtocolGroup["ProtocolGroup<br/>bidirectional mapping"]
    
    Ethertype["Ethertype Group<br/>line 74-99"]
    PPP["PPP Protocol Group<br/>line 102-111"]
    IP["IP Protocol Group<br/>line 114-143"]
    IEEE8022["IEEE 802.2 LLC Group<br/>line 150-155"]
    TCP["TCP Port Group<br/>line 163-170"]
    UDP["UDP Port Group<br/>line 157-161"]
    
    ProtocolGroup --> Ethertype
    ProtocolGroup --> PPP
    ProtocolGroup --> IP
    ProtocolGroup --> IEEE8022
    ProtocolGroup --> TCP
    ProtocolGroup --> UDP
    
    EthertypeEx["0x0800 → ipv4<br/>0x0806 → arp<br/>0x86DD → ipv6"]
    IPEx["1 → icmpv4<br/>6 → tcp<br/>17 → udp<br/>58 → icmpv6"]
    
    Ethertype -.-> EthertypeEx
    IP -.-> IPEx
```

**Usage Pattern:**
```mermaid
sequenceDiagram
    participant Sender
    participant ProtocolGroup
    participant Receiver
    
    Sender->>ProtocolGroup: getProtocolNumber(&Protocol::ipv4)
    ProtocolGroup-->>Sender: 0x0800
    Note over Sender: Set EtherType = 0x0800
    Sender->>Receiver: Ethernet frame
    Receiver->>ProtocolGroup: getProtocol(0x0800)
    ProtocolGroup-->>Receiver: &Protocol::ipv4
    Note over Receiver: Dispatch to IPv4 module
```

**Accessor Methods:**
- `getEthertypeProtocolGroup()`: For Ethernet encapsulation [src/inet/common/ProtocolGroup.cc:195-199]()
- `getIpProtocolGroup()`: For IP protocol field [src/inet/common/ProtocolGroup.cc:213-217]()
- `getPppProtocolGroup()`: For PPP protocol field [src/inet/common/ProtocolGroup.cc:207-211]()
- `getTcpProtocolGroup()`: For TCP port numbers [src/inet/common/ProtocolGroup.cc:231-235]()
- `getUdpProtocolGroup()`: For UDP port numbers [src/inet/common/ProtocolGroup.cc:237-241]()

**Sources:** [src/inet/common/ProtocolGroup.cc:1-251]()

## Inter-Layer Communication

### Message Passing via Gates

Modules communicate through OMNeT++ gates defined in `MacProtocolBase`:

```mermaid
graph TB
    UpperLayer["Upper Layer<br/>Network/Transport"]
    MacModule["MAC Module<br/>MacProtocolBase"]
    LowerLayer["Lower Layer<br/>Physical"]
    
    UpperLayer -->|"upperLayerIn<br/>gate ID stored"| MacModule
    MacModule -->|"upperLayerOut<br/>sendUp()"| UpperLayer
    
    MacModule -->|"lowerLayerOut<br/>sendDown()"| LowerLayer
    LowerLayer -->|"lowerLayerIn<br/>gate ID stored"| MacModule
    
    HandleUpper["handleUpperPacket()<br/>from network layer"]
    HandleLower["handleLowerPacket()<br/>from physical layer"]
    
    MacModule --> HandleUpper
    MacModule --> HandleLower
```

Gate IDs are stored during initialization [src/inet/linklayer/base/MacProtocolBase.cc:42-46]():
- `upperLayerInGateId = findGate("upperLayerIn")`
- `upperLayerOutGateId = findGate("upperLayerOut")`
- `lowerLayerInGateId = findGate("lowerLayerIn")`
- `lowerLayerOutGateId = findGate("lowerLayerOut")`

**Sources:** [src/inet/linklayer/base/MacProtocolBase.cc:39-86]()

### Metadata via Tags

Packets carry metadata through tag objects attached to the packet:

**Common Tag Types:**
```mermaid
graph TB
    Packet["Packet<br/>carries data chunks"]
    
    ProtocolTags["Protocol Tags"]
    AddressTags["Address Tags"]
    InterfaceTags["Interface Tags"]
    QoSTags["QoS Tags"]
    
    Packet --> ProtocolTags
    Packet --> AddressTags
    Packet --> InterfaceTags
    Packet --> QoSTags
    
    PacketProtocolTag["PacketProtocolTag<br/>current protocol"]
    DispatchProtocolReq["DispatchProtocolReq<br/>next protocol"]
    
    MacAddressReq["MacAddressReq<br/>dest MAC address"]
    MacAddressInd["MacAddressInd<br/>src MAC address"]
    L3AddressReq["L3AddressReq<br/>dest IP address"]
    L3AddressInd["L3AddressInd<br/>src IP address"]
    
    InterfaceReq["InterfaceReq<br/>outgoing interface"]
    InterfaceInd["InterfaceInd<br/>incoming interface"]
    
    DscpReq["DscpReq<br/>DSCP value"]
    HopLimitReq["HopLimitReq<br/>TTL/hop limit"]
    UserPriorityReq["UserPriorityReq<br/>802.1p priority"]
    
    ProtocolTags --> PacketProtocolTag
    ProtocolTags --> DispatchProtocolReq
    
    AddressTags --> MacAddressReq
    AddressTags --> MacAddressInd
    AddressTags --> L3AddressReq
    AddressTags --> L3AddressInd
    
    InterfaceTags --> InterfaceReq
    InterfaceTags --> InterfaceInd
    
    QoSTags --> DscpReq
    QoSTags --> HopLimitReq
    QoSTags --> UserPriorityReq
```

**Tag Usage in UDP:**

```mermaid
sequenceDiagram
    participant App
    participant UDP
    participant IP
    
    App->>UDP: Packet with SocketReq
    Note over UDP: getOrCreateSocket(socketId)<br/>line 716
    UDP->>UDP: addTag<L3AddressReq>()<br/>line 718-726
    Note over UDP: Set src/dest addresses
    UDP->>UDP: addTag<HopLimitReq>()<br/>line 758-759
    Note over UDP: Set TTL if configured
    UDP->>UDP: addTag<DscpReq>()<br/>line 761-762
    Note over UDP: Set DSCP if configured
    UDP->>UDP: addTag<DispatchProtocolReq>()<br/>line 793
    Note over UDP: Set next protocol (IPv4/IPv6)
    UDP->>IP: Send packet with tags
```

**Sources:** [src/inet/transportlayer/udp/Udp.cc:705-801](), [src/inet/networklayer/ipv4/Ipv4.cc:382-416]()

## Packet Flow Example

### Complete UDP/IPv4/Ethernet Flow

```mermaid
sequenceDiagram
    participant App as Application
    participant UDP as Udp Module
    participant IPv4 as Ipv4 Module
    participant MAC as EtherMac Module
    participant PHY as Physical Layer
    
    Note over App: User creates packet
    App->>UDP: Packet + SocketReq<br/>dest address/port
    
    Note over UDP: handleUpperPacket()<br/>line 705
    UDP->>UDP: Get socket descriptor<br/>line 716
    UDP->>UDP: Add L3AddressReq tag<br/>line 718-726
    UDP->>UDP: Create UdpHeader<br/>line 773-776
    UDP->>UDP: Compute checksum<br/>line 783-790
    UDP->>UDP: insertAtFront(udpHeader)<br/>line 792
    UDP->>UDP: Add DispatchProtocolReq<br/>Protocol::ipv4, line 793
    
    UDP->>IPv4: send(packet, "ipOut")
    
    Note over IPv4: handlePacketFromHL()<br/>line 382
    IPv4->>IPv4: encapsulate()<br/>line 410
    IPv4->>IPv4: Create Ipv4Header<br/>line 1353-1434
    IPv4->>IPv4: datagramLocalOutHook()<br/>line 414
    IPv4->>IPv4: routeUnicastPacket()<br/>line 579
    IPv4->>IPv4: Find route in table<br/>line 607
    IPv4->>IPv4: Add InterfaceReq tag<br/>line 610
    IPv4->>IPv4: fragmentPostRouting()<br/>line 637
    
    IPv4->>MAC: send(packet, "queueOut")
    
    Note over MAC: handleUpperPacket()<br/>via MacProtocolBase
    MAC->>MAC: Encapsulate in MAC frame
    MAC->>MAC: Wait for medium idle
    MAC->>MAC: startTransmitting()
    
    MAC->>PHY: send(packet, "lowerLayerOut")
    
    Note over PHY: Transmit over medium
    PHY-->>PHY: Medium propagation
    PHY->>MAC: receive(packet)
    
    Note over MAC: handleLowerPacket()
    MAC->>MAC: Check CRC
    MAC->>MAC: decapsulate()
    MAC->>IPv4: send(packet, "queueIn")
    
    Note over IPv4: handleIncomingDatagram()<br/>line 226
    IPv4->>IPv4: datagramPreRoutingHook()<br/>line 274
    IPv4->>IPv4: Check if local address<br/>line 346
    IPv4->>IPv4: reassembleAndDeliver()<br/>line 347
    IPv4->>IPv4: Extract UdpHeader protocol<br/>line 1284
    
    IPv4->>UDP: send(packet, "ipIn")
    
    Note over UDP: processUDPPacket()<br/>line 912
    UDP->>UDP: Extract UdpHeader<br/>line 919-920
    UDP->>UDP: Verify checksum<br/>line 921-974
    UDP->>UDP: Find socket by port<br/>line 976-1024
    UDP->>UDP: decapsulate()<br/>line 1042
    UDP->>UDP: Add SocketInd tag<br/>line 1044
    
    UDP->>App: send(packet, "appOut")
    Note over App: Packet delivered
```

**Sources:** 
- UDP: [src/inet/transportlayer/udp/Udp.cc:705-801](), [src/inet/transportlayer/udp/Udp.cc:912-1050]()
- IPv4: [src/inet/networklayer/ipv4/Ipv4.cc:382-416](), [src/inet/networklayer/ipv4/Ipv4.cc:226-379](), [src/inet/networklayer/ipv4/Ipv4.cc:579-631]()
- MAC: [src/inet/linklayer/base/MacProtocolBase.cc:80-151]()

---

