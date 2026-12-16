<!-- source: DeepWiki mcp.deepwiki.com · repo nyuwireless-unipd/ns3-mmwave · page 3 PHY Layer · fetched 2026-11-22 -->

# PHY Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mmwave/helper/mmwave-helper.cc](src/mmwave/helper/mmwave-helper.cc)
- [src/mmwave/helper/mmwave-helper.h](src/mmwave/helper/mmwave-helper.h)
- [src/mmwave/model/mmwave-enb-phy.cc](src/mmwave/model/mmwave-enb-phy.cc)
- [src/mmwave/model/mmwave-enb-phy.h](src/mmwave/model/mmwave-enb-phy.h)
- [src/mmwave/model/mmwave-phy-mac-common.cc](src/mmwave/model/mmwave-phy-mac-common.cc)
- [src/mmwave/model/mmwave-phy-mac-common.h](src/mmwave/model/mmwave-phy-mac-common.h)
- [src/mmwave/model/mmwave-phy.cc](src/mmwave/model/mmwave-phy.cc)
- [src/mmwave/model/mmwave-phy.h](src/mmwave/model/mmwave-phy.h)
- [src/mmwave/model/mmwave-spectrum-phy.cc](src/mmwave/model/mmwave-spectrum-phy.cc)
- [src/mmwave/model/mmwave-spectrum-phy.h](src/mmwave/model/mmwave-spectrum-phy.h)
- [src/mmwave/model/mmwave-ue-phy.cc](src/mmwave/model/mmwave-ue-phy.cc)
- [src/mmwave/model/mmwave-ue-phy.h](src/mmwave/model/mmwave-ue-phy.h)

</details>



The Physical (PHY) layer in the ns3-mmwave module implements the physical layer functionality of millimeter wave communications for 5G networks. It handles the transmission and reception of signals over the air interface, channel modeling, beamforming, error handling, and implements the 5G NR frame structure. This document provides an overview of the PHY layer architecture, components, and key operations.

