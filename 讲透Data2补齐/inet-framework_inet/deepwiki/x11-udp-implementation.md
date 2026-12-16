<!-- source: DeepWiki mcp.deepwiki.com · repo inet-framework/inet · extra page UDP Implementation · fetched 2026-11-22 -->

# UDP Implementation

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



The `Udp` class ([src/inet/transportlayer/udp/Udp.h:56-212]()) implements RFC 768 User Datagram Protocol with extensions for multicast group management (RFC 3376, RFC 3678) and source-specific multicast. The implementation handles socket multiplexing, ephemeral port allocation, checksum computation, and ICMP error propagation to applications.

Related transport protocols: TCP [2.3.2](#2.3.2), SCTP [2.3.3](#2.3.3). Network layer dependencies: IPv4/IPv6 [2.2.1](#2.2.1), ICMP [2.2.2](#2.2.2).

---

## Module Structure and Gates

`Udp` extends `TransportProtocolBase` ([src/inet/transportlayer/base/TransportProtocolBase.h]()) and registers via `Define_Module(Udp)` at [src/inet/transportlayer/udp/Udp.cc:50](). The companion `UdpChecksumInsertionHook` ([src/inet/transportlayer/udp/Udp.h:41-49]()) hooks into IPv4/IPv6 `INetfilter` for post-routing checksum insertion.

**Gate interface and initialization:**

```mermaid
flowchart TB
    subgraph "Application Layer"
        UdpSocket["UdpSocket"]
        AppModule["Application"]
    end
    
    subgraph "Udp Module"
        HandleUpperCommand["handleUpperCommand()"]
        HandleUpperPacket["handleUpperPacket()"]
        HandleLowerPacket["handleLowerPacket()"]
        ProcessUDPPacket["processUDPPacket()"]
        ProcessICMPv4Error["processICMPv4Error()"]
        ProcessICMPv6Error["processICMPv6Error()"]
    end
    
    subgraph "Network Layer"
        Ipv4Module["Ipv4"]
        Ipv6Module["Ipv6"]
        IcmpModule["Icmp/Icmpv6"]
    end
    
    UdpSocket -->|"appIn: UDP_C_BIND/CONNECT/DATA"| HandleUpperCommand
    AppModule -->|"appIn: Packet"| HandleUpperPacket
    HandleUpperPacket -->|"ipOut"| Ipv4Module
    HandleUpperPacket -->|"ipOut"| Ipv6Module
    
    Ipv4Module -->|"ipIn: UdpHeader"| HandleLowerPacket
    Ipv6Module -->|"ipIn: UdpHeader"| HandleLowerPacket
    IcmpModule -->|"ipIn: ICMP errors"| HandleLowerPacket
    
    HandleLowerPacket --> ProcessUDPPacket
    HandleLowerPacket --> ProcessICMPv4Error
    HandleLowerPacket --> ProcessICMPv6Error
    
    ProcessUDPPacket -->|"appOut"| AppModule
    ProcessICMPv4Error -->|"appOut: UdpErrorIndication"| AppModule
```

Initialization at `INITSTAGE_TRANSPORT_LAYER` ([src/inet/transportlayer/udp/Udp.cc:92-121]()):
- Registers `Protocol::udp` service on `gate("appIn")/gate("appOut")`
- Registers `Protocol::udp` protocol on `gate("ipOut")/gate("ipIn")`
- If `checksumMode == CHECKSUM_COMPUTED`, instantiates `UdpChecksumInsertionHook` and registers it with IPv4/IPv6 netfilter at priority 0

Sources: [src/inet/transportlayer/udp/Udp.cc:62-122](), [src/inet/transportlayer/udp/Udp.h:41-49]()

---

## Socket Data Structures

Socket state is maintained in `SockDesc` ([src/inet/transportlayer/udp/Udp.h:78-101]()). Two concurrent indexes enable O(1) lookup by socket ID and O(1) iteration over sockets sharing a port.

**Socket indexing structures:**

```mermaid
classDiagram
    class Udp {
        -SocketsByIdMap socketsByIdMap
        -SocketsByPortMap socketsByPortMap
        -ushort lastEphemeralPort
        +getOrCreateSocket(sockId) SockDesc*
        +createSocket(sockId, localAddr, localPort) SockDesc*
        +findSocketForUnicastPacket() SockDesc*
        +findSocketsForMcastBcastPacket() vector~SockDesc*~
    }
    
    class SockDesc {
        +int sockId
        +bool isBound
        +bool onlyLocalPortIsSet
        +bool reuseAddr
        +L3Address localAddr
        +L3Address remoteAddr
        +int localPort
        +int remotePort
        +bool isBroadcast
        +int multicastOutputInterfaceId
        +bool multicastLoop
        +int ttl
        +short dscp
        +short tos
        +MulticastMembershipTable multicastMembershipTable
        +findMulticastMembership() MulticastMembership*
        +addMulticastMembership()
        +deleteMulticastMembership()
    }
    
    class MulticastMembership {
        +L3Address multicastAddress
        +int interfaceId
        +UdpSourceFilterMode filterMode
        +vector~L3Address~ sourceList
        +isSourceAllowed(sourceAddr) bool
    }
    
    Udp --> "*" SockDesc : socketsByIdMap[sockId]
    Udp --> "*" SockDesc : socketsByPortMap[port]
    SockDesc --> "*" MulticastMembership : multicastMembershipTable
```

**Type definitions** ([src/inet/transportlayer/udp/Udp.h:105-107]()):

| Type alias | Definition | Usage |
|---|---|---|
| `SocketsByIdMap` | `std::map<int, SockDesc*>` | Primary index: `sockId` → `SockDesc*` |
| `SocketsByPortMap` | `std::map<int, SockDescList>` | Port index: `localPort` → `list<SockDesc*>` |
| `SockDescList` | `std::list<SockDesc*>` | Allows multiple sockets with `reuseAddr=true` |
| `MulticastMembershipTable` | `std::vector<MulticastMembership*>` | Sorted by `(multicastAddress, interfaceId)` |

Sources: [src/inet/transportlayer/udp/Udp.h:78-107](), [src/inet/transportlayer/udp/Udp.cc:344-363]()

---

## Socket Lifecycle

Commands arrive from the application via `handleUpperCommand()`. Each command carries a socket ID in the `SocketReq` tag.

**Command dispatch in `handleUpperCommand`:**

| Message kind | Command struct | Method called |
|---|---|---|
| `UDP_C_BIND` | `UdpBindCommand` | `bind()` |
| `UDP_C_CONNECT` | `UdpConnectCommand` | `connect()` |
| `UDP_C_SETOPTION` | `UdpSetOptionCommand` (subclasses) | `setTimeToLive()`, `setDscp()`, etc. |
| `UDP_C_CLOSE` | — | `close()` → sends `UDP_I_SOCKET_CLOSED` |
| `UDP_C_DESTROY` | — | `destroySocket()` |
| `UDP_C_DATA` (packet) | — | `handleUpperPacket()` |

Sources: [src/inet/transportlayer/udp/Udp.cc:142-293]()

### bind() — [src/inet/transportlayer/udp/Udp.cc:295-328]()

Validates address/port availability via `findFirstSocketByLocalAddress()`. Permits sharing if both sockets have `reuseAddr=true`. Creates `SockDesc` via `createSocket()` if needed. Updates `socketsByPortMap` if port changes.

**Algorithm:**
1. Check if `(localAddr, localPort)` already bound
2. If exists and `!(sd->reuseAddr && existing->reuseAddr)`, throw error
3. Get or create `SockDesc`, set `isBound=true`
4. Update `socketsByPortMap[localPort]` entry

### connect() — [src/inet/transportlayer/udp/Udp.cc:384-397]()

Records `remoteAddr` and `remotePort`, clears `onlyLocalPortIsSet`. Connected sockets match only datagrams from the specified peer in `findSocketForUnicastPacket()`.

### Ephemeral Port Allocation — [src/inet/transportlayer/udp/Udp.cc:365-382]()

`getEphemeralPort()` performs linear probing from `lastEphemeralPort` within `[EPHEMERAL_PORTRANGE_START=1024, EPHEMERAL_PORTRANGE_END=5000)`. Wraps around and throws `cRuntimeError` if range exhausted.

**State variable:** `ushort lastEphemeralPort` ([src/inet/transportlayer/udp/Udp.h:117]())

Sources: [src/inet/transportlayer/udp/Udp.cc:295-382](), [src/inet/transportlayer/udp/Udp.h:60-63,117]()

---

## Outgoing Packet Processing

Applications send data by attaching a `SocketReq` tag with the socket ID to a `Packet`, setting `msg->setKind(UDP_C_DATA)`, and sending it to the `appIn` gate. The `handleUpperPacket()` method processes it.

**Outgoing packet flow:**

```mermaid
flowchart TD
    A["handleUpperPacket(Packet*)"]
    B["getOrCreateSocket(socketId)\nresolve SockDesc"]
    C["Fill L3AddressReq\nfrom sd->localAddr / sd->remoteAddr"]
    D["Resolve srcPort / destPort\nfrom L4PortReq or sd->localPort / sd->remotePort"]
    E["Add multicast tags\n(MulticastReq, InterfaceReq)"]
    F["Add TTL / DSCP / TOS tags\nfrom sd->ttl / sd->dscp / sd->tos"]
    G["Build UdpHeader\nsetSourcePort / setDestinationPort / setTotalLengthField"]
    H{"checksumMode?"}
    I["CHECKSUM_COMPUTED:\nset 0x0000, defer to UdpChecksumInsertionHook"]
    J["Other: insertChecksum() now"]
    K["insertTransportProtocolHeader()\naddTag DispatchProtocolReq"]
    L["send(packet, ipOut)"]

    A --> B --> C --> D --> E --> F --> G --> H
    H -->|computed| I --> K
    H -->|other| J --> K
    K --> L
```

Sources: [src/inet/transportlayer/udp/Udp.cc:705-801]()

---

## Incoming Packet Processing

Packets arriving on `ipIn` are dispatched by `handleLowerPacket()` based on the `PacketProtocolTag`:

| Protocol tag | Handler method |
|---|---|
| `Protocol::udp` | `processUDPPacket()` |
| `Protocol::icmpv4` | `processICMPv4Error()` |
| `Protocol::icmpv6` | `processICMPv6Error()` |

**Incoming UDP packet processing in `processUDPPacket()` — [src/inet/transportlayer/udp/Udp.cc:912-1031]():**

```mermaid
flowchart TD
    A["processUDPPacket(Packet*)"]
    B["popAtFront~UdpHeader~()\nread srcPort, destPort, totalLength"]
    C["verifyChecksum(networkProtocol, udpHeader, packet)"]
    D{"checksum valid?"}
    E["numDroppedBadChecksum++\nPacketDropDetails::INCORRECTLY_RECEIVED\ndelete packet"]
    F["L3AddressInd: srcAddr, destAddr\nInterfaceInd: interfaceId"]
    G{"destAddr.isMulticast() ||\npossiblyLocalBroadcast()?"}
    H["findSocketForUnicastPacket(localAddr,\nlocalPort, remoteAddr, remotePort)"]
    I["findSocketsForMcastBcastPacket(localAddr,\nlocalPort, remoteAddr, remotePort, isMulticast)"]
    J{"sockets.empty()?"}
    K["processUndeliverablePacket()\nicmp->sendErrorMessage(ICMP_DESTINATION_UNREACHABLE,\nICMP_DU_PORT_UNREACHABLE)"]
    L["for each socket:\nsendUp(udpHeader, payload->dup(), sd,\nsrcPort, destPort)"]
    M["Attach L3AddressInd, L4PortInd,\nSocketInd tags, send to appOut"]

    A --> B --> C --> D
    D -->|false| E
    D -->|true| F --> G
    G -->|unicast| H --> J
    G -->|multicast/broadcast| I --> J
    J -->|true| K
    J -->|false| L --> M
```

### Socket Matching Algorithms

**`findSocketForUnicastPacket()` — [src/inet/transportlayer/udp/Udp.cc:1031-1062]()**

Priority order:
1. Connected socket: `(localAddr, localPort, remoteAddr, remotePort)` exact match
2. Wildcard local: `(UNSPECIFIED, localPort, remoteAddr, remotePort)` match
3. Unconnected socket: `(localAddr, localPort, UNSPECIFIED, -1)` match
4. Wildcard unconnected: `(UNSPECIFIED, localPort, UNSPECIFIED, -1)` match

Returns first match or `nullptr`.

**`findSocketsForMcastBcastPacket()` — [src/inet/transportlayer/udp/Udp.cc:1064-1092]()**

Iterates all sockets on `localPort`:
- **Broadcast**: Requires `sd->isBroadcast == true`
- **Multicast**: Calls `sd->findMulticastMembership(destAddr, interfaceId)`, then `membership->isSourceAllowed(srcAddr)` to check source filter

Returns `vector<SockDesc*>` of all matching sockets. Each gets a duplicate packet.

Sources: [src/inet/transportlayer/udp/Udp.cc:912-1092]()

---

## Checksum Handling

The `checksumMode` parameter controls how checksums are computed and verified. The module reads this parameter in `INITSTAGE_LOCAL` via `parseChecksumMode()`.

### Checksum Modes

| Mode | Value written to header | When computed |
|---|---|---|
| `CHECKSUM_DISABLED` | `0x0000` | Never |
| `CHECKSUM_DECLARED_CORRECT` | `0xC00D` | Never (simulation-only) |
| `CHECKSUM_DECLARED_INCORRECT` | `0xBAAD` | Never (simulation-only) |
| `CHECKSUM_COMPUTED` | Actual one's complement sum | At send time or via hook |

### Checksum Computation — [src/inet/transportlayer/udp/Udp.cc:836-864]()

`computeChecksum()` computes RFC 768 one's complement sum over:

1. **TransportPseudoHeader** ([src/inet/transportlayer/common/TransportPseudoHeader_m.h]()):
   - IPv4: 12 bytes (srcAddr, destAddr, protocol=17, length)
   - IPv6: 40 bytes (srcAddr, destAddr, length, nextHeader=17)
2. **UdpHeader** with `checksum=0x0000`
3. **Payload** (UDP data)

Serialization: `MemoryOutputStream` + `Chunk::serialize()` → `internetChecksum()` ([src/inet/common/checksum/Checksum.cc]())

RFC 768 special case: `checksum==0x0000` → `0xFFFF` (distinguishes from disabled checksum).

### UdpChecksumInsertionHook — [src/inet/transportlayer/udp/Udp.h:41-49]()

Registered at `INITSTAGE_TRANSPORT_LAYER` when `checksumMode == CHECKSUM_COMPUTED`:

```cpp
// Udp.cc:93-118
cModuleType *moduleType = cModuleType::get("inet.transportlayer.udp.UdpChecksumInsertionHook");
auto checksumInsertion = check_and_cast<UdpChecksumInsertionHook*>(
    moduleType->create("checksumInsertion", this));
checksumInsertion->callInitialize();

auto ipv4 = dynamic_cast<INetfilter*>(findModuleByPath("^.ipv4.ip"));
if (ipv4 != nullptr)
    ipv4->registerHook(0, checksumInsertion);
```

Hook invocation: `datagramPostRoutingHook()` → extracts `UdpHeader` → calls `Udp::insertChecksum()` with resolved source address → updates header in-place.

**Rationale:** Source address unknown until routing decision completes ([src/inet/networklayer/ipv4/Ipv4.cc:188-241]()).

Sources: [src/inet/transportlayer/udp/Udp.cc:93-118,803-864](), [src/inet/transportlayer/udp/Udp.h:41-49]()

---

## Multicast Support

Multicast state per socket: `multicastMembershipTable` (sorted `vector<MulticastMembership*>` by `(multicastAddress, interfaceId)`).

### Multicast Operations

**Socket option dispatch in `handleUpperCommand()` — [src/inet/transportlayer/udp/Udp.cc:159-266]():**

| Command | Method | State Change |
|---|---|---|
| `UDP_C_SETOPTION_JOIN_MCAST_GRP` | `joinMulticastGroups()` | Create membership: `filterMode=UDP_EXCLUDE_MCAST_SOURCES`, `sourceList={}` (all sources) |
| `UDP_C_SETOPTION_LEAVE_MCAST_GRP` | `leaveMulticastGroups()` | Delete membership, call `NetworkInterface::changeMulticastGroupMembership()` |
| `UDP_C_SETOPTION_BLOCK_MCAST_SRC` | `blockMulticastSources()` | `filterMode=EXCLUDE`: append to `sourceList` |
| `UDP_C_SETOPTION_UNBLOCK_MCAST_SRC` | `unblockMulticastSources()` | `filterMode=EXCLUDE`: remove from `sourceList` |
| `UDP_C_SETOPTION_JOIN_MCAST_SRC` | `joinMulticastSources()` | Create/update: `filterMode=UDP_INCLUDE_MCAST_SOURCES`, append to `sourceList` |
| `UDP_C_SETOPTION_LEAVE_MCAST_SRC` | `leaveMulticastSources()` | `filterMode=INCLUDE`: remove from `sourceList` |
| `UDP_C_SETOPTION_SET_MCAST_SRC_FILTER` | `setMulticastSourceFilter()` | Atomic set: `filterMode` + `sourceList` |

### Source Filtering Algorithm — [src/inet/transportlayer/udp/Udp.cc:1068-1084]()

`MulticastMembership::isSourceAllowed(srcAddr)`:
- `INCLUDE` mode: `srcAddr ∈ sourceList` → allowed
- `EXCLUDE` mode: `srcAddr ∉ sourceList` → allowed

### Interface Propagation — [src/inet/transportlayer/udp/Udp.cc:488-505]()

`addMulticastAddressToInterface(ie, multicastAddr)`:
- **IPv4**: `ie->getProtocolDataForUpdate<Ipv4InterfaceData>()->joinMulticastGroup(multicastAddr.toIpv4())`
- **IPv6**: `ie->getProtocolDataForUpdate<Ipv6InterfaceData>()->assignAddress(multicastAddr.toIpv6(), ...)`
- **Generic**: `ie->joinMulticastGroup(multicastAddr)`

Called from `joinMulticastGroups()` for each interface (or all interfaces if `interfaceId==-1`).

### Multicast Loop

`SockDesc::multicastLoop` (default from `par("defaultMulticastLoop")`) → attached as `MulticastReq` tag ([src/inet/transportlayer/udp/Udp.cc:755-756]()). Ipv4 module reads this to send loopback copy ([src/inet/networklayer/ipv4/Ipv4.cc:424-528]()).

Sources: [src/inet/transportlayer/udp/Udp.cc:451-699](), [src/inet/transportlayer/udp/Udp.h:65-76]()

---

## ICMP Error Handling

ICMP error packets arrive on `ipIn` with `PacketProtocolTag` set to `Protocol::icmpv4` or `Protocol::icmpv6`. `handleLowerPacket()` dispatches to `processICMPv4Error()` or `processICMPv6Error()`.

**Error processing flow — [src/inet/transportlayer/udp/Udp.cc:1100-1156]():**

```mermaid
flowchart TD
    A["processICMPv4Error(Packet*) /\nprocessICMPv6Error(Packet*)"]
    B["peek IcmpHeader / Icmpv6Header\nread ICMP type/code"]
    C["peek quoted Ipv4Header / Ipv6Header\nfrom ICMP payload"]
    D["peek quoted UdpHeader\nat offset ipHeader->getHeaderLength()"]
    E["Extract srcPort, destPort from\nquoted UdpHeader"]
    F["findSocketForUnicastPacket(\norigDestAddr, destPort, origSrcAddr, srcPort)"]
    G{"socket found?"}
    H["sendUpErrorIndication(sd, localAddr,\nlocalPort, remoteAddr, remotePort, packet)"]
    I["Create UdpErrorIndication\nattach original packet data"]
    J["send to appOut with SocketInd tag"]
    K["delete packet\n(no matching socket)"]
    
    A --> B --> C --> D --> E --> F --> G
    G -->|yes| H --> I --> J
    G -->|no| K
```

**Key details:**

- Quoted headers: ICMP payload contains original IP header + first 8 bytes of transport header (RFC 792/4443)
- Port extraction: Original `srcPort`/`destPort` from quoted UDP header identify affected socket
- Unmatched errors: Silently dropped (application may have closed socket)
- Error types delivered: `ICMP_DESTINATION_UNREACHABLE`, `ICMP_TIME_EXCEEDED`, `ICMP_PARAMETER_PROBLEM` (IPv4); equivalent ICMPv6 types

Sources: [src/inet/transportlayer/udp/Udp.cc:1100-1200](), [src/inet/networklayer/ipv4/Icmp.cc:162-189]()

---

## Socket Option Summary

All per-socket options are set on a `SockDesc` instance via methods that can be called from `handleUpperCommand()`:

```mermaid
flowchart LR
    subgraph "SockDesc fields"
        T["ttl"]
        D["dscp"]
        O["tos"]
        B["isBroadcast"]
        MI["multicastOutputInterfaceId"]
        ML["multicastLoop"]
        RA["reuseAddr"]
    end
    subgraph "Udp methods"
        STL["setTimeToLive()"]
        SD["setDscp()"]
        ST["setTos()"]
        SB["setBroadcast()"]
        SMOI["setMulticastOutputInterface()"]
        SML["setMulticastLoop()"]
        SRA["setReuseAddress()"]
    end
    STL --> T
    SD --> D
    ST --> O
    SB --> B
    SMOI --> MI
    SML --> ML
    SRA --> RA
```

Sources: [src/inet/transportlayer/udp/Udp.cc:416-449](), [src/inet/transportlayer/udp/Udp.h:146-159]()

---

## Statistics and Observability

The `Udp` module tracks four scalar counters watched at runtime:

| Counter | Incremented in |
|---|---|
| `numSent` | `handleUpperPacket()` after sending to IP |
| `numPassedUp` | `sendUp()` for each socket delivery |
| `numDroppedWrongPort` | `processUndeliverablePacket()` |
| `numDroppedBadChecksum` | `processUDPPacket()` on failed `verifyChecksum()` |

Signals emitted: `packetSentSignal`, `packetSentToLowerSignal`, `packetReceivedSignal`, `packetReceivedFromLowerSignal`.

Sources: [src/inet/transportlayer/udp/Udp.cc:62-91](), [src/inet/transportlayer/udp/Udp.h:127-130]()

---

