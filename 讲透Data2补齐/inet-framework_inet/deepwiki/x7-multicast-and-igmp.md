<!-- source: DeepWiki mcp.deepwiki.com · repo inet-framework/inet · extra page Multicast and IGMP · fetched 2026-11-22 -->

# Multicast and IGMP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/inet/broadcast/omnetpp.ini](examples/inet/broadcast/omnetpp.ini)
- [src/inet/applications/tunapp/TunnelApp.cc](src/inet/applications/tunapp/TunnelApp.cc)
- [src/inet/applications/tunapp/TunnelApp.h](src/inet/applications/tunapp/TunnelApp.h)
- [src/inet/linklayer/tun/TunControlInfo.msg](src/inet/linklayer/tun/TunControlInfo.msg)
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
- [src/inet/networklayer/nexthop/NextHopForwarding.cc](src/inet/networklayer/nexthop/NextHopForwarding.cc)
- [src/inet/networklayer/nexthop/NextHopForwarding.h](src/inet/networklayer/nexthop/NextHopForwarding.h)
- [src/inet/transportlayer/udp/Udp.cc](src/inet/transportlayer/udp/Udp.cc)
- [src/inet/transportlayer/udp/Udp.h](src/inet/transportlayer/udp/Udp.h)

</details>



This page documents the implementation of IP multicast and Internet Group Management Protocol (IGMP) in INET. It covers multicast group management at the host and router sides, IGMP protocol versions 2 and 3, integration with IPv4 forwarding, and the UDP socket API for multicast operations.

For IPv6-specific multicast features including Multicast Listener Discovery (MLD), see the IPv6 documentation. For multicast routing protocols like PIM, see the routing protocol documentation.

## Overview

INET provides comprehensive support for IP multicast communication, implementing both host-side group membership and router-side multicast forwarding. The implementation follows the layered architecture:

- **Application Layer**: Applications use UDP sockets to join/leave multicast groups and apply source filters
- **Transport Layer**: UDP manages per-socket multicast memberships and translates them to interface-level operations
- **Network Layer**: IPv4 handles multicast packet forwarding based on routing tables and group memberships
- **IGMP Protocol**: Manages multicast group membership between hosts and routers using IGMPv2 or IGMPv3

```mermaid
graph TB
    subgraph ApplicationLayer["Application Layer"]
        App["UdpApp"]
    end
    
    subgraph TransportLayer["Transport Layer"]
        UdpSocket["UdpSocket"]
        UdpModule["Udp"]
        SockDesc["SockDesc"]
        MembershipTable["MulticastMembershipTable"]
    end
    
    subgraph NetworkLayer["Network Layer"]
        Ipv4Module["Ipv4"]
        Ipv4IntData["Ipv4InterfaceData"]
        IgmpV2["Igmpv2"]
        IgmpV3["Igmpv3"]
    end
    
    subgraph RoutingTables["Routing Infrastructure"]
        McastRoutes["Ipv4MulticastRoute"]
        RoutingTable["IIpv4RoutingTable"]
    end
    
    App -->|joinMulticastGroup<br/>setMulticastSourceFilter| UdpSocket
    UdpSocket -->|UDP_C_SETOPTION_JOIN_MCAST_GRP<br/>UDP_C_SETOPTION_SET_MCAST_SRC_FILTER| UdpModule
    UdpModule --> SockDesc
    SockDesc --> MembershipTable
    UdpModule -->|addMulticastAddressToInterface<br/>changeMulticastGroupMembership| Ipv4IntData
    Ipv4IntData -->|ipv4MulticastChangeSignal| IgmpV2
    Ipv4IntData -->|ipv4MulticastChangeSignal| IgmpV3
    IgmpV2 -->|IgmpQuery<br/>IgmpReport| Ipv4Module
    IgmpV3 -->|Igmpv3Query<br/>Igmpv3Report| Ipv4Module
    Ipv4Module -->|forwardMulticastPacket| McastRoutes
    Ipv4Module -->|isMulticastForwardingEnabled| RoutingTable
```

**Multicast Architecture Overview**

Sources: [src/inet/transportlayer/udp/Udp.cc:451-699](), [src/inet/transportlayer/udp/Udp.h:65-101](), [src/inet/networklayer/ipv4/Ipv4.cc:316-754](), [src/inet/networklayer/ipv4/Igmpv2.cc:141-282](), [src/inet/networklayer/ipv4/Igmpv3.cc:141-249]()

## IGMP Protocol Versions

INET implements two versions of IGMP as separate modules that can be enabled via NED configuration:

| Module | Protocol | RFC | Source Filtering | Key Features |
|--------|----------|-----|------------------|--------------|
| `Igmpv2` | IGMPv2 | RFC 2236 | No | Basic group membership, querier election |
| `Igmpv3` | IGMPv3 | RFC 3376 | Yes | Source-specific multicast (SSM), include/exclude modes |

Both modules implement:
- **Host functionality**: Responding to queries, sending membership reports
- **Router functionality**: Sending queries, maintaining group membership state
- **State machines**: Separate for host groups and router groups
- **Timers**: Query intervals, report delays, group membership timeouts

### Module Selection

A node operates as either a host or router based on `IIpv4RoutingTable::isMulticastForwardingEnabled()`. Routers send periodic queries and track group membership per interface. Hosts respond to queries and send unsolicited reports when joining groups.

Sources: [src/inet/networklayer/ipv4/Igmpv2.h:26-142](), [src/inet/networklayer/ipv4/Igmpv3.h:1-400]()

## IGMPv2 Implementation

