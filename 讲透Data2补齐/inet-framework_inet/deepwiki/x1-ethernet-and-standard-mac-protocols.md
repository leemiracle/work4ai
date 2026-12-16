<!-- source: DeepWiki mcp.deepwiki.com · repo inet-framework/inet · extra page Ethernet and Standard MAC Protocols · fetched 2026-11-22 -->

# Ethernet and Standard MAC Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/inet/linklayer/acking/AckingMac.cc](src/inet/linklayer/acking/AckingMac.cc)
- [src/inet/linklayer/acking/AckingMac.h](src/inet/linklayer/acking/AckingMac.h)
- [src/inet/linklayer/base/MacProtocolBase.cc](src/inet/linklayer/base/MacProtocolBase.cc)
- [src/inet/linklayer/base/MacProtocolBase.h](src/inet/linklayer/base/MacProtocolBase.h)
- [src/inet/linklayer/bmac/BMac.cc](src/inet/linklayer/bmac/BMac.cc)
- [src/inet/linklayer/bmac/BMac.h](src/inet/linklayer/bmac/BMac.h)
- [src/inet/linklayer/bmac/BMac.ned](src/inet/linklayer/bmac/BMac.ned)
- [src/inet/linklayer/csmaca/CsmaCaMac.cc](src/inet/linklayer/csmaca/CsmaCaMac.cc)
- [src/inet/linklayer/csmaca/CsmaCaMac.h](src/inet/linklayer/csmaca/CsmaCaMac.h)
- [src/inet/linklayer/csmaca/CsmaCaMac.ned](src/inet/linklayer/csmaca/CsmaCaMac.ned)
- [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.cc](src/inet/linklayer/ieee80211/mac/Ieee80211Mac.cc)
- [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.h](src/inet/linklayer/ieee80211/mac/Ieee80211Mac.h)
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
- [src/inet/linklayer/xmac/XMac.cc](src/inet/linklayer/xmac/XMac.cc)
- [src/inet/linklayer/xmac/XMac.h](src/inet/linklayer/xmac/XMac.h)
- [src/inet/linklayer/xmac/XMac.ned](src/inet/linklayer/xmac/XMac.ned)
- [src/inet/linklayer/xmac/XMacHeader.msg](src/inet/linklayer/xmac/XMacHeader.msg)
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



This page documents wired MAC (Media Access Control) layer implementations in INET, focusing on Ethernet variants and point-to-point protocols. It covers the base MAC protocol infrastructure (`MacProtocolBase`), Ethernet MAC implementations (full duplex, CSMA/CD half duplex), 10BASE-T1S, PPP, and other standard wired MAC protocols. These protocols provide link-layer framing, addressing, and medium access control for wired and point-to-point networks.

For IEEE 802.11 wireless MAC, see page 2.1.1. For Media Redundancy Protocol (MRP), see page 2.1.4. For low-power wireless MAC protocols (X-MAC, B-MAC, L-MAC, IEEE 802.15.4), see page 2.1.3.

---

## MAC Protocol Base Architecture

All MAC protocol implementations in INET inherit from `MacProtocolBase`, which provides common infrastructure for packet handling, interface registration, and lifecycle management.

**Wired MAC Protocol Class Hierarchy**

```mermaid
graph TB
    LayeredProtocolBase["LayeredProtocolBase"]
    MacProtocolBase["MacProtocolBase"]
    
    EtherMacFullDuplex["EtherMacFullDuplex<br/>(Full Duplex Switched)"]
    EtherMac["EtherMac<br/>(CSMA/CD Half Duplex)"]
    Ppp["Ppp<br/>(Point-to-Point)"]
    Loopback["Loopback<br/>(Local Interface)"]
    ShortcutMac["ShortcutMac<br/>(Testing)"]
    Tun["Tun<br/>(Tunneling)"]
    AckingMac["AckingMac<br/>(Simple Generic)"]
    
    LayeredProtocolBase --> MacProtocolBase
    MacProtocolBase --> EtherMacFullDuplex
    MacProtocolBase --> EtherMac
    MacProtocolBase --> Ppp
    MacProtocolBase --> Loopback
    MacProtocolBase --> ShortcutMac
    MacProtocolBase --> Tun
    MacProtocolBase --> AckingMac
```

**Core MacProtocolBase Responsibilities**

