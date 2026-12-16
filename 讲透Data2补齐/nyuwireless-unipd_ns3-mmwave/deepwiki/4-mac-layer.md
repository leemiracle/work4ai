<!-- source: DeepWiki mcp.deepwiki.com · repo nyuwireless-unipd/ns3-mmwave · page 4 MAC Layer · fetched 2026-11-22 -->

# MAC Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mmwave/model/mmwave-enb-mac.cc](src/mmwave/model/mmwave-enb-mac.cc)
- [src/mmwave/model/mmwave-enb-mac.h](src/mmwave/model/mmwave-enb-mac.h)
- [src/mmwave/model/mmwave-flex-tti-maxrate-mac-scheduler.h](src/mmwave/model/mmwave-flex-tti-maxrate-mac-scheduler.h)
- [src/mmwave/model/mmwave-flex-tti-pf-mac-scheduler.h](src/mmwave/model/mmwave-flex-tti-pf-mac-scheduler.h)
- [src/mmwave/model/mmwave-mac-pdu-header.cc](src/mmwave/model/mmwave-mac-pdu-header.cc)
- [src/mmwave/model/mmwave-mac-pdu-header.h](src/mmwave/model/mmwave-mac-pdu-header.h)
- [src/mmwave/model/mmwave-mac-sched-sap.h](src/mmwave/model/mmwave-mac-sched-sap.h)
- [src/mmwave/model/mmwave-phy-sap.h](src/mmwave/model/mmwave-phy-sap.h)
- [src/mmwave/model/mmwave-ue-mac.cc](src/mmwave/model/mmwave-ue-mac.cc)
- [src/mmwave/model/mmwave-ue-mac.h](src/mmwave/model/mmwave-ue-mac.h)

</details>



The Medium Access Control (MAC) layer in the ns3-mmwave module is responsible for managing access to the shared wireless medium, handling data transmissions between User Equipment (UE) and evolved NodeB (eNB) entities, and implementing resource allocation mechanisms. It serves as a critical component in the protocol stack, positioned between the Radio Link Control (RLC) layer and the Physical (PHY) layer.

