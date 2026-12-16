<!-- source: DeepWiki mcp.deepwiki.com · repo nyuwireless-unipd/ns3-mmwave · page 2 Architecture · fetched 2026-11-22 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mmwave/helper/mmwave-helper.cc](src/mmwave/helper/mmwave-helper.cc)
- [src/mmwave/helper/mmwave-helper.h](src/mmwave/helper/mmwave-helper.h)
- [src/mmwave/model/mc-ue-net-device.cc](src/mmwave/model/mc-ue-net-device.cc)
- [src/mmwave/model/mc-ue-net-device.h](src/mmwave/model/mc-ue-net-device.h)
- [src/mmwave/model/mmwave-enb-net-device.cc](src/mmwave/model/mmwave-enb-net-device.cc)
- [src/mmwave/model/mmwave-enb-net-device.h](src/mmwave/model/mmwave-enb-net-device.h)
- [src/mmwave/model/mmwave-enb-phy.h](src/mmwave/model/mmwave-enb-phy.h)
- [src/mmwave/model/mmwave-net-device.cc](src/mmwave/model/mmwave-net-device.cc)
- [src/mmwave/model/mmwave-net-device.h](src/mmwave/model/mmwave-net-device.h)
- [src/mmwave/model/mmwave-spectrum-phy.cc](src/mmwave/model/mmwave-spectrum-phy.cc)
- [src/mmwave/model/mmwave-spectrum-phy.h](src/mmwave/model/mmwave-spectrum-phy.h)
- [src/mmwave/model/mmwave-ue-net-device.cc](src/mmwave/model/mmwave-ue-net-device.cc)
- [src/mmwave/model/mmwave-ue-net-device.h](src/mmwave/model/mmwave-ue-net-device.h)

</details>



