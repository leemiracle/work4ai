<!-- source: DeepWiki mcp.deepwiki.com · repo nyuwireless-unipd/ns3-mmwave · page 6 RRC Layer · fetched 2026-11-22 -->

# RRC Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lte/model/lte-enb-rrc.cc](src/lte/model/lte-enb-rrc.cc)
- [src/lte/model/lte-enb-rrc.h](src/lte/model/lte-enb-rrc.h)
- [src/lte/model/lte-ue-rrc.cc](src/lte/model/lte-ue-rrc.cc)
- [src/lte/model/lte-ue-rrc.h](src/lte/model/lte-ue-rrc.h)
- [src/mmwave/model/mmwave-lte-rrc-protocol-real.cc](src/mmwave/model/mmwave-lte-rrc-protocol-real.cc)
- [src/mmwave/model/mmwave-rrc-protocol-ideal.h](src/mmwave/model/mmwave-rrc-protocol-ideal.h)

</details>



The Radio Resource Control (RRC) layer is responsible for managing radio resources and controlling the connection between User Equipment (UE) and evolved NodeB (eNB) in both LTE and mmWave networks. It handles connection establishment, radio bearer configuration, mobility management, and measurement reporting capabilities. This page documents the implementation of the RRC layer in the ns3-mmwave module.

