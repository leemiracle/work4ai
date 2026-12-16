<!-- source: DeepWiki mcp.deepwiki.com · repo inet-framework/inet · extra page Media Redundancy Protocol (MRP) · fetched 2026-11-22 -->

# Media Redundancy Protocol (MRP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/mrp/MrpNetworks.ned](examples/mrp/MrpNetworks.ned)
- [examples/mrp/omnetpp.ini](examples/mrp/omnetpp.ini)
- [examples/mrp/scripts.xml](examples/mrp/scripts.xml)
- [src/inet/linklayer/contract/IMrp.ned](src/inet/linklayer/contract/IMrp.ned)
- [src/inet/linklayer/mrp/CfmContinuityCheckMessageSerializer.cc](src/inet/linklayer/mrp/CfmContinuityCheckMessageSerializer.cc)
- [src/inet/linklayer/mrp/CfmContinuityCheckMessageSerializer.h](src/inet/linklayer/mrp/CfmContinuityCheckMessageSerializer.h)
- [src/inet/linklayer/mrp/Mrp.cc](src/inet/linklayer/mrp/Mrp.cc)
- [src/inet/linklayer/mrp/Mrp.h](src/inet/linklayer/mrp/Mrp.h)
- [src/inet/linklayer/mrp/Mrp.ned](src/inet/linklayer/mrp/Mrp.ned)
- [src/inet/linklayer/mrp/MrpInterconnection.cc](src/inet/linklayer/mrp/MrpInterconnection.cc)
- [src/inet/linklayer/mrp/MrpInterconnection.h](src/inet/linklayer/mrp/MrpInterconnection.h)
- [src/inet/linklayer/mrp/MrpInterconnection.ned](src/inet/linklayer/mrp/MrpInterconnection.ned)
- [src/inet/linklayer/mrp/MrpInterfaceData.cc](src/inet/linklayer/mrp/MrpInterfaceData.cc)
- [src/inet/linklayer/mrp/MrpInterfaceData.h](src/inet/linklayer/mrp/MrpInterfaceData.h)
- [src/inet/linklayer/mrp/MrpMacForwardingTable.cc](src/inet/linklayer/mrp/MrpMacForwardingTable.cc)
- [src/inet/linklayer/mrp/MrpMacForwardingTable.h](src/inet/linklayer/mrp/MrpMacForwardingTable.h)
- [src/inet/linklayer/mrp/MrpMacForwardingTable.ned](src/inet/linklayer/mrp/MrpMacForwardingTable.ned)
- [src/inet/linklayer/mrp/MrpPdu.msg](src/inet/linklayer/mrp/MrpPdu.msg)
- [src/inet/linklayer/mrp/MrpPduSerializer.cc](src/inet/linklayer/mrp/MrpPduSerializer.cc)
- [src/inet/linklayer/mrp/MrpPduSerializer.h](src/inet/linklayer/mrp/MrpPduSerializer.h)
- [src/inet/linklayer/mrp/MrpProtocolDissector.h](src/inet/linklayer/mrp/MrpProtocolDissector.h)
- [src/inet/linklayer/mrp/MrpRelay.cc](src/inet/linklayer/mrp/MrpRelay.cc)
- [src/inet/linklayer/mrp/MrpRelay.h](src/inet/linklayer/mrp/MrpRelay.h)
- [src/inet/linklayer/mrp/MrpRelay.ned](src/inet/linklayer/mrp/MrpRelay.ned)
- [src/inet/linklayer/mrp/Timers.msg](src/inet/linklayer/mrp/Timers.msg)
- [src/inet/node/mrp/MrpSwitch.ned](src/inet/node/mrp/MrpSwitch.ned)
- [tests/fingerprint/mrp.csv](tests/fingerprint/mrp.csv)

</details>



This document describes the INET implementation of the Media Redundancy Protocol (MRP) as specified in IEC 62439-2. MRP provides fast failover for Ethernet ring topologies, commonly used in industrial automation networks to ensure network availability with recovery times under 500ms (or as fast as 10ms with specific timing profiles).

