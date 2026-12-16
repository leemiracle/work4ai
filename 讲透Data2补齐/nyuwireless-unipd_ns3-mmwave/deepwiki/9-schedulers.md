<!-- source: DeepWiki mcp.deepwiki.com · repo nyuwireless-unipd/ns3-mmwave · page 9 Schedulers · fetched 2026-11-22 -->

# Schedulers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mmwave/model/mmwave-flex-tti-mac-scheduler.cc](src/mmwave/model/mmwave-flex-tti-mac-scheduler.cc)
- [src/mmwave/model/mmwave-flex-tti-mac-scheduler.h](src/mmwave/model/mmwave-flex-tti-mac-scheduler.h)
- [src/mmwave/model/mmwave-flex-tti-maxrate-mac-scheduler.cc](src/mmwave/model/mmwave-flex-tti-maxrate-mac-scheduler.cc)
- [src/mmwave/model/mmwave-flex-tti-maxrate-mac-scheduler.h](src/mmwave/model/mmwave-flex-tti-maxrate-mac-scheduler.h)
- [src/mmwave/model/mmwave-flex-tti-maxweight-mac-scheduler.cc](src/mmwave/model/mmwave-flex-tti-maxweight-mac-scheduler.cc)
- [src/mmwave/model/mmwave-flex-tti-maxweight-mac-scheduler.h](src/mmwave/model/mmwave-flex-tti-maxweight-mac-scheduler.h)
- [src/mmwave/model/mmwave-flex-tti-pf-mac-scheduler.cc](src/mmwave/model/mmwave-flex-tti-pf-mac-scheduler.cc)
- [src/mmwave/model/mmwave-flex-tti-pf-mac-scheduler.h](src/mmwave/model/mmwave-flex-tti-pf-mac-scheduler.h)
- [src/mmwave/model/mmwave-mac-pdu-header.cc](src/mmwave/model/mmwave-mac-pdu-header.cc)
- [src/mmwave/model/mmwave-mac-pdu-header.h](src/mmwave/model/mmwave-mac-pdu-header.h)
- [src/mmwave/model/mmwave-mac-sched-sap.h](src/mmwave/model/mmwave-mac-sched-sap.h)

</details>



The mmWave module provides a set of MAC layer schedulers that are responsible for allocating radio resources to user equipment (UE) for both uplink and downlink transmissions in mmWave networks. These schedulers implement different allocation strategies to balance performance metrics such as throughput, fairness, and latency based on various criteria including channel conditions, buffer status, and QoS requirements.

## Scheduler Architecture

The mmWave module implements a flexible TTI (Transmission Time Interval) based scheduling framework that allows for dynamic allocation of resources based on current network conditions and traffic demands.

```mermaid
classDiagram
    class MmWaveMacScheduler {
        <<abstract>>
        +SetMacSchedSapUser()
        +SetMacCschedSapUser()
        +GetMacSchedSapProvider()
        +GetMacCschedSapProvider()
        +ConfigureCommonParameters()
    }
    
    class MmWaveFlexTtiMacScheduler {
        -m_wbCqiRxed: map
        -m_ueUlCqi: map
        -m_ceBsrRxed: map
        -m_harqOn: bool
        -m_fixedTti: bool
        -m_symPerSlot: uint8_t
        +DoSchedTriggerReq()
        +DoSchedDlRlcBufferReq()
        +DoSchedUlMacCtrlInfoReq()
        +RefreshHarqProcesses()
        +UpdateDlHarqProcessId()
        +UpdateUlHarqProcessId()
    }
    
    class MmWaveFlexTtiPfMacScheduler {
        -m_timeWindow: double
        +DoSchedDlTriggerReq()
        +DoSchedUlTriggerReq()
        +CompareUeWeightsPf()
    }
    
    class MmWaveFlexTtiMaxRateMacScheduler {
        +DoSchedDlTriggerReq()
        +DoSchedUlTriggerReq()
        +CompareUeWeightsMaxRate()
    }
    
    class MmWaveFlexTtiMaxWeightMacScheduler {
        -m_algorithm: AlgType
        +DoSchedDlTriggerReq()
        +DoSchedUlTriggerReq()
        +CompareFlowWeightsEdf()
        +CompareFlowWeightsDeliveryDebt()
    }
    
    MmWaveMacScheduler <|-- MmWaveFlexTtiMacScheduler
    MmWaveFlexTtiMacScheduler <|-- MmWaveFlexTtiPfMacScheduler
    MmWaveFlexTtiMacScheduler <|-- MmWaveFlexTtiMaxRateMacScheduler
    MmWaveFlexTtiMacScheduler <|-- MmWaveFlexTtiMaxWeightMacScheduler
```