For information about the RLC layer, see [RLC Layer](#5), and for the PHY layer details, see [PHY Layer](#3).

## MAC Layer Architecture

The MAC layer in the ns3-mmwave module follows a design pattern aligned with 3GPP specifications, with separate implementations for the UE and eNB sides:

```mermaid
graph TB
    subgraph "MAC Layer Components"
        UeMac["MmWaveUeMac"]
        EnbMac["MmWaveEnbMac"]
        MacPdu["MmWaveMacPduHeader"]
        Sched["MAC Schedulers"]
        
        subgraph "Schedulers"
            PfSched["MmWaveFlexTtiPfMacScheduler<br>(Proportional Fair)"]
            MaxRateSched["MmWaveFlexTtiMaxRateMacScheduler<br>(Maximum Rate)"]
            MaxWeightSched["MmWaveFlexTtiMaxWeightMacScheduler<br>(Maximum Weight)"]
        end
    end
    
    UeMac <--> MacPdu
    EnbMac <--> MacPdu
    EnbMac <--> Sched
    Sched --- PfSched
    Sched --- MaxRateSched
    Sched --- MaxWeightSched
    
    RLC["RLC Layer"] <--> UeMac
    RLC <--> EnbMac
    UeMac <--> PHY["PHY Layer"]
    EnbMac <--> PHY
```

Sources: [src/mmwave/model/mmwave-ue-mac.h](), [src/mmwave/model/mmwave-enb-mac.h](), [src/mmwave/model/mmwave-mac-pdu-header.h]()

### Key Components

1. **UE MAC (`MmWaveUeMac`)**: Manages MAC layer functionality on the UE side
2. **eNB MAC (`MmWaveEnbMac`)**: Manages MAC layer functionality on the base station side
3. **MAC PDU Header (`MmWaveMacPduHeader`)**: Defines the structure of MAC Protocol Data Units
4. **MAC Schedulers**: Multiple scheduling algorithms for resource allocation:
   - Proportional Fair scheduler
   - Maximum Rate scheduler
   - Maximum Weight scheduler

## Service Access Points (SAPs)

The MAC layer communicates with other layers through Service Access Points (SAPs), which are interface abstractions:

```mermaid
graph TB
    subgraph "MAC Layer SAP Interfaces"
        UeMac["MmWaveUeMac"]
        EnbMac["MmWaveEnbMac"]
        
        UeMac_PHY["MmWaveUePhySapUser/<br>MmWavePhySapProvider"]
        UeMac_RLC["LteMacSapProvider/<br>LteMacSapUser"]
        UeMac_RRC["LteUeCmacSapProvider/<br>LteUeCmacSapUser"]
        
        EnbMac_PHY["MmWaveEnbPhySapUser/<br>MmWavePhySapProvider"]
        EnbMac_RLC["LteMacSapProvider/<br>LteMacSapUser"]
        EnbMac_RRC["LteEnbCmacSapProvider/<br>LteEnbCmacSapUser"]
        EnbMac_SCHED["MmWaveMacSchedSapUser/<br>MmWaveMacSchedSapProvider"]
    end
    
    UeMac --- UeMac_PHY
    UeMac --- UeMac_RLC
    UeMac --- UeMac_RRC
    
    EnbMac --- EnbMac_PHY
    EnbMac --- EnbMac_RLC
    EnbMac --- EnbMac_RRC
    EnbMac --- EnbMac_SCHED
    
    UeMac_PHY --- PHY["PHY Layer"]
    UeMac_RLC --- RLC["RLC Layer"]
    UeMac_RRC --- RRC["RRC Layer"]
    
    EnbMac_PHY --- PHY
    EnbMac_RLC --- RLC
    EnbMac_RRC --- RRC
    EnbMac_SCHED --- SCHED["MAC Schedulers"]
```

Sources: [src/mmwave/model/mmwave-phy-sap.h](), [src/mmwave/model/mmwave-ue-mac.h:46-94](), [src/mmwave/model/mmwave-enb-mac.h:62-147]()

## MAC Protocol Data Units (PDUs)

The MAC PDU is the basic data unit exchanged between MAC entities. It consists of a header and payload:

```mermaid
graph TB
    subgraph "MAC PDU Structure"
        MacPdu["MAC PDU"]
        Header["MAC Header"]
        Payload["MAC Payload (Data from Logical Channels)"]
        
        subgraph "MAC Header Details"
            Subheader1["MAC Subheader 1:<br>LCID, E, F, Size"]
            Subheader2["MAC Subheader 2:<br>LCID, E, F, Size"]
            SubheaderN["MAC Subheader N:<br>LCID, E, F, Size"]
        end
    end
    
    MacPdu --- Header
    MacPdu --- Payload
    Header --- Subheader1
    Header --- Subheader2
    Header --- SubheaderN
    
    Subheader1 -.-> LC1["Logical Channel 1 Data"]
    Subheader2 -.-> LC2["Logical Channel 2 Data"]
    SubheaderN -.-> LCN["Logical Channel N Data"]
    
    LC1 --- Payload
    LC2 --- Payload
    LCN --- Payload
```

Sources: [src/mmwave/model/mmwave-mac-pdu-header.h:42-70](), [src/mmwave/model/mmwave-mac-pdu-header.cc:61-173]()

### MAC Subheader Format

Each MAC subheader contains:
- **LCID (Logical Channel ID)**: 5 bits, identifies the logical channel
- **E (Extension bit)**: 1 bit, set to 1 if another subheader follows
- **F (Format bit)**: 1 bit, indicates the size field length
- **Size**: 7 or 15 bits, indicates the size of the corresponding MAC SDU

The MAC subheader is implemented in the `MacSubheader` class, which stores the LCID and size for a logical channel.

## UE MAC

The `MmWaveUeMac` class handles MAC layer functions on the UE side:

```mermaid
graph TB
    subgraph "MmWaveUeMac"
        DataStructs["Data Structures"]
        Functions["Key Functions"]
    end
    
    DataStructs --- BSR["m_ulBsrReceived:<br>Buffer Status by LC"]
    DataStructs --- HARQ["m_miUlHarqProcessesPacket:<br>HARQ Processes"]
    DataStructs --- LCMap["m_lcInfoMap:<br>Logical Channel Info"]
    DataStructs --- MacPDUMap["m_macPduMap:<br>MAC PDU Information"]
    
    Functions --- SlotInd["DoSlotIndication:<br>Handle slot timing"]
    Functions --- RxPdu["DoReceivePhyPdu:<br>Process received PDUs"]
    Functions --- TxPdu["DoTransmitPdu:<br>Transmit PDUs"]
    Functions --- ReportBSR["DoReportBufferStatus:<br>Record buffer status"]
    Functions --- SendBSR["SendReportBufferStatus:<br>Send BSR to eNB"]
    Functions --- RxCtrlMsg["DoReceiveControlMessage:<br>Process control messages"]
```

Sources: [src/mmwave/model/mmwave-ue-mac.h:52-185](), [src/mmwave/model/mmwave-ue-mac.cc:245-276]()

### Key Responsibilities

1. **Uplink Data Transmission**: 
   - Receive data from RLC
   - Build MAC PDUs
   - Transmit to PHY layer

2. **Downlink Data Reception**:
   - Receive PDUs from PHY
   - Demultiplex logical channels
   - Forward data to RLC

3. **Buffer Status Reporting**:
   - Collect buffer status from RLC
   - Generate and send BSRs to eNB

4. **HARQ Management**:
   - Maintain uplink HARQ processes
   - Handle retransmissions

### Key Functions

| Function | Description | Location |
|----------|-------------|----------|
| `DoSlotIndication` | Processes the current slot timing, refreshes HARQ processes, sends BSRs if needed | [src/mmwave/model/mmwave-ue-mac.cc:510-529]() |
| `DoReceivePhyPdu` | Processes received PDUs, demultiplexes logical channels | [src/mmwave/model/mmwave-ue-mac.cc:532-602]() |
| `DoTransmitPdu` | Handles PDU transmission from RLC to PHY | [src/mmwave/model/mmwave-ue-mac.cc:313-377]() |
| `DoReportBufferStatus` | Updates buffer status for logical channels | [src/mmwave/model/mmwave-ue-mac.cc:379-408]() |
| `SendReportBufferStatus` | Generates and sends BSR to eNB | [src/mmwave/model/mmwave-ue-mac.cc:410-471]() |
| `DoReceiveControlMessage` | Processes control messages from eNB | [src/mmwave/model/mmwave-ue-mac.cc:674-756]() |

## eNB MAC

The `MmWaveEnbMac` class handles MAC layer functions on the base station side:

```mermaid
graph TB
    subgraph "MmWaveEnbMac"
        DataStructs["Data Structures"]
        Functions["Key Functions"]
    end
    
    DataStructs --- DlCqi["m_dlCqiReceived:<br>Downlink CQI Reports"]
    DataStructs --- UlCqi["m_ulCqiReceived:<br>Uplink CQI Information"]
    DataStructs --- UlCe["m_ulCeReceived:<br>Uplink Control Elements"]
    DataStructs --- HarqDl["m_miDlHarqProcessesPackets:<br>DL HARQ Processes"]
    DataStructs --- RlcMap["m_rlcAttached:<br>RLC Entities Map"]
    
    Functions --- SlotInd["DoSlotIndication:<br>Slot timing and scheduling"]
    Functions --- RxPdu["DoReceivePhyPdu:<br>Process received PDUs"]
    Functions --- TxPdu["DoTransmitPdu:<br>Transmit PDUs"]
    Functions --- RxCtrlMsg["DoReceiveControlMessage:<br>Process control messages"]
    Functions --- SchedInd["DoSchedConfigIndication:<br>Process scheduler decisions"]
    Functions --- UlCqiReport["DoUlCqiReport:<br>Process UL CQI reports"]
```

Sources: [src/mmwave/model/mmwave-enb-mac.h:62-302](), [src/mmwave/model/mmwave-enb-mac.cc:384-399]()

### Key Responsibilities

1. **Scheduling Coordination**:
   - Interface with MAC schedulers
   - Process resource allocation decisions

2. **Downlink Data Transmission**:
   - Build and transmit MAC PDUs
   - Manage downlink HARQ processes

3. **Uplink Data Reception**:
   - Receive and process UL data
   - Forward to appropriate RLC entities

4. **Control Information Processing**:
   - Process UL/DL CQI reports
   - Handle Buffer Status Reports
   - Process HARQ feedback

### Key Functions

| Function | Description | Location |
|----------|-------------|----------|
| `DoSlotIndication` | Processes slot timing, forwards status to scheduler, handles allocations | [src/mmwave/model/mmwave-enb-mac.cc:468-598]() |
| `DoReceivePhyPdu` | Processes received PDUs from UEs | [src/mmwave/model/mmwave-enb-mac.cc:628-687]() |
| `DoTransmitPdu` | Handles PDU transmission to PHY | [src/mmwave/model/mmwave-enb-mac.cc:899-924]() |
| `DoReceiveControlMessage` | Processes control messages (CQI, BSR, HARQ) | [src/mmwave/model/mmwave-enb-mac.cc:756-797]() |
| `DoDlHarqFeedback` | Processes downlink HARQ feedback | [src/mmwave/model/mmwave-enb-mac.cc:830-870]() |
| `DoUlCqiReport` | Processes uplink channel quality reports | [src/mmwave/model/mmwave-enb-mac.cc:738-754]() |

## MAC Schedulers

The ns3-mmwave module implements several scheduler types that determine how radio resources are allocated to UEs:

```mermaid
graph TB
    subgraph "MAC Scheduler Hierarchy"
        Base["MmWaveMacScheduler<br>(Abstract Base Class)"]
        FlexTti["MmWaveFlexTtiMacScheduler<br>(Flexible TTI Base)"]
        PF["MmWaveFlexTtiPfMacScheduler<br>(Proportional Fair)"]
        MaxRate["MmWaveFlexTtiMaxRateMacScheduler<br>(Maximum Rate)"]
        MaxWeight["MmWaveFlexTtiMaxWeightMacScheduler<br>(Maximum Weight)"]
    end
    
    Base --> FlexTti
    FlexTti --> PF
    FlexTti --> MaxRate
    FlexTti --> MaxWeight
    
    EnbMac["MmWaveEnbMac"] <-->|"MmWaveMacSchedSapUser/<br>MmWaveMacSchedSapProvider"| Base
```

Sources: [src/mmwave/model/mmwave-flex-tti-pf-mac-scheduler.h:28-448](), [src/mmwave/model/mmwave-flex-tti-maxrate-mac-scheduler.h:28-448]()

### Scheduler Types

1. **Proportional Fair (PF) Scheduler**
   - Balances throughput and fairness
   - Prioritizes UEs based on ratio: current rate / average rate
   - Implemented in `MmWaveFlexTtiPfMacScheduler`
   - Comparison function: `CompareUeWeightsPf` [src/mmwave/model/mmwave-flex-tti-pf-mac-scheduler.h:212-219]()

2. **Maximum Rate Scheduler**
   - Maximizes system throughput without fairness considerations
   - Prioritizes UEs with best channel conditions
   - Implemented in `MmWaveFlexTtiMaxRateMacScheduler`
   - Comparison function: `CompareUeWeightsMaxRate` [src/mmwave/model/mmwave-flex-tti-maxrate-mac-scheduler.h:212-217]()

3. **Maximum Weight Scheduler**
   - Uses customizable weight functions for prioritization
   - Flexible optimization criteria
   - Implemented in `MmWaveFlexTtiMaxWeightMacScheduler`

### Scheduler Operation

The scheduler operation consists of two main phases:

1. **Configuration Phase (CSCHED)**
   - Cell configuration
   - UE addition/removal
   - Logical channel configuration

2. **Scheduling Phase (SCHED)**
   - Resource allocation for each slot
   - Handling of HARQ retransmissions
   - Processing of BSRs and CQI reports

The schedulers implement these phases through the `MmWaveMacCschedSapProvider` and `MmWaveMacSchedSapProvider` interfaces, which are used by the eNB MAC to request scheduling services.

## MAC Layer Procedures

### Buffer Status Reporting

Buffer Status Reports (BSRs) are essential for uplink scheduling:

1. **BSR Generation at UE**
   - UE tracks buffer status per logical channel
   - BSR is triggered periodically or when new data arrives
   - Implementation: `MmWaveUeMac::SendReportBufferStatus` [src/mmwave/model/mmwave-ue-mac.cc:410-471]()

2. **BSR Processing at eNB**
   - eNB receives BSR via control messages
   - Scheduler uses BSR information for UL resource allocation
   - Implementation: `MmWaveEnbMac::DoReceiveControlMessage` [src/mmwave/model/mmwave-enb-mac.cc:756-797]()

### HARQ Processes

Hybrid Automatic Repeat Request (HARQ) processes manage retransmissions:

1. **UE HARQ Operations**
   - UE maintains multiple uplink HARQ processes
   - Each process tracks packets and timers
   - Implementation: `MmWaveUeMac::RefreshHarqProcessesPacketBuffer` [src/mmwave/model/mmwave-ue-mac.cc:486-508]()

2. **eNB HARQ Operations**
   - eNB maintains multiple downlink HARQ processes per UE
   - Processes HARQ feedback (ACK/NACK)
   - Implementation: `MmWaveEnbMac::DoDlHarqFeedback` [src/mmwave/model/mmwave-enb-mac.cc:830-870]()

### Resource Allocation

Resource allocation occurs through a multi-step process:

1. **Scheduler Decision**
   - eNB MAC triggers scheduler via `SchedTriggerReq`
   - Scheduler creates allocation for both DL and UL
   - Output: `SlotAllocInfo` structure with DCI information

2. **Allocation Transmission**
   - eNB MAC sends control messages with allocation information
   - UEs receive DCI messages via `DoReceiveControlMessage`
   - UEs extract resource allocation for data transmission/reception

3. **Data Transmission**
   - UEs and eNB transmit data according to allocation
   - MAC PDUs are built and transmitted via `DoTransmitPdu`

Sources: [src/mmwave/model/mmwave-enb-mac.cc:468-598](), [src/mmwave/model/mmwave-ue-mac.cc:674-756]()

## MAC Control Elements

MAC Control Elements (CEs) are special MAC PDUs used for control purposes:

| Control Element | Purpose | Implementation |
|-----------------|---------|----------------|
| Buffer Status Report (BSR) | Report UE buffer status | `MacCeElement::BSR` |
| Power Headroom Report (PHR) | Report UE power headroom | Limited implementation |
| C-RNTI | UE identification | Used in various MAC procedures |

Sources: [src/mmwave/model/mmwave-ue-mac.cc:426-462](), [src/mmwave/model/mmwave-enb-mac.cc:774-786]()

## Conclusion

The MAC layer in the ns3-mmwave module provides a comprehensive framework for mmWave communications, implementing key 5G NR MAC features like flexible scheduling, efficient buffer status reporting, and HARQ processes. The separation between UE and eNB MAC entities, along with multiple scheduler options, allows for realistic simulation of mmWave networks with different optimization goals.

Sources: [src/mmwave/model/mmwave-ue-mac.h](), [src/mmwave/model/mmwave-enb-mac.h](), [src/mmwave/model/mmwave-mac-pdu-header.h](), [src/mmwave/model/mmwave-phy-sap.h](), [src/mmwave/model/mmwave-mac-sched-sap.h]()

---