This page documents the overall architecture of the ns3-mmwave module, explaining its major components and their relationships. The module simulates mmWave communications in 5G networks, extending the ns-3 LTE module with mmWave-specific functionality. For channel model details, see [Channel Models](#8), and for the protocol stack specifics, see [Protocol Stack](#2.1).

## High-Level Architecture Overview

The ns3-mmwave module follows a layered architecture that extends the traditional ns-3 and LTE frameworks with mmWave-specific implementations. The architecture consists of:

1. **Helper classes** - Orchestrate the setup and configuration of the simulation components
2. **Network Devices** - Represent the physical devices (gNBs and UEs) in the simulation
3. **Protocol Stack** - Implements the layered communication protocols from PHY to application layer
4. **Channel Models** - Simulate propagation characteristics specific to mmWave frequencies
5. **Beamforming Models** - Implement beamforming techniques for directional communications

### Overall Architecture Diagram

```mermaid
graph TD
    subgraph "Helper Layer"
        MmWaveHelper["MmWaveHelper"]
        EpcHelper["MmWavePointToPointEpcHelper"]
    end
    
    subgraph "Network Device Layer"
        ENB_DEV["MmWaveEnbNetDevice"]
        UE_DEV["MmWaveUeNetDevice"]
        MCUE_DEV["McUeNetDevice"]
    end
    
    subgraph "Protocol Stack"
        PHY["MmWaveSpectrumPhy"]
        MAC["MmWaveMac"]
        RLC["RLC Layer"]
        PDCP["PDCP Layer"]
        RRC["RRC Layer"]
    end
    
    subgraph "Channel & Propagation"
        CHANNEL["SpectrumChannel"]
        PROPAGATION["PropagationLossModel"]
        SPECTRUM_PROP["SpectrumPropagationLossModel"]
    end
    
    subgraph "Beamforming"
        BF_MODEL["MmWaveBeamformingModel"]
        ANTENNA["PhasedArrayModel"]
    end
    
    MmWaveHelper --> ENB_DEV
    MmWaveHelper --> UE_DEV
    MmWaveHelper --> MCUE_DEV
    MmWaveHelper --> CHANNEL
    MmWaveHelper --> BF_MODEL
    
    ENB_DEV --> PHY
    ENB_DEV --> MAC
    ENB_DEV --> RRC
    
    UE_DEV --> PHY
    UE_DEV --> MAC
    UE_DEV --> RRC
    
    PHY --> CHANNEL
    PHY --> BF_MODEL
    
    CHANNEL --> PROPAGATION
    CHANNEL --> SPECTRUM_PROP
    
    BF_MODEL --> ANTENNA
```

Sources: [src/mmwave/helper/mmwave-helper.h:97-519](), [src/mmwave/model/mmwave-spectrum-phy.h:151-344](), [src/mmwave/model/mmwave-enb-net-device.h:63-113](), [src/mmwave/model/mmwave-ue-net-device.h:63-113](), [src/mmwave/model/mc-ue-net-device.h:63-276]()

## Network Device Architecture

The module offers three main types of network devices:

1. **MmWaveEnbNetDevice** - Represents a base station (gNB) in mmWave networks
2. **MmWaveUeNetDevice** - Represents user equipment in mmWave networks
3. **McUeNetDevice** - Represents user equipment with multi-connectivity capabilities (can connect to both mmWave and LTE networks)

These devices inherit from the base NetDevice class and provide specialized functionality for mmWave communications.

### Network Device Class Hierarchy

```mermaid
classDiagram
    NetDevice <|-- MmWaveNetDevice
    MmWaveNetDevice <|-- MmWaveEnbNetDevice
    MmWaveNetDevice <|-- MmWaveUeNetDevice
    NetDevice <|-- McUeNetDevice
    
    class NetDevice {
        +Send()
        +SetReceiveCallback()
        +GetAddress()
    }
    
    class MmWaveNetDevice {
        -m_ccMap: map<uint8_t, MmWaveComponentCarrier>
        +DoSend()*
        +GetPhy()
        +GetEarfcn()
        +SetCcMap()
    }
    
    class MmWaveEnbNetDevice {
        -m_cellId: uint16_t
        -m_rrc: LteEnbRrc
        +GetMac()
        +GetCellId()
        +UpdateConfig()
    }
    
    class MmWaveUeNetDevice {
        -m_imsi: uint64_t
        -m_targetEnb: MmWaveEnbNetDevice
        -m_rrc: LteUeRrc
        +GetRrc()
        +GetTargetEnb()
    }
    
    class McUeNetDevice {
        -m_lteComponentCarrierManager
        -m_mmWaveComponentCarrierManager
        -m_lteCcMap
        -m_mmWaveCcMap
        +GetLtePhy()
        +GetMmWavePhy()
    }
```

Sources: [src/mmwave/model/mmwave-net-device.h:53-122](), [src/mmwave/model/mmwave-enb-net-device.h:63-113](), [src/mmwave/model/mmwave-ue-net-device.h:63-113](), [src/mmwave/model/mc-ue-net-device.h:65-276]()

## PHY Layer Architecture

The physical layer is implemented through several key classes:

1. **MmWaveSpectrumPhy** - Main class for the PHY layer, handles transmission and reception of signals
2. **MmWaveEnbPhy** - Specialized PHY for base stations
3. **MmWaveUePhy** - Specialized PHY for user equipment

The PHY layer interacts with channel models to simulate signal propagation and with beamforming models for directional communications.

### PHY Layer Components Interaction

```mermaid
graph TD
    subgraph "MmWaveEnbNetDevice"
        ENB_PHY["MmWaveEnbPhy"]
    end
    
    subgraph "MmWaveUeNetDevice"
        UE_PHY["MmWaveUePhy"]
    end
    
    subgraph "PHY Common"
        ENB_PHY --> SPECTRUM_PHY_ENB["MmWaveSpectrumPhy (eNB)"]
        UE_PHY --> SPECTRUM_PHY_UE["MmWaveSpectrumPhy (UE)"]
        
        SPECTRUM_PHY_ENB --> INTERFERENCE["mmWaveInterference"]
        SPECTRUM_PHY_UE --> INTERFERENCE
        
        SPECTRUM_PHY_ENB --> HARQ["MmWaveHarqPhy"]
        SPECTRUM_PHY_UE --> HARQ
        
        SPECTRUM_PHY_ENB --> ERROR_MODEL["MmWaveErrorModel"]
        SPECTRUM_PHY_UE --> ERROR_MODEL
    end
    
    subgraph "Channel"
        SPECTRUM_PHY_ENB <--> CHANNEL["SpectrumChannel"]
        SPECTRUM_PHY_UE <--> CHANNEL
        
        CHANNEL --> PROP_LOSS["PropagationLossModel"]
        CHANNEL --> SPECTRUM_PROP["SpectrumPropagationLossModel"]
    end
    
    subgraph "Beamforming"
        SPECTRUM_PHY_ENB -- "uses" --> BF_MODEL_ENB["MmWaveBeamformingModel"]
        SPECTRUM_PHY_UE -- "uses" --> BF_MODEL_UE["MmWaveBeamformingModel"]
        
        BF_MODEL_ENB -- "configures" --> ANTENNA_ENB["PhasedArrayModel"]
        BF_MODEL_UE -- "configures" --> ANTENNA_UE["PhasedArrayModel"]
    end
```

Sources: [src/mmwave/model/mmwave-spectrum-phy.h:151-344](), [src/mmwave/model/mmwave-spectrum-phy.cc:73-454](), [src/mmwave/model/mmwave-enb-phy.h:60-257]()

## Helper Class Architecture

The MmWaveHelper class is the main entry point for setting up mmWave simulations. It provides methods for:

1. Creating and configuring network devices
2. Setting up the channel model
3. Configuring the physical layer parameters
4. Installing the devices on nodes
5. Managing carrier aggregation
6. Setting up dual connectivity

### MmWaveHelper Main Methods

| Method | Purpose |
|--------|---------|
| `InstallEnbDevice` | Creates and configures a base station device |
| `InstallUeDevice` | Creates and configures a user equipment device |
| `InstallMcUeDevice` | Creates and configures a multi-connectivity UE device |
| `AttachToClosestEnb` | Attaches UEs to the closest available base station |
| `SetPathlossModelType` | Sets the propagation loss model to use |
| `SetChannelModelType` | Sets the channel model to use |
| `SetSchedulerType` | Sets the scheduler type to use |
| `SetBeamformingModelType` | Sets the beamforming model to use |
| `EnableTraces` | Enables various traces for collecting statistics |

Sources: [src/mmwave/helper/mmwave-helper.h:97-519](), [src/mmwave/helper/mmwave-helper.cc:80-1113]()

## Carrier Aggregation and Dual Connectivity

The module supports both carrier aggregation and dual connectivity:

1. **Carrier Aggregation** - Allows a device to use multiple component carriers for increased bandwidth
2. **Dual Connectivity** - Allows a UE to connect to both mmWave and LTE networks simultaneously

### Component Carrier Management

```mermaid
graph TD
    subgraph "Helpers"
        MMWAVE_HELPER["MmWaveHelper"]
    end
    
    subgraph "Component Carriers"
        MMWAVE_CC["MmWaveComponentCarrier"]
        LTE_CC["LteComponentCarrier"]
    end
    
    subgraph "Component Carrier Managers"
        ENB_CC_MANAGER["LteEnbComponentCarrierManager"]
        UE_CC_MANAGER["LteUeComponentCarrierManager"]
    end
    
    subgraph "Network Devices"
        ENB_DEV["MmWaveEnbNetDevice"]
        UE_DEV["MmWaveUeNetDevice"]
        MCUE_DEV["McUeNetDevice"]
    end
    
    MMWAVE_HELPER --> MMWAVE_CC
    MMWAVE_HELPER --> LTE_CC
    
    MMWAVE_HELPER --> ENB_CC_MANAGER
    MMWAVE_HELPER --> UE_CC_MANAGER
    
    ENB_DEV -- "contains" --> ENB_CC_MANAGER
    UE_DEV -- "contains" --> UE_CC_MANAGER
    MCUE_DEV -- "contains" --> UE_CC_MANAGER
    
    ENB_CC_MANAGER -- "manages" --> MMWAVE_CC
    UE_CC_MANAGER -- "manages" --> MMWAVE_CC
    
    MCUE_DEV -- "contains" --> LTE_CC
    MCUE_DEV -- "contains" --> MMWAVE_CC
```

Sources: [src/mmwave/helper/mmwave-helper.h:221-224](), [src/mmwave/helper/mmwave-helper.h:245-258](), [src/mmwave/model/mc-ue-net-device.h:114-123](), [src/mmwave/model/mc-ue-net-device.h:153-156]()

## Initialization Flow

The following diagram shows the initialization flow when setting up a mmWave simulation:

```mermaid
sequenceDiagram
    participant Main as Main Simulation Script
    participant Helper as MmWaveHelper
    participant EpcHelper as EpcHelper
    participant EnbDev as MmWaveEnbNetDevice
    participant UeDev as MmWaveUeNetDevice
    participant EnbPhy as MmWaveEnbPhy
    participant UePhy as MmWaveUePhy
    participant Channel as SpectrumChannel
    
    Main->>Helper: Create()
    Main->>EpcHelper: Create()
    Main->>Helper: SetEpcHelper(epcHelper)
    
    Main->>Helper: SetPathlossModelType()
    Main->>Helper: SetChannelModelType()
    Main->>Helper: SetSchedulerType()
    
    Helper->>Helper: DoInitialize()
    Helper->>Helper: MmWaveChannelModelInitialization()
    
    Main->>Helper: InstallEnbDevice(enbNodes)
    Helper->>EnbDev: Create()
    Helper->>EnbPhy: Create()
    Helper->>Channel: AddPropagationLossModel()
    Helper->>Channel: AddSpectrumPropagationLossModel()
    
    Main->>Helper: InstallUeDevice(ueNodes)
    Helper->>UeDev: Create()
    Helper->>UePhy: Create()
    
    Main->>Helper: AttachToClosestEnb(ueDevices, enbDevices)
    Helper->>UeDev: SetTargetEnb()
    
    Main->>Helper: EnableTraces()
    
    Main->>Main: Run Simulation
```

Sources: [src/mmwave/helper/mmwave-helper.cc:285-336](), [src/mmwave/helper/mmwave-helper.cc:755-816]()

## Summary

The ns3-mmwave module provides a comprehensive framework for simulating mmWave communications in 5G networks. Its architecture extends the ns-3 and LTE frameworks with mmWave-specific components, covering everything from the physical layer to the application layer. The module supports advanced features like carrier aggregation, dual connectivity, and beamforming, making it suitable for a wide range of simulation scenarios.

The key architectural components are:
1. Network Devices (MmWaveEnbNetDevice, MmWaveUeNetDevice, McUeNetDevice)
2. Physical Layer (MmWaveSpectrumPhy, MmWaveEnbPhy, MmWaveUePhy)
3. Channel and Propagation Models
4. Helper Classes (MmWaveHelper)
5. Beamforming Models

These components work together to provide a flexible and extensible simulation environment for mmWave communications research.

Sources: [src/mmwave/helper/mmwave-helper.h:97-519](), [src/mmwave/model/mmwave-spectrum-phy.h:151-344](), [src/mmwave/model/mmwave-enb-net-device.h:63-113](), [src/mmwave/model/mmwave-ue-net-device.h:63-113](), [src/mmwave/model/mc-ue-net-device.h:65-276]()

---

