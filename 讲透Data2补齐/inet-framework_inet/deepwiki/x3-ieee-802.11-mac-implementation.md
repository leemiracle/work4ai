<!-- source: DeepWiki mcp.deepwiki.com · repo inet-framework/inet · extra page IEEE 802.11 MAC Implementation · fetched 2026-11-22 -->

# IEEE 802.11 MAC Implementation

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

</details>



## Purpose and Scope

This document describes the IEEE 802.11 MAC (Medium Access Control) layer implementation in INET. The implementation provides a modular, standards-compliant 802.11 MAC with support for multiple coordination functions, QoS, and various operational modes. For information about other MAC protocols (Ethernet, PPP, etc.), see [Standard MAC Protocols](#2.1.2). For low-power wireless MAC protocols, see [Low-Power Wireless MAC Protocols](#2.1.3).

The implementation is located primarily in [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.cc]() and supports both infrastructure and ad-hoc network modes with configurable coordination functions.

**Sources:** [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.h:1-116](), [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.cc:1-421]()

## Architecture Overview

The `Ieee80211Mac` module serves as a coordinating container that delegates MAC functionality to specialized submodules. Unlike simpler MAC protocols that implement all logic in a single module, the 802.11 implementation uses a modular architecture where different components handle specific responsibilities.

```mermaid
graph TB
    subgraph "Ieee80211Mac Module"
        MAC["Ieee80211Mac<br/>(MacProtocolBase)"]
        
        subgraph "Core Submodules"
            DS["IDs<br/>Distribution Service"]
            RX["IRx<br/>Reception Handler"]
            TX["ITx<br/>Transmission Handler"]
        end
        
        subgraph "Coordination Functions"
            DCF["Dcf<br/>Distributed Coordination"]
            HCF["Hcf<br/>Hybrid Coordination<br/>(QoS)"]
            PCF["Pcf<br/>Point Coordination"]
            MCF["Mcf<br/>Mesh Coordination"]
        end
        
        MIB["Ieee80211Mib<br/>Management Info Base"]
        LLC["IIeee80211Llc<br/>LLC Layer"]
        RADIO["IRadio<br/>Physical Layer"]
    end
    
    UPPER["Upper Layer<br/>(Network Layer)"]
    LOWER["Lower Layer<br/>(Physical Medium)"]
    MGMT["Management<br/>(mgmtIn/mgmtOut)"]
    
    UPPER -->|"upperLayerIn"| MAC
    MAC -->|"upperLayerOut"| UPPER
    
    MAC -->|"lowerLayerOut"| LOWER
    LOWER -->|"lowerLayerIn"| MAC
    
    MGMT -->|"mgmtIn"| MAC
    MAC -->|"mgmtOut"| MGMT
    
    MAC -.->|"uses"| DS
    MAC -.->|"uses"| RX
    MAC -.->|"uses"| TX
    MAC -.->|"delegates to"| DCF
    MAC -.->|"delegates to"| HCF
    MAC -.->|"uses"| MIB
    MAC -.->|"coordinates with"| RADIO
    MAC -.->|"uses"| LLC
```

**Sources:** [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.h:38-109](), [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.cc:48-79]()

## Component Responsibilities

### Main MAC Module (Ieee80211Mac)

The `Ieee80211Mac` class extends `MacProtocolBase` and serves as the central coordinator. Its responsibilities include:

| Responsibility | Implementation |
|---------------|---------------|
| Frame encapsulation/decapsulation | `encapsulate()`, `decapsulate()` methods |
| Routing frames to coordination functions | `processUpperFrame()`, `processLowerFrame()` |
| Radio mode management | `configureRadioMode()`, signal handlers |
| Submodule orchestration | `initialize()`, component pointers |
| Lifecycle management | `handleStartOperation()`, `handleStopOperation()` |

**Sources:** [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.cc:232-304](), [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.cc:376-397]()

### Management Information Base (MIB)

The `Ieee80211Mib` stores configuration and operational state:

- **Station mode**: Infrastructure (AP or STA), Independent (ad-hoc), or Mesh
- **QoS capability**: Indicates if QoS features are enabled
- **MAC address**: The station's MAC address
- **BSS information**: BSSID, association state, station lists (for APs)

```mermaid
graph LR
    MIB["Ieee80211Mib"]
    
    MIB -->|"mode"| MODE["Infrastructure/<br/>Independent"]
    MIB -->|"qos"| QOS["QoS Enabled"]
    MIB -->|"address"| ADDR["MAC Address"]
    MIB -->|"bssData"| BSS["BSS Config"]
    MIB -->|"bssStationData"| STA["Station State"]
    MIB -->|"bssAccessPointData"| AP["AP State"]
```

**Sources:** [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.cc:54-56](), [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.cc:114-123]()

### Reception Handler (IRx)

The `IRx` interface handles incoming frame reception:

- **Frame validation**: `lowerFrameReceived()` checks frame integrity
- **Medium sensing**: `isMediumFree()` checks channel status
- **State tracking**: Monitors reception and transmission states
- **Signal handling**: Processes radio state change signals

**Sources:** [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.cc:185-195](), [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.cc:310-327]()

### Transmission Handler (ITx)

The `ITx` interface manages frame transmission:

- **Transmission completion**: `radioTransmissionFinished()` callback
- **Radio mode control**: Coordinates with radio module
- **Queue management**: Works with coordination functions for frame scheduling

**Sources:** [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.cc:313-322]()

### Distribution Service (IDs)

The `IDs` interface handles frame distribution:

- **Frame routing**: `processDataFrame()` determines frame destination
- **Infrastructure mode**: Routes frames between wireless and wired sides
- **Address mapping**: Manages address translation and forwarding

**Sources:** [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.cc:353-357](), [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.cc:66]()

## Coordination Functions

The MAC supports multiple coordination functions that can be enabled based on configuration and network requirements:

```mermaid
graph TB
    FRAME["Incoming Frame"]
    
    DECISION{"QoS<br/>Enabled?"}
    
    DCF["Dcf<br/>Basic CSMA/CA<br/>Contention-based"]
    HCF["Hcf<br/>QoS Support<br/>EDCA/HCCA"]
    
    DCF_PROC["processUpperFrame()<br/>processLowerFrame()"]
    HCF_PROC["processUpperFrame()<br/>processLowerFrame()<br/>corruptedFrameReceived()"]
    
    FRAME --> DECISION
    DECISION -->|"No"| DCF
    DECISION -->|"Yes"| HCF
    
    DCF --> DCF_PROC
    HCF --> HCF_PROC
```

### DCF (Distributed Coordination Function)

The basic coordination function implementing CSMA/CA (Carrier Sense Multiple Access with Collision Avoidance):

- **Contention-based access**: All stations compete for channel access
- **Required**: Always present, used when QoS is disabled
- **Methods**: Handles both upper and lower frame processing

**Sources:** [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.cc:74](), [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.cc:382-397]()

### HCF (Hybrid Coordination Function)

Provides QoS support through Enhanced Distributed Channel Access (EDCA):

- **QoS requirement**: Only instantiated when `qos` parameter is enabled
- **Traffic classes**: Supports differentiated service for various traffic types
- **Additional handling**: Includes `corruptedFrameReceived()` for error management

**Sources:** [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.cc:75-77](), [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.cc:190-194]()

### PCF and MCF

Additional coordination functions for specific scenarios:

| Function | Purpose | Status |
|----------|---------|--------|
| PCF | Point Coordination Function for contention-free periods | Optional submodule |
| MCF | Mesh Coordination Function for mesh networks | Optional submodule |

**Sources:** [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.h:54-56]()

## Frame Processing Pipeline

### Transmission Path (Upper to Lower)

```mermaid
graph TB
    START["Upper Layer Packet"]
    
    CHECK{"Station<br/>Associated?"}
    
    ENCAP["encapsulate()<br/>Add MAC Header"]
    
    INFRA{"Infrastructure<br/>Mode?"}
    
    AP_CHECK{"Destination<br/>Associated?"}
    
    PROCESS["processUpperFrame()"]
    
    COORD{"QoS?"}
    
    HCF_TX["hcf->processUpperFrame()"]
    DCF_TX["dcf->processUpperFrame()"]
    
    DROP["Drop Packet<br/>packetDroppedSignal"]
    
    START --> CHECK
    CHECK -->|"Yes or AP"| ENCAP
    CHECK -->|"No (STA)"| DROP
    
    ENCAP --> INFRA
    INFRA -->|"Yes, AP mode"| AP_CHECK
    INFRA -->|"No/STA"| PROCESS
    
    AP_CHECK -->|"Associated"| PROCESS
    AP_CHECK -->|"Not Associated"| DROP
    
    PROCESS --> COORD
    COORD -->|"Enabled"| HCF_TX
    COORD -->|"Disabled"| DCF_TX
```

**Key steps:**

1. **Association check** ([line 156-163]()): Stations must be associated before transmitting data
2. **Encapsulation** ([line 164]()): Adds IEEE 802.11 data header via `encapsulate()`
3. **Infrastructure mode validation** ([line 166-179]()): APs check destination association
4. **Coordination function dispatch** ([line 382-386]()): Routes to DCF or HCF based on QoS setting

**Sources:** [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.cc:154-181](), [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.cc:376-386]()

### Reception Path (Lower to Upper)

```mermaid
graph TB
    PHYS["Physical Layer Packet"]
    
    RX_CHECK["rx->lowerFrameReceived()"]
    
    VALID{"Frame<br/>Valid?"}
    
    PROCESS["processLowerFrame()"]
    
    COORD{"QoS?"}
    
    HCF_RX["hcf->processLowerFrame()"]
    DCF_RX["dcf->processLowerFrame()"]
    
    CORRUPT{"QoS?"}
    
    HCF_ERR["hcf->corruptedFrameReceived()"]
    DCF_ERR["dcf->corruptedFrameReceived()"]
    
    PHYS --> RX_CHECK
    RX_CHECK --> VALID
    
    VALID -->|"Valid"| PROCESS
    VALID -->|"Corrupted"| CORRUPT
    
    PROCESS --> COORD
    COORD -->|"Enabled"| HCF_RX
    COORD -->|"Disabled"| DCF_RX
    
    CORRUPT -->|"Enabled"| HCF_ERR
    CORRUPT -->|"Disabled"| DCF_ERR
```

**Key steps:**

1. **Reception validation** ([line 185]()): `rx->lowerFrameReceived()` checks frame integrity
2. **Corruption handling** ([line 189-194]()): Corrupted frames trigger coordination function notifications
3. **Frame processing** ([line 186-188]()): Valid frames proceed to `processLowerFrame()`
4. **Coordination function dispatch** ([line 392-396]()): Routes to appropriate handler

**Sources:** [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.cc:183-195](), [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.cc:388-397]()

## Frame Encapsulation and Decapsulation

### Encapsulation (Adding MAC Headers)

The `encapsulate()` method adds IEEE 802.11 MAC headers based on the operational mode:

```mermaid
graph TB
    PKT["Packet + Tags"]
    
    MODE{"Network<br/>Mode?"}
    
    INDEP["Independent Mode<br/>Ad-hoc"]
    INFRA_STA["Infrastructure<br/>Station"]
    INFRA_AP["Infrastructure<br/>Access Point"]
    
    INDEP_HDR["transmitterAddress = myAddress<br/>receiverAddress = destAddress"]
    
    STA_HDR["toDS = true<br/>transmitterAddress = myAddress<br/>receiverAddress = AP BSSID<br/>address3 = destAddress"]
    
    AP_HDR["fromDS = true<br/>transmitterAddress = myAddress<br/>receiverAddress = destAddress<br/>address3 = myAddress"]
    
    QOS{"UserPriority<br/>Present?"}
    
    ADD_QOS["Set Type = DATA_WITH_QOS<br/>Add QoS Control Field<br/>Set TID"]
    
    TRAILER["Add MacTrailer"]
    
    RESULT["Encapsulated Packet"]
    
    PKT --> MODE
    
    MODE --> INDEP
    MODE --> INFRA_STA
    MODE --> INFRA_AP
    
    INDEP --> INDEP_HDR
    INFRA_STA --> STA_HDR
    INFRA_AP --> AP_HDR
    
    INDEP_HDR --> QOS
    STA_HDR --> QOS
    AP_HDR --> QOS
    
    QOS -->|"Yes"| ADD_QOS
    QOS -->|"No"| TRAILER
    ADD_QOS --> TRAILER
    
    TRAILER --> RESULT
```

**Header field mapping:**

| Mode | ToDS | FromDS | Address1 | Address2 | Address3 |
|------|------|--------|----------|----------|----------|
| Independent | 0 | 0 | Receiver | Transmitter | - |
| Infra (STA→AP) | 1 | 0 | AP BSSID | STA Address | Final Dest |
| Infra (AP→STA) | 0 | 1 | STA Address | AP Address | AP Address |

**Sources:** [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.cc:232-267]()

### Decapsulation (Removing MAC Headers)

The `decapsulate()` method extracts the payload and sets appropriate tags:

1. **Remove MAC header** ([line 271]()): Pop `Ieee80211DataOrMgmtHeader`
2. **Set protocol tag** ([line 272-276]()): Identifies upper layer protocol (LLC or Management)
3. **Extract addresses** ([line 277-295]()): Determines source/destination based on mode
4. **QoS handling** ([line 296-301]()): Extracts TID from QoS frames
5. **Remove trailer** ([line 303]()): Pop MAC trailer

**Sources:** [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.cc:269-304]()

## Radio Coordination

The MAC coordinates closely with the physical layer radio:

```mermaid
graph LR
    MAC["Ieee80211Mac"]
    RADIO["IRadio"]
    
    subgraph "Radio Modes"
        OFF["OFF"]
        SLEEP["SLEEP"]
        RX["RECEIVER"]
        TX["TRANSMITTER"]
        TXRX["TRANSCEIVER"]
    end
    
    subgraph "MAC-Initiated"
        CONFIG["configureRadioMode()"]
        INIT["initializeRadioMode()"]
        SEND["sendDownFrame()"]
    end
    
    subgraph "Radio-Initiated Signals"
        SIG_RX["receptionStateChangedSignal"]
        SIG_TX["transmissionStateChangedSignal"]
        SIG_PART["receivedSignalPartChangedSignal"]
    end
    
    MAC -->|"controls"| CONFIG
    MAC -->|"initializes"| INIT
    MAC -->|"transmits"| SEND
    
    CONFIG --> RADIO
    INIT --> RADIO
    SEND --> RADIO
    
    RADIO -->|"emits"| SIG_RX
    RADIO -->|"emits"| SIG_TX
    RADIO -->|"emits"| SIG_PART
    
    SIG_RX -->|"received by"| MAC
    SIG_TX -->|"received by"| MAC
    SIG_PART -->|"received by"| MAC
```

**Signal handling:**

| Signal | Purpose | MAC Action |
|--------|---------|-----------|
| `transmissionStateChangedSignal` | Transmission state change | Notify TX handler, switch to receiver mode ([line 313-322]()) |
| `receptionStateChangedSignal` | Reception state change | Update RX handler state ([line 311]()) |
| `receivedSignalPartChangedSignal` | Partial signal reception | Forward to RX handler ([line 325]()) |

**Radio mode transitions:**

- **Frame transmission** ([line 363]()): Switch to `TRANSMITTER` before sending
- **Transmission complete** ([line 320]()): Switch back to `RECEIVER`
- **Initial mode** ([line 81-95]()): Configurable via `initialRadioMode` parameter

**Sources:** [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.cc:306-338](), [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.cc:359-366]()

## Management Frame Handling

Management frames (e.g., association requests, beacons) use a separate path:

```mermaid
graph TB
    MGMT_IN["mgmtIn Gate"]
    
    CHECK{"Is Packet?"}
    
    CMD["handleUpperCommand()"]
    
    MGMT_PKT["Management Packet"]
    
    HDR["Create Ieee80211MgmtHeader<br/>Set Type, ReceiverAddress"]
    
    INFRA{"Infrastructure<br/>AP Mode?"}
    
    ADD_BSSID["Set Address3 = BSSID"]
    
    TRAILER["Add MacTrailer"]
    
    PROCESS["processUpperFrame()"]
    
    MGMT_IN --> CHECK
    
    CHECK -->|"No"| CMD
    CHECK -->|"Yes"| MGMT_PKT
    
    MGMT_PKT --> HDR
    HDR --> INFRA
    
    INFRA -->|"Yes"| ADD_BSSID
    INFRA -->|"No"| TRAILER
    
    ADD_BSSID --> TRAILER
    TRAILER --> PROCESS
```

**Key differences from data frames:**

1. **Separate gate** ([line 127]()): Management frames arrive on `mgmtIn` gate
2. **Type field** ([line 145]()): Set from `Ieee80211SubtypeReq` tag
3. **BSSID handling** ([line 147-148]()): APs add BSSID to Address3
4. **Command support** ([line 128-130]()): Non-packet messages handled separately

**Sources:** [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.cc:125-152](), [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.cc:197-230]()

## Initialization and Configuration

### Initialization Stages

The MAC initialization follows OMNeT++'s multi-stage initialization:

| Stage | Purpose | Key Actions |
|-------|---------|-------------|
| `INITSTAGE_LOCAL` | Local parameters | Parse mode set, FCS mode, QoS setting ([line 51-56]()) |
| `INITSTAGE_LINK_LAYER` | Component setup | Find submodules (LLC, DS, RX, TX, DCF, HCF), subscribe to radio signals ([line 57-78]()) |

**Sources:** [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.cc:48-79]()

### Network Interface Configuration

The `configureNetworkInterface()` method sets interface properties:

```mermaid
graph LR
    CONFIG["configureNetworkInterface()"]
    
    CONFIG -->|"sets"| ADDR["MAC Address<br/>from MIB"]
    CONFIG -->|"sets"| MTU["MTU<br/>from parameter"]
    CONFIG -->|"sets"| CAPS["Capabilities<br/>Broadcast: true<br/>Multicast: true<br/>Point-to-Point: false"]
```

**Sources:** [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.cc:114-123]()

### Mode Set Configuration

The `modeSet` parameter determines supported data rates and modulation schemes:

- Parsed at `INITSTAGE_LOCAL` ([line 52]())
- Obtained via `Ieee80211ModeSet::getModeSet()` factory method
- Signals emitted on change: `modesetChangedSignal` ([line 69]())

**Sources:** [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.cc:52](), [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.cc:69]()

## QoS Support

QoS functionality is controlled by the `qosStation` parameter:

```mermaid
graph TB
    QOS_PARAM["qosStation Parameter"]
    
    MIB_QOS["mib->qos = par('qosStation')"]
    
    CHECK{"HCF Module<br/>Present?"}
    
    ERROR["throw cRuntimeError<br/>'Missing hcf module'"]
    
    USE_HCF["Use HCF for frame processing<br/>Support QoS Control Field"]
    
    USE_DCF["Use DCF for frame processing<br/>Basic MAC only"]
    
    QOS_PARAM --> MIB_QOS
    
    MIB_QOS -->|"true"| CHECK
    MIB_QOS -->|"false"| USE_DCF
    
    CHECK -->|"No"| ERROR
    CHECK -->|"Yes"| USE_HCF
```

**QoS features when enabled:**

- **TID (Traffic Identifier)** field in data headers ([line 259-261]())
- **User priority** mapping from `UserPriorityReq` tag ([line 257-262]())
- **QoS Control Field** added to frame header ([line 260]())
- **HCF coordination function** handles frame processing ([line 383]())

**Sources:** [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.cc:55](), [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.cc:76-77](), [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.cc:257-262]()

## Lifecycle Management

The MAC supports standard lifecycle operations:

| Operation | Handler | Actions |
|-----------|---------|---------|
| Start | `handleStartOperation()` | Initialize radio mode ([line 405]()) |
| Stop | `handleStopOperation()` | Clean shutdown (placeholder) ([line 409-411]()) |
| Crash | `handleCrashOperation()` | Immediate cleanup (placeholder) ([line 414-416]()) |

**Sources:** [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.cc:400-416]()

## Key Implementation Notes

### Pending Radio Configuration

The MAC maintains a `pendingRadioConfigMsg` for channel switching:

- **Purpose**: Buffer radio configuration commands until medium is free
- **Handling**: Merged and sent when `isMediumFree()` returns true ([line 199-226]())
- **Cleanup**: Deleted on destruction ([line 44-46]())

**Sources:** [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.cc:197-230](), [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.cc:44-46]()

### Frame Filtering and Drops

Packets are dropped in several scenarios:

1. **Unassociated station** ([line 156-163]()): STAs must be associated before transmitting
2. **Destination not associated** ([line 169-177]()): APs drop frames to unassociated STAs
3. **Corrupted frames** ([line 189-194]()): Handled by coordination functions

Each drop emits `packetDroppedSignal` with reason details.

**Sources:** [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.cc:156-180](), [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.cc:189-194]()

### FCS (Frame Check Sequence) Mode

The `fcsMode` parameter controls frame integrity checking:

- Parsed at initialization ([line 53]())
- Used by RX handler for validation
- Configurable modes: computed, declared correct, declared incorrect

**Sources:** [src/inet/linklayer/ieee80211/mac/Ieee80211Mac.cc:53]()

---

