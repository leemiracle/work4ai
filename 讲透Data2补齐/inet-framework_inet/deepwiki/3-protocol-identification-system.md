<!-- source: DeepWiki mcp.deepwiki.com · repo inet-framework/inet · page 3 Protocol Identification System · fetched 2026-11-22 -->

# Protocol Identification System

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

</details>



## Purpose and Scope

The Protocol Identification System provides a centralized mechanism for identifying, registering, and mapping network protocols throughout the INET Framework. It consists of three main components:

- **`Protocol` class** — unified protocol identity objects with a global ID/name registry (see page [3.1]())
- **`ProtocolGroup`** — context-specific mappings from protocol numbers (EtherType, IP protocol ID, port) to `Protocol` instances (see page [3.2]())
- **Socket abstractions and message tags** — `SocketBase` for socket lifecycle management, socket command/indication messages, and the `TagBase` system for attaching protocol metadata to packets (see page [3.3]())

This page provides an overview of these systems and how they integrate. For detailed information about packet structure, see page [5](). For details on how protocols are processed within the network stack, see page [2]().

---

## System Architecture

The Protocol Identification System operates at three distinct levels: protocol identity, protocol numbering, and message abstraction.

**Diagram: Protocol Identification System Architecture**

```mermaid
graph TB
    subgraph "ProtocolRegistry[Protocol Registry — Protocol.h/cc]"
        ProtocolClass["Protocol\n(id, name, descriptiveName, Layer)"]
        idMap["getIdToProtocol()\nmap<int, Protocol*>"]
        nameMap["getNameToProtocol()\nmap<string, Protocol*>"]
        StaticProtocols["Static Protocol Instances:\nProtocol::ipv4\nProtocol::tcp\nProtocol::udp\n..."]
    end

    subgraph "NumberMapping[Number Mapping — ProtocolGroup.h/cc]"
        ProtocolGroup["ProtocolGroup\n(name, protocolNumberToProtocol)"]
        EthertypeGroup["getEthertypeProtocolGroup()\nETHERTYPE_IPv4=0x0800\nETHERTYPE_ARP=0x0806"]
        IpGroup["getIpProtocolGroup()\nIP_PROT_TCP=6\nIP_PROT_UDP=17"]
        TcpUdpGroups["getTcpProtocolGroup()\ngetUdpProtocolGroup()\nport→Protocol"]
    end

    subgraph "MessageAbstraction[Message Abstraction — SocketBase/TagBase]"
        SocketBase["SocketBase\n(socketId, isOpen, outputGate)"]
        SocketCommands["SocketCommandCode:\nSOCKET_C_BIND\nSOCKET_C_OPEN\nSOCKET_C_CLOSE"]
        TagBase["TagBase\n(shared metadata on packets)"]
        SocketReqTag["SocketReq/SocketInd\n(socketId)"]
    end

    ProtocolClass --> idMap
    ProtocolClass --> nameMap
    ProtocolClass --> StaticProtocols
    
    ProtocolGroup --> EthertypeGroup
    ProtocolGroup --> IpGroup
    ProtocolGroup --> TcpUdpGroups
    
    SocketBase --> SocketCommands
    TagBase --> SocketReqTag
    
    EthertypeGroup -.->|"maps to"| StaticProtocols
    IpGroup -.->|"maps to"| StaticProtocols
    
    SocketBase -.->|"uses for identification"| ProtocolClass
```

Sources: [src/inet/common/Protocol.h:15-147](), [src/inet/common/Protocol.cc:12-178](), [src/inet/common/ProtocolGroup.h:15-55](), [src/inet/common/ProtocolGroup.cc:16-249](), [src/inet/common/socket/SocketBase.h:9-91](), [src/inet/common/TagBase.h:8-40]()

---

## Protocol Class and Registry

The `Protocol` class provides a centralized registry for all protocols in INET. Each protocol has a unique numeric ID, a string name, and an optional layer designation.

### Protocol Structure

**Diagram: Protocol Class Design**

```mermaid
classDiagram
    class Protocol {
        -int id
        -string name
        -string descriptiveName
        -Layer layer
        +Protocol(name, descriptiveName, layer)
        +getId() int
        +getName() const char*
        +getDescriptiveName() const char*
        +getLayer() Layer
        +str() string
        +findProtocol(id) Protocol*
        +getProtocol(id) Protocol*
        +findProtocol(name) Protocol*
        +getProtocol(name) Protocol*
    }
    
    class StaticRegistry {
        +idToProtocol map~int,Protocol*~
        +nameToProtocol map~string,Protocol*~
    }
    
    class Layer {
        <<enumeration>>
        PhysicalLayer
        LinkLayer
        NetworkLayer
        TransportLayer
        UnspecifiedLayer
    }
    
    Protocol --> StaticRegistry
    Protocol --> Layer
```