Sources: [src/mmwave/model/mmwave-flex-tti-mac-scheduler.h:46-347](), [src/mmwave/model/mmwave-flex-tti-pf-mac-scheduler.h:28-477](), [src/mmwave/model/mmwave-flex-tti-maxrate-mac-scheduler.h:28-405](), [src/mmwave/model/mmwave-flex-tti-maxweight-mac-scheduler.h:28-468]()

### Core Scheduler Components

The scheduler framework consists of several key components:

```mermaid
graph TB
    subgraph "Scheduler Framework"
        SF["MmWaveFlexTtiMacScheduler"] --> |base class for| PF["PF Scheduler"]
        SF --> |base class for| MR["Max Rate Scheduler"]
        SF --> |base class for| MW["Max Weight Scheduler"]
        
        SF --> SchedSAP["MAC Sched SAP"]
        SF --> CSchedSAP["MAC CSched SAP"]
        
        subgraph "Data Structures"
            UEInfo["UeSchedInfo"]
            FlowInfo["FlowStats"]
            HARQ["HARQ Processes"]
            CQI["CQI Management"]
        end
        
        SF --- UEInfo
        SF --- FlowInfo
        SF --- HARQ
        SF --- CQI
    end
    
    subgraph "External Interfaces"
        MAC["MmWave MAC Layer"]
        RLC["RLC Layer"]
        PHY["PHY Layer"]
    end
    
    MAC <--> SchedSAP
    MAC <--> CSchedSAP
    RLC --> MAC
    PHY --> MAC
```

Sources: [src/mmwave/model/mmwave-flex-tti-mac-scheduler.h:46-347](), [src/mmwave/model/mmwave-mac-sched-sap.h:42-121]()

### UE Scheduling Information Structure

Each scheduler maintains detailed information about UEs and their traffic flows. The `UeSchedInfo` structure contains crucial parameters:

```mermaid
classDiagram
    class UeSchedInfo {
        +m_rnti: uint16_t
        +m_dlMcs: uint8_t
        +m_ulMcs: uint8_t
        +m_maxDlSymbols: uint8_t
        +m_maxUlSymbols: uint8_t
        +m_dlSymbols: uint8_t
        +m_ulSymbols: uint8_t
        +m_dlSymbolsRetx: uint8_t
        +m_ulSymbolsRetx: uint8_t
        +m_dlTbSize: uint32_t
        +m_ulTbSize: uint32_t
        +m_dlAllocDone: bool
        +m_ulAllocDone: bool
        +m_flowStatsDl: vector~FlowStats~
        +m_flowStatsUl: vector~FlowStats~
    }
    
    class FlowStats {
        +m_isUplink: bool
        +m_lcid: uint8_t
        +m_txQueueHolDelay: double
        +m_totalBufSize: uint32_t
        +m_txPacketSizes: list~uint32_t~
        +m_txPacketDelays: list~double~
        +m_totalSchedSize: uint32_t
    }
    
    UeSchedInfo "1" --> "*" FlowStats: contains
```

Sources: [src/mmwave/model/mmwave-flex-tti-mac-scheduler.h:88-125](), [src/mmwave/model/mmwave-flex-tti-pf-mac-scheduler.h:72-210](), [src/mmwave/model/mmwave-flex-tti-maxweight-mac-scheduler.h:72-183]()

## Scheduling Process

The scheduling process is triggered periodically and involves the following steps:

```mermaid
sequenceDiagram
    participant MAC as MmWave eNB MAC
    participant Sched as Scheduler
    participant UE as UE MAC
    
    MAC->>Sched: SchedTriggerReq()
    Note over Sched: Process HARQ retransmissions
    Note over Sched: Refresh CQI maps
    Note over Sched: Sort UEs based on algorithm
    Note over Sched: Allocate resources for DL
    Note over Sched: Allocate resources for UL
    Sched->>MAC: SchedConfigInd()
    MAC->>UE: Transmit DCIs
```

Sources: [src/mmwave/model/mmwave-flex-tti-mac-scheduler.cc:704-810]()

### Scheduler Trigger Process