The `Igmpv2` module [src/inet/networklayer/ipv4/Igmpv2.cc]() implements the IGMPv2 protocol with separate state machines for hosts and routers.

### Host State Machine

The host-side state machine follows RFC 2236 Section 6:

```mermaid
stateDiagram-v2
    [*] --> IGMP_HGS_NON_MEMBER
    IGMP_HGS_NON_MEMBER --> IGMP_HGS_DELAYING_MEMBER: multicastGroupJoined<br/>sendReport startTimer
    IGMP_HGS_DELAYING_MEMBER --> IGMP_HGS_IDLE_MEMBER: timer expired<br/>sendReport
    IGMP_HGS_DELAYING_MEMBER --> IGMP_HGS_IDLE_MEMBER: report received<br/>cancelTimer
    IGMP_HGS_DELAYING_MEMBER --> IGMP_HGS_DELAYING_MEMBER: query received<br/>resetTimer
    IGMP_HGS_IDLE_MEMBER --> IGMP_HGS_DELAYING_MEMBER: query received<br/>startTimer
    IGMP_HGS_DELAYING_MEMBER --> IGMP_HGS_NON_MEMBER: multicastGroupLeft<br/>sendLeave
    IGMP_HGS_IDLE_MEMBER --> IGMP_HGS_NON_MEMBER: multicastGroupLeft<br/>sendLeave
```

**IGMPv2 Host State Machine**

The host state is tracked per group per interface using `HostGroupData` [src/inet/networklayer/ipv4/Igmpv2.h:48-57]():

```cpp
struct HostGroupData {
    Ipv4Address groupAddr;
    HostGroupState state;      // NON_MEMBER, DELAYING_MEMBER, IDLE_MEMBER
    bool flag;                 // true when we sent the last report
    cMessage *timer;           // report delay timer
};
```

Key methods:
- `processHostGroupTimer()` [src/inet/networklayer/ipv4/Igmpv2.cc:352-373]() - Sends report when timer expires
- `processIgmpMessage()` [src/inet/networklayer/ipv4/Igmpv2.cc:231-282]() - Handles received queries and reports

Sources: [src/inet/networklayer/ipv4/Igmpv2.cc:28-135](), [src/inet/networklayer/ipv4/Igmpv2.h:48-57]()

### Router State Machine

The router maintains both interface-level state (querier vs. non-querier) and per-group state:

```mermaid
stateDiagram-v2
    [*] --> IGMP_RS_INITIAL
    IGMP_RS_INITIAL --> IGMP_RS_QUERIER: configureInterface<br/>sendGeneralQuery startTimer
    IGMP_RS_QUERIER --> IGMP_RS_QUERIER: processQueryTimer<br/>sendGeneralQuery
    IGMP_RS_QUERIER --> IGMP_RS_NON_QUERIER: processIgmpMessage<br/>lower IP query startOtherQuerierTimer
    IGMP_RS_NON_QUERIER --> IGMP_RS_QUERIER: processQueryTimer<br/>other querier timeout sendGeneralQuery
    IGMP_RS_NON_QUERIER --> IGMP_RS_NON_QUERIER: processIgmpMessage<br/>lower IP query restartTimer
```

**IGMPv2 Router Interface State Machine**

Per-group state tracking [src/inet/networklayer/ipv4/Igmpv2.h:60-68]():

```cpp
struct RouterGroupData {
    Ipv4Address groupAddr;
    RouterGroupState state;    // NO_MEMBERS_PRESENT, MEMBERS_PRESENT, 
                              // V1_MEMBERS_PRESENT, CHECKING_MEMBERSHIP
    cMessage *timer;           // group membership timeout
    cMessage *rexmtTimer;      // retransmission timer for group-specific queries
};
```

Router per-group state machine:

```mermaid
stateDiagram-v2
    [*] --> IGMP_RGS_NO_MEMBERS_PRESENT
    IGMP_RGS_NO_MEMBERS_PRESENT --> IGMP_RGS_MEMBERS_PRESENT: report received<br/>startTimer
    IGMP_RGS_MEMBERS_PRESENT --> IGMP_RGS_NO_MEMBERS_PRESENT: timer expired<br/>notifyRouting
    IGMP_RGS_MEMBERS_PRESENT --> IGMP_RGS_CHECKING_MEMBERSHIP: leave received<br/>sendGroupSpecificQuery
    IGMP_RGS_CHECKING_MEMBERSHIP --> IGMP_RGS_MEMBERS_PRESENT: report received<br/>cancelTimer
    IGMP_RGS_CHECKING_MEMBERSHIP --> IGMP_RGS_NO_MEMBERS_PRESENT: timer expired<br/>notifyRouting
```

**IGMPv2 Router Group State Machine**

Router operations:
- `sendGeneralQuery()` [src/inet/networklayer/ipv4/Igmpv2.cc:383-401]() - Sends IGMP_MEMBERSHIP_QUERY to 224.0.0.1
- `sendGroupSpecificQuery()` [src/inet/networklayer/ipv4/Igmpv2.cc:403-423]() - Sends query to specific group address
- `multicastGroupJoined()` [src/inet/networklayer/ipv4/Igmpv2.cc:569-593]() - Emits `ipv4McastChangeSignal` to routing protocol

Sources: [src/inet/networklayer/ipv4/Igmpv2.cc:189-593](), [src/inet/networklayer/ipv4/Igmpv2.h:29-68]()

## IGMPv3 Implementation

The `Igmpv3` module extends IGMPv2 with source-specific multicast support, allowing hosts to express interest in receiving traffic from specific sources or excluding specific sources.