**Sources:** [src/inet/common/Protocol.h:15-42](), [src/inet/common/Protocol.cc:12-35]()

### Static Protocol Registry

The protocol registry uses two static maps for bidirectional lookup:
- `idToProtocol`: maps protocol ID to `Protocol` instance
- `nameToProtocol`: maps protocol name string to `Protocol` instance

Each `Protocol` instance automatically registers itself upon construction:

[src/inet/common/Protocol.cc:24-34]()

The registry uses `getNextId()` to generate unique IDs, with special handling for both static initialization and runtime protocol creation:

[src/inet/common/Protocol.cc:73-86]()

### Predefined Protocol Instances

INET defines static `Protocol` instances for standard and INET-specific protocols:

| Category | Examples | Definition Location |
|----------|----------|---------------------|
| Standard Protocols | `Protocol::ipv4`, `Protocol::tcp`, `Protocol::udp`, `Protocol::http` | [src/inet/common/Protocol.cc:89-159]() |
| IEEE 802.11 | `Protocol::ieee80211Mac`, `Protocol::ieee80211Mgmt`, `Protocol::ieee80211*Phy` | [src/inet/common/Protocol.cc:108-117]() |
| IEEE 802 Standards | `Protocol::ieee8022llc`, `Protocol::ieee8022snap`, `Protocol::ieee802epd` | [src/inet/common/Protocol.cc:123-125]() |
| INET-Specific | `Protocol::flooding`, `Protocol::wiseRoute`, `Protocol::nextHopForwarding` | [src/inet/common/Protocol.cc:166-174]() |

**Sources:** [src/inet/common/Protocol.cc:88-178](), [src/inet/common/Protocol.h:50-140]()

### Protocol Lookup Methods

The `Protocol` class provides four static lookup methods:

| Method | Behavior | Use Case |
|--------|----------|----------|
| `findProtocol(int id)` | Returns `nullptr` if not found | Safe lookup when protocol may not exist |
| `getProtocol(int id)` | Throws `cRuntimeError` if not found | Guaranteed protocol existence |
| `findProtocol(const char* name)` | Returns `nullptr` if not found | Safe string-based lookup |
| `getProtocol(const char* name)` | Throws `cRuntimeError` if not found | Guaranteed string-based lookup |

[src/inet/common/Protocol.cc:43-71]()

**Sources:** [src/inet/common/Protocol.cc:43-71](), [src/inet/common/Protocol.h:44-48]()

---

## Protocol Groups and Number Mappings

`ProtocolGroup` instances provide bidirectional mappings between protocol numbers (EtherType, IP Protocol ID, etc.) and `Protocol` instances. This enables context-specific protocol identification.

### ProtocolGroup Design

**Diagram: ProtocolGroup Mapping Structure**

```mermaid
graph LR
    subgraph "ProtocolGroup Internal Maps"
        NumberToProtocol["protocolNumberToProtocol<br/>map&lt;int, Protocol*&gt;"]
        ProtocolToNumber["protocolToProtocolNumber<br/>map&lt;Protocol*, int&gt;"]
        ProtocolsList["protocols<br/>vector&lt;Protocol*&gt;"]
    end
    
    subgraph "Lookup Operations"
        FindProtocol["findProtocol(number)<br/>→ Protocol*"]
        GetProtocol["getProtocol(number)<br/>→ Protocol* or throw"]
        FindNumber["findProtocolNumber(Protocol*)<br/>→ int"]
        GetNumber["getProtocolNumber(Protocol*)<br/>→ int or throw"]
    end
    
    NumberToProtocol --> FindProtocol
    NumberToProtocol --> GetProtocol
    ProtocolToNumber --> FindNumber
    ProtocolToNumber --> GetNumber
    
    ProtocolsList -.->|"ordered access"| NumberToProtocol
```

**Sources:** [src/inet/common/ProtocolGroup.h:15-36](), [src/inet/common/ProtocolGroup.cc:16-61]()

### Standard Protocol Groups

INET defines protocol groups for each protocol numbering context:

**Diagram: Protocol Group Instances and Their Mappings**