For information about MAC layer components, see [MAC Layer](#4).

## Architecture Overview

The PHY layer is organized into several key components that work together to simulate mmWave communications.

### PHY Layer Class Hierarchy

```mermaid
classDiagram
    class MmWavePhy {
        <<abstract>>
        #m_downlinkSpectrumPhy: Ptr~MmWaveSpectrumPhy~
        #m_uplinkSpectrumPhy: Ptr~MmWaveSpectrumPhy~
        #m_phyMacConfig: Ptr~MmWavePhyMacCommon~
        #m_cellId: uint16_t
        +CreateTxPowerSpectralDensity(): Ptr~SpectrumValue~
        +SetConfigurationParameters()
        +GetConfigurationParameters()
        +SetSubChannels()
        +DoSetCellId()
    }
    
    class MmWaveUePhy {
        -m_rnti: uint16_t
        -m_cellSinrMap: map~uint16_t,double~
        +SlotIndication()
        +StartTti()
        +EndTti()
        +RegisterToEnb()
        +GenerateDlCqiReport()
        +SetImsi()
    }
    
    class MmWaveEnbPhy {
        -m_sinrMap: map~uint64_t,double~
        -m_ueAttached: set~uint64_t~
        +StartSlot()
        +EndSlot()
        +StartTti()
        +EndTti()
        +AddUePhy()
        +UpdateUeSinrEstimate()
    }
    
    class MmWaveSpectrumPhy {
        -m_state: State
        -m_cellId: uint16_t
        -m_interferenceData: Ptr~mmWaveInterference~
        +StartRx()
        +SetErrorModelType()
        +SetBeamformingModel()
        +AddExpectedTb()
    }
    
    class MmWavePhyMacCommon {
        -m_symbolsPerSlot: uint32_t
        -m_slotsPerSubframe: uint32_t
        -m_subframesPerFrame: uint32_t
        -m_numRbs: uint32_t
        -m_rbWidth: double
        +SetNumerology()
        +SetBandwidth()
        +GetSymbPerSlot()
        +GetSlotsPerSubframe()
    }
    
    MmWavePhy <|-- MmWaveUePhy
    MmWavePhy <|-- MmWaveEnbPhy
    MmWavePhy o-- MmWaveSpectrumPhy: uses
    MmWavePhy o-- MmWavePhyMacCommon: uses
    MmWaveSpectrumPhy o-- "MmWaveBeamformingModel": uses
```

Sources: [src/mmwave/model/mmwave-phy.h:66-209](), [src/mmwave/model/mmwave-ue-phy.h:58-278](), [src/mmwave/model/mmwave-enb-phy.h:60-258](), [src/mmwave/model/mmwave-spectrum-phy.h:151-383](), [src/mmwave/model/mmwave-phy-mac-common.h:413-647]()

### PHY Layer in Protocol Stack

```mermaid
graph TB
    subgraph "NS3 mmWave Protocol Stack"
        APP["Application Layer"]
        IP["IP Layer"]
        PDCP["PDCP Layer"]
        RLC["RLC Layer"]
        MAC["MAC Layer (MmWaveMac)"]
        
        subgraph "PHY Layer"
            PHY["MmWavePhy"]
            SPECPHY["MmWaveSpectrumPhy"]
            BF["MmWaveBeamformingModel"]
            EM["MmWaveErrorModel"]
        end
        
        CHANNEL["Channel Models"]
        PROP["Propagation Models<br/>ThreeGppSpectrumPropagationLossModel"]
    end
    
    APP --> IP
    IP --> PDCP
    PDCP --> RLC
    RLC --> MAC
    MAC --> PHY
    PHY --> SPECPHY
    SPECPHY --> BF
    SPECPHY --> EM
    SPECPHY --> CHANNEL
    CHANNEL --> PROP
```

Sources: [src/mmwave/helper/mmwave-helper.cc:309-443](), [src/mmwave/model/mmwave-spectrum-phy.cc:367-440]()

## Key Components

### MmWavePhy (Base Class)

Abstract base class that provides common functionality for both UE and eNB PHY implementations:

- Manages configuration parameters
- Tracks frame/subframe/slot/symbol indices
- Handles slot allocation information
- Interfaces with `MmWaveSpectrumPhy` for physical signal transmission and reception
- Maintains control message queues

Sources: [src/mmwave/model/mmwave-phy.h:66-208](), [src/mmwave/model/mmwave-phy.cc:59-138]()

### MmWaveUePhy (UE PHY)

Implements PHY layer for User Equipment (UE):

- Processes downlink signals
- Receives and processes control messages
- Generates channel quality feedback
- Maintains connection with eNB
- Tracks SINR measurements for connected cells

Sources: [src/mmwave/model/mmwave-ue-phy.h:58-278](), [src/mmwave/model/mmwave-ue-phy.cc:61-771]()

### MmWaveEnbPhy (eNB PHY)

Implements PHY layer for evolved NodeB (base station):

- Broadcasts system information (MIB, SIB)
- Manages connections to multiple UEs
- Schedules transmissions
- Processes uplink signals
- Estimates and updates UE SINR measurements

Sources: [src/mmwave/model/mmwave-enb-phy.h:60-257](), [src/mmwave/model/mmwave-enb-phy.cc:75-251]()

### MmWaveSpectrumPhy

Handles the physical aspects of signal transmission and reception:

- Transmits and receives physical signals
- Calculates Signal-to-Interference-plus-Noise Ratio (SINR)
- Applies error models to determine if transport blocks are correctly received
- Implements beamforming through `MmWaveBeamformingModel`
- Processes interference from other transmissions

Sources: [src/mmwave/model/mmwave-spectrum-phy.h:151-378](), [src/mmwave/model/mmwave-spectrum-phy.cc:73-141]()

### MmWavePhyMacCommon

Contains configuration parameters shared between PHY and MAC layers:

- Numerology settings (subcarrier spacing, symbol duration)
- Frame structure configuration (subframes, slots, symbols)
- Bandwidth and resource block settings
- Timing parameters (symbol periods, slot periods)

Sources: [src/mmwave/model/mmwave-phy-mac-common.h:413-646](), [src/mmwave/model/mmwave-phy-mac-common.cc:41-162]()

## Frame Structure and Timing

The mmWave PHY layer implements the 5G NR frame structure with configurable numerology.

### Frame Hierarchy

```mermaid
graph TD
    subgraph "Frame (10ms)"
        subgraph "Subframe 0 (1ms)"
            SLOT0["Slot 0"]
            SLOT1["Slot 1"]
            SLOTN["..."]
            SLOTLAST["Slot N-1"]
        end
        SF1["Subframe 1"]
        SFN["..."]
        SFLAST["Subframe 9"]
    end
    
    subgraph "Slot Structure"
        SYM0["Symbol 0 (DL Control)"]
        SYM1["Symbol 1 (Data)"]
        SYM2["Symbol 2 (Data)"]
        SYMN["..."]
        SYMLAST["Symbol 13 (UL Control)"]
    end
    
    SLOT0 --- SYM0
    SLOT0 --- SYM1
    SLOT0 --- SYM2
    SLOT0 --- SYMN
    SLOT0 --- SYMLAST
```

Sources: [src/mmwave/model/mmwave-phy-mac-common.h:414-533](), [src/mmwave/model/mmwave-phy.cc:302-320]()

### Slot and TTI Management

Each slot contains multiple Transmission Time Intervals (TTIs) that can be allocated for different purposes:

- First symbol: Downlink control
- Middle symbols: Data (downlink or uplink, configured by scheduler)
- Last symbol: Uplink control

The PHY layer manages slots and TTIs through:

- `StartSlot`/`EndSlot`: Start and end of a slot
- `StartTti`/`EndTti`: Start and end of a TTI within a slot

These functions handle timing, transmission, and reception of signals according to the frame structure.

Sources: [src/mmwave/model/mmwave-ue-phy.cc:553-707](), [src/mmwave/model/mmwave-enb-phy.cc:132-249]()

## Signal Transmission and Reception Flow

The following diagram illustrates the data flow for signal transmission and reception:

```mermaid
sequenceDiagram
    participant MAC as "MAC Layer"
    participant PHY as "MmWavePhy"
    participant SPECPHY as "MmWaveSpectrumPhy"
    participant CHANNEL as "SpectrumChannel"
    participant RX_SPECPHY as "Receiver MmWaveSpectrumPhy"
    participant RX_PHY as "Receiver MmWavePhy"
    participant RX_MAC as "Receiver MAC Layer"
    
    Note over PHY: StartTti()
    MAC->>PHY: SendMacPdu(packet)
    PHY->>PHY: SetMacPdu(packet)
    PHY->>SPECPHY: StartTxDataFrames(packetBurst)
    SPECPHY->>SPECPHY: CreateTxPowerSpectralDensity()
    SPECPHY->>CHANNEL: StartTx(signalParams)
    CHANNEL->>RX_SPECPHY: StartRx(signalParams)
    RX_SPECPHY->>RX_SPECPHY: StartRxData(params)
    RX_SPECPHY->>RX_SPECPHY: Schedule EndRxData()
    Note over RX_SPECPHY: After duration...
    RX_SPECPHY->>RX_SPECPHY: EndRxData()
    RX_SPECPHY->>RX_SPECPHY: Compute SINR
    RX_SPECPHY->>RX_SPECPHY: Apply error model
    RX_SPECPHY->>RX_PHY: PhyDataPacketReceived(packet)
    RX_PHY->>RX_MAC: ReceivePhyPdu(packet)
```

Sources: [src/mmwave/model/mmwave-spectrum-phy.cc:338-707](), [src/mmwave/model/mmwave-ue-phy.cc:626-693]()

## Beamforming

The mmWave module includes beamforming support to model the directional transmission and reception crucial for mmWave communications.

```mermaid
graph TB
    subgraph "Beamforming Implementation"
        BFM["MmWaveBeamformingModel"]
        SVD["MmWaveSvdBeamforming"]
        PA["PhasedArrayModel"]
        BFC["BeamformingCodebook"]
        
        BFM --> SVD
        SVD --> PA
        SVD --> BFC
    end
    
    SPECPHY["MmWaveSpectrumPhy"] --> BFM
    UE["MmWaveUePhy"] -- "ConfigureBeamforming()" --> SPECPHY
    ENB["MmWaveEnbPhy"] -- "ConfigureBeamforming()" --> SPECPHY
```

Sources: [src/mmwave/model/mmwave-spectrum-phy.cc:316-336](), [src/mmwave/model/mmwave-ue-phy.cc:584-586](), [src/mmwave/helper/mmwave-helper.cc:105-110]()

## Channel and Error Modeling

The PHY layer interacts with channel and error models to simulate realistic mmWave propagation and reception:

### Channel Models

The `MmWaveHelper` configures channel models during initialization:

- Pathloss models (e.g., `ThreeGppUmaPropagationLossModel`)
- Spectrum propagation models (e.g., `ThreeGppSpectrumPropagationLossModel`)
- Channel condition models

Sources: [src/mmwave/helper/mmwave-helper.cc:338-444]()

### Error Modeling

The `MmWaveSpectrumPhy` uses error models to determine whether transport blocks are correctly received:

1. Compute SINR for received signal
2. Apply error model (e.g., `MmWaveEesmIrT1`)
3. Determine if transport block is corrupted based on error probability
4. Generate HARQ feedback

Sources: [src/mmwave/model/mmwave-spectrum-phy.cc:566-636]()

## PHY Layer Configuration Parameters

The `MmWavePhyMacCommon` class holds key configuration parameters for the PHY layer:

| Parameter | Description | Default Value | Source |
|-----------|-------------|---------------|--------|
| Numerology | PHY numerology index | 2 (60 kHz SCS) | [mmwave-phy-mac-common.cc:103-124]() |
| Bandwidth | Carrier bandwidth | 200 MHz | [mmwave-phy-mac-common.cc:139-146]() |
| Center Frequency | Carrier frequency | 28 GHz | [mmwave-phy-mac-common.h:579-582]() |
| Symbols per slot | OFDM symbols per slot | 14 | [mmwave-phy-mac-common.cc:126]() |
| Slots per subframe | Slots in a subframe | 2^numerology | [mmwave-phy-mac-common.cc:127-128]() |
| Subframes per frame | Subframes in a frame | 10 | [mmwave-phy-mac-common.cc:130]() |
| DL control symbols | DL ctrl symbols per slot | 1 | [mmwave-phy-mac-common.cc:93]() |
| UL control symbols | UL ctrl symbols per slot | 1 | [mmwave-phy-mac-common.cc:94]() |

Sources: [src/mmwave/model/mmwave-phy-mac-common.cc:93-146](), [src/mmwave/model/mmwave-phy-mac-common.h:446-615]()

## PHY Layer State Machine

The PHY layer implements a state machine to track its operational state:

```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> TX: StartTxDataFrames/StartTxDlControlFrames
    IDLE --> RX_DATA: StartRxData
    IDLE --> RX_CTRL: StartRxCtrl
    
    TX --> IDLE: After transmission duration
    RX_DATA --> IDLE: EndRxData
    RX_CTRL --> IDLE: EndRxCtrl
    
    note right of IDLE: Default state
    note right of TX: Transmitting signal
    note right of RX_DATA: Receiving data signal
    note right of RX_CTRL: Receiving control signal
```

Sources: [src/mmwave/model/mmwave-spectrum-phy.h:157-163](), [src/mmwave/model/mmwave-spectrum-phy.cc:428-484](), [src/mmwave/model/mmwave-spectrum-phy.cc:492-562]()

## PHY Layer Interfaces

The PHY layer interfaces with other layers through Service Access Points (SAPs):

- **MmWavePhySapProvider**: Interface provided by PHY to MAC
  - `SendMacPdu`: Send MAC PDU to PHY for transmission
  - `SendControlMessage`: Send control message
  - `SetSlotAllocInfo`: Configure slot allocation

- **MmWavePhySapUser**: Interface provided by MAC to PHY
  - `ReceivePhyPdu`: Receive PDU from PHY
  - `ReceiveControlMessage`: Receive control message
  - `SlotIndication`: Notification of slot start

Sources: [src/mmwave/model/mmwave-phy.cc:61-106](), [src/mmwave/model/mmwave-phy-sap.h]()

## Initialization Process

When the PHY layer initializes, it performs these steps:

1. Create noise power spectral density
2. Initialize control message queues
3. Set up channel chunks (resource blocks)
4. Configure slot structure with control symbols
5. Calculate slot period
6. Initialize slot allocations

Sources: [src/mmwave/model/mmwave-ue-phy.cc:157-175](), [src/mmwave/model/mmwave-enb-phy.cc:172-207]()

## Conclusion

The PHY layer in the ns3-mmwave module provides a comprehensive implementation of 5G NR physical layer features for mmWave communications. It handles the complex timing structure of 5G frames, implements beamforming for directional communications, models realistic channel conditions, and simulates error rates based on signal quality. Through its interfaces with the MAC layer and the channel, it enables end-to-end simulation of mmWave communication systems.

---