### Source Filtering Modes

IGMPv3 introduces two filter modes per (interface, group) pair defined in [src/inet/networklayer/ipv4/Igmpv3.h:51-56]():

| Filter Mode | Value | Meaning | Record Types |
|-------------|-------|---------|--------------|
| `IGMPV3_FM_INCLUDE` | 1 | Receive only from listed sources | `MODE_IS_INCLUDE`, `CHANGE_TO_INCLUDE_MODE`, `ALLOW_NEW_SOURCES` |
| `IGMPV3_FM_EXCLUDE` | 2 | Receive from all sources except listed | `MODE_IS_EXCLUDE`, `CHANGE_TO_EXCLUDE_MODE`, `BLOCK_OLD_SOURCE` |

Host group data structure [src/inet/networklayer/ipv4/Igmpv3.h:145-161]():

```cpp
struct HostGroupData {
    Ipv4Address groupAddress;
    FilterMode filter;                    // IGMPV3_FM_INCLUDE or IGMPV3_FM_EXCLUDE
    Ipv4AddressVector sourceAddressList;  // sorted source addresses
    cMessage *sourceTimer;
    GroupRecord groupRecordType;
    unsigned char filterMode;
    
    HostGroupData* getOrCreateGroupData(const Ipv4Address& group);
    std::string getStateInfo() const;
};
```

### State Transitions and Reports

When an application changes its multicast source filter, IGMPv3 computes the appropriate report in `multicastSourceListChanged()` [src/inet/networklayer/ipv4/Igmpv3.cc:172-249]():

```mermaid
graph TB
    IncludeA["IGMPV3_FM_INCLUDE A"]
    IncludeB["IGMPV3_FM_INCLUDE B"]
    ExcludeA["IGMPV3_FM_EXCLUDE A"]
    ExcludeB["IGMPV3_FM_EXCLUDE B"]
    
    IncludeA -->|IGMPV3_RT_ALLOW B-A<br/>IGMPV3_RT_BLOCK A-B| IncludeB
    ExcludeA -->|IGMPV3_RT_ALLOW A-B<br/>IGMPV3_RT_BLOCK B-A| ExcludeB
    IncludeA -->|IGMPV3_RT_TO_EX B| ExcludeB
    ExcludeA -->|IGMPV3_RT_TO_IN B| IncludeB
```

**IGMPv3 Filter Mode Transitions**

Implementation logic [src/inet/networklayer/ipv4/Igmpv3.cc:190-236]():

- **INCLUDE(A) → INCLUDE(B)**: Sends `IGMPV3_RT_ALLOW` with `set_complement(B, A)` and `IGMPV3_RT_BLOCK` with `set_complement(A, B)`
- **EXCLUDE(A) → EXCLUDE(B)**: Sends `IGMPV3_RT_ALLOW` with `set_complement(A, B)` and `IGMPV3_RT_BLOCK` with `set_complement(B, A)`
- **INCLUDE(A) → EXCLUDE(B)**: Sends single `IGMPV3_RT_TO_EX` record with source list B
- **EXCLUDE(A) → INCLUDE(B)**: Sends single `IGMPV3_RT_TO_IN` record with source list B

The reports are sent via `sendGroupReport()` [src/inet/networklayer/ipv4/Igmpv3.cc:764-797]() which creates an `Igmpv3Report` message and sends it to destination 224.0.0.22 (IGMPV3_ROUTERS).

Sources: [src/inet/networklayer/ipv4/Igmpv3.cc:172-249](), [src/inet/networklayer/ipv4/Igmpv3.cc:764-797](), [src/inet/networklayer/ipv4/Igmpv3.h:145-161]()

### Group Record Types

IGMPv3 reports contain one or more group records [src/inet/networklayer/ipv4/IgmpMessage.msg:75-85]():

```cpp
class GroupRecord {
    uint8_t recordType;           // Igmpv3GroupRecordType enum
    Ipv4Address groupAddress;
    Ipv4AddressVector sourceList; // sorted source addresses
    uint8_t auxDataLength = 0;
}

class Igmpv3Report extends IgmpMessage {
    type = IGMPV3_MEMBERSHIP_REPORT;
    chunkLength = B(8);           // Plus variable length group records
    GroupRecord groupRecord[];    // array of records
}
```

Record types defined in [src/inet/networklayer/ipv4/IgmpMessage.msg:68-73]():

| Record Type | Value | Name | Purpose |
|-------------|-------|------|---------|
| `MODE_IS_INCLUDE` | 1 | IS_IN | Current state: INCLUDE mode with source list |
| `MODE_IS_EXCLUDE` | 2 | IS_EX | Current state: EXCLUDE mode with source list |
| `CHANGE_TO_INCLUDE_MODE` | 3 | TO_IN | Change to INCLUDE mode |
| `CHANGE_TO_EXCLUDE_MODE` | 4 | TO_EX | Change to EXCLUDE mode |
| `ALLOW_NEW_SOURCES` | 5 | ALLOW | Add sources to filter |
| `BLOCK_OLD_SOURCE` | 6 | BLOCK | Remove sources from filter |

Sources: [src/inet/networklayer/ipv4/IgmpMessage.msg:68-89]()

## UDP Multicast Socket API

Applications interact with multicast through UDP socket operations. The `Udp` module maintains per-socket multicast state.

### Socket Operations