For information about basic MAC layer protocols and Ethernet switching, see [Ethernet and Standard MAC Protocols](#2.1.2). For general link layer architecture, see [Link Layer (MAC Protocols)](#2.1).

**Sources:** [src/inet/linklayer/mrp/Mrp.ned:1-179]()

---

## Protocol Overview

MRP prevents bridge loops in ring topologies by establishing a logical line topology based on a physical ring. One node in the ring assumes the **Media Redundancy Manager (MRM)** role, which blocks one of its ring ports to break the loop. The MRM continuously monitors ring health by sending test frames. If the ring breaks, the MRM opens the previously blocked port to restore connectivity.

### Key Features

- **Ring topologies**: Maximum 50 nodes per ring
- **Fast recovery**: 10ms, 30ms, 200ms, or 500ms timing profiles
- **Three node roles**: MRM (manager), MRC (client), MRA (automanager)
- **Interconnection support**: MIM/MIC roles for connecting multiple rings
- **Link monitoring**: Optional IEEE 802.1Q CFM Continuity Check Messages (CCM)
- **Compatibility**: Works alongside STP/RSTP for non-ring ports

**Sources:** [src/inet/linklayer/mrp/Mrp.ned:14-69](), [src/inet/linklayer/mrp/Mrp.h:24-27]()

---

## Ring Topology and Node Roles

```mermaid
graph TB
    subgraph "MRP Ring (uuid0=333, uuid1=999)"
        MRM["MRM<br/>node0<br/>Primary: BLOCKED<br/>Secondary: FORWARDING"]
        MRC1["MRC<br/>node1<br/>Both: FORWARDING"]
        MRC2["MRC<br/>node2<br/>Both: FORWARDING"]
        MRC3["MRC<br/>node3<br/>Both: FORWARDING"]
    end
    
    MRM -->|"ringPort1 (primary)"| MRC1
    MRC1 -->|"ringPort1"| MRC2
    MRC2 -->|"ringPort1"| MRC3
    MRC3 -->|"ringPort1"| MRM
    
    MRM -.->|"ringPort2 (blocked)"| MRC3
    MRC3 -.->|"ringPort2"| MRC2
    MRC2 -.->|"ringPort2"| MRC1
    MRC1 -.->|"ringPort2"| MRM
    
    MRM -->|"Test frames"| MRC1
    MRM -->|"Test frames"| MRC3
```

### Node Roles

The `Mrp` module implements three roles defined by the `MrpRole` enum [src/inet/linklayer/mrp/Mrp.h:50-56]():

| Role | Enum Value | Description |
|------|------------|-------------|
| **MRM** | `MANAGER` | Sends periodic test frames, blocks one ring port, initiates topology changes |
| **MRC** | `CLIENT` | Forwards MRP frames, detects local link failures, responds to manager |
| **MRA** | `MANAGER_AUTO` | Automatically elects manager based on priority and MAC address |

Each node has exactly two ring ports configured via `ringPort1` and `ringPort2` parameters [src/inet/linklayer/mrp/Mrp.ned:101-104](). The MRM blocks its secondary ring port (typically `ringPort2`) to prevent loops.

**Sources:** [src/inet/linklayer/mrp/Mrp.h:50-56](), [src/inet/linklayer/mrp/Mrp.ned:92-98](), [examples/mrp/omnetpp.ini:19-49]()

---

## Node State Machines

```mermaid
stateDiagram-v2
    [*] --> POWER_ON
    
    POWER_ON --> AC_STAT1: start()
    
    state "Manager States" as mgr {
        AC_STAT1 --> PRM_UP: Link up on primary port
        PRM_UP --> CHK_RO: Test frame received
        CHK_RO --> CHK_RC: Test monitoring expires
        CHK_RC --> CHK_RO: testMaxRetransmissionCount reached<br/>Open secondary port
    }
    
    state "Client States" as cli {
        AC_STAT1 --> DE_IDLE: Only primary port up
        AC_STAT1 --> PT: Both ports up
        DE_IDLE --> PT: Secondary port up
        PT --> DE: Link change detected
        DE --> PT_IDLE: Both ports forwarding
        PT_IDLE --> DE: Link change detected
    }
    
    state "Automanager States" as auto {
        AC_STAT1 --> DE_IDLE_auto: Priority voting
        AC_STAT1 --> PRM_UP_auto: Become manager
        DE_IDLE_auto --> PRM_UP_auto: monNReturn > monNRmax
        PT_auto --> CHK_RC_auto: Become manager
    }
```

### Manager States

The MRM progresses through states defined in `NodeState` enum [src/inet/linklayer/mrp/Mrp.h:67-81]():

- **AC_STAT1**: Waiting for first link up on a ring port
- **PRM_UP**: Only primary port has link, sending test frames
- **CHK_RO**: Ring open state, secondary port forwarding
- **CHK_RC**: Ring closed state, secondary port blocked, monitoring test frames

The state transitions are handled in `handleTestTimer()` [src/inet/linklayer/mrp/Mrp.cc:830-908]() and `mauTypeChangeInd()` [src/inet/linklayer/mrp/Mrp.cc:1089-1313]().

### Client States

MRC nodes use simpler states [src/inet/linklayer/mrp/Mrp.h:76-80]():

- **DE_IDLE**: Data Exchange Idle, primary forwarding
- **PT**: Pass Through temporary state during link changes
- **DE**: Data Exchange temporary state
- **PT_IDLE**: Both ports forwarding

**Sources:** [src/inet/linklayer/mrp/Mrp.h:67-81](), [src/inet/linklayer/mrp/Mrp.cc:830-908](), [src/inet/linklayer/mrp/Mrp.cc:1089-1313]()

---

## MRP Frame Types and PDU Structure

### Frame Type Overview

```mermaid
graph LR
    subgraph "MRP PDU Structure"
        VERSION["MrpVersion<br/>2 bytes"]
        TLV1["TlvHeader<br/>Type + Length"]
        COMMON["MrpCommon<br/>SequenceID<br/>UUID"]
        OPTION["MrpOption<br/>(optional)"]
        END["MrpEnd"]
    end
    
    VERSION --> TLV1
    TLV1 --> COMMON
    COMMON --> OPTION
    OPTION --> END
    
    subgraph "TLV Types"
        TEST["TEST<br/>MrpTest"]
        TOPO["TOPOLOGYCHANGE<br/>MrpTopologyChange"]
        LINK["LINKUP/LINKDOWN<br/>MrpLinkChange"]
        INTEST["INTEST<br/>MrpInTest"]
        INTOPO["INTOPOLOGYCHANGE<br/>MrpInTopologyChange"]
        INLINK["INLINKUP/INLINKDOWN<br/>MrpInLinkChange"]
        INPOLL["INLINKSTATUSPOLL<br/>MrpInLinkStatusPoll"]
    end
```

### PDU Types

The protocol defines multiple PDU types in `TlvHeaderType` enum [src/inet/linklayer/mrp/MrpPdu.msg:19-32]():

| Type | Class | Purpose |
|------|-------|---------|
| `TEST` | `MrpTest` | Periodic ring integrity test from MRM |
| `TOPOLOGYCHANGE` | `MrpTopologyChange` | Announce topology change, trigger FDB clear |
| `LINKDOWN`/`LINKUP` | `MrpLinkChange` | Report link state changes to MRM |
| `INTEST` | `MrpInTest` | Interconnection ring test from MIM |
| `INTOPOLOGYCHANGE` | `MrpInTopologyChange` | Interconnection topology change |
| `INLINKDOWN`/`INLINKUP` | `MrpInLinkChange` | Interconnection link state |
| `INLINKSTATUSPOLL` | `MrpInLinkStatusPoll` | MIM polls interconnection status |
| `OPTION` | `MrpOption` | Vendor extensions and automanager data |

### Multicast Addresses

MRP uses specific multicast MAC addresses defined in `FrameType` enum [src/inet/linklayer/mrp/Mrp.h:30-37]():

- `MC_TEST` (01:15:4E:00:00:01): Test frames
- `MC_CONTROL` (01:15:4E:00:00:02): Control frames (topology/link change)
- `MC_INTEST` (01:15:4E:00:00:03): Interconnection test
- `MC_INCONTROL` (01:15:4E:00:00:04): Interconnection control
- `MC_INTRANSFER` (01:15:4E:00:00:05): Interconnection transfer

**Sources:** [src/inet/linklayer/mrp/MrpPdu.msg:19-32](), [src/inet/linklayer/mrp/MrpPdu.msg:45-279](), [src/inet/linklayer/mrp/Mrp.h:30-37]()

---

## Timing Profiles and Recovery Times

MRP defines four timing profiles in `setTimingProfile()` [src/inet/linklayer/mrp/Mrp.cc:242-281]():

| Profile (ms) | topologyChangeInterval | shortTestInterval | defaultTestInterval | testMonitoringCount | linkUpInterval | linkDownInterval |
|--------------|------------------------|-------------------|---------------------|---------------------|----------------|------------------|
| **500** | 20ms | 30ms | 50ms | 5 | 20ms | 20ms |
| **200** | 10ms | 10ms | 20ms | 3 | 20ms | 20ms |
| **30** | 500µs | 1ms | 3.5ms | 3 | 3ms | 3ms |
| **10** | 500µs | 500µs | 1ms | 3 | 1ms | 1ms |

The timing profile determines:
- **defaultTestInterval**: Time between test frames in normal operation
- **testMonitoringCount**: Number of missed tests before declaring ring failure
- **topologyChangeInterval**: Time between topology change announcements
- **linkUpInterval/linkDownInterval**: Delay for link change notifications

Maximum recovery time = `testMonitoringCount × defaultTestInterval + processing delays`

**Sources:** [src/inet/linklayer/mrp/Mrp.cc:242-281](), [src/inet/linklayer/mrp/Mrp.ned:86-90]()

---

## Implementation Architecture

### Core Classes

```mermaid
graph TB
    OperationalBase["OperationalBase"]
    cListener["cListener"]
    
    Mrp["Mrp<br/>- role: MrpRole<br/>- nodeState: NodeState<br/>- ringState: RingState<br/>+ mrcInit()<br/>+ mrmInit()<br/>+ mraInit()<br/>+ handleTestTimer()<br/>+ testRingInd()"]
    
    MrpInterconnection["MrpInterconnection<br/>- inRole: InterconnectionRole<br/>- inNodeState: InterconnectionNodeState<br/>+ micInit()<br/>+ mimInit()<br/>+ handleInTestTimer()"]
    
    MrpRelay["MrpRelay<br/>+ handleLowerPacket()<br/>+ isMrpMulticast()<br/>+ isForwardingInterface()"]
    
    MrpMacForwardingTable["MrpMacForwardingTable<br/>+ getMrpForwardingInterfaces()<br/>+ addMrpForwardingInterface()<br/>+ addMrpIngressFilterInterface()"]
    
    MrpInterfaceData["MrpInterfaceData<br/>- role: PortRole<br/>- state: PortState<br/>+ isForwarding()"]
    
    OperationalBase --> Mrp
    cListener --> Mrp
    Mrp --> MrpInterconnection
    
    Mrp -.->|"uses"| MrpRelay
    Mrp -.->|"uses"| MrpMacForwardingTable
    Mrp -.->|"configures"| MrpInterfaceData
    MrpRelay -.->|"uses"| MrpMacForwardingTable
```

### Class Responsibilities

**Mrp Class** [src/inet/linklayer/mrp/Mrp.h:27-246]()
- Implements MRM, MRC, and MRA roles
- Manages node state machine transitions
- Sends and receives MRP PDUs
- Handles test frame monitoring
- Triggers topology change procedures
- Manages FDB clearing

Key methods:
- `mrcInit()` [src/inet/linklayer/mrp/Mrp.cc:322-345](): Initialize client role
- `mrmInit()` [src/inet/linklayer/mrp/Mrp.cc:347-372](): Initialize manager role
- `mraInit()` [src/inet/linklayer/mrp/Mrp.cc:374-396](): Initialize automanager role
- `testRingReq()` [src/inet/linklayer/mrp/Mrp.cc:1372-1388](): Send test frame
- `topologyChangeReq()` [src/inet/linklayer/mrp/Mrp.cc:1426-1442](): Send topology change
- `handleMrpPDU()` [src/inet/linklayer/mrp/Mrp.cc:490-730](): Process received PDUs

**MrpInterconnection Class** [src/inet/linklayer/mrp/MrpInterconnection.h:22-133]()
- Extends `Mrp` with MIM/MIC interconnection roles
- Manages interconnection port state
- Handles interconnection PDU types (INTEST, INTOPOLOGYCHANGE, etc.)
- Supports both ring check (RC) and link check (LC) modes

**MrpRelay Class** [src/inet/linklayer/mrp/MrpRelay.h:22-54]()
- Extends `Ieee8021dRelay` with MRP-aware forwarding
- Forwards MRP multicast frames according to `MrpMacForwardingTable`
- Delivers MRP PDUs to `Mrp` module
- Checks port state (BLOCKED/FORWARDING) before forwarding
- Handles ingress filtering for interconnection nodes

**MrpMacForwardingTable Class** [src/inet/linklayer/mrp/MrpMacForwardingTable.h:19-57]()
- Extends `MacForwardingTable` with MRP-specific tables
- Maintains `mrpForwardingTable`: multicast forwarding for MRP addresses
- Maintains `mrpIngressFilterTable`: ingress filtering for interconnection
- Provides methods to add/remove MRP forwarding interfaces

**MrpInterfaceData Class** [src/inet/linklayer/mrp/MrpInterfaceData.h:18-81]()
- Stores per-interface MRP configuration
- Tracks port role (PRIMARY, SECONDARY, INTERCONNECTION, NOTASSIGNED)
- Tracks port state (BLOCKED, FORWARDING, DISABLED)
- Stores CCM configuration (interval, endpoint ID, name)

**Sources:** [src/inet/linklayer/mrp/Mrp.h:27-246](), [src/inet/linklayer/mrp/MrpInterconnection.h:22-133](), [src/inet/linklayer/mrp/MrpRelay.h:22-54](), [src/inet/linklayer/mrp/MrpMacForwardingTable.h:19-57](), [src/inet/linklayer/mrp/MrpInterfaceData.h:18-81]()

---

## Frame Processing Flow

### Packet Reception Flow

```mermaid
graph TB
    PHY["Physical Layer<br/>Ethernet MAC"]
    
    RELAY["MrpRelay<br/>handleLowerPacket()"]
    
    CHECK_MRP{"isMrpMulticast()?"}
    CHECK_REG{"Registered<br/>address?"}
    
    FDB_LOOKUP["getMrpForwardingInterfaces()"]
    INGRESS_CHK{"Ingress<br/>filtered?"}
    
    FWD_RING["Forward to ring ports<br/>per MRP FDB"]
    
    SEND_UP["sendUp() to<br/>Mrp module"]
    
    STD_FWD["Standard forwarding<br/>(unicast/broadcast)"]
    
    MRP_MODULE["Mrp module<br/>handleMrpPDU()"]
    
    PARSE["Parse PDU:<br/>version, TLV, common"]
    
    HANDLE{"TLV type?"}
    
    TEST_IND["testRingInd()<br/>Update ring state"]
    TOPO_IND["topologyChangeInd()<br/>Clear FDB"]
    LINK_IND["linkChangeInd()<br/>Trigger manager"]
    
    PHY --> RELAY
    RELAY --> CHECK_MRP
    
    CHECK_MRP -->|Yes| CHECK_REG
    CHECK_MRP -->|No| STD_FWD
    
    CHECK_REG -->|Yes| FDB_LOOKUP
    CHECK_REG -->|No| STD_FWD
    
    FDB_LOOKUP --> INGRESS_CHK
    INGRESS_CHK -->|Not filtered| FWD_RING
    INGRESS_CHK -->|Filtered| SEND_UP
    
    FWD_RING --> SEND_UP
    SEND_UP --> MRP_MODULE
    
    MRP_MODULE --> PARSE
    PARSE --> HANDLE
    
    HANDLE -->|TEST| TEST_IND
    HANDLE -->|TOPOLOGYCHANGE| TOPO_IND
    HANDLE -->|LINKUP/LINKDOWN| LINK_IND
```

### Reception Logic

1. **MrpRelay receives frame** [src/inet/linklayer/mrp/MrpRelay.cc:50-205]()
   - Checks if destination is MRP multicast via `isMrpMulticast()` [src/inet/linklayer/mrp/MrpRelay.cc:225-232]()
   - If MRP multicast:
     - Looks up forwarding interfaces in `MrpMacForwardingTable`
     - Checks ingress filter to prevent loops
     - Forwards to appropriate ring ports
     - Delivers to `Mrp` module if registered

2. **Mrp module processes PDU** [src/inet/linklayer/mrp/Mrp.cc:490-730]()
   - Extracts `MrpVersion` [src/inet/linklayer/mrp/Mrp.cc:502]()
   - Extracts first TLV header [src/inet/linklayer/mrp/Mrp.cc:504]()
   - Extracts `MrpCommon` with sequence ID and UUID [src/inet/linklayer/mrp/Mrp.cc:506-512]()
   - Verifies UUID matches ring domain ID [src/inet/linklayer/mrp/Mrp.cc:509-511]()
   - Dispatches to appropriate handler based on TLV type

3. **Handler processes frame**
   - **TEST**: Calls `testRingInd()` [src/inet/linklayer/mrp/Mrp.cc:1315-1370]() to update state
   - **TOPOLOGYCHANGE**: Calls `topologyChangeInd()` [src/inet/linklayer/mrp/Mrp.cc:1661-1706]() to clear FDB
   - **LINKUP/LINKDOWN**: Calls `linkChangeInd()` [src/inet/linklayer/mrp/Mrp.cc:1708-1727]() to notify manager

**Sources:** [src/inet/linklayer/mrp/MrpRelay.cc:50-205](), [src/inet/linklayer/mrp/Mrp.cc:490-730](), [src/inet/linklayer/mrp/Mrp.cc:1315-1370]()

---

## Ring Interconnection

### Interconnection Topology

```mermaid
graph TB
    subgraph "Ring 1 (uuid0=111, uuid1=111)"
        MRM1["MRM<br/>node3"]
        MRC1a["MRC<br/>node1"]
        MIC1["MIC<br/>node0"]
        MIC2["MIC<br/>node2"]
    end
    
    subgraph "Ring 2 (uuid0=222, uuid1=222)"
        MRM2["MRM<br/>node5"]
        MRC2a["MRC<br/>node7"]
        MIM["MIM<br/>node4"]
        MIC3["MIC<br/>node6"]
    end
    
    MRM1 --> MRC1a
    MRC1a --> MIC1
    MIC1 --> MIC2
    MIC2 --> MRM1
    
    MRM2 --> MRC2a
    MRC2a --> MIM
    MIM --> MIC3
    MIC3 --> MRM2
    
    MIC1 -.->|"Interconnection<br/>link"| MIM
    MIC2 -.->|"Interconnection<br/>link"| MIC3
```

### Interconnection Roles

The `MrpInterconnection` module adds two roles [src/inet/linklayer/mrp/MrpInterconnection.h:39-42]():

| Role | Enum | Description |
|------|------|-------------|
| **MIM** | `INTERCONNECTION_MANAGER` | Monitors interconnection via InTest or InLinkStatusPoll |
| **MIC** | `INTERCONNECTION_CLIENT` | Forwards interconnection frames, reports status |

### Check Modes

Interconnection integrity can be verified using two modes [src/inet/linklayer/mrp/MrpInterconnection.ned:70-80]():

- **RC (Ring Check)**: MIM sends `MrpInTest` frames periodically, similar to regular ring test
- **LC (Link Check)**: Uses IEEE 802.1Q CFM CCM messages to detect link failures
- **RC_AND_LC**: Both methods enabled (not recommended)

### Interconnection PDU Processing

The interconnection handler methods [src/inet/linklayer/mrp/MrpInterconnection.cc:471-862]():

- `interconnTestInd()`: Process InTest frame from MIM
- `interconnTopologyChangeInd()`: Process interconnection topology change
- `interconnLinkChangeInd()`: Process link state change in interconnection
- `interconnLinkStatusPollInd()`: Process status poll from MIM

Interconnection frames use a separate `interconnectionID` parameter to distinguish between multiple interconnection setups.

**Sources:** [src/inet/linklayer/mrp/MrpInterconnection.h:22-133](), [src/inet/linklayer/mrp/MrpInterconnection.cc:471-862](), [src/inet/linklayer/mrp/MrpInterconnection.ned:1-103]()

---

## Continuity Check Messages (CCM)

MRP optionally uses IEEE 802.1Q CFM Continuity Check Messages for link monitoring [src/inet/linklayer/mrp/Mrp.ned:111-118]().

### CCM Configuration

- Enable per ring port via `enableLinkCheckOnRing` parameter [src/inet/linklayer/mrp/Mrp.ned:115]()
- Set interval via `ccmInterval` (3.3ms or 10ms) [src/inet/linklayer/mrp/Mrp.ned:118]()
- Each port sends CCM with unique endpoint identifier
- If CCM not received within 3.5 × interval, link is declared down

### CCM Initialization

The `startContinuityCheck()` method [src/inet/linklayer/mrp/Mrp.cc:201-224]():
- Iterates through all Ethernet interfaces
- For interfaces with CCM enabled:
  - Sets CFM name based on interface MAC address
  - Calls `setupContinuityCheck()` to create initial CCM
  - Schedules `ContinuityCheckTimer` for periodic transmission

### CCM Processing

When a CCM is received [src/inet/linklayer/mrp/Mrp.cc:732-759]():
- Extracts `CfmContinuityCheckMessage` [src/inet/linklayer/mrp/Mrp.cc:740]()
- Compares endpoint identifiers to detect peer
- Updates `nextUpdate` time to current time + 3.5 × interval
- Calls `mauTypeChangeInd()` with `LinkState::UP` [src/inet/linklayer/mrp/Mrp.cc:757]()

If no CCM received before `nextUpdate`, `handleContinuityCheckTimer()` declares link down [src/inet/linklayer/mrp/Mrp.cc:813-828]().

**Sources:** [src/inet/linklayer/mrp/Mrp.cc:201-224](), [src/inet/linklayer/mrp/Mrp.cc:732-759](), [src/inet/linklayer/mrp/Mrp.cc:813-828]()

---

## Configuration Parameters

### Basic Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `mrpRole` | string | "disabled" | Node role: "disabled", "MRC", "MRM", "MRA" |
| `ringPort1` | int | 0 | Interface index of primary ring port |
| `ringPort2` | int | 1 | Interface index of secondary ring port |
| `uuid0` | int | - | Ring UUID (64-bit, part 1) |
| `uuid1` | int | - | Ring UUID (64-bit, part 2) |
| `timingProfile` | int (ms) | 500ms | Maximum recovery time: 10, 30, 200, or 500ms |

### Advanced Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `enableLinkCheckOnRing` | bool | false | Enable CCM link monitoring on ring ports |
| `ccmInterval` | double (s) | 10ms | CCM transmission interval (3.3ms or 10ms) |
| `mrpPriority` | int | 0xA000 | Manager priority for MRA election |
| `nonblockingMrcSupported` | bool | true | MRM supports non-blocking MRCs |
| `reactOnLinkChange` | bool | true | MRM reacts to client link change frames |
| `linkDetectionDelay` | double (s) | truncnormal(385ms,325ms) | Simulated link down detection delay |
| `processingDelay` | double (s) | truncnormal(100µs,80µs) | PDU processing delay |

### Module References

| Parameter | Description |
|-----------|-------------|
| `interfaceTableModule` | Path to `IInterfaceTable` module |
| `macTableModule` | Path to `MrpMacForwardingTable` module |
| `mrpRelayModule` | Path to `MrpRelay` module |

**Sources:** [src/inet/linklayer/mrp/Mrp.ned:73-156](), [examples/mrp/omnetpp.ini:1-140]()

---

## Configuration Example

### Small Ring Configuration

```ini
[General]
sim-time-limit = 3s
**.mrp.uuid0 = 333
**.mrp.uuid1 = 999
**.mrp.timingProfile = 200ms
**.mrp.ccmInterval = 10ms

[SmallNetwork]
network = Mrp4
*.node0.mrp.mrpRole = "MRM"
*.node[1..3].mrp.mrpRole = "MRC"
**.mrp.enableLinkCheckOnRing = false
```

### Automanager Configuration

```ini
[SmallNetworkMRA]
network = Mrp4
*.node*.mrp.mrpRole = "MRA"
*.node0.mrp.mrpPriority = 0x9000  # MRAHIGHEST
*.node1.mrp.mrpPriority = 0xA000  # MRADEFAULT
*.node2.mrp.mrpPriority = 0xA000  # MRADEFAULT
*.node3.mrp.mrpPriority = 0xFFFF  # MRALOWEST
```

### Interconnection Configuration

```ini
[MediumNetworkLC]
network = Mrp8
*.node{0,2,4,6}.mrp.typename = "MrpInterconnection"
*.node0.mrp.interconnectionRole = "MIM"
*.node{2,4,6}.mrp.interconnectionRole = "MIC"
*.node0.mrp.interconnectionPort = 2
*.node*.mrp.interconnectionCheckMode = "LC"
*.node{0..3}.mrp.uuid0 = 111
*.node{0..3}.mrp.uuid1 = 111
*.node{4..7}.mrp.uuid0 = 222
*.node{4..7}.mrp.uuid1 = 222
```

**Sources:** [examples/mrp/omnetpp.ini:19-125]()

---

## Testing and Validation

### Fingerprint Tests

The MRP implementation is validated with 124 fingerprint tests [tests/fingerprint/mrp.csv:1-125]():

| Configuration | Runs | Tests |
|---------------|------|-------|
| SmallNetwork | 16 | Basic 4-node ring with MRM/MRC |
| SmallNetworkMRA | 16 | 4-node ring with automanager |
| SmallNetworkWithTraffic | 16 | 4-node ring with data traffic |
| MediumNetworkLC | 6 | 8-node interconnected rings (Link Check) |
| MediumNetworkRC | 6 | 8-node interconnected rings (Ring Check) |
| LargeNetwork | 16 | 50-node ring |
| LargeNetworkWithTraffic | 16 | 50-node ring with data traffic |

Each test includes multiple parameter combinations:
- Timing profiles: 10ms, 30ms, 200ms, 500ms
- CCM intervals: 3.3ms, 10ms
- Link check enabled/disabled
- Different failure scenarios

### Failure Scenarios

The `scripts.xml` defines failure scenarios [examples/mrp/scripts.xml:1-50]():

1. **SmallNetwork-disconnect**: Disconnects `node2.ethg[1]` at t=1s, reconnects at t=2s
2. **SmallNetwork-faulty-link**: Sets packet error rate to 99.9% at t=1s, clears at t=2s
3. **MediumNetwork-disconnect**: Tests multiple link failures in interconnected rings
4. **LargeNetwork-disconnect**: Tests failure in 50-node ring

**Sources:** [tests/fingerprint/mrp.csv:1-125](), [examples/mrp/scripts.xml:1-50]()

---

## Module Hierarchy

### MrpSwitch Node

```mermaid
graph TB
    EthernetSwitch["EthernetSwitch"]
    MrpSwitch["MrpSwitch<br/>hasMrp = true"]
    
    subgraph "Internal Modules"
        MRP["mrp: Mrp"]
        RELAY["relay: MrpRelay"]
        MACTABLE["macTable: MrpMacForwardingTable"]
        IFT["interfaceTable"]
        ETH["eth[]: EthernetInterface"]
    end
    
    EthernetSwitch --> MrpSwitch
    MrpSwitch --> MRP
    MrpSwitch --> RELAY
    MrpSwitch --> MACTABLE
    MrpSwitch --> IFT
    MrpSwitch --> ETH
    
    MRP -.->|"relayOut/relayIn"| RELAY
    MRP -.->|"reads/writes"| IFT
    MRP -.->|"uses"| MACTABLE
    RELAY -.->|"uses"| MACTABLE
    RELAY -.->|"lowerLayerOut/In"| ETH
```

The `MrpSwitch` extends `EthernetSwitch` with `hasMrp = true` [src/inet/node/mrp/MrpSwitch.ned:20-24](). This enables:

- `mrp` module of type `Mrp` or `MrpInterconnection`
- `relay` module of type `MrpRelay`
- `macTable` module of type `MrpMacForwardingTable`

Connection paths:
- ETH gates → `MrpRelay.lowerLayerIn/Out`
- `MrpRelay.upperLayerOut` → `Mrp.relayIn`
- `Mrp.relayOut` → `MrpRelay.upperLayerIn`

**Sources:** [src/inet/node/mrp/MrpSwitch.ned:1-25](), [examples/mrp/MrpNetworks.ned:1-157]()

---