The main scheduling function is `DoSchedTriggerReq()`, which is called to generate allocations for the next slot:

1. Process HARQ feedback and handle retransmissions
2. Refresh DL/UL CQI maps
3. Execute algorithm-specific resource allocation
4. Generate and return DCI (Downlink Control Information)

Sources: [src/mmwave/model/mmwave-flex-tti-mac-scheduler.cc:704-810]()

## Scheduling Algorithms

The mmWave module implements three main scheduling algorithms, each with different objectives and characteristics.

### 1. Proportional Fair (PF) Scheduler

The Proportional Fair scheduler aims to balance throughput and fairness by considering both instantaneous channel conditions and historical throughput for each UE.

```mermaid
graph TD
    Start["Start scheduling"] --> RefreshCQI["Refresh CQI maps"]
    RefreshCQI --> SortUEs["Sort UEs based on PF metric: <br/> current_rate / average_throughput"]
    SortUEs --> AllocateResources["Allocate resources to highest<br/>priority UE first"]
    AllocateResources --> UpdateMetrics["Update PF metrics"]
    UpdateMetrics --> End["End scheduling"]
```

Key aspects of the PF scheduler:
- Uses a time window to calculate average throughput
- Balances between achieving high data rates and fair allocation
- Suitable for mixed traffic scenarios

Sources: [src/mmwave/model/mmwave-flex-tti-pf-mac-scheduler.cc:178-589](), [src/mmwave/model/mmwave-flex-tti-pf-mac-scheduler.h:212-219]()

### 2. Maximum Rate Scheduler

The Maximum Rate scheduler prioritizes UEs with the best channel conditions to maximize overall system throughput.

```mermaid
graph TD
    Start["Start scheduling"] --> RefreshCQI["Refresh CQI maps"]
    RefreshCQI --> SortUEs["Sort UEs based on current rate"]
    SortUEs --> AllocateResources["Allocate resources to UE with<br/>highest achievable rate first"]
    AllocateResources --> End["End scheduling"]
```

Key aspects of the Max Rate scheduler:
- Maximizes cell throughput
- May lead to unfairness for UEs with poor channel conditions
- Suitable for best-effort traffic

Sources: [src/mmwave/model/mmwave-flex-tti-maxrate-mac-scheduler.cc:178-487](), [src/mmwave/model/mmwave-flex-tti-maxrate-mac-scheduler.h:212-217]()

### 3. Maximum Weight Scheduler

The Maximum Weight scheduler allows for multiple priority algorithms to be used for resource allocation.

```mermaid
graph TD
    Start["Start scheduling"] --> RefreshCQI["Refresh CQI maps"]
    RefreshCQI --> SelectAlgorithm{"Select algorithm"}
    SelectAlgorithm -- "EDF" --> SortEDF["Sort flows based on deadline"]
    SelectAlgorithm -- "Delivery Debt" --> SortDD["Sort flows based on debt"]
    SortEDF --> AllocateResources["Allocate resources to highest<br/>priority flow first"]
    SortDD --> AllocateResources
    AllocateResources --> End["End scheduling"]
```

The Max Weight scheduler supports two algorithms:
1. **Earliest Deadline First (EDF)**: Prioritizes flows with the earliest deadline
2. **Delivery Debt**: Prioritizes flows based on the difference between expected and actual delivery rates

Sources: [src/mmwave/model/mmwave-flex-tti-maxweight-mac-scheduler.cc:259-277](), [src/mmwave/model/mmwave-flex-tti-maxweight-mac-scheduler.h:217-229]()

## Interaction with MAC Layer

Schedulers interact with the MAC layer through Service Access Points (SAPs). Two main SAPs are used:

1. **MmWaveMacSchedSapProvider**: Used by the MAC to request scheduling actions
   - SchedDlRlcBufferReq: Request scheduling for DL data
   - SchedTriggerReq: Trigger the scheduling process
   - SchedDlCqiInfoReq/SchedUlCqiInfoReq: Provide CQI information
   - SchedUlMacCtrlInfoReq: Provide MAC control info like BSRs

2. **MmWaveMacCschedSapProvider**: Used for configuration requests
   - CschedCellConfigReq: Configure cell parameters
   - CschedUeConfigReq: Configure UE parameters
   - CschedLcConfigReq: Configure logical channels

Sources: [src/mmwave/model/mmwave-mac-sched-sap.h:42-105](), [src/mmwave/model/mmwave-flex-tti-mac-scheduler.cc:52-189]()