```mermaid
graph LR
    subgraph UdpSocketAPI["UdpSocket API"]
        Join["joinMulticastGroup"]
        JoinSrc["joinMulticastSources"]
        Leave["leaveMulticastGroup"]
        LeaveSrc["leaveMulticastSources"]
        Filter["setMulticastSourceFilter"]
        Block["blockMulticastSources"]
        Unblock["unblockMulticastSources"]
    end
    
    subgraph UdpModule["Udp Module"]
        HandleCmd["handleUpperCommand"]
        JoinGroups["joinMulticastGroups"]
        LeaveGroups["leaveMulticastGroups"]
        SetFilter["setMulticastSourceFilter"]
        BlockSrc["blockMulticastSources"]
        UnblockSrc["unblockMulticastSources"]
        SockDesc["SockDesc"]
        MTable["MulticastMembershipTable"]
    end
    
    subgraph Ipv4Interface["Ipv4InterfaceData"]
        JoinMG["joinMulticastGroup"]
        ChangeMG["changeMulticastGroupMembership"]
        Signal["emit ipv4MulticastChangeSignal"]
    end
    
    Join -->|UDP_C_SETOPTION_JOIN_MCAST_GRP| HandleCmd
    JoinSrc -->|UDP_C_SETOPTION_JOIN_MCAST_SRC| HandleCmd
    Leave -->|UDP_C_SETOPTION_LEAVE_MCAST_GRP| HandleCmd
    LeaveSrc -->|UDP_C_SETOPTION_LEAVE_MCAST_SRC| HandleCmd
    Filter -->|UDP_C_SETOPTION_SET_MCAST_SRC_FILTER| HandleCmd
    Block -->|UDP_C_SETOPTION_BLOCK_MCAST_SRC| HandleCmd
    Unblock -->|UDP_C_SETOPTION_UNBLOCK_MCAST_SRC| HandleCmd
    
    HandleCmd --> JoinGroups
    HandleCmd --> LeaveGroups
    HandleCmd --> SetFilter
    HandleCmd --> BlockSrc
    HandleCmd --> UnblockSrc
    
    JoinGroups --> SockDesc
    LeaveGroups --> SockDesc
    SetFilter --> SockDesc
    BlockSrc --> SockDesc
    UnblockSrc --> SockDesc
    SockDesc --> MTable
    
    JoinGroups --> JoinMG
    SetFilter --> ChangeMG
    ChangeMG --> Signal
```

**UDP Multicast API Flow**

### Multicast Membership Structure

Each UDP socket maintains a table of multicast memberships [src/inet/transportlayer/udp/Udp.h:65-76]():

```cpp
struct MulticastMembership {
    L3Address multicastAddress;
    int interfaceId;                      // -1 = all interfaces
    UdpSourceFilterMode filterMode;       // INCLUDE or EXCLUDE
    std::vector<L3Address> sourceList;    // source addresses
    
    bool isSourceAllowed(L3Address sourceAddr);
};

struct SockDesc {
    MulticastMembershipTable multicastMembershipTable;  // vector of memberships
    int multicastOutputInterfaceId;  // default outgoing interface
    bool multicastLoop;              // loopback to local sockets
};
```

### Key UDP Methods

**Joining a Group** [src/inet/transportlayer/udp/Udp.cc:451-486]():
```cpp
void Udp::joinMulticastGroups(SockDesc *sd, 
                               const std::vector<L3Address>& multicastAddresses,
                               const std::vector<int> interfaceIds)
{
    // Creates MulticastMembership with EXCLUDE mode (all sources)
    // Calls addMulticastAddressToInterface() for each interface
    // For IPv4: calls Ipv4InterfaceData::joinMulticastGroup()
    // For IPv6: calls Ipv6InterfaceData::assignAddress() for multicast addr
}
```

**Source-Specific Multicast** [src/inet/transportlayer/udp/Udp.cc:670-699]():
```cpp
void Udp::setMulticastSourceFilter(SockDesc *sd, NetworkInterface *ie,
                                    L3Address multicastAddress,
                                    UdpSourceFilterMode filterMode,
                                    const std::vector<L3Address>& sourceList)
{
    // Updates membership's filterMode and sourceList
    // Calls NetworkInterface::changeMulticastGroupMembership()
    // Triggers ipv4MulticastChangeSignal which notifies IGMP
}
```

Sources: [src/inet/transportlayer/udp/Udp.cc:451-699](), [src/inet/transportlayer/udp/Udp.h:65-101]()

## IPv4 Multicast Forwarding

The `Ipv4` module handles multicast packet forwarding for both locally-originated and forwarded multicast traffic.

### Multicast Routing Decision

When IPv4 receives a multicast datagram in `preroutingFinish()` [src/inet/networklayer/ipv4/Ipv4.cc:302-380](), it follows this logic:

```mermaid
graph TB
    RxMcast["destAddr.isMulticast"]
    CheckMember{"isMemberOfMulticastGroup<br/>OR<br/>getProtocolId == IP_PROT_IGMP"}
    Deliver["reassembleAndDeliver dup"]
    CheckFwd{"isMulticastForwardingEnabled"}
    CheckScope{"isLinkLocalMulticast"}
    CheckTTL{"getTimeToLive <= 1"}
    PrepFwd["prepareForForwarding<br/>decrement TTL"]
    Forward["forwardMulticastPacket"]
    Drop["delete packet"]
    
    RxMcast --> CheckMember
    CheckMember -->|Yes| Deliver
    Deliver --> CheckFwd
    CheckMember -->|No| CheckFwd
    CheckFwd -->|No| Drop
    CheckFwd -->|Yes| CheckScope
    CheckScope -->|Yes 224.0.0.x| Drop
    CheckScope -->|No| CheckTTL
    CheckTTL -->|Yes| Drop
    CheckTTL -->|No| PrepFwd
    PrepFwd --> Forward
```