For information about radio bearers handling, see [RLC Layer](#5) since it works closely with RRC to establish and maintain data paths.

## Overview of RRC Layer Architecture

The RRC layer implementation in the ns3-mmwave module extends the LTE RRC implementation with specific features for mmWave support. It includes several key components:

```mermaid
graph TB
    subgraph "UE Side"
        LteUeRrc["LteUeRrc"]
        UeRrcSapProvider["LteUeRrcSapProvider"]
        UeRrcSapUser["LteUeRrcSapUser"]
        RrcProtocol["MmWaveLteUeRrcProtocolReal/\nMmWaveUeRrcProtocolIdeal"]
        
        LteUeRrc --> UeRrcSapProvider
        RrcProtocol --> UeRrcSapUser
        LteUeRrc <--> RrcProtocol
    end

    subgraph "eNB Side"
        LteEnbRrc["LteEnbRrc"]
        UeManager["UeManager"]
        EnbRrcSapProvider["LteEnbRrcSapProvider"]
        EnbRrcSapUser["LteEnbRrcSapUser"]
        EnbRrcProtocol["MmWaveLteEnbRrcProtocolReal/\nMmWaveEnbRrcProtocolIdeal"]
        
        LteEnbRrc --> EnbRrcSapProvider
        EnbRrcProtocol --> EnbRrcSapUser
        LteEnbRrc <--> UeManager
        LteEnbRrc <--> EnbRrcProtocol
    end

    RrcProtocol <--> EnbRrcProtocol
```

Sources: [src/lte/model/lte-enb-rrc.h:711-1156](), [src/lte/model/lte-ue-rrc.h:89-835](), [src/mmwave/model/mmwave-lte-rrc-protocol-real.cc:49-843](), [src/mmwave/model/mmwave-rrc-protocol-ideal.h:59-153]()

## RRC Components

### UE RRC (`LteUeRrc`)

The `LteUeRrc` class implements the RRC layer functionality on the UE side. It manages the UE's RRC state, processes messages from the eNB, and handles procedures such as cell selection, RRC connection establishment, measurement reporting, and handovers.

Key responsibilities include:
- Managing the UE RRC state machine
- Processing system information messages
- Handling connection setup and reconfiguration
- Configuring measurements and sending reports
- Supporting multi-connectivity between LTE and mmWave networks

Sources: [src/lte/model/lte-ue-rrc.cc:134-305](), [src/lte/model/lte-ue-rrc.h:111-127]()

### eNB RRC (`LteEnbRrc`) and UE Manager

The `LteEnbRrc` class implements the RRC layer functionality on the eNB side. It maintains a collection of `UeManager` instances, each handling the RRC context of a connected UE.

The `UeManager` class is a key component that:
- Manages the RRC state for a single UE from the eNB's perspective
- Handles radio bearer setup and release
- Controls RRC connection reconfiguration
- Prepares and executes handovers
- Supports dual connectivity features

Sources: [src/lte/model/lte-enb-rrc.h:85-708](), [src/lte/model/lte-enb-rrc.cc:149-335]()

### RRC Protocol Implementation

The ns3-mmwave module provides two RRC protocol implementations:

1. **Real Protocol**: Implemented by `MmWaveLteUeRrcProtocolReal` and `MmWaveLteEnbRrcProtocolReal`, this version models actual message exchange including headers and transport over SRBs (Signaling Radio Bearers).

2. **Ideal Protocol**: Implemented by `MmWaveUeRrcProtocolIdeal` and `MmWaveEnbRrcProtocolIdeal`, this simplified implementation abstracts away transmission details for faster simulation.

Sources: [src/mmwave/model/mmwave-lte-rrc-protocol-real.cc:53-843](), [src/mmwave/model/mmwave-rrc-protocol-ideal.h:59-153]()

## RRC State Machines

### UE RRC States

The UE RRC implements a state machine that tracks the UE's connection status:

```mermaid
stateDiagram-v2
    [*] --> IDLE_START
    IDLE_START --> IDLE_CELL_SEARCH: StartCellSelection
    IDLE_CELL_SEARCH --> IDLE_WAIT_MIB_SIB1: CellFound
    IDLE_WAIT_MIB_SIB1 --> IDLE_CAMPED_NORMALLY: ProcessSystemInfo
    IDLE_CAMPED_NORMALLY --> IDLE_RANDOM_ACCESS: Connect
    IDLE_RANDOM_ACCESS --> IDLE_CONNECTING: RandomAccessSuccessful
    IDLE_CONNECTING --> CONNECTED_NORMALLY: ConnectionSetupComplete
    CONNECTED_NORMALLY --> CONNECTED_HANDOVER: HO_Command
    CONNECTED_HANDOVER --> CONNECTED_NORMALLY: HO_Complete
    CONNECTED_NORMALLY --> IDLE_START: ReleaseConnection
```

Sources: [src/lte/model/lte-ue-rrc.h:111-127](), [src/lte/model/lte-ue-rrc.cc:593-598]()

### UeManager States (eNB perspective)

The `UeManager` implements a state machine that tracks how the eNB views each UE:

```mermaid
stateDiagram-v2
    [*] --> INITIAL_RANDOM_ACCESS
    INITIAL_RANDOM_ACCESS --> CONNECTION_SETUP: RrcConnectionRequest
    CONNECTION_SETUP --> CONNECTED_NORMALLY: RrcConnectionSetupCompleted
    CONNECTED_NORMALLY --> CONNECTION_RECONFIGURATION: ScheduleRrcConnectionReconfiguration
    CONNECTION_RECONFIGURATION --> CONNECTED_NORMALLY: RrcConnectionReconfigurationCompleted
    CONNECTED_NORMALLY --> HANDOVER_PREPARATION: PrepareHandover
    HANDOVER_PREPARATION --> HANDOVER_LEAVING: HandoverCommand
    CONNECTED_NORMALLY --> PREPARE_MC_CONNECTION_RECONFIGURATION: PrepareMcSetup
    PREPARE_MC_CONNECTION_RECONFIGURATION --> MC_CONNECTION_RECONFIGURATION: MultiConnectivityConfig
    MC_CONNECTION_RECONFIGURATION --> CONNECTED_NORMALLY: McConnectionComplete
```

Sources: [src/lte/model/lte-enb-rrc.h:95-110](), [src/lte/model/lte-enb-rrc.cc:119-131](), [src/lte/model/lte-enb-rrc.cc:575-705]()

## Key RRC Procedures

### RRC Connection Establishment

The connection establishment procedure allows a UE to connect to an eNB:

```mermaid
sequenceDiagram
    participant UE as "UE (LteUeRrc)"
    participant Protocol as "RRC Protocol"
    participant eNB as "eNB (LteEnbRrc)" 
    
    Note over UE: IDLE_CAMPED_NORMALLY state
    UE->>Protocol: DoSendRrcConnectionRequest
    Protocol->>eNB: RecvRrcConnectionRequest
    Note over eNB: Create UeManager
    eNB->>Protocol: DoSendRrcConnectionSetup 
    Protocol->>UE: RecvRrcConnectionSetup
    Note over UE: Configure SRB1
    UE->>Protocol: DoSendRrcConnectionSetupCompleted
    Protocol->>eNB: RecvRrcConnectionSetupCompleted
    Note over UE: CONNECTED_NORMALLY state
    Note over eNB: UeManager in CONNECTED_NORMALLY state
```

Sources: [src/lte/model/lte-ue-rrc.cc:773-791](), [src/mmwave/model/mmwave-lte-rrc-protocol-real.cc:119-167](), [src/lte/model/lte-enb-rrc.cc:298-309]()

### RRC Connection Reconfiguration

Connection reconfiguration is a versatile procedure used to modify an existing connection for various purposes including:
- Radio bearer setup or modification
- Mobility control (handovers)
- Measurement configuration
- Secondary cell addition/removal

```mermaid
sequenceDiagram
    participant UE as "UE (LteUeRrc)"
    participant Protocol as "RRC Protocol"
    participant eNB as "eNB (LteEnbRrc)" 
    
    Note over eNB: UeManager builds RrcConnectionReconfiguration
    eNB->>Protocol: DoSendRrcConnectionReconfiguration
    Protocol->>UE: RecvRrcConnectionReconfiguration
    Note over UE: Apply RadioResourceConfigDedicated
    UE->>Protocol: DoSendRrcConnectionReconfigurationCompleted
    Protocol->>eNB: RecvRrcConnectionReconfigurationCompleted
```

Sources: [src/lte/model/lte-enb-rrc.cc:661-705](), [src/mmwave/model/mmwave-lte-rrc-protocol-real.cc:766-782](), [src/lte/model/lte-ue-rrc.cc:493-494]()

### Handover Procedure

The RRC layer manages handovers between cells, including both intra-RAT (within LTE or mmWave) and inter-RAT (between LTE and mmWave) handovers:

```mermaid
sequenceDiagram
    participant UE as "UE (LteUeRrc)"
    participant Source as "Source eNB"
    participant Target as "Target eNB"
    
    UE->>Source: MeasurementReport
    Source->>Target: X2 HandoverRequest
    Note over Target: Prepare resources
    Target->>Source: X2 HandoverRequestAck
    Source->>UE: RrcConnectionReconfiguration<br>(with MobilityControlInfo)
    Note over UE: CONNECTED_HANDOVER state
    Note over UE: Synchronize to target
    UE->>Target: RandomAccess
    Target->>UE: RandomAccessResponse
    UE->>Target: RrcConnectionReconfigurationCompleted
    Target->>Source: X2 UeContextRelease
```

Sources: [src/lte/model/lte-enb-rrc.cc:708-967](), [src/lte/model/lte-ue-rrc.cc:792-815]()

### Multi-Connectivity Support

The ns3-mmwave module implements dual connectivity between LTE and mmWave networks, allowing a UE to be simultaneously connected to both technologies:

```mermaid
sequenceDiagram
    participant UE as "UE (LteUeRrc)"
    participant LteENB as "LTE eNB"
    participant mmWaveENB as "mmWave eNB"
    
    Note over UE,LteENB: Initial LTE connection established
    LteENB->>UE: RrcConnectToMmWave (mmWaveCellId)
    Note over UE: SwitchLowerLayerProviders
    UE->>mmWaveENB: RrcConnectionRequest (isMc=true)
    mmWaveENB->>UE: RrcConnectionSetup
    UE->>mmWaveENB: RrcConnectionSetupCompleted
    UE->>LteENB: NotifySecondaryCellConnected
    Note over UE,LteENB,mmWaveENB: Dual connectivity established
```

Sources: [src/lte/model/lte-ue-rrc.cc:488-563](), [src/mmwave/model/mmwave-lte-rrc-protocol-real.cc:396-398](), [src/mmwave/model/mmwave-lte-rrc-protocol-real.cc:745-762]()

## RRC Message Formats and SAPs

The RRC layer uses well-defined Service Access Points (SAPs) to interface with other layers and components:

| SAP Interface | Purpose |
|---------------|---------|
| `LteUeRrcSapProvider`/`LteUeRrcSapUser` | Interface between UE RRC and UE RRC protocol |
| `LteEnbRrcSapProvider`/`LteEnbRrcSapUser` | Interface between eNB RRC and eNB RRC protocol |
| `LteUeCphySapUser`/`LteUeCphySapProvider` | Interface between UE RRC and UE PHY |
| `LteUeCmacSapUser`/`LteUeCmacSapProvider` | Interface between UE RRC and UE MAC |
| `LtePdcpSapUser`/`LtePdcpSapProvider` | Interface between RRC and PDCP |
| `LteAsSapProvider`/`LteAsSapUser` | Interface between RRC and upper layers (NAS) |

Key RRC messages include:
- `RrcConnectionRequest`
- `RrcConnectionSetup`
- `RrcConnectionSetupCompleted`
- `RrcConnectionReconfiguration`
- `RrcConnectionReconfigurationCompleted`
- `MeasurementReport`
- `RrcConnectionSwitch` (for multi-connectivity)
- `RrcConnectToMmWave` (for multi-connectivity)

Sources: [src/lte/model/lte-ue-rrc.h:226-250](), [src/lte/model/lte-ue-rrc.h:404-522](), [src/mmwave/model/mmwave-lte-rrc-protocol-real.cc:363-436]()

## Measurement Framework

The RRC layer includes a comprehensive measurement framework for mobility management:

```mermaid
graph TD
    subgraph "UE RRC"
        MeasConfig["MeasConfig"]
        MeasObject["MeasObject (cell to measure)"]
        ReportConfig["ReportConfig (when to report)"]
        MeasId["MeasId (links MeasObject and ReportConfig)"]
        
        MeasConfig --> MeasObject
        MeasConfig --> ReportConfig
        MeasConfig --> MeasId
        MeasId --> MeasObject
        MeasId --> ReportConfig
        
        Measurements["UE Measurements"]
        Filtering["Layer 3 Filtering"]
        Triggering["Measurement Report Triggering"]
        Report["Measurement Report"]
        
        Measurements --> Filtering
        Filtering --> Triggering
        Triggering --> Report
    end
    
    subgraph "eNB RRC"
        ConfigureUe["Configure UE Measurements"]
        ProcessReport["Process Measurement Reports"]
        MobilityDecisions["Mobility Decisions (HO)"]
        
        ConfigureUe --> MeasConfig
        Report --> ProcessReport
        ProcessReport --> MobilityDecisions
    end
```

Sources: [src/lte/model/lte-ue-rrc.cc:612-716](), [src/lte/model/lte-ue-rrc.h:558-706]()

## mmWave-Specific RRC Extensions

The ns3-mmwave module extends the LTE RRC implementation with:

1. **Inter-RAT Handover Support**: Handovers between LTE and mmWave cells
2. **Multi-Connectivity**: Simultaneous connection to LTE and mmWave
3. **Fast Switching**: Ability to quickly switch traffic between LTE and mmWave interfaces
4. **mmWave Cell Management**: Support for mmWave-specific cell configurations

Sources: [src/lte/model/lte-ue-rrc.cc:288-319](), [src/lte/model/lte-ue-rrc.cc:488-563]()

## Conclusion

The RRC layer in the ns3-mmwave module provides a comprehensive implementation of the Radio Resource Control functionality for both LTE and mmWave networks. It manages UE-eNB connections, handles radio bearer configuration, supports mobility through handovers, implements a measurement framework, and provides multi-connectivity capabilities between technologies.

The extensible design allows researchers to implement and test new algorithms and procedures, especially those related to mobility management, radio resource allocation, and multi-connectivity scenarios in mmWave networks.

---