| Functionality | Implementation |
|--------------|----------------|
| Interface Registration | [MacProtocolBase.cc:54-59]() - `registerInterface()` |
| Packet Queue Access | [MacProtocolBase.cc:168-171]() - `getQueue()` |
| Upper Layer Messaging | [MacProtocolBase.cc:61-66]() - `sendUp()` |
| Lower Layer Messaging | [MacProtocolBase.cc:68-73]() - `sendDown()` |
| Lifecycle Management | [MacProtocolBase.cc:101-149]() - Start/Stop/Crash operations |

The base class defines standard gate IDs for interfacing with upper and lower layers:

- `upperLayerInGateId` / `upperLayerOutGateId`: Interface to network layer
- `lowerLayerInGateId` / `lowerLayerOutGateId`: Interface to physical layer

Sources: [src/inet/linklayer/base/MacProtocolBase.cc](), [src/inet/linklayer/base/MacProtocolBase.h]()

---

## Ethernet MAC Protocols

INET provides multiple Ethernet MAC implementations supporting different operational modes and standards. The primary implementations are `EtherMacFullDuplex` for switched full-duplex operation and `EtherMac` (also known as `EthernetCsmaMac`) for CSMA/CD half-duplex operation.

### Ethernet MAC Overview

**Ethernet MAC Variants**

| Implementation | Mode | Collision Detection | Use Case | Test References |
|----------------|------|---------------------|----------|-----------------|
| `EtherMacFullDuplex` | Full Duplex | Not needed | Switched networks | [examples.csv:86](), [examples.csv:93-94]() |
| `EtherMac` / `EthernetCsmaMac` | Half Duplex | CSMA/CD | Shared medium (hubs, bus) | [examples.csv:84](), [examples.csv:87-92]() |
| `EtherMacBase` | Base class | N/A | Common functionality | - |

**Ethernet Frame Structure**

```mermaid
graph LR
    Preamble["Preamble<br/>7 bytes"]
    SFD["SFD<br/>1 byte"]
    DstAddr["Dest MAC<br/>6 bytes"]
    SrcAddr["Src MAC<br/>6 bytes"]
    TypeLen["Type/Len<br/>2 bytes"]
    Payload["Payload<br/>46-1500 bytes"]
    FCS["FCS<br/>4 bytes"]
    
    Preamble --> SFD
    SFD --> DstAddr
    DstAddr --> SrcAddr
    SrcAddr --> TypeLen
    TypeLen --> Payload
    Payload --> FCS
```

Sources: [tests/fingerprint/examples.csv:84-96](), [tests/fingerprint/ethernet.csv]()

### EtherMacFullDuplex (Full Duplex Switched Ethernet)

`EtherMacFullDuplex` implements full-duplex Ethernet for switched networks where simultaneous transmission and reception is possible without collisions.

**Full Duplex Operation**

```mermaid
graph TB
    UpperLayer["Upper Layer"]
    TxQueue["txQueue<br/>(IPacketQueue)"]
    MacModule["EtherMacFullDuplex"]
    PhysTx["phys$o<br/>(TX channel)"]
    PhysRx["phys$i<br/>(RX channel)"]
    
    UpperLayer -->|"packets"| TxQueue
    TxQueue -->|"pull"| MacModule
    MacModule -->|"transmit"| PhysTx
    PhysRx -->|"receive"| MacModule
    MacModule -->|"send up"| UpperLayer
```

**Key Characteristics**

- **No Collision Detection**: CSMA/CD disabled in full duplex mode
- **Simultaneous TX/RX**: Can transmit and receive at the same time
- **Flow Control**: Supports IEEE 802.3x PAUSE frames for flow control
- **Typical Use**: Switch-to-switch, switch-to-host connections

**Frame Processing States**

```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> TRANSMITTING: frame_available
    TRANSMITTING --> IDLE: tx_complete
    
    [*] --> RECEIVING: frame_arrives
    RECEIVING --> PROCESSING: rx_complete
    PROCESSING --> [*]: send_to_upper_layer
```

Sources: [tests/fingerprint/examples.csv:86](), [tests/fingerprint/examples.csv:93-94]()

### EtherMac / EthernetCsmaMac (CSMA/CD Half Duplex)

`EtherMac` (also called `EthernetCsmaMac`) implements classic Ethernet with CSMA/CD (Carrier Sense Multiple Access with Collision Detection) for shared medium networks.

**CSMA/CD Operation**