**Multicast Packet Reception Flow**

Key code section [src/inet/networklayer/ipv4/Ipv4.cc:316-340]():
```cpp
if (destAddr.isMulticast()) {
    // Check for local delivery
    if (fromIE->getProtocolData<Ipv4InterfaceData>()->isMemberOfMulticastGroup(destAddr) ||
        (rt->isMulticastForwardingEnabled() && ipv4Header->getProtocolId() == IP_PROT_IGMP))
        reassembleAndDeliver(packet->dup());
    
    // Check forwarding conditions
    if (!rt->isMulticastForwardingEnabled()) {
        delete packet;
    }
    else if (destAddr.isLinkLocalMulticast()) {
        delete packet;  // Don't forward link-local
    }
    else if (ipv4Header->getTimeToLive() <= 1) {
        delete packet;  // TTL expired
    }
    else
        forwardMulticastPacket(prepareForForwarding(packet));
}
```

Sources: [src/inet/networklayer/ipv4/Ipv4.cc:316-340]()

### Multicast Packet Forwarding

The `forwardMulticastPacket()` method [src/inet/networklayer/ipv4/Ipv4.cc:683-754]() implements RPF (Reverse Path Forwarding) checks:

```mermaid
graph TB
    Start["forwardMulticastPacket"]
    FindRoute["findBestMatchingMulticastRoute"]
    NotFound{route nullptr}
    Signal["emit ipv4NewMulticastSignal"]
    Retry["retry findBestMatchingMulticastRoute"]
    CheckRPF{"fromIE == getInInterface"}
    CheckRPB{"fromIE == getShortestPathInterfaceToSource"}
    EmitRPF["emit ipv4DataOnRpfSignal"]
    Loop["for each outInterface"]
    CheckLeaf{"isLeaf AND<br/>not hasMulticastListener"}
    DupPkt["packet dup"]
    FragSend["fragmentPostRouting"]
    DropPacket["delete packet emit packetDroppedSignal"]
    
    Start --> FindRoute
    FindRoute --> NotFound
    NotFound -->|Yes| Signal
    Signal --> Retry
    Retry --> NotFound
    NotFound -->|No| CheckRPF
    CheckRPF -->|Yes has inInterface| EmitRPF
    CheckRPF -->|No has inInterface| DropPacket
    CheckRPF -->|No inInterface| CheckRPB
    CheckRPB -->|Yes| EmitRPF
    CheckRPB -->|No| DropPacket
    EmitRPF --> Loop
    Loop --> CheckLeaf
    CheckLeaf -->|Yes| Loop
    CheckLeaf -->|No| DupPkt
    DupPkt --> FragSend
    FragSend --> Loop
    Loop -->|done| DropPacket
```

**Multicast Forwarding Logic with RPF Check**

The `Ipv4MulticastRoute` specifies:
- **Input interface** (`getInInterface()`): Expected arrival interface for RPF check [src/inet/networklayer/ipv4/Ipv4.cc:716-732]()
- **Output interfaces** (`getNumOutInterfaces()`, `getOutInterface(i)`): List of interfaces to forward to
- **Per-interface leaf flag** (`isLeaf()`): If true, only forward if multicast listeners present [src/inet/networklayer/ipv4/Ipv4.cc:736-754]()

Sources: [src/inet/networklayer/ipv4/Ipv4.cc:683-754]()

### Local Multicast Transmission

When an application sends a multicast packet, `datagramLocalOut()` [src/inet/networklayer/ipv4/Ipv4.cc:418-577]() processes it:

```mermaid
graph TB
    Start["datagramLocalOut"]
    GetDest["getDestInterface"]
    CheckIE{destIE not null}
    UseIE["Use specified interface"]
    CheckEnableMR{enableLocalOutMulticastRouting}
    FindMRoute["findBestMatchingMulticastRoute"]
    CheckMRoute{route not null}
    UseMRoute["Forward to route outInterfaces"]
    Fallback["Fallback:<br/>findBestMatchingRoute<br/>or getInterfaceByAddress<br/>or findFirstMulticastInterface"]
    GetMCR["findTag MulticastReq"]
    CheckLoop{getMulticastLoop}
    SendLoopback["Send copy to loopback"]
    FragSend["fragmentPostRouting"]
    
    Start --> GetDest
    GetDest --> CheckIE
    CheckIE -->|Yes| UseIE
    CheckIE -->|No| CheckEnableMR
    CheckEnableMR -->|Yes| FindMRoute
    CheckEnableMR -->|No| Fallback
    FindMRoute --> CheckMRoute
    CheckMRoute -->|Yes| UseMRoute
    CheckMRoute -->|No| Fallback
    
    UseIE --> GetMCR
    UseMRoute --> GetMCR
    Fallback --> GetMCR
    
    GetMCR --> CheckLoop
    CheckLoop -->|Yes| SendLoopback
    CheckLoop -->|No| FragSend
    SendLoopback --> FragSend
```

**Local Multicast Transmission Flow**

The `datagramLocalOut()` method handles locally-originated multicast [src/inet/networklayer/ipv4/Ipv4.cc:435-545]():

1. If interface specified via socket option `UDP_C_SETOPTION_MCAST_IFACE`, use it
2. Else if `enableLocalOutMulticastRouting` and route exists, use multicast routing table
3. Else fallback to unicast routing table lookup or source interface
4. If `multicastLoop` enabled, send copy to loopback interface

Sources: [src/inet/networklayer/ipv4/Ipv4.cc:435-545]()