## Resource Allocation Process

The resource allocation process is performed separately for downlink and uplink:

```mermaid
graph TB
    subgraph "Resource Allocation"
        Start["DoSchedTriggerReq()"] --> HARQ["Process HARQ feedback"]
        HARQ --> DL["DoSchedDlTriggerReq()"]
        DL --> UL["DoSchedUlTriggerReq()"]
        UL --> Generate["Generate SlotAllocInfo"]
        Generate --> Return["Return allocation to MAC"]
    end
    
    subgraph "DL Allocation"
        DL1["Calculate metrics for each UE"] --> DL2["Sort UEs based on algorithm"]
        DL2 --> DL3["Allocate symbols for retransmissions"]
        DL3 --> DL4["Allocate symbols for new transmissions"]
    end
    
    subgraph "UL Allocation"
        UL1["Calculate metrics for each UE"] --> UL2["Sort UEs based on algorithm"]
        UL2 --> UL3["Allocate symbols for retransmissions"]
        UL3 --> UL4["Allocate symbols for new transmissions"]
    end
```

Sources: [src/mmwave/model/mmwave-flex-tti-mac-scheduler.cc:704-810](), [src/mmwave/model/mmwave-flex-tti-pf-mac-scheduler.cc:806-1075]()

## HARQ Process Management

All schedulers incorporate HARQ (Hybrid Automatic Repeat Request) management for handling retransmissions:

```mermaid
graph TB
    subgraph "HARQ Management"
        Refresh["RefreshHarqProcesses()"] --> Timers["Update HARQ timers"]
        Timers --> Reset["Reset expired processes"]
        
        Update["UpdateDlHarqProcessId()"] --> Find["Find available HARQ process"]
        Find --> Mark["Mark process as used"]
        
        Process["Process HARQ feedback"] --> Retx["Schedule retransmissions"]
        Retx --> New["Schedule new transmissions"]
    end
```

Sources: [src/mmwave/model/mmwave-flex-tti-mac-scheduler.cc:500-611](), [src/mmwave/model/mmwave-flex-tti-mac-scheduler.cc:776-942]()

## Configuration Parameters

The schedulers can be configured with various parameters:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| CqiTimerThreshold | Number of TTIs a CQI is valid | 100 |
| HarqEnabled | Enable/disable HARQ mechanism | true |
| FixedMcsDl | Fix MCS value for downlink | false |
| McsDefaultDl | Default downlink MCS if fixed | 1 |
| FixedMcsUl | Fix MCS value for uplink | false |
| McsDefaultUl | Default uplink MCS if fixed | 1 |
| DlSchedOnly | Only schedule downlink traffic | false |
| UlSchedOnly | Only schedule uplink traffic | false |
| FixedTti | Fix slot size | false |
| SymPerSlot | Number of symbols per slot in Fixed TTI mode | 6 |

Sources: [src/mmwave/model/mmwave-flex-tti-mac-scheduler.cc:233-286](), [src/mmwave/model/mmwave-flex-tti-pf-mac-scheduler.cc:215-269](), [src/mmwave/model/mmwave-flex-tti-maxrate-mac-scheduler.cc:215-269](), [src/mmwave/model/mmwave-flex-tti-maxweight-mac-scheduler.cc:215-277]()

## Usage Examples

To use a specific scheduler in your simulation, you need to configure it through the MmWaveHelper class. The following example shows how to set up the Proportional Fair scheduler:

```cpp
// Create MmWaveHelper instance
Ptr<MmWaveHelper> helper = CreateObject<MmWaveHelper>();

// Set scheduler type
helper->SetSchedulerType("ns3::MmWaveFlexTtiPfMacScheduler");

// Configure scheduler parameters (optional)
Config::SetDefault("ns3::MmWaveFlexTtiPfMacScheduler::HarqEnabled", BooleanValue(true));
Config::SetDefault("ns3::MmWaveFlexTtiPfMacScheduler::CqiTimerThreshold", UintegerValue(200));
```

## Conclusion

The mmWave module provides a flexible scheduling framework with three main scheduling algorithms: Proportional Fair, Maximum Rate, and Maximum Weight. Each scheduler implements different resource allocation strategies suited for specific scenarios and requirements. The modular design allows for extending the framework with new scheduling algorithms while maintaining compatibility with the MAC layer through well-defined SAP interfaces.

---