```mermaid
graph TB
    subgraph "EtherType Protocol Group"
        EthIPv4["0x0800 → Protocol::ipv4"]
        EthARP["0x0806 → Protocol::arp"]
        Eth8021Q["0x8100 → Protocol::ieee8021qCTag"]
        EthIPv6["0x86DD → Protocol::ipv6"]
        EthLLDP["0x88CC → Protocol::lldp"]
    end
    
    subgraph "IP Protocol Group"
        IpICMP["1 → Protocol::icmpv4"]
        IpIGMP["2 → Protocol::igmp"]
        IpTCP["6 → Protocol::tcp"]
        IpUDP["17 → Protocol::udp"]
        IpOSPF["89 → Protocol::ospf"]
    end
    
    subgraph "IEEE 802.2 LLC Group"
        LlcSTP["0x4242 → Protocol::stp"]
        LlcSNAP["0xAAAA → Protocol::ieee8022snap"]
        LlcISIS["0xFE00 → Protocol::isis"]
    end
    
    subgraph "IEEE 802.11 LLC Group"
        Llc80211LPD["0 → Protocol::ieee8022llc"]
        Llc80211EPD["1 → Protocol::ieee802epd"]
    end
```

The complete mappings are defined in [src/inet/common/ProtocolGroup.cc:74-193]().

### ProtocolGroup Factory Methods

Each protocol group is accessed via a static factory method that uses shared data management:

| Factory Method | Protocol Numbering Context | Example Mapping |
|----------------|----------------------------|-----------------|
| `getEthertypeProtocolGroup()` | IEEE 802.3 EtherType field | `0x0800` → `Protocol::ipv4` |
| `getIpProtocolGroup()` | IPv4/IPv6 Protocol field | `6` → `Protocol::tcp` |
| `getPppProtocolGroup()` | PPP Protocol field | `0x0021` → `Protocol::ipv4` |
| `getIeee8022ProtocolGroup()` | IEEE 802.2 DSAP/SSAP | `0xAAAA` → `Protocol::ieee8022snap` |
| `getTcpProtocolGroup()` | TCP port numbers | `80` → `Protocol::http` |
| `getUdpProtocolGroup()` | UDP port numbers | `554` → `Protocol::rtsp` |
| `getIeee80211LlcProtocolGroup()` | IEEE 802.11 LLC type | `0` → LPD, `1` → EPD |

[src/inet/common/ProtocolGroup.cc:195-247]()

**Sources:** [src/inet/common/ProtocolGroup.cc:74-247](), [src/inet/common/ProtocolGroup.h:40-51]()

### Dynamic Protocol Registration

Protocol groups support runtime modification through `addProtocol()` and `removeProtocol()`:

[src/inet/common/ProtocolGroup.cc:56-69]()

**Sources:** [src/inet/common/ProtocolGroup.cc:56-69](), [src/inet/common/ProtocolGroup.h:35-36]()

---

## Socket Abstractions and Message Tags

The socket and tag systems provide abstractions for message passing and metadata attachment in INET.

### SocketBase Class

`SocketBase` is the base class for all socket implementations in INET. It provides common socket lifecycle management and message routing functionality.

**Diagram: SocketBase Architecture**

```mermaid
classDiagram
    class SocketBase {
        -cGate* outputGate
        -int socketId
        -bool isOpen_
        -void* userData
        +setOutputGate(gate)
        +getSocketId() int
        +send(Packet*)
        +isOpen() bool
        +close()
        +destroy()
        +belongsToSocket(msg) bool
    }
    
    class ISocket {
        <<interface>>
        +getSocketId() int
        +send(Packet*)
        +isOpen() bool
        +close()
        +destroy()
        +belongsToSocket(msg) bool
    }
    
    class SocketReq {
        +int socketId
    }
    
    class SocketInd {
        +int socketId
    }
    
    class SocketCommandCode {
        <<enumeration>>
        SOCKET_C_DATA
        SOCKET_C_BIND
        SOCKET_C_OPEN
        SOCKET_C_CLOSE
        SOCKET_C_DESTROY
    }
    
    SocketBase ..|> ISocket
    SocketBase --> SocketReq : "attaches"
    SocketBase --> SocketCommandCode : "uses"
    SocketInd --> SocketBase : "identifies socket"
```

The `SocketBase` constructor automatically assigns a unique `socketId` using OMNeT++'s simulation-wide unique number generator:

[src/inet/common/socket/SocketBase.cc:16-22]()

Each message sent through a socket is tagged with a `SocketReq` containing the `socketId`:

[src/inet/common/socket/SocketBase.cc:24-34]()

**Sources:** [src/inet/common/socket/SocketBase.h:9-91](), [src/inet/common/socket/SocketBase.cc:16-78]()