## Interface-Level Multicast State

The `Ipv4InterfaceData` class maintains per-interface multicast group membership.

### Data Structures

```cpp
class Ipv4InterfaceData {
    Ipv4AddressVector joinedMulticastGroups;  // List of joined groups
    
    // For each group, maintain source filter:
    struct MulticastGroupInfo {
        Ipv4Address groupAddress;
        McastSourceFilterMode filterMode;     // INCLUDE or EXCLUDE
        Ipv4AddressVector sourceList;
    };
    
    bool isMemberOfMulticastGroup(const Ipv4Address& multicastAddress);
    void joinMulticastGroup(const Ipv4Address& multicastAddress);
    void changeMulticastGroupMembership(Ipv4Address group,
                                        McastSourceFilterMode oldFilterMode,
                                        const Ipv4AddressVector& oldSourceList,
                                        McastSourceFilterMode newFilterMode,
                                        const Ipv4AddressVector& newSourceList);
};
```

### Signal-Based Updates

When multicast membership changes, the `Ipv4InterfaceData` emits signals that IGMP modules subscribe to.

**For IGMPv2** [src/inet/networklayer/ipv4/Igmpv2.cc:141-166]():

```cpp
void Igmpv2::receiveSignal(cComponent *source, simsignal_t signalID, 
                           cObject *obj, cObject *details)
{
    if (signalID == ipv4MulticastGroupJoinedSignal) {
        auto info = check_and_cast<const Ipv4MulticastGroupInfo*>(obj);
        multicastGroupJoined(info->ie, info->groupAddress);
    }
    else if (signalID == ipv4MulticastGroupLeftSignal) {
        auto info = check_and_cast<const Ipv4MulticastGroupInfo*>(obj);
        multicastGroupLeft(info->ie, info->groupAddress);
    }
}
```

**For IGMPv3** [src/inet/networklayer/ipv4/Igmpv3.cc:141-166]():

```cpp
void Igmpv3::receiveSignal(cComponent *source, simsignal_t signalID,
                           cObject *obj, cObject *details)
{
    if (signalID == ipv4MulticastChangeSignal) {
        auto info = check_and_cast<const Ipv4MulticastGroupSourceInfo*>(obj);
        multicastSourceListChanged(info->ie, info->groupAddress, info->sourceList);
    }
    else if (signalID == interfaceCreatedSignal) {
        auto ie = const_cast<NetworkInterface*>(check_and_cast<const NetworkInterface*>(obj));
        if (ie->isMulticast())
            configureInterface(ie);
    }
}
```

Signal definitions:
- `ipv4MulticastGroupJoinedSignal` - Emitted when a host joins a group (IGMPv2)
- `ipv4MulticastGroupLeftSignal` - Emitted when a host leaves a group (IGMPv2)
- `ipv4MulticastChangeSignal` - Emitted when source filter changes (IGMPv3)

This decoupling allows IGMP modules to react to membership changes from any source (UDP sockets, routing protocols, manual configuration).

Sources: [src/inet/networklayer/ipv4/Igmpv2.cc:141-166](), [src/inet/networklayer/ipv4/Igmpv3.cc:141-166]()

## Timers and Parameters

Both IGMP versions use multiple timers to implement protocol behavior.

### IGMPv2 Parameters

Configurable via NED parameters [src/inet/networklayer/ipv4/Igmpv2.cc:145-165]():

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `robustnessVariable` | 2 | Number of times to retransmit (affects intervals) |
| `queryInterval` | 125s | Interval between general queries (router) |
| `queryResponseInterval` | 10s | Max time hosts can delay responses |
| `groupMembershipInterval` | 260s | Timeout before removing group (router) |
| `otherQuerierPresentInterval` | 255s | Timeout for querier election |
| `startupQueryInterval` | 31.25s | Initial fast query interval (router) |
| `startupQueryCount` | 2 | Number of startup queries |
| `lastMemberQueryInterval` | 1s | Interval for group-specific queries |
| `lastMemberQueryCount` | 2 | Number of group-specific queries |
| `unsolicitedReportInterval` | 10s | Delay before sending unsolicited report |

### Timer Types

```mermaid
graph TB
    subgraph HostTimers["Host Timers"]
        HGT["IGMP_HOSTGROUP_TIMER"]
    end
    
    subgraph RouterTimers["Router Timers"]
        QT["IGMP_QUERY_TIMER"]
        LT["IGMP_LEAVE_TIMER"]
        RT["IGMP_REXMT_TIMER"]
    end
    
    subgraph Igmpv3Timers["IGMPv3 Additional Timers"]
        RGT["IGMPV3_R_GENERAL_QUERY_TIMER"]
        RGrT["IGMPV3_R_GROUP_TIMER"]
        RST["IGMPV3_R_SOURCE_TIMER"]
        HGT3["IGMPV3_H_GENERAL_QUERY_TIMER"]
        HGr3["IGMPV3_H_GROUP_TIMER"]
    end
    
    HGT -->|processHostGroupTimer| SendReport["sendReport"]
    QT -->|processQueryTimer| SendQuery["sendGeneralQuery<br/>or becomeQuerier"]
    LT -->|processLeaveTimer| RemoveGroup["removeGroup<br/>notifyRouting"]
    RT -->|processRexmtTimer| SendGroupQuery["sendGroupSpecificQuery"]
    
    RGT -->|processRouterGeneralQueryTimer| SendGenQ["sendGeneralQuery"]
    RGrT -->|processRouterGroupTimer| Timeout["group timeout"]
    RST -->|processRouterSourceTimer| SrcTimeout["source timeout"]
    HGT3 -->|processHostGeneralQueryTimer| SendRep["sendGroupReport"]
    HGr3 -->|processHostGroupQueryTimer| SendGrRep["sendGroupReport"]
```