```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> WAIT_IFG: frame_to_send
    WAIT_IFG --> BACKOFF: medium_busy
    WAIT_IFG --> TRANSMITTING: IFG_elapsed<br/>medium_free
    
    BACKOFF --> TRANSMITTING: backoff_complete<br/>medium_free
    BACKOFF --> BACKOFF: medium_busy<br/>(pause timer)
    
    TRANSMITTING --> JAM: collision_detected
    TRANSMITTING --> IDLE: tx_complete<br/>no_collision
    
    JAM --> BACKOFF: jam_complete<br/>attempts_remaining
    JAM --> IDLE: jam_complete<br/>max_attempts
```

**CSMA/CD Algorithm Details**

| Phase | Description | Parameters |
|-------|-------------|------------|
| Carrier Sense | Monitor medium before transmission | Continuous monitoring |
| Inter-Frame Gap (IFG) | Wait before transmission | 9.6 μs (96 bit times at 10 Mbps) |
| Collision Detection | Detect simultaneous transmissions | During first 64 byte slot time |
| Jam Signal | Notify all stations of collision | 32-48 bits |
| Binary Exponential Backoff | Random delay before retry | `random(0, 2^min(n,10)-1) × slot_time` |
| Maximum Attempts | Give up after retries | Typically 16 attempts |

**Backoff Calculation**

```mermaid
graph TD
    Collision["Collision Detected<br/>(attempt n)"]
    CalcK["k = min(n, 10)"]
    CalcRange["range = 2^k - 1"]
    Random["backoff = random(0, range)<br/>× slot_time"]
    Wait["Wait backoff period"]
    Retry["Retry transmission"]
    
    Collision --> CalcK
    CalcK --> CalcRange
    CalcRange --> Random
    Random --> Wait
    Wait --> Retry
```

**Use Cases**

- **Hub Networks**: Multiple hosts connected via Ethernet hub
- **Bus Topology**: Coaxial cable bus (10BASE2, 10BASE5)
- **Legacy Compatibility**: Networks requiring half-duplex operation

Sources: [tests/fingerprint/examples.csv:84](), [tests/fingerprint/examples.csv:87-92](), [tests/fingerprint/ethernet.csv:1-10]()

### 10BASE-T1S (Single Pair Ethernet)

10BASE-T1S is a single-pair Ethernet standard for automotive and industrial applications, supporting both CSMA/CD and PLCA (Physical Layer Collision Avoidance) modes.

**10BASE-T1S Operational Modes**

| Mode | Description | Channel Access |
|------|-------------|----------------|
| CSMA/CD | Traditional collision detection | Contention-based, similar to classic Ethernet |
| PLCA | Physical Layer Collision Avoidance | Round-robin, collision-free |

**PLCA (Physical Layer Collision Avoidance) Overview**

PLCA provides deterministic, collision-free medium access through a round-robin mechanism:

```mermaid
graph TD
    Coordinator["PLCA Coordinator<br/>(typically master node)"]
    Node0["Node 0<br/>(ID=0)"]
    Node1["Node 1<br/>(ID=1)"]
    Node2["Node 2<br/>(ID=2)"]
    NodeN["Node N<br/>(ID=N)"]
    
    Coordinator -->|"TO0 (transmit opp. 0)"| Node0
    Node0 -->|"transmit or pass"| Node1
    Node1 -->|"TO1"| Node1
    Node1 -->|"transmit or pass"| Node2
    Node2 -->|"TO2"| Node2
    Node2 -->|"transmit or pass"| NodeN
    NodeN -->|"cycle complete"| Coordinator
```

**PLCA vs CSMA/CD Comparison**

| Aspect | PLCA | CSMA/CD |
|--------|------|---------|
| Latency | Bounded, deterministic | Variable, depends on collisions |
| Collisions | None (collision-free) | Possible, detected and handled |
| Efficiency | High for many nodes | Decreases with node count |
| Use Case | Real-time, automotive | General purpose |

Sources: Test references in [tests/fingerprint/examples.csv]() with 10BASE-T1S tags

---

## Point-to-Point Protocol (PPP)

PPP provides a simple point-to-point link layer protocol, typically used over serial connections or tunnels. It supports both acknowledged and unacknowledged operation.

**PPP Architecture**