### Socket Commands and Indications

Socket communication uses standardized command codes defined in `SocketCommand.msg`:

| Command Code | Purpose | Control Info Class |
|--------------|---------|-------------------|
| `SOCKET_C_DATA` | Send data packet | None |
| `SOCKET_C_BIND` | Bind socket to address/port | `SocketBindCommand` |
| `SOCKET_C_OPEN` | Open socket connection | Protocol-specific |
| `SOCKET_C_CLOSE` | Close socket | `SocketCloseCommand` |
| `SOCKET_C_DESTROY` | Destroy socket (crash handling) | `SocketDestroyCommand` |

Socket indications use:

| Indication Code | Purpose | Control Info Class |
|----------------|---------|-------------------|
| `SOCKET_I_DATA` | Data received | Protocol-specific |
| `SOCKET_I_CLOSED` | Socket closed notification | `SocketClosedIndication` |

**Sources:** [src/inet/common/socket/SocketCommand.msg:12-46]()

### TagBase System

The `TagBase` class is the root of INET's tag hierarchy for attaching metadata to packets. Tags use shared pointer semantics for efficient copying.

**Diagram: TagBase Class Hierarchy**

```mermaid
classDiagram
    class TagBase {
        +dupShared() Ptr~TagBase~
        +changeRegion(offsetDelta, lengthDelta) Ptr~TagBase~
        +parsimPack(buffer)
        +parsimUnpack(buffer)
        +printToStream(stream, level, evFlags) ostream&
        +printFieldsToStream(stream, level, evFlags) ostream&
        +str() string
    }
    
    class SharedBase~T~ {
        <<template>>
        +shared_from_this() Ptr~T~
    }
    
    class IPrintableObject {
        <<interface>>
        +printToStream(stream, level, evFlags) ostream&
    }
    
    class cObject {
        <<OMNeT++>>
    }
    
    TagBase --|> cObject
    TagBase --|> SharedBase~TagBase~
    TagBase ..|> IPrintableObject
```

The `TagBase` class provides:
- **Shared pointer support** via `SharedBase<TagBase>` for efficient copying
- **Region-based tags** via `changeRegion()` for chunk-specific metadata
- **Serialization** via `parsimPack()`/`parsimUnpack()` for parallel simulation
- **Pretty printing** via `printToStream()` and `str()` for debugging

The `printFieldsToStream()` method automatically prints all non-cObject fields from the message descriptor:

[src/inet/common/TagBase.cc:22-31]()

**Sources:** [src/inet/common/TagBase.h:8-40](), [src/inet/common/TagBase.cc:10-42](), [src/inet/common/TagBase.msg:9-23]()

### Tag Usage Pattern

Tags are attached to packets using the `ITaggedObject` interface:

```
// Attaching a tag
packet->addTag<SocketReq>()->setSocketId(socketId);

// Finding a tag (returns nullptr if not present)
auto socketInd = packet->findTag<SocketInd>();

// Getting a tag (throws if not present)  
auto socketReq = packet->getTag<SocketReq>();
```

Common tag types in INET include:
- `SocketReq`/`SocketInd` — socket identification
- `PacketProtocolTag` — protocol identification
- `DispatchProtocolReq`/`DispatchProtocolInd` — protocol dispatch routing
- `MacAddressReq`/`MacAddressInd` — MAC address information
- `L3AddressReq`/`L3AddressInd` — network address information

**Sources:** [src/inet/common/socket/SocketBase.cc:24-34](), [src/inet/common/TagBase.h:19-34]()

---

## Integration Examples

### Example: WiseRoute Protocol Usage

The `WiseRoute` protocol demonstrates how protocol modules use the `Protocol` class:

[src/inet/networklayer/wiseroute/WiseRoute.h:70]()

This allows WiseRoute to be identified throughout the network stack using `Protocol::wiseRoute`, which is registered as:

[src/inet/common/Protocol.cc:174]()

**Sources:** [src/inet/networklayer/wiseroute/WiseRoute.h:70](), [src/inet/common/Protocol.cc:174]()

### Example: LlcProtocolTag Usage

The `LlcProtocolTag` demonstrates ProtocolGroup integration:

[src/inet/linklayer/ieee80211/llc/LlcProtocolTag.msg:27-30]()

This tag uses `ProtocolGroup::getIeee80211LlcProtocolGroup()` to map between EPD/LPD enumeration values and `Protocol` instances.

**Sources:** [src/inet/linklayer/ieee80211/llc/LlcProtocolTag.msg:12-30]()

---