**IGMP Timer Types and Handlers**

Timer handling [src/inet/networklayer/ipv4/Igmpv2.cc:189-227]():
```cpp
void Igmpv2::handleMessage(cMessage *msg) {
    if (msg->isSelfMessage()) {
        switch (msg->getKind()) {
            case IGMP_QUERY_TIMER:
                processQueryTimer(msg);
                break;
            case IGMP_HOSTGROUP_TIMER:
                processHostGroupTimer(msg);
                break;
            case IGMP_LEAVE_TIMER:
                processLeaveTimer(msg);
                break;
            case IGMP_REXMT_TIMER:
                processRexmtTimer(msg);
                break;
        }
    }
}
```

Sources: [src/inet/networklayer/ipv4/Igmpv2.cc:145-227](), [src/inet/networklayer/ipv4/IgmpMessage.msg:15-21]()

## Message Formats

### IGMP Message Hierarchy

```mermaid
graph TB
    IgmpMessage["IgmpMessage<br/>FieldsChunk<br/>IgmpType type<br/>uint16_t checksum<br/>ChecksumMode checksumMode"]
    IgmpQuery["IgmpQuery<br/>Ipv4Address groupAddress"]
    Igmpv1Query["Igmpv1Query<br/>chunkLength B8<br/>uint8_t unused"]
    Igmpv2Query["Igmpv2Query<br/>chunkLength B8<br/>uint8_t maxRespTimeCode"]
    Igmpv3Query["Igmpv3Query<br/>chunkLength B12+4N<br/>bool suppressRouterProc<br/>uint8_t robustnessVariable<br/>Ipv4AddressVector sourceList"]
    Igmpv1Report["Igmpv1Report<br/>chunkLength B8<br/>type IGMPV1_MEMBERSHIP_REPORT"]
    Igmpv2Report["Igmpv2Report<br/>chunkLength B8<br/>type IGMPV2_MEMBERSHIP_REPORT"]
    Igmpv2Leave["Igmpv2Leave<br/>chunkLength B8<br/>type IGMPV2_LEAVE_GROUP"]
    Igmpv3Report["Igmpv3Report<br/>chunkLength B8<br/>type IGMPV3_MEMBERSHIP_REPORT<br/>GroupRecord groupRecord[]"]
    
    IgmpMessage --> IgmpQuery
    IgmpMessage --> Igmpv1Report
    IgmpMessage --> Igmpv2Report
    IgmpMessage --> Igmpv2Leave
    IgmpMessage --> Igmpv3Report
    IgmpQuery --> Igmpv1Query
    IgmpQuery --> Igmpv2Query
    IgmpQuery --> Igmpv3Query
```

**IGMP Message Class Hierarchy**

Message definitions [src/inet/networklayer/ipv4/IgmpMessage.msg:32-89]():

```cpp
class IgmpMessage {
    IgmpType type;
    uint16_t checksum;
    ChecksumMode checksumMode;
}

class Igmpv3Query extends IgmpQuery {
    chunkLength = B(12 + 4*sourceList.size());
    uint8_t maxRespTimeCode;          // Encoded max response time
    bool suppressRouterProc;          // S flag
    uint8_t robustnessVariable;       // QRV
    uint8_t queryIntervalCode;        // QQIC
    Ipv4AddressVector sourceList;     // Source addresses
}

class Igmpv3Report {
    chunkLength = B(8);               // Plus group records
    GroupRecord groupRecord[];
}

class GroupRecord {
    uint8_t recordType;               // IS_IN, IS_EX, TO_IN, TO_EX, ALLOW, BLOCK
    Ipv4Address groupAddress;
    Ipv4AddressVector sourceList;
}
```

### IP Encapsulation

IGMP messages are sent in IPv4 datagrams with specific characteristics. The `sendToIP()` method [src/inet/networklayer/ipv4/Igmpv2.cc:637-661]() sets:

| Field | Value | Purpose |
|-------|-------|---------|
| Protocol | `IP_PROT_IGMP` (2) | IGMP protocol identifier |
| TTL | 1 | Link-local delivery only |
| Router Alert Option | Required | Signals routers to examine packet |

**Destination addresses**:
- **General queries**: `224.0.0.1` (`Ipv4Address::ALL_HOSTS_MCAST`) - All hosts on subnet
- **Group-specific queries**: The multicast group address being queried
- **IGMPv2 Reports**: The multicast group address being reported
- **IGMPv2 Leaves**: `224.0.0.2` (`Ipv4Address::ALL_ROUTERS_MCAST`) - All routers
- **IGMPv3 Reports**: `224.0.0.22` (`Ipv4Address::ALL_IGMPV3_ROUTERS_MCAST`)

Implementation [src/inet/networklayer/ipv4/Igmpv2.cc:637-661]():
```cpp
void Igmpv2::sendToIP(Packet *msg, NetworkInterface *ie, const Ipv4Address& dest)
{
    msg->addTagIfAbsent<InterfaceReq>()->setInterfaceId(ie->getInterfaceId());
    msg->addTagIfAbsent<L3AddressReq>()->setDestAddress(dest);
    msg->addTagIfAbsent<L3AddressReq>()->setSrcAddress(ie->getProtocolData<Ipv4InterfaceData>()->getIPAddress());
    msg->addTagIfAbsent<HopLimitReq>()->setHopLimit(1);
    msg->addTagIfAbsent<PacketProtocolTag>()->setProtocol(&Protocol::igmp);
    msg->addTagIfAbsent<DispatchProtocolReq>()->setProtocol(&Protocol::ipv4);
    
    // Add Router Alert option
    auto ipv4Options = msg->addTagIfAbsent<Ipv4OptionsReq>();
    ipv4Options->appendRouterAlert(0);
    
    send(msg, "ipOut");
}
```