```mermaid
graph LR
    UpperLayer["Upper Layer<br/>(Network)"]
    PppModule["Ppp Module"]
    TxQueue["txQueue<br/>(IPacketQueue)"]
    PhysGate["phys$o"]
    DatarateChannel["datarateChannel<br/>(cChannel)"]
    
    UpperLayer -->|"Packet"| PppModule
    PppModule -->|"pull"| TxQueue
    PppModule -->|"encapsulate"| PppFrame["PppFrame"]
    PppFrame -->|"send"| PhysGate
    PhysGate --> DatarateChannel
    
    EndTxEvent["endTransmissionEvent<br/>(self-message)"]
    EndTxEvent -.->|"schedules"| PppModule
```

**PPP Packet Encapsulation**

The protocol encapsulates upper layer packets with a PPP header containing protocol identification:

```mermaid
graph LR
    Packet["Original Packet"]
    PppHeader["PppHeader<br/>protocol: Protocol"]
    PppTrailer["PppTrailer"]
    
    Packet --> Encapsulated["Encapsulated Packet"]
    PppHeader --> Encapsulated
    PppTrailer --> Encapsulated
```

**Key Implementation Details**

| Feature | Implementation |
|---------|----------------|
| Encapsulation | [Ppp.cc:232-254]() - Adds `PppHeader` and `PppTrailer` |
| Decapsulation | [Ppp.cc:256-268]() - Extracts protocol, sets tags |
| Transmission | [Ppp.cc:172-200]() - Uses channel transmission finish time |
| Dynamic Reconnection | [Ppp.cc:125-170]() - Handles channel connect/disconnect |
| Raw Byte Mode | [Ppp.cc:186-190]() - Optional raw byte transmission |

PPP monitors the transmission channel for dynamic changes (connect/disconnect) via signals:

- `PRE_MODEL_CHANGE` / `POST_MODEL_CHANGE`: React to topology changes
- Updates `networkInterface->setCarrier()` based on connection state

Sources: [src/inet/linklayer/ppp/Ppp.cc](), [src/inet/linklayer/ppp/Ppp.h]()

---

## Simple MAC Protocols

### AckingMac

`AckingMac` provides a minimal MAC with optional acknowledgments. Designed for testing and simple scenarios.

**Features**

- Configurable acknowledgments (`useAck` parameter)
- Full-duplex or half-duplex operation (`fullDuplex` parameter)
- Promiscuous mode support
- Automatic ACK generation for received frames

**Frame Processing**

```mermaid
graph TD
    RxFrame["Receive Frame"]
    CheckDest{"Destination<br/>matches?"}
    CheckAck{"useAck?"}
    SendAck["Send ACK"]
    DecapUp["Decapsulate,<br/>send to upper layer"]
    Drop["Drop frame"]
    
    RxFrame --> CheckDest
    CheckDest -->|"Yes or promiscuous"| CheckAck
    CheckDest -->|"No"| Drop
    CheckAck -->|"Yes"| SendAck
    CheckAck -->|"No"| DecapUp
    SendAck --> DecapUp
```

Implementation at [AckingMac.cc:172-220]()

Sources: [src/inet/linklayer/acking/AckingMac.cc]()

### Loopback

`Loopback` implements a loopback interface for local packet delivery without physical transmission.

- All transmitted packets are immediately looped back to reception
- No actual physical layer interaction
- Used for `127.0.0.1` traffic in network stacks

Implementation at [Loopback.cc:47-64]()

Sources: [src/inet/linklayer/loopback/Loopback.cc]()

### ShortcutMac

`ShortcutMac` bypasses normal MAC processing for rapid direct delivery between nodes, useful for testing network layer without MAC overhead.

Sources: [src/inet/linklayer/shortcut/ShortcutMac.cc]()

### Tun

`Tun` implements a TUN interface for tunneling IP packets, used in VPN and network virtualization scenarios.

Sources: [src/inet/linklayer/tun/Tun.cc]()

---

## Integration with Physical/Data Link Layer

Wired MAC protocols interact with the physical layer through channel objects, while some protocols may use the radio interface for wireless physical layers.

### Channel Interaction for Wired MACs

**PPP Physical Channel Interaction**

```mermaid
graph TB
    PppMac["Ppp MAC"]
    PhysOutGate["physOutGate<br/>(phys$o)"]
    DatarateChannel["datarateChannel<br/>(cChannel)"]
    PathEndGate["Path End Gate<br/>(remote phys$i)"]
    
    PppMac -->|"send(packet)"| PhysOutGate
    PhysOutGate -->|"getTransmissionChannel()"| DatarateChannel
    DatarateChannel -->|"getNominalDatarate()"| PppMac
    DatarateChannel -->|"getTransmissionFinishTime()"| PppMac
    PhysOutGate --> PathEndGate
```

