<!-- source: DeepWiki mcp.deepwiki.com · repo inet-framework/inet · extra page IPv4 and IPv6 Implementation · fetched 2026-11-22 -->

# IPv4 and IPv6 Implementation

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



This page documents the IPv4 and IPv6 protocol implementations in INET, including packet encapsulation, routing, fragmentation, and integration with transport protocols and ICMP. These modules form the core of the network layer, handling datagram forwarding between network interfaces and transport layer protocols.

For information about ICMP and error handling, see [2.2.2](#2.2.2). For routing protocols and the Traffic Engineering Database, see [2.2.3](#2.2.3). For automatic network configuration, see [4.1](#4.1).

## Module Architecture

Both IPv4 and IPv6 implementations share a similar architectural pattern, implementing the `INetworkProtocol` interface and `NetfilterBase` for extensible packet processing.

### Core Module Classes

```mermaid
graph TB
    subgraph "IPv4 Module Hierarchy"
        Ipv4["Ipv4<br/>(Ipv4.cc)"]
        OperationalBase4["OperationalBase"]
        NetfilterBase4["NetfilterBase"]
        INetworkProtocol4["INetworkProtocol"]
        
        Ipv4 -.->|extends| OperationalBase4
        Ipv4 -.->|implements| NetfilterBase4
        Ipv4 -.->|implements| INetworkProtocol4
    end
    
    subgraph "IPv6 Module Hierarchy"
        Ipv6["Ipv6<br/>(Ipv6.cc)"]
        SimpleModule6["SimpleModule"]
        NetfilterBase6["NetfilterBase"]
        INetworkProtocol6["INetworkProtocol"]
        
        Ipv6 -.->|extends| SimpleModule6
        Ipv6 -.->|implements| NetfilterBase6
        Ipv6 -.->|implements| INetworkProtocol6
    end
    
    subgraph "Module Dependencies"
        Ipv4 -->|uses| IIpv4RoutingTable["IIpv4RoutingTable<br/>rt"]
        Ipv4 -->|uses| IInterfaceTable4["IInterfaceTable<br/>ift"]
        Ipv4 -->|uses| IArp["IArp<br/>arp"]
        Ipv4 -->|uses| Icmp["Icmp<br/>icmp"]
        
        Ipv6 -->|uses| Ipv6RoutingTable["Ipv6RoutingTable<br/>rt"]
        Ipv6 -->|uses| IInterfaceTable6["IInterfaceTable<br/>ift"]
        Ipv6 -->|uses| Ipv6NeighbourDiscovery["Ipv6NeighbourDiscovery<br/>nd"]
        Ipv6 -->|uses| Icmpv6["Icmpv6<br/>icmp"]
        Ipv6 -->|uses| Ipv6Tunneling["Ipv6Tunneling<br/>tunneling"]
    end
```

**Sources**: [src/inet/networklayer/ipv4/Ipv4.h:37-291](), [src/inet/networklayer/ipv6/Ipv6.h:34-167](), [src/inet/networklayer/ipv4/Ipv4.cc:65-115](), [src/inet/networklayer/ipv6/Ipv6.cc:75-110]()

### Module Initialization and Registration

Both modules register as both service providers (for upper layers) and protocol providers (for lower layers) during initialization:

| Stage | IPv4 Actions | IPv6 Actions |
|-------|-------------|-------------|
| `INITSTAGE_LOCAL` | Parse parameters, initialize counters | Parse parameters, initialize fragment buffer |
| `INITSTAGE_NETWORK_LAYER` | Register with protocol dispatcher, subscribe to ARP signals | Register with protocol dispatcher |

The registration pattern for both modules:

```
registerService(Protocol::ipv4/ipv6, gate("transportIn"), gate("transportOut"))
registerProtocol(Protocol::ipv4/ipv6, gate("queueOut"), gate("queueIn"))
```

**Sources**: [src/inet/networklayer/ipv4/Ipv4.cc:107-114](), [src/inet/networklayer/ipv6/Ipv6.cc:100-109]()

## IPv4 Packet Processing Pipeline

### Incoming Datagram Processing

```mermaid
graph TB
    queueIn["queueIn<br/>(from lower layer)"]
    handleIncomingDatagram["handleIncomingDatagram()"]
    checksumVerify["Verify checksum<br/>isCorrect() && verifyChecksum()"]
    lengthCheck["Validate length<br/>getTotalLengthField()"]
    bitErrorCheck["Check bit errors<br/>hasBitError()"]
    
    preRoutingHook["datagramPreRoutingHook()<br/>(IHook::PREROUTING)"]
    preroutingFinish["preroutingFinish()"]
    
    isMulticast{"isMulticast()?"}
    isLocalAddress{"isLocalAddress()?"}
    isBroadcast{"isBroadcast()?"}
    isForwardingEnabled{"isForwardingEnabled()?"}
    
    reassembleAndDeliver["reassembleAndDeliver()"]
    forwardMulticastPacket["forwardMulticastPacket()"]
    routeUnicastPacket["routeUnicastPacket()"]
    dropPacket["Drop packet<br/>numDropped++"]
    
    queueIn --> handleIncomingDatagram
    handleIncomingDatagram --> checksumVerify
    checksumVerify -->|valid| lengthCheck
    checksumVerify -->|invalid| sendIcmpError1["sendIcmpError()<br/>PARAMETER_PROBLEM"]
    lengthCheck -->|valid| bitErrorCheck
    lengthCheck -->|invalid| sendIcmpError2["sendIcmpError()<br/>PARAMETER_PROBLEM"]
    bitErrorCheck --> preRoutingHook
    preRoutingHook -->|ACCEPT| preroutingFinish
    preRoutingHook -->|DROP/QUEUE| hookResult["Handle hook result"]
    
    preroutingFinish --> isMulticast
    isMulticast -->|yes| reassembleAndDeliver
    isMulticast -->|yes| forwardMulticastPacket
    isMulticast -->|no| isLocalAddress
    isLocalAddress -->|yes| reassembleAndDeliver
    isLocalAddress -->|no| isBroadcast
    isBroadcast -->|yes| reassembleAndDeliver
    isBroadcast -->|no| isForwardingEnabled
    isForwardingEnabled -->|yes| routeUnicastPacket
    isForwardingEnabled -->|no| dropPacket
```

**Sources**: [src/inet/networklayer/ipv4/Ipv4.cc:226-276](), [src/inet/networklayer/ipv4/Ipv4.cc:302-380]()

### Outgoing Datagram Processing

```mermaid
graph TB
    transportIn["transportIn<br/>(from transport layer)"]
    handlePacketFromHL["handlePacketFromHL()"]
    encapsulate["encapsulate()<br/>Create Ipv4Header"]
    
    fillSrcAddr["Fill source address<br/>from InterfaceData"]
    fillDestAddr["Fill destination address<br/>from L3AddressReq"]
    fillTTL["Fill TTL<br/>defaultTimeToLive"]
    fillProtocol["Fill protocol ID<br/>from Protocol tag"]
    fillOptions["Add IP options<br/>(if enabled)"]
    
    localOutHook["datagramLocalOutHook()<br/>(IHook::LOCAL_OUT)"]
    datagramLocalOut["datagramLocalOut()"]
    
    isMulticast2{"isMulticast()?"}
    isLocalAddress2{"isLocalAddress()?"}
    isBroadcast2{"isBroadcast()?"}
    
    handleMulticast["Handle multicast<br/>- Loop back copy<br/>- Route to interfaces"]
    routeLocalBroadcast["routeLocalBroadcastPacket()"]
    routeUnicast["routeUnicastPacket()"]
    loopback["Send to loopback"]
    
    transportIn --> handlePacketFromHL
    handlePacketFromHL --> encapsulate
    
    encapsulate --> fillSrcAddr
    fillSrcAddr --> fillDestAddr
    fillDestAddr --> fillTTL
    fillTTL --> fillProtocol
    fillProtocol --> fillOptions
    
    fillOptions --> localOutHook
    localOutHook -->|ACCEPT| datagramLocalOut
    
    datagramLocalOut --> isLocalAddress2
    isLocalAddress2 -->|yes| loopback
    isLocalAddress2 -->|no| isMulticast2
    isMulticast2 -->|yes| handleMulticast
    isMulticast2 -->|no| isBroadcast2
    isBroadcast2 -->|yes| routeLocalBroadcast
    isBroadcast2 -->|no| routeUnicast
```

**Sources**: [src/inet/networklayer/ipv4/Ipv4.cc:382-416](), [src/inet/networklayer/ipv4/Ipv4.cc:418-577]()

### Encapsulation Process

The `encapsulate()` method wraps transport layer data in an IPv4 header. Key steps include:

1. **Extract control information** from packet tags (`L3AddressReq`, `HopLimitReq`, `DscpReq`, `TosReq`)
2. **Create IPv4 header** with protocol-specific fields
3. **Set identification** for fragmentation tracking (`curFragmentId++`)
4. **Compute header checksum** based on `checksumMode` parameter
5. **Insert header** at packet front

**Sources**: [src/inet/networklayer/ipv4/Ipv4.cc:1065-1172]()

## IPv6 Packet Processing Pipeline

### IPv6-Specific Features

IPv6 processing differs from IPv4 in several key areas:

| Feature | IPv4 | IPv6 |
|---------|------|------|
| Header checksum | Yes | No (relies on link layer) |
| Address resolution | ARP | Neighbor Discovery |
| Fragmentation | Routers can fragment | Only source fragments |
| Minimum MTU | 576 bytes | 1280 bytes |
| Extension headers | Limited options | Flexible extension headers |

### Routing and Next Hop Resolution

```mermaid
graph TB
    routePacket["routePacket()"]
    isLocalAddress{"rt->isLocalAddress()?"}
    isRouter{"rt->isRouter()?"}
    isTunnel{"Tunnel interface?"}
    
    localDeliver["localDeliver()<br/>numLocalDeliver++"]
    determineOutputInterface["determineOutputInterface()<br/>Lookup route"]
    resolveMACAddress["resolveMACAddressAndSendPacket()"]
    
    ndResolve["nd->resolveNeighbour()<br/>Initiate Neighbor Discovery"]
    ndQueue["Queue packet<br/>Wait for NA"]
    sendToND["send(packet, 'ndOut')"]
    fragmentPostRouting["fragmentPostRouting()"]
    
    decrementHopLimit["Decrement hop limit<br/>setHopLimit(hopLimit - 1)"]
    tunnelingSend["send(packet, 'lowerTunnelingOut')"]
    
    routePacket --> isLocalAddress
    isLocalAddress -->|yes| localDeliver
    isLocalAddress -->|no| isRouter
    isRouter -->|no| dropNoForward["Drop: forwarding disabled"]
    isRouter -->|yes| decrementHopLimit
    
    decrementHopLimit --> isTunnel
    isTunnel -->|yes| tunnelingSend
    isTunnel -->|no| determineOutputInterface
    
    determineOutputInterface --> resolveMACAddress
    resolveMACAddress --> ndResolve
    ndResolve -->|UNSPECIFIED| sendToND
    ndResolve -->|valid MAC| fragmentPostRouting
    
    sendToND --> ndQueue
```

**Sources**: [src/inet/networklayer/ipv6/Ipv6.cc:377-474](), [src/inet/networklayer/ipv6/Ipv6.cc:476-519]()

### Neighbor Discovery Integration

IPv6 depends on Neighbor Discovery (ND) for address resolution, unlike IPv4's ARP:

1. **Address resolution**: `nd->resolveNeighbour(nextHop, interfaceId)` returns MAC address or initiates Neighbor Solicitation
2. **Packet queueing**: Packets awaiting resolution are queued via ND control info
3. **ND messages**: Router Advertisements, Neighbor Solicitations/Advertisements handled separately

**Sources**: [src/inet/networklayer/ipv6/Ipv6.cc:500-519](), [src/inet/networklayer/icmpv6/Ipv6NeighbourDiscovery.cc:221-308]()

## Netfilter Hook System

Both IPv4 and IPv6 implement the `NetfilterBase` interface, providing five hook points for packet processing extensions:

### Hook Points and Call Locations

```mermaid
graph LR
    subgraph "Ingress Path"
        PREROUTING["PREROUTING<br/>datagramPreRoutingHook()"]
        LOCAL_IN["LOCAL_IN<br/>datagramLocalInHook()"]
        FORWARD["FORWARD<br/>datagramForwardHook()"]
    end
    
    subgraph "Egress Path"
        LOCAL_OUT["LOCAL_OUT<br/>datagramLocalOutHook()"]
        POSTROUTING["POSTROUTING<br/>datagramPostRoutingHook()"]
    end
    
    queueIn2["From lower layer"] --> PREROUTING
    PREROUTING -->|to local| LOCAL_IN
    PREROUTING -->|to forward| FORWARD
    LOCAL_IN --> toTransport["To transport layer"]
    FORWARD --> POSTROUTING
    
    fromTransport["From transport layer"] --> LOCAL_OUT
    LOCAL_OUT --> POSTROUTING
    POSTROUTING --> queueOut2["To lower layer"]
```

### Hook Return Values

Each hook can return one of three values:

| Result | Effect | Description |
|--------|--------|-------------|
| `ACCEPT` | Continue processing | Packet continues through pipeline |
| `DROP` | Discard packet | Packet is deleted, no further processing |
| `QUEUE` | Hold packet | Packet queued in `queuedDatagramsForHooks`, processed later via `reinjectQueuedDatagram()` |

**Sources**: [src/inet/networklayer/ipv4/Ipv4.cc:1451-1525](), [src/inet/networklayer/contract/INetfilter.h]()

### Hook Registration Example: UDP Checksum Insertion

The UDP module uses IPv4/IPv6 Netfilter hooks to compute checksums after routing decisions:

```mermaid
graph TB
    UdpInit["Udp::initialize()<br/>INITSTAGE_TRANSPORT_LAYER"]
    createHook["Create UdpChecksumInsertionHook"]
    
    findIpv4["findModuleByPath('^.ipv4.ip')"]
    findIpv6["findModuleByPath('^.ipv6.ipv6')"]
    
    registerHookIpv4["ipv4->registerHook(0, checksumInsertion)"]
    registerHookIpv6["ipv6->registerHook(0, checksumInsertion)"]
    
    hookCallback["datagramPostRoutingHook()"]
    computeChecksum["Compute UDP checksum<br/>with pseudo-header"]
    updateHeader["Update UdpHeader->setChecksum()"]
    
    UdpInit --> createHook
    createHook --> findIpv4
    createHook --> findIpv6
    findIpv4 --> registerHookIpv4
    findIpv6 --> registerHookIpv6
    
    registerHookIpv4 --> hookCallback
    registerHookIpv6 --> hookCallback
    hookCallback --> computeChecksum
    computeChecksum --> updateHeader
```

This pattern allows UDP to access source/destination addresses after routing, which are needed for the pseudo-header checksum calculation.

**Sources**: [src/inet/transportlayer/udp/Udp.cc:92-118](), [src/inet/transportlayer/udp/Udp.h:41-49]()

## Fragmentation and Reassembly

### IPv4 Fragmentation

IPv4 routers can fragment packets when the datagram size exceeds the outgoing interface MTU:

```mermaid
graph TB
    fragmentAndSend["fragmentAndSend()"]
    getMTU["Get interface MTU"]
    needsFragmentation{"Packet size > MTU?"}
    isDontFragment{"Don't Fragment<br/>flag set?"}
    
    sendIcmpPTB["sendIcmpError()<br/>PTB with MTU"]
    createFragments["Create fragments<br/>- Copy header<br/>- Set fragment offset<br/>- Set More Fragments flag"]
    sendFragments["Send each fragment<br/>sendDatagramToOutput()"]
    sendWhole["Send whole packet<br/>sendDatagramToOutput()"]
    
    fragmentAndSend --> getMTU
    getMTU --> needsFragmentation
    needsFragmentation -->|no| sendWhole
    needsFragmentation -->|yes| isDontFragment
    isDontFragment -->|yes| sendIcmpPTB
    isDontFragment -->|no| createFragments
    createFragments --> sendFragments
```

Each fragment receives:
- Same identification field (`getIdentification()`)
- Calculated fragment offset in 8-byte units
- More Fragments (MF) flag set except for last fragment
- Recalculated header checksum

**Sources**: [src/inet/networklayer/ipv4/Ipv4.cc:1250-1376]()

### IPv4 Reassembly

The `Ipv4FragBuf` class manages reassembly:

1. **Fragment arrival**: `reassembleAndDeliver()` checks for fragmentation
2. **Buffer management**: Fragments stored by `(srcAddr, destAddr, identification, protocol)` tuple
3. **Timeout handling**: Fragments older than `fragmentTimeout` parameter are purged
4. **Completion detection**: All fragments received when total data length matches original

**Sources**: [src/inet/networklayer/ipv4/Ipv4.cc:931-1004](), [src/inet/networklayer/ipv4/Ipv4FragBuf.cc]()

### IPv6 Fragmentation

IPv6 only allows source fragmentation. The fragment extension header is added when needed:

- **Minimum fragment size**: 1280 bytes (IPv6 minimum MTU)
- **Fragment header**: Contains identification, fragment offset, and More Fragments flag
- **Extension header order**: Fragment header appears after routing headers but before transport headers

**Sources**: [src/inet/networklayer/ipv6/Ipv6.cc:915-1089]()

## Checksum Handling

### IPv4 Header Checksum

IPv4 includes a header checksum to detect corruption in transit:

| Mode | Value | Description |
|------|-------|-------------|
| `CHECKSUM_DISABLED` | 0x0000 | No checksum computed |
| `CHECKSUM_DECLARED_CORRECT` | 0xC00D | Assume correct, skip verification |
| `CHECKSUM_DECLARED_INCORRECT` | 0xBAAD | Force error |
| `CHECKSUM_COMPUTED` | Calculated | Standard internet checksum |

The checksum is computed over the IPv4 header only, not the payload. The `checksumMode` parameter controls behavior.

**Sources**: [src/inet/networklayer/ipv4/Ipv4.cc:1173-1225]()

### IPv6 and Upper Layer Checksums

IPv6 has no header checksum, relying on link layer CRC. However, upper layer protocols (UDP, TCP) must include IPv6 pseudo-headers in their checksums:

```
Pseudo-header for IPv6:
+--------+--------+--------+--------+
|                                   |
+         Source Address            +
|          (128 bits)               |
+--------+--------+--------+--------+
|                                   |
+       Destination Address         +
|          (128 bits)               |
+--------+--------+--------+--------+
|    Payload Length (32 bits)      |
+--------+--------+--------+--------+
|   Zeros (24 bits) | Next Header  |
+--------+--------+--------+--------+
```

**Sources**: [src/inet/transportlayer/udp/Udp.cc:836-864]()

## Socket Support

Both IPv4 and IPv6 support raw socket interfaces for applications requiring direct network layer access:

### Socket Descriptor Management

```mermaid
graph TB
    bindCmd["Ipv4/Ipv6SocketBindCommand"]
    connectCmd["Ipv4/Ipv6SocketConnectCommand"]
    closeCmd["Ipv4/Ipv6SocketCloseCommand"]
    
    createDescriptor["Create SocketDescriptor<br/>- socketId<br/>- protocolId<br/>- localAddress<br/>- remoteAddress"]
    
    socketIdToSocketDescriptor["socketIdToSocketDescriptor<br/>map&lt;int, SocketDescriptor*&gt;"]
    
    matchIncoming["Match incoming packet<br/>by (protocolId, localAddr, remoteAddr)"]
    deliverToSocket["Deliver copy to socket<br/>addTag&lt;SocketInd&gt;()"]
    
    bindCmd --> createDescriptor
    createDescriptor --> socketIdToSocketDescriptor
    connectCmd --> socketIdToSocketDescriptor
    
    socketIdToSocketDescriptor --> matchIncoming
    matchIncoming --> deliverToSocket
```

When packets arrive matching socket criteria, the module:
1. Duplicates the packet for each matching socket
2. Attaches `SocketInd` tag with socket ID
3. Sends to `transportOut` gate

**Sources**: [src/inet/networklayer/ipv4/Ipv4.cc:147-189](), [src/inet/networklayer/ipv6/Ipv6.cc:124-169]()

## Integration with Upper and Lower Layers

### Protocol Registration

Both modules implement the `DefaultProtocolRegistrationListener` interface:

```cpp
// Called when transport protocol registers
void handleRegisterProtocol(const Protocol& protocol, cGate *gate, ServicePrimitive servicePrimitive)
{
    if (gate->isName("transportOut"))
        upperProtocols.insert(&protocol);
}
```

This builds the `upperProtocols` set, used to determine valid delivery targets for incoming packets.

**Sources**: [src/inet/networklayer/ipv4/Ipv4.cc:117-127](), [src/inet/networklayer/ipv6/Ipv6.cc:117-122]()

### ARP Integration (IPv4 Only)

IPv4 subscribes to ARP signals for address resolution:

```mermaid
graph LR
    Ipv4Module["Ipv4 module"]
    ArpModule["Arp module"]
    
    pendingPackets["pendingPackets<br/>map&lt;Ipv4Address, cPacketQueue&gt;"]
    
    Ipv4Module -->|"resolveNextHopMacAddress()"| ArpModule
    ArpModule -->|"arpResolutionCompletedSignal"| Ipv4Module
    ArpModule -->|"arpResolutionFailedSignal"| Ipv4Module
    
    Ipv4Module --> pendingPackets
    pendingPackets -->|"on completion"| sendQueued["Send queued packets"]
    pendingPackets -->|"on failure"| dropQueued["Drop queued packets<br/>send ICMP errors"]
```

When the next hop MAC address is unspecified, packets are queued by destination address while ARP resolution proceeds.

**Sources**: [src/inet/networklayer/ipv4/Ipv4.cc:108-110](), [src/inet/networklayer/ipv4/Ipv4.cc:1409-1449]()

## Performance and Statistics

Both modules track key performance metrics:

| Counter | Description |
|---------|-------------|
| `numLocalDeliver` | Packets delivered to local transport layer |
| `numForwarded` | Packets forwarded to other hosts |
| `numMulticast` | Multicast packets processed |
| `numDropped` | Packets dropped (various reasons) |
| `numUnroutable` | Packets with no route found |

These counters are displayed above the module icon in the GUI and can be recorded as statistics.

**Sources**: [src/inet/networklayer/ipv4/Ipv4.cc:91-104](), [src/inet/networklayer/ipv6/Ipv6.cc:92-98]()

## Configuration Parameters

### Common Parameters (IPv4 and IPv6)

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `checksumMode` | enum | "declared" | Checksum computation mode |
| `timeToLive` / `hopLimit` | int | 32 | Default TTL/hop limit for outgoing packets |
| `fragmentTimeout` | time | 60s | Timeout for fragment reassembly |

### IPv4-Specific Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `multicastTimeToLive` | int | 32 | TTL for multicast packets |
| `limitedBroadcast` | bool | false | Send limited broadcasts to all interfaces |
| `directBroadcastInterfaces` | string | "" | Interfaces allowing directed broadcasts |
| `enableTimestampOption` | bool | false | Add timestamp option to headers |
| `maxLifetime` | time | -1 | Maximum packet lifetime (if timestamp enabled) |

### IPv6-Specific Parameters

IPv6 has fewer configurable parameters since many features are mandatory (e.g., no option to disable checksums in upper layers).

**Sources**: [src/inet/networklayer/ipv4/Ipv4.ned:89-105](), [src/inet/networklayer/ipv6/Ipv6.ned]()

---