Sources: [src/inet/networklayer/ipv4/IgmpMessage.msg:24-30](), [src/inet/networklayer/ipv4/Igmpv2.cc:637-661](), [src/inet/networklayer/ipv4/Igmpv3.cc:764-797]()

## Configuration Example

### Simple Host Configuration

```ned
network MulticastNetwork {
    parameters:
        *.igmp.typename = "Igmpv2";  // or "Igmpv3"
        *.igmp.enabled = true;
        
    types:
        node Host {
            @networkNode;
            udp: Udp;
            ipv4: Ipv4;
            igmp: <default("Igmpv2")> like IIgmp;
        }
}
```

### Router Configuration

```ned
node Router {
    @networkNode;
    ipv4: Ipv4 {
        routingTable.multicastForwarding = true;  // Enable multicast forwarding
    }
    igmp: Igmpv3 {
        enabled = true;
        robustnessVariable = 2;
        queryInterval = 125s;
    }
}
```

### Application Usage

```cpp
// In application initialize()
UdpSocket socket;
socket.setOutputGate(gate("socketOut"));
socket.bind(5000);

// Join multicast group on all interfaces
socket.joinMulticastGroup(Ipv4Address("239.1.2.3"));

// Join with specific interface
int interfaceId = ift->findInterfaceByName("eth0")->getInterfaceId();
socket.joinMulticastGroup(Ipv4Address("239.1.2.3"), interfaceId);

// IGMPv3: Source-specific multicast
std::vector<Ipv4Address> sources = {
    Ipv4Address("10.0.0.1"),
    Ipv4Address("10.0.0.2")
};
socket.joinMulticastSources(Ipv4Address("232.1.1.1"), sources, interfaceId);

// Set source filter to exclude mode
socket.setMulticastSourceFilter(Ipv4Address("239.1.2.3"), 
                                MCAST_EXCLUDE_SOURCES, 
                                sources,
                                interfaceId);
```

Sources: [src/inet/transportlayer/udp/Udp.h:153-159](), [src/inet/networklayer/ipv4/Igmpv2.cc:145-165]()

## Testing Infrastructure

INET provides test modules for validating IGMP behavior.

### IGMPTester Module

The `IGMPTester` [tests/module/lib/IGMPTester.cc]() allows scripted testing of IGMP protocol:

```cpp
class IGMPTester : public IScriptable {
    // Commands supported:
    // - <join group="239.1.2.3" sources="10.0.0.1 10.0.0.2" ifname="eth0"/>
    // - <leave group="239.1.2.3" sources="..." ifname="eth0"/>
    // - <block group="239.1.2.3" sources="..." ifname="eth0"/>
    // - <allow group="239.1.2.3" sources="..." ifname="eth0"/>
    // - <set-filter group="239.1.2.3" sources="I 10.0.0.1" ifname="eth0"/>
    // - <send type="Igmpv3Query" group="239.1.2.3" maxRespCode="100"/>
    // - <dump what="groups" ifname="eth0"/>
    
    void processCommand(const cXMLElement &node) override;
};
```

### TestIGMP Module

The `TestIGMP` [tests/module/lib/TestIGMP.cc]() extends `Igmpv2` to log state transitions for validation:

```cpp
class TestIGMP : public Igmpv2 {
    std::ofstream out;  // Log file
    
    // Logs events and state changes:
    void processIgmpMessage(Packet *packet) override;
    void processHostGroupTimer(cMessage *msg) override;
    void processQueryTimer(cMessage *msg) override;
    
    // Output format: "event" -> "before state" -> "after state"
};
```

These test modules enable comprehensive validation of:
- State machine transitions
- Timer behavior
- Report/query message generation
- Group membership changes

Sources: [tests/module/lib/IGMPTester.cc:1-300](), [tests/module/lib/TestIGMP.cc:1-250]()

## Key Classes and Files Summary

| Class/File | Purpose |
|------------|---------|
| `Igmpv2` [src/inet/networklayer/ipv4/Igmpv2.cc]() | IGMPv2 protocol implementation (host & router) |
| `Igmpv3` [src/inet/networklayer/ipv4/Igmpv3.cc]() | IGMPv3 with source-specific multicast |
| `Udp` [src/inet/transportlayer/udp/Udp.cc:451-699]() | Socket API for multicast operations |
| `Ipv4` [src/inet/networklayer/ipv4/Ipv4.cc:316-754]() | Multicast packet forwarding and routing |
| `Ipv4InterfaceData` | Per-interface multicast group membership state |
| `IgmpMessage` [src/inet/networklayer/ipv4/IgmpMessage.msg]() | IGMP message definitions (v1/v2/v3) |
| `MulticastMembership` [src/inet/transportlayer/udp/Udp.h:65-72]() | Per-socket multicast state with source filtering |
| `Ipv4MulticastRoute` | Multicast routing table entries for (S,G) forwarding |

Sources: [src/inet/networklayer/ipv4/Igmpv2.h](), [src/inet/networklayer/ipv4/Igmpv3.h](), [src/inet/transportlayer/udp/Udp.h](), [src/inet/networklayer/ipv4/Ipv4.h]()

---