**Channel State Monitoring**

Wired MACs monitor channel state through signals:

| Signal | Purpose | Usage |
|--------|---------|-------|
| `PRE_MODEL_CHANGE` | Before topology change | Prepare for disconnect |
| `POST_MODEL_CHANGE` | After topology change | Update connection state |
| `cPostPathCreateNotification` | New connection created | Initialize transmission |
| `cPostPathCutNotification` | Connection broken | Abort transmission, flush queue |

Implementation at [Ppp.cc:89-123]()

**Dynamic Reconnection Handling**

```mermaid
stateDiagram-v2
    Connected --> Disconnecting: PRE_MODEL_CHANGE
    Disconnecting --> Disconnected: POST_MODEL_CHANGE
    Disconnected --> Connecting: POST_MODEL_CHANGE
    Connecting --> Connected: channel_ready
    
    Connected: datarateChannel != nullptr<br/>carrier = true
    Disconnected: datarateChannel = nullptr<br/>carrier = false
```

When a connection is broken during transmission:
1. Calculate transmitted portion based on time elapsed
2. Truncate packet to transmitted length
3. Mark packet with bit error
4. Send truncated packet with `finishTx()` option
5. Flush transmission queue

Implementation at [Ppp.cc:125-170]()

Sources: [src/inet/linklayer/ppp/Ppp.cc:89-170]()

---

## Packet Queue Integration

All MAC protocols pull packets from an upper layer queue implementing `IPacketQueue`:

**Queue Access Pattern**

```mermaid
graph LR
    UpperLayer["Upper Layer<br/>(Network)"]
    Queue["txQueue<br/>(IPacketQueue)"]
    Mac["MAC Module"]
    
    UpperLayer -->|"push packets"| Queue
    Mac -->|"canDequeuePacket()"| Queue
    Mac -->|"dequeuePacket()"| Queue
    Queue -->|"return packet"| Mac
```

**Queue Initialization**

All MACs obtain their queue reference during initialization:

```cpp
txQueue = getQueue(gate(upperLayerInGateId));
```

Found in:
- PPP: [Ppp.cc:64]()
- XMac: [XMac.cc:59]()
- BMac: [BMac.cc:56]()
- LMac: [LMac.cc:58]()
- CsmaCaMac: [CsmaCaMac.cc:77]()
- Ieee802154Mac: [Ieee802154Mac.cc:104]()

The base class provides the helper method at [MacProtocolBase.cc:168-171]()

**Active Packet Sink Interface**

MACs implementing `IActivePacketSink` are notified when packets become available:

- `canPullSomePacket()`: Check if packet can be dequeued
- `pullPacket()`: Actually dequeue a packet
- Callback from queue when packet arrives

This eliminates polling and improves efficiency.

Sources: [src/inet/linklayer/base/MacProtocolBase.cc](), [src/inet/queueing/contract/IPacketQueue.h]()

---

## Configuration Examples

### X-MAC Configuration

```ini
**.wlan[*].mac.typename = "XMac"
**.wlan[*].mac.slotDuration = 1s
**.wlan[*].mac.checkInterval = 100ms
**.wlan[*].mac.useMACAcks = true
**.wlan[*].mac.maxTxAttempts = 3
```

### CSMA/CA Configuration

```ini
**.wlan[*].mac.typename = "CsmaCaMac"
**.wlan[*].mac.useAck = true
**.wlan[*].mac.ackTimeout = 0.005s
**.wlan[*].mac.sifsTime = 0.00001s
**.wlan[*].mac.difsTime = 0.00005s
**.wlan[*].mac.cwMin = 15
**.wlan[*].mac.cwMax = 1023
**.wlan[*].mac.retryLimit = 7
```

### IEEE 802.15.4 Configuration

```ini
**.wlan[*].mac.typename = "Ieee802154Mac"
**.wlan[*].mac.backoffMethod = "exponential"
**.wlan[*].mac.macMinBE = 3
**.wlan[*].mac.macMaxBE = 5
**.wlan[*].mac.macMaxCSMABackoffs = 4
**.wlan[*].mac.useMACAcks = true
```

### PPP Configuration

```ini
**.ppp[*].typename = "Ppp"
**.ppp[*].mtu = 1500B
**.ppp[*].queue.typename = "DropTailQueue"
```

Sources: Test configurations in [tests/fingerprint/examples.csv](), [tests/fingerprint/showcases.csv]()

---

