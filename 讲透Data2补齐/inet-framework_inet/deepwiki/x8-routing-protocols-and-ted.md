<!-- source: DeepWiki mcp.deepwiki.com · repo inet-framework/inet · extra page Routing Protocols and TED · fetched 2026-11-22 -->

# Routing Protocols and TED

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [src/inet/linklayer/common/EtherType.msg](src/inet/linklayer/common/EtherType.msg)
- [src/inet/linklayer/common/MacAddress.cc](src/inet/linklayer/common/MacAddress.cc)
- [src/inet/linklayer/common/MacAddress.h](src/inet/linklayer/common/MacAddress.h)
- [src/inet/linklayer/ieee80211/mac/protectionmechanism/OriginatorProtectionMechanism.cc](src/inet/linklayer/ieee80211/mac/protectionmechanism/OriginatorProtectionMechanism.cc)
- [src/inet/linklayer/ieee80211/mac/protectionmechanism/SingleProtectionMechanism.cc](src/inet/linklayer/ieee80211/mac/protectionmechanism/SingleProtectionMechanism.cc)
- [src/inet/linklayer/ieee80211/mgmt/Ieee80211AgentSta.cc](src/inet/linklayer/ieee80211/mgmt/Ieee80211AgentSta.cc)
- [src/inet/linklayer/ieee80211/mgmt/Ieee80211AgentSta.h](src/inet/linklayer/ieee80211/mgmt/Ieee80211AgentSta.h)
- [src/inet/linklayer/ieee80211/mgmt/Ieee80211AgentSta.ned](src/inet/linklayer/ieee80211/mgmt/Ieee80211AgentSta.ned)
- [src/inet/networklayer/common/IpProtocolId.msg](src/inet/networklayer/common/IpProtocolId.msg)
- [src/inet/networklayer/rsvpte/RsvpTe.cc](src/inet/networklayer/rsvpte/RsvpTe.cc)
- [src/inet/networklayer/ted/LinkStateRouting.cc](src/inet/networklayer/ted/LinkStateRouting.cc)
- [src/inet/networklayer/ted/Ted.cc](src/inet/networklayer/ted/Ted.cc)
- [src/inet/networklayer/ted/Ted.h](src/inet/networklayer/ted/Ted.h)
- [src/inet/networklayer/wiseroute/WiseRoute.h](src/inet/networklayer/wiseroute/WiseRoute.h)
- [src/inet/protocolelement/fragmentation/policy/LengthBasedFragmenterPolicy.cc](src/inet/protocolelement/fragmentation/policy/LengthBasedFragmenterPolicy.cc)
- [src/inet/transportlayer/sctp/SctpSendStream.cc](src/inet/transportlayer/sctp/SctpSendStream.cc)
- [tests/fingerprint/TenBase-T1S-CSMACD.csv](tests/fingerprint/TenBase-T1S-CSMACD.csv)
- [tests/fingerprint/TenBase-T1S-HalfDuplex.csv](tests/fingerprint/TenBase-T1S-HalfDuplex.csv)
- [tests/fingerprint/TenBase-T1S-PLCA.csv](tests/fingerprint/TenBase-T1S-PLCA.csv)
- [tests/fingerprint/TenBase-T1S.csv](tests/fingerprint/TenBase-T1S.csv)
- [tests/fingerprint/eigrp.csv](tests/fingerprint/eigrp.csv)
- [tests/fingerprint/ethernet.csv](tests/fingerprint/ethernet.csv)
- [tests/fingerprint/examples-TODO.csv_off](tests/fingerprint/examples-TODO.csv_off)
- [tests/fingerprint/examples.csv](tests/fingerprint/examples.csv)
- [tests/fingerprint/examples.csv.unstable](tests/fingerprint/examples.csv.unstable)
- [tests/fingerprint/external-tcpip.csv](tests/fingerprint/external-tcpip.csv)
- [tests/fingerprint/showcases.csv](tests/fingerprint/showcases.csv)
- [tests/fingerprint/tutorials.csv](tests/fingerprint/tutorials.csv)
- [tests/fingerprint/voipstream.csv](tests/fingerprint/voipstream.csv)
- [tutorials/index.rst](tutorials/index.rst)

</details>



## Purpose and Scope

This document covers INET's routing protocol implementations and the Traffic Engineering Database (TED) system. It explains the architecture of dynamic routing protocols (OSPF, BGP, EIGRP, AODV, DSDV, GPSR, RIP), the TED module that maintains network topology information, the LinkStateRouting protocol for flooding link states, and RSVP-TE for MPLS traffic engineering path establishment.

