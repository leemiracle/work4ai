<!-- source: DeepWiki mcp.deepwiki.com · repo inet-framework/inet · extra page ICMP and Error Handling · fetched 2026-11-22 -->

# ICMP and Error Handling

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



This page covers the ICMP (IPv4) and ICMPv6 implementations in INET, including how each module generates and processes error messages, how the IPv4 and IPv6 modules trigger ICMP errors, and how ICMP errors propagate up to transport-layer protocols such as UDP. For the IPv4 and IPv6 packet forwarding logic that *invokes* these error-generation functions, see [IPv4 and IPv6 Implementation](#2.2.1). For multicast group management via IGMP, see [Multicast and IGMP](#2.2.3).

---

## Module Overview

Two separate modules handle ICMP processing, one per IP version:

| Class | Protocol Tag | Source File | NED Module |
|---|---|---|---|
| `Icmp` | `Protocol::icmpv4` | `src/inet/networklayer/ipv4/Icmp.cc` | `Icmp` |
| `Icmpv6` | `Protocol::icmpv6` | `src/inet/networklayer/icmpv6/Icmpv6.cc` | `Icmpv6` |

A third module, `Ipv6NeighbourDiscovery`, handles ICMPv6-based neighbor discovery and uses `Icmpv6` to send error messages when resolution fails.

---

## ICMPv4 — The `Icmp` Module

### Gate Topology

**Diagram: `Icmp` module gate connections**

```mermaid
graph LR
    TransportLayer["Transport Layer\n(UDP, TCP, Ping...)"]
    Icmp["Icmp\n(src/inet/networklayer/ipv4/Icmp.cc)"]
    IPv4["Ipv4\n(Ipv4.cc)"]

    TransportLayer -- "transportIn" --> Icmp
    Icmp -- "transportOut" --> TransportLayer
    Icmp -- "ipOut" --> IPv4
    IPv4 -- "ipIn" --> Icmp
```

Sources: [src/inet/networklayer/ipv4/Icmp.cc:57-61](), [src/inet/networklayer/ipv4/Icmp.h:27-73]()

The `Icmp` module connects bidirectionally to `Ipv4` (via `ipIn`/`ipOut`) and to transport-layer protocols (via `transportIn`/`transportOut`). It registers itself at initialization:

- Service: `Protocol::icmpv4` on `transportIn` / `transportOut`
- Protocol: `Protocol::icmpv4` on `ipOut` / `ipIn`

[src/inet/networklayer/ipv4/Icmp.cc:57-61]()

### Error Message Generation

Two public methods are called by other modules to generate errors:

**`sendErrorMessage(Packet *packet, int inputInterfaceId, IcmpType type, IcmpCode code)`**

Called by `Ipv4` and other modules to emit an ICMP error in response to a problematic datagram. Internally it:
1. Calls `maySendErrorMessage` to decide whether the error is eligible.
2. Allocates a new `Packet` and a `makeShared<IcmpHeader>()`.
3. Quotes the original IP header plus up to `quoteLength` bytes of payload.
4. Inserts a checksum via `insertChecksum`.
5. Calls `sendOrProcessIcmpPacket`.

[src/inet/networklayer/ipv4/Icmp.cc:162-189]()

**`sendPtbMessage(Packet *packet, int mtu)`**

Used specifically for "Packet Too Big" ICMP responses (used by the IPv4 layer when a datagram exceeds MTU and the DF bit is set). Constructs an `IcmpPtb` chunk with the MTU value.

[src/inet/networklayer/ipv4/Icmp.cc:134-160]()

**`sendOrProcessIcmpPacket(Packet *packet, Ipv4Address origSrcAddr)`**

If `origSrcAddr` is unspecified (i.e. the error source is this node), the ICMP message is delivered locally by calling `processIcmpMessage` directly. Otherwise it is sent via `sendToIP`, which dispatches to `ipOut`.

[src/inet/networklayer/ipv4/Icmp.cc:116-132]()

### Error Suppression Rules

`maySendErrorMessage` applies RFC-mandated filtering before allowing an error to be sent:

| Condition | Action |
|---|---|
| Destination is multicast or broadcast | Suppress |
| Source is unspecified, multicast, or broadcast | Suppress |
| Packet is a non-zero fragment (`fragmentOffset != 0`) | Suppress |
| Encapsulated protocol is ICMP and inner message is an error type | Suppress |

[src/inet/networklayer/ipv4/Icmp.cc:77-114]()

### Incoming ICMP Message Processing

When a packet arrives on `ipIn`, `processIcmpMessage` dispatches based on type:

**Diagram: `processIcmpMessage` dispatch**

```mermaid
flowchart TD
    A["processIcmpMessage(Packet*)"]
    A --> CHK["verifyChecksum()"]
    CHK -- "fail" --> DROP["drop packet"]
    CHK -- "pass" --> TYPE["read IcmpHeader type"]

    TYPE --> R["ICMP_REDIRECT\n(not implemented, drop)"]
    TYPE --> E["ICMP_DESTINATION_UNREACHABLE\nICMP_TIME_EXCEEDED\nICMP_PARAMETER_PROBLEM"]
    TYPE --> ER["ICMP_ECHO_REQUEST"]
    TYPE --> TS["ICMP_TIMESTAMP_REQUEST"]
    TYPE --> IG["ICMP_ECHO_REPLY\nICMP_TIMESTAMP_REPLY\n(delete)"]

    E --> INNER["peek inner Ipv4Header\nget transportProtocol"]
    INNER -- "IP_PROT_ICMP" --> EO["errorOut()\n(delete)"]
    INNER -- "other" --> FWD["add DispatchProtocolReq\nsend to transportOut"]

    ER --> PE["processEchoRequest()"]
    TS --> PE
```

Sources: [src/inet/networklayer/ipv4/Icmp.cc:219-285]()

Error types (`ICMP_DESTINATION_UNREACHABLE`, `ICMP_TIME_EXCEEDED`, `ICMP_PARAMETER_PROBLEM`) are dispatched upward to whichever transport protocol was registered via `handleRegisterProtocol`. The protocol number is extracted from the quoted inner IP header.

[src/inet/networklayer/ipv4/Icmp.cc:239-264]()

### Echo Request Handling

`processEchoRequest` swaps source and destination addresses and sends an `IcmpEchoReply`. The identifier and sequence number from the request are copied verbatim.

[src/inet/networklayer/ipv4/Icmp.cc:292-316]()

### Checksum Handling

`Icmp` supports three `ChecksumMode` values, controlled by the `checksumMode` NED parameter:

| Mode | Behavior |
|---|---|
| `CHECKSUM_DECLARED_CORRECT` | Sets checksum to `0xC00D` (never actually computed) |
| `CHECKSUM_DECLARED_INCORRECT` | Sets checksum to `0xBAAD` |
| `CHECKSUM_COMPUTED` | Computes real Internet checksum over header + payload |

`verifyChecksum` mirrors this: for `CHECKSUM_COMPUTED` it re-runs the checksum and expects the result to be zero (one's complement identity).

[src/inet/networklayer/ipv4/Icmp.cc:347-395]()

### `quoteLength` Parameter

The amount of the original datagram appended to error messages is controlled by `quoteLength` (minimum 8 bytes per RFC). It is clamped to the actual packet length:

```
curQuoteLength = min(packet->getDataLength(), ipHeader->getHeaderLength() + quoteLength)
```

[src/inet/networklayer/ipv4/Icmp.cc:182-184]()

---

## ICMPv6 — The `Icmpv6` Module

### Gate Topology

**Diagram: `Icmpv6` module connections**

```mermaid
graph LR
    TransportLayer["Transport Layer\n(UDP, Ping6...)"]
    Icmpv6["Icmpv6\n(src/inet/networklayer/icmpv6/Icmpv6.cc)"]
    IPv6["Ipv6\n(Ipv6.cc)"]
    ND["Ipv6NeighbourDiscovery\n(Ipv6NeighbourDiscovery.cc)"]

    TransportLayer -- "transportIn" --> Icmpv6
    Icmpv6 -- "transportOut" --> TransportLayer
    Icmpv6 -- "ipv6Out" --> IPv6
    IPv6 -- "ipv6In" --> Icmpv6
    ND -- "calls sendErrorMessage()" --> Icmpv6
```

Sources: [src/inet/networklayer/icmpv6/Icmpv6.cc:27-44](), [src/inet/networklayer/icmpv6/Icmpv6.h:1-50]()

### Incoming Message Processing

All messages arriving on `ipv6In` are passed to `processICMPv6Message`. ICMPv6 uses type code ranges to separate errors from informational messages:

| Type Range | Category | Action |
|---|---|---|
| `type < 128` | Error messages | Forwarded to transport layer via `transportOut` |
| `type >= 128` | Informational messages | Handled locally (echo reply, ND messages, etc.) |

[src/inet/networklayer/icmpv6/Icmpv6.cc:60-130]()

For error messages (type < 128), the module peeks at the embedded `Ipv6Header` to determine the transport protocol, then sets a `DispatchProtocolReq` tag and sends the packet to `transportOut`. If the inner protocol is `IP_PROT_IPv6_ICMP`, the error is passed to `errorOut` (discarded).

### Error Message Generation

`Icmpv6::sendErrorMessage(Packet *packet, ICMPv6Type type, int code)` is called by both `Ipv6` and `Ipv6NeighbourDiscovery`. It:
1. Checks `maySendErrorMessage`.
2. Constructs the appropriate ICMPv6 header chunk (e.g. `Icmpv6DestUnreachableMsg`, `Icmpv6TimeExceededMsg`).
3. Computes/inserts checksum.
4. Sends via `ipv6Out`.

[src/inet/networklayer/icmpv6/Icmpv6.cc:130-200]()

---

## Ipv6 Neighbour Discovery — `Ipv6NeighbourDiscovery`

`Ipv6NeighbourDiscovery` is a distinct module that implements RFC 4861 Neighbor Discovery Protocol (NDP) using ICMPv6 message types. It is not an ICMP error handler itself, but shares the ICMPv6 channel.

### NDP Message Types Handled

`processNDMessage` dispatches on the ICMPv6 type:

| ICMPv6 Type | Handler Method |
|---|---|
| `ICMPv6_ROUTER_SOL` | `processRsPacket` |
| `ICMPv6_ROUTER_AD` | `processRaPacket` |
| `ICMPv6_NEIGHBOUR_SOL` | `processNsPacket` |
| `ICMPv6_NEIGHBOUR_AD` | `processNaPacket` |
| `ICMPv6_REDIRECT` | `processRedirectPacket` |

[src/inet/networklayer/icmpv6/Ipv6NeighbourDiscovery.cc:189-215]()

### Neighbour Cache States

`Ipv6NeighbourDiscovery` maintains a neighbour cache (`Ipv6NeighbourCache`). Each entry has a reachability state used to determine whether packets can be forwarded immediately or must be queued:

```mermaid
stateDiagram-v2
    [*] --> INCOMPLETE : "new entry (multicast link)"
    [*] --> STALE : "new entry (P2P link)"
    INCOMPLETE --> STALE : "address resolved"
    STALE --> DELAY : "packet sent to neighbor"
    DELAY --> PROBE : "delay timer expired"
    PROBE --> REACHABLE : "solicited NA received"
    PROBE --> [*] : "max probes exceeded (delete)"
    REACHABLE --> STALE : "reachability timer expired"
```

Sources: [src/inet/networklayer/icmpv6/Ipv6NeighbourDiscovery.cc:279-308](), [src/inet/networklayer/icmpv6/Ipv6NeighbourDiscovery.h:1-50]()

### ICMPv6 Error from ND

When no next-hop interface can be determined for an outgoing packet, `Ipv6NeighbourDiscovery` calls:

```cpp
icmpv6->sendErrorMessage(packet, ICMPv6_DESTINATION_UNREACHABLE, NO_ROUTE_TO_DEST);
```

[src/inet/networklayer/icmpv6/Ipv6NeighbourDiscovery.cc:242-244]()

### Key Timers

| Timer Kind (`MK_*`) | Purpose |
|---|---|
| `MK_ASSIGN_LINKLOCAL_ADDRESS` | Bootstrap link-local address assignment |
| `MK_SEND_PERIODIC_RTRADV` | Periodic router advertisement |
| `MK_DAD_TIMEOUT` | Duplicate Address Detection timeout |
| `MK_RD_TIMEOUT` | Router Discovery timeout |
| `MK_NUD_TIMEOUT` | Neighbour Unreachability Detection timeout |
| `MK_AR_TIMEOUT` | Address Resolution timeout |

[src/inet/networklayer/icmpv6/Ipv6NeighbourDiscovery.cc:28-35]()

---

## How IPv4 Triggers ICMP Errors

The `Ipv4` class holds a reference to `Icmp` via `ModuleRefByPar<Icmp> icmp` [src/inet/networklayer/ipv4/Ipv4.h:68](). It calls `icmp->sendErrorMessage(...)` (through a local wrapper `sendIcmpError`) in the following situations:

**Diagram: IPv4 error trigger points**

```mermaid
flowchart TD
    HDR["handleIncomingDatagram()"]
    HDR -- "totalLength > packetLength" --> PE1["sendIcmpError(packet, ifaceId,\nICMP_PARAMETER_PROBLEM, 0)"]
    HDR -- "hasBitError() in header region" --> PE2["sendIcmpError(packet, ifaceId,\nICMP_PARAMETER_PROBLEM, 0)"]

    RU["routeUnicastPacket()"]
    RU -- "no route found (!destIE)" --> DU["sendIcmpError(packet, fromIE,\nICMP_DESTINATION_UNREACHABLE, 0)"]

    FA["fragmentAndSend() / prepareForForwarding()"]
    FA -- "TTL decremented to 0" --> TE["sendIcmpError(packet, ifaceId,\nICMP_TIME_EXCEEDED, 0)"]
```

Sources: [src/inet/networklayer/ipv4/Ipv4.cc:249-251](), [src/inet/networklayer/ipv4/Ipv4.cc:265-268](), [src/inet/networklayer/ipv4/Ipv4.cc:615-622]()

---

## ICMP Error Propagation to Transport Layer

**Diagram: Full ICMP error propagation path (IPv4 example)**

```mermaid
sequenceDiagram
    participant NW as "Network (lower layer)"
    participant IPv4 as "Ipv4.cc"
    participant ICMP as "Icmp.cc"
    participant UDP as "Udp.cc"
    participant App as "Application"

    NW->>IPv4: "incoming packet (no route)"
    IPv4->>ICMP: "sendErrorMessage(pkt, ifaceId,\nICMP_DESTINATION_UNREACHABLE, 0)"
    ICMP->>ICMP: "maySendErrorMessage() → true"
    ICMP->>ICMP: "build IcmpHeader + quoted IP header"
    ICMP->>IPv4: "send on ipOut to origSrcAddr"
    Note over IPv4: "ICMP error reaches original sender"
    IPv4->>ICMP: "packet arrives on ipIn"
    ICMP->>ICMP: "processIcmpMessage()"
    ICMP->>ICMP: "peek inner Ipv4Header → IP_PROT_UDP"
    ICMP->>UDP: "send on transportOut\n(DispatchProtocolReq=UDP, SP_INDICATION)"
    UDP->>UDP: "handleLowerPacket → processICMPv4Error()"
    UDP->>App: "sendUpErrorIndication()"
```

Sources: [src/inet/networklayer/ipv4/Icmp.cc:239-264](), [src/inet/transportlayer/udp/Udp.cc:124-140](), [src/inet/transportlayer/udp/Udp.h:174-175]()

### Transport Protocol Registration

`Icmp` tracks which transport protocols are present above it. When a protocol registers itself (calls `registerProtocol`) with a gate connected to `transportOut`, `Icmp::handleRegisterProtocol` inserts its IP protocol number into `transportProtocols`:

```cpp
int protocolNumber = ProtocolGroup::getIpProtocolGroup()->findProtocolNumber(&protocol);
if (protocolNumber != -1)
    transportProtocols.insert(protocolNumber);
```

[src/inet/networklayer/ipv4/Icmp.cc:337-345]()

If the embedded transport protocol in an error is not in this set, the packet is dropped with a log message.

### UDP's ICMP Error Processing

`Udp::handleLowerPacket` inspects the `PacketProtocolTag`:

- If `Protocol::udp` → `processUDPPacket`
- If `Protocol::icmpv4` → `processICMPv4Error`
- If `Protocol::icmpv6` → `processICMPv6Error`

[src/inet/transportlayer/udp/Udp.cc:124-140]()

`processICMPv4Error` and `processICMPv6Error` extract the quoted UDP header (port numbers) from the ICMP error payload, look up the corresponding socket descriptor, and call `sendUpErrorIndication` to deliver the error indication to the application.

[src/inet/transportlayer/udp/Udp.h:174-175]()

---

## ICMP Message Header Types

Defined in `src/inet/networklayer/ipv4/IcmpHeader.msg`:

| Message Class | ICMP Type | Description |
|---|---|---|
| `IcmpHeader` | (base) | type, code, checksum fields |
| `IcmpEchoRequest` | `ICMP_ECHO_REQUEST` (8) | Ping request |
| `IcmpEchoReply` | `ICMP_ECHO_REPLY` (0) | Ping reply |
| `IcmpPtb` | `ICMP_DESTINATION_UNREACHABLE` with code 4 | Packet Too Big (includes MTU field) |

The `IcmpType` and `IcmpCode` integer types map to standard ICMP numeric values. The key error types referenced in the codebase:

| Constant | Numeric Value | Meaning |
|---|---|---|
| `ICMP_DESTINATION_UNREACHABLE` | 3 | No route / port unreachable |
| `ICMP_TIME_EXCEEDED` | 11 | TTL expired in transit |
| `ICMP_PARAMETER_PROBLEM` | 12 | Header field error / bit error |
| `ICMP_REDIRECT` | 5 | Redirect (not implemented) |

Sources: [src/inet/networklayer/ipv4/IcmpHeader.msg:1-80](), [src/inet/networklayer/ipv4/Icmp.cc:232-284]()

---

## ICMPv6 Message Types

ICMPv6 types are defined in `src/inet/networklayer/icmpv6/Icmpv6Header_m.h` (generated from `.msg`). Relevant constants used in error handling:

| Constant | Type Value | Direction |
|---|---|---|
| `ICMPv6_DESTINATION_UNREACHABLE` | 1 | Error (< 128) |
| `ICMPv6_PACKET_TOO_BIG` | 2 | Error (< 128) |
| `ICMPv6_TIME_EXCEEDED` | 3 | Error (< 128) |
| `ICMPv6_PARAMETER_PROBLEM` | 4 | Error (< 128) |
| `ICMPv6_ECHO_REQUEST` | 128 | Informational |
| `ICMPv6_ECHO_REPLY` | 129 | Informational |
| `ICMPv6_ROUTER_SOL` | 133 | NDP |
| `ICMPv6_ROUTER_AD` | 134 | NDP |
| `ICMPv6_NEIGHBOUR_SOL` | 135 | NDP |
| `ICMPv6_NEIGHBOUR_AD` | 136 | NDP |
| `ICMPv6_REDIRECT` | 137 | NDP |

Sources: [src/inet/networklayer/icmpv6/Icmpv6.cc:60-130](), [src/inet/networklayer/icmpv6/Ipv6NeighbourDiscovery.cc:189-215]()

---