For information about static routing and the network configurator, see [Network Configuration and Topology](#4). For IP protocol implementations, see [IPv4 and IPv6 Implementation](#2.2.1). For protocol identification across layers, see [Protocol Identification System](#3).

## Architecture Overview

```mermaid
graph TB
    subgraph "Routing Protocol Types"
        PROACTIVE["Proactive Protocols<br/>OSPF, BGP, EIGRP, RIP"]
        REACTIVE["Reactive Protocols<br/>AODV, DSDV"]
        POSITION["Position-Based<br/>GPSR"]
    end
    
    subgraph "Traffic Engineering"
        TED["Ted Module<br/>Traffic Engineering Database"]
        LSR["LinkStateRouting<br/>Floods Link States"]
        RSVPTE["RsvpTe<br/>Path Signaling"]
    end
    
    subgraph "Core Components"
        RT["IIpv4RoutingTable<br/>Routing Table"]
        IFT["IInterfaceTable<br/>Interface Table"]
        RESOLVER["L3AddressResolver<br/>Address Resolution"]
    end
    
    subgraph "Protocol Registry"
        PROTOCOL["Protocol Class<br/>Protocol::ospf<br/>Protocol::bgp<br/>Protocol::eigrp<br/>Protocol::aodv<br/>Protocol::linkStateRouting<br/>Protocol::rsvpTe"]
        PROTGROUP["ProtocolGroup<br/>ipProtocols<br/>IP_PROT_OSPF<br/>IP_PROT_EIGRP"]
    end
    
    PROACTIVE --> RT
    REACTIVE --> RT
    POSITION --> RT
    
    TED -->|"provides topology"| RSVPTE
    LSR -->|"updates"| TED
    TED -->|"notifies via<br/>tedChangedSignal"| RSVPTE
    TED -->|"notifies"| LSR
    
    TED --> RT
    TED --> IFT
    LSR --> RT
    LSR --> IFT
    
    PROACTIVE -.->|"identified by"| PROTOCOL
    REACTIVE -.->|"identified by"| PROTOCOL
    LSR -.->|"identified by"| PROTOCOL
    RSVPTE -.->|"identified by"| PROTOCOL
    
    PROTOCOL -->|"mapped in"| PROTGROUP
    
    RESOLVER -.->|"used by"| TED
    RESOLVER -.->|"used by"| LSR
```

**Sources:** [src/inet/networklayer/ted/Ted.cc](), [src/inet/networklayer/ted/LinkStateRouting.cc](), [src/inet/networklayer/rsvpte/RsvpTe.cc](), [src/inet/common/Protocol.h](), [src/inet/common/ProtocolGroup.cc]()

## Traffic Engineering Database (TED)

### TED Module Architecture

The `Ted` module maintains a network-wide view of link states for traffic engineering purposes. It stores bandwidth availability, link metrics, and topology information.

```mermaid
graph TB
    subgraph "Ted Module"
        TEDMOD["Ted<br/>define_module"]
        TEDLIST["ted vector<br/>TeLinkStateInfo entries"]
    end
    
    subgraph "TeLinkStateInfo Structure"
        LSI["TeLinkStateInfo"]
        ADVROUTER["advrouter: Ipv4Address<br/>Advertising Router"]
        LINKID["linkid: Ipv4Address<br/>Destination Router"]
        LOCAL["local: Ipv4Address<br/>Local Interface IP"]
        REMOTE["remote: Ipv4Address<br/>Remote Interface IP"]
        MAXBW["MaxBandwidth: double"]
        UNRESVBW["UnResvBandwidth[8]: double<br/>Per Priority Class"]
        METRIC["metric: double"]
        STATE["state: bool<br/>Link Up/Down"]
    end
    
    subgraph "Initialization"
        RT["IIpv4RoutingTable<br/>routerId"]
        IFT["IInterfaceTable<br/>Physical Interfaces"]
        EXTRACT["extractTopology()<br/>Build Initial TED"]
    end
    
    subgraph "Operations"
        GETLINKLIST["getLinkList()<br/>Query TED"]
        REBUILD["rebuildRoutingTable()<br/>Dijkstra SPF"]
        SIGNAL["emit tedChangedSignal"]
    end
    
    TEDMOD -->|"contains"| TEDLIST
    TEDLIST -->|"entries"| LSI
    
    LSI --> ADVROUTER
    LSI --> LINKID
    LSI --> LOCAL
    LSI --> REMOTE
    LSI --> MAXBW
    LSI --> UNRESVBW
    LSI --> METRIC
    LSI --> STATE
    
    RT -->|"provides routerId"| TEDMOD
    IFT -->|"interface info"| EXTRACT
    EXTRACT -->|"populates"| TEDLIST
    
    GETLINKLIST -->|"reads"| TEDLIST
    REBUILD -->|"uses"| TEDLIST
    REBUILD -->|"after changes"| SIGNAL
```

**Sources:** [src/inet/networklayer/ted/Ted.cc:27-47](), [src/inet/networklayer/ted/Ted.h]()

### TED Initialization Process

The TED module extracts initial topology from the routing table and interface table during initialization.

**Key Steps:**
1. **Extract Router ID** - Obtained from `IIpv4RoutingTable::getRouterId()` [src/inet/networklayer/ted/Ted.cc:51-52]()
2. **Enumerate Physical Interfaces** - Iterate through `IInterfaceTable` to find physical links [src/inet/networklayer/ted/Ted.cc:60-64]()
3. **Determine Link Bandwidth** - Read from channel's `getNominalDatarate()` [src/inet/networklayer/ted/Ted.cc:74-75]()
4. **Find Peer Nodes** - Traverse gate connections to find destination router [src/inet/networklayer/ted/Ted.cc:78-92]()
5. **Create TeLinkStateInfo** - Populate structure with local/remote IPs, bandwidth, metric [src/inet/networklayer/ted/Ted.cc:100-112]()

**TeLinkStateInfo Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `advrouter` | Ipv4Address | Router advertising this link state |
| `linkid` | Ipv4Address | Destination router ID |
| `local` | Ipv4Address | Local interface IP address |
| `remote` | Ipv4Address | Remote interface IP address |
| `MaxBandwidth` | double | Maximum link bandwidth |
| `UnResvBandwidth[8]` | double[] | Unreserved bandwidth per priority (0-7) |
| `metric` | double | Link metric for SPF calculation |
| `state` | bool | Link operational state |

**Sources:** [src/inet/networklayer/ted/Ted.cc:49-123]()

### TED Update and Notification

```mermaid
sequenceDiagram
    participant LSR as LinkStateRouting
    participant TED as Ted Module
    participant RSVP as RsvpTe
    participant RT as RoutingTable
    
    LSR->>TED: updateTimestamp(advrouter, timestamp)
    TED->>TED: Update timestamp in ted[]
    
    LSR->>TED: updateLinkState(TeLinkStateInfo)
    TED->>TED: Find or create entry in ted[]
    TED->>TED: Update bandwidth/metric/state
    TED->>TED: rebuildRoutingTable()
    TED->>RT: addRoute() / deleteRoute()
    TED->>TED: emit(tedChangedSignal)
    TED-->>LSR: Signal notification
    TED-->>RSVP: Signal notification
    
    RSVP->>TED: updateLinkReservation(linkIndex, bw)
    TED->>TED: Adjust UnResvBandwidth[]
    TED->>TED: emit(tedChangedSignal)
```

**Sources:** [src/inet/networklayer/ted/Ted.cc:125-245]()

## LinkStateRouting Protocol

The `LinkStateRouting` module implements link state flooding to distribute TED information across the network.

### LinkStateRouting Module Structure

```mermaid
graph TB
    subgraph "LinkStateRouting Module"
        LSR["LinkStateRouting<br/>Simple_Module"]
        ROUTERID["routerId: Ipv4Address"]
        PEERADDRS["peerIfAddrs: vector<Ipv4Address><br/>Configured Peer Interfaces"]
        ANNOUNCEMSG["announceMsg: cMessage<br/>Initial Announcement Timer"]
    end
    
    subgraph "Message Types"
        LSPKT["LinkStatePacket<br/>Contains TED entries"]
        PEERADDFIELD["peer: Ipv4Address"]
        TEDFIELD["linkStateInfo[]<br/>Array of TeLinkStateInfo"]
        SRCROUTER["sourceRouterId: Ipv4Address"]
    end
    
    subgraph "Operations"
        SENDTOPEERS["sendToPeers(ted, changed, srcRouter)<br/>Flood to all peers"]
        PROCESSUPDATE["processLinkStateUpdate(linkState)<br/>Update TED if newer"]
        RECEIVEMSG["receiveSignal(tedChangedSignal)<br/>React to TED changes"]
    end
    
    subgraph "Dependencies"
        TEDMOD["Ted Module<br/>tedModule parameter"]
        RT["IIpv4RoutingTable"]
        IFT["IInterfaceTable"]
    end
    
    LSR --> ROUTERID
    LSR --> PEERADDRS
    LSR --> ANNOUNCEMSG
    
    LSR -->|"sends"| LSPKT
    LSPKT --> PEERADDFIELD
    LSPKT --> TEDFIELD
    LSPKT --> SRCROUTER
    
    LSR -->|"implements"| SENDTOPEERS
    LSR -->|"implements"| PROCESSUPDATE
    LSR -->|"subscribes"| RECEIVEMSG
    
    TEDMOD -->|"provides topology"| LSR
    RT -->|"provides routerId"| LSR
    IFT -->|"provides peer IPs"| LSR
```

**Sources:** [src/inet/networklayer/ted/LinkStateRouting.cc:24-63]()

### Link State Flooding Process

The flooding algorithm ensures all routers receive TED updates while avoiding loops:

**Configuration:**
- Peers specified via `peers` parameter as interface names [src/inet/networklayer/ted/LinkStateRouting.cc:51-56]()
- Initial announcement scheduled at `simTime() + exponential(0.01)` [src/inet/networklayer/ted/LinkStateRouting.cc:59-60]()

**Flooding Logic:**
1. **Initial Announcement** - Send complete TED to all peers on startup [src/inet/networklayer/ted/LinkStateRouting.cc:68-70]()
2. **TED Change Notification** - Subscribe to `tedChangedSignal` from host module [src/inet/networklayer/ted/LinkStateRouting.cc:47-48]()
3. **Selective Flooding** - On TED change, flood only changed entries [src/inet/networklayer/ted/LinkStateRouting.cc:111-117]()
4. **Loop Prevention** - Skip forwarding back to source router [src/inet/networklayer/ted/LinkStateRouting.cc:94-96]()

```mermaid
sequenceDiagram
    participant P as Peer Router
    participant L as LinkStateRouting
    participant T as Ted Module
    participant O as Other Peers
    
    Note over L: Initialization
    L->>T: Subscribe to tedChangedSignal
    L->>L: Schedule announceMsg
    
    Note over L: Initial Announcement
    L->>T: Get complete ted[]
    L->>P: LinkStatePacket(all entries)
    L->>O: LinkStatePacket(all entries)
    
    Note over T: Link State Change
    T->>T: Update ted[] entry
    T->>T: emit(tedChangedSignal)
    T->>L: receiveSignal(tedChangedSignal)
    
    L->>T: Get changed entries
    L->>P: LinkStatePacket(changed only)
    L->>O: LinkStatePacket(changed only)
    
    Note over P: Receive Update
    P->>P: Check if newer timestamp
    P->>P: Update local TED
    P->>P: Forward to other peers
```

**Sources:** [src/inet/networklayer/ted/LinkStateRouting.cc:65-127]()

## RSVP-TE Path Establishment

The `RsvpTe` module implements RSVP-TE (Resource Reservation Protocol - Traffic Engineering) for establishing MPLS label-switched paths (LSPs) with bandwidth guarantees.

### RSVP-TE Module Architecture

```mermaid
graph TB
    subgraph "RsvpTe Module"
        RSVP["RsvpTe<br/>RoutingProtocolBase"]
        PSB["PSBList<br/>Path State Blocks"]
        RSB["RSBList<br/>Reservation State Blocks"]
        HELLO["HelloList<br/>Neighbor Adjacencies"]
    end
    
    subgraph "Path State Block PSB"
        PSBSTRUCT["PathStateBlock"]
        SESSION["Session_Object<br/>Tunnel ID, LSP ID"]
        SENDER["Sender_Template_Object<br/>Source Router"]
        ERO["Explicit_Route_Object<br/>Computed Path"]
        TIMER["timerMsg: cMessage<br/>Refresh Timer"]
        TIMEOUT["timeoutMsg: cMessage"]
    end
    
    subgraph "Reservation State Block RSB"
        RSBSTRUCT["ResvStateBlock"]
        FLOWSPEC["Flowspec_Object<br/>Bandwidth Request"]
        FILTERSPEC["Filter_Spec_Object"]
        RRO["Record_Route_Object<br/>Actual Path"]
        LABEL["label: int<br/>Assigned MPLS Label"]
    end
    
    subgraph "Path Computation"
        TED["Ted Module<br/>Topology Database"]
        CSPF["CSPF Algorithm<br/>Constrained SPF"]
        BANDWIDTH["Bandwidth Constraints"]
    end
    
    RSVP --> PSB
    RSVP --> RSB
    RSVP --> HELLO
    
    PSB --> PSBSTRUCT
    PSBSTRUCT --> SESSION
    PSBSTRUCT --> SENDER
    PSBSTRUCT --> ERO
    PSBSTRUCT --> TIMER
    PSBSTRUCT --> TIMEOUT
    
    RSB --> RSBSTRUCT
    RSBSTRUCT --> FLOWSPEC
    RSBSTRUCT --> FILTERSPEC
    RSBSTRUCT --> RRO
    RSBSTRUCT --> LABEL
    
    TED -->|"provides links"| CSPF
    BANDWIDTH -->|"constraints"| CSPF
    CSPF -->|"produces"| ERO
```

**Sources:** [src/inet/networklayer/rsvpte/RsvpTe.cc:36-66](), [src/inet/networklayer/rsvpte/RsvpTe.h]()

### LSP Setup Message Flow

```mermaid
sequenceDiagram
    participant S as Source Router
    participant I as Intermediate Router
    participant D as Destination Router
    participant T as Ted Module
    
    Note over S: Ingress LSR
    S->>T: Query TED for topology
    S->>S: CSPF(dest, bandwidth)
    S->>S: Create ERO
    S->>I: PATH(Session, Sender, ERO, Flowspec)
    
    Note over I: Transit LSR
    I->>I: Create/Update PSB
    I->>I: Schedule refresh timer
    I->>D: PATH(forward downstream)
    
    Note over D: Egress LSR
    D->>D: Create PSB
    D->>D: Allocate Label
    D->>I: RESV(Flowspec, Label)
    
    Note over I: Label Allocation
    I->>I: Create RSB
    I->>I: Allocate upstream Label
    I->>T: Update link reservation
    I->>S: RESV(forward upstream)
    
    Note over S: LSP Established
    S->>S: Create RSB
    S->>S: Install forwarding state
    S->>T: Update link reservation
    
    loop Refresh Period
        S->>I: PATH refresh
        D->>I: RESV refresh
    end
```

**Sources:** [src/inet/networklayer/rsvpte/RsvpTe.cc:180-650]()

### Refresh and Timeout Mechanisms

RSVP-TE maintains soft state with periodic refresh messages:

**Timing Constants:**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `PSB_REFRESH_INTERVAL` | 5.0 seconds | PATH message refresh |
| `RSB_REFRESH_INTERVAL` | 6.0 seconds | RESV message refresh |
| `PSB_TIMEOUT_INTERVAL` | 16.0 seconds | PATH state timeout |
| `RSB_TIMEOUT_INTERVAL` | 19.0 seconds | RESV state timeout |

**State Management:**
- Each PSB has `timerMsg` for refresh scheduling [src/inet/networklayer/rsvpte/RsvpTe.cc:48-49]()
- Each PSB/RSB has `timeoutMsg` for state expiration [src/inet/networklayer/rsvpte/RsvpTe.cc:50-55]()
- On timeout, state is removed and resources released [src/inet/networklayer/rsvpte/RsvpTe.cc:26-34]()

**Sources:** [src/inet/networklayer/rsvpte/RsvpTe.cc:26-34](), [src/inet/networklayer/rsvpte/RsvpTe.cc:44-60]()

## Implemented Routing Protocols

### Protocol Overview Table

| Protocol | Type | Standard | Module Path | Description |
|----------|------|----------|-------------|-------------|
| **OSPF** | Link-State | RFC 2328 | `inet.routing.ospfv2.Ospf` | Interior gateway protocol with area support |
| **OSPFv3** | Link-State | RFC 5340 | `inet.routing.ospfv3` | OSPF for IPv6 networks |
| **BGP** | Path-Vector | RFC 4271 | `inet.routing.bgpv4.Bgp` | Exterior gateway protocol for AS routing |
| **EIGRP** | Hybrid | Cisco | `inet.routing.eigrp` | Enhanced distance-vector with DUAL algorithm |
| **RIP** | Distance-Vector | RFC 2453 | `inet.routing.rip` | Simple distance-vector protocol |
| **AODV** | Reactive | RFC 3561 | `inet.routing.aodv.Aodv` | On-demand routing for ad-hoc networks |
| **DSDV** | Proactive | | `inet.routing.dsdv.Dsdv` | Destination-sequenced distance-vector |
| **GPSR** | Position-Based | | `inet.routing.gpsr.Gpsr` | Greedy perimeter stateless routing |

**Sources:** [src/inet/common/Protocol.h:52-145](), [tests/fingerprint/examples.csv](), [tests/fingerprint/tutorials.csv]()

### Protocol Identification

Routing protocols are identified using the `Protocol` class and mapped to IP protocol numbers via `ProtocolGroup`:

```mermaid
graph LR
    subgraph "Protocol Instances"
        OSPF["Protocol::ospf<br/>name: 'ospf'"]
        BGP["Protocol::bgp<br/>name: 'bgp'"]
        EIGRP["Protocol::eigrp<br/>name: 'eigrp'"]
        AODV["Protocol::aodv<br/>name: 'aodv'"]
        LSR["Protocol::linkStateRouting<br/>name: 'linkstaterouting'"]
        RSVP["Protocol::rsvpTe<br/>name: 'rsvpte'"]
    end
    
    subgraph "ProtocolGroup Mapping"
        IPGROUP["ipProtocols<br/>ProtocolGroup"]
        MAP89["IP_PROT_OSPF = 89"]
        MAP88["IP_PROT_EIGRP = 88"]
        MAP46["IP_PROT_RSVP = 46"]
        MAPLINK["IP_PROT_LINK_STATE_ROUTING"]
    end
    
    OSPF -->|"maps to"| MAP89
    EIGRP -->|"maps to"| MAP88
    RSVP -->|"maps to"| MAP46
    LSR -->|"maps to"| MAPLINK
    
    MAP89 --> IPGROUP
    MAP88 --> IPGROUP
    MAP46 --> IPGROUP
    MAPLINK --> IPGROUP
```

**Protocol Registration:**
- Static protocol instances defined in [src/inet/common/Protocol.cc:88-178]()
- IP protocol number mappings in [src/inet/common/ProtocolGroup.cc:114-143]()
- Protocol IDs enumerated in [src/inet/networklayer/common/IpProtocolId.msg:16-57]()

**Example Protocol Definitions:**
```cpp
const Protocol Protocol::ospf("ospf", "OSPF");
const Protocol Protocol::bgp("bgp", "BGP");
const Protocol Protocol::eigrp("eigrp", "EIGRP");
const Protocol Protocol::linkStateRouting("linkstaterouting", "LinkStateRouting");
const Protocol Protocol::rsvpTe("rsvpte", "RSVP-TE");
```

**Sources:** [src/inet/common/Protocol.cc:88-178](), [src/inet/common/ProtocolGroup.cc:114-143](), [src/inet/networklayer/common/IpProtocolId.msg]()

### OSPF Implementation Details

**Key OSPF Modules:**
- `Ospf` - Main OSPF process [examples/bgpv4/]()
- Area support with backbone (Area 0) and stub areas
- Link State Advertisement (LSA) generation and flooding
- Dijkstra SPF calculation for route computation
- DR/BDR election on multi-access networks

**Test Coverage:**
- BGP+OSPF integration scenarios [tests/fingerprint/examples.csv:26-32]()
- OSPF tutorial with 25 progressive steps [tests/fingerprint/tutorials.csv:57-91]()

**Sources:** [tests/fingerprint/examples.csv:26-32](), [tests/fingerprint/tutorials.csv:57-91]()

### BGP Implementation Details

**Key BGP Features:**
- Full BGP-4 implementation with path attributes
- eBGP and iBGP session support
- Route advertisement and withdrawal
- Policy-based routing with AS_PATH filtering
- Integration with IGPs (OSPF, EIGRP)

**Session Types:**
- **eBGP** - External BGP between different autonomous systems
- **iBGP** - Internal BGP within same AS

**Test Scenarios:**
- Multiple AS topologies [tests/fingerprint/examples.csv:26-32]()
- BGP tutorial with 11 configuration steps [tests/fingerprint/tutorials.csv:42-55]()

**Sources:** [tests/fingerprint/examples.csv:26-32](), [tests/fingerprint/tutorials.csv:42-55]()

### EIGRP Implementation Details

**EIGRP Components:**
- DUAL (Diffusing Update Algorithm) for loop-free routing
- Composite metric using bandwidth and delay
- Unequal cost load balancing
- Split horizon and route poisoning
- Passive interfaces configuration

**Test Scenarios:**
- Basic EIGRP operations [tests/fingerprint/eigrp.csv:2-7]()
- IPv6 EIGRP support [tests/fingerprint/eigrp.csv:17-25]()
- Stub area configurations [tests/fingerprint/eigrp.csv:11-13]()

**Sources:** [tests/fingerprint/eigrp.csv]()

### AODV Implementation Details

**AODV Characteristics:**
- On-demand route discovery via RREQ/RREP
- Route maintenance with RERR messages
- Sequence numbers prevent loops
- Local route repair capability
- Configurable timeouts and retries

**Message Types:**
- **RREQ** (Route Request) - Flooded to discover routes
- **RREP** (Route Reply) - Unicast back to source
- **RERR** (Route Error) - Notify of broken links
- **RREP-ACK** - Acknowledgment for RREP

**Test Scenarios:**
- Mobile node scenarios [tests/fingerprint/examples.csv:14-24]()
- Dynamic topology changes [tests/fingerprint/examples.csv:18-19]()
- Wireless ad-hoc networks [showcases/routing/manet]()

**Sources:** [tests/fingerprint/examples.csv:14-24](), [tests/fingerprint/showcases.csv:42-46]()

## Integration with Network Stack

### Routing Protocol Module Placement

```mermaid
graph TB
    subgraph "Network Node"
        APP["Application Layer"]
        
        subgraph "Transport Layer"
            TCP["TCP"]
            UDP["UDP"]
        end
        
        subgraph "Network Layer"
            IP["IPv4/IPv6"]
            RT["IIpv4RoutingTable"]
            
            subgraph "Routing Protocols"
                OSPF["Ospf Module"]
                BGP["Bgp Module"]
                EIGRP["Eigrp Module"]
                AODV["Aodv Module"]
            end
            
            subgraph "Traffic Engineering"
                TED["Ted Module"]
                LSR["LinkStateRouting Module"]
                RSVP["RsvpTe Module"]
            end
        end
        
        subgraph "Link Layer"
            MAC["MAC Protocol"]
        end
    end
    
    APP -->|"data packets"| TCP
    APP -->|"data packets"| UDP
    TCP --> IP
    UDP --> IP
    
    OSPF -->|"updates"| RT
    BGP -->|"updates"| RT
    EIGRP -->|"updates"| RT
    AODV -->|"updates"| RT
    
    OSPF -->|"protocol packets"| IP
    BGP -->|"protocol packets"| TCP
    EIGRP -->|"protocol packets"| IP
    AODV -->|"protocol packets"| IP
    
    TED -->|"updates"| RT
    LSR -->|"updates"| TED
    RSVP -->|"queries"| TED
    RSVP -->|"updates"| TED
    
    LSR -->|"protocol packets"| IP
    RSVP -->|"protocol packets"| IP
    
    IP -->|"forwarding"| MAC
    
    RT -.->|"lookup"| IP
```

**Sources:** [src/inet/networklayer/ted/Ted.cc](), [src/inet/networklayer/ted/LinkStateRouting.cc](), [src/inet/networklayer/rsvpte/RsvpTe.cc]()

### Common Routing Protocol Interfaces

All routing protocols interact with these core interfaces:

**IIpv4RoutingTable Interface:**
- `addRoute(Ipv4Route*)` - Add route entry
- `deleteRoute(Ipv4Route*)` - Remove route entry
- `getRouterId()` - Get router's identifier
- `getNumRoutes()` - Query routing table size
- `getRoute(int)` - Access route by index

**IInterfaceTable Interface:**
- `getNumInterfaces()` - Count network interfaces
- `getInterface(int)` - Get interface by index
- `findInterfaceByName(const char*)` - Lookup by name
- Interface state monitoring via signals

**L3AddressResolver Utility:**
- `findIpv4RoutingTableOf(cModule*)` - Find routing table in node
- `interfaceTableOf(cModule*)` - Find interface table in node
- `addressOf(cModule*)` - Resolve node's primary address
- Used extensively in TED initialization [src/inet/networklayer/ted/Ted.cc:90-95]()

**Sources:** [src/inet/networklayer/ted/Ted.cc:42-46](), [src/inet/networklayer/ted/LinkStateRouting.cc:42-56]()

## Configuration Examples

### TED and LinkStateRouting Configuration

**Basic Configuration:**
```ini
**.ted.typename = "Ted"
**.linkStateRouting.typename = "LinkStateRouting"
**.linkStateRouting.tedModule = "^.ted"
**.linkStateRouting.peers = "eth0 eth1"  # Interface names
```

**TED automatically:**
- Extracts topology from routing table and interfaces
- Monitors link bandwidth from channel parameters
- Maintains per-priority unreserved bandwidth (0-7)
- Emits `tedChangedSignal` on updates

**LinkStateRouting peers:**
- Specified as interface names via `peers` parameter
- Converts to IP addresses during initialization [src/inet/networklayer/ted/LinkStateRouting.cc:51-56]()
- Floods to all configured peers

**Sources:** [src/inet/networklayer/ted/Ted.cc:35-123](), [src/inet/networklayer/ted/LinkStateRouting.cc:36-63]()

### RSVP-TE Configuration

**RSVP-TE Module Setup:**
```ini
**.rsvpTe.typename = "RsvpTe"
**.rsvpTe.tedModule = "^.ted"
**.rsvpTe.helloInterval = 5s
**.rsvpTe.helloTimeout = 15s
```

**LSP Configuration (via XML):**
```xml
<sessions>
  <session>
    <endpoint>destRouter</endpoint>
    <tunnelId>1</tunnelId>
    <lspId>1</lspId>
    <bandwidth>1000000</bandwidth>  <!-- 1 Mbps -->
    <priority>7</priority>
  </session>
</sessions>
```

**Parameters:**
- `tedModule` - Reference to TED module for topology
- `helloInterval` - Neighbor keepalive period
- `helloTimeout` - Neighbor failure detection
- LSP sessions configured via XML file

**Sources:** [src/inet/networklayer/rsvpte/RsvpTe.cc:62-109]()

### Multi-Protocol Routing Configuration

**Combining BGP and OSPF:**
```ini
# OSPF for intra-AS routing
**.ospf.typename = "Ospf"
**.ospf.ospfConfig = xmldoc("ospf_config.xml")

# BGP for inter-AS routing  
**.bgp.typename = "Bgp"
**.bgp.bgpConfig = xmldoc("bgp_config.xml")

# Both protocols update the same routing table
**.routingTableModule = "^.ipv4.routingTable"
```

**Integration:**
- OSPF handles intra-AS shortest paths
- BGP handles inter-AS policy routing
- Both protocols add routes to shared routing table
- BGP can redistribute OSPF routes to other ASes

**Test Examples:**
- BGP+OSPF integration [tests/fingerprint/examples.csv:31-32]()
- BGP tutorial Steps 10-11 show redistribution [tests/fingerprint/tutorials.csv:54-55]()

**Sources:** [tests/fingerprint/examples.csv:31-32](), [tests/fingerprint/tutorials.csv:42-55]()

## Testing and Validation

### Fingerprint Test Coverage

The routing protocol implementations are extensively tested using fingerprint regression tests:

**Test Statistics:**

| Protocol | Test Cases | Configuration File |
|----------|------------|-------------------|
| AODV | 11 scenarios | examples.csv:14-24 |
| BGP | 7 examples + 14 tutorial steps | examples.csv:26-32, tutorials.csv:42-55 |
| OSPF | 89 tutorial steps | tutorials.csv:57-91 |
| EIGRP | 30 scenarios | eigrp.csv:2-30 |
| RIP | 10 tutorial steps | tutorials.csv:23-40 |

**Example Fingerprint Entry:**
```csv
/examples/aodv/, -f omnetpp.ini -c IPv4SlowMobility -r 0, 50s, 
  77fe-0daf/tplx;1d8d-30ff/~tNl;6467-0c74/~tND;ac08-940e/tyf, PASS
```

**Fingerprint Components:**
- `tplx` - Packet-level events
- `tNl` - Network layer events  
- `tND` - Node events
- `tyf` - Frame events

**Sources:** [tests/fingerprint/examples.csv](), [tests/fingerprint/tutorials.csv](), [tests/fingerprint/eigrp.csv]()

### Tutorial Progression

**OSPF Tutorial Structure:**
- Step 1-2: Basic single-area configuration
- Step 3-5: Multi-area networks with ABRs
- Step 6-9: Virtual links and NSSA areas
- Step 10-18: Advanced features (summarization, authentication)
- Step 19-25: Complex topologies and troubleshooting

**BGP Tutorial Structure:**
- Step 1-3: Basic eBGP peering
- Step 4-5: Route filtering and communities
- Step 6-8: iBGP mesh and route reflectors
- Step 9-11: BGP+OSPF integration and redistribution

**RIP Tutorial Structure:**
- Step 1-3: Basic RIP configuration
- Step 4-7: Split horizon, triggered updates, route poisoning
- Step 8-10: Classless addressing and VLSM support

**Sources:** [tests/fingerprint/tutorials.csv](), [tutorials/index.rst]()

---

