# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/mmwave/doc/mmwave-doc.md](src/mmwave/doc/mmwave-doc.md)
- [src/mmwave/examples/qd-channel-full-stack-example.cc](src/mmwave/examples/qd-channel-full-stack-example.cc)
- [src/mmwave/helper/mc-stats-calculator.cc](src/mmwave/helper/mc-stats-calculator.cc)
- [src/mmwave/helper/mmwave-helper.cc](src/mmwave/helper/mmwave-helper.cc)
- [src/mmwave/helper/mmwave-helper.h](src/mmwave/helper/mmwave-helper.h)
- [src/mmwave/model/mmwave-enb-phy.h](src/mmwave/model/mmwave-enb-phy.h)
- [src/mmwave/model/mmwave-interference.cc](src/mmwave/model/mmwave-interference.cc)
- [src/mmwave/model/mmwave-spectrum-phy.cc](src/mmwave/model/mmwave-spectrum-phy.cc)
- [src/mmwave/model/mmwave-spectrum-phy.h](src/mmwave/model/mmwave-spectrum-phy.h)

</details>



The ns3-mmwave module is a comprehensive extension for the ns-3 network simulator that enables detailed simulation of 5G cellular networks operating at millimeter wave (mmWave) frequencies. This module provides researchers and developers with a complete simulation framework to model, analyze, and evaluate the performance of mmWave communications systems.

## Purpose and Scope

The primary purpose of the ns3-mmwave module is to provide a realistic simulation environment for mmWave communications in 5G networks. The module implements features across all layers of the protocol stack, from the physical layer to the application layer, with particular emphasis on accurately modeling the unique characteristics of mmWave propagation.

The module was developed by researchers at NYU Wireless and the University of Padova, with support from the U.S. Department of Commerce National Institute of Standards and Technology. It implements the 3GPP specifications for 5G New Radio (NR) with a focus on mmWave frequency bands (typically 24-100 GHz).

## Key Features

The module offers several key features:

- Support for a wide range of channel models, including the 3GPP TR 38.901 model for frequencies between 0.5 and 100 GHz
- Custom PHY and MAC classes supporting the 3GPP NR frame structure and numerologies
- Dynamic TDD scheduling
- Carrier Aggregation at the MAC layer
- Enhanced RLC layer with re-segmentation for packet retransmissions
- Dual Connectivity with LTE base stations, supporting fast secondary cell handover and channel tracking
- Simulation of core network elements

```mermaid
graph TB
    subgraph "High-Level Architecture"
        direction TB
        MM["MmWave Module"] --- PHY["PHY Layer Components"]
        MM --- MAC["MAC Layer Components"]
        MM --- RLC["RLC Layer Components"]
        MM --- PDCP["PDCP Layer Components"]
        MM --- RRC["RRC Components"]
        MM --- HELPER["Helper Classes"]
        MM --- CHANNEL["Channel Models"]
        
        PHY --- UEPHY["MmWaveUePhy"]
        PHY --- ENBPHY["MmWaveEnbPhy"]
        PHY --- SPECPHY["MmWaveSpectrumPhy"]
        PHY --- BEAM["Beamforming Models"]
        
        MAC --- UEMAC["MmWaveUeMac"]
        MAC --- ENBMAC["MmWaveEnbMac"]
        MAC --- SCHED["Schedulers"]
        
        CHANNEL --- THREEGPP["3GPP Channel Model"]
        CHANNEL --- QD["Ray Tracing Models"]
        CHANNEL --- BUILDINGS["Buildings Obstacle Model"]
        
        HELPER --- MMHELPER["MmWaveHelper"]
        HELPER --- EPCHELPER["MmWavePointToPointEpcHelper"]
        HELPER --- STATSCONN["MmWaveBearerStatsConnector"]
    end
```

Sources: [src/mmwave/helper/mmwave-helper.h:97-519](), [README.md:1-96]()

## Protocol Stack Architecture

The module implements a complete end-to-end protocol stack aligned with the 3GPP specifications for 5G NR. The following diagram shows the key components of this stack:

```mermaid
graph TB
    subgraph "Network Layer"
        IP["IP Stack"]
    end
    
    subgraph "Application Layer"
        APP["Applications"]
    end
    
    subgraph "PDCP Layer"
        PDCP["Packet Data Convergence Protocol"]
    end
    
    subgraph "RLC Layer"
        RLC_AM["RLC Acknowledged Mode"]
        RLC_UM["RLC Unacknowledged Mode"]
    end
    
    subgraph "MAC Layer"
        ENB_MAC["MmWaveEnbMac"]
        UE_MAC["MmWaveUeMac"]
        SCHEDULERS["Scheduling Algorithms"]
        SCHEDULERS --- |"implements"| PF["Proportional Fair"]
        SCHEDULERS --- |"implements"| MAXRATE["Max Rate"]
        SCHEDULERS --- |"implements"| MAXWEIGHT["Max Weight"]
    end
    
    subgraph "PHY Layer"
        ENB_PHY["MmWaveEnbPhy"]
        UE_PHY["MmWaveUePhy"]
        SPECTRUM_PHY["MmWaveSpectrumPhy"]
        BEAMFORMING["Beamforming Models"]
        CHANNELMODELS["Channel Models"]
    end
    
    APP <--> IP
    IP <--> PDCP
    PDCP <--> RLC_AM
    PDCP <--> RLC_UM
    RLC_AM <--> ENB_MAC
    RLC_AM <--> UE_MAC
    RLC_UM <--> ENB_MAC
    RLC_UM <--> UE_MAC
    SCHEDULERS --- ENB_MAC
    ENB_MAC <--> ENB_PHY
    UE_MAC <--> UE_PHY
    ENB_PHY <--> SPECTRUM_PHY
    UE_PHY <--> SPECTRUM_PHY
    BEAMFORMING --- SPECTRUM_PHY
    CHANNELMODELS --- SPECTRUM_PHY
```

Sources: [src/mmwave/helper/mmwave-helper.cc:65-136](), [src/mmwave/model/mmwave-spectrum-phy.h:37-350](), [src/mmwave/model/mmwave-enb-phy.h:34-263]()

## Key Components and Relationships

The following diagram illustrates the key components of the ns3-mmwave module and their relationships:

```mermaid
graph TB
    subgraph "Helper Classes"
        MMWAVEHELPER["MmWaveHelper"]
        EPCHELPER["MmWavePointToPointEpcHelper"]
        STATSCONNECTOR["MmWaveBearerStatsConnector"]
    end
    
    subgraph "Device Classes"
        UENETDEV["MmWaveUeNetDevice"]
        ENBNETDEV["MmWaveEnbNetDevice"]
        MCUENETDEV["McUeNetDevice"]
    end
    
    subgraph "Control Plane"
        ENBRRC["LteEnbRrc"]
        UERRC["LteUeRrc"]
        RRCPROTOCOL["MmWaveLteRrcProtocolReal"]
    end
    
    subgraph "PHY/MAC Components"
        UEPHY["MmWaveUePhy"]
        ENBPHY["MmWaveEnbPhy"]
        UEMAC["MmWaveUeMac"]
        ENBMAC["MmWaveEnbMac"]
        SPECTRUMPHY["MmWaveSpectrumPhy"]
    end
    
    subgraph "Schedulers"
        FLEXTTIMACSCHED["MmWaveFlexTtiMacScheduler"]
        PFMACSCHED["MmWaveFlexTtiPfMacScheduler"]
        MAXRATEMACSCHED["MmWaveFlexTtiMaxRateMacScheduler"]
        MAXWEIGHTMACSCHED["MmWaveFlexTtiMaxWeightMacScheduler"]
    end
    
    subgraph "Channel Models"
        THREEGPPCHANNELMODEL["ThreeGppChannelModel"]
        BEAMFORMINGMODEL["MmWaveBeamformingModel"]
    end
    
    MMWAVEHELPER --> UENETDEV
    MMWAVEHELPER --> ENBNETDEV
    MMWAVEHELPER --> MCUENETDEV
    MMWAVEHELPER --> ENBRRC
    MMWAVEHELPER --> UERRC
    MMWAVEHELPER --> FLEXTTIMACSCHED
    MMWAVEHELPER --> THREEGPPCHANNELMODEL
    MMWAVEHELPER --> BEAMFORMINGMODEL
    MMWAVEHELPER --> EPCHELPER
    
    UENETDEV --> UEPHY
    UENETDEV --> UEMAC
    UENETDEV --> UERRC
    
    ENBNETDEV --> ENBPHY
    ENBNETDEV --> ENBMAC
    ENBNETDEV --> ENBRRC
    
    MCUENETDEV -.-> UENETDEV
    
    ENBMAC --> FLEXTTIMACSCHED
    
    FLEXTTIMACSCHED <|-- PFMACSCHED
    FLEXTTIMACSCHED <|-- MAXRATEMACSCHED
    FLEXTTIMACSCHED <|-- MAXWEIGHTMACSCHED
    
    UEPHY --> SPECTRUMPHY
    ENBPHY --> SPECTRUMPHY
    
    ENBRRC <--> RRCPROTOCOL
    UERRC <--> RRCPROTOCOL
    
    STATSCONNECTOR --> ENBRRC
    STATSCONNECTOR --> UERRC
```

Sources: [src/mmwave/helper/mmwave-helper.h:97-150](), [src/mmwave/helper/mmwave-helper.cc:80-113](), [src/mmwave/model/mmwave-spectrum-phy.h:151-165](), [src/mmwave/model/mmwave-enb-phy.h:60-80]()

### Helper Classes

The module provides several helper classes to simplify the setup and configuration of mmWave simulations:

- **MmWaveHelper**: The main helper class that orchestrates the creation and configuration of devices, channels, and the entire mmWave network. It provides methods for installing network devices, configuring the channel model, setting up the beamforming model, and more.
- **MmWavePointToPointEpcHelper**: Extends the EpcHelper to support mmWave networks, providing methods for connecting mmWave base stations to the core network.
- **MmWaveBearerStatsConnector**: Collects and reports statistics related to data bearers in mmWave networks.

### Device Classes

- **MmWaveUeNetDevice**: Represents a user equipment (UE) device in the mmWave network.
- **MmWaveEnbNetDevice**: Represents a base station (eNB) device in the mmWave network.
- **McUeNetDevice**: Represents a multi-connectivity UE that can connect to both mmWave and LTE networks.

### PHY/MAC Components

- **MmWaveSpectrumPhy**: Handles the transmission and reception of signals through the spectrum channel. It implements the physical layer procedures for mmWave communications.
- **MmWaveEnbPhy**: Implements the physical layer for base stations.
- **MmWaveUePhy**: Implements the physical layer for user equipment.
- **MmWaveEnbMac**: Implements the MAC layer for base stations.
- **MmWaveUeMac**: Implements the MAC layer for user equipment.

### Channel Models

The module supports various channel models for mmWave communications:
- **3GPP Channel Model**: Based on the 3GPP TR 38.901 specifications.
- **Buildings Obstacle Model**: Models buildings as obstacles for mmWave propagation.
- **Ray Tracing**: Supports ray tracing capabilities for accurate mmWave propagation modeling.

## Data Flow and Initialization

The following diagram illustrates the typical data flow in a mmWave network simulation:

```mermaid
graph TB
    subgraph "Simulation Setup Flow"
        START(["Start Simulation"])
        PARSEARGS["Parse Command-Line Arguments"]
        CONFIGPARAMS["Configure Default Parameters"]
        CREATEHELPERS["Create MmWaveHelper and EpcHelper"]
        CONFIGHELPERS["Configure Helpers"]
        SETUPINTERNET["Setup Internet Stack"]
        CREATENODES["Create Nodes"]
        INSTALLMOBILITY["Install Mobility Models"]
        CREATEBUILDINGS["Create Buildings (Optional)"]
        INSTALLDEVICES["Install eNB and UE Devices"]
        ATTACHUES["Attach UEs to eNBs"]
        ASSIGNIP["Assign IP Addresses"]
        INSTALLAPPS["Install Applications"]
        CONFIGTRACING["Configure Tracing and Statistics"]
        RUNSIM["Run Simulation"]
        PROCESSRESULTS["Process Results"]
        END(["End Simulation"])
        
        START --> PARSEARGS
        PARSEARGS --> CONFIGPARAMS
        CONFIGPARAMS --> CREATEHELPERS
        CREATEHELPERS --> CONFIGHELPERS
        CONFIGHELPERS --> SETUPINTERNET
        SETUPINTERNET --> CREATENODES
        CREATENODES --> INSTALLMOBILITY
        INSTALLMOBILITY --> CREATEBUILDINGS
        CREATEBUILDINGS --> INSTALLDEVICES
        INSTALLDEVICES --> ATTACHUES
        ATTACHUES --> ASSIGNIP
        ASSIGNIP --> INSTALLAPPS
        INSTALLAPPS --> CONFIGTRACING
        CONFIGTRACING --> RUNSIM
        RUNSIM --> PROCESSRESULTS
        PROCESSRESULTS --> END
    end
```

Sources: [src/mmwave/examples/qd-channel-full-stack-example.cc:50-213]()

The initialization and configuration of the mmWave module typically follow these steps:

1. **Configure Default Parameters**: Set default parameters for the mmWave module, including channel model, scheduler type, error model, and other physical layer parameters.

2. **Create Helper Classes**: Create instances of MmWaveHelper and EpcHelper to simplify the setup.

3. **Configure Helpers**: Configure the helpers with specific parameters such as antenna configurations, beamforming models, and channel models.

4. **Create and Configure Nodes**: Create node containers for UEs and eNBs, and configure their mobility models.

5. **Install Devices**: Install mmWave devices on nodes using the MmWaveHelper.

6. **Attach UEs to eNBs**: Establish connections between UEs and base stations.

7. **Configure Applications**: Set up applications to generate traffic in the network.

8. **Configure Tracing**: Set up tracing to collect performance metrics.

## Key Classes and Their Roles

### MmWaveSpectrumPhy

The `MmWaveSpectrumPhy` class is a critical component of the mmWave module that handles the transmission and reception of signals through the spectrum channel. It inherits from `SpectrumPhy` and implements the physical layer procedures for mmWave communications.

Key functions include:
- **StartTx**: Handles the transmission of data and control signals.
- **StartRx**: Processes incoming signals, determining if they carry data or control information.
- **UpdateSinrPerceived**: Updates the SINR (Signal-to-Interference-plus-Noise Ratio) measurements.
- **AddExpectedTb**: Registers an expected transport block for reception.

Sources: [src/mmwave/model/mmwave-spectrum-phy.h:151-344](), [src/mmwave/model/mmwave-spectrum-phy.cc:73-183]()

### MmWaveEnbPhy and MmWaveUePhy

These classes implement the physical layer for base stations and user equipment, respectively. They handle operations such as:
- Slot and subframe management
- Control message processing
- HARQ (Hybrid Automatic Repeat Request) feedback
- Channel quality reporting

Sources: [src/mmwave/model/mmwave-enb-phy.h:60-257]()

### MmWaveHelper

The `MmWaveHelper` class is the main helper class for setting up mmWave simulations. It provides methods for:
- Installing and configuring devices
- Setting channel and propagation models
- Configuring beamforming
- Managing carrier aggregation
- Attaching UEs to eNBs
- Enabling statistics collection

Sources: [src/mmwave/helper/mmwave-helper.h:97-519](), [src/mmwave/helper/mmwave-helper.cc:80-113]()

## Related Modules and Extensions

The ns3-mmwave module has been extended with several additional functionalities through related modules:

- **MilliCar**: An ns-3 module for simulating mmWave NR V2X networks.
- **mmWave UE Energy Consumption**: A module for analyzing energy consumption behavior of mmWave UEs.
- **ns3-mmwave-iab**: An extension adding wireless relaying capabilities and in-band relaying at mmWave frequencies.

For more detailed information on specific components of the ns3-mmwave module, please refer to the corresponding wiki pages dedicated to each subsystem.

Sources: [README.md:42-46]()

---

# Page: Key Features

# Key Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/mmwave/doc/mmwave-doc.md](src/mmwave/doc/mmwave-doc.md)
- [src/mmwave/examples/mmwave-amc-test.cc](src/mmwave/examples/mmwave-amc-test.cc)
- [src/mmwave/examples/mmwave-amc-test2.cc](src/mmwave/examples/mmwave-amc-test2.cc)
- [src/mmwave/examples/mmwave-ca-diff-bandwidth.cc](src/mmwave/examples/mmwave-ca-diff-bandwidth.cc)
- [src/mmwave/examples/mmwave-ca-same-bandwidth.cc](src/mmwave/examples/mmwave-ca-same-bandwidth.cc)
- [src/mmwave/examples/mmwave-epc-amc-test.cc](src/mmwave/examples/mmwave-epc-amc-test.cc)
- [src/mmwave/examples/mmwave-epc-tdma.cc](src/mmwave/examples/mmwave-epc-tdma.cc)
- [src/mmwave/examples/mmwave-example.cc](src/mmwave/examples/mmwave-example.cc)
- [src/mmwave/examples/mmwave-simple-epc-ipv6.cc](src/mmwave/examples/mmwave-simple-epc-ipv6.cc)
- [src/mmwave/examples/mmwave-simple-epc.cc](src/mmwave/examples/mmwave-simple-epc.cc)
- [src/mmwave/examples/mmwave-tcp-building-example.cc](src/mmwave/examples/mmwave-tcp-building-example.cc)
- [src/mmwave/examples/mmwave-tcp-example.cc](src/mmwave/examples/mmwave-tcp-example.cc)
- [src/mmwave/examples/mmwave-tdma.cc](src/mmwave/examples/mmwave-tdma.cc)
- [src/mmwave/examples/qd-channel-full-stack-example.cc](src/mmwave/examples/qd-channel-full-stack-example.cc)
- [src/mmwave/helper/mc-stats-calculator.cc](src/mmwave/helper/mc-stats-calculator.cc)
- [src/mmwave/helper/mmwave-helper.cc](src/mmwave/helper/mmwave-helper.cc)
- [src/mmwave/helper/mmwave-helper.h](src/mmwave/helper/mmwave-helper.h)
- [src/mmwave/model/mmwave-enb-phy.h](src/mmwave/model/mmwave-enb-phy.h)
- [src/mmwave/model/mmwave-interference.cc](src/mmwave/model/mmwave-interference.cc)
- [src/mmwave/model/mmwave-spectrum-phy.cc](src/mmwave/model/mmwave-spectrum-phy.cc)
- [src/mmwave/model/mmwave-spectrum-phy.h](src/mmwave/model/mmwave-spectrum-phy.h)

</details>



This page provides an overview of the key features of the ns3-mmwave module, which enables simulation of 5G cellular networks operating at millimeter wave (mmWave) frequencies. The module extends ns-3 with a comprehensive framework for realistic modeling of mmWave communications, including detailed channel models, physical and MAC layer implementations, and integration with the core network.

## Overview of Key Features

The ns3-mmwave module offers the following major capabilities:

| Feature Category | Key Components |
|------------------|----------------|
| Channel Modeling | 3GPP TR 38.901 model, Ray tracing, Building-based obstacles |
| PHY Layer | Customizable frame structure, Multiple numerologies, OFDM-based |
| MAC Layer | Flexible TTI schedulers, TDD support, Carrier Aggregation |
| Higher Layers | RLC with re-segmentation, PDCP with low-latency options |
| Multi-RAT Support | Dual connectivity with LTE, Fast secondary cell handover |
| Core Network | EPC integration, MME implementation |

Let's explore each of these feature categories in more detail.

## Protocol Stack Architecture

The mmWave module implements a full protocol stack following the 3GPP specifications for 5G NR.

```mermaid
graph TD
    subgraph "Application Layer"
        APL["Applications"]
    end

    subgraph "Internet Layer"
        TCP["TCP/UDP"]
        IP["IP"]
    end

    subgraph "PDCP Layer"
        PDCP["PDCP"]
    end

    subgraph "RLC Layer"
        RLC_AM["RLC AM"]
        RLC_UM["RLC UM Low Latency"]
    end

    subgraph "MAC Layer"
        MAC_SCHED["MAC Schedulers"]
        MAC_SCHED -->|implements| PF["MmWaveFlexTtiPfMacScheduler"]
        MAC_SCHED -->|implements| MR["MmWaveFlexTtiMaxRateMacScheduler"]
        MAC_SCHED -->|implements| MW["MmWaveFlexTtiMaxWeightMacScheduler"]
        
        ENB_MAC["MmWaveEnbMac"]
        UE_MAC["MmWaveUeMac"]
    end

    subgraph "PHY Layer"
        ENB_PHY["MmWaveEnbPhy"]
        UE_PHY["MmWaveUePhy"]
        SPECTRUM["MmWaveSpectrumPhy"]
        BF["BeamformingModel"]
        BF -->|implements| SVD["MmWaveSvdBeamforming"]
        BF -->|implements| DFT["MmWaveDftBeamforming"]
    end

    subgraph "Channel Layer"
        CHANNEL["SpectrumChannel"]
        PROP_LOSS["PropagationLossModel"]
        PROP_LOSS -->|implements| THREE_GPP["ThreeGppPropagationLossModel"]
        SPECTRUM_LOSS["SpectrumPropagationLossModel"]
        SPECTRUM_LOSS -->|implements| THREE_GPP_SPECTRUM["ThreeGppSpectrumPropagationLossModel"]
    end

    APL <--> TCP
    TCP <--> IP
    IP <--> PDCP
    PDCP <--> RLC_AM
    PDCP <--> RLC_UM
    RLC_AM <--> ENB_MAC
    RLC_UM <--> ENB_MAC
    RLC_AM <--> UE_MAC
    RLC_UM <--> UE_MAC
    
    ENB_MAC <--> ENB_PHY
    UE_MAC <--> UE_PHY
    
    ENB_PHY <--> SPECTRUM
    UE_PHY <--> SPECTRUM
    
    BF --- SPECTRUM
    
    SPECTRUM <--> CHANNEL
    PROP_LOSS --- CHANNEL
    SPECTRUM_LOSS --- CHANNEL
```

Sources: [src/mmwave/helper/mmwave-helper.cc:75-110](). [src/mmwave/model/mmwave-spectrum-phy.h:151-344](). [src/mmwave/model/mmwave-enb-phy.h:60-134]().

## Channel Models

The mmWave module provides several channel models that accurately capture the unique propagation characteristics of mmWave frequencies:

1. **3GPP Channel Model** - Implementation of the 3GPP TR 38.901 channel model for frequencies between 0.5 and 100 GHz
2. **Building-aware Propagation** - Models signal propagation through buildings and obstacles
3. **Ray Tracing** - Support for importing ray tracing data for high-precision propagation modeling

The channel model implementation is highly configurable through the `MmWaveHelper` class:

```mermaid
graph TB
    subgraph "Channel Model Setup"
        HELPER["MmWaveHelper"]
        HELPER -->|"SetChannelConditionModelType()"| CHANNEL_COND["ChannelConditionModel"]
        HELPER -->|"SetPathlossModelType()"| PL_MODEL["PropagationLossModel"]
        HELPER -->|"SetChannelModelType()"| SPECTRUM_MODEL["SpectrumPropagationLossModel"]
        
        CHANNEL_COND -->|implements| ALWAYS_LOS["AlwaysLosChannelConditionModel"]
        CHANNEL_COND -->|implements| NEVER_LOS["NeverLosChannelConditionModel"]
        CHANNEL_COND -->|implements| BUILDING_COND["BuildingsChannelConditionModel"]
        
        PL_MODEL -->|implements| THREE_GPP_PL["ThreeGppUmaPropagationLossModel"]
        PL_MODEL -->|implements| MM_PL["MmWavePropagationLossModel"]
        
        SPECTRUM_MODEL -->|implements| THREE_GPP_SPEC["ThreeGppSpectrumPropagationLossModel"]
        
        HELPER -->|"MmWaveChannelModelInitialization()"| INIT_CHANNEL["Initialize Channel"]
    end
```

Sources: [src/mmwave/helper/mmwave-helper.cc:339-444](). [src/mmwave/helper/mmwave-helper.cc:524-572]().

## PHY Layer Features

The mmWave module implements a flexible physical layer with support for various 5G NR numerologies and frame structures:

### Flexible Frame Structure and Numerology Support

The module provides flexible configuration of the frame structure through the `MmWavePhyMacCommon` class, which allows customization of:
- Subcarrier spacing
- Symbols per slot
- Number of resource blocks
- TTI (Transmission Time Interval)

### Beamforming Models

The module includes sophisticated beamforming models that accurately simulate directional transmissions essential for mmWave communication:

```mermaid
graph LR
    subgraph "Beamforming Models"
        BF_MODEL["MmWaveBeamformingModel"]
        BF_MODEL -->|implements| SVD_BF["MmWaveSvdBeamforming"]
        BF_MODEL -->|implements| DFT_BF["MmWaveDftBeamforming"]
        
        ANTENNA["PhasedArrayModel"]
        ANTENNA -->|implements| UPA["UniformPlanarArray"]
        
        CODEBOOK["BeamformingCodebook"]
        CODEBOOK -->|implements| FILE_CODEBOOK["FileBeamformingCodebook"]
        
        BF_MODEL --- ANTENNA
        BF_MODEL --- CODEBOOK
    end
```

Sources: [src/mmwave/helper/mmwave-helper.cc:100-110](). [src/mmwave/helper/mmwave-helper.cc:457-464](). [src/mmwave/model/mmwave-spectrum-phy.cc:215-240]().

### Error Models

The PHY layer includes error models for accurate simulation of transmission errors:

| Error Model | Description |
|-------------|-------------|
| `MmWaveEesmIrT1` | Error model based on Effective Exponential SINR Mapping (EESM) |
| `MmWaveLteMiErrorModel` | Error model based on Mutual Information (MI) |

Sources: [src/mmwave/model/mmwave-spectrum-phy.cc:123-126](). [src/mmwave/model/mmwave-spectrum-phy.cc:607-626]().

## MAC Layer Features

The mmWave module provides a rich set of MAC layer capabilities:

### Scheduling Algorithms

The module includes multiple scheduling algorithms that can be configured through the `MmWaveHelper`:

| Scheduler | Description |
|-----------|-------------|
| `MmWaveFlexTtiMacScheduler` | Base scheduler with flexible TTI |
| `MmWaveFlexTtiPfMacScheduler` | Proportional Fair scheduler |
| `MmWaveFlexTtiMaxRateMacScheduler` | Maximum rate scheduler |
| `MmWaveFlexTtiMaxWeightMacScheduler` | Maximum weight scheduler |

Sources: [src/mmwave/helper/mmwave-helper.cc:139-146](). [src/mmwave/helper/mmwave-helper.cc:638-650]().

### Carrier Aggregation

The module supports carrier aggregation, allowing the use of multiple component carriers for increased bandwidth:

```mermaid
graph TD
    subgraph "Carrier Aggregation Setup"
        HELPER["MmWaveHelper"]
        HELPER -->|"SetCcPhyParams()"| CC_MAP["ComponentCarrierMap"]
        
        CC_MAP --- CC0["MmWaveComponentCarrier (Primary)"]
        CC_MAP --- CC1["MmWaveComponentCarrier (Secondary)"]
        
        CC0 --- PHY_MAC0["MmWavePhyMacCommon"]
        CC1 --- PHY_MAC1["MmWavePhyMacCommon"]
        
        HELPER -->|"SetEnbComponentCarrierManagerType()"| CC_MANAGER["ComponentCarrierManager"]
        CC_MANAGER -->|implements| NOOP["MmWaveNoOpComponentCarrierManager"]
        CC_MANAGER -->|implements| RR["MmWaveRrComponentCarrierManager"]
        
        HELPER -->|"UseCa=true"| ENABLE_CA["Enable CA"]
    end
```

Sources: [src/mmwave/helper/mmwave-helper.cc:245-258](). [src/mmwave/helper/mmwave-helper.cc:735-746](). [src/mmwave/examples/mmwave-ca-diff-bandwidth.cc:56-109]().

### HARQ Support

The module implements Hybrid ARQ (HARQ) for error correction and recovery:

- Configurable through `MmWaveHelper::SetHarqEnabled()`
- Integrated with the physical layer via `MmWaveHarqPhy`
- Feedback mechanisms for both downlink and uplink

Sources: [src/mmwave/helper/mmwave-helper.cc:710-720](). [src/mmwave/model/mmwave-spectrum-phy.cc:877-808]().

## Multi-RAT and Mobility Support

### Dual Connectivity

The module supports dual connectivity between LTE and mmWave networks, allowing UEs to simultaneously connect to both technologies:

```mermaid
graph TD
    subgraph "Dual Connectivity"
        MCUE["McUeNetDevice"]
        MCUE --- LTE_UE["LteUeNetDevice"]
        MCUE --- MMW_UE["MmWaveUeNetDevice"]
        
        LTE_ENB["LteEnbNetDevice"]
        MMW_ENB["MmWaveEnbNetDevice"]
        
        MCUE -->|"Primary connection"| LTE_ENB
        MCUE -->|"Secondary connection"| MMW_ENB
        
        HELPER["MmWaveHelper"]
        HELPER -->|"InstallMcUeDevice()"| MCUE
        HELPER -->|"InstallLteEnbDevice()"| LTE_ENB
        HELPER -->|"InstallEnbDevice()"| MMW_ENB
    end
```

Sources: [src/mmwave/helper/mmwave-helper.cc:777-785](). [src/mmwave/helper/mmwave-helper.cc:836-932]().

### Handover Support

The module provides handover capabilities between cells with support for:
- Signal measurement and filtering
- Handover algorithms
- Fast secondary cell handover in dual connectivity scenarios

Sources: [src/mmwave/helper/mmwave-helper.cc:686-694](). [src/mmwave/helper/mc-stats-calculator.cc:120-157]().

## Integration with EPC and Core Network

The mmWave module integrates with the Evolved Packet Core (EPC) to provide end-to-end network simulation:

```mermaid
graph TD
    subgraph "EPC Integration"
        HELPER["MmWaveHelper"]
        EPC["MmWavePointToPointEpcHelper"]
        PGW["PGW"]
        SGW["SGW"]
        MME["MME"]
        
        HELPER -->|"SetEpcHelper()"| EPC
        EPC --- PGW
        EPC --- SGW
        EPC --- MME
        
        ENB["MmWaveEnbNetDevice"]
        UE["MmWaveUeNetDevice"]
        
        INTERNET["Internet"]
        
        ENB --- S1_U["S1-U Interface"]
        S1_U --- SGW
        SGW --- PGW
        PGW --- INTERNET
        
        UE --- RADIO["Radio Link"]
        RADIO --- ENB
    end
```

Sources: [src/mmwave/examples/mmwave-simple-epc.cc:76-81](). [src/mmwave/examples/mmwave-epc-tdma.cc:95-97]().

## Configuration and Usage

The module is designed to be flexible and highly configurable. The main entry point for using the module is the `MmWaveHelper` class, which provides methods to:

1. Configure channel models
2. Set up beamforming parameters
3. Configure schedulers
4. Install devices on nodes
5. Enable traces for statistics collection

Example usage:

```cpp
// Create and configure the mmWave helper
Ptr<MmWaveHelper> mmwaveHelper = CreateObject<MmWaveHelper>();
mmwaveHelper->SetSchedulerType("ns3::MmWaveFlexTtiMacScheduler");
mmwaveHelper->SetPathlossModelType("ns3::ThreeGppUmaPropagationLossModel");
mmwaveHelper->SetChannelModelType("ns3::ThreeGppSpectrumPropagationLossModel");
mmwaveHelper->SetHarqEnabled(true);

// Create and install devices
NodeContainer enbNodes;
NodeContainer ueNodes;
enbNodes.Create(1);
ueNodes.Create(1);

// Install mobility models
// ...

// Install mmWave devices
NetDeviceContainer enbDevs = mmwaveHelper->InstallEnbDevice(enbNodes);
NetDeviceContainer ueDevs = mmwaveHelper->InstallUeDevice(ueNodes);

// Attach UEs to eNBs
mmwaveHelper->AttachToClosestEnb(ueDevs, enbDevs);

// Enable traces
mmwaveHelper->EnableTraces();
```

Sources: [src/mmwave/examples/mmwave-simple-epc.cc:76-204](). [src/mmwave/examples/mmwave-example.cc:58-96]().

## Conclusion

The ns3-mmwave module provides a comprehensive framework for simulating 5G mmWave networks with realistic channel models, a complete protocol stack, and integration with core network elements. Its modular design allows for high configurability and extensibility, making it suitable for a wide range of research scenarios.

For information about specific examples, see the examples directory which includes scenarios for carrier aggregation, TCP over mmWave, buildings and obstacles, and more.

Sources: [README.md:1-72]().

---

# Page: Architecture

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

# Page: Protocol Stack

# Protocol Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lte/model/lte-enb-rrc.cc](src/lte/model/lte-enb-rrc.cc)
- [src/lte/model/lte-enb-rrc.h](src/lte/model/lte-enb-rrc.h)
- [src/lte/model/lte-rlc-am-header.cc](src/lte/model/lte-rlc-am-header.cc)
- [src/lte/model/lte-rlc-am.cc](src/lte/model/lte-rlc-am.cc)
- [src/lte/model/lte-rlc-am.h](src/lte/model/lte-rlc-am.h)
- [src/lte/model/lte-rlc-um-lowlat.cc](src/lte/model/lte-rlc-um-lowlat.cc)
- [src/lte/model/lte-rlc-um-lowlat.h](src/lte/model/lte-rlc-um-lowlat.h)
- [src/lte/model/lte-ue-rrc.cc](src/lte/model/lte-ue-rrc.cc)
- [src/lte/model/lte-ue-rrc.h](src/lte/model/lte-ue-rrc.h)
- [src/mmwave/helper/mmwave-helper.cc](src/mmwave/helper/mmwave-helper.cc)
- [src/mmwave/helper/mmwave-helper.h](src/mmwave/helper/mmwave-helper.h)
- [src/mmwave/model/mmwave-enb-mac.cc](src/mmwave/model/mmwave-enb-mac.cc)
- [src/mmwave/model/mmwave-enb-mac.h](src/mmwave/model/mmwave-enb-mac.h)
- [src/mmwave/model/mmwave-enb-phy.cc](src/mmwave/model/mmwave-enb-phy.cc)
- [src/mmwave/model/mmwave-enb-phy.h](src/mmwave/model/mmwave-enb-phy.h)
- [src/mmwave/model/mmwave-phy-mac-common.cc](src/mmwave/model/mmwave-phy-mac-common.cc)
- [src/mmwave/model/mmwave-phy-mac-common.h](src/mmwave/model/mmwave-phy-mac-common.h)
- [src/mmwave/model/mmwave-phy-sap.h](src/mmwave/model/mmwave-phy-sap.h)
- [src/mmwave/model/mmwave-phy.cc](src/mmwave/model/mmwave-phy.cc)
- [src/mmwave/model/mmwave-phy.h](src/mmwave/model/mmwave-phy.h)
- [src/mmwave/model/mmwave-spectrum-phy.cc](src/mmwave/model/mmwave-spectrum-phy.cc)
- [src/mmwave/model/mmwave-spectrum-phy.h](src/mmwave/model/mmwave-spectrum-phy.h)
- [src/mmwave/model/mmwave-ue-mac.cc](src/mmwave/model/mmwave-ue-mac.cc)
- [src/mmwave/model/mmwave-ue-mac.h](src/mmwave/model/mmwave-ue-mac.h)
- [src/mmwave/model/mmwave-ue-phy.cc](src/mmwave/model/mmwave-ue-phy.cc)
- [src/mmwave/model/mmwave-ue-phy.h](src/mmwave/model/mmwave-ue-phy.h)

</details>



This document provides a comprehensive overview of the protocol stack architecture in the ns3-mmwave module. It describes the various layers from the Physical (PHY) layer up to the Application layer, their functionalities, and how they interact with each other. For information about the specific implementation of dual connectivity between LTE and mmWave networks, see [Dual Connectivity](#2.2).

## Protocol Stack Architecture

The ns3-mmwave module implements a full protocol stack based on the 3GPP specifications for mmWave communications in 5G networks. The protocol stack follows a layered architecture similar to LTE but with specific adaptations for mmWave communications.

```mermaid
graph TB
    subgraph "Application Layer"
        App["Applications"]
    end
    
    subgraph "Network Layer"
        IP["IP Stack"]
    end
    
    subgraph "PDCP Layer"
        PDCP["PDCP (LtePdcp/McEnbPdcp)"]
    end
    
    subgraph "RLC Layer"
        RLC_AM["RLC AM (LteRlcAm)"]
        RLC_UM["RLC UM Low Latency (LteRlcUmLowLat)"]
    end
    
    subgraph "MAC Layer"
        ENB_MAC["MmWaveEnbMac"]
        UE_MAC["MmWaveUeMac"]
        Schedulers["Mac Schedulers"]
        Schedulers -->|implements| PF["MmWaveFlexTtiPfMacScheduler"]
        Schedulers -->|implements| MaxRate["MmWaveFlexTtiMaxRateMacScheduler"]
        Schedulers -->|implements| MaxWeight["MmWaveFlexTtiMaxWeightMacScheduler"]
    end
    
    subgraph "PHY Layer"
        ENB_PHY["MmWaveEnbPhy"]
        UE_PHY["MmWaveUePhy"]
        SpectrumPhy["MmWaveSpectrumPhy"]
        BeamformingModels["MmWaveBeamformingModel"]
        ChannelModels["ThreeGppChannelModel"]
    end
    
    App <--> IP
    IP <--> PDCP
    PDCP <--> RLC_AM
    PDCP <--> RLC_UM
    RLC_AM <--> ENB_MAC
    RLC_AM <--> UE_MAC
    RLC_UM <--> ENB_MAC
    RLC_UM <--> UE_MAC
    Schedulers --- ENB_MAC
    ENB_MAC <--> ENB_PHY
    UE_MAC <--> UE_PHY
    ENB_PHY <--> SpectrumPhy
    UE_PHY <--> SpectrumPhy
    BeamformingModels --- SpectrumPhy
    ChannelModels --- SpectrumPhy
```

Sources: [src/mmwave/helper/mmwave-helper.cc:63-270](src/mmwave/helper/mmwave-helper.cc:63-270), [src/mmwave/model/mmwave-phy-mac-common.h:42-95](src/mmwave/model/mmwave-phy-mac-common.h:42-95)

## Data and Control Plane

The protocol stack is divided into two planes:

1. **Data Plane**: Responsible for user data transmission
2. **Control Plane**: Responsible for signaling and control functions

```mermaid
graph TB
    subgraph "Data Plane"
        subgraph "UE Side"
            UeApp["Application"]
            UeIp["IP Layer"]
            UePdcp["PDCP Layer"]
            UeRlc["RLC Layer"]
            UeMac["MmWaveUeMac"]
            UePhy["MmWaveUePhy"]
        end
        
        subgraph "eNB Side"
            EnbPhy["MmWaveEnbPhy"]
            EnbMac["MmWaveEnbMac"]
            EnbRlc["RLC Layer"]
            EnbPdcp["PDCP Layer"]
            EnbIp["IP Layer"]
            RemoteHost["Remote Host"]
        end
    end
    
    subgraph "Control Plane"
        UeRrc["LteUeRrc"]
        EnbRrc["LteEnbRrc"]
        RrcProtocol["MmWaveLteRrcProtocolReal"]
    end
    
    UeApp <--> UeIp
    UeIp <--> UePdcp
    UePdcp <--> UeRlc
    UeRlc <--> UeMac
    UeMac <--> UePhy
    UePhy <---> EnbPhy
    EnbPhy <--> EnbMac
    EnbMac <--> EnbRlc
    EnbRlc <--> EnbPdcp
    EnbPdcp <--> EnbIp
    EnbIp <--> RemoteHost
    
    UePdcp <--> UeRrc
    EnbPdcp <--> EnbRrc
    UeRrc <--> RrcProtocol
    RrcProtocol <--> EnbRrc
```

Sources: [src/lte/model/lte-ue-rrc.cc:136-167](src/lte/model/lte-ue-rrc.cc:136-167), [src/lte/model/lte-enb-rrc.cc:113-140](src/lte/model/lte-enb-rrc.cc:113-140)

## Physical Layer (PHY)

The PHY layer is responsible for transmitting and receiving signals over the air interface. In the mmWave module, it handles beamforming, channel modeling, and spectrum-related functionalities.

### Key Classes:

- **MmWaveEnbPhy**: Implements the PHY layer functionality for the evolved NodeB (base station).
- **MmWaveUePhy**: Implements the PHY layer functionality for the User Equipment.
- **MmWaveSpectrumPhy**: Handles the spectrum-related aspects of signal transmission and reception.
- **MmWaveBeamformingModel**: Implements beamforming algorithms for directional transmission and reception.
- **ThreeGppChannelModel**: Implements the 3GPP channel model for mmWave communications.

The PHY layer is implemented using a numerology-based approach, where the frame structure is defined in terms of frames, subframes, slots, and OFDM symbols.

```mermaid
graph TD
    PhyLayer["PHY Layer"]
    PhyLayer -->|implements| TTI["Time-Domain Structure"]
    PhyLayer -->|implements| ResourceAlloc["Resource Allocation"]
    PhyLayer -->|implements| Beamforming["Beamforming"]
    
    TTI -->|contains| Frame["Frame"]
    Frame -->|contains| Subframe["Subframe"]
    Subframe -->|contains| Slot["Slot"]
    Slot -->|contains| Symbol["OFDM Symbol"]
    
    ResourceAlloc -->|uses| RB["Resource Block"]
    
    Beamforming -->|uses| PhasedArray["Phased Array Antenna"]
    Beamforming -->|implements| SvdBeamforming["SVD Beamforming"]
```

Sources: [src/mmwave/model/mmwave-phy.cc:63-150](src/mmwave/model/mmwave-phy.cc:63-150), [src/mmwave/model/mmwave-ue-phy.cc:84-150](src/mmwave/model/mmwave-ue-phy.cc:84-150), [src/mmwave/model/mmwave-enb-phy.cc:74-166](src/mmwave/model/mmwave-enb-phy.cc:74-166), [src/mmwave/model/mmwave-spectrum-phy.cc:70-135](src/mmwave/model/mmwave-spectrum-phy.cc:70-135)

## Medium Access Control Layer (MAC)

The MAC layer manages access to the shared radio resources. It handles scheduling, HARQ processes, and buffer status reporting.

### Key Classes:

- **MmWaveEnbMac**: Implements the MAC layer functionality for the eNB.
- **MmWaveUeMac**: Implements the MAC layer functionality for the UE.
- **MmWaveFlexTtiMacScheduler**: Base class for MAC schedulers.
- **MmWaveFlexTtiPfMacScheduler**: Implements the Proportional Fair scheduling algorithm.
- **MmWaveFlexTtiMaxRateMacScheduler**: Implements the Maximum Rate scheduling algorithm.
- **MmWaveFlexTtiMaxWeightMacScheduler**: Implements the Maximum Weight scheduling algorithm.

The MAC layer uses a flexible TTI scheduling approach, where the transmission time intervals can be dynamically assigned based on the scheduling algorithm.

```mermaid
graph TD
    MacLayer["MAC Layer"]
    MacLayer -->|implements| Scheduling["Scheduling"]
    MacLayer -->|implements| HarqProcess["HARQ Processes"]
    MacLayer -->|implements| BufferStatus["Buffer Status Reporting"]
    
    Scheduling -->|uses| FlexTti["Flexible TTI Scheduler"]
    FlexTti -->|implements| PF["Proportional Fair"]
    FlexTti -->|implements| MaxRate["Maximum Rate"]
    FlexTti -->|implements| MaxWeight["Maximum Weight"]
    
    HarqProcess -->|has| UlHarq["UL HARQ"]
    HarqProcess -->|has| DlHarq["DL HARQ"]
    
    BufferStatus -->|uses| BSR["Buffer Status Report"]
```

Sources: [src/mmwave/model/mmwave-ue-mac.cc:52-191](src/mmwave/model/mmwave-ue-mac.cc:52-191), [src/mmwave/model/mmwave-enb-mac.cc:52-200](src/mmwave/model/mmwave-enb-mac.cc:52-200)

## Radio Link Control Layer (RLC)

The RLC layer provides reliable data transfer services to the higher layers. It handles segmentation, reassembly, and error correction.

### Key Classes:

- **LteRlcAm**: Implements the RLC Acknowledged Mode (AM), which provides reliable data transfer with retransmissions.
- **LteRlcUmLowLat**: Implements the RLC Unacknowledged Mode with Low Latency (UM-LL), which provides unreliable data transfer with reduced latency.

```mermaid
graph TD
    RlcLayer["RLC Layer"]
    RlcLayer -->|implements| AM["Acknowledged Mode (AM)"]
    RlcLayer -->|implements| UM["Unacknowledged Mode (UM)"]
    
    AM -->|functions| AMFunctions["Segmentation, Reassembly, ARQ"]
    UM -->|functions| UMFunctions["Segmentation, Reassembly"]
    
    AMFunctions -->|uses| StatusPDU["Status PDU"]
    AMFunctions -->|uses| RetxBuffer["Retransmission Buffer"]
    
    UMFunctions -->|optimized| LowLatency["Low Latency"]
```

Sources: [src/lte/model/lte-rlc-am.cc:47-200](src/lte/model/lte-rlc-am.cc:47-200), [src/lte/model/lte-rlc-um-lowlat.cc:1-50](src/lte/model/lte-rlc-um-lowlat.cc:1-50)

## Packet Data Convergence Protocol Layer (PDCP)

The PDCP layer handles header compression, security, and in-order delivery of packets.

### Key Classes:

- **LtePdcp**: Base class for PDCP functionality.
- **McEnbPdcp**: Extended PDCP for multi-connectivity scenarios.

The PDCP layer also interfaces with the RRC layer for signaling radio bearers (SRBs) and with the IP layer for data radio bearers (DRBs).

```mermaid
graph TD
    PdcpLayer["PDCP Layer"]
    PdcpLayer -->|functions| HeaderComp["Header Compression"]
    PdcpLayer -->|functions| Security["Security (Ciphering, Integrity)"]
    PdcpLayer -->|functions| InOrderDelivery["In-Order Delivery"]
    
    PdcpLayer -->|supports| MC["Multi-Connectivity"]
    MC -->|uses| McEnbPdcp["McEnbPdcp"]
    
    PdcpLayer -->|interfaces| RRC["RRC Layer"]
    PdcpLayer -->|interfaces| IP["IP Layer"]
```

Sources: [src/lte/model/lte-enb-rrc.cc:232-268](src/lte/model/lte-enb-rrc.cc:232-268)

## Radio Resource Control (RRC)

The RRC layer is responsible for the establishment, maintenance, and release of radio connections between the UE and the network.

### Key Classes:

- **LteEnbRrc**: Implements the RRC functionality for the eNB.
- **LteUeRrc**: Implements the RRC functionality for the UE.
- **MmWaveLteRrcProtocolReal**: Implements the RRC protocol for communication between UE and eNB.

The RRC layer manages radio bearers, which are the data pipes through which user data and control messages flow. It also handles handovers and multi-connectivity configurations.

```mermaid
graph TD
    RrcLayer["RRC Layer"]
    RrcLayer -->|manages| RadioBearers["Radio Bearers"]
    RrcLayer -->|handles| ConnectionMgmt["Connection Management"]
    RrcLayer -->|handles| Mobility["Mobility Management"]
    
    RadioBearers -->|types| SRB["Signaling Radio Bearers (SRB)"]
    RadioBearers -->|types| DRB["Data Radio Bearers (DRB)"]
    
    ConnectionMgmt -->|states| Idle["RRC_IDLE"]
    ConnectionMgmt -->|states| Connected["RRC_CONNECTED"]
    
    Mobility -->|functions| Handover["Handover"]
    Mobility -->|functions| CellSelection["Cell Selection/Reselection"]
```

Sources: [src/lte/model/lte-enb-rrc.cc:118-135](src/lte/model/lte-enb-rrc.cc:118-135), [src/lte/model/lte-ue-rrc.cc:133-167](src/lte/model/lte-ue-rrc.cc:133-167)

## Data Flow in the Protocol Stack

This diagram illustrates how data flows through the protocol stack, from the application to the air interface and vice versa.

```mermaid
sequenceDiagram
    participant App as Application
    participant IP as IP Layer
    participant PDCP as PDCP Layer
    participant RLC as RLC Layer
    participant MAC as MAC Layer
    participant PHY as PHY Layer
    participant Channel as Air Interface
    
    Note over App,Channel: Downlink Data Flow (eNB to UE)
    App->>IP: Generate Packet
    IP->>PDCP: Route Packet
    PDCP->>RLC: Header Compression, Security
    RLC->>MAC: Segmentation, Error Correction
    MAC->>PHY: Scheduling, Resource Allocation
    PHY->>Channel: Signal Transmission
    
    Note over App,Channel: Uplink Data Flow (UE to eNB)
    Channel->>PHY: Signal Reception
    PHY->>MAC: Signal Decoding
    MAC->>RLC: Demultiplexing
    RLC->>PDCP: Reassembly, Error Correction
    PDCP->>IP: Security, Header Decompression
    IP->>App: Route Packet
```

Sources: [src/mmwave/model/mmwave-ue-phy.cc:252-325](src/mmwave/model/mmwave-ue-phy.cc:252-325), [src/mmwave/model/mmwave-spectrum-phy.cc:340-421](src/mmwave/model/mmwave-spectrum-phy.cc:340-421), [src/mmwave/model/mmwave-ue-mac.cc:313-377](src/mmwave/model/mmwave-ue-mac.cc:313-377)

## Service Access Points (SAPs)

The different layers of the protocol stack communicate through Service Access Points (SAPs), which define the interfaces between adjacent layers. Each layer provides services to the layer above it through a SAP provider, and uses services from the layer below it through a SAP user.

| Layer Interface | Provider SAP | User SAP |
|-----------------|--------------|----------|
| MAC-PHY         | MmWavePhySapProvider | MmWavePhySapUser |
| RLC-MAC         | LteMacSapProvider | LteMacSapUser |
| PDCP-RLC        | LteRlcSapProvider | LteRlcSapUser |
| RRC-PDCP        | LtePdcpSapProvider | LtePdcpSapUser |

For example, when the RLC layer wants to send a PDU to the MAC layer, it calls the `TransmitPdu` method of the `LteMacSapProvider` interface, which is implemented by the MAC layer.

Sources: [src/mmwave/model/mmwave-ue-mac.cc:54-56](src/mmwave/model/mmwave-ue-mac.cc:54-56), [src/mmwave/model/mmwave-ue-phy.cc:203-214](src/mmwave/model/mmwave-ue-phy.cc:203-214)

## Protocol Stack Setup

The protocol stack is set up using the `MmWaveHelper` class, which creates and configures all the components of the protocol stack. The following diagram illustrates the relationships between the key components in the setup process:

```mermaid
graph TB
    MmWaveHelper["MmWaveHelper"]
    
    MmWaveHelper -->|creates| UeNetDevice["MmWaveUeNetDevice"]
    MmWaveHelper -->|creates| EnbNetDevice["MmWaveEnbNetDevice"]
    MmWaveHelper -->|creates| McUeNetDevice["McUeNetDevice"]
    
    UeNetDevice -->|has| UePhy["MmWaveUePhy"]
    UeNetDevice -->|has| UeMac["MmWaveUeMac"]
    UeNetDevice -->|has| UeRrc["LteUeRrc"]
    
    EnbNetDevice -->|has| EnbPhy["MmWaveEnbPhy"]
    EnbNetDevice -->|has| EnbMac["MmWaveEnbMac"]
    EnbNetDevice -->|has| EnbRrc["LteEnbRrc"]
    
    UePhy -->|connected to| Channel["SpectrumChannel"]
    EnbPhy -->|connected to| Channel
    
    UePhy -->|has| UeSpectrumPhy["MmWaveSpectrumPhy"]
    EnbPhy -->|has| EnbSpectrumPhy["MmWaveSpectrumPhy"]
    
    UeSpectrumPhy -->|uses| BeamformingModel["MmWaveBeamformingModel"]
    EnbSpectrumPhy -->|uses| BeamformingModel
    
    EnbMac -->|uses| Scheduler["MmWaveFlexTtiMacScheduler"]
```

Sources: [src/mmwave/helper/mmwave-helper.cc:756-817](src/mmwave/helper/mmwave-helper.cc:756-817)

## Summary

The mmWave protocol stack in ns-3 is based on the LTE protocol stack, with adaptations specific to mmWave communications. The PHY and MAC layers are specifically designed for mmWave, while the upper layers (RLC, PDCP, RRC) are largely reused from the LTE module. The architecture supports advanced features like carrier aggregation and multi-connectivity between LTE and mmWave networks.

The protocol stack is divided into data and control planes, with the data plane handling user traffic and the control plane managing signaling and radio resource control. The different layers communicate through well-defined Service Access Points (SAPs), which provide a clean separation of concerns and facilitate modular development.

---

# Page: Dual Connectivity

# Dual Connectivity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [src/lte/model/lte-rrc-protocol-ideal.cc](src/lte/model/lte-rrc-protocol-ideal.cc)
- [src/mmwave/examples/mc-twoenbs-ipv6.cc](src/mmwave/examples/mc-twoenbs-ipv6.cc)
- [src/mmwave/examples/mc-twoenbs.cc](src/mmwave/examples/mc-twoenbs.cc)
- [src/mmwave/model/mc-ue-net-device.cc](src/mmwave/model/mc-ue-net-device.cc)
- [src/mmwave/model/mc-ue-net-device.h](src/mmwave/model/mc-ue-net-device.h)
- [src/mmwave/model/mmwave-enb-net-device.cc](src/mmwave/model/mmwave-enb-net-device.cc)
- [src/mmwave/model/mmwave-enb-net-device.h](src/mmwave/model/mmwave-enb-net-device.h)
- [src/mmwave/model/mmwave-lte-rrc-protocol-real.cc](src/mmwave/model/mmwave-lte-rrc-protocol-real.cc)
- [src/mmwave/model/mmwave-net-device.cc](src/mmwave/model/mmwave-net-device.cc)
- [src/mmwave/model/mmwave-net-device.h](src/mmwave/model/mmwave-net-device.h)
- [src/mmwave/model/mmwave-rrc-protocol-ideal.cc](src/mmwave/model/mmwave-rrc-protocol-ideal.cc)
- [src/mmwave/model/mmwave-rrc-protocol-ideal.h](src/mmwave/model/mmwave-rrc-protocol-ideal.h)
- [src/mmwave/model/mmwave-ue-net-device.cc](src/mmwave/model/mmwave-ue-net-device.cc)
- [src/mmwave/model/mmwave-ue-net-device.h](src/mmwave/model/mmwave-ue-net-device.h)

</details>



Dual Connectivity (DC) is a feature implemented in the ns3-mmwave module that allows a User Equipment (UE) to establish and maintain simultaneous connections to both LTE and mmWave networks. This enables more robust mobile broadband connectivity by leveraging the reliability of LTE networks along with the high data rates of mmWave networks. This document describes the implementation of Dual Connectivity in the mmWave module, its key components, and how it can be used in simulations.

## Architecture Overview

Dual Connectivity in the mmWave module follows a control/user plane split architecture, where the LTE connection typically handles control plane traffic and can also handle user plane traffic, while the mmWave connection primarily handles high-speed user plane traffic.

### Diagram: Dual Connectivity Architecture

```mermaid
graph TB
    subgraph "Core Network"
        EPC["EPC\n(Evolved Packet Core)"]
    end
    
    subgraph "Radio Access Network"
        LTE_ENB["LteEnbNetDevice\n(LTE eNodeB)"]
        MMW_ENB["MmWaveEnbNetDevice\n(mmWave eNodeB)"]
        
        subgraph "User Equipment"
            MC_UE["McUeNetDevice\n(Multi-Connectivity UE)"]
            MC_UE_RRC_LTE["LteUeRrc\n(LTE RRC)"]
            MC_UE_RRC_MMW["LteUeRrc\n(mmWave RRC)"]
            MC_UE_NAS["EpcUeNas"]
        end
    end
    
    EPC <--> LTE_ENB
    EPC <--> MMW_ENB
    
    LTE_ENB <--> MC_UE
    MMW_ENB <--> MC_UE
    
    MC_UE --- MC_UE_RRC_LTE
    MC_UE --- MC_UE_RRC_MMW
    MC_UE --- MC_UE_NAS
    
    %% X2 interface between eNBs
    LTE_ENB <--> MMW_ENB
```

Sources: 
- [src/mmwave/model/mc-ue-net-device.h:65-276]()
- [src/mmwave/examples/mc-twoenbs.cc:46-51]()

### Diagram: Class Hierarchy for Dual Connectivity

```mermaid
classDiagram
    NetDevice <|-- MmWaveNetDevice
    MmWaveNetDevice <|-- MmWaveUeNetDevice
    MmWaveNetDevice <|-- MmWaveEnbNetDevice
    NetDevice <|-- McUeNetDevice
    
    class NetDevice {
        +Send()
        +Receive()
    }
    
    class MmWaveNetDevice {
        +Receive()
        +SetCcMap()
        +GetCcMap()
    }
    
    class MmWaveUeNetDevice {
        +GetPhy()
        +GetMac()
        +GetRrc()
        +GetTargetEnb()
    }
    
    class MmWaveEnbNetDevice {
        +GetPhy()
        +GetMac()
        +GetRrc()
        +HasCellId()
    }
    
    class McUeNetDevice {
        +GetLtePhy()
        +GetMmWavePhy()
        +GetLteRrc()
        +GetMmWaveRrc()
        +GetLteTargetEnb()
        +GetMmWaveTargetEnb()
        +GetNas()
        +Receive()
    }
```

Sources:
- [src/mmwave/model/mc-ue-net-device.h:65-276]()
- [src/mmwave/model/mmwave-ue-net-device.h:63-114]()
- [src/mmwave/model/mmwave-enb-net-device.h:63-113]()
- [src/mmwave/model/mmwave-net-device.h:53-122]()

## Key Components

### 1. Multi-Connectivity UE Net Device

The `McUeNetDevice` class is the central component of the Dual Connectivity implementation. It inherits from `NetDevice` and effectively combines the functionality of LTE and mmWave UE devices into a single device.

Key features of `McUeNetDevice` include:

- Maintains separate RRC (Radio Resource Control) instances for LTE and mmWave
- Manages connections to both LTE and mmWave eNodeBs simultaneously
- Handles packet routing between the two radio access technologies
- Supports component carrier management for both technologies

Sources:
- [src/mmwave/model/mc-ue-net-device.h:65-276]()
- [src/mmwave/model/mc-ue-net-device.cc:133-676]()

### 2. RRC Protocol for Dual Connectivity

The RRC (Radio Resource Control) protocol handles the signaling between UE and eNodeB. For Dual Connectivity, specialized RRC protocol implementations are provided:

- `MmWaveUeRrcProtocolIdeal`: Handles RRC signaling at the UE side for mmWave connections
- `MmWaveEnbRrcProtocolIdeal`: Handles RRC signaling at the eNodeB side for mmWave connections
- Equivalent implementations for LTE connections

These protocols enable important signaling for secondary cell connection and management.

```mermaid
sequenceDiagram
    participant UE as "McUeNetDevice"
    participant LTE as "LteEnbNetDevice"
    participant MMW as "MmWaveEnbNetDevice"
    
    UE->>LTE: RRC Connection Request
    LTE->>UE: RRC Connection Setup
    UE->>LTE: RRC Connection Setup Complete
    
    LTE->>UE: RRC Connection Reconfiguration
    Note over UE,MMW: Secondary cell addition
    
    UE->>MMW: Initial Access
    MMW->>UE: Initial Access Response
    
    UE->>LTE: Notify Secondary Cell Connected
    Note over UE,LTE: Include mmWave RNTI and Cell ID
    
    Note over UE,MMW: Data transmission over mmWave
    
    alt Handover Scenario
        LTE->>UE: RRC Connection Switch
        UE->>MMW: Switch Primary Connection
    end
```

Sources:
- [src/mmwave/model/mmwave-rrc-protocol-ideal.h:59-153]()
- [src/mmwave/model/mmwave-rrc-protocol-ideal.cc:190-201]()
- [src/mmwave/model/mmwave-lte-rrc-protocol-real.cc:218-237]()

### 3. Handover Support

The Dual Connectivity implementation supports various handover scenarios:

1. **Intra-RAT Handover**: Handover between mmWave cells
2. **Inter-RAT Handover**: Switching between LTE and mmWave as the primary connection
3. **Secondary Cell Management**: Adding, changing, or removing secondary cells

The module includes multiple handover modes:
- Threshold-based (`THRESHOLD`)
- Fixed Time-To-Trigger (`FIXED_TTT`)
- Dynamic Time-To-Trigger (`DYNAMIC_TTT`)

Sources:
- [src/mmwave/examples/mc-twoenbs.cc:494-507]()
- [src/mmwave/model/mmwave-rrc-protocol-ideal.cc:496-512]()

## Implementation Details

### Component Carrier Management

Both LTE and mmWave connections in Dual Connectivity support component carrier management, allowing for carrier aggregation within each radio access technology:

```mermaid
graph TB
    subgraph "McUeNetDevice"
        LTE_CCM["LteUeComponentCarrierManager"]
        MMW_CCM["MmWaveUeComponentCarrierManager"]
        
        subgraph "LTE Component Carriers"
            LTE_CC1["ComponentCarrierUe 0"]
            LTE_CC2["ComponentCarrierUe 1"]
        end
        
        subgraph "mmWave Component Carriers"
            MMW_CC1["MmWaveComponentCarrierUe 0"]
            MMW_CC2["MmWaveComponentCarrierUe 1"]
        end
        
        LTE_CCM --- LTE_CC1
        LTE_CCM --- LTE_CC2
        MMW_CCM --- MMW_CC1
        MMW_CCM --- MMW_CC2
    end
```

Sources:
- [src/mmwave/model/mc-ue-net-device.h:255-266]()
- [src/mmwave/model/mc-ue-net-device.cc:558-642]()

### Control/User Plane Split

Dual Connectivity implementations can be configured to send uplink control signaling through the LTE connection even when data is being transmitted over mmWave:

```
Config::SetDefault("ns3::McUePdcp::LteUplink", BooleanValue(lteUplink));
```

This ensures more reliable control signaling by using the more stable LTE connection.

Sources:
- [src/mmwave/examples/mc-twoenbs.cc:522-526]()

## Example Usage

The mmWave module provides example simulations that demonstrate Dual Connectivity:

### 1. Basic Dual Connectivity Setup (mc-twoenbs)

This example creates a scenario with one LTE eNodeB and two mmWave eNodeBs, with a multi-connectivity UE moving between them:

```mermaid
graph LR
    UE["MC UE"] --- LTE["LTE eNB"]
    UE --- MMW1["mmWave eNB 1"]
    UE -.- MMW2["mmWave eNB 2"]
    MMW1 --- LTE
    MMW2 --- LTE
    
    Buildings1["Buildings"]
    Buildings2["Buildings"]
    
    style LTE fill:none,stroke:black
    style MMW1 fill:none,stroke:black
    style MMW2 fill:none,stroke:black
    style UE fill:none,stroke:black
    style Buildings1 fill:none,stroke:black
    style Buildings2 fill:none,stroke:black
```

The example includes:
- Building obstructions that affect mmWave propagation
- UE mobility to trigger handovers
- X2 interfaces for eNodeB coordination
- Various configurable parameters (handover modes, buffer sizes, delays)

Sources:
- [src/mmwave/examples/mc-twoenbs.cc:45-51]()
- [src/mmwave/examples/mc-twoenbs.cc:593-683]()

### 2. IPv6 Support (mc-twoenbs-ipv6)

A variant of the basic example that demonstrates Dual Connectivity with IPv6 protocol support.

Sources:
- [src/mmwave/examples/mc-twoenbs-ipv6.cc:44-46]()

## Setting Up Dual Connectivity in Simulations

To set up a Dual Connectivity simulation, you need to:

1. Create and configure LTE and mmWave Helper objects
2. Create UE and eNodeB nodes
3. Install devices using the helper's Multi-Connectivity device installation method
4. Set up X2 interfaces between eNodeBs
5. Configure parameters for handover behavior

Key configuration steps:

```cpp
// Create helpers
Ptr<MmWaveHelper> mmwaveHelper = CreateObject<MmWaveHelper>();
Ptr<MmWavePointToPointEpcHelper> epcHelper = CreateObject<MmWavePointToPointEpcHelper>();
mmwaveHelper->SetEpcHelper(epcHelper);

// Create nodes
NodeContainer ueNodes;
NodeContainer mmWaveEnbNodes;
NodeContainer lteEnbNodes;
NodeContainer allEnbNodes;
mmWaveEnbNodes.Create(2);
lteEnbNodes.Create(1);
ueNodes.Create(1);
allEnbNodes.Add(lteEnbNodes);
allEnbNodes.Add(mmWaveEnbNodes);

// Install devices
NetDeviceContainer lteEnbDevs = mmwaveHelper->InstallLteEnbDevice(lteEnbNodes);
NetDeviceContainer mmWaveEnbDevs = mmwaveHelper->InstallEnbDevice(mmWaveEnbNodes);
NetDeviceContainer mcUeDevs = mmwaveHelper->InstallMcUeDevice(ueNodes);

// Add X2 interfaces
mmwaveHelper->AddX2Interface(lteEnbNodes, mmWaveEnbNodes);

// Attach UEs to eNodeBs
mmwaveHelper->AttachToClosestEnb(mcUeDevs, mmWaveEnbDevs, lteEnbDevs);
```

Sources:
- [src/mmwave/examples/mc-twoenbs.cc:545-683]()

## Protocol Stack in Dual Connectivity

In Dual Connectivity, the protocol stack is modified to handle multiple connections:

```mermaid
graph TB
    subgraph "Applications"
        APP["Applications"]
    end
    
    subgraph "Network Layer"
        IP["IP Layer"]
    end
    
    subgraph "PDCP Layer"
        PDCP["PDCP (Packet Data Convergence Protocol)"]
    end
    
    subgraph "Lower Layers"
        direction TB
        
        subgraph "LTE Path"
            LTE_RLC["LTE RLC"]
            LTE_MAC["LTE MAC"]
            LTE_PHY["LTE PHY"]
        end
        
        subgraph "mmWave Path"
            MMW_RLC["mmWave RLC"]
            MMW_MAC["mmWave MAC"]
            MMW_PHY["mmWave PHY"]
        end
    end
    
    APP <--> IP
    IP <--> PDCP
    PDCP <--> LTE_RLC
    PDCP <--> MMW_RLC
    LTE_RLC <--> LTE_MAC
    LTE_MAC <--> LTE_PHY
    MMW_RLC <--> MMW_MAC
    MMW_MAC <--> MMW_PHY
```

The protocol architecture includes:
- A common PDCP (Packet Data Convergence Protocol) layer that can route packets to either path
- Separate RLC (Radio Link Control), MAC (Medium Access Control), and PHY (Physical) layers for each radio access technology
- Support for both Acknowledged Mode (AM) and Unacknowledged Mode (UM) in the RLC layer

Sources:
- [src/mmwave/examples/mc-twoenbs.cc:406-408]()
- [src/mmwave/model/mc-ue-net-device.h:139-214]()

## Relationship with Other Modules

Dual Connectivity in the mmWave module builds on and interacts with several other components:

| Component | Relationship with Dual Connectivity |
|-----------|-------------------------------------|
| LTE Module | Provides the foundation for LTE functionality in DC |
| mmWave Module | Provides high-speed data transmission capability |
| EPC (Evolved Packet Core) | Handles the core network functions for both RATs |
| Buildings Module | Affects propagation for mmWave signals in DC scenarios |
| Mobility Module | Controls UE movement, triggering handovers in DC |

Sources:
- [src/mmwave/examples/mc-twoenbs.cc:19-41]()
- [src/mmwave/model/mc-ue-net-device.cc:22-50]()

## Summary

Dual Connectivity in the ns3-mmwave module provides a flexible framework for simulating multi-connectivity scenarios between LTE and mmWave networks. It supports various handover strategies, user/control plane splitting options, and can be used to evaluate performance in realistic mobility scenarios with obstructions. The implementation centers around the `McUeNetDevice` class and specialized RRC protocol handlers that manage connections to multiple radio access technologies.

The module's design allows researchers to explore various aspects of Dual Connectivity including fast switching, traffic offloading, reliability enhancement, and throughput improvement in heterogeneous network environments.

---

# Page: PHY Layer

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

# Page: UE PHY

# UE PHY

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mmwave/model/mmwave-enb-phy.cc](src/mmwave/model/mmwave-enb-phy.cc)
- [src/mmwave/model/mmwave-phy-mac-common.cc](src/mmwave/model/mmwave-phy-mac-common.cc)
- [src/mmwave/model/mmwave-phy-mac-common.h](src/mmwave/model/mmwave-phy-mac-common.h)
- [src/mmwave/model/mmwave-phy.cc](src/mmwave/model/mmwave-phy.cc)
- [src/mmwave/model/mmwave-phy.h](src/mmwave/model/mmwave-phy.h)
- [src/mmwave/model/mmwave-ue-phy.cc](src/mmwave/model/mmwave-ue-phy.cc)
- [src/mmwave/model/mmwave-ue-phy.h](src/mmwave/model/mmwave-ue-phy.h)

</details>



## Purpose and Scope

This document describes the User Equipment (UE) Physical Layer implementation in the ns3-mmwave module. The `MmWaveUePhy` class represents the physical layer entity of a UE device and is responsible for handling signal transmission, reception, channel measurement, timing management, and interfacing with both higher and lower layers. For information about the eNB (evolved NodeB) physical layer, see [eNB PHY](#3.2).

## Architecture Overview

The UE PHY layer sits between the MAC layer above and the spectrum layer below, handling the translation between MAC PDUs and physical signals. It implements the physical layer procedures specific to the UE side in a mmWave cellular network.

```mermaid
graph TD
    subgraph "UE Protocol Stack"
        UE_MAC["MmWaveUeMac"]
        UE_PHY["MmWaveUePhy"]
        UE_SPECTRUM["MmWaveSpectrumPhy"]
        
        UE_MAC <-->|"MmWavePhySapProvider\nMmWavePhySapUser"| UE_PHY
        UE_PHY <-->|"Configures and\nprocesses signals"| UE_SPECTRUM
    end
    
    subgraph "Physical Channel"
        CHANNEL["SpectrumChannel"]
    end
    
    UE_SPECTRUM <-->|"Transmit/Receive\nsignals"| CHANNEL
    
    subgraph "eNB Side"
        ENB_SPECTRUM["MmWaveSpectrumPhy"]
        ENB_PHY["MmWaveEnbPhy"]
    end
    
    CHANNEL <-->|"Propagation\nand interference"| ENB_SPECTRUM
    ENB_SPECTRUM <-->|"Configures and\nprocesses signals"| ENB_PHY
    
    subgraph "Control Interface"
        RRC["LteEnbRrc/LteUeRrc"]
        UE_PHY <-->|"LteUeCphySapProvider\nLteUeCphySapUser"| RRC
    end
```

Sources: [src/mmwave/model/mmwave-ue-phy.h:58-277](), [src/mmwave/model/mmwave-ue-phy.cc:35-40]()

## Class Hierarchy

`MmWaveUePhy` inherits from `MmWavePhy` and extends it with UE-specific functionality:

```mermaid
classDiagram
    Object <|-- MmWavePhy
    MmWavePhy <|-- MmWaveUePhy
    
    class Object {
        +GetTypeId()
        +DoDispose()
        +DoInitialize()
    }
    
    class MmWavePhy {
        +Ptr~MmWaveSpectrumPhy~ m_downlinkSpectrumPhy
        +Ptr~MmWaveSpectrumPhy~ m_uplinkSpectrumPhy
        +Ptr~MmWavePhyMacCommon~ m_phyMacConfig
        +uint32_t m_frameNum
        +uint8_t m_sfNum
        +uint8_t m_slotNum
        +SetControlMessage()
        +GetControlMessages()
        +CreateTxPowerSpectralDensity()
        +SetSlotCtrlStructure()
    }
    
    class MmWaveUePhy {
        +MmWaveUePhySapUser* m_phySapUser
        +LteUeCphySapProvider* m_ueCphySapProvider
        +LteUeCphySapUser* m_ueCphySapUser
        +TtiAllocInfo m_currTti
        +SlotAllocInfo m_currSlotAllocInfo
        +std::map<uint16_t, double> m_cellSinrMap
        +bool m_receptionEnabled
        +uint16_t m_rnti
        +SlotIndication()
        +StartTti()
        +EndTti()
        +ReceiveControlMessageList()
        +GenerateDlCqiReport()
    }
```

Sources: [src/mmwave/model/mmwave-phy.h:66-208](), [src/mmwave/model/mmwave-ue-phy.h:58-277]()

## Initialization and Configuration

The `MmWaveUePhy` class is initialized with downlink and uplink `MmWaveSpectrumPhy` instances and configured with parameters from `MmWavePhyMacCommon`:

```mermaid
sequenceDiagram
    participant Helper as MmWaveHelper
    participant UE_PHY as MmWaveUePhy
    participant MmWavePhy
    participant Config as MmWavePhyMacCommon
    
    Helper->>UE_PHY: Create(dlPhy, ulPhy)
    UE_PHY->>MmWavePhy: MmWavePhy(dlPhy, ulPhy)
    Helper->>UE_PHY: SetConfigurationParameters(config)
    UE_PHY->>Config: Various Get methods
    Helper->>UE_PHY: DoInitialize()
    UE_PHY->>UE_PHY: Initialize slot structures
    UE_PHY->>UE_PHY: Schedule SlotIndication
```

Key configuration parameters include:
- Numerology (subcarrier spacing, symbol duration)
- Frame structure (symbols per slot, slots per subframe, etc.)
- Bandwidth and resource blocks
- HARQ processes and timing

Sources: [src/mmwave/model/mmwave-ue-phy.cc:61-176](), [src/mmwave/model/mmwave-phy-mac-common.h:413-766]()

## Timing Management

The UE PHY implements a hierarchical timing structure comprising frames, subframes, slots, and TTIs (Transmission Time Intervals):

```mermaid
graph TD
    subgraph "Frame (10 subframes)"
        subgraph "Subframe (Multiple slots)"
            subgraph "Slot (14 OFDM symbols)"
                subgraph "TTI (Variable symbols)"
                    SYM1["OFDM Symbol\n(DL Control)"]
                    SYM2["OFDM Symbol\n(Data)"]
                    SYM3["OFDM Symbol\n(Data)"]
                    SYM4["OFDM Symbol\n(UL Control)"]
                end
            end
        end
    end
```

The timing is managed by these key methods:
- `SlotIndication`: Called at the beginning of each slot, initializes slot allocation and triggers `StartTti`
- `StartTti`: Processes the current TTI allocation (control/data, DL/UL)
- `EndTti`: Handles TTI completion and schedules the next TTI or slot

Sources: [src/mmwave/model/mmwave-ue-phy.cc:553-771]()

## TTI and Slot Structure

Each slot contains multiple TTIs (Transmission Time Intervals) which can be allocated for:
1. DL control information (typically first OFDM symbol)
2. DL data transmission
3. UL data transmission
4. UL control information (typically last OFDM symbol)

```mermaid
graph LR
    classDef default fill:#fff,stroke:#000
    
    subgraph "SlotAllocInfo"
        SFN["SfnSf\n(Frame, Subframe, Slot)"]
        TTI_LIST["std::deque<TtiAllocInfo>"]
    end
    
    subgraph "TTI Allocations"
        DL_CTRL["DL Control TTI\n(First symbol)"]
        DL_DATA["DL Data TTI\n(Variable symbols)"]
        UL_DATA["UL Data TTI\n(Variable symbols)"]
        UL_CTRL["UL Control TTI\n(Last symbol)"]
    end
    
    TTI_LIST --> DL_CTRL
    TTI_LIST --> DL_DATA
    TTI_LIST --> UL_DATA
    TTI_LIST --> UL_CTRL
```

Table of TTI types and their handling:

| TTI Type | Field | Process |
|----------|-------|---------|
| DL Control | `TtiAllocInfo::CTRL`, `TddMode::DL_slotAllocInfo` | Process DCI messages |
| DL Data | `DciInfoElementTdma::DL_dci` | Enable reception, add expected TB |
| UL Data | `DciInfoElementTdma::UL_dci` | Set subchannels, send packet burst |
| UL Control | `TtiAllocInfo::CTRL`, `TddMode::UL_slotAllocInfo` | Send control messages |

Sources: [src/mmwave/model/mmwave-ue-phy.cc:602-698](), [src/mmwave/model/mmwave-phy-mac-common.h:219-288]()

## Control Message Processing

The UE PHY processes various control messages received from the eNB and generates control messages to send to the eNB:

```mermaid
graph TD
    classDef default fill:#fff,stroke:#000
    
    subgraph "Received Control Messages"
        DCI["DCI (Downlink Control Information)"]
        MIB["MIB (Master Information Block)"]
        SIB1["SIB1 (System Information Block 1)"]
        RAR["RAR (Random Access Response)"]
    end
    
    subgraph "Generated Control Messages"
        CQI["CQI (Channel Quality Indicator)"]
        HARQ["HARQ Feedback"]
        RACH["RACH Preamble"]
    end
    
    DCI --> |"Slot Scheduling"| UE_PHY["MmWaveUePhy"]
    MIB --> |"RecvMasterInformationBlock"| UE_PHY
    SIB1 --> |"RecvSystemInformationBlockType1"| UE_PHY
    RAR --> |"Process RAR"| UE_PHY
    
    UE_PHY --> |"DoSendControlMessage"| CQI
    UE_PHY --> |"DoSendControlMessage"| HARQ
    UE_PHY --> |"SetControlMessage"| RACH
```

The `ReceiveControlMessageList` method processes received control messages, most importantly handling the DCI (Downlink Control Information) messages that provide resource allocation information.

Sources: [src/mmwave/model/mmwave-ue-phy.cc:405-538]()

## DCI Processing

DCI (Downlink Control Information) messages are particularly important as they provide the resource allocation for both downlink and uplink transmissions:

```mermaid
graph TD
    classDef default fill:#fff,stroke:#000
    
    DCI_MSG["MmWaveTdmaDciMessage"] --> UE_PHY["ReceiveControlMessageList()"]
    UE_PHY --> CHECK_FORMAT{"Format?"}
    CHECK_FORMAT -->|"DL_dci"| DL_PROC["Process DL allocation\nAdd to current slot"]
    CHECK_FORMAT -->|"UL_dci"| UL_PROC["Process UL allocation\nAdd to future slot"]
    
    DL_PROC --> MAC_NOTIFY["Notify MAC layer"]
    UL_PROC --> MAC_NOTIFY
```

For downlink DCIs, the UE sets up the current slot allocation. For uplink DCIs, it schedules UL transmission for a future slot based on the UL scheduling delay configured in `MmWavePhyMacCommon`.

Sources: [src/mmwave/model/mmwave-ue-phy.cc:414-501](), [src/mmwave/model/mmwave-phy-mac-common.h:142-193]()

## Data Transmission and Reception

The UE PHY implements the following key data path functions:

### Downlink Reception
- Reception setup in `StartTti` when a DL data TTI is allocated
- Actual reception and processing handled by `MmWaveSpectrumPhy`
- Packet decoding completed by `PhyDataPacketReceived` after TB decode latency

### Uplink Transmission
- Transmission setup in `StartTti` when a UL data TTI is allocated
- Actual transmission handled by `SendDataChannels`
- Beamforming configuration applied before transmission

```mermaid
sequenceDiagram
    participant MAC as MAC Layer
    participant UE_PHY as MmWaveUePhy
    participant SPECTRUM as MmWaveSpectrumPhy
    
    Note over UE_PHY: For DL Reception
    UE_PHY->>UE_PHY: StartTti() with DL_dci
    UE_PHY->>SPECTRUM: AddExpectedTb()
    SPECTRUM->>UE_PHY: PhyDataPacketReceived()
    UE_PHY->>MAC: ReceivePhyPdu()
    
    Note over UE_PHY: For UL Transmission
    UE_PHY->>UE_PHY: StartTti() with UL_dci
    UE_PHY->>UE_PHY: GetPacketBurst()
    UE_PHY->>UE_PHY: SendDataChannels()
    UE_PHY->>SPECTRUM: StartTxDataFrames()
```

Sources: [src/mmwave/model/mmwave-ue-phy.cc:774-827]()

## Channel Measurement and Feedback

The UE PHY regularly measures the channel quality and generates feedback:

1. SINR measurement is updated by the Spectrum layer (done in `MmWaveSpectrumPhy`)
2. The UE PHY maintains SINR estimates for each cell in `m_cellSinrMap`
3. `GenerateDlCqiReport` periodically creates CQI reports based on SINR measurements
4. HARQ feedback is generated for DL transmissions and sent via `ReceiveLteDlHarqFeedback`

```mermaid
sequenceDiagram
    participant SPECTRUM as MmWaveSpectrumPhy
    participant UE_PHY as MmWaveUePhy
    participant MAC as MAC Layer
    
    SPECTRUM->>UE_PHY: GenerateDlCqiReport(sinr)
    Note over UE_PHY: Check if reporting period elapsed
    UE_PHY->>UE_PHY: CreateDlCqiFeedbackMessage(sinr)
    UE_PHY->>UE_PHY: DoSendControlMessage(cqiMsg)
    
    SPECTRUM->>UE_PHY: ReceiveLteDlHarqFeedback(harqInfo)
    UE_PHY->>UE_PHY: Create HARQ feedback message
    UE_PHY->>MAC: Send HARQ feedback
```

Sources: [src/mmwave/model/mmwave-ue-phy.cc:836-927]()

## Registration with Base Stations

The UE PHY maintains a map of registered eNBs and can switch between them (for handover or dual connectivity):

```mermaid
graph TD
    classDef default fill:#fff,stroke:#000
    
    UE_PHY["MmWaveUePhy"] -- "RegisterToEnb(cellId, config)" --> ENB_REGISTER["Store eNB info\nSet cell ID\nConfigure beamforming"]
    UE_PHY -- "RegisterOtherEnb(cellId, config, enbDevice)" --> OTHER_ENB["Store other eNB info\nConfigure beamforming"]
    UE_PHY -- "DoSynchronizeWithEnb(cellId)" --> SYNC["Find eNB in registered map\nRegister with eNB"]
```

When registering with an eNB, the UE PHY:
1. Sets the current cell ID
2. Configures the `MmWavePhyMacCommon` parameters
3. Configures beamforming toward the eNB
4. Resets spectrum configuration

Sources: [src/mmwave/model/mmwave-ue-phy.cc:341-390](), [src/mmwave/model/mmwave-ue-phy.cc:999-1017]()

## SAP Interfaces

The UE PHY implements several Service Access Point (SAP) interfaces:

1. **MmWavePhySapProvider**: Interface to MAC layer (from PHY)
2. **MmWavePhySapUser**: Interface from MAC layer (to PHY)
3. **LteUeCphySapProvider**: Control plane interface to RRC layer (from PHY)
4. **LteUeCphySapUser**: Control plane interface from RRC layer (to PHY)

These interfaces allow the UE PHY to communicate with other protocol layers while maintaining proper separation of concerns.

Sources: [src/mmwave/model/mmwave-ue-phy.h:203-219](), [src/mmwave/model/mmwave-phy.cc:61-106]()

---

# Page: eNB PHY

# eNB PHY

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mmwave/model/mmwave-enb-phy.cc](src/mmwave/model/mmwave-enb-phy.cc)
- [src/mmwave/model/mmwave-phy-mac-common.cc](src/mmwave/model/mmwave-phy-mac-common.cc)
- [src/mmwave/model/mmwave-phy-mac-common.h](src/mmwave/model/mmwave-phy-mac-common.h)
- [src/mmwave/model/mmwave-phy.cc](src/mmwave/model/mmwave-phy.cc)
- [src/mmwave/model/mmwave-phy.h](src/mmwave/model/mmwave-phy.h)
- [src/mmwave/model/mmwave-ue-phy.cc](src/mmwave/model/mmwave-ue-phy.cc)
- [src/mmwave/model/mmwave-ue-phy.h](src/mmwave/model/mmwave-ue-phy.h)

</details>



The eNB PHY (evolved NodeB Physical Layer) is the physical layer implementation for base stations in mmWave networks within the ns3-mmwave module. It handles transmission and reception of signals, manages slot/subframe/frame timing, processes control messages, and estimates channel conditions for connected UEs. This page describes the eNB PHY module, its structure, and its interaction with other components of the mmWave module. For information about the UE PHY (User Equipment Physical Layer), see [UE PHY](#3.1).

## Overview

The MmWaveEnbPhy class provides the physical layer functionality for base stations in millimeter wave networks. It inherits from the MmWavePhy base class and implements specific functionalities required at the eNB side, including slot processing, SINR estimation, signal filtering, and transmission scheduling.

```mermaid
flowchart TD
    subgraph "eNB Physical Layer"
        EnbPhy["MmWaveEnbPhy"]
        DlSpectrumPhy["MmWaveSpectrumPhy\n(Downlink)"]
        UlSpectrumPhy["MmWaveSpectrumPhy\n(Uplink)"]
        
        EnbPhy <--> DlSpectrumPhy
        EnbPhy <--> UlSpectrumPhy
    end
    
    subgraph "MAC Layer"
        EnbMac["MmWaveEnbMac"]
        Scheduler["MmWaveFlexTtiMacScheduler"]
        
        EnbMac <--> Scheduler
    end
    
    subgraph "UE Physical Layer"
        UePhy["MmWaveUePhy"]
    end
    
    subgraph "Channel"
        SpectrumChannel["SpectrumChannel"]
        ChannelModel["ThreeGppChannelModel"]
        BeamformingModel["MmWaveBeamformingModel"]
        
        SpectrumChannel <--> ChannelModel
        SpectrumChannel <--> BeamformingModel
    end
    
    EnbMac <--"SAP Interface"--> EnbPhy
    DlSpectrumPhy <--"Transmissions"--> SpectrumChannel
    UlSpectrumPhy <--"Receptions"--> SpectrumChannel
    SpectrumChannel <--"Transmissions/Receptions"--> UePhy
```

Sources: [src/mmwave/model/mmwave-enb-phy.cc:34-90](), [src/mmwave/model/mmwave-phy.h:66-208]()

## Class Structure

The MmWaveEnbPhy class inherits from MmWavePhy and implements additional functionality specific to base stations.

```mermaid
classDiagram
    MmWavePhy <|-- MmWaveEnbPhy
    
    class MmWavePhy {
        -m_downlinkSpectrumPhy: Ptr~MmWaveSpectrumPhy~
        -m_uplinkSpectrumPhy: Ptr~MmWaveSpectrumPhy~
        -m_phyMacConfig: Ptr~MmWavePhyMacCommon~
        -m_cellId: uint16_t
        -m_frameNum: uint32_t
        -m_sfNum: uint8_t
        -m_slotNum: uint8_t
        -m_slotPeriod: Time
        +CreateTxPowerSpectralDensity(): Ptr~SpectrumValue~
        +SetConfigurationParameters()
        +DoSetCellId()
        +GetNextSlotDelay(): Time
    }
    
    class MmWaveEnbPhy {
        -m_enbCphySapProvider: LteEnbCphySapProvider*
        -m_updateSinrPeriod: int
        -m_sinrMap: map
        -m_noiseAndFilter: bool
        +UpdateUeSinrEstimate()
        +StartSlot()
        +SetTxPower()
        +CreateTxPowerSpectralDensity(): Ptr~SpectrumValue~
        +AddGaussianNoise(): double
        +ApplyFilter(): pair~uint64_t,uint64_t~
        +MakeFilter(): vector~double~
    }
```

Sources: [src/mmwave/model/mmwave-enb-phy.cc:98-164](), [src/mmwave/model/mmwave-phy.h:66-208]()

## Initialization and Configuration

The MmWaveEnbPhy class is initialized with downlink and uplink spectrum PHY objects. During initialization, it sets up the noise power spectral density, configures the slot allocation structure, and schedules the initial SINR estimation.

```mermaid
sequenceDiagram
    participant Helper as MmWaveHelper
    participant EnbNetDevice as MmWaveEnbNetDevice
    participant EnbPhy as MmWaveEnbPhy
    participant SpectrumPhy as MmWaveSpectrumPhy
    
    Helper->>EnbNetDevice: CreateEnbPhy()
    EnbNetDevice->>EnbPhy: new MmWaveEnbPhy(dlPhy, ulPhy)
    EnbPhy->>EnbPhy: DoInitialize()
    EnbPhy->>SpectrumPhy: SetNoisePowerSpectralDensity()
    EnbPhy->>EnbPhy: Set up control message queue
    EnbPhy->>EnbPhy: Set up slot allocation structure
    EnbPhy->>EnbPhy: Schedule UpdateUeSinrEstimate()
    EnbPhy->>EnbPhy: StartSlot()
```

Sources: [src/mmwave/model/mmwave-enb-phy.cc:81-90](), [src/mmwave/model/mmwave-enb-phy.cc:168-208]()

Key configuration attributes include:

| Attribute | Description | Default Value |
|-----------|-------------|---------------|
| TxPower | Transmission power in dBm | 30.0 |
| NoiseFigure | Loss in SNR due to receiver non-idealities | 5.0 |
| NoiseAndFilter | Whether to use noisy SINR samples with filtering | false |
| UpdateSinrEstimatePeriod | Period for updating SINR estimates (μs) | 1600 |
| UpdateUeSinrEstimatePeriod | Period for reporting UE SINR estimates (ms) | 25.6 |
| Transient | Transient period for SINR collection without filtering (μs) | 320000 |

Sources: [src/mmwave/model/mmwave-enb-phy.cc:98-163]()

## Slot and Frame Processing

The eNB PHY operates on a hierarchical time structure consisting of frames, subframes, slots, and OFDM symbols. It manages scheduling and processing of data and control information within this structure.

```mermaid
graph TD
    Frame["Frame\n(10 subframes)"] --> Subframe["Subframe\n(multiple slots)"]
    Subframe --> Slot["Slot\n(14 OFDM symbols)"]
    Slot --> FirstSymbol["First Symbol\n(DL Control)"]
    Slot --> DataSymbols["Middle Symbols\n(Data - DL or UL)"]
    Slot --> LastSymbol["Last Symbol\n(UL Control)"]
```

Sources: [src/mmwave/model/mmwave-phy.cc:301-320](), [src/mmwave/model/mmwave-phy-mac-common.h:45-91]()

The slot processing begins with the `StartSlot()` method, which is scheduled when the eNB PHY is initialized. Each slot is divided into TTIs (Transmission Time Intervals) that can carry either control information or data. The first symbol of each slot is typically reserved for downlink control, while the last symbol is for uplink control.

The numerology (subcarrier spacing and symbol duration) is configured through the MmWavePhyMacCommon class. The module supports NR numerologies 2 and 3, corresponding to subcarrier spacings of 60 kHz and 120 kHz, respectively.

Sources: [src/mmwave/model/mmwave-phy-mac-common.cc:102-137]()

## SINR Estimation and Filtering

One of the key functions of the eNB PHY is to estimate the SINR (Signal-to-Interference-plus-Noise Ratio) for connected UEs. This is done periodically through the `UpdateUeSinrEstimate()` method, which:

1. Computes the received power spectral density for each UE
2. Configures beamforming between the eNB and UE
3. Calculates path loss and applies spectrum propagation models
4. Computes SINR values and optionally applies filtering

```mermaid
flowchart TD
    Start["UpdateUeSinrEstimate()"] --> ClearMaps["Clear SINR and PSD maps"]
    ClearMaps --> CreateNoisePsd["Create noise power spectral density"]
    CreateNoisePsd --> LoopUEs["For each attached UE"]
    
    LoopUEs --> GetTxPower["Get UE Tx power"]
    GetTxPower --> CreateTxPsd["Create Tx power spectral density"]
    CreateTxPsd --> ConfigBeamforming["Configure beamforming"]
    ConfigBeamforming --> CalcPathLoss["Calculate path loss"]
    CalcPathLoss --> ApplySpectrum["Apply spectrum propagation model"]
    ApplySpectrum --> ComputeSinr["Compute SINR"]
    
    ComputeSinr --> NoiseFiltering{"NoiseAndFilter\nenabled?"}
    NoiseFiltering -->|"Yes"| AddNoise["Add Gaussian noise to SINR"]
    NoiseFiltering -->|"No"| StoreRawSinr["Store raw SINR value"]
    
    AddNoise --> ApplyFiltering["Apply Kalman filtering if needed"]
    ApplyFiltering --> StoreFilteredSinr["Store filtered SINR"]
    
    StoreRawSinr --> EndLoop["End UE loop"]
    StoreFilteredSinr --> EndLoop
    
    EndLoop --> End["Schedule next SINR update"]
```

Sources: [src/mmwave/model/mmwave-enb-phy.cc:584-903](), [src/mmwave/model/mmwave-enb-phy.cc:254-272](), [src/mmwave/model/mmwave-enb-phy.cc:274-407]()

The SINR estimation process can include noise and filtering to simulate more realistic channel conditions. When enabled, the measured SINR values have Gaussian noise added to them and are then filtered using a Kalman filtering approach. This is particularly useful for modeling channel blockage scenarios.

The filtering process involves:
1. Detecting periods of high variance in SINR (potential blockage)
2. Determining the optimal filter parameters
3. Applying the filter to smooth the SINR measurements

Sources: [src/mmwave/model/mmwave-enb-phy.cc:217-249](), [src/mmwave/model/mmwave-enb-phy.cc:409-512]()

## Beamforming and Channel Models

The eNB PHY supports beamforming by configuring the antenna arrays for each UE. During SINR estimation, the eNB configures its beamforming pattern toward each UE and vice versa. This is done through the `ConfigureBeamforming()` method of the MmWaveSpectrumPhy class.

The channel models can include:
- Propagation loss models (e.g., ThreeGppChannelModel)
- Spectrum propagation loss models
- Phased array spectrum propagation loss models

These models account for path loss, shadowing, blockage, and other channel effects in millimeter wave communications.

Sources: [src/mmwave/model/mmwave-enb-phy.cc:645-683]()

## Transmission Power Control

The eNB PHY allows configuration of the transmission power through the `SetTxPower()` method. The transmit power spectral density is created based on this power value and the list of subchannels used for transmission.

```cpp
Ptr<SpectrumValue>
MmWaveEnbPhy::CreateTxPowerSpectralDensity()
{
    Ptr<SpectrumValue> psd =
        MmWaveSpectrumValueHelper::CreateTxPowerSpectralDensity(m_phyMacConfig,
                                                               m_txPower,
                                                               m_listOfSubchannels);
    return psd;
}
```

Sources: [src/mmwave/model/mmwave-enb-phy.cc:552-560]()

## Integration with Other Components

The eNB PHY integrates with other components of the mmWave module through well-defined interfaces:

1. **MAC Layer Interface**: The eNB PHY communicates with the MAC layer through the SAP (Service Access Point) interface, implementing the LteEnbCphySapProvider interface.

2. **Spectrum Channel**: The downlink and uplink spectrum PHY objects connect to the spectrum channel for signal transmission and reception.

3. **UE PHY**: The eNB PHY interacts with UE PHY instances through the spectrum channel, transmitting and receiving signals according to the slot structure.

4. **Channel Models**: The eNB PHY uses various propagation and spectrum models to simulate realistic channel conditions.

```mermaid
flowchart LR
    subgraph "Higher Layers"
        EnbRrc["LteEnbRrc"]
        EnbMac["MmWaveEnbMac"]
    end
    
    subgraph "Physical Layer"
        EnbPhy["MmWaveEnbPhy"]
        DlSpectrumPhy["DL SpectrumPhy"]
        UlSpectrumPhy["UL SpectrumPhy"]
    end
    
    subgraph "Channel Models"
        PropModel["PropagationLossModel"]
        SpectrumModel["SpectrumPropagationLossModel"]
        PhasedArrayModel["PhasedArraySpectrumPropagationLossModel"]
    end
    
    subgraph "UE Side"
        UePhy["MmWaveUePhy"]
    end
    
    EnbRrc <--"LteEnbCphySapUser/Provider"--> EnbPhy
    EnbMac <--"MmWavePhySapUser/Provider"--> EnbPhy
    
    EnbPhy <--"Control/Management"--> DlSpectrumPhy
    EnbPhy <--"Control/Management"--> UlSpectrumPhy
    
    DlSpectrumPhy <--"Transmissions"--> UePhy
    UlSpectrumPhy <--"Receptions"--> UePhy
    
    PropModel -.-> EnbPhy
    SpectrumModel -.-> EnbPhy
    PhasedArrayModel -.-> EnbPhy
```

Sources: [src/mmwave/model/mmwave-enb-phy.cc:515-526](), [src/mmwave/model/mmwave-phy.h:156-175]()

## Key Methods and Attributes

### Important Methods

| Method | Description |
|--------|-------------|
| UpdateUeSinrEstimate() | Periodically estimates SINR for all connected UEs |
| CreateTxPowerSpectralDensity() | Creates the transmission power spectral density |
| StartSlot() | Initiates processing of a slot |
| AddGaussianNoise() | Adds Gaussian noise to SINR measurements |
| ApplyFilter() | Determines when to apply filtering to SINR measurements |
| MakeFilter() | Applies Kalman filtering to noisy SINR measurements |
| SetTxPower() | Sets the transmission power |
| SetNoiseFigure() | Sets the noise figure |

Sources: [src/mmwave/model/mmwave-enb-phy.cc:584-903](), [src/mmwave/model/mmwave-enb-phy.cc:552-560](), [src/mmwave/model/mmwave-enb-phy.cc:254-272](), [src/mmwave/model/mmwave-enb-phy.cc:274-407](), [src/mmwave/model/mmwave-enb-phy.cc:409-512](), [src/mmwave/model/mmwave-enb-phy.cc:529-538](), [src/mmwave/model/mmwave-enb-phy.cc:540-549]()

### Key Attributes

| Attribute | Description |
|-----------|-------------|
| m_txPower | Transmission power in dBm |
| m_noiseFigure | Loss in SNR due to receiver non-idealities |
| m_noiseAndFilter | Whether to use noisy SINR samples with filtering |
| m_updateSinrPeriod | Period for updating SINR estimates |
| m_ueUpdateSinrPeriod | Period for reporting UE SINR estimates |
| m_transient | Transient period for SINR collection without filtering |
| m_sinrMap | Map storing SINR values for UEs |
| m_enbCphySapProvider | SAP provider for interaction with RRC layer |

Sources: [src/mmwave/model/mmwave-enb-phy.cc:98-163]()

## Conclusion

The eNB PHY module in the ns3-mmwave framework provides a detailed implementation of the physical layer for base stations in millimeter wave networks. It handles slot-based processing, SINR estimation, beamforming, and transmission/reception of signals. The module supports advanced features like noise modeling and filtering to simulate realistic channel conditions, particularly useful for mmWave frequencies that are susceptible to blockage and high path loss.

---

# Page: PHY Error Models

# PHY Error Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mmwave/model/error-model/mmwave-eesm-cc-t1.cc](src/mmwave/model/error-model/mmwave-eesm-cc-t1.cc)
- [src/mmwave/model/error-model/mmwave-eesm-cc-t1.h](src/mmwave/model/error-model/mmwave-eesm-cc-t1.h)
- [src/mmwave/model/error-model/mmwave-eesm-cc-t2.cc](src/mmwave/model/error-model/mmwave-eesm-cc-t2.cc)
- [src/mmwave/model/error-model/mmwave-eesm-cc-t2.h](src/mmwave/model/error-model/mmwave-eesm-cc-t2.h)
- [src/mmwave/model/error-model/mmwave-eesm-cc.cc](src/mmwave/model/error-model/mmwave-eesm-cc.cc)
- [src/mmwave/model/error-model/mmwave-eesm-cc.h](src/mmwave/model/error-model/mmwave-eesm-cc.h)
- [src/mmwave/model/error-model/mmwave-eesm-error-model.cc](src/mmwave/model/error-model/mmwave-eesm-error-model.cc)
- [src/mmwave/model/error-model/mmwave-eesm-error-model.h](src/mmwave/model/error-model/mmwave-eesm-error-model.h)
- [src/mmwave/model/error-model/mmwave-eesm-ir-t1.cc](src/mmwave/model/error-model/mmwave-eesm-ir-t1.cc)
- [src/mmwave/model/error-model/mmwave-eesm-ir-t1.h](src/mmwave/model/error-model/mmwave-eesm-ir-t1.h)
- [src/mmwave/model/error-model/mmwave-eesm-ir-t2.cc](src/mmwave/model/error-model/mmwave-eesm-ir-t2.cc)
- [src/mmwave/model/mmwave-enb-phy.cc](src/mmwave/model/mmwave-enb-phy.cc)
- [src/mmwave/model/mmwave-harq-phy.cc](src/mmwave/model/mmwave-harq-phy.cc)
- [src/mmwave/model/mmwave-harq-phy.h](src/mmwave/model/mmwave-harq-phy.h)
- [src/mmwave/model/mmwave-phy-mac-common.cc](src/mmwave/model/mmwave-phy-mac-common.cc)
- [src/mmwave/model/mmwave-phy-mac-common.h](src/mmwave/model/mmwave-phy-mac-common.h)
- [src/mmwave/model/mmwave-phy.cc](src/mmwave/model/mmwave-phy.cc)
- [src/mmwave/model/mmwave-phy.h](src/mmwave/model/mmwave-phy.h)
- [src/mmwave/model/mmwave-ue-phy.cc](src/mmwave/model/mmwave-ue-phy.cc)
- [src/mmwave/model/mmwave-ue-phy.h](src/mmwave/model/mmwave-ue-phy.h)

</details>



This page provides an in-depth explanation of the error modeling system used in the mmWave module's physical layer. These error models are crucial for realistic simulation of the wireless channel behavior, particularly for evaluating physical layer performance in terms of block error rates (BLER) and transmission failures based on Signal-to-Interference-plus-Noise Ratio (SINR) conditions.

For information about general PHY layer implementation, see [PHY Layer](#3) and for details about UE PHY and eNB PHY specifically, see [UE PHY](#3.1) and [eNB PHY](#3.2) respectively.

## Error Model Architecture

The mmWave module implements a sophisticated error modeling system that revolves around the Exponential Effective SINR Mapping (EESM) approach. This approach maps a set of subcarrier-specific SINR values to a single effective SINR value that can then be used to estimate block error probability.

```mermaid
classDiagram
    class MmWaveErrorModel {
        <<Abstract>>
        +GetTbDecodificationStats()
        +GetTbBitDecodificationStats()
        +GetSpectralEfficiencyForCqi()
        +GetSpectralEfficiencyForMcs()
        +GetPayloadSize()
        +GetMaxCbSize()
        +GetMaxMcs()
    }
    
    class MmWaveEesmErrorModel {
        <<Abstract>>
        +SinrEff()
        +MappingSinrBler()
        +GetBaseGraphType()
        +CodeBlockSegmentation()
        #ComputeSINR()*
        #GetMcsEq()*
        #GetBetaTable()*
        #GetMcsEcrTable()*
    }
    
    class MmWaveEesmCc {
        +ComputeSINR()
        +GetMcsEq()
    }
    
    class MmWaveEesmIr {
        +ComputeSINR()
        +GetMcsEq()
    }
    
    class MmWaveEesmCcT1 {
        +GetBetaTable()
        +GetMcsEcrTable()
        +GetSimulatedBlerFromSINR()
    }
    
    class MmWaveEesmCcT2 {
        +GetBetaTable()
        +GetMcsEcrTable()
        +GetSimulatedBlerFromSINR()
    }
    
    class MmWaveEesmIrT1 {
        +GetBetaTable()
        +GetMcsEcrTable()
        +GetSimulatedBlerFromSINR()
    }
    
    class MmWaveEesmIrT2 {
        +GetBetaTable()
        +GetMcsEcrTable()
        +GetSimulatedBlerFromSINR()
    }
    
    MmWaveErrorModel <|-- MmWaveEesmErrorModel
    MmWaveEesmErrorModel <|-- MmWaveEesmCc
    MmWaveEesmErrorModel <|-- MmWaveEesmIr
    MmWaveEesmCc <|-- MmWaveEesmCcT1
    MmWaveEesmCc <|-- MmWaveEesmCcT2
    MmWaveEesmIr <|-- MmWaveEesmIrT1
    MmWaveEesmIr <|-- MmWaveEesmIrT2
```

Sources: [src/mmwave/model/error-model/mmwave-eesm-error-model.h](), [src/mmwave/model/error-model/mmwave-eesm-cc.h](), [src/mmwave/model/error-model/mmwave-eesm-ir-t1.h](), [src/mmwave/model/error-model/mmwave-eesm-cc-t1.h](), [src/mmwave/model/error-model/mmwave-eesm-ir-t2.h](), [src/mmwave/model/error-model/mmwave-eesm-cc-t2.h]()

The error model hierarchy shows:

1. **MmWaveErrorModel**: Base abstract class defining the interface for all error models
2. **MmWaveEesmErrorModel**: Implementation of the EESM approach
3. Two HARQ combination strategies:
   - **MmWaveEesmCc**: Chase Combining HARQ
   - **MmWaveEesmIr**: Incremental Redundancy HARQ
4. Table-specific implementations:
   - **T1**: Uses Table 1 of NR MCS/CQI mapping
   - **T2**: Uses Table 2 of NR MCS/CQI mapping

## HARQ Functionality in mmWave PHY

HARQ (Hybrid Automatic Repeat reQuest) combines forward error correction and error detection with retransmission requests. The HARQ functionality in the mmWave module is implemented by the `MmWaveHarqPhy` class.

```mermaid
classDiagram
    class MmWaveHarqPhy {
        -m_dlHistory: HistoryMap
        -m_ulHistory: HistoryMap
        +GetHarqProcessInfoDl()
        +GetHarqProcessInfoUl()
        +UpdateDlHarqProcessStatus()
        +ResetDlHarqProcessStatus()
        +UpdateUlHarqProcessStatus()
        +ResetUlHarqProcessStatus()
    }
    
    class HistoryMap {
        <<typedef>>
        Map~RNTI, ProcIdHistoryMap~
    }
    
    class ProcIdHistoryMap {
        <<typedef>>
        Map~HarqProcId, ErrorModelHistory~
    }
    
    class MmWaveErrorModelHistory {
        <<vector>>
        +vector~MmWaveErrorModelOutput~
    }
    
    class MmWaveErrorModelOutput {
        <<Abstract>>
        +m_tbler: double
    }
    
    class MmWaveEesmErrorModelOutput {
        +m_sinrEff: double
        +m_sinr: SpectrumValue
        +m_map: vector~int~
        +m_infoBits: uint32_t
        +m_codeBits: uint32_t
    }
    
    MmWaveHarqPhy --* HistoryMap
    HistoryMap --* ProcIdHistoryMap
    ProcIdHistoryMap --* MmWaveErrorModelHistory
    MmWaveErrorModelHistory --* MmWaveErrorModelOutput
    MmWaveErrorModelOutput <|-- MmWaveEesmErrorModelOutput
```

Sources: [src/mmwave/model/mmwave-harq-phy.h](), [src/mmwave/model/mmwave-harq-phy.cc](), [src/mmwave/model/error-model/mmwave-eesm-error-model.h]()

The HARQ PHY component maintains separate history maps for uplink and downlink transmissions. For each UE (identified by RNTI), it tracks multiple HARQ processes, each containing a history of transmission attempts with their SINR values and decoding results.

### HARQ Operation Flow

```mermaid
sequenceDiagram
    participant UE as UE PHY
    participant eNB as eNB PHY
    participant HARQ as HARQ PHY Module
    participant Error as Error Model
    
    Note over UE, eNB: Initial Transmission
    UE->>eNB: Transmit Transport Block
    eNB->>Error: GetTbDecodificationStats(sinr, map, tbSize, mcs, empty_history)
    Error->>Error: Calculate effective SINR
    Error->>Error: Estimate BLER
    Error->>eNB: Return error probability
    eNB->>eNB: Determine if TB is received correctly
    
    Note over UE, eNB: If TB reception fails
    eNB->>HARQ: UpdateUlHarqProcessStatus(rnti, harqProcId, output)
    eNB->>UE: Send NACK
    
    Note over UE, eNB: Retransmission
    UE->>eNB: Retransmit TB
    eNB->>HARQ: GetHarqProcessInfoUl(rnti, harqProcId)
    HARQ->>eNB: Return previous transmission history
    eNB->>Error: GetTbDecodificationStats(sinr, map, tbSize, mcs, history)
    Error->>Error: ComputeSINR with HARQ combining
    Error->>Error: Estimate new BLER with combined SINR
    Error->>eNB: Return new error probability
    eNB->>eNB: Determine if TB is received correctly with HARQ combining
    
    Note over UE, eNB: If TB reception succeeds
    eNB->>HARQ: ResetUlHarqProcessStatus(rnti, harqProcId)
    eNB->>UE: Send ACK
```

Sources: [src/mmwave/model/mmwave-harq-phy.cc](), [src/mmwave/model/error-model/mmwave-eesm-error-model.cc](), [src/mmwave/model/mmwave-ue-phy.cc:907-921]()

## Error Model Implementation Details

### EESM Approach

The EESM (Exponential Effective SINR Mapping) approach is used to convert a vector of subcarrier-specific SINR values to a single effective SINR value. This is achieved through the following formula:

```
SINR_eff = -β * log( (1/N) * Σ exp(-SINR_i/β) )
```

Where:
- `SINR_eff` is the effective SINR
- `β` is a calibration parameter that depends on the MCS
- `N` is the number of resource blocks
- `SINR_i` is the SINR of the i-th resource block

This calculation is implemented in the `SinrEff` method of the `MmWaveEesmErrorModel` class:

```cpp
double
MmWaveEesmErrorModel::SinrEff(const SpectrumValue& sinr,
                              const std::vector<int>& map,
                              uint8_t mcs) const
{
    double SINR = 0.0;
    double SINRsum = 0.0;
    SpectrumValue sinrCopy = sinr;
    
    double beta = GetBetaTable()->at(mcs);
    
    for (uint32_t i = 0; i < map.size(); i++)
    {
        double sinrLin = sinrCopy[map.at(i)];
        SINR = exp(-sinrLin / beta);
        SINRsum += SINR;
    }
    
    SINR = -beta * log(SINRsum / map.size());
    
    return SINR;
}
```

Sources: [src/mmwave/model/error-model/mmwave-eesm-error-model.cc:77-104]()

### HARQ Combining Strategies

The mmWave module supports two HARQ combining strategies:

1. **Chase Combining (CC)**: All retransmissions contain the same coded bits. The SINR values of corresponding resources are summed across retransmissions.

```cpp
double
MmWaveEesmCc::ComputeSINR(const SpectrumValue& sinr,
                          const std::vector<int>& map,
                          uint8_t mcs,
                          uint32_t sizeBit,
                          const MmWaveErrorModel::MmWaveErrorModelHistory& sinrHistory) const
{
    // Create combined history including current transmission
    Ptr<MmWaveEesmErrorModelOutput> last = Create<MmWaveEesmErrorModelOutput>(0.0);
    last->m_map = map;
    last->m_sinr = sinr;
    
    MmWaveErrorModel::MmWaveErrorModelHistory total = sinrHistory;
    total.push_back(last);
    
    // Combine SINRs
    SpectrumValue sinr_sum(sinr.GetSpectrumModel());
    
    // [Combining logic...]
    
    // Compute effective SINR with combined values
    return SinrEff(sinr_sum, map_sum, mcs);
}
```

Sources: [src/mmwave/model/error-model/mmwave-eesm-cc.cc:52-134]()

2. **Incremental Redundancy (IR)**: Each retransmission contains different coded bits. The combined SINR calculation takes into account the effective code rate.

### MCS and Code Block Segmentation

The LDPC (Low-Density Parity-Check) base graph type selection and code block segmentation are implemented according to 3GPP specifications:

```cpp
MmWaveEesmErrorModel::GraphType
MmWaveEesmErrorModel::GetBaseGraphType(uint32_t tbSizeBit, uint8_t mcs) const
{
    double ecr = GetMcsEcrTable()->at(mcs);
    
    GraphType bg_type = FIRST;
    if (tbSizeBit <= 292 || ecr <= 0.25 || (tbSizeBit <= 3824 && ecr <= 0.67))
    {
        bg_type = SECOND;
    }
    return bg_type;
}

std::pair<uint32_t, uint32_t>
MmWaveEesmErrorModel::CodeBlockSegmentation(uint32_t B, GraphType bg_type) const
{
    uint16_t Kcb;
    uint8_t Kb;
    if (bg_type == FIRST)
    {
        Kcb = 8448; // max size of a codeblock (including CRC) for BG1
        Kb = 22;
    }
    else
    {
        Kcb = 3840; // max size of a codeblock (including CRC) for BG2
        // [Kb selection logic based on B...]
    }
    
    // [Code block segmentation logic...]
    
    return std::make_pair(K, C);
}
```

Sources: [src/mmwave/model/error-model/mmwave-eesm-error-model.cc:178-265]()

## Integration with PHY Layer

The error models are integrated with the PHY layer through the `MmWaveSpectrumPhy` class, which uses them to determine whether a transport block is correctly received based on the calculated error probability.

```mermaid
flowchart TD
    subgraph "Data Reception Flow"
        A["StartRx(SpectrumSignalParameters)"] --> B["CheckInterference()"]
        B --> C["Calculate SINR per RB"]
        C --> D["GetTbDecodificationStats(sinr, map, size, mcs, harqHistory)"]
        D --> E["Error Model: Calculate effective SINR"]
        E --> F["Error Model: Estimate BLER"]
        F --> G["Random Draw: success = rand() > BLER"]
        G -->|"Success"| H["Pass TB to higher layer"]
        G -->|"Failure"| I["Update HARQ history"]
        I --> J["Send NACK feedback"]
    end

    subgraph "HARQ Processing"
        K["HARQ Feedback Reception"] --> L["If NACK: Schedule Retransmission"]
        L --> M["Retransmit with same HARQ process ID"]
    end
```

Sources: [src/mmwave/model/mmwave-ue-phy.cc:905-920](), [src/mmwave/model/mmwave-enb-phy.cc]()

### Integration in UE PHY

In the UE PHY, the error models are used to process DL HARQ feedback:

```cpp
void
MmWaveUePhy::ReceiveLteDlHarqFeedback(DlHarqInfo m)
{
    // Generate feedback to eNB and send it through ideal PUCCH
    Ptr<MmWaveDlHarqFeedbackMessage> msg = Create<MmWaveDlHarqFeedbackMessage>();
    msg->SetDlHarqFeedback(m);
    m_sendDlHarqFeedbackEvent =
        Simulator::Schedule(MicroSeconds(m_phyMacConfig->GetTbDecodeLatency()),
                            &MmWaveUePhy::DoSendControlMessage,
                            this,
                            msg);
}
```

Sources: [src/mmwave/model/mmwave-ue-phy.cc:906-916]()

### Outage Detection in UE PHY

The UE PHY also uses SINR measurements to detect outage conditions:

```cpp
void
MmWaveUePhy::UpdateSinrEstimate(uint16_t cellId, double sinr)
{
    // [...Update SINR map...]
    
    if (cellId == m_cellId) // update for SNR of the current cell
    {
        long double currentCellSinr = 10 * std::log10(m_cellSinrMap.find(m_cellId)->second);
        if (currentCellSinr < m_outageThreshold)
        {
            m_consecutiveSinrBelowThreshold++;
            if (m_consecutiveSinrBelowThreshold > m_n310)
            {
                // TODO raise a call to upper layers
                NS_LOG_DEBUG("Phy layer detects SNR below threshold for " << m_n310 << " times");
            }
        }
        else
        {
            m_consecutiveSinrBelowThreshold = 0;
        }
    }
}
```

Sources: [src/mmwave/model/mmwave-ue-phy.cc:273-305]()

## Error Filtering in eNB PHY

The eNB PHY implements SINR filtering and noise addition to model more realistic channel conditions:

```mermaid
flowchart TD
    A["UpdateUeSinrEstimate()"] --> B["Clear maps"]
    B --> C["Create noise PSD"]
    C --> D["For each attached UE"]
    D --> E["Adjust beamforming"]
    E --> F["Calculate path loss"]
    F --> G["Create received PSD"]
    G --> H["Add SINR to total received PSD"]
    
    I["GenerateNoisySINR()"] --> J["Add Gaussian noise to SINR"]
    
    K["ApplyFilter()"] --> L["Calculate variance across samples"]
    L --> M["Identify start/end of filtering region"]
    M --> N["Apply Kalman filter with adaptive alpha"]
```

Sources: [src/mmwave/model/mmwave-enb-phy.cc:217-272](), [src/mmwave/model/mmwave-enb-phy.cc:581-711]()

The eNB PHY implements sophisticated filtering mechanisms to handle noisy SINR measurements and provides more realistic channel modeling, especially for NLOS (Non-Line-of-Sight) transitions.

## Configuration Parameters

The error models and HARQ behavior can be configured through attributes:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| OutageThreshold | SNR threshold for outage events (dB) | -5.0 |
| n310 | Counter for SINR below threshold events | 2 |
| NoiseAndFilter | Whether to use noisy SINR samples with filtering | false |
| UpdateSinrEstimatePeriod | Period (in microseconds) of SINR estimate updates | 1600 |
| UpdateUeSinrEstimatePeriod | Period (in ms) of reporting SINR estimate | 25.6 |
| Transient | Transient period for SINR filtering (microseconds) | 320000 |

Sources: [src/mmwave/model/mmwave-ue-phy.cc:86-146](), [src/mmwave/model/mmwave-enb-phy.cc:98-132]()

## Summary

The PHY Error Models in the mmWave module provide:

1. Realistic error modeling through EESM approach
2. Support for HARQ with both Chase Combining and Incremental Redundancy
3. Code block segmentation according to 3GPP specifications
4. SINR filtering and noise addition for realistic channel modeling
5. Configurable outage detection and error thresholds

These components work together to simulate the physical layer behavior in mmWave communications, particularly focusing on the error characteristics that are essential for accurate performance evaluation of 5G NR systems.

---

# Page: Beamforming

# Beamforming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lte/test/lte-test-rlc-um-e2e.cc](src/lte/test/lte-test-rlc-um-e2e.cc)
- [src/mmwave/examples/CMakeLists.txt](src/mmwave/examples/CMakeLists.txt)
- [src/mmwave/model/mmwave-beamforming-model.cc](src/mmwave/model/mmwave-beamforming-model.cc)
- [src/mmwave/model/mmwave-spectrum-signal-parameters.cc](src/mmwave/model/mmwave-spectrum-signal-parameters.cc)
- [src/mmwave/model/mmwave-spectrum-signal-parameters.h](src/mmwave/model/mmwave-spectrum-signal-parameters.h)
- [src/mmwave/test/mmwave-antenna-initialization-test.cc](src/mmwave/test/mmwave-antenna-initialization-test.cc)
- [src/mmwave/test/mmwave-attachment-test.cc](src/mmwave/test/mmwave-attachment-test.cc)
- [src/mmwave/test/mmwave-beamforming-test.cc](src/mmwave/test/mmwave-beamforming-test.cc)
- [src/mmwave/test/mmwave-channel-model-initialization-test.cc](src/mmwave/test/mmwave-channel-model-initialization-test.cc)
- [src/mmwave/test/mmwave-l2sm-test.cc](src/mmwave/test/mmwave-l2sm-test.cc)
- [src/mmwave/test/mmwave-test-suite.cc](src/mmwave/test/mmwave-test-suite.cc)

</details>



Beamforming is a critical technique in mmWave communications that allows focusing radio signals directionally toward specific receivers, improving signal quality and overcoming the high path loss characteristic of mmWave frequencies. This page documents the beamforming models available in the ns3-mmwave module, their implementation details, and how to use them in simulations.

## Architecture

The beamforming functionality in ns3-mmwave is built around an abstract base class `MmWaveBeamformingModel` with several specific implementations. Each model has its own approach to calculate and apply beamforming vectors based on different algorithms.

### Class Hierarchy

```mermaid
classDiagram
    class MmWaveBeamformingModel {
        +SetDevice(device)
        +GetDevice()
        +SetAntenna(antenna)
        +GetAntenna()
        +SetBeamformingVectorForDevice(otherDevice, otherAntenna)*
    }
    class MmWaveDftBeamforming {
        +SetBeamformingVectorForDevice(otherDevice, otherAntenna)
    }
    class MmWaveSvdBeamforming {
        +SetBeamformingVectorForDevice(otherDevice, otherAntenna)
        -ComputeBeamformingVectors(params)
        -GetFirstEigenvector(A)
    }
    class MmWaveCodebookBeamforming {
        +SetBeamformingVectorForDevice(otherDevice, otherAntenna)
        +SetBeamformingCodebookFactory(factory)
        -ComputeBeamformingCodebookMatrix(otherDevice, otherAntenna)
    }
    MmWaveBeamformingModel <|-- MmWaveDftBeamforming
    MmWaveBeamformingModel <|-- MmWaveSvdBeamforming
    MmWaveBeamformingModel <|-- MmWaveCodebookBeamforming
```

Sources: [src/mmwave/model/mmwave-beamforming-model.cc:52-117]()

### Relationship with Devices and Antennas

The beamforming models work in conjunction with the `PhasedArrayModel` to calculate and apply beamforming vectors to antenna elements. Each beamforming model is associated with a device and its antenna, and calculates appropriate beamforming vectors for communication with another device.

```mermaid
graph TB
    Device["NetDevice"] --- BF["MmWaveBeamformingModel"]
    BF --- Antenna["PhasedArrayModel"]
    BF --- OtherDevice["Other NetDevice"]
    OtherDevice --- OtherAntenna["Other PhasedArrayModel"]
    BF --> |"Sets beamforming vector"| Antenna
    BF --> |"Sets beamforming vector"| OtherAntenna
```

Sources: [src/mmwave/model/mmwave-beamforming-model.cc:91-117]()

## Base Beamforming Model

The `MmWaveBeamformingModel` class serves as the foundation for all beamforming implementations, providing:

- Methods to set and get the associated network device
- Methods to set and get the associated phased array antenna
- A virtual method `SetBeamformingVectorForDevice` that must be implemented by subclasses

```cpp
// Core attributes of MmWaveBeamformingModel
// Device: The current NetDevice
// Antenna: The antenna of the Device to configure
```

Sources: [src/mmwave/model/mmwave-beamforming-model.cc:52-117]()

## Specific Beamforming Models

### DFT Beamforming

The `MmWaveDftBeamforming` model implements a simple directional beamforming approach that aligns the beamforming pattern with the line-of-sight path between devices.

#### Process Flow

```mermaid
sequenceDiagram
    participant A as "Device A"
    participant BF as "MmWaveDftBeamforming"
    participant B as "Device B"
    
    A->>BF: SetBeamformingVectorForDevice(B, antennaB)
    BF->>A: Get position
    A-->>BF: Position A
    BF->>B: Get position
    B-->>BF: Position B
    BF->>BF: Calculate angle between A and B
    BF->>A: Set beamforming vector for direction B
    BF->>B: Set beamforming vector for direction A
```

In the `SetBeamformingVectorForDevice` method:
1. It retrieves the positions of the two devices
2. Computes the azimuth and elevation angles between them
3. Calculates the beamforming vector using the `GetBeamformingVector` method of the `PhasedArrayModel`
4. Applies the beamforming vector to both devices' antennas

Sources: [src/mmwave/model/mmwave-beamforming-model.cc:121-171]()

### SVD Beamforming

The `MmWaveSvdBeamforming` model implements a more sophisticated approach based on Singular Value Decomposition of the channel matrix, providing optimal beamforming in terms of maximizing received signal power.

#### Process Flow

```mermaid
sequenceDiagram
    participant A as "Device A"
    participant BF as "MmWaveSvdBeamforming"
    participant CM as "ChannelModel"
    participant B as "Device B"
    
    A->>BF: SetBeamformingVectorForDevice(B, antennaB)
    BF->>CM: Get channel matrix between A and B
    CM-->>BF: Channel matrix
    BF->>BF: Check if channel changed and cache needs update
    BF->>BF: Compute beamforming vectors using SVD
    BF->>A: Set beamforming vector
    BF->>B: Set beamforming vector
    BF->>BF: Update cache
```

In the `SetBeamformingVectorForDevice` method:
1. It retrieves the channel matrix between the two devices from a `MatrixBasedChannelModel`
2. Computes the beamforming vectors using the `ComputeBeamformingVectors` method, which:
   - Computes the narrowband channel by summing over all clusters
   - Constructs the transmitter and receiver side spatial correlation matrices
   - Computes the first eigenvector of these matrices using an iterative method

The implementation includes caching functionality to avoid recalculating beamforming vectors if the channel hasn't changed.

Key attributes:
- `ChannelModel`: The channel model that provides the channel matrix
- `MaxIterations`: Maximum number of iterations for SVD approximation (default: 30)
- `Tolerance`: Convergence tolerance for the numerical method (default: 1e-8)
- `UseCache`: Whether to use caching for beamforming vectors (default: true)

Sources: [src/mmwave/model/mmwave-beamforming-model.cc:175-441]()

### Codebook Beamforming

The `MmWaveCodebookBeamforming` model implements a practical approach where beamforming vectors are selected from a predefined codebook, aligning with real-world implementations.

#### Process Flow

```mermaid
sequenceDiagram
    participant A as "Device A"
    participant BF as "MmWaveCodebookBeamforming"
    participant B as "Device B"
    
    A->>BF: SetBeamformingVectorForDevice(B, antennaB)
    BF->>BF: Check if beam pair is cached and needs update
    alt Needs update
        BF->>BF: Compute matrix of received powers for all beam pairs
        BF->>BF: Find best beam pair
        BF->>BF: Update cache
    end
    BF->>A: Set beamforming vector from codebook
    BF->>B: Set beamforming vector from codebook
```

In the `SetBeamformingVectorForDevice` method:
1. It checks if a beam pair has already been computed and if an update is needed
2. If needed, it computes a matrix of received powers for all combinations of beamforming vectors from the codebooks
3. Finds the beam pair that maximizes the received power
4. Applies the selected beamforming vectors to both devices' antennas

Key attributes:
- `SpectrumPropagationLossModel`: Model for calculating propagation loss
- `MmWavePhyMacCommon`: Configuration parameters for mmWave PHY and MAC layers
- `UpdatePeriod`: Time interval for updating beamforming vectors

Sources: [src/mmwave/model/mmwave-beamforming-model.cc:445-684]()

## Integration with Physical Layer

The beamforming models are integrated with the mmWave physical layer through the `MmWaveSpectrumPhy` class, which uses beamforming models to calculate appropriate beamforming vectors for transmission and reception.

```mermaid
graph TB
    MmWaveSpectrumPhy --- |"Has a"| BF["MmWaveBeamformingModel"]
    MmWaveSpectrumPhy --- |"Transmits/Receives signals"| Channel["SpectrumChannel"]
    BF --- |"Applies beamforming to"| Antenna["PhasedArrayModel"]
    Antenna --- |"Affects signal transmission/reception"| Channel
```

## Usage Examples

Here are examples of how to use the different beamforming models in simulations:

### DFT Beamforming

```cpp
// Create the beamforming model
Ptr<MmWaveDftBeamforming> bfModel = CreateObject<MmWaveDftBeamforming>();

// Set the device and antenna
bfModel->SetDevice(device);
bfModel->SetAntenna(antenna);

// Calculate and apply beamforming vectors
bfModel->SetBeamformingVectorForDevice(otherDevice, otherAntenna);
```

### SVD Beamforming

```cpp
// Create the beamforming model
Ptr<MmWaveSvdBeamforming> bfModel = CreateObject<MmWaveSvdBeamforming>();

// Set the device and antenna
bfModel->SetDevice(device);
bfModel->SetAntenna(antenna);

// Set the channel model
bfModel->SetAttribute("ChannelModel", PointerValue(channelModel));

// Optional: Configure numerical parameters
bfModel->SetAttribute("MaxIterations", UintegerValue(30));
bfModel->SetAttribute("Tolerance", DoubleValue(1e-8));

// Calculate and apply beamforming vectors
bfModel->SetBeamformingVectorForDevice(otherDevice, otherAntenna);
```

### Codebook Beamforming

```cpp
// Create the beamforming model
Ptr<MmWaveCodebookBeamforming> bfModel = CreateObject<MmWaveCodebookBeamforming>();

// Set the device and antenna
bfModel->SetDevice(device);
bfModel->SetAntenna(antenna);

// Configure necessary attributes
bfModel->SetAttribute("MmWavePhyMacCommon", PointerValue(mmWavePhyMac));

// Set the beamforming codebook factory
ObjectFactory factory;
factory.SetTypeId("ns3::BeamformingCodebook");
bfModel->SetBeamformingCodebookFactory(factory);

// Optional: Set update period
bfModel->SetAttribute("UpdatePeriod", TimeValue(MilliSeconds(100)));

// Calculate and apply beamforming vectors
bfModel->SetBeamformingVectorForDevice(otherDevice, otherAntenna);
```

## Implementation Details

### DFT Beamforming Implementation

The DFT beamforming implementation is straightforward, relying on the `PhasedArrayModel` to calculate beamforming vectors. It assumes devices are at fixed positions and optimizes for the line-of-sight path between them.

The key method is `SetBeamformingVectorForDevice`, which:
1. Retrieves positions of both devices
2. Calculates the angles between them
3. Gets beamforming vectors from the antenna models
4. Sets these vectors for both antennas

Sources: [src/mmwave/model/mmwave-beamforming-model.cc:141-171]()

### SVD Beamforming Implementation

The SVD beamforming implementation optimizes beamforming based on actual channel conditions. It:

1. Constructs spatial correlation matrices from the channel matrix
2. Computes eigenvectors using an iterative numerical method (power method)
3. Uses the first eigenvector as the optimal beamforming vector

The eigenvector computation is performed in `GetFirstEigenvector` method:
```cpp
// Iterative process to find the first eigenvector:
// 1. Start with an initial vector
// 2. Multiply it by the correlation matrix
// 3. Normalize the result
// 4. Repeat until convergence or max iterations reached
```

Sources: [src/mmwave/model/mmwave-beamforming-model.cc:316-389](), [src/mmwave/model/mmwave-beamforming-model.cc:391-441]()

### Codebook Beamforming Implementation

The codebook beamforming implementation simulates realistic systems where beamforming vectors are selected from a predefined set. It:

1. Computes received power for all combinations of codebook vectors
2. Selects the pair that maximizes received power

The codebook matrix computation is performed in `ComputeBeamformingCodebookMatrix` method, which:
1. Retrieves codebooks for both devices
2. Tries each combination of beamforming vectors
3. Calculates the received power for each combination
4. Returns a matrix of received powers

Sources: [src/mmwave/model/mmwave-beamforming-model.cc:608-684]()

## Testing

The beamforming models are tested in `mmwave-beamforming-test.cc`, which verifies that:
- DFT beamforming correctly aligns the beam in the direction of the other device
- SVD beamforming correctly computes beamforming vectors based on the channel matrix

Sources: 
- [src/mmwave/test/mmwave-beamforming-test.cc:42-184]() for DFT beamforming test
- [src/mmwave/test/mmwave-beamforming-test.cc:189-367]() for SVD beamforming test

---

# Page: MAC Layer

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

# Page: UE MAC

# UE MAC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lte/helper/lte-helper.cc](src/lte/helper/lte-helper.cc)
- [src/lte/model/lte-ccm-rrc-sap.h](src/lte/model/lte-ccm-rrc-sap.h)
- [src/lte/model/lte-enb-mac.cc](src/lte/model/lte-enb-mac.cc)
- [src/lte/model/lte-rlc-sap.h](src/lte/model/lte-rlc-sap.h)
- [src/lte/model/lte-ue-ccm-rrc-sap.h](src/lte/model/lte-ue-ccm-rrc-sap.h)
- [src/lte/model/lte-ue-component-carrier-manager.cc](src/lte/model/lte-ue-component-carrier-manager.cc)
- [src/lte/model/lte-ue-component-carrier-manager.h](src/lte/model/lte-ue-component-carrier-manager.h)
- [src/lte/model/lte-ue-mac.cc](src/lte/model/lte-ue-mac.cc)
- [src/lte/model/simple-ue-component-carrier-manager.cc](src/lte/model/simple-ue-component-carrier-manager.cc)
- [src/lte/model/simple-ue-component-carrier-manager.h](src/lte/model/simple-ue-component-carrier-manager.h)
- [src/mmwave/model/mmwave-enb-mac.cc](src/mmwave/model/mmwave-enb-mac.cc)
- [src/mmwave/model/mmwave-enb-mac.h](src/mmwave/model/mmwave-enb-mac.h)
- [src/mmwave/model/mmwave-phy-sap.h](src/mmwave/model/mmwave-phy-sap.h)
- [src/mmwave/model/mmwave-ue-mac.cc](src/mmwave/model/mmwave-ue-mac.cc)
- [src/mmwave/model/mmwave-ue-mac.h](src/mmwave/model/mmwave-ue-mac.h)

</details>



This page documents the User Equipment (UE) Medium Access Control (MAC) layer implementation in the ns3-mmwave module. It focuses on the `MmWaveUeMac` class which handles all MAC layer functionality for the UE in mmWave networks, including buffer status reporting, scheduling request processing, logical channel management, and random access procedures. For information about the evolved NodeB (eNB) MAC layer, see [eNB MAC](#4.2).

## Overview

The UE MAC layer serves as an intermediary between the Radio Link Control (RLC) layer and the Physical (PHY) layer in the mmWave protocol stack. It is responsible for multiplexing data from multiple logical channels, reporting buffer status to facilitate scheduling decisions, and transmitting/receiving MAC Protocol Data Units (PDUs).

```mermaid
graph TD
    subgraph "Protocol Stack"
        RLC["RLC Layer"]
        MAC["UE MAC Layer"]
        PHY["PHY Layer"]
        
        RLC <---> |"LteMacSapProvider/User"| MAC
        MAC <---> |"MmWavePhySapProvider/User"| PHY
    end
```

Sources: [src/mmwave/model/mmwave-ue-mac.h:52-57]()

## Architecture

The UE MAC is implemented by the `MmWaveUeMac` class which inherits from `ns3::Object`. It establishes connections with adjacent layers through a set of Service Access Points (SAPs).

```mermaid
classDiagram
    class MmWaveUeMac {
        +GetUeCmacSapProvider()
        +GetUeMacSapProvider()
        +GetPhySapUser()
        +SetPhySapProvider()
        +DoTransmitPdu()
        +DoReportBufferStatus()
        +SendReportBufferStatus()
        +DoSlotIndication()
        +DoReceivePhyPdu()
        +RecvRaResponse()
    }
    
    class MmWaveUePhySapUser {
        <<interface>>
        +ReceivePhyPdu()
        +ReceiveControlMessage()
        +SlotIndication()
        +SetConfigurationParameters()
    }
    
    class LteMacSapProvider {
        <<interface>>
        +TransmitPdu()
        +ReportBufferStatus()
    }
    
    class LteUeCmacSapProvider {
        <<interface>>
        +ConfigureRach()
        +StartContentionBasedRandomAccessProcedure()
        +SetRnti()
        +AddLc()
        +RemoveLc()
    }
    
    MmWaveUeMac --|> MmWaveUePhySapUser : provides
    MmWaveUeMac --|> LteMacSapProvider : provides to RLC
    MmWaveUeMac --|> LteUeCmacSapProvider : provides to RRC
```

Sources: [src/mmwave/model/mmwave-ue-mac.h:58-67](), [src/mmwave/model/mmwave-ue-mac.h:162-185]()

### Service Access Points (SAPs)

The UE MAC interacts with other layers through the following SAPs:

| SAP Type | Interface | Direction | Purpose |
|----------|-----------|-----------|---------|
| `LteMacSapProvider` | Offered to RLC | Upward | Allows RLC to request packet transmission and report buffer status |
| `LteMacSapUser` | Provided by RLC | Downward | Allows MAC to deliver received packets to RLC |
| `LteUeCmacSapProvider` | Offered to RRC | Upward | Allows RRC to configure the MAC layer |
| `LteUeCmacSapUser` | Provided by RRC | Downward | Allows MAC to communicate with RRC |
| `MmWavePhySapProvider` | Provided by PHY | Downward | Allows MAC to send packets and control messages to PHY |
| `MmWaveUePhySapUser` | Offered to PHY | Upward | Allows PHY to deliver packets and notifications to MAC |

Sources: [src/mmwave/model/mmwave-ue-mac.h:130-138](), [src/mmwave/model/mmwave-phy-sap.h:40-149]()

## Key Data Structures

The UE MAC maintains several internal data structures to manage its state:

### Logical Channel Information

```cpp
struct LcInfo
{
    LteUeCmacSapProvider::LogicalChannelConfig lcConfig;
    LteMacSapUser* macSapUser;
};
```

This structure stores configuration parameters and the associated MAC SAP user interface for each logical channel managed by the UE MAC.

### HARQ Process Information

```cpp
struct UlHarqProcessInfo
{
    Ptr<PacketBurst> m_pktBurst;
    std::vector<uint8_t> m_lcidList;
};
```

This structure maintains information about packets in transmission for each HARQ process, including the packet burst and the list of logical channel IDs associated with the packets.

Sources: [src/mmwave/model/mmwave-ue-mac.h:156-162](), [src/mmwave/model/mmwave-ue-mac.h:169-173]()

## Data Flow

### Uplink Data Flow

```mermaid
sequenceDiagram
    participant RLC
    participant MAC as UE MAC
    participant ENB as eNB MAC
    participant PHY
    
    RLC->>MAC: ReportBufferStatus()
    MAC->>PHY: SendControlMessage(BSR)
    Note over PHY,ENB: Buffer Status Report
    ENB->>PHY: SendControlMessage(UL-DCI)
    PHY->>MAC: ReceiveControlMessage(UL-DCI)
    Note over MAC: Processes DCI
    MAC->>RLC: NotifyTxOpportunity()
    RLC->>MAC: TransmitPdu()
    MAC->>PHY: SendMacPdu()
    Note over PHY,ENB: Data Transmission
```

1. The RLC layer reports buffer status using `ReportBufferStatus()` 
2. The UE MAC sends a Buffer Status Report (BSR) to the eNB
3. The eNB scheduler allocates resources and sends a UL-DCI (Uplink Downlink Control Information)
4. The UE MAC processes the DCI and notifies RLC of a transmission opportunity
5. The RLC sends PDUs to the MAC which are then transmitted to the PHY

Sources: [src/mmwave/model/mmwave-ue-mac.cc:380-408](), [src/mmwave/model/mmwave-ue-mac.cc:410-471](), [src/mmwave/model/mmwave-ue-mac.cc:312-376]()

### Downlink Data Flow

```mermaid
sequenceDiagram
    participant PHY
    participant MAC as UE MAC
    participant RLC
    
    PHY->>MAC: ReceivePhyPdu()
    Note over MAC: Processes MAC header
    Note over MAC: Extracts LCIDs
    MAC->>RLC: ReceivePdu()
```

1. The PHY layer delivers received PDUs to the UE MAC
2. The MAC processes the MAC header and extracts logical channel IDs (LCIDs)
3. The MAC forwards the payload to the appropriate RLC entity based on the LCID

Sources: [src/mmwave/model/mmwave-ue-mac.cc:532-602]()

## Key Functionalities

### Buffer Status Reporting

The UE MAC periodically reports the status of its transmission buffers to the eNB to assist in uplink scheduling decisions. This is implemented in the `SendReportBufferStatus()` method, which collects buffer status information from all logical channels and constructs a Buffer Status Report (BSR) that is sent to the eNB.

```mermaid
flowchart TD
    A["SendReportBufferStatus()"] --> B["Check if MAC is initialized"]
    B -->|"Yes"| C["Check if BSR reports exist"]
    C -->|"Yes"| D["Create BSR message"]
    D --> E["Aggregate buffer status for each LCG"]
    E --> F["Send BSR to eNB through PHY"]
    B -->|"No"| G["Defer BSR"]
    C -->|"No"| H["No BSR to transmit"]
```

The BSR contains buffer status information for each of the four Logical Channel Groups (LCGs), indicating the amount of data waiting for transmission.

Sources: [src/mmwave/model/mmwave-ue-mac.cc:410-471]()

### Packet Transmission

When the UE MAC receives a transmission opportunity, it processes the UL grant and transmits data from its buffers. This is handled in the `DoTransmitPdu()` method:

1. The RLC layer provides PDUs through the `TransmitPdu()` method
2. The MAC adds appropriate headers and stores the PDU in the HARQ buffer
3. When all RLC PDUs for a transmission opportunity have been received, the complete MAC PDU is sent to the PHY layer

Sources: [src/mmwave/model/mmwave-ue-mac.cc:312-376]()

### Random Access Procedure

The UE MAC implements the random access procedure for initial access and connection re-establishment. When triggered by the RRC, the UE selects a random access preamble and transmits it to the eNB. Upon receiving a Random Access Response (RAR), the UE uses the temporary C-RNTI and other parameters contained in the response.

```mermaid
flowchart TD
    A["Start RA Procedure"] --> B["Select Random Preamble"]
    B --> C["Send Preamble to eNB"]
    C --> D["Wait for RA Response"]
    D -->|"Response Received"| E["Process RA Response"]
    E --> F["Set Temporary C-RNTI"]
    F --> G["Notify RRC of Success"]
    D -->|"No Response"| H["Retry with new Preamble"]
```

Sources: [src/mmwave/model/mmwave-ue-mac.cc:617-646]()

### Slot Indication Handling

The UE MAC responds to slot indications from the PHY layer, which drive its timing. In the `DoSlotIndication()` method, the MAC updates its internal frame, subframe, and slot counters, refreshes HARQ processes, and triggers BSR reports when necessary.

Sources: [src/mmwave/model/mmwave-ue-mac.cc:510-528]()

## Configuration Parameters

The UE MAC can be configured with several parameters through its TypeId system:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `UpdateUeSinrEstimatePeriod` | Period (in ms) of reporting SINR estimate | 25.6 ms |
| `InterRatHoCapable` | Whether UE supports handover between LTE and mmWave | false |

The UE MAC also maintains other configuration state:

| Variable | Description | Default Value |
|----------|-------------|---------------|
| `m_componentCarrierId` | Component Carrier identifier | 0 |
| `m_bsrPeriodicity` | Periodicity of Buffer Status Reports | 100 μs |
| `m_rnti` | Radio Network Temporary Identifier | 0 (until configured) |

Sources: [src/mmwave/model/mmwave-ue-mac.cc:222-242](), [src/mmwave/model/mmwave-ue-mac.cc:245-254]()

## Component Carrier Support

The UE MAC supports carrier aggregation through the component carrier framework. Each UE can have multiple component carriers, each with its own MAC instance. The `ComponentCarrierId` parameter identifies which carrier this MAC instance is associated with. The primary carrier (ID 0) is responsible for sending Buffer Status Reports, while secondary carriers only handle data transmission.

Sources: [src/mmwave/model/mmwave-ue-mac.cc:279-283](), [src/mmwave/model/mmwave-ue-mac.cc:521-526]()

## Integration with LTE Components

The mmWave UE MAC reuses some interfaces from the LTE module, particularly the SAP interfaces for communication with RLC and RRC. This allows for easier integration with existing LTE components and facilitates dual connectivity scenarios where a UE might connect to both LTE and mmWave networks.

Sources: [src/lte/model/simple-ue-component-carrier-manager.cc:55-129](), [src/lte/model/lte-ue-component-carrier-manager.h:50-115]()

---

# Page: eNB MAC

# eNB MAC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mmwave/model/mmwave-enb-mac.cc](src/mmwave/model/mmwave-enb-mac.cc)
- [src/mmwave/model/mmwave-enb-mac.h](src/mmwave/model/mmwave-enb-mac.h)
- [src/mmwave/model/mmwave-phy-sap.h](src/mmwave/model/mmwave-phy-sap.h)
- [src/mmwave/model/mmwave-ue-mac.cc](src/mmwave/model/mmwave-ue-mac.cc)
- [src/mmwave/model/mmwave-ue-mac.h](src/mmwave/model/mmwave-ue-mac.h)

</details>



This page documents the Evolved Node B (eNB) Medium Access Control (MAC) layer implementation in the NS-3 mmWave module. The eNB MAC acts as the central coordinator for the radio interface at the base station, managing scheduling, HARQ processes, and control message exchanges between the physical layer and higher layers.

For information about the UE (User Equipment) MAC implementation, see [UE MAC](#4.1).

## 1. Overview and Purpose

The mmWave eNB MAC layer is responsible for:

- Coordinating the transmission and reception of data between higher layers and the PHY layer
- Processing control information from UEs (such as Buffer Status Reports, HARQ feedback, and CQI reports)
- Handling Random Access procedures 
- Interfacing with the scheduler to allocate radio resources
- Managing uplink and downlink HARQ processes

The eNB MAC is implemented in the `MmWaveEnbMac` class which follows the LTE protocol design but is adapted for mmWave characteristics including much shorter transmission time intervals and slot-based scheduling.

```mermaid
graph TB
    subgraph "Protocol Stack Context"
        RLC["RLC Layer"]
        SCHED["MAC Scheduler"]
        MAC["eNB MAC"]
        PHY["PHY Layer"]
        
        RLC <--"LteMacSapProvider<br>LteMacSapUser"--> MAC
        MAC <--"MmWaveMacSchedSapProvider<br>MmWaveMacSchedSapUser"--> SCHED
        MAC <--"MmWavePhySapProvider<br>MmWaveEnbPhySapUser"--> PHY
    end
```

Sources: [src/mmwave/model/mmwave-enb-mac.h:61-304](), [src/mmwave/model/mmwave-phy-sap.h:46-114]()

## 2. Class Architecture

The `MmWaveEnbMac` class provides interfaces to interact with adjacent layers through Service Access Points (SAPs).

```mermaid
classDiagram
    class MmWaveEnbMac {
        -MmWavePhyMacCommon* m_phyMacConfig
        -uint32_t m_frameNum
        -uint8_t m_sfNum
        -uint8_t m_slotNum
        +SetConfigurationParameters()
        +DoSlotIndication()
        +DoReceivePhyPdu()
        +DoReceiveControlMessage()
        +DoTransmitPdu()
        +DoSchedConfigIndication()
    }
    
    class MmWavePhySapProvider {
        +SendMacPdu()
        +SendControlMessage()
        +SetSlotAllocInfo()
    }
    
    class MmWaveEnbPhySapUser {
        +ReceivePhyPdu()
        +ReceiveControlMessage()
        +SlotIndication()
        +UlCqiReport()
        +UlHarqFeedback()
    }
    
    class MmWaveMacSchedSapProvider {
        +SchedDlRlcBufferReq()
        +SchedTriggerReq()
        +SchedDlCqiInfoReq()
        +SchedUlCqiInfoReq()
        +SchedUlMacCtrlInfoReq()
    }
    
    class MmWaveMacSchedSapUser {
        +SchedConfigInd()
    }
    
    class LteMacSapProvider {
        +TransmitPdu()
        +ReportBufferStatus()
    }
    
    MmWaveEnbMac --> MmWavePhySapProvider : uses
    MmWaveEnbMac --> MmWaveMacSchedSapProvider : uses
    MmWaveEnbMac ..> MmWaveEnbPhySapUser : implements
    MmWaveEnbMac ..> MmWaveMacSchedSapUser : implements
    MmWaveEnbMac ..> LteMacSapProvider : implements
```

Sources: [src/mmwave/model/mmwave-enb-mac.h:62-302](), [src/mmwave/model/mmwave-phy-sap.h:48-113]()

### 2.1 Key Data Structures

The eNB MAC maintains several important data structures:

1. **HARQ Processes Buffer**:
   ```cpp
   std::map<uint16_t, MmWaveDlHarqProcessesBuffer_t> m_miDlHarqProcessesPackets;
   ```
   Stores packets being transmitted with HARQ for each UE.

2. **CQI Information**:
   ```cpp
   std::vector<DlCqiInfo> m_dlCqiReceived;
   std::vector<MmWaveMacSchedSapProvider::SchedUlCqiInfoReqParameters> m_ulCqiReceived;
   ```
   Buffers for storing channel quality information.

3. **MAC PDU Map**:
   ```cpp
   std::map<uint32_t, struct MacPduInfo> m_macPduMap;
   ```
   Temporarily stores MAC PDUs being assembled.

4. **RLC Attachment Map**:
   ```cpp
   std::map<uint16_t, std::map<uint8_t, LteMacSapUser*>> m_rlcAttached;
   ```
   Keeps track of RLC entities attached to this MAC layer.

Sources: [src/mmwave/model/mmwave-enb-mac.h:244-269]()

## 3. Interfaces and Service Access Points

The eNB MAC communicates with other layers through various Service Access Points (SAPs):

### 3.1 PHY Layer Interface

```mermaid
sequenceDiagram
    participant PHY as MmWavePhy
    participant MAC as MmWaveEnbMac
    
    Note over PHY,MAC: PHY to MAC (MmWaveEnbPhySapUser)
    PHY->>MAC: SlotIndication(sfnSf)
    PHY->>MAC: ReceivePhyPdu(packet)
    PHY->>MAC: ReceiveControlMessage(msg)
    PHY->>MAC: UlCqiReport(cqi)
    PHY->>MAC: UlHarqFeedback(info)
    
    Note over PHY,MAC: MAC to PHY (MmWavePhySapProvider)
    MAC->>PHY: SendMacPdu(packet)
    MAC->>PHY: SendControlMessage(msg)
    MAC->>PHY: SetSlotAllocInfo(slotInfo)
```

The PHY-MAC interface enables:
- Notification of slot boundaries via `SlotIndication`
- Transfer of data packets between layers
- Exchange of control messages (BSR, CQI reports, HARQ feedback)
- Configuration of slot allocations from scheduler

Sources: [src/mmwave/model/mmwave-phy-sap.h:48-114](), [src/mmwave/model/mmwave-enb-mac.cc:141-202]()

### 3.2 Scheduler Interface

```mermaid
sequenceDiagram
    participant MAC as MmWaveEnbMac
    participant SCHED as MmWaveMacScheduler
    
    Note over MAC,SCHED: MAC to Scheduler (MmWaveMacSchedSapProvider)
    MAC->>SCHED: SchedDlRlcBufferReq(params)
    MAC->>SCHED: SchedTriggerReq(params)
    MAC->>SCHED: SchedDlCqiInfoReq(params)
    MAC->>SCHED: SchedUlCqiInfoReq(params)
    MAC->>SCHED: SchedUlMacCtrlInfoReq(params)
    
    Note over MAC,SCHED: Scheduler to MAC (MmWaveMacSchedSapUser)
    SCHED->>MAC: SchedConfigInd(params)
```

The scheduler interface allows:
- Reporting of DL buffer status from RLC via MAC to the scheduler
- Triggering of scheduling decisions for each slot
- Providing CQI information to scheduler
- Delivering scheduling decisions back to MAC

Sources: [src/mmwave/model/mmwave-enb-mac.cc:204-226](), [src/mmwave/model/mmwave-enb-mac.cc:927-1040]()

### 3.3 RLC Layer Interface

```mermaid
sequenceDiagram
    participant RLC as "RLC Layer"
    participant MAC as MmWaveEnbMac
    
    Note over RLC,MAC: RLC to MAC (LteMacSapProvider)
    RLC->>MAC: ReportBufferStatus(params)
    RLC->>MAC: TransmitPdu(params)
    
    Note over RLC,MAC: MAC to RLC (LteMacSapUser)
    MAC->>RLC: NotifyTxOpportunity(params)
    MAC->>RLC: ReceivePdu(params)
```

The RLC-MAC interface:
- Allows RLC to report buffer status to MAC
- Enables MAC to notify RLC of transmission opportunities
- Facilitates transfer of PDUs between layers

Sources: [src/mmwave/model/mmwave-enb-mac.cc:306-338](), [src/mmwave/model/mmwave-enb-mac.cc:628-686]()

## 4. Operational Flow

### 4.1 Slot-Based Processing

The eNB MAC operates on a slot-by-slot basis, processing events at slot boundaries through the `DoSlotIndication` function:

```mermaid
flowchart TD
    Start["DoSlotIndication(sfnSf)"] --> UpdateCounters["Update frame/subframe/slot counters"]
    UpdateCounters --> ProcessDlCqi["Process DL CQI information"]
    ProcessDlCqi --> ProcessRach["Process RACH preambles"]
    ProcessRach --> ProcessUlCqi["Process UL CQI information"]
    ProcessUlCqi --> ProcessBSR["Process BSR reports"]
    
    ProcessBSR --> SlotStart{"Is slot start?"}
    SlotStart -->|Yes| ScheduleNextSlot["Trigger scheduler for future slot"]
    ScheduleNextSlot --> ProcessHarq["Forward HARQ feedback to scheduler"]
    ProcessHarq --> TriggerScheduler["Call SchedTriggerReq()"]
    
    SlotStart -->|No| End["End slot processing"]
    TriggerScheduler --> End
```

The slot indication processing:
1. Updates internal counters
2. Processes pending CQI information
3. Handles RACH procedures
4. Processes UL BSR reports
5. Triggers the scheduler with L1-L2 latency consideration

Sources: [src/mmwave/model/mmwave-enb-mac.cc:468-598]()

### 4.2 Downlink Data Transmission

```mermaid
flowchart TD
    Start["DoSchedConfigIndication(params)"] --> ProcessConfig["Process scheduling configuration"]
    ProcessConfig --> SetPhyAlloc["Inform PHY about allocations"]
    
    SetPhyAlloc --> Loop["For each TTI allocation"]
    Loop --> CheckDL{"Is DL allocation?"}
    
    CheckDL -->|Yes| CheckNDI{"Is new data (NDI=1)?"}
    CheckNDI -->|Yes| CreateMacPdu["Create new MAC PDU"]
    CreateMacPdu --> NotifyRLC["Notify RLC of TX opportunity"]
    NotifyRLC --> AssemblePDU["Assemble MAC PDU with subheaders"]
    AssemblePDU --> SendToHarq["Store in HARQ buffer"]
    SendToHarq --> SendToPhy["Send to PHY layer"]
    
    CheckNDI -->|No| RetransmitPdu["Retrieve PDU from HARQ buffer"]
    RetransmitPdu --> ResendToPhy["Resend to PHY layer"]
    
    CheckDL -->|No| Continue["Continue to next allocation"]
    
    SendToPhy --> Continue
    ResendToPhy --> Continue
    Continue --> Exit["Exit when done"]
```

When the scheduler provides slot allocations:
1. The MAC receives `SchedConfigIndication` with allocation details
2. For new transmissions (NDI=1):
   - MAC creates PDU headers
   - Notifies RLC for each logical channel
   - Assembles the complete MAC PDU
   - Stores in HARQ buffer and sends to PHY
3. For retransmissions (NDI=0):
   - Retrieves PDU from HARQ buffer
   - Resends to PHY with updated parameters

Sources: [src/mmwave/model/mmwave-enb-mac.cc:927-1073]()

### 4.3 Uplink Data Reception

When the PHY layer receives uplink data, it forwards it to the MAC layer through the `DoReceivePhyPdu` function:

```mermaid
flowchart TD
    Start["DoReceivePhyPdu(p)"] --> ExtractTag["Extract RNTI tag"]
    ExtractTag --> RemoveMacHeader["Remove MAC header"]
    RemoveMacHeader --> ExtractSubheaders["Extract MAC subheaders"]
    
    ExtractSubheaders --> ProcessLoop["For each subheader"]
    ProcessLoop --> FindRLC{"Find RLC entity"}
    
    FindRLC -->|Found| ExtractPdu["Extract RLC PDU"]
    ExtractPdu --> ForwardToRlc["Forward PDU to RLC"]
    
    FindRLC -->|Not Found| LogError["Log error"]
    
    ForwardToRlc --> NextSubheader["Process next subheader"]
    LogError --> NextSubheader
    
    NextSubheader --> Done{"All subheaders processed?"}
    Done -->|No| ProcessLoop
    Done -->|Yes| End["End processing"]
```

The uplink data reception process:
1. Extracts the RNTI from the packet
2. Removes the MAC header and extracts subheaders
3. For each logical channel:
   - Finds the corresponding RLC entity
   - Extracts the RLC PDU
   - Forwards the PDU to the RLC layer

Sources: [src/mmwave/model/mmwave-enb-mac.cc:628-686]()

## 5. Control Message Handling

The eNB MAC processes various control messages:

```mermaid
flowchart TD
    Start["DoReceiveControlMessage(msg)"] --> CheckType{"Message Type?"}
    
    CheckType -->|DL_CQI| ProcessDlCqi["Store DL CQI information"]
    ProcessDlCqi --> End["End processing"]
    
    CheckType -->|BSR| ProcessBsr["Extract Buffer Status Report"]
    ProcessBsr --> ConvertToMacCe["Convert to MacCeListElement"]
    ConvertToMacCe --> ForwardToCcm["Forward to CCM MAC SAP"]
    ForwardToCcm --> StoreForScheduler["Store for scheduler"]
    StoreForScheduler --> End
    
    CheckType -->|DL_HARQ| ProcessHarq["Process HARQ feedback"]
    ProcessHarq --> UpdateHarqBuffer["Update HARQ buffer"]
    UpdateHarqBuffer --> StoreHarqInfo["Store for scheduler"]
    StoreHarqInfo --> End
    
    CheckType -->|Other| LogError["Log unhandled message"]
    LogError --> End
```

The control message types include:
1. **DL_CQI**: Channel quality indicators from UEs
2. **BSR**: Buffer Status Reports indicating UE transmission queue lengths
3. **DL_HARQ**: HARQ feedback for previous transmissions

Sources: [src/mmwave/model/mmwave-enb-mac.cc:756-796]()

### 5.1 Random Access Procedure

The eNB MAC handles Random Access (RA) procedures for UE initial access:

```mermaid
sequenceDiagram
    participant UE as UE MAC
    participant PHY_UE as UE PHY
    participant PHY_ENB as eNB PHY
    participant ENB as eNB MAC
    
    UE->>PHY_UE: SendRachPreamble(preambleId)
    PHY_UE->>PHY_ENB: Transmit preamble
    PHY_ENB->>ENB: ReceiveRachPreamble(raId)
    
    Note over ENB: Counts received preambles
    
    ENB->>PHY_ENB: SendControlMessage(RarMessage)
    PHY_ENB->>PHY_UE: Transmit RAR
    PHY_UE->>UE: ReceiveControlMessage(RarMessage)
    
    Note over UE: Sets RNTI and continues access
```

During slot processing:
1. The eNB processes received RACH preambles
2. For each preamble, it either:
   - Allocates a new temporary C-RNTI for contention-based RA
   - Uses existing RNTI for non-contention based RA
3. Sends Random Access Response (RAR) messages to UEs

Sources: [src/mmwave/model/mmwave-enb-mac.cc:444-447](), [src/mmwave/model/mmwave-enb-mac.cc:489-525]()

## 6. Relation to Other Components

The eNB MAC sits at the center of the protocol stack, interfacing with multiple components:

```mermaid
graph TB
    RLC["RLC Layer"] <-->|"LteMacSapProvider<br>LteMacSapUser"| ENBMAC["MmWaveEnbMac"]
    ENBMAC <-->|"MmWaveEnbPhySapUser<br>MmWavePhySapProvider"| PHY["MmWavePhy"]
    ENBMAC <-->|"MmWaveMacSchedSapUser<br>MmWaveMacSchedSapProvider"| SCHED["MmWaveScheduler"]
    ENBMAC <-->|"LteEnbCmacSapProvider<br>LteEnbCmacSapUser"| RRC["LteEnbRrc"]
    ENBMAC <-->|"LteCcmMacSapProvider<br>LteCcmMacSapUser"| CCM["LteEnbComponentCarrierManager"]
    
    classDef main fill:#f9f,stroke:#333,stroke-width:2px;
    class ENBMAC main;
```

Key interactions include:
1. **RLC Layer**: For data transfer and buffer status reports
2. **PHY Layer**: For transmitting/receiving data and control messages
3. **Scheduler**: For resource allocation decisions
4. **RRC**: For radio resource control configuration
5. **CCM**: For carrier aggregation support

Sources: [src/mmwave/model/mmwave-enb-mac.h:61-302]()

## 7. Key Implementation Details

### 7.1 HARQ Management

The eNB MAC manages downlink HARQ processes through:

| Data Structure | Purpose |
|----------------|---------|
| `m_miDlHarqProcessesPackets` | Stores packets for each UE's HARQ processes |
| `m_dlHarqInfoReceived` | Stores HARQ ACK/NACK feedback from UEs |
| `m_ulHarqInfoReceived` | Stores HARQ information for UL transmissions |

When HARQ feedback is received:
- For ACKs: The MAC discards buffered packets
- For NACKs: The MAC keeps packets for retransmission
- HARQ feedback is forwarded to the scheduler

Sources: [src/mmwave/model/mmwave-enb-mac.cc:830-870]()

### 7.2 Component Carrier Support

The eNB MAC includes support for carrier aggregation:

```cpp
uint8_t m_componentCarrierId;
LteCcmMacSapProvider* m_ccmMacSapProvider;
LteCcmMacSapUser* m_ccmMacSapUser;
```

This allows:
- MAC to be identified by component carrier ID
- Interaction with the LTE Component Carrier Manager
- Support for multi-carrier operations

Sources: [src/mmwave/model/mmwave-enb-mac.h:232-237](), [src/mmwave/model/mmwave-enb-mac.cc:426-429]()

## 8. Summary

The eNB MAC plays a central role in the mmWave protocol stack, coordinating communication between higher and lower layers. Its key functionalities include:

1. Managing the transmission and reception of data PDUs
2. Processing and forwarding control information
3. Handling HARQ processes for error recovery
4. Interfacing with scheduler for resource allocation
5. Supporting random access procedures
6. Providing carrier aggregation capabilities

Through its slot-based processing mechanism, it adapts the LTE MAC design to the unique requirements of mmWave communications with much shorter TTIs and more frequent scheduling decisions.

---

# Page: MAC Headers

# MAC Headers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mmwave/model/mmwave-flex-tti-maxrate-mac-scheduler.h](src/mmwave/model/mmwave-flex-tti-maxrate-mac-scheduler.h)
- [src/mmwave/model/mmwave-flex-tti-pf-mac-scheduler.h](src/mmwave/model/mmwave-flex-tti-pf-mac-scheduler.h)
- [src/mmwave/model/mmwave-mac-pdu-header.cc](src/mmwave/model/mmwave-mac-pdu-header.cc)
- [src/mmwave/model/mmwave-mac-pdu-header.h](src/mmwave/model/mmwave-mac-pdu-header.h)
- [src/mmwave/model/mmwave-mac-pdu-tag.cc](src/mmwave/model/mmwave-mac-pdu-tag.cc)
- [src/mmwave/model/mmwave-mac-pdu-tag.h](src/mmwave/model/mmwave-mac-pdu-tag.h)
- [src/mmwave/model/mmwave-mac-sched-sap.h](src/mmwave/model/mmwave-mac-sched-sap.h)

</details>



## Overview

This document describes the MAC (Medium Access Control) header formats and structures used in the ns3-mmwave module. MAC headers play a crucial role in the data transmission process, encapsulating RLC (Radio Link Control) PDUs and providing necessary control information for proper packet handling. For information about the overall MAC layer implementation, see [MAC Layer](#4).

The mmWave MAC headers follow a format based on 3GPP specifications, with adaptations specific to the mmWave module implementation.

Sources: [src/mmwave/model/mmwave-mac-pdu-header.h]()

## MAC PDU Structure

The MAC Protocol Data Unit (PDU) is the data unit exchanged between the MAC layer and the physical (PHY) layer. A MAC PDU consists of a MAC header followed by zero or more MAC Service Data Units (SDUs), which are typically RLC PDUs from the layer above.

```mermaid
graph LR
    subgraph "MAC PDU"
        Header["MAC Header"]
        SDUs["MAC SDUs (RLC PDUs)"]
    end
    
    Header --> SDUs
```

The MAC PDU header itself consists of multiple subheaders, each corresponding to a logical channel's data or control element.

```mermaid
graph LR
    subgraph "MAC PDU Header"
        SH1["Subheader 1"]
        SH2["Subheader 2"]
        SHN["Subheader N"]
    end
    
    SH1 --> SH2 --> SHN
```

Sources: [src/mmwave/model/mmwave-mac-pdu-header.h]()

## MAC Header Implementation

The mmWave module implements MAC headers through the `MmWaveMacPduHeader` class which inherits from the ns-3 `Header` class. This class is responsible for serializing and deserializing MAC headers during packet transmission and reception.

```mermaid
classDiagram
    class Header {
        +GetSerializedSize()
        +Serialize()
        +Deserialize()
        +Print()
    }
    
    class MmWaveMacPduHeader {
        -std::vector~MacSubheader~ m_subheaderList
        -uint32_t m_headerSize
        +AddSubheader()
        +GetSubheaders()
        +Serialize()
        +Deserialize()
    }
    
    class MacSubheader {
        +uint8_t m_lcid
        +uint32_t m_size
        +GetSize()
    }
    
    Header <|-- MmWaveMacPduHeader
    MmWaveMacPduHeader *-- MacSubheader
```

Sources: [src/mmwave/model/mmwave-mac-pdu-header.h:72-104](), [src/mmwave/model/mmwave-mac-pdu-header.h:42-70]()

## MAC Subheader Format

Each MAC subheader follows a specific format according to 3GPP specifications, with fields for Logical Channel ID (LCID) and the size of the corresponding MAC SDU.

```mermaid
graph TD
    subgraph "MAC Subheader Format"
        OCT1["Octet 1: R/R/E/LCID"]
        OCT2["Octet 2: F/Length (7 bits)"]
        OCT3["Octet 3: Length (7 bits) (Optional)"]
        OCT4["Octet 4: Length (8 bits) (Optional)"]
    end
    
    OCT1 --> OCT2
    OCT2 -- "If F=1 (length > 127)" --> OCT3
    OCT3 -- "If extension flag set (length > 16383)" --> OCT4
```

Where:
- R: Reserved bit
- E: Extension bit (1 if more subheaders follow)
- LCID: Logical Channel ID (5 bits)
- F: Format bit (1 if length > 127 bits)
- Length: Size of the corresponding MAC SDU

The implementation in the code handles these fields during serialization and deserialization:

Sources: [src/mmwave/model/mmwave-mac-pdu-header.cc:67-106](), [src/mmwave/model/mmwave-mac-pdu-header.cc:109-150]()

## Subheader Size Calculation

The `MacSubheader` struct provides a method to calculate its own size based on the SDU size it represents:

- If SDU size > 127 bytes: 3 bytes for the subheader
- Otherwise: 2 bytes for the subheader

For very large SDUs (> 16383 bytes), an additional byte is used, resulting in a 4-byte subheader.

| SDU Size Range | Subheader Size |
|----------------|----------------|
| 0-127 bytes    | 2 bytes        |
| 128-16383 bytes| 3 bytes        |
| >16383 bytes   | 4 bytes        |

Sources: [src/mmwave/model/mmwave-mac-pdu-header.h:56-66](), [src/mmwave/model/mmwave-mac-pdu-header.cc:157-173]()

## MAC PDU Tag

In addition to the MAC header, the mmWave module also uses MAC PDU tags to attach additional information to packets that isn't part of the actual header. The `MmWaveMacPduTag` class implements this functionality.

```mermaid
classDiagram
    class Tag {
        +GetSerializedSize()
        +Serialize()
        +Deserialize()
        +Print()
    }
    
    class MmWaveMacPduTag {
        -SfnSf m_sfnSf
        -uint8_t m_numSym
        -uint32_t m_tagSize
        +GetSfn()
        +SetSfn()
        +SetNumSym()
        +Serialize()
        +Deserialize()
    }
    
    class SfnSf {
        +uint32_t m_frameNum
        +uint8_t m_sfNum
        +uint8_t m_slotNum
        +uint8_t m_symStart
    }
    
    Tag <|-- MmWaveMacPduTag
    MmWaveMacPduTag -- SfnSf
```

The `SfnSf` structure contains:
- Frame number
- Subframe number
- Slot number
- Starting symbol number

This information is crucial for scheduling and synchronization in the mmWave system.

Sources: [src/mmwave/model/mmwave-mac-pdu-tag.h:44-76](), [src/mmwave/model/mmwave-mac-pdu-tag.cc:43-95]()

## Integration with MAC Layer

The MAC headers and tags are used by the MAC layer entities (UE MAC and eNB MAC) to format packets for transmission over the PHY layer. They are also used by the scheduler to determine the size of transmissions and organize RLC PDUs.

```mermaid
flowchart TD
    RLC["RLC Layer"] -->|"RLC PDUs"| MAC["MAC Layer"]
    MAC -->|"Adds MAC Header"| Format["Create MAC PDU"]
    Format -->|"Adds MAC Tag"| Tagged["Tagged MAC PDU"]
    Tagged -->|"Send to PHY"| PHY["PHY Layer"]
    
    PHY2["PHY Layer"] -->|"Receive MAC PDU"| RMAC["MAC Layer"]
    RMAC -->|"Remove MAC Header"| Extract["Extract RLC PDUs"]
    Extract -->|"Pass RLC PDUs"| RLC2["RLC Layer"]
```

The MAC scheduler uses information about MAC header sizes when calculating the total size of a transmission:

Sources: [src/mmwave/model/mmwave-flex-tti-pf-mac-scheduler.h:423-425](), [src/mmwave/model/mmwave-flex-tti-maxrate-mac-scheduler.h:421-423]()

## Conclusion

MAC headers in the ns3-mmwave module provide the necessary structure for encapsulating higher-layer data (RLC PDUs) for transmission over the air interface. The implementation follows 3GPP specifications with adaptations for the mmWave context, supporting variable-length headers based on the size of the encapsulated data.

The MAC header structure, along with the MAC PDU tag system, provides all the necessary metadata for proper packet handling, scheduling, and synchronization in the mmWave communication system.

---

# Page: RLC Layer

# RLC Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lte/model/lte-rlc-am-header.cc](src/lte/model/lte-rlc-am-header.cc)
- [src/lte/model/lte-rlc-am.cc](src/lte/model/lte-rlc-am.cc)
- [src/lte/model/lte-rlc-am.h](src/lte/model/lte-rlc-am.h)
- [src/lte/model/lte-rlc-um-lowlat.cc](src/lte/model/lte-rlc-um-lowlat.cc)
- [src/lte/model/lte-rlc-um-lowlat.h](src/lte/model/lte-rlc-um-lowlat.h)

</details>



The Radio Link Control (RLC) layer is an essential component of the LTE/5G protocol stack in the ns3-mmwave module. It sits between the Packet Data Convergence Protocol (PDCP) layer and the Medium Access Control (MAC) layer, managing the segmentation, reassembly, and error correction of data packets. This document describes the implementation of the RLC layer in the ns3-mmwave module, covering both Acknowledged Mode (AM) and Unacknowledged Mode (UM) variants.

## Overview

The RLC layer in ns3-mmwave provides two main modes of operation:

1. **Acknowledged Mode (AM)** - Provides reliable data transfer with ARQ-based error correction
2. **Unacknowledged Mode Low Latency (UM)** - Optimized for low latency applications without retransmissions

Both implementations extend from the base `LteRlc` class and provide different reliability/latency tradeoffs for various traffic types.

Sources:
- [src/lte/model/lte-rlc-am.h:46-323]()
- [src/lte/model/lte-rlc-um-lowlat.h:42-155]()

## RLC Layer Architecture

The RLC layer architecture in ns3-mmwave is illustrated in the following diagram:

```mermaid
graph TB
    subgraph "Upper Layer"
        PDCP["PDCP Layer"]
    end

    subgraph "RLC Layer"
        direction TB
        RLC["LteRlc (Base Class)"]
        AM["LteRlcAm"]
        UM["LteRlcUmLowLat"]
        
        RLC --> AM
        RLC --> UM
        
        subgraph "RLC AM Components"
            AM_TX["Transmission Logic"]
            AM_RX["Reception Logic"]
            AM_ARQ["ARQ Mechanism"]
            AM_STATUS["Status Reporting"]
            AM_BUFFER["Buffer Management"]
            
            AM --> AM_TX
            AM --> AM_RX
            AM --> AM_ARQ
            AM --> AM_STATUS
            AM --> AM_BUFFER
        end
        
        subgraph "RLC UM Components"
            UM_TX["Transmission Logic"]
            UM_RX["Reception Logic"]
            UM_BUFFER["Buffer Management"]
            
            UM --> UM_TX
            UM --> UM_RX
            UM --> UM_BUFFER
        end
    end

    subgraph "Lower Layer"
        MAC["MAC Layer"]
    end

    PDCP <---> RLC
    RLC <---> MAC
```

Sources:
- [src/lte/model/lte-rlc-am.h:48-323]()
- [src/lte/model/lte-rlc-um-lowlat.h:45-151]()

## Key Interfaces and SAPs

RLC Layer integrates with adjacent layers through Service Access Points (SAPs):

```mermaid
graph TB
    subgraph "PDCP Layer"
        PDCP["PDCP"]
    end
    
    subgraph "RLC Layer"
        RLC_PDCP_SAP["RLC SAP Provider"]
        RLC_MAC_SAP["RLC MAC SAP User"]
        RLC_AM["LteRlcAm"]
        RLC_UM["LteRlcUmLowLat"]
        
        RLC_PDCP_SAP --- RLC_AM
        RLC_PDCP_SAP --- RLC_UM
        RLC_MAC_SAP --- RLC_AM
        RLC_MAC_SAP --- RLC_UM
    end
    
    subgraph "MAC Layer"
        MAC["MAC"]
    end
    
    PDCP <--"DoTransmitPdcpPdu()"--> RLC_PDCP_SAP
    RLC_MAC_SAP <--"DoNotifyTxOpportunity()
    DoReceivePdu()"--> MAC
```

Sources:
- [src/lte/model/lte-rlc-am.h:71-122]()
- [src/lte/model/lte-rlc-um-lowlat.h:56-68]()

## RLC Acknowledged Mode (AM)

The RLC AM implementation provides reliable data transfer through ARQ-based retransmissions. It maintains sequence numbers to track PDUs and uses status reports to request retransmissions of missing PDUs.

### State Variables

RLC AM maintains state variables as specified in 3GPP TS 36.322:

```mermaid
graph LR
    subgraph "Transmitter State Variables"
        VT_A["VT(A): Ack state variable"]
        VT_MS["VT(MS): Max sequence number"]
        VT_S["VT(S): Send state variable"]
        POLL_SN["POLL_SN: Poll sequence number"]
    end
    
    subgraph "Receiver State Variables"
        VR_R["VR(R): Receive state variable"]
        VR_MR["VR(MR): Max acceptable receive"]
        VR_X["VR(X): t-Reordering state variable"]
        VR_MS["VR(MS): Max status transmit state"]
        VR_H["VR(H): Highest received state"]
    end
```

Sources:
- [src/lte/model/lte-rlc-am.h:238-252]()

### RLC AM Buffers

RLC AM maintains several buffers for transmission, retransmission, and reception:

```mermaid
graph TD
    subgraph "Transmitting Side"
        TxBuffer["m_txonBuffer: Transmission Buffer"]
        TxedBuffer["m_txedBuffer: Transmitted PDUs"]
        RetxBuffer["m_retxBuffer: Retransmission Buffer"]
        RetxSegBuffer["m_retxSegBuffer: Segmented PDUs for Retx"]
    end
    
    subgraph "Receiving Side"
        RxBuffer["m_rxonBuffer: Reception Buffer"]
        SDUBuffer["m_sdusBuffer: Reassembly Buffer"]
    end
    
    TxBuffer --> TxedBuffer
    TxedBuffer -.-> RetxBuffer
    RetxBuffer -.-> RetxSegBuffer
```

Sources:
- [src/lte/model/lte-rlc-am.h:181-208]()

### RLC AM PDU Formats

```mermaid
classDiagram
    class DataPDU {
        DC: 1 bit (Data = 1)
        RF: 1 bit (Resegmentation Flag)
        P: 1 bit (Polling Bit)
        FI: 2 bits (Framing Info)
        E: 1 bit (Extension Bit)
        SN: 10 bits (Sequence Number)
        LSF: 1 bit (Last Segment Flag)
        SO: 15 bits (Segment Offset)
        Data/LI fields
    }
    
    class ControlPDU {
        DC: 1 bit (Control = 0)
        CPT: 3 bits (Control PDU Type)
        ACK_SN: 10 bits (Acknowledge SN)
        E1: 1 bit (Extension Bit 1)
        NACK_SN: 10 bits (Not Acknowledge SN)
        E2: 1 bit (Extension Bit 2)
        E3: 1 bit (Extension Bit 3)
    }
```

Sources:
- [src/lte/model/lte-rlc-am-header.cc:32-173]()

### Key Processing Flows

The main processing flows in RLC AM include:

1. **Transmission of PDCP PDUs:**
   - PDCP PDUs are received via `DoTransmitPdcpPdu`
   - Stored in transmission buffer
   - Report buffer status to MAC scheduler

2. **Transmission Opportunity:**
   - When MAC notifies of TX opportunity via `DoNotifyTxOpportunity`
   - Status PDUs are sent if requested
   - Retransmissions have priority over new transmissions
   - New PDUs are formed through segmentation/concatenation

3. **Reception Processing:**
   - Received via `DoReceivePdu`
   - For data PDUs: stored in reception buffer for reordering
   - For status PDUs: trigger retransmissions
   - Reassemble and deliver in-sequence PDUs to PDCP

Sources:
- [src/lte/model/lte-rlc-am.cc:243-311]()
- [src/lte/model/lte-rlc-am.cc:318-742]()

### Timers in RLC AM

RLC AM uses several timers to manage retransmissions and status reporting:

1. **Poll Retransmit Timer (t-PollRetransmit)**
   - Triggers when no ACK is received after polling
   - Causes a new STATUS PDU request

2. **Reordering Timer (t-Reordering)**
   - Started when out-of-sequence PDU is received
   - Triggers delivery of PDUs when expired

3. **Status Prohibit Timer (t-StatusProhibit)**
   - Prevents frequent status reports
   - Minimizes STATUS PDU overhead

Sources:
- [src/lte/model/lte-rlc-am.h:267-275]()
- [src/lte/model/lte-rlc-am.cc:130-140]()
- [src/lte/model/lte-rlc-am.cc:423-426]()

## RLC Unacknowledged Mode (UM) Low Latency

The RLC UM Low Latency implementation is optimized for low-latency applications where reliability is not the primary concern. It doesn't perform retransmissions but still handles segmentation, reassembly, and reordering.

### State Variables

RLC UM maintains fewer state variables, focused primarily on the receiving side:

```mermaid
graph LR
    subgraph "Transmitter State Variables"
        SN["m_sequenceNumber: Sequence Number"]
    end
    
    subgraph "Receiver State Variables"
        VR_UR["VR(UR): Reordering state variable"]
        VR_UX["VR(UX): Reordering timer state"]
        VR_UH["VR(UH): Highest received state"]
    end
```

Sources:
- [src/lte/model/lte-rlc-um-lowlat.h:103-107]()

### RLC UM Buffers

RLC UM maintains simpler buffer structures:

```mermaid
graph TD
    subgraph "Transmitting Side"
        TxBuffer["m_txBuffer: Transmission Buffer"]
    end
    
    subgraph "Receiving Side"
        RxBuffer["m_rxBuffer: Reception Buffer"]
        ReasBuffer["m_reasBuffer: Reassembling Buffer"]
        SDUsBuffer["m_sdusBuffer: List of SDUs in a packet"]
    end
```

Sources:
- [src/lte/model/lte-rlc-um-lowlat.h:94-98]()

### RLC UM PDU Format

```mermaid
classDiagram
    class UMPDU {
        FI: 2 bits (Framing Info)
        E: 1 bit (Extension Bit)
        SN: 10 bits (Sequence Number)
        LI: Variable (Length Indicators)
        Data: Variable
    }
```

### Key Processing Flows

The main processing flows in RLC UM include:

1. **Transmission of PDCP PDUs:**
   - Similar to AM but without retransmission buffers
   - Simplified buffer management

2. **Transmission Opportunity:**
   - Only new transmissions, no retransmissions
   - Segmentation and concatenation as needed

3. **Reception Processing:**
   - Reordering but no request for retransmissions
   - Out-of-sequence delivery possible
   - Uses timer-based mechanism for handling losses

Sources:
- [src/lte/model/lte-rlc-um-lowlat.cc:123-173]()
- [src/lte/model/lte-rlc-um-lowlat.cc:187-467]()
- [src/lte/model/lte-rlc-um-lowlat.cc:482-1146]()

### Optimizations for Low Latency

The UM implementation includes optimizations for low latency applications:

1. **Arrival Rate Tracking:**
   - Tracks packet arrival times and sizes
   - Estimates application data rate
   - Used for more efficient buffer status reporting

2. **Simplified Processing:**
   - Fewer timers and state variables
   - Streamlined reordering process

Sources:
- [src/lte/model/lte-rlc-um-lowlat.cc:145-157]()
- [src/lte/model/lte-rlc-um-lowlat.h:139-150]()

## Buffer Status Reporting

Both RLC AM and UM report buffer status to the MAC layer to facilitate scheduling decisions:

```mermaid
sequenceDiagram
    participant PDCP as PDCP Layer
    participant RLC as RLC Layer
    participant MAC as MAC Layer
    
    PDCP->>RLC: DoTransmitPdcpPdu(packet)
    Note over RLC: Store packet in buffer
    RLC->>MAC: ReportBufferStatus()
    Note over MAC: Schedule transmission
    MAC->>RLC: DoNotifyTxOpportunity()
    Note over RLC: Create RLC PDU
    RLC->>MAC: TransmitPdu()
```

Key elements reported in buffer status:
- Queue size (bytes in buffer)
- Head-of-line delay
- Individual packet sizes (for more intelligent scheduling)
- Arrival rate (in UM Low Latency)

Sources:
- [src/lte/model/lte-rlc-am.cc:298-301]()
- [src/lte/model/lte-rlc-um-lowlat.cc:168-172]()
- [src/lte/model/lte-rlc-um-lowlat.cc:1206-1250]()

## Multi-Connectivity Support

The RLC implementation includes support for dual connectivity and carrier aggregation:

```mermaid
graph TD
    subgraph "LTE"
        LTE_PDCP["LTE PDCP"]
        LTE_RLC["LTE RLC"]
    end
    
    subgraph "mmWave"
        MMW_RLC["mmWave RLC"]
    end
    
    X2["X2 Interface"]
    
    LTE_PDCP <---> LTE_RLC
    LTE_PDCP <---> X2
    X2 <---> MMW_RLC
    
    class MMW_RLC,LTE_RLC,LTE_PDCP,X2 node;
```

Key features:
- Secondary cell group (SCG) split bearer support
- X2 interface integration for data forwarding
- Dual connectivity handover procedures

Sources:
- [src/lte/model/lte-rlc-am.cc:304-311]()
- [src/lte/model/lte-rlc-um-lowlat.cc:176-180]()
- [src/lte/model/lte-rlc-um-lowlat.cc:1309-1320]()

## Implementation Classes

The key classes implementing the RLC layer functionality are:

| Class | Description | Source File |
|-------|-------------|-------------|
| `LteRlc` | Base class for RLC implementations | lte-rlc.h |
| `LteRlcAm` | RLC Acknowledged Mode implementation | lte-rlc-am.h |
| `LteRlcUmLowLat` | RLC Unacknowledged Mode implementation optimized for low latency | lte-rlc-um-lowlat.h |
| `LteRlcAmHeader` | Header format for RLC AM PDUs | lte-rlc-am-header.cc |
| `LteRlcHeader` | Header format for RLC UM PDUs | lte-rlc-header.h |
| `LteRlcSduStatusTag` | Tag for tracking SDU segmentation status | (referenced in code) |

Sources:
- [src/lte/model/lte-rlc-am.h:48-49]()
- [src/lte/model/lte-rlc-um-lowlat.h:45-46]()
- [src/lte/model/lte-rlc-am-header.cc:32-33]()

## Configuration Parameters

The RLC implementations offer several configuration parameters:

### RLC AM Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| PollRetransmitTimer | Value of t-PollRetransmit timer | 20 ms |
| ReorderingTimer | Value of t-Reordering timer | 10 ms |
| StatusProhibitTimer | Value of t-StatusProhibit timer | 10 ms |
| ReportBufferStatusTimer | Period for buffer status reporting | 20 ms |
| MaxTxBufferSize | Maximum size of transmission buffer | 1024 KB |
| EnableAQM | Enable active queue management | false |

### RLC UM Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| MaxTxBufferSize | Maximum size of transmission buffer | 10 KB |
| ReportBufferStatusTimer | Period for buffer status reporting | 20 ms |
| ReorderingTimeExpires | Time to wait for out-of-order PDUs | 100 ms |
| SendBsrWhenPacketTx | Send buffer status after packet transmission | false |

Sources:
- [src/lte/model/lte-rlc-am.h:149-197]()
- [src/lte/model/lte-rlc-um-lowlat.h:77-104]()

---

# Page: RLC AM

# RLC AM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lte/model/lte-rlc-am-header.cc](src/lte/model/lte-rlc-am-header.cc)
- [src/lte/model/lte-rlc-am.cc](src/lte/model/lte-rlc-am.cc)
- [src/lte/model/lte-rlc-am.h](src/lte/model/lte-rlc-am.h)
- [src/lte/model/lte-rlc-um-lowlat.cc](src/lte/model/lte-rlc-um-lowlat.cc)
- [src/lte/model/lte-rlc-um-lowlat.h](src/lte/model/lte-rlc-um-lowlat.h)

</details>



## Purpose and Scope

This document describes the Radio Link Control (RLC) Acknowledged Mode (AM) implementation in the ns3-mmwave module. RLC AM provides reliable data transfer between peer entities by implementing retransmission mechanisms, in-sequence delivery, error correction, and flow control. For information about RLC Unacknowledged Mode (UM), see [RLC UM](#5.2).

## RLC AM in Protocol Stack

RLC AM is a sublayer within the LTE/5G protocol stack positioned between the Packet Data Convergence Protocol (PDCP) layer and the Medium Access Control (MAC) layer. It handles the segmentation and reassembly of PDCP PDUs, ensures reliable data delivery, and manages flow control.

```mermaid
graph TD
    subgraph "Protocol Stack"
        PDCP["PDCP Layer"]
        RLC_AM["RLC AM Layer"]
        MAC["MAC Layer"]
        PHY["Physical Layer"]
        
        PDCP --> RLC_AM
        RLC_AM --> MAC
        MAC --> PHY
    end
```

Sources: [src/lte/model/lte-rlc-am.h:46-48](). [src/lte/model/lte-rlc-am.cc:241-243]()

## RLC AM Architecture

The RLC AM implementation follows the 3GPP TS 36.322 specification with classes for managing PDU transmission, reception, and error control.

```mermaid
classDiagram
    class LteRlc {
        <<Abstract>>
    }
    class LteRlcAm {
        -m_txonBuffer: vector~Packet~
        -m_retxBuffer: vector~RetxPdu~
        -m_txedBuffer: vector~RetxPdu~
        -m_rxonBuffer: map~uint16_t, PduBuffer~
        +DoTransmitPdcpPdu()
        +DoNotifyTxOpportunity()
        +DoReceivePdu()
        +DoReportBufferStatus()
    }
    class LteRlcAmHeader {
        +SetDataPdu()
        +SetControlPdu()
        +SetFramingInfo()
        +SetSequenceNumber()
        +Serialize()
        +Deserialize()
    }
    
    LteRlc <|-- LteRlcAm
    LteRlcAm --> LteRlcAmHeader: uses
```

Sources: [src/lte/model/lte-rlc-am.h:48-319](). [src/lte/model/lte-rlc-am-header.cc:32-45]()

## State Variables and Timers

RLC AM uses several state variables and timers to track protocol state and control retransmissions.

### State Variables

| Variable | Description | Implementation |
|----------|-------------|----------------|
| VT(A) | Acknowledgment state variable - SN of first PDU not acknowledged | m_vtA |
| VT(MS) | Maximum send state variable - SN beyond which PDUs can't be transmitted | m_vtMs |
| VT(S) | Send state variable - SN of next PDU to be transmitted | m_vtS |
| VR(R) | Receive state variable - SN of next PDU expected to be received | m_vrR |
| VR(MR) | Maximum receive state variable - SN beyond which PDUs are discarded | m_vrMr |
| VR(X) | t-Reordering state variable - tracks PDUs during reordering | m_vrX |
| VR(H) | Highest received state variable - highest received SN | m_vrH |
| VR(MS) | Maximum status transmit state variable | m_vrMs |

### Timers

| Timer | Description | Implementation |
|-------|-------------|----------------|
| t-PollRetransmit | Used to trigger a STATUS report when polling | m_pollRetransmitTimer |
| t-Reordering | Used to detect loss of PDUs at receiver | m_reorderingTimer |
| t-StatusProhibit | Minimum time between STATUS reports | m_statusProhibitTimer |
| t-RBS | Report Buffer Status timer | m_rbsTimer |

Sources: [src/lte/model/lte-rlc-am.h:240-275]()

## Buffers and Data Structures

RLC AM maintains several buffers to track transmitted and received PDUs.

```mermaid
graph LR
    subgraph "Transmission Side"
        TxonBuffer["m_txonBuffer
        Transmission Buffer"]
        RetxBuffer["m_retxBuffer
        Retransmission Buffer"]
        TxedBuffer["m_txedBuffer
        Transmitted Buffer"]
    end
    
    subgraph "Reception Side"
        RxonBuffer["m_rxonBuffer
        Reception Buffer"]
        SDUsBuffer["m_sdusBuffer
        Reassembly Buffer"]
    end
```

| Buffer | Purpose | Implementation |
|--------|---------|----------------|
| Transmission Buffer | Stores PDUs waiting to be transmitted | m_txonBuffer |
| Retransmission Buffer | Stores PDUs that might need retransmission | m_retxBuffer |
| Transmitted Buffer | Stores PDUs that have been transmitted but not yet acknowledged | m_txedBuffer |
| Reception Buffer | Stores received PDUs for reordering and reassembly | m_rxonBuffer |
| SDUs Buffer | Temporarily stores SDUs during reassembly | m_sdusBuffer |

Sources: [src/lte/model/lte-rlc-am.h:180-236]()

## PDU Formats

RLC AM uses two main types of PDUs: Data PDUs and Control PDUs.

### Data PDU Format

```mermaid
graph TD
    subgraph "Data PDU Header"
        D_C["D/C (1 bit)"]
        RF["RF (1 bit)"]
        P["P (1 bit)"]
        FI["FI (2 bits)"]
        E["E (1 bit)"]
        SN["SN (10 bits)"]
        LSF["LSF (1 bit)"]
        SO["SO (15 bits)"]
        LI["LI fields (variable)"]
    end
    
    subgraph "Data PDU Payload"
        Data["Data"]
    end
```

Where:
- D/C: Data/Control bit
- RF: Resegmentation Flag
- P: Polling bit
- FI: Framing Info
- E: Extension bit
- SN: Sequence Number
- LSF: Last Segment Flag
- SO: Segment Offset
- LI: Length Indicator

### Control PDU Format (STATUS PDU)

```mermaid
graph TD
    subgraph "Control PDU Header"
        D_C2["D/C (1 bit)"]
        CPT["CPT (3 bits)"]
        ACK_SN["ACK_SN (10 bits)"]
        E1["E1 (1 bit)"]
        NACK_SN["NACK_SN list (variable)"]
    end
```

Where:
- D/C: Data/Control bit
- CPT: Control PDU Type
- ACK_SN: Acknowledgment Sequence Number
- E1: Extension bit 1
- NACK_SN: Not Acknowledged Sequence Number list

Sources: [src/lte/model/lte-rlc-am-header.cc:61-73](), [src/lte/model/lte-rlc-am-header.cc:354-623]()

## Transmission Process

```mermaid
sequenceDiagram
    participant PDCP
    participant RLC_AM
    participant MAC
    
    PDCP->>RLC_AM: DoTransmitPdcpPdu(p)
    Note over RLC_AM: Add packet to transmission buffer
    RLC_AM->>RLC_AM: DoReportBufferStatus()
    MAC->>RLC_AM: DoNotifyTxOpportunity(params)
    
    alt STATUS PDU requested
        RLC_AM->>RLC_AM: Create STATUS PDU
    else Data in retransmission buffer
        RLC_AM->>RLC_AM: Retransmit from retransmission buffer
    else Data in transmission buffer
        RLC_AM->>RLC_AM: Segment and transmit from transmission buffer
    end
    
    RLC_AM->>MAC: TransmitPdu(params)
```

The transmission process involves:

1. PDCP layer passes PDUs to RLC AM via `DoTransmitPdcpPdu`
2. RLC AM stores the PDU in its transmission buffer
3. RLC AM reports its buffer status to the MAC layer
4. MAC layer grants transmission opportunities via `DoNotifyTxOpportunity`
5. During a transmission opportunity:
   - If a STATUS PDU is requested, it's created and transmitted
   - If there are PDUs in the retransmission buffer, they are transmitted first
   - Otherwise, PDUs from the transmission buffer are segmented if necessary and transmitted

Sources: [src/lte/model/lte-rlc-am.cc:242-302](), [src/lte/model/lte-rlc-am.cc:318-742]()

## Reception Process

```mermaid
sequenceDiagram
    participant MAC
    participant RLC_AM
    participant PDCP
    
    MAC->>RLC_AM: DoReceivePdu(params)
    
    alt Control PDU
        RLC_AM->>RLC_AM: Process STATUS PDU
        RLC_AM->>RLC_AM: Move ACKed PDUs from txedBuffer
        RLC_AM->>RLC_AM: Move NACKed PDUs to retxBuffer
    else Data PDU
        RLC_AM->>RLC_AM: Store in reception buffer
        RLC_AM->>RLC_AM: Check for in-sequence delivery
        RLC_AM->>RLC_AM: Reassemble SDUs when possible
        RLC_AM->>PDCP: Deliver reassembled SDUs
        RLC_AM->>RLC_AM: Request STATUS PDU if needed
    end
```

The reception process involves:

1. MAC layer passes received PDUs to RLC AM via `DoReceivePdu`
2. If the PDU is a Control PDU (STATUS PDU):
   - Process acknowledgments and move acknowledged PDUs from the transmitted buffer
   - Move negatively acknowledged PDUs to the retransmission buffer
3. If the PDU is a Data PDU:
   - Store in the reception buffer
   - Check if PDUs can be delivered in-sequence
   - Reassemble SDUs when possible
   - Deliver reassembled SDUs to the PDCP layer
   - Request a STATUS PDU if needed

Sources: [src/lte/model/lte-rlc-am.cc:3043-3294]()

## Segmentation and Reassembly

```mermaid
graph TD
    subgraph "Segmentation Process"
        PDCP_SDU["PDCP SDU"]
        RLC_Headers["Add RLC Headers"]
        Segments["Create Segments if needed"]
        MAC_Layer["Send to MAC Layer"]
        
        PDCP_SDU --> RLC_Headers
        RLC_Headers --> Segments
        Segments --> MAC_Layer
    end
    
    subgraph "Reassembly Process"
        Received_PDUs["Received PDUs"]
        ReorderBuffer["Store in Reordering Buffer"]
        InSequence["Check In-Sequence Delivery"]
        Reassemble["Reassemble SDUs"]
        Deliver["Deliver to PDCP"]
        
        Received_PDUs --> ReorderBuffer
        ReorderBuffer --> InSequence
        InSequence --> Reassemble
        Reassemble --> Deliver
    end
```

### Segmentation
RLC AM performs segmentation when a PDCP PDU is larger than the available transmission opportunity:

1. The original PDU is split into segments
2. Each segment gets appropriate RLC AM headers with sequence number, segment offset, and framing information
3. Remaining segments are stored in the transmission buffer for later transmission

### Reassembly
The reassembly process:

1. Received PDUs are stored in the reception buffer
2. The receiver keeps track of sequence numbers and segment information
3. When PDUs can be delivered in-sequence, they are reassembled into complete SDUs
4. Reassembled SDUs are delivered to the PDCP layer

Sources: [src/lte/model/lte-rlc-am.cc:749-925](), [src/lte/model/lte-rlc-am.cc:3043-3294]()

## Error Control and STATUS PDUs

RLC AM uses STATUS PDUs to implement its Automatic Repeat reQuest (ARQ) mechanism:

1. The receiver sends STATUS PDUs to acknowledge correctly received PDUs and request retransmissions
2. The transmitter polls the receiver for status reports by setting the Polling bit in Data PDUs
3. When a STATUS PDU is received, the transmitter:
   - Updates its acknowledgment state (VT(A))
   - Moves negatively acknowledged PDUs to the retransmission buffer
   - Clears positively acknowledged PDUs from the transmitted buffer

### Poll Triggering
Polls are triggered by various conditions:
- Last PDU in transmission buffer
- Last PDU in retransmission buffer
- Poll retransmit timer expiry
- Window-based triggers (when sequence number exceeds certain thresholds)

### STATUS PDU Generation
STATUS PDUs include:
- ACK_SN: Highest sequence number acknowledged
- NACK_SN list: Sequence numbers of missing PDUs

Sources: [src/lte/model/lte-rlc-am.cc:334-426](), [src/lte/model/lte-rlc-am.cc:3043-3294]()

## Configuration Parameters

RLC AM has several configurable parameters that control its behavior:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| MaxRetxThreshold | Maximum number of retransmissions | 5 |
| PollRetransmitTimer | Timer for poll retransmission | 20ms |
| ReorderingTimer | Timer for PDU reordering | 10ms |
| StatusProhibitTimer | Minimum time between STATUS reports | 10ms |
| ReportBufferStatusTimer | Timer for buffer status reports | 20ms |
| WindowSize | Transmit/receive window size | 512 |
| MaxTxBufferSize | Maximum transmission buffer size | 1024*1024 bytes |

These parameters can be configured through the NS-3 attribute system.

Sources: [src/lte/model/lte-rlc-am.cc:154-196](), [src/lte/model/lte-rlc-am.h:280-285]()

## Integration with ns3-mmwave

The RLC AM module is used in the ns3-mmwave codebase for reliable data transfer in mmWave communications. It has been extended with features for:

1. Dual Connectivity support between LTE and mmWave networks
2. Carrier Aggregation functionality
3. Buffer size tracing and monitoring
4. Active Queue Management (CoDel) support

```mermaid
graph TB
    subgraph "mmWave Protocol Stack"
        App["Applications"]
        IP["IP Stack"]
        PDCP["PDCP Layer"]
        RLC_AM["RLC AM"]
        RLC_UM["RLC UM"]
        ENB_MAC["MmWaveEnbMac"]
        UE_MAC["MmWaveUeMac"] 
        PHY["MmWave PHY Layer"]
        
        App --> IP
        IP --> PDCP
        PDCP --> RLC_AM
        PDCP --> RLC_UM
        RLC_AM --> ENB_MAC
        RLC_AM --> UE_MAC
        RLC_UM --> ENB_MAC
        RLC_UM --> UE_MAC
        ENB_MAC --> PHY
        UE_MAC --> PHY
    end
```

Sources: [src/lte/model/lte-rlc-am.cc:22-26](), [src/lte/model/lte-rlc-am.h:21-24]()

## Testing and Debugging

The RLC AM implementation includes several tracing and debugging features:

1. Buffer size tracing: Tracks the size of transmission/reception buffers over time
2. NS_LOG macros: Extensive logging for debugging
3. Trace sources: For monitoring PDU transmissions, receptions, and drops

These features can be useful for debugging protocol behavior and performance analysis.

Sources: [src/lte/model/lte-rlc-am.cc:111-139]()

---

# Page: RLC UM

# RLC UM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lte/model/lte-rlc-am-header.cc](src/lte/model/lte-rlc-am-header.cc)
- [src/lte/model/lte-rlc-am.cc](src/lte/model/lte-rlc-am.cc)
- [src/lte/model/lte-rlc-am.h](src/lte/model/lte-rlc-am.h)
- [src/lte/model/lte-rlc-um-lowlat.cc](src/lte/model/lte-rlc-um-lowlat.cc)
- [src/lte/model/lte-rlc-um-lowlat.h](src/lte/model/lte-rlc-um-lowlat.h)
- [src/lte/model/lte-rlc-um.cc](src/lte/model/lte-rlc-um.cc)
- [src/lte/model/lte-rlc-um.h](src/lte/model/lte-rlc-um.h)

</details>



This page describes the Radio Link Control (RLC) Unacknowledged Mode (UM) implementation in the ns3-mmwave module. RLC UM provides segmentation and reassembly, in-sequence delivery, and duplicate detection without the retransmission capabilities found in [RLC AM](#5.1). It is designed for use cases where some packet loss is acceptable but latency should be minimized.

## Overview

RLC UM sits between the Packet Data Convergence Protocol (PDCP) layer and the Medium Access Control (MAC) layer in the LTE/5G protocol stack. It handles segmentation and reassembly of PDCP PDUs to fit the transport blocks allocated by the MAC scheduler, adding sequence numbers to enable in-sequence delivery at the receiving side.

The ns3-mmwave module implements two versions of RLC UM:

1. **Standard RLC UM** (`LteRlcUm`): Implementation following 3GPP specifications
2. **Low Latency RLC UM** (`LteRlcUmLowLat`): A variant optimized for reduced latency in mmWave communications

```mermaid
graph TB
    subgraph "Protocol Stack"
        PDCP["PDCP Layer"]
        RLC_UM["RLC UM\n(LteRlcUm/LteRlcUmLowLat)"]
        RLC_AM["RLC AM\n(LteRlcAm)"]
        MAC["MAC Layer"]
        PHY["PHY Layer"]
    end
    
    PDCP --> RLC_UM
    PDCP --> RLC_AM
    RLC_UM --> MAC
    RLC_AM --> MAC
    MAC --> PHY
```

Sources: [src/lte/model/lte-rlc-um.h:37-42](), [src/lte/model/lte-rlc-um-lowlat.h:37-46]()

## Class Architecture

Both RLC UM implementations inherit from the `LteRlc` base class and implement its interface. They share similar architecture but with differences in specific behaviors related to latency optimization.

```mermaid
classDiagram
    LteRlc <|-- LteRlcUm
    LteRlc <|-- LteRlcUmLowLat
    
    class LteRlc {
        +DoTransmitPdcpPdu(Ptr<Packet>)
        +DoNotifyTxOpportunity(TxOpportunityParameters)
        +DoNotifyHarqDeliveryFailure()
        +DoReceivePdu(ReceivePduParameters)
    }
    
    class LteRlcUm {
        -m_txBuffer : vector<Packet>
        -m_rxBuffer : map<uint16_t, Packet>
        -m_sequenceNumber : SequenceNumber10
        -m_windowSize : uint16_t
        -m_vrUr : SequenceNumber10
        -m_vrUx : SequenceNumber10
        -m_vrUh : SequenceNumber10
        +DoTransmitPdcpPdu(Ptr<Packet>)
        +DoNotifyTxOpportunity(TxOpportunityParameters)
        +DoReceivePdu(ReceivePduParameters)
        -ReassembleAndDeliver(Ptr<Packet>)
    }
    
    class LteRlcUmLowLat {
        -m_txBuffer : vector<Packet>
        -m_rxBuffer : map<uint16_t, Packet>
        -m_sequenceNumber : SequenceNumber10
        -m_windowSize : uint16_t
        -m_vrUr : SequenceNumber10
        -m_vrUx : SequenceNumber10
        -m_vrUh : SequenceNumber10
        -m_arrivalRate : double
        -m_recentArrivalTimes : deque<uint32_t>
        +DoTransmitPdcpPdu(Ptr<Packet>)
        +DoNotifyTxOpportunity(TxOpportunityParameters)
        +DoReceivePdu(ReceivePduParameters)
        -ReassembleAndDeliver(Ptr<Packet>)
    }
```

Sources: [src/lte/model/lte-rlc-um.h:41-167](), [src/lte/model/lte-rlc-um-lowlat.h:45-151]()

## Key Components

### State Variables

RLC UM maintains several state variables as defined in 3GPP TS 36.322:

| Variable | Purpose | Code Variable |
|----------|---------|---------------|
| VT(US) | Sequence number to use for the next PDU | `m_sequenceNumber` |
| VR(UR) | Earliest unacknowledged sequence number | `m_vrUr` |
| VR(UX) | Reordering state variable | `m_vrUx` |
| VR(UH) | Highest received sequence number | `m_vrUh` |

Sources: [src/lte/model/lte-rlc-um.h:127-134](), [src/lte/model/lte-rlc-um-lowlat.h:102-108]()

### Buffers

Both implementations use several buffers to manage PDUs:

| Buffer | Purpose | Code Variable |
|--------|---------|---------------|
| Transmission Buffer | Stores PDCP PDUs waiting for transmission | `m_txBuffer` |
| Reception Buffer | Stores received RLC PDUs for reordering | `m_rxBuffer` |
| SDUs Buffer | Temporary storage for reassembling SDUs | `m_sdusBuffer` |

Sources: [src/lte/model/lte-rlc-um.h:119-125](), [src/lte/model/lte-rlc-um-lowlat.h:93-98]()

### Timers

RLC UM uses two key timers:

| Timer | Purpose | Code Variable |
|-------|---------|---------------|
| Reordering Timer | Triggers delivery of PDUs when reordering fails | `m_reorderingTimer` |
| RBS Timer | Controls frequency of buffer status reports | `m_rbsTimer` |

Sources: [src/lte/model/lte-rlc-um.h:144-145](), [src/lte/model/lte-rlc-um-lowlat.h:117-118]()

## Transmit Operation

The transmit operation in RLC UM follows this process:

1. **PDU Reception**: PDCP PDUs are received via `DoTransmitPdcpPdu()` and stored in the transmission buffer
2. **Transmission Opportunity**: When MAC layer provides a transmission opportunity, the `DoNotifyTxOpportunity()` method is called
3. **PDU Creation**: RLC creates PDUs, performing segmentation if needed
4. **Header Addition**: Sequence numbers and framing information are added
5. **Transmission**: The completed PDU is passed to the MAC layer

```mermaid
flowchart TD
    Start([Tx Opportunity]) --> CheckSize{TX Opportunity\nSize > 2 bytes?}
    CheckSize -- No --> End([Return])
    CheckSize -- Yes --> BufferCheck{TX Buffer\nEmpty?}
    BufferCheck -- Yes --> End
    BufferCheck -- No --> CreatePDU[Create RLC PDU]
    CreatePDU --> RemoveFromBuffer[Remove Data from TX Buffer]
    RemoveFromBuffer --> CheckFit{Data Fits in\nOpportunity?}
    CheckFit -- Yes --> AddHeader[Add RLC Header with SN]
    CheckFit -- No --> Segment[Segment Data]
    Segment --> GiveBackRemaining[Return Remaining to Buffer]
    GiveBackRemaining --> AddHeader
    AddHeader --> SetFramingInfo[Set Framing Information]
    SetFramingInfo --> TransmitToMAC[Transmit to MAC Layer]
    TransmitToMAC --> End
```

Sources: [src/lte/model/lte-rlc-um.cc:156-431](), [src/lte/model/lte-rlc-um-lowlat.cc:186-466]()

## Receive Operation

The receive operation handles incoming PDUs from the MAC layer:

1. **PDU Reception**: PDUs are received via `DoReceivePdu()`
2. **Sequence Number Checking**: The sequence number is checked against the reordering window
3. **Reordering Window Management**: The reordering window is updated as needed
4. **Reassembly**: PDUs are reassembled into complete SDUs
5. **In-sequence Delivery**: Reassembled SDUs are delivered in-sequence to the PDCP layer

```mermaid
flowchart TD
    Start([Receive PDU]) --> ExtractHeader[Extract RLC Header]
    ExtractHeader --> GetSN[Get Sequence Number]
    GetSN --> WindowCheck{SN Inside\nReordering Window?}
    WindowCheck -- "Already Received\nor Too Old" --> Discard[Discard PDU]
    WindowCheck -- "New PDU" --> StoreInBuffer[Store in RX Buffer]
    WindowCheck -- "Outside Window" --> UpdateWindow[Update VR(UH)]
    UpdateWindow --> ReassembleOutside[Reassemble PDUs Outside Window]
    
    StoreInBuffer --> VrUrCheck{Contains VR(UR)?}
    VrUrCheck -- Yes --> UpdateVrUr[Update VR(UR)]
    UpdateVrUr --> ReassembleInterval[Reassemble SN Interval]
    
    ReassembleOutside --> TimerCheck{Reordering Timer\nRunning?}
    ReassembleInterval --> TimerCheck
    VrUrCheck -- No --> TimerCheck
    
    TimerCheck -- "No, VR(UH) > VR(UR)" --> StartTimer[Start Reordering Timer]
    TimerCheck -- "Yes, VR(UX) ≤ VR(UR) or\nVR(UX) Outside Window\nand VR(UX) ≠ VR(UH)" --> StopTimer[Stop Reordering Timer]
    TimerCheck -- Other --> End([End])
    
    StartTimer --> End
    StopTimer --> End
```

Sources: [src/lte/model/lte-rlc-um.cc:446-613](), [src/lte/model/lte-rlc-um-lowlat.cc:482-647]()

### Reordering Process

The reordering process ensures in-sequence delivery to the upper layer:

1. When a PDU with SN outside the reordering window is received, the window is updated
2. PDUs outside the window are reassembled and delivered
3. A reordering timer is started if there are missing PDUs
4. When the timer expires, PDUs are delivered even if some are missing

Sources: [src/lte/model/lte-rlc-um.cc:527-613](), [src/lte/model/lte-rlc-um-lowlat.cc:562-647]()

## Segmentation and Reassembly

### Segmentation

When a PDCP PDU is larger than the available transmission opportunity:

1. The PDU is split into segments that fit within the opportunity
2. Each segment is assigned appropriate framing information:
   - First segment: `FIRST_BYTE` flag set
   - Middle segments: No special flags
   - Last segment: `LAST_BYTE` flag set
3. Each segment is given a status tag to track its position

Sources: [src/lte/model/lte-rlc-um.cc:197-320](), [src/lte/model/lte-rlc-um-lowlat.cc:232-351]()

### Reassembly

PDU reassembly handles various scenarios based on framing information:

```mermaid
flowchart TD
    Start([ReassembleAndDeliver]) --> RemoveHeader[Remove RLC Header]
    RemoveHeader --> CheckFraming[Check Framing Information]
    CheckFraming --> BuildSDUs[Build List of SDUs]
    BuildSDUs --> CheckState{Current\nReassembling State?}
    
    CheckState -- "WAITING_S0_FULL" --> CheckFramingS0{Framing\nInfo?}
    CheckState -- "WAITING_SI_SF" --> CheckFramingSI{Framing\nInfo?}
    
    CheckFramingS0 -- "FIRST+LAST" --> SetStateS0[State=WAITING_S0_FULL]
    CheckFramingS0 -- "FIRST+NO_LAST" --> SetStateSI[State=WAITING_SI_SF]
    CheckFramingS0 -- "NO_FIRST+LAST" --> HandleNoFirstLast[Process & Set State=WAITING_S0_FULL]
    CheckFramingS0 -- "NO_FIRST+NO_LAST" --> HandleNoFirstNoLast[Process & Update State]
    
    CheckFramingSI -- "NO_FIRST+LAST" --> Reassemble[Reassemble & Deliver]
    CheckFramingSI -- "NO_FIRST+NO_LAST" --> UpdateBuffer[Update Keep Buffer]
    CheckFramingSI -- "Invalid" --> Error[Handle Error]
    
    SetStateS0 --> DeliverComplete[Deliver Complete SDUs]
    SetStateSI --> DeliverKeepS0[Keep S0, Deliver Rest]
    HandleNoFirstLast --> DeliverRest[Deliver Remaining SDUs]
    HandleNoFirstNoLast --> CheckMoreSDUs{More SDUs?}
    Reassemble --> SetStateS0Full[State=WAITING_S0_FULL]
    UpdateBuffer --> SetStateS0Full
    
    CheckMoreSDUs -- Yes --> DeliverKeepLast[Deliver SDUs, Keep Last]
    CheckMoreSDUs -- No --> NoAction[No Action]
    
    DeliverComplete --> End([End])
    DeliverKeepS0 --> End
    DeliverRest --> End
    DeliverKeepLast --> End
    NoAction --> End
    SetStateS0Full --> End
    Error --> End
```

Sources: [src/lte/model/lte-rlc-um.cc:638-1109](), [src/lte/model/lte-rlc-um-lowlat.cc:673-1104]()

## Low Latency RLC UM

The Low Latency implementation (`LteRlcUmLowLat`) includes several optimizations:

1. **Traffic Rate Monitoring**: Tracks packet arrival rates to better optimize scheduling
   ```cpp
   m_recentArrivalTimes.push_back((uint32_t)timeTag.GetSenderTimestamp().GetMicroSeconds());
   m_recentPacketSizes.push_back(p->GetSize());
   m_currTotalPacketSize += p->GetSize();
   double timeDiff = (m_recentArrivalTimes.back() - m_recentArrivalTimes.front()) * 1e-6;
   m_arrivalRate = m_currTotalPacketSize / timeDiff;
   ```

2. **Immediate BSR**: Option to send buffer status reports immediately after packet transmission
   ```cpp
   if (m_sendBsrWhenPacketTx)
   {
       DoReportBufferStatus();
   }
   ```

3. **Configurable Timers**: More aggressive timer settings optimized for low latency

Sources: [src/lte/model/lte-rlc-um-lowlat.cc:145-158](), [src/lte/model/lte-rlc-um-lowlat.cc:463-466](), [src/lte/model/lte-rlc-um-lowlat.h:91-146]()

## Configuration Parameters

Both RLC UM implementations can be configured through several parameters:

| Parameter | Description | Default Value | Class |
|-----------|-------------|---------------|-------|
| `MaxTxBufferSize` | Maximum size of the transmission buffer (bytes) | 10 * 1024 | Both |
| `ReportBufferStatusTimer` | Time between buffer status reports | 10ms (UM), 20ms (UM-LowLat) | Both |
| `ReorderingTimer` | Time to wait for out-of-order PDUs | 10ms | `LteRlcUm` |
| `ReorderingTimeExpires` | Time to wait for out-of-order PDUs | 100ms | `LteRlcUmLowLat` |
| `SendBsrWhenPacketTx` | Send BSR after packet transmission | false | `LteRlcUmLowLat` |

Sources: [src/lte/model/lte-rlc-um.cc:61-86](), [src/lte/model/lte-rlc-um-lowlat.cc:74-104]()

## Differences from RLC AM

Unlike [RLC AM](#5.1), RLC UM:

1. Does not provide retransmissions for lost PDUs
2. Has simpler state management (no retransmission buffers or status PDUs)
3. Uses only unidirectional channels (no status reporting or ACKs)
4. Requires less overhead, resulting in lower latency
5. Maintains simpler buffer structures

## Usage in mmWave Module

RLC UM is particularly well-suited for mmWave communications because:

1. The high bandwidth of mmWave can compensate for occasional packet loss
2. Lower latency is critical for many mmWave applications
3. Channel conditions can change rapidly, making retransmissions less effective

The Low Latency variant is recommended for latency-sensitive applications in mmWave scenarios.

Sources: [src/lte/model/lte-rlc-um-lowlat.h:1-29](), [src/lte/model/lte-rlc-um-lowlat.cc:1-29]()

---

# Page: RRC Layer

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

# Page: eNB RRC

# eNB RRC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lte/model/lte-enb-rrc.cc](src/lte/model/lte-enb-rrc.cc)
- [src/lte/model/lte-enb-rrc.h](src/lte/model/lte-enb-rrc.h)
- [src/lte/model/lte-ue-rrc.cc](src/lte/model/lte-ue-rrc.cc)
- [src/lte/model/lte-ue-rrc.h](src/lte/model/lte-ue-rrc.h)

</details>



## Overview

The Evolved NodeB (eNB) Radio Resource Control (RRC) module is responsible for managing the radio resources and control signaling between the base station and User Equipment (UE) in the LTE/mmWave cellular network simulation. It handles connection establishment, maintenance, reconfiguration, and release procedures. This document describes the eNB RRC architecture, components, state management, and key procedures in the ns3-mmWave module.

For information about UE RRC implementation, see [UE RRC](#6.2).

Sources: [src/lte/model/lte-enb-rrc.h:711-1452]()

## Architecture

The eNB RRC module is primarily implemented by two main classes:
- `LteEnbRrc`: The main RRC entity at the eNB 
- `UeManager`: Manages individual UE connections and their state

### Class Structure

```mermaid
classDiagram
    class LteEnbRrc {
        -std::map~uint16_t, Ptr~UeManager~~ m_ueMap
        -EpcX2SapProvider* m_x2SapProvider
        -EpcEnbS1SapProvider* m_s1SapProvider
        -LteEnbCphySapProvider* m_cphySapProvider
        -LteEnbCmacSapProvider* m_cmacSapProvider
        +SetLteEnbCmacSapProvider()
        +SetLteEnbCphySapProvider()
        +DoRecvMeasurementReport()
        +DoSetupUe()
        +DoRemoveUe()
        +DoRecvRrcConnectionRequest()
        +DoRecvRrcConnectionSetupCompleted()
        +DoRecvRrcConnectionReconfigurationCompleted()
        +DoRecvHandoverRequest()
        +DoRecvHandoverRequestAck()
        +DoRecvStatusTransfer()
    }
    
    class UeManager {
        -State m_state
        -uint16_t m_rnti
        -uint64_t m_imsi
        -Ptr~LteSignalingRadioBearerInfo~ m_srb0
        -Ptr~LteSignalingRadioBearerInfo~ m_srb1
        -std::map~uint8_t, Ptr~LteDataRadioBearerInfo~~ m_drbMap
        -Ptr~LteEnbRrc~ m_rrc
        +RecvMeasurementReport()
        +RecvRrcConnectionRequest()
        +RecvRrcConnectionSetupCompleted()
        +RecvRrcConnectionReconfigurationCompleted()
        +SetupDataRadioBearer()
        +RecvHandoverRequestAck()
        +SendHandoverCommand()
        +ScheduleRrcConnectionReconfiguration()
    }
    
    LteEnbRrc "1" *-- "0..*" UeManager : manages

```

Sources: [src/lte/model/lte-enb-rrc.h:711-749](), [src/lte/model/lte-enb-rrc.h:85-189]()

## Service Access Points (SAPs)

The eNB RRC interfaces with other layers through Service Access Points (SAPs). These SAPs follow a provider-user pattern, where one entity provides a service and another entity uses it.

```mermaid
graph TB
    subgraph "Upper Layers"
        S1["EpcEnbS1Sap"]
        X2["EpcX2Sap"]
    end
    
    subgraph "eNB RRC"
        RRC["LteEnbRrc"]
        UEM["UeManager"]
        RRC --- UEM
    end
    
    subgraph "Lower Layers"
        CMAC["LteEnbCmacSap"]
        CPHY["LteEnbCphySap"]
        MAC["LteMacSap"]
    end
    
    S1 <--> RRC
    X2 <--> RRC
    RRC <--> CMAC
    RRC <--> CPHY
    RRC --> MAC
    
    UEM --> CMAC
    UEM --> CPHY
```

Key SAPs include:
- **RRC SAP**: Interface between RRC and upper layers
- **S1 SAP**: Interface between RRC and EPC S1 interface
- **X2 SAP**: Interface between RRC and X2 interface (for inter-eNB communication)
- **CMAC SAP**: Interface between RRC and MAC layer's control functions
- **CPHY SAP**: Interface between RRC and PHY layer's control functions

Sources: [src/lte/model/lte-enb-rrc.h:779-896]()

## UE State Management

The `UeManager` class tracks the state of each UE connected to the eNB. The state transitions are managed by the eNB RRC.

### UE States in eNB context

```mermaid
stateDiagram-v2
    [*] --> INITIAL_RANDOM_ACCESS: UE initiates random access
    INITIAL_RANDOM_ACCESS --> CONNECTION_SETUP: RRC Connection Request received
    CONNECTION_SETUP --> CONNECTION_REJECTED: Reject connection
    CONNECTION_SETUP --> CONNECTED_NORMALLY: RRC Connection Setup Complete
    CONNECTED_NORMALLY --> CONNECTION_RECONFIGURATION: Schedule reconfiguration
    CONNECTION_RECONFIGURATION --> CONNECTED_NORMALLY: Reconfiguration complete
    CONNECTED_NORMALLY --> HANDOVER_PREPARATION: Prepare handover
    HANDOVER_PREPARATION --> HANDOVER_LEAVING: Send handover command
    HANDOVER_PREPARATION --> CONNECTED_NORMALLY: Handover preparation failure
    CONNECTED_NORMALLY --> PREPARE_MC_CONNECTION_RECONFIGURATION: Multi-connectivity setup
    PREPARE_MC_CONNECTION_RECONFIGURATION --> MC_CONNECTION_RECONFIGURATION: Send MC reconfiguration
    MC_CONNECTION_RECONFIGURATION --> CONNECTED_NORMALLY: MC reconfiguration complete
    CONNECTED_NORMALLY --> CONNECTION_REESTABLISHMENT: Connection reestablishment request
    HANDOVER_LEAVING --> [*]: UE leaves
    CONNECTION_REJECTED --> [*]: Connection rejected
```

Sources: [src/lte/model/lte-enb-rrc.h:95-110](), [src/lte/model/lte-enb-rrc.cc:119-141]()

## UE Connection Management

The `UeManager` class handles various aspects of UE connections:

### Connection Establishment Procedure

1. **Initial Random Access**: UE performs random access procedure
2. **Connection Setup**: eNB sends connection setup message
3. **Connected Normally**: UE completes connection setup

```mermaid
sequenceDiagram
    participant UE as User Equipment
    participant ENB as eNB RRC
    
    UE->>ENB: Random Access Preamble
    ENB->>UE: Random Access Response
    UE->>ENB: RRC Connection Request
    Note over ENB: Create UeManager
    Note over ENB: State: INITIAL_RANDOM_ACCESS
    ENB->>UE: RRC Connection Setup
    Note over ENB: State: CONNECTION_SETUP
    UE->>ENB: RRC Connection Setup Complete
    Note over ENB: State: CONNECTED_NORMALLY
```

Sources: [src/lte/model/lte-enb-rrc.cc:146-335]()

## Radio Bearers Management

The eNB RRC sets up and manages radio bearers for both signaling (SRBs) and data (DRBs).

### Signaling Radio Bearers

- **SRB0**: Used for RRC connection establishment (CCCH messages)
- **SRB1**: Used for RRC messages using dedicated control channels

### Data Radio Bearers

The eNB RRC handles the setup, modification, and release of data radio bearers, which are used to transfer user data.

```mermaid
graph TB
    subgraph "UeManager"
        SRB0["SRB0 (RLC TM)"]
        SRB1["SRB1 (RLC AM)"]
        DRB1["DRB1"]
        DRB2["DRB2"]
    end
    
    subgraph "EPS Bearer"
        EPS1["EPS Bearer 1"]
        EPS2["EPS Bearer 2"]
    end
    
    EPS1 --> DRB1
    EPS2 --> DRB2
```

Sources: [src/lte/model/lte-enb-rrc.cc:175-256](), [src/lte/model/lte-enb-rrc.cc:439-573]()

## Connection Reconfiguration

The eNB RRC can reconfigure an existing connection to update radio resource allocation, modify or add radio bearers, or prepare for handover.

### Reconfiguration Procedure
1. eNB creates a reconfiguration message with updated parameters
2. UE applies the new configuration
3. UE acknowledges the reconfiguration

```mermaid
sequenceDiagram
    participant UE as User Equipment
    participant ENB as eNB RRC
    
    ENB->>UE: RRC Connection Reconfiguration
    Note over ENB: State: CONNECTION_RECONFIGURATION
    UE->>ENB: RRC Connection Reconfiguration Complete
    Note over ENB: State: CONNECTED_NORMALLY
```

Sources: [src/lte/model/lte-enb-rrc.cc:660-705]()

## Handover Support

The eNB RRC supports X2-based handover between cells.

### Handover Preparation and Execution
1. Source eNB decides to perform handover based on measurement reports
2. Source eNB sends handover request to target eNB via X2
3. Target eNB allocates resources and sends handover request acknowledgment
4. Source eNB sends handover command to UE
5. UE synchronizes with target eNB
6. Target eNB completes the handover procedure

```mermaid
sequenceDiagram
    participant UE as User Equipment
    participant Source as Source eNB
    participant Target as Target eNB
    
    UE->>Source: Measurement Report
    Note over Source: Decision to Handover
    Source->>Target: X2 Handover Request
    Target->>Source: X2 Handover Request ACK
    Source->>UE: RRC Connection Reconfiguration (with Mobility Control Info)
    Note over Source: State: HANDOVER_LEAVING
    UE->>Target: Random Access Preamble
    Target->>UE: Random Access Response
    UE->>Target: RRC Connection Reconfiguration Complete
    Target->>Source: X2 UE Context Release
    Note over Target: State: CONNECTED_NORMALLY
```

Sources: [src/lte/model/lte-enb-rrc.cc:708-894](), [src/lte/model/lte-enb-rrc.cc:1378-1402]()

## Multi-Connectivity Support

The ns3-mmWave module extends the LTE RRC to support multi-connectivity between LTE and mmWave cells.

### Multi-Connectivity Configuration
1. LTE eNB is the primary cell (anchor)
2. mmWave eNB is the secondary cell
3. Data flow can be split between LTE and mmWave carriers

```mermaid
graph TB
    UE["UE (Multi-Connectivity)"]
    
    subgraph "LTE Network"
        LteENB["LTE eNB (Primary Cell)"]
        LteRRC["LTE eNB RRC"]
    end
    
    subgraph "MmWave Network"
        MmWaveENB["mmWave eNB (Secondary Cell)"]
        MmWaveRRC["mmWave eNB RRC"]
    end
    
    EPC["EPC"]
    
    UE <--> LteENB
    UE <--> MmWaveENB
    LteENB <--> EPC
    MmWaveENB <--> EPC
    LteENB <---> MmWaveENB
    
    LteRRC --- LteENB
    MmWaveRRC --- MmWaveENB
```

Sources: [src/lte/model/lte-enb-rrc.cc:684-698](), [src/lte/model/lte-enb-rrc.h:434-449]()

## eNB RRC Configuration

The eNB RRC can be configured with various parameters:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| Cell ID | Identifier of the cell | - |
| Downlink Bandwidth | Number of resource blocks in DL | - |
| Uplink Bandwidth | Number of resource blocks in UL | - |
| DL EARFCN | Downlink frequency | - |
| UL EARFCN | Uplink frequency | - |
| Default Transmission Mode | MIMO configuration | - |
| EPS Bearer Mapping | Mapping of EPS bearers to RLC modes | - |

Sources: [src/lte/model/lte-enb-rrc.h:1021-1046](), [src/lte/model/lte-enb-rrc.h:1188-1196]()

## mmWave Specific Extensions

The eNB RRC is extended to support mmWave functionality:

1. **Carrier Aggregation**: Support for multiple mmWave component carriers
2. **Dual Connectivity**: Support for simultaneous LTE and mmWave connections
3. **Inter-RAT Handover**: Support for handover between LTE and mmWave RATs
4. **Secondary Cell Management**: Configuration and management of secondary mmWave cells

```mermaid
graph TB
    subgraph "LteEnbRrc Extensions"
        CA["Carrier Aggregation Support"]
        DC["Dual Connectivity Support"]
        IRHO["Inter-RAT Handover"]
        SC["Secondary Cell Management"]
    end
    
    LteEnbRrc["LteEnbRrc"] --- CA
    LteEnbRrc --- DC
    LteEnbRrc --- IRHO
    LteEnbRrc --- SC
    
    subgraph "mmWave Components"
        MmWaveCC["mmWave Component Carriers"]
        MmWaveCell["mmWave Cells"]
        X2["X2 Interface Extensions"]
    end
    
    CA --> MmWaveCC
    DC --> X2
    IRHO --> X2
    SC --> MmWaveCell
```

Sources: [src/lte/model/lte-enb-rrc.h:758-763](), [src/lte/model/lte-enb-rrc.h:1046-1079]()

## Implementation Details

### Important Methods

| Method | Description |
|--------|-------------|
| `SetupDataRadioBearer` | Sets up a new data radio bearer for a UE |
| `PrepareHandover` | Initiates handover procedure for a UE |
| `ScheduleRrcConnectionReconfiguration` | Schedules a connection reconfiguration for a UE |
| `RecvMeasurementReport` | Processes measurement reports from UEs |
| `DoRecvHandoverRequest` | Processes handover requests from other eNBs |
| `ConfigureCell` | Configures cell parameters |
| `ConfigureMmWaveCarriers` | Configures mmWave component carriers |

Sources: [src/lte/model/lte-enb-rrc.cc:439-572](), [src/lte/model/lte-enb-rrc.cc:708-780](), [src/lte/model/lte-enb-rrc.cc:660-705](), [src/lte/model/lte-enb-rrc.cc:1349-1349](), [src/lte/model/lte-enb-rrc.cc:1378-1390](), [src/lte/model/lte-enb-rrc.h:1021-1046](), [src/lte/model/lte-enb-rrc.h:1058-1058]()

## Trace Sources

The eNB RRC provides trace sources for monitoring key events:

| Trace Source | Description |
|--------------|-------------|
| `ConnectionEstablished` | Fired when a UE successfully establishes connection |
| `ConnectionReconfiguration` | Fired when a connection is reconfigured |
| `HandoverStart` | Fired when a handover procedure starts |
| `HandoverEndOk` | Fired when a handover procedure completes successfully |
| `HandoverEndError` | Fired when a handover procedure fails |
| `NewUeContext` | Fired when a new UE context is created |
| `RecvMeasurementReport` | Fired when a measurement report is received |

Sources: [src/lte/model/lte-enb-rrc.h:1199-1243]()

## mmWave Integration

The eNB RRC integrates with mmWave functionality through:

1. **MmWave Component Carrier Configuration**: Support for configuring mmWave component carriers
2. **X2 Interface Extensions**: Extensions to the X2 interface for dual connectivity and inter-RAT handover
3. **UE Context Management**: Enhanced UE context management for dual connectivity
4. **Secondary Cell Management**: Management of secondary mmWave cells

Sources: [src/lte/model/lte-enb-rrc.h:758-763](), [src/lte/model/lte-enb-rrc.cc:1423-1427](), [src/lte/model/lte-enb-rrc.cc:425-435]()

---

# Page: UE RRC

# UE RRC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lte/model/lte-enb-rrc.cc](src/lte/model/lte-enb-rrc.cc)
- [src/lte/model/lte-enb-rrc.h](src/lte/model/lte-enb-rrc.h)
- [src/lte/model/lte-ue-rrc.cc](src/lte/model/lte-ue-rrc.cc)
- [src/lte/model/lte-ue-rrc.h](src/lte/model/lte-ue-rrc.h)

</details>



## Introduction

This document describes the User Equipment Radio Resource Control (UE RRC) implementation in the ns3-mmwave module. The UE RRC is responsible for managing the control-plane signaling between the User Equipment and the eNodeB (base station), handling connection establishment, radio bearer setup, mobility, and measurement reporting functionalities. For information about the eNodeB RRC implementation, see [eNB RRC](#6.1).

The UE RRC implementation in ns3-mmwave extends the standard LTE implementation to support both LTE and mmWave radio access technologies, including dual connectivity and inter-RAT handover capabilities.

## UE RRC Architecture

The UE RRC is implemented in the `LteUeRrc` class, which is part of the LTE protocol stack and has been extended to support mmWave functionality.

```mermaid
classDiagram
    class LteUeRrc {
        -State m_state
        -uint64_t m_imsi
        -uint16_t m_rnti
        -uint16_t m_cellId
        -std::map~uint8_t, Ptr~LteDataRadioBearerInfo~~ m_drbMap
        +DoRecvRrcConnectionReconfiguration()
        +DoRecvRrcConnectionSetup()
        +DoRecvMeasurementReport()
        +DoRecvSystemInformation()
        +DoNotifyRandomAccessSuccessful()
        +DoConnect()
        +DoDisconnect()
    }
    
    class LteUeRrcSapProvider {
        +CompleteSetup()
        +RecvSystemInformation()
        +RecvRrcConnectionSetup()
        +RecvRrcConnectionReconfiguration()
        +RecvRrcConnectionReestablishment()
        +RecvRrcConnectionRelease()
        +RecvRrcConnectionReject()
    }
    
    class LteUeRrcSapUser {
        +Setup()
        +SendRrcConnectionRequest()
        +SendRrcConnectionSetupCompleted()
        +SendRrcConnectionReconfigurationCompleted()
        +SendMeasurementReport()
    }
    
    class LteAsSapProvider {
        +DoConnect()
        +DoDisconnect()
        +DoSendData()
    }
    
    class LteAsSapUser {
        +RecvData()
        +NotifyConnectionSuccessful()
        +NotifyConnectionFailed()
    }
    
    LteUeRrc --|> LteUeRrcSapProvider: Implements
    LteUeRrc --|> LteAsSapProvider: Implements
    LteUeRrc o-- LteUeRrcSapUser: Uses
    LteUeRrc o-- LteAsSapUser: Uses
```

Sources: [src/lte/model/lte-ue-rrc.h:89-1264](). [src/lte/model/lte-ue-rrc.cc:56-139]()

### Key Components

The `LteUeRrc` class includes several key components:

1. **State Management**: Defined by the `State` enumeration for tracking RRC states
2. **SAP Interfaces**: Service Access Points for interaction with other layers
3. **Radio Bearer Management**: Managing signaling and data radio bearers
4. **Measurement Handling**: Collecting and reporting measurements
5. **Dual Connectivity Support**: Handling LTE and mmWave connectivity

### Service Access Points (SAPs)

The UE RRC communicates with other protocol layers through several SAP interfaces:

```mermaid
graph TB
    UeRrc["LteUeRrc"]
    Nas["NAS (Non-Access Stratum)"]
    RrcSapUser["LteUeRrcSapUser"]
    RrcSapProvider["LteUeRrcSapProvider"]
    AsSapUser["LteAsSapUser"]
    AsSapProvider["LteAsSapProvider"]
    CphySapUser["LteUeCphySapUser"]
    CphySapProvider["LteUeCphySapProvider"]
    CmacSapUser["LteUeCmacSapUser"]
    CmacSapProvider["LteUeCmacSapProvider"]
    CcmRrcSapUser["LteUeCcmRrcSapUser"]
    CcmRrcSapProvider["LteUeCcmRrcSapProvider"]
    MacSapProvider["LteMacSapProvider"]
    PdcpSapUser["LtePdcpSapUser"]

    UeRrc -- "Uses" --> RrcSapUser
    UeRrc -- "Implements" --> RrcSapProvider
    UeRrc -- "Uses" --> AsSapUser
    UeRrc -- "Implements" --> AsSapProvider
    UeRrc -- "Uses" --> CphySapProvider
    UeRrc -- "Implements" --> CphySapUser
    UeRrc -- "Uses" --> CmacSapProvider
    UeRrc -- "Implements" --> CmacSapUser
    UeRrc -- "Uses" --> CcmRrcSapProvider
    UeRrc -- "Implements" --> CcmRrcSapUser
    UeRrc -- "Uses" --> MacSapProvider
    UeRrc -- "Implements" --> PdcpSapUser
    
    Nas -- "Uses" --> AsSapProvider
    Nas -- "Implements" --> AsSapUser
```

Sources: [src/lte/model/lte-ue-rrc.h:156-464](). [src/lte/model/lte-ue-rrc.cc:398-442]()

## State Management

The UE RRC operates in different states that define its behavior and capabilities. The state transitions are managed by the `SwitchToState` method.

### UE RRC States

```mermaid
stateDiagram-v2
    [*] --> IDLE_START
    IDLE_START --> IDLE_CELL_SEARCH: StartCellSelection
    IDLE_CELL_SEARCH --> IDLE_WAIT_MIB_SIB1: Cell Found
    IDLE_WAIT_MIB_SIB1 --> IDLE_WAIT_SIB1: MIB Received
    IDLE_WAIT_SIB1 --> IDLE_CAMPED_NORMALLY: SIB1 Received
    IDLE_CAMPED_NORMALLY --> IDLE_WAIT_SIB2: Connect Request
    IDLE_WAIT_SIB2 --> IDLE_RANDOM_ACCESS: SIB2 Received
    IDLE_RANDOM_ACCESS --> IDLE_CONNECTING: Random Access Successful
    IDLE_CONNECTING --> CONNECTED_NORMALLY: Connection Setup Complete
    CONNECTED_NORMALLY --> CONNECTED_HANDOVER: Handover Command
    CONNECTED_HANDOVER --> CONNECTED_NORMALLY: Handover Complete
    CONNECTED_NORMALLY --> IDLE_START: Connection Release
    CONNECTED_NORMALLY --> CONNECTED_REESTABLISHING: Radio Link Failure
    CONNECTED_REESTABLISHING --> CONNECTED_NORMALLY: Reestablishment Complete
    CONNECTED_REESTABLISHING --> IDLE_START: Reestablishment Failure
```

Sources: [src/lte/model/lte-ue-rrc.h:111-126](). [src/lte/model/lte-ue-rrc.cc:105-128](), [src/lte/model/lte-ue-rrc.cc:746-752]()

### State Transition Process

The UE RRC transitions between states based on different events and messages received from the network or other protocol layers. Each state change is traced with the `m_stateTransitionTrace`.

```cpp
void
LteUeRrc::SwitchToState(State s)
{
    State oldState = m_state;
    m_state = s;
    NS_LOG_FUNCTION(this << ToString(oldState) << ToString(s));
    m_stateTransitionTrace(m_imsi, m_cellId, m_rnti, oldState, s);
}
```

Sources: [src/lte/model/lte-ue-rrc.cc:746-752]()

## Connection Management

### Connection Establishment Procedure

The connection establishment procedure involves several steps, starting from the UE being in the IDLE state to becoming CONNECTED.

```mermaid
sequenceDiagram
    participant UE_RRC as UE RRC
    participant eNB_RRC as eNB RRC
    
    Note over UE_RRC: IDLE_CAMPED_NORMALLY
    UE_RRC->>UE_RRC: Connect() requested
    UE_RRC->>UE_RRC: SwitchToState(IDLE_WAIT_SIB2)
    
    Note over UE_RRC: Wait for SIB2 (if not already received)
    UE_RRC->>UE_RRC: StartConnection()
    UE_RRC->>UE_RRC: SwitchToState(IDLE_RANDOM_ACCESS)
    
    UE_RRC->>eNB_RRC: Random Access Preamble
    eNB_RRC->>UE_RRC: Random Access Response
    Note over UE_RRC: DoNotifyRandomAccessSuccessful()
    UE_RRC->>UE_RRC: SwitchToState(IDLE_CONNECTING)
    
    UE_RRC->>eNB_RRC: RRC Connection Request
    Note over eNB_RRC: Process Connection Request
    eNB_RRC->>UE_RRC: RRC Connection Setup
    
    Note over UE_RRC: DoRecvRrcConnectionSetup()
    UE_RRC->>UE_RRC: Apply Radio Resource Config
    UE_RRC->>eNB_RRC: RRC Connection Setup Complete
    UE_RRC->>UE_RRC: SwitchToState(CONNECTED_NORMALLY)
```

Sources: [src/lte/model/lte-ue-rrc.cc:919-954](), [src/lte/model/lte-ue-rrc.cc:776-815](), [src/lte/model/lte-ue-rrc.cc:1149-1170]()

### Connection Reconfiguration

The RRC Connection Reconfiguration procedure is used to modify an RRC connection, handling tasks like adding/modifying radio bearers, mobility control, or measurement configuration.

```cpp
void
LteUeRrc::DoRecvRrcConnectionReconfiguration(LteRrcSap::RrcConnectionReconfiguration msg)
{
    // Handle mobility information (handovers)
    if (msg.haveMobilityControlInfo)
    {
        // Switch to handover state
        SwitchToState(CONNECTED_HANDOVER);
        
        // Apply mobility control information
        // Reset MAC and PHY
        // Configure target cell parameters
    }
    // Apply radio resource configuration if present
    if (msg.haveRadioResourceConfigDedicated)
    {
        ApplyRadioResourceConfigDedicated(msg.radioResourceConfigDedicated);
    }
    // Apply measurement configuration if present
    if (msg.haveMeasConfig)
    {
        ApplyMeasConfig(msg.measConfig);
    }
    // Send confirmation to eNodeB
    LteRrcSap::RrcConnectionReconfigurationCompleted msg2;
    msg2.rrcTransactionIdentifier = msg.rrcTransactionIdentifier;
    m_rrcSapUser->SendRrcConnectionReconfigurationCompleted(msg2);
}
```

Sources: [src/lte/model/lte-ue-rrc.cc:1180-1308]()

## Radio Bearer Management

The UE RRC manages both Signaling Radio Bearers (SRBs) and Data Radio Bearers (DRBs):

1. **SRB0**: Used for RRC messages using CCCH (Common Control Channel)
2. **SRB1**: Used for RRC messages using DCCH (Dedicated Control Channel)
3. **DRBs**: Used for user plane data

The radio bearer setup is done during the initialization and connection setup/reconfiguration procedures.

```mermaid
graph TD
    subgraph "Radio Bearers"
        SRB0["SRB0 (CCCH)"]
        SRB1["SRB1 (DCCH)"]
        DRB["Data Radio Bearers (DRBs)"]
    end
    
    subgraph "Protocol Layers"
        PDCP["PDCP Layer"]
        RLC["RLC Layer"]
        MAC["MAC Layer"]
        PHY["PHY Layer"]
    end
    
    SRB0 --> RLC_TM["RLC TM Mode"]
    SRB1 --> RLC_AM["RLC AM Mode"]
    SRB1 --> PDCP
    
    DRB --> PDCP
    DRB --> RLC_Types["RLC AM/UM Mode"]
    
    RLC_TM --> MAC
    RLC_AM --> MAC
    RLC_Types --> MAC
    PDCP --> RLC_AM
    PDCP --> RLC_Types
    
    MAC --> PHY
```

Sources: [src/lte/model/lte-ue-rrc.cc:608-647](), [src/lte/model/lte-ue-rrc.h:810-825]()

### Radio Resource Configuration

The `ApplyRadioResourceConfigDedicated` method handles the configuration of radio bearers:

1. Setup/modify signaling radio bearers (SRB1, SRB2)
2. Setup/modify data radio bearers
3. Apply physical layer configuration

Sources: [src/lte/model/lte-ue-rrc.cc:722-735]()

## Measurement Reporting

### Measurement Configuration

The UE RRC maintains a collection of measurements configured by the network through RRC Connection Reconfiguration messages. These measurements are stored in the `m_varMeasConfig` structure.

```mermaid
graph TD
    subgraph "Measurement Configuration"
        MeasConfig["VarMeasConfig"]
        MeasIdList["measIdList: map<uint8_t, MeasIdToAddMod>"]
        MeasObjList["measObjectList: map<uint8_t, MeasObjectToAddMod>"]
        ReportConfigList["reportConfigList: map<uint8_t, ReportConfigToAddMod>"]
        QuantityConfig["quantityConfig: QuantityConfig"]
    end
    
    MeasConfig --> MeasIdList
    MeasConfig --> MeasObjList
    MeasConfig --> ReportConfigList
    MeasConfig --> QuantityConfig
    
    subgraph "Measurement Storage"
        StoredMeas["m_storedMeasValues: map<uint16_t, MeasValues>"]
        MeasReportList["m_varMeasReportList: map<uint8_t, VarMeasReport>"]
    end
    
    subgraph "Triggered Measurements"
        EnteringTriggers["m_enteringTriggerQueue"]
        LeavingTriggers["m_leavingTriggerQueue"]
    end
    
    MeasConfig -.-> |"Configures"| StoredMeas
    StoredMeas -.-> |"Used by"| EnteringTriggers
    StoredMeas -.-> |"Used by"| LeavingTriggers
    EnteringTriggers -.-> |"Adds to"| MeasReportList
    LeavingTriggers -.-> |"Removes from"| MeasReportList
```

Sources: [src/lte/model/lte-ue-rrc.h:963-971](), [src/lte/model/lte-ue-rrc.h:988-994](), [src/lte/model/lte-ue-rrc.h:1083-1142]()

### Measurement Process

The measurement process involves several steps:

1. **Measurement Collection**: UE PHY layer reports measurements to RRC via `DoReportUeMeasurements`
2. **Layer-3 Filtering**: Applied to measurements through `SaveUeMeasurements`
3. **Measurement Evaluation**: `MeasurementReportTriggering` evaluates if reporting criteria are met
4. **Report Generation**: `SendMeasurementReport` generates and sends measurement reports to the eNodeB

Sources: [src/lte/model/lte-ue-rrc.cc:1025-1075](), [src/lte/model/lte-ue-rrc.cc:636-659](), [src/lte/model/lte-ue-rrc.cc:683-686](), [src/lte/model/lte-ue-rrc.cc:716-717]()

## Mobility Management

### Cell Selection

Cell selection is performed when the UE is in IDLE mode:

1. UE receives measurements from PHY layer
2. UE synchronizes with the strongest cell 
3. UE evaluates the cell for selection based on various criteria
4. If selection criteria are met, UE camps on the cell

Sources: [src/lte/model/lte-ue-rrc.cc:538-558]()

### Handover Support

The UE RRC supports handovers between cells, which are triggered by the network through RRC Connection Reconfiguration messages with mobility control information:

```mermaid
sequenceDiagram
    participant UE_RRC as UE RRC
    participant Source_eNB as Source eNB
    participant Target_eNB as Target eNB
    
    Note over UE_RRC: CONNECTED_NORMALLY
    Source_eNB->>UE_RRC: RRC Connection Reconfiguration<br>(with mobilityControlInfo)
    
    UE_RRC->>UE_RRC: SwitchToState(CONNECTED_HANDOVER)
    Note over UE_RRC: Reset MAC and PHY
    Note over UE_RRC: Apply target cell configuration
    
    UE_RRC->>Target_eNB: Random Access Preamble
    Target_eNB->>UE_RRC: Random Access Response
    Note over UE_RRC: DoNotifyRandomAccessSuccessful()
    
    UE_RRC->>Target_eNB: RRC Connection Reconfiguration Complete
    UE_RRC->>UE_RRC: SwitchToState(CONNECTED_NORMALLY)
```

Sources: [src/lte/model/lte-ue-rrc.cc:1180-1308](), [src/lte/model/lte-ue-rrc.cc:776-815]()

## Dual Connectivity and Inter-RAT Handover

The ns3-mmwave module extends LteUeRrc to support dual connectivity between LTE and mmWave technologies, as well as inter-RAT handover capabilities.

### Technology Switching

The UE RRC can switch between LTE and mmWave radio access technologies:

```mermaid
graph TD
    subgraph "RAT Switching"
        SwitchLayerProviders["SwitchLowerLayerProviders()"]
        IsMmWaveCellMap["m_isMmWaveCellMap: map<uint16_t, bool>"]
        
        SwitchToLte["Switch to LTE providers:<br>m_lteCphySapProvider<br>m_lteCmacSapProvider<br>m_lteMacSapProvider"]
        SwitchToMmWave["Switch to mmWave providers:<br>m_mmWaveCphySapProvider<br>m_mmWaveCmacSapProvider<br>m_mmWaveMacSapProvider"]
        
        TraceSwitchToLte["m_switchToLteTrace"]
        TraceSwitchToMmWave["m_switchToMmWaveTrace"]
    end
    
    SwitchLayerProviders --> IsMmWaveCellMap
    IsMmWaveCellMap --> |"If cell is LTE"| SwitchToLte
    IsMmWaveCellMap --> |"If cell is mmWave"| SwitchToMmWave
    
    SwitchToLte --> TraceSwitchToLte
    SwitchToMmWave --> TraceSwitchToMmWave
```

Sources: [src/lte/model/lte-ue-rrc.cc:518-564](), [src/lte/model/lte-ue-rrc.h:807-908]()

### Cell Management

The UE RRC maintains information about LTE and mmWave cells and their identifiers:

1. `AddMmWaveCellId`: Registers a cell as a mmWave cell
2. `AddLteCellId`: Registers a cell as an LTE cell
3. `m_isMmWaveCellMap`: Maps cell IDs to their technology type (LTE or mmWave)

Sources: [src/lte/model/lte-ue-rrc.cc:486-515]()

### Inter-RAT Handover Capabilities

The UE RRC can be configured for inter-RAT handover capability through the `m_interRatHoCapable` attribute:

```cpp
.AddAttribute("InterRatHoCapable",
              "True if this RRC supports hard handover between LTE and MmWave",
              BooleanValue(false),
              MakeBooleanAccessor(&LteUeRrc::m_interRatHoCapable),
              MakeBooleanChecker())
```

When this capability is enabled, the UE can handle handovers between LTE and mmWave cells with proper resource reconfiguration.

Sources: [src/lte/model/lte-ue-rrc.h:315-319]()

## Traced Sources and Callbacks

The UE RRC provides several traced sources that can be used to monitor its operation:

| Traced Source | Description |
|---------------|-------------|
| `StateTransition` | Fired upon every UE RRC state transition |
| `MibReceived` | Fired upon reception of Master Information Block |
| `Sib1Received` | Fired upon reception of System Information Block Type 1 |
| `Sib2Received` | Fired upon reception of System Information Block Type 2 |
| `ConnectionEstablished` | Fired upon successful RRC connection establishment |
| `ConnectionTimeout` | Fired upon timeout of RRC connection establishment |
| `HandoverStart` | Fired upon start of a handover procedure |
| `HandoverEndOk` | Fired upon successful termination of handover |
| `SwitchToLte` | Fired upon switching to LTE RAT |
| `SwitchToMmWave` | Fired upon switching to MmWave RAT |

Sources: [src/lte/model/lte-ue-rrc.h:241-308]()

## Key Methods

### Connection Management Methods

- `DoConnect()`: Called by the NAS to initiate a connection
- `DoDisconnect()`: Called by the NAS to disconnect
- `DoRecvRrcConnectionSetup()`: Processes an RRC Connection Setup message
- `DoRecvRrcConnectionReconfiguration()`: Processes an RRC Connection Reconfiguration message

### Measurement Methods

- `DoReportUeMeasurements()`: Receives measurement reports from the PHY layer
- `SaveUeMeasurements()`: Applies layer-3 filtering and stores measurements
- `MeasurementReportTriggering()`: Evaluates measurement criteria and triggers reports
- `SendMeasurementReport()`: Generates and sends measurement reports to the eNodeB

### Radio Bearer Methods

- `ApplyRadioResourceConfigDedicated()`: Applies radio bearer configuration
- `DoSendData()`: Transmits data on a specific radio bearer

### Mobility Methods

- `DoStartCellSelection()`: Initiates cell selection procedure
- `SynchronizeToStrongestCell()`: Selects the strongest cell based on measurements
- `EvaluateCellForSelection()`: Evaluates if a cell meets selection criteria

### Dual Connectivity Methods

- `SwitchLowerLayerProviders()`: Switches between LTE and mmWave protocol stacks
- `DoNotifySecondaryCellConnected()`: Handles notification of secondary cell connection

Sources: [src/lte/model/lte-ue-rrc.cc:398-1253]()

## Conclusion

The UE RRC component in the ns3-mmwave module plays a critical role in managing the control plane signaling for user equipment. It handles connection management, radio bearer configuration, measurement reporting, and mobility support. The implementation extends the standard LTE UE RRC to support dual connectivity and inter-RAT handover between LTE and mmWave technologies, enabling simulation of advanced 5G scenarios.

---

# Page: RRC Protocol

# RRC Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lte/model/lte-rrc-protocol-ideal.h](src/lte/model/lte-rrc-protocol-ideal.h)
- [src/lte/model/lte-rrc-protocol-real.h](src/lte/model/lte-rrc-protocol-real.h)
- [src/mmwave/model/mmwave-lte-rrc-protocol-real.cc](src/mmwave/model/mmwave-lte-rrc-protocol-real.cc)
- [src/mmwave/model/mmwave-rrc-protocol-ideal.h](src/mmwave/model/mmwave-rrc-protocol-ideal.h)

</details>



The RRC (Radio Resource Control) Protocol is responsible for managing the signaling between User Equipment (UE) and evolved NodeB (eNB) in the ns3-mmwave module. It handles control plane functions including connection establishment, maintenance, and release, as well as system information broadcasting, measurement configuration and reporting, and handover procedures. This page documents the implementation details of the RRC protocol in the module, focusing on both "real" and "ideal" implementations.

For details about the RRC entities themselves, see [eNB RRC](#6.1) and [UE RRC](#6.2).

## Protocol Implementation Overview

The ns3-mmwave module provides two different implementations of the RRC protocol:

1. **Real Implementation**: Models the transmission of actual RRC PDUs over Signaling Radio Bearers (SRBs) using radio resources allocated by the MAC scheduler.
2. **Ideal Implementation**: Models the transmission of RRC messages without errors and without consuming radio resources, providing a simplified simulation environment.

Both implementations include components for both the UE side and the eNB side of the protocol.

```mermaid
classDiagram
    class LteUeRrcSapProvider {
        <<interface>>
    }
    class LteUeRrcSapUser {
        <<interface>>
    }
    class LteEnbRrcSapProvider {
        <<interface>>
    }
    class LteEnbRrcSapUser {
        <<interface>>
    }
    
    class MmWaveLteUeRrcProtocolReal {
        -m_ueRrcSapProvider: LteUeRrcSapProvider*
        -m_ueRrcSapUser: LteUeRrcSapUser*
        -m_enbRrcSapProvider: LteEnbRrcSapProvider*
        +GetLteUeRrcSapUser(): LteUeRrcSapUser*
        +SetLteUeRrcSapProvider()
        +SetUeRrc()
    }
    
    class MmWaveLteEnbRrcProtocolReal {
        -m_enbRrcSapProvider: LteEnbRrcSapProvider*
        -m_enbRrcSapUser: LteEnbRrcSapUser*
        -m_enbRrcSapProviderMap: map
        +GetLteEnbRrcSapUser(): LteEnbRrcSapUser*
        +SetLteEnbRrcSapProvider()
        +SetCellId()
    }
    
    class MmWaveUeRrcProtocolIdeal {
        -m_ueRrcSapProvider: LteUeRrcSapProvider*
        -m_ueRrcSapUser: LteUeRrcSapUser*
        -m_enbRrcSapProvider: LteEnbRrcSapProvider*
        +GetLteUeRrcSapUser(): LteUeRrcSapUser*
        +SetLteUeRrcSapProvider()
        +SetUeRrc()
    }
    
    class MmWaveEnbRrcProtocolIdeal {
        -m_enbRrcSapProvider: LteEnbRrcSapProvider*
        -m_enbRrcSapUser: LteEnbRrcSapUser*
        -m_enbRrcSapProviderMap: map
        +GetLteEnbRrcSapUser(): LteEnbRrcSapUser*
        +SetLteEnbRrcSapProvider()
        +SetCellId()
    }
    
    MmWaveLteUeRrcProtocolReal ..|> LteUeRrcSapUser
    MmWaveLteUeRrcProtocolReal --> LteUeRrcSapProvider
    MmWaveLteUeRrcProtocolReal --> LteEnbRrcSapProvider
    
    MmWaveLteEnbRrcProtocolReal ..|> LteEnbRrcSapUser
    MmWaveLteEnbRrcProtocolReal --> LteEnbRrcSapProvider
    MmWaveLteEnbRrcProtocolReal --> LteUeRrcSapProvider
    
    MmWaveUeRrcProtocolIdeal ..|> LteUeRrcSapUser
    MmWaveUeRrcProtocolIdeal --> LteUeRrcSapProvider
    MmWaveUeRrcProtocolIdeal --> LteEnbRrcSapProvider
    
    MmWaveEnbRrcProtocolIdeal ..|> LteEnbRrcSapUser
    MmWaveEnbRrcProtocolIdeal --> LteEnbRrcSapProvider
    MmWaveEnbRrcProtocolIdeal --> LteUeRrcSapProvider
```

Sources: [src/mmwave/model/mmwave-lte-rrc-protocol-real.cc](). [src/mmwave/model/mmwave-rrc-protocol-ideal.h]().

## Real vs. Ideal Implementation

The table below summarizes the key differences between the real and ideal RRC protocol implementations:

| Feature | Real Implementation | Ideal Implementation |
|---------|---------------------|----------------------|
| Message Transmission | Uses Signaling Radio Bearers (SRBs) | Direct transmission without radio bearers |
| Resource Consumption | Consumes radio resources | No resource consumption |
| Error Modeling | Can model transmission errors | No transmission errors |
| Integration with Layers | Integrates with PDCP and RLC layers | Bypasses lower layers |
| Implementation Complexity | More complex, realistic | Simplified for efficiency |
| Protocol Headers | Uses actual headers (RrcConnectionRequest, etc.) | Simplified message passing |

Sources: [src/mmwave/model/mmwave-lte-rrc-protocol-real.cc](). [src/mmwave/model/mmwave-rrc-protocol-ideal.h]().

## Message Flow

The RRC protocol handles various message flows for connection management, system information broadcasting, measurement reporting, and dual connectivity operations.

### Connection Establishment

```mermaid
sequenceDiagram
    participant "UE" as UE
    participant "UE RRC Protocol" as UERP
    participant "eNB RRC Protocol" as ENBRP
    participant "eNB" as ENB
    
    UE->>UERP: DoSendRrcConnectionRequest()
    Note over UERP: Set RNTI and find eNB
    UERP->>ENBRP: RecvRrcConnectionRequest()
    ENBRP->>ENB: RecvRrcConnectionRequest()
    ENB->>ENBRP: DoSendRrcConnectionSetup()
    ENBRP->>UERP: RRC Connection Setup
    UERP->>UE: RecvRrcConnectionSetup()
    UE->>UERP: DoSendRrcConnectionSetupCompleted()
    UERP->>ENBRP: RRC Connection Setup Completed
    ENBRP->>ENB: RecvRrcConnectionSetupCompleted()
```

Sources: [src/mmwave/model/mmwave-lte-rrc-protocol-real.cc:119-168]().

### Connection Reconfiguration

```mermaid
sequenceDiagram
    participant "UE" as UE
    participant "UE RRC Protocol" as UERP
    participant "eNB RRC Protocol" as ENBRP
    participant "eNB" as ENB
    
    ENB->>ENBRP: DoSendRrcConnectionReconfiguration()
    ENBRP->>UERP: RRC Connection Reconfiguration
    UERP->>UE: RecvRrcConnectionReconfiguration()
    Note over UE: Apply reconfiguration
    UE->>UERP: DoSendRrcConnectionReconfigurationCompleted()
    UERP->>ENBRP: RRC Connection Reconfiguration Completed
    ENBRP->>ENB: RecvRrcConnectionReconfigurationCompleted()
```

Sources: [src/mmwave/model/mmwave-lte-rrc-protocol-real.cc:170-192](). [src/mmwave/model/mmwave-lte-rrc-protocol-real.cc:766-783]().

### Measurement Reporting

```mermaid
sequenceDiagram
    participant "UE" as UE
    participant "UE RRC Protocol" as UERP
    participant "eNB RRC Protocol" as ENBRP
    participant "eNB" as ENB
    
    UE->>UERP: DoSendMeasurementReport()
    UERP->>ENBRP: Measurement Report
    ENBRP->>ENB: RecvMeasurementReport()
    Note over ENB: Process measurements and possibly initiate handover
```

Sources: [src/mmwave/model/mmwave-lte-rrc-protocol-real.cc:194-215](). [src/mmwave/model/mmwave-lte-rrc-protocol-real.cc:900-904]().

## Dual Connectivity Support

The RRC protocol implementation includes essential functionality for dual connectivity between LTE and mmWave networks. This allows a UE to maintain simultaneous connections to both LTE and mmWave cells.

```mermaid
sequenceDiagram
    participant "UE" as UE
    participant "UE RRC Protocol" as UERP
    participant "LTE eNB RRC Protocol" as LTEP
    participant "LTE eNB" as LTENB
    participant "mmWave eNB" as MMENB
    
    LTENB->>LTEP: DoSendRrcConnectToMmWave()
    LTEP->>UERP: RRC Connect To MmWave
    UERP->>UE: RecvRrcConnectToMmWave()
    Note over UE: Establish connection with mmWave eNB
    UE->>UERP: DoSendNotifySecondaryCellConnected()
    UERP->>LTEP: Notify Secondary Cell Connected
    LTEP->>LTENB: RecvRrcSecondaryCellInitialAccessSuccessful()
    Note over LTENB: May trigger traffic switching
    LTENB->>LTEP: DoSendRrcConnectionSwitch()
    LTEP->>UERP: RRC Connection Switch
    UERP->>UE: RecvRrcConnectionSwitch()
```

Sources: [src/mmwave/model/mmwave-lte-rrc-protocol-real.cc:217-237](). [src/mmwave/model/mmwave-lte-rrc-protocol-real.cc:725-763]().

## Implementation Details

### Real Protocol Implementation

The real RRC protocol implementation mimics the actual 3GPP protocol behavior by using explicit message headers and transmission over Signaling Radio Bearers (SRBs):

1. **SRB0**: Used for initial RRC connection establishment messages, implemented using RLC
2. **SRB1**: Used for most other RRC signaling, implemented using PDCP

The `MmWaveLteUeRrcProtocolReal` class manages the UE side of the protocol:
- Encodes RRC messages from the UE RRC entity into packets
- Transmits packets via the appropriate SRB
- Receives and decodes packets from the eNB
- Forwards decoded messages to the UE RRC entity

The `MmWaveLteEnbRrcProtocolReal` class manages the eNB side:
- Processes incoming RRC messages from UEs
- Generates appropriate responses
- Maintains a mapping between UE RNTIs and their SAP interfaces
- Handles system information broadcasting

### Message Headers

For real protocol implementation, each RRC message uses specific header classes:

| Message Type | Header Class |
|--------------|--------------|
| RRC Connection Request | RrcConnectionRequestHeader |
| RRC Connection Setup | RrcConnectionSetupHeader |
| RRC Connection Setup Complete | RrcConnectionSetupCompleteHeader |
| RRC Connection Reconfiguration | RrcConnectionReconfigurationHeader |
| RRC Connection Reconfiguration Complete | RrcConnectionReconfigurationCompleteHeader |
| Measurement Report | MeasurementReportHeader |
| RRC Connection Switch | RrcConnectionSwitchHeader |
| RRC Connect To MmWave | RrcConnectToMmWaveHeader |
| Notify Secondary Cell Connected | RrcNotifySecondaryConnectedHeader |

Sources: [src/mmwave/model/mmwave-lte-rrc-protocol-real.cc:342-400](). [src/mmwave/model/mmwave-lte-rrc-protocol-real.cc:875-934]().

### Protocol Delay Modeling

The real protocol implementation models transmission delay using a configurable constant:

```
const Time RRC_REAL_MSG_DELAY = MicroSeconds(500);
```

This delay is applied when scheduling message reception in the ideal case or when performing direct function calls between UE and eNB entities.

Source: [src/mmwave/model/mmwave-lte-rrc-protocol-real.cc:51]().

### Service Access Points (SAPs)

The RRC protocol implementation uses several SAP interfaces:

```mermaid
graph TB
    subgraph "UE Side"
        UE_RRC["LteUeRrc"]
        UE_PROT["MmWaveLteUeRrcProtocolReal"]
        
        UE_RRC -->|"LteUeRrcSapUser"| UE_PROT
        UE_PROT -->|"LteUeRrcSapProvider"| UE_RRC
    end
    
    subgraph "eNB Side"
        ENB_RRC["LteEnbRrc"]
        ENB_PROT["MmWaveLteEnbRrcProtocolReal"]
        
        ENB_RRC -->|"LteEnbRrcSapUser"| ENB_PROT
        ENB_PROT -->|"LteEnbRrcSapProvider"| ENB_RRC
    end
    
    subgraph "Lower Layers"
        PDCP["PDCP (SRB1)"]
        RLC["RLC (SRB0)"]
    end
    
    UE_PROT <-->|"Messages"| ENB_PROT
    UE_PROT <-->|"LtePdcpSapProvider/User"| PDCP
    UE_PROT <-->|"LteRlcSapProvider/User"| RLC
    ENB_PROT <-->|"LtePdcpSapProvider/User"| PDCP
    ENB_PROT <-->|"LteRlcSapProvider/User"| RLC
```

Sources: [src/mmwave/model/mmwave-lte-rrc-protocol-real.cc:91-116](). [src/mmwave/model/mmwave-lte-rrc-protocol-real.cc:481-505]().

## Handling Network Device Types

The RRC protocol implementation includes mechanisms to handle different types of network devices, including:
- Standard LTE UE/eNB devices
- mmWave UE/eNB devices
- Multi-connectivity (MC) devices supporting both LTE and mmWave

This is especially visible in the `SetEnbRrcSapProvider` method which locates the appropriate eNB for a given cell ID by searching through all network devices:

```cpp
void MmWaveLteUeRrcProtocolReal::SetEnbRrcSapProvider()
{
    uint16_t cellId = m_rrc->GetCellId();
    
    // Search for LTE eNBs, mmWave eNBs, or MC devices
    // and set the appropriate SAP provider
    // ...
}
```

Source: [src/mmwave/model/mmwave-lte-rrc-protocol-real.cc:277-340]().

## Conclusion

The RRC protocol implementation in the ns3-mmwave module provides a flexible approach to modeling signaling between UEs and eNBs. The dual implementation strategy (real and ideal) allows researchers to choose between realistic protocol behavior and simplified simulation, depending on their requirements. The protocol also provides essential support for dual connectivity between LTE and mmWave networks, a key feature of the ns3-mmwave module.

---

# Page: Network Devices

# Network Devices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mmwave/model/mc-ue-net-device.cc](src/mmwave/model/mc-ue-net-device.cc)
- [src/mmwave/model/mc-ue-net-device.h](src/mmwave/model/mc-ue-net-device.h)
- [src/mmwave/model/mmwave-enb-net-device.cc](src/mmwave/model/mmwave-enb-net-device.cc)
- [src/mmwave/model/mmwave-enb-net-device.h](src/mmwave/model/mmwave-enb-net-device.h)
- [src/mmwave/model/mmwave-net-device.cc](src/mmwave/model/mmwave-net-device.cc)
- [src/mmwave/model/mmwave-net-device.h](src/mmwave/model/mmwave-net-device.h)
- [src/mmwave/model/mmwave-ue-net-device.cc](src/mmwave/model/mmwave-ue-net-device.cc)
- [src/mmwave/model/mmwave-ue-net-device.h](src/mmwave/model/mmwave-ue-net-device.h)

</details>



Network Devices in the mmWave module serve as the interface between the protocol stack and the physical layer, managing packet transmission and reception across the wireless network. They handle the connection between a node and its communication channels, connecting the higher layer protocols (IP, TCP/UDP) to the wireless interface (PHY/MAC layers).

## Overview

The mmWave module provides three main types of network devices:

1. **MmWaveUeNetDevice** - Represents User Equipment (UE) devices like mobile phones or terminals
2. **MmWaveEnbNetDevice** - Represents evolved NodeB (eNB) base stations
3. **McUeNetDevice** - Supports Multi-Connectivity User Equipment that can connect to both LTE and mmWave networks simultaneously

All mmWave network devices except the McUeNetDevice inherit from the abstract base class `MmWaveNetDevice`, which provides common functionality and interfaces.

Sources: [src/mmwave/model/mmwave-net-device.h:53-122](), [src/mmwave/model/mmwave-ue-net-device.h:63-113](), [src/mmwave/model/mmwave-enb-net-device.h:63-113](), [src/mmwave/model/mc-ue-net-device.h:65-266]()

### Network Device Inheritance Hierarchy

```mermaid
classDiagram
    ns3_NetDevice <|-- MmWaveNetDevice
    MmWaveNetDevice <|-- MmWaveUeNetDevice
    MmWaveNetDevice <|-- MmWaveEnbNetDevice
    ns3_NetDevice <|-- McUeNetDevice
    
    class ns3_NetDevice {
        "Base NetDevice interface"
    }
    
    class MmWaveNetDevice {
        "Abstract mmWave device"
        +DoSend() "virtual"
        +Receive()
        +SetCcMap()
        +GetCcMap()
        +GetAntenna()
    }
    
    class MmWaveUeNetDevice {
        "User Equipment device"
        +GetPhy()
        +GetMac()
        +GetRrc()
        +GetNas()
        +GetImsi()
        +SetTargetEnb()
        +GetTargetEnb()
    }
    
    class MmWaveEnbNetDevice {
        "Base station device"
        +GetPhy()
        +GetMac()
        +GetRrc()
        +GetCellId()
        +SetRrc()
    }
    
    class McUeNetDevice {
        "Multi-connectivity device"
        +GetLtePhy()
        +GetLteMac()
        +GetLteRrc()
        +GetMmWavePhy()
        +GetMmWaveMac()
        +GetMmWaveRrc()
        +GetNas()
    }
```

Sources: [src/mmwave/model/mmwave-net-device.h:53-122](), [src/mmwave/model/mmwave-ue-net-device.h:63-113](), [src/mmwave/model/mmwave-enb-net-device.h:63-113](), [src/mmwave/model/mc-ue-net-device.h:65-266]()

## MmWaveNetDevice Base Class

The `MmWaveNetDevice` is an abstract base class that inherits from ns3's `NetDevice` class and provides common functionality for mmWave network devices. It cannot be instantiated directly since it contains a pure virtual method `DoSend()` that must be implemented by derived classes.

### Key Features

- Manages a map of component carriers (supporting carrier aggregation)
- Handles basic packet reception and forwarding
- Provides common interfaces for address, MTU, and node management
- Supports antenna access for beamforming operations

### Key Attributes and Methods

| Attribute/Method | Description |
|------------------|-------------|
| `m_ccMap` | Map of component carriers indexed by carrier ID |
| `m_earfcn` | Carrier frequency identifier |
| `SetCcMap()` | Sets the component carrier map |
| `GetAntenna()` | Returns the phased array antenna for a specific component carrier |
| `Receive()` | Handles packet reception and forwards to higher layers |
| `DoSend()` | Pure virtual method for sending packets (implemented by derived classes) |

Sources: [src/mmwave/model/mmwave-net-device.h:53-122](), [src/mmwave/model/mmwave-net-device.cc:31-311]()

## MmWaveUeNetDevice

The `MmWaveUeNetDevice` represents a User Equipment (UE) device in mmWave networks, such as a mobile phone or terminal capable of connecting to mmWave base stations.

### Component Architecture

```mermaid
graph TB
    subgraph "MmWaveUeNetDevice"
        UE_NET["MmWaveUeNetDevice"]
        UE_PHY["MmWaveUePhy"]
        UE_MAC["MmWaveUeMac"]
        UE_RRC["LteUeRrc"]
        UE_NAS["EpcUeNas"]
        UE_CCM["LteUeComponentCarrierManager"]
        UE_IMSI["IMSI"]
        
        UE_NET --- UE_PHY
        UE_NET --- UE_MAC
        UE_NET --- UE_RRC
        UE_NET --- UE_NAS
        UE_NET --- UE_CCM
        UE_NET --- UE_IMSI
    end
    
    UE_TENB["Target eNB reference"]
    UE_NET --- UE_TENB
```

Sources: [src/mmwave/model/mmwave-ue-net-device.h:63-113](), [src/mmwave/model/mmwave-ue-net-device.cc:32-256]()

### Key Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `m_imsi` | uint64_t | International Mobile Subscriber Identity uniquely identifying the UE |
| `m_rrc` | Ptr\<LteUeRrc\> | Radio Resource Control layer for signaling |
| `m_nas` | Ptr\<EpcUeNas\> | Network Attachment Service handling connectivity to the core network |
| `m_componentCarrierManager` | Ptr\<LteUeComponentCarrierManager\> | Manages component carriers for carrier aggregation |
| `m_targetEnb` | Ptr\<MmWaveEnbNetDevice\> | Reference to the serving base station |
| `m_csgId` | uint32_t | Closed Subscriber Group ID for access control |

Sources: [src/mmwave/model/mmwave-ue-net-device.h:104-112]()

### Key Methods

| Method | Description |
|--------|-------------|
| `GetPhy()` | Returns the physical layer (PHY) object |
| `GetMac()` | Returns the MAC layer object |
| `GetRrc()` | Returns the RRC layer object |
| `GetNas()` | Returns the NAS layer object |
| `GetImsi()` | Returns the IMSI of the device |
| `SetTargetEnb()` | Sets the serving base station |
| `GetTargetEnb()` | Returns the serving base station |
| `DoSend()` | Forwards packets to NAS for transmission |

Sources: [src/mmwave/model/mmwave-ue-net-device.cc:193-253]()

## MmWaveEnbNetDevice

The `MmWaveEnbNetDevice` represents an evolved NodeB (eNB) base station in mmWave networks. It manages connections to multiple UEs and handles radio resource allocation.

### Component Architecture

```mermaid
graph TB
    subgraph "MmWaveEnbNetDevice"
        ENB_NET["MmWaveEnbNetDevice"]
        ENB_PHY["MmWaveEnbPhy"]
        ENB_MAC["MmWaveEnbMac"]
        ENB_RRC["LteEnbRrc"]
        ENB_CCM["LteEnbComponentCarrierManager"]
        ENB_CELL["CellId"]
        
        ENB_NET --- ENB_PHY
        ENB_NET --- ENB_MAC
        ENB_NET --- ENB_RRC
        ENB_NET --- ENB_CCM
        ENB_NET --- ENB_CELL
    end
```

Sources: [src/mmwave/model/mmwave-enb-net-device.h:63-113](), [src/mmwave/model/mmwave-enb-net-device.cc:32-271]()

### Key Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `m_cellId` | uint16_t | Cell Identifier uniquely identifying the cell |
| `m_rrc` | Ptr\<LteEnbRrc\> | Radio Resource Control layer for signaling and UE management |
| `m_componentCarrierManager` | Ptr\<LteEnbComponentCarrierManager\> | Manages component carriers for carrier aggregation |
| `m_Bandwidth` | uint8_t | Bandwidth of the cell in resource blocks |
| `m_isConfigured` | bool | Flag indicating if the eNB has been configured |

Sources: [src/mmwave/model/mmwave-enb-net-device.h:101-112]()

### Key Methods

| Method | Description |
|--------|-------------|
| `GetPhy()` | Returns the physical layer (PHY) object |
| `GetMac()` | Returns the MAC layer object |
| `GetRrc()` | Returns the RRC layer object |
| `GetCellId()` | Returns the cell identifier |
| `HasCellId()` | Checks if the eNB has a specific cell ID |
| `SetRrc()` | Sets the RRC layer object |
| `UpdateConfig()` | Updates configuration parameters and propagates them to lower layers |
| `DoSend()` | Forwards packets to RRC for transmission |

Sources: [src/mmwave/model/mmwave-enb-net-device.cc:140-219]()

## McUeNetDevice

The `McUeNetDevice` is a specialized network device that supports Multi-Connectivity, allowing simultaneous connections to both LTE and mmWave networks. Unlike the other devices, it inherits directly from `NetDevice` rather than `MmWaveNetDevice`.

### Component Architecture

```mermaid
graph TB
    subgraph "McUeNetDevice"
        MC_NET["McUeNetDevice"]
        
        subgraph "LTE Stack"
            LTE_PHY["LteUePhy"]
            LTE_MAC["LteUeMac"]
            LTE_RRC["LteUeRrc"]
            LTE_CCM["LteUeComponentCarrierManager"]
            LTE_CCMAP["LteCcMap"]
        end
        
        subgraph "mmWave Stack"
            MMW_PHY["MmWaveUePhy"]
            MMW_MAC["MmWaveUeMac"]
            MMW_RRC["LteUeRrc"]
            MMW_CCM["LteUeComponentCarrierManager"]
            MMW_CCMAP["MmWaveCcMap"]
        end
        
        MC_NAS["EpcUeNas"]
        MC_IMSI["IMSI"]
        
        MC_NET --- LTE_PHY
        MC_NET --- LTE_MAC
        MC_NET --- LTE_RRC
        MC_NET --- LTE_CCM
        MC_NET --- LTE_CCMAP
        MC_NET --- MMW_PHY
        MC_NET --- MMW_MAC
        MC_NET --- MMW_RRC
        MC_NET --- MMW_CCM
        MC_NET --- MMW_CCMAP
        MC_NET --- MC_NAS
        MC_NET --- MC_IMSI
    end
    
    LTE_TENB["LTE Target eNB"]
    MMW_TENB["mmWave Target eNB"]
    
    MC_NET --- LTE_TENB
    MC_NET --- MMW_TENB
```

Sources: [src/mmwave/model/mc-ue-net-device.h:65-266](), [src/mmwave/model/mc-ue-net-device.cc:21-677]()

### Key Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `m_imsi` | uint64_t | International Mobile Subscriber Identity |
| `m_nas` | Ptr\<EpcUeNas\> | Network Attachment Service (shared between both technologies) |
| `m_lteRrc` | Ptr\<LteUeRrc\> | RRC for LTE connection |
| `m_mmWaveRrc` | Ptr\<LteUeRrc\> | RRC for mmWave connection |
| `m_lteCcMap` | map\<uint8_t, Ptr\<ComponentCarrierUe\>\> | LTE component carriers |
| `m_mmWaveCcMap` | map\<uint8_t, Ptr\<MmWaveComponentCarrierUe\>\> | mmWave component carriers |
| `m_lteTargetEnb` | Ptr\<LteEnbNetDevice\> | Reference to serving LTE base station |
| `m_mmWaveTargetEnb` | Ptr\<MmWaveEnbNetDevice\> | Reference to serving mmWave base station |

Sources: [src/mmwave/model/mc-ue-net-device.h:236-271]()

### Key Methods

The McUeNetDevice provides separate methods to access LTE and mmWave components:

| Method | Description |
|--------|-------------|
| `GetLtePhy()` | Returns the LTE physical layer |
| `GetLteMac()` | Returns the LTE MAC layer |
| `GetLteRrc()` | Returns the LTE RRC layer |
| `GetMmWavePhy()` | Returns the mmWave physical layer |
| `GetMmWaveMac()` | Returns the mmWave MAC layer |
| `GetMmWaveRrc()` | Returns the mmWave RRC layer |
| `GetNas()` | Returns the shared NAS layer |
| `GetImsi()` | Returns the IMSI of the device |
| `DoSend()` | Forwards packets to NAS for transmission |

Sources: [src/mmwave/model/mc-ue-net-device.cc:459-630]()

## Network Device Data Flow

The following diagram illustrates how data flows through network devices in the mmWave module:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant IP as "IP Layer"
    participant UE_NAS as "UE NAS"
    participant UE_RRC as "UE RRC"
    participant UE_PDCP as "UE PDCP"
    participant UE_RLC as "UE RLC"
    participant UE_MAC as "UE MAC"
    participant UE_PHY as "UE PHY"
    participant ENB_PHY as "eNB PHY"
    participant ENB_MAC as "eNB MAC"
    participant ENB_RLC as "eNB RLC"
    participant ENB_PDCP as "eNB PDCP"
    participant ENB_RRC as "eNB RRC"
    participant SGW as "SGW/PGW"
    
    Note over App, UE_PHY: UE NetDevice
    Note over ENB_PHY, SGW: eNB NetDevice
    
    App->>IP: Send Packet
    IP->>UE_NAS: IP Packet
    UE_NAS->>UE_RRC: Forward Packet
    UE_RRC->>UE_PDCP: PDCP SDU
    UE_PDCP->>UE_RLC: PDCP PDU
    UE_RLC->>UE_MAC: RLC PDU
    UE_MAC->>UE_PHY: MAC PDU
    UE_PHY->>ENB_PHY: Wireless Transmission
    ENB_PHY->>ENB_MAC: MAC PDU
    ENB_MAC->>ENB_RLC: RLC PDU
    ENB_RLC->>ENB_PDCP: PDCP PDU
    ENB_PDCP->>ENB_RRC: PDCP SDU
    ENB_RRC->>SGW: IP Packet
    
    SGW->>ENB_RRC: Downlink IP Packet
    ENB_RRC->>ENB_PDCP: PDCP SDU
    ENB_PDCP->>ENB_RLC: PDCP PDU
    ENB_RLC->>ENB_MAC: RLC PDU
    ENB_MAC->>ENB_PHY: MAC PDU
    ENB_PHY->>UE_PHY: Wireless Transmission
    UE_PHY->>UE_MAC: MAC PDU
    UE_MAC->>UE_RLC: RLC PDU
    UE_RLC->>UE_PDCP: PDCP PDU
    UE_PDCP->>UE_RRC: PDCP SDU
    UE_RRC->>UE_NAS: IP Packet
    UE_NAS->>IP: IP Packet
    IP->>App: Received Packet
```

Sources: [src/mmwave/model/mmwave-ue-net-device.cc:182-191](), [src/mmwave/model/mmwave-enb-net-device.cc:212-219](), [src/mmwave/model/mmwave-net-device.cc:237-257]()

## Network Device Initialization Process

Network devices in the mmWave module follow a specific initialization process:

```mermaid
flowchart TD
    A["Create NetDevice"] --> B["Set Attributes"]
    B --> C["Call Initialize()"]
    C --> D["DoInitialize() invoked"]
    D --> E["Update Configuration"]
    E --> F["Initialize PHY and MAC layers"]
    F --> G["Initialize RRC"]
    G --> H["Initialize Component Carrier Manager"]
    H --> I["Device Ready"]
```

Sources: [src/mmwave/model/mmwave-ue-net-device.cc:110-124](), [src/mmwave/model/mmwave-enb-net-device.cc:105-117](), [src/mmwave/model/mc-ue-net-device.cc:148-175]()

## Summary

The network devices in the mmWave module provide a crucial bridge between the higher-layer protocols and the wireless interface. They encapsulate the protocol stack components and manage their interactions, enabling the simulation of different network entities:

- **MmWaveUeNetDevice**: Represents end-user mobile devices using mmWave technology
- **MmWaveEnbNetDevice**: Represents mmWave base stations
- **McUeNetDevice**: Represents multi-connectivity devices that can connect to both LTE and mmWave networks

These network devices manage the flow of data between the application layer and the physical layer, handle device configuration, and maintain the state of the wireless connections. For more details on specific protocol layers like PHY, MAC, or RRC, see their respective wiki pages ([PHY Layer](#3), [MAC Layer](#4), [RRC Layer](#6)).

---

# Page: UE Net Device

# UE Net Device

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mmwave/model/mc-ue-net-device.cc](src/mmwave/model/mc-ue-net-device.cc)
- [src/mmwave/model/mc-ue-net-device.h](src/mmwave/model/mc-ue-net-device.h)
- [src/mmwave/model/mmwave-enb-net-device.cc](src/mmwave/model/mmwave-enb-net-device.cc)
- [src/mmwave/model/mmwave-enb-net-device.h](src/mmwave/model/mmwave-enb-net-device.h)
- [src/mmwave/model/mmwave-net-device.cc](src/mmwave/model/mmwave-net-device.cc)
- [src/mmwave/model/mmwave-net-device.h](src/mmwave/model/mmwave-net-device.h)
- [src/mmwave/model/mmwave-ue-net-device.cc](src/mmwave/model/mmwave-ue-net-device.cc)
- [src/mmwave/model/mmwave-ue-net-device.h](src/mmwave/model/mmwave-ue-net-device.h)

</details>



The MmWaveUeNetDevice represents a User Equipment (UE) network device in the ns3-mmwave module. It serves as the primary interface between higher-layer protocols and the mmWave radio access technology. This class implements the functionality required for a UE to communicate in a mmWave cellular network, providing access to various protocol layers from PHY to RRC.

For information about the eNB (base station) network device, see [eNB Net Device](#7.2). For information about multi-connectivity UE devices supporting both LTE and mmWave, see [Multi-Connectivity UE](#7.3).

## Class Hierarchy

The MmWaveUeNetDevice inherits from MmWaveNetDevice, which provides the common functionality for all mmWave network devices. Here's the inheritance hierarchy:

```mermaid
classDiagram
    NetDevice <|-- MmWaveNetDevice
    MmWaveNetDevice <|-- MmWaveUeNetDevice
    MmWaveNetDevice <|-- MmWaveEnbNetDevice
    NetDevice <|-- McUeNetDevice

    class NetDevice {
        <<Abstract>>
        +Send()
        +SetReceiveCallback()
    }
    
    class MmWaveNetDevice {
        +DoSend()
        +Receive()
        +GetCcMap()
        +SetCcMap()
        -m_ccMap
    }
    
    class MmWaveUeNetDevice {
        +GetPhy()
        +GetMac()
        +GetRrc()
        +GetNas()
        +GetImsi()
        +SetTargetEnb()
        -m_targetEnb
        -m_rrc
        -m_nas
        -m_componentCarrierManager
        -m_imsi
        -m_csgId
    }
    
    class MmWaveEnbNetDevice {
        +GetPhy()
        +GetMac()
        +GetRrc()
        +GetCellId()
        -m_cellId
        -m_scheduler
        -m_rrc
    }
    
    class McUeNetDevice {
        +GetLtePhy()
        +GetMmWavePhy()
        +GetLteRrc()
        +GetMmWaveRrc()
        -m_lteTargetEnb
        -m_mmWaveTargetEnb
    }
```

Sources: [src/mmwave/model/mmwave-ue-net-device.h:63-113](), [src/mmwave/model/mmwave-net-device.h:53-122](), [src/mmwave/model/mmwave-enb-net-device.h:63-113](), [src/mmwave/model/mc-ue-net-device.h:65-276]()

## UE Net Device Structure

The MmWaveUeNetDevice encapsulates various components necessary for a UE to function in a mmWave network:

```mermaid
graph TB
    UeNetDevice["MmWaveUeNetDevice"]
    RRC["LteUeRrc"]
    NAS["EpcUeNas"]
    CCManager["LteUeComponentCarrierManager"]
    
    subgraph "Component Carriers"
        CC["MmWaveComponentCarrierUe"]
        PHY["MmWaveUePhy"]
        MAC["MmWaveUeMac"]
    end
    
    UeNetDevice --> RRC
    UeNetDevice --> NAS
    UeNetDevice --> CCManager
    UeNetDevice --> CC
    CC --> PHY
    CC --> MAC
    
    UeNetDevice -..-> |"m_targetEnb"| EnbNetDevice["MmWaveEnbNetDevice"]
```

Sources: [src/mmwave/model/mmwave-ue-net-device.h:101-112](), [src/mmwave/model/mmwave-ue-net-device.cc:117-122]()

## Key Attributes

The MmWaveUeNetDevice class maintains several important attributes:

| Attribute | Type | Description |
|-----------|------|-------------|
| EpcUeNas | PointerValue | The NAS (Non-Access Stratum) layer responsible for connection to the core network |
| mmWaveUeRrc | PointerValue | The RRC (Radio Resource Control) layer handling radio resource management |
| LteUeComponentCarrierManager | PointerValue | Manages multiple component carriers for carrier aggregation |
| Imsi | UintegerValue | International Mobile Subscriber Identity uniquely identifying the UE |
| LteUeRrc | PointerValue | Alias for mmWaveUeRrc |

Sources: [src/mmwave/model/mmwave-ue-net-device.cc:66-97]()

## Internal Components

### Component Carrier Manager

The LteUeComponentCarrierManager is responsible for managing component carriers in carrier aggregation scenarios. It allocates radio bearers across available component carriers. The MmWaveUeNetDevice can have multiple component carriers, each with its own PHY and MAC entities.

### Radio Resource Control (RRC)

The RRC layer handles radio resource management, mobility management, and connection management. It manages the connection between the UE and the eNB, including connection establishment, maintenance, and release.

### Non-Access Stratum (NAS)

The NAS layer handles connection with the core network, including authentication, security, and bearer management. It interfaces with IP-layer protocols to send and receive user data.

### PHY and MAC

The PHY and MAC layers are part of the component carriers and handle the physical transmission/reception of signals and medium access control, respectively. The MmWaveUeNetDevice provides methods to access these layers.

Sources: [src/mmwave/model/mmwave-ue-net-device.cc:193-219]()

## Initialization and Configuration

The initialization process for a MmWaveUeNetDevice involves several steps:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Helper as "MmWaveHelper"
    participant UeDevice as "MmWaveUeNetDevice"
    participant Phy as "MmWavePhy"
    participant Mac as "MmWaveMac"
    participant RRC as "LteUeRrc"
    
    App->>Helper: Install()
    Helper->>UeDevice: Create
    Helper->>UeDevice: SetAttribute()
    Helper->>UeDevice: AddCc()
    Note over UeDevice: Constructor
    UeDevice->>UeDevice: DoInitialize()
    UeDevice->>UeDevice: UpdateConfig()
    UeDevice->>Phy: Initialize()
    UeDevice->>Mac: Initialize()
    UeDevice->>RRC: Initialize()
    Note over UeDevice: Device Ready
```

The `DoInitialize` method sets up the MmWaveUeNetDevice by initializing all component carriers and the RRC layer. The `UpdateConfig` method propagates configuration parameters like IMSI and CSG ID to the NAS and RRC layers.

Sources: [src/mmwave/model/mmwave-ue-net-device.cc:110-123](), [src/mmwave/model/mmwave-ue-net-device.cc:160-178]()

## Packet Handling

The MmWaveUeNetDevice handles packet transmission through the `DoSend` method, which passes packets to the NAS layer. The NAS then routes packets through the appropriate radio bearers.

```mermaid
flowchart TD
    Start([Packet Arrives]) --> DoSend["DoSend(packet, dest, protocolNumber)"]
    DoSend --> CheckProtocol["Check Protocol Number"]
    CheckProtocol -- "IPv4/IPv6" --> NasSend["m_nas->Send(packet, protocolNumber)"]
    CheckProtocol -- "Other" --> Error["Abort: Unsupported protocol"]
    NasSend --> PdcpLayer["PDCP Layer"]
    PdcpLayer --> RlcLayer["RLC Layer"]
    RlcLayer --> MacLayer["MAC Layer"]
    MacLayer --> PhyLayer["PHY Layer"]
    PhyLayer --> End([Transmission])
```

For receiving packets, the packet is received by the PHY layer, passed up through the protocol stack, and eventually delivered to the higher layers via the callback registered with `SetReceiveCallback`.

Sources: [src/mmwave/model/mmwave-ue-net-device.cc:181-190](), [src/mmwave/model/mmwave-net-device.cc:236-257]()

## Connection Management

The MmWaveUeNetDevice maintains a reference to its target eNB through the `m_targetEnb` attribute. Methods like `SetTargetEnb` and `GetTargetEnb` allow for managing this connection. This relationship is crucial for handover procedures and maintaining the radio link.

Sources: [src/mmwave/model/mmwave-ue-net-device.cc:242-254]()

## Component Carrier Access

The device provides several methods to access its component carriers and their associated PHY and MAC layers:

- `GetPhy()`: Returns the PHY layer of the first component carrier
- `GetPhy(uint8_t index)`: Returns the PHY layer of the specified component carrier
- `GetMac()`: Returns the MAC layer of the first component carrier
- `GetComponentCarrierManager()`: Returns the component carrier manager

This flexibility allows the device to support carrier aggregation with multiple component carriers.

Sources: [src/mmwave/model/mmwave-ue-net-device.cc:193-218]()

## Integration with the mmWave Module

The MmWaveUeNetDevice plays a central role in the mmWave module by providing the connection point between higher-layer protocols and the mmWave radio interface. It integrates with other key components of the system:

```mermaid
graph TB
    subgraph "Higher Layers"
        IP["IP Layer"]
    end
    
    subgraph "UE Device"
        UeNetDevice["MmWaveUeNetDevice"]
        NAS["EpcUeNas"]
        RRC["LteUeRrc"]
        PDCP["PDCP Layer"]
        RLC["RLC Layer"]
        MAC["MmWaveUeMac"]
        PHY["MmWaveUePhy"]
    end
    
    subgraph "Channel"
        Channel["Channel Model"]
    end
    
    subgraph "eNB Device"
        EnbNetDevice["MmWaveEnbNetDevice"]
        EnbRRC["LteEnbRrc"]
        EnbPDCP["PDCP Layer"]
        EnbRLC["RLC Layer"]
        EnbMAC["MmWaveEnbMac"]
        EnbPHY["MmWaveEnbPhy"]
    end
    
    IP <--> NAS
    NAS <--> UeNetDevice
    UeNetDevice <--> RRC
    RRC <--> EnbRRC
    NAS <--> PDCP
    PDCP <--> RLC
    RLC <--> MAC
    MAC <--> PHY
    PHY <--> Channel
    Channel <--> EnbPHY
    EnbPHY <--> EnbMAC
    EnbMAC <--> EnbRLC
    EnbRLC <--> EnbPDCP
    EnbPDCP <--> EnbRRC
    EnbRRC <--> EnbNetDevice
```

Sources: [src/mmwave/model/mmwave-ue-net-device.h:63-113](), [src/mmwave/model/mmwave-enb-net-device.h:63-113](), [src/mmwave/model/mmwave-net-device.h:53-122]()

## Usage Example

In a typical simulation setup, the MmWaveUeNetDevice is created and configured by a helper class (MmWaveHelper). The helper sets up the device with appropriate PHY, MAC, and RRC instances, and connects it to the simulation's node. Once created, the device can be used to establish connections with eNBs and transmit/receive data.

The main steps to configure and use a MmWaveUeNetDevice in a simulation are:

1. Create a Node object
2. Use MmWaveHelper to install a MmWaveUeNetDevice on the node
3. Configure device parameters (IMSI, etc.)
4. Attach the UE to an eNB using the helper
5. Set up IP addressing and routes
6. Install applications that send/receive data through the device

The MmWaveUeNetDevice then handles all the details of the radio protocol stack, allowing the applications to communicate over the mmWave network.

---

# Page: eNB Net Device

# eNB Net Device

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mmwave/model/mc-ue-net-device.cc](src/mmwave/model/mc-ue-net-device.cc)
- [src/mmwave/model/mc-ue-net-device.h](src/mmwave/model/mc-ue-net-device.h)
- [src/mmwave/model/mmwave-enb-net-device.cc](src/mmwave/model/mmwave-enb-net-device.cc)
- [src/mmwave/model/mmwave-enb-net-device.h](src/mmwave/model/mmwave-enb-net-device.h)
- [src/mmwave/model/mmwave-net-device.cc](src/mmwave/model/mmwave-net-device.cc)
- [src/mmwave/model/mmwave-net-device.h](src/mmwave/model/mmwave-net-device.h)
- [src/mmwave/model/mmwave-ue-net-device.cc](src/mmwave/model/mmwave-ue-net-device.cc)
- [src/mmwave/model/mmwave-ue-net-device.h](src/mmwave/model/mmwave-ue-net-device.h)

</details>



The eNB Net Device represents an evolved NodeB (base station) in mmWave cellular networks. It is responsible for managing radio resources, coordinating communications, and serving as the point of attachment for User Equipment (UE) devices in the mmWave radio access network. For UE device functionality, see [UE Net Device](#7.1), and for multi-connectivity scenarios, see [Multi-Connectivity UE](#7.3).

## Class Overview

The `MmWaveEnbNetDevice` class inherits from `MmWaveNetDevice` and serves as the container for all eNB-related components, providing interfaces to the upper and lower layers of the protocol stack.

```mermaid
classDiagram
    class NetDevice {
        <<Abstract>>
        +Send()
        +SetReceiveCallback()
    }
    
    class MmWaveNetDevice {
        <<Abstract>>
        -m_ccMap
        +GetCcMap()
        +SetCcMap()
        +DoSend() abstract
    }
    
    class MmWaveEnbNetDevice {
        -m_cellId
        -m_Bandwidth
        -m_rrc
        -m_isConfigured
        -m_componentCarrierManager
        +GetPhy()
        +GetMac()
        +GetRrc()
        +DoSend()
        +UpdateConfig()
    }
    
    NetDevice <|-- MmWaveNetDevice
    MmWaveNetDevice <|-- MmWaveEnbNetDevice
```

Sources: [src/mmwave/model/mmwave-net-device.h:53-123](), [src/mmwave/model/mmwave-enb-net-device.h:63-113]()

## Key Attributes

The `MmWaveEnbNetDevice` class has several important attributes that define its configuration:

| Attribute | Type | Description |
|-----------|------|-------------|
| CellId | uint16_t | Cell identifier for this eNB |
| LteEnbComponentCarrierManager | Pointer | Manages component carriers for carrier aggregation |
| LteEnbRrc | Pointer | Radio Resource Control layer associated with the eNB |

Sources: [src/mmwave/model/mmwave-enb-net-device.h:63-113](), [src/mmwave/model/mmwave-enb-net-device.cc:68-87]()

## Component Architecture

The eNB Net Device serves as a container that coordinates multiple protocol stack components:

```mermaid
graph TB
    subgraph "MmWaveEnbNetDevice"
        RRC["LteEnbRrc"]
        CCM["LteEnbComponentCarrierManager"]
        
        subgraph "Per Component Carrier"
            CC["MmWaveComponentCarrierEnb"]
            PHY["MmWaveEnbPhy"]
            MAC["MmWaveEnbMac"]
            SCHED["MmWaveMacScheduler"]
        end
    end
    
    CC --> PHY
    CC --> MAC
    MAC --> SCHED
    CCM --> CC
    RRC --> CC
    
    subgraph "Network Layer"
        IP["IP Stack"]
    end
    
    IP --> RRC
    
    subgraph "Air Interface"
        UE["UE Devices"]
    end
    
    PHY <--> UE
```

Sources: [src/mmwave/model/mmwave-enb-net-device.cc:140-197](), [src/mmwave/model/mmwave-enb-net-device.h:63-113]()

## Initialization and Configuration

The eNB Net Device follows a two-stage initialization process:

1. **Construction**: Objects are created and basic parameters are set
2. **Initialization**: Component initialization and RRC configuration is performed

The key initialization steps happen in the `DoInitialize` and `UpdateConfig` methods:

```mermaid
sequenceDiagram
    participant Helper as MmWaveHelper
    participant ENB as MmWaveEnbNetDevice
    participant CC as ComponentCarriers
    participant RRC as LteEnbRrc
    participant CCM as ComponentCarrierManager
    
    Helper->>ENB: Create device
    Helper->>ENB: SetCcMap(ccMap)
    Helper->>ENB: SetRrc(rrc)
    Helper->>ENB: Set attributes
    
    ENB->>ENB: DoInitialize()
    ENB->>ENB: UpdateConfig()
    
    alt is constructed and not configured
        ENB->>ENB: Create MmWaveComponentCarrierConf map
        loop for each component carrier
            ENB->>CC: Get configuration
        end
        ENB->>RRC: ConfigureCell(ccConfMap)
        ENB->>ENB: m_isConfigured = true
    end
    
    ENB->>CC: Initialize()
    ENB->>RRC: Initialize()
    ENB->>CCM: Initialize()
```

Sources: [src/mmwave/model/mmwave-enb-net-device.cc:105-262]()

## Packet Handling

The eNB Net Device handles packet transmission through its `DoSend` method:

```mermaid
flowchart TD
    A["DoSend(packet, dest, protocolNumber)"] --> B{"Check protocol number"}
    B -->|"IPv4/IPv6 only"| C["m_rrc->SendData(packet)"]
    B -->|"Other protocol"| D["ABORT: Unsupported protocol"]
    C --> E["Return success"]
```

The method ensures only IPv4 and IPv6 protocols are supported, then forwards the packet to the RRC layer for transmission.

Sources: [src/mmwave/model/mmwave-enb-net-device.cc:211-219]()

## Component Carrier Management

The eNB Net Device supports carrier aggregation through component carrier management:

1. It maintains a map of component carriers (`m_ccMap`)
2. Each component carrier has its own PHY and MAC instances
3. The component carrier manager coordinates across carriers

The `SetCcMap` method allows configuring component carriers:

```cpp
void MmWaveEnbNetDevice::SetCcMap(std::map<uint8_t, Ptr<MmWaveComponentCarrier>> ccm)
{
    NS_ASSERT_MSG(!m_isConfigured, "attempt to set CC map after configuration");
    m_ccMap = ccm;
}
```

Sources: [src/mmwave/model/mmwave-enb-net-device.cc:264-269](), [src/mmwave/model/mmwave-enb-net-device.h:94]()

## Relationship with UE Devices

The eNB Net Device interacts with UE devices through multiple protocol layers:

```mermaid
graph TB
    subgraph "eNB"
        ENB_NET["MmWaveEnbNetDevice"]
        ENB_RRC["LteEnbRrc"]
        ENB_PHY["MmWaveEnbPhy"]
        ENB_MAC["MmWaveEnbMac"]
    end
    
    subgraph "UE"
        UE_NET["MmWaveUeNetDevice"]
        UE_RRC["LteUeRrc"]
        UE_PHY["MmWaveUePhy"]
        UE_MAC["MmWaveUeMac"]
    end
    
    ENB_RRC <--> UE_RRC
    ENB_MAC <--> UE_MAC
    ENB_PHY <--> UE_PHY
    
    ENB_NET --> ENB_RRC
    ENB_NET --> ENB_MAC
    ENB_NET --> ENB_PHY
    
    UE_NET --> UE_RRC
    UE_NET --> UE_MAC
    UE_NET --> UE_PHY
    
    UE_NET -.-> ENB_NET
```

The UE Net Device maintains a reference to its target eNB Net Device using the `m_targetEnb` member variable, which facilitates communication between UE and eNB.

Sources: [src/mmwave/model/mmwave-ue-net-device.cc:243-254](), [src/mmwave/model/mmwave-enb-net-device.h:63-113]()

## Access Methods

The eNB Net Device provides accessor methods for its components:

| Method | Return Type | Description |
|--------|-------------|-------------|
| GetPhy() | Ptr\<MmWaveEnbPhy\> | Returns the PHY layer of the primary component carrier |
| GetPhy(uint8_t index) | Ptr\<MmWaveEnbPhy\> | Returns the PHY layer of the specified component carrier |
| GetMac() | Ptr\<MmWaveEnbMac\> | Returns the MAC layer of the primary component carrier |
| GetMac(uint8_t index) | Ptr\<MmWaveEnbMac\> | Returns the MAC layer of the specified component carrier |
| GetRrc() | Ptr\<LteEnbRrc\> | Returns the RRC layer |
| GetCellId() | uint16_t | Returns the cell ID |
| HasCellId(uint16_t cellId) | bool | Checks if any component carrier has the specified cell ID |

Sources: [src/mmwave/model/mmwave-enb-net-device.cc:140-171](), [src/mmwave/model/mmwave-enb-net-device.cc:187-209]()

## Resource Cleanup

When the eNB Net Device is no longer needed, the `DoDispose` method properly cleans up resources:

```mermaid
sequenceDiagram
    participant ENB as MmWaveEnbNetDevice
    participant RRC as LteEnbRrc
    participant CCM as ComponentCarrierManager
    participant CC as ComponentCarriers
    participant Base as MmWaveNetDevice
    
    ENB->>RRC: Dispose()
    ENB->>ENB: m_rrc = 0
    
    ENB->>CCM: Dispose()
    ENB->>ENB: m_componentCarrierManager = 0
    
    loop for each component carrier
        ENB->>CC: Dispose()
        ENB->>ENB: m_ccMap[i] = 0
    end
    
    ENB->>Base: DoDispose()
```

Sources: [src/mmwave/model/mmwave-enb-net-device.cc:119-138]()

## Integration with MmWave Module

The eNB Net Device is a critical component in the overall mmWave architecture:

```mermaid
graph TD
    subgraph "Helper Classes"
        Helper["MmWaveHelper"]
        EpcHelper["MmWavePointToPointEpcHelper"]
    end
    
    subgraph "Network Devices"
        EnbNetDev["MmWaveEnbNetDevice"]
        UeNetDev["MmWaveUeNetDevice"]
        McUeNetDev["McUeNetDevice"]
    end
    
    subgraph "Protocol Stack Components"
        RRC["LteEnbRrc"]
        PHY["MmWaveEnbPhy"]
        MAC["MmWaveEnbMac"]
        SCHED["MmWaveScheduler"]
        CCManager["LteEnbComponentCarrierManager"]
    end
    
    subgraph "Channel"
        ChannelModel["ThreeGppChannelModel"]
        Spectrum["MmWaveSpectrumPhy"]
    end
    
    Helper --> EnbNetDev
    Helper --> UeNetDev
    Helper --> McUeNetDev
    Helper --> ChannelModel
    
    EnbNetDev --> RRC
    EnbNetDev --> PHY
    EnbNetDev --> MAC
    EnbNetDev --> CCManager
    
    MAC --> SCHED
    PHY --> Spectrum
    Spectrum --> ChannelModel
    
    UeNetDev -.-> EnbNetDev
    McUeNetDev -.-> EnbNetDev
```

Sources: [src/mmwave/model/mmwave-enb-net-device.h:63-113](), [src/mmwave/model/mmwave-ue-net-device.cc:243-254](), [src/mmwave/model/mc-ue-net-device.cc:621-630]()

## Usage Example

The eNB Net Device is typically created and configured by the `MmWaveHelper` class. A simplified example of how it is used in a simulation would be:

1. Create an instance of `MmWaveHelper`
2. Create nodes for eNB and UE
3. Install eNB devices on eNB nodes
4. Install UE devices on UE nodes
5. Attach UEs to eNBs

The eNB Net Device uses the configured cell ID to identify itself in the network, and the component carrier map to manage its spectrum resources.

Sources: [src/mmwave/model/mmwave-enb-net-device.cc:154-171](), [src/mmwave/model/mmwave-enb-net-device.cc:222-262]()

---

# Page: Multi-Connectivity UE

# Multi-Connectivity UE

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [src/lte/model/lte-rrc-protocol-ideal.cc](src/lte/model/lte-rrc-protocol-ideal.cc)
- [src/mmwave/examples/mc-twoenbs-ipv6.cc](src/mmwave/examples/mc-twoenbs-ipv6.cc)
- [src/mmwave/examples/mc-twoenbs.cc](src/mmwave/examples/mc-twoenbs.cc)
- [src/mmwave/model/mc-ue-net-device.cc](src/mmwave/model/mc-ue-net-device.cc)
- [src/mmwave/model/mc-ue-net-device.h](src/mmwave/model/mc-ue-net-device.h)
- [src/mmwave/model/mmwave-enb-net-device.cc](src/mmwave/model/mmwave-enb-net-device.cc)
- [src/mmwave/model/mmwave-enb-net-device.h](src/mmwave/model/mmwave-enb-net-device.h)
- [src/mmwave/model/mmwave-net-device.cc](src/mmwave/model/mmwave-net-device.cc)
- [src/mmwave/model/mmwave-net-device.h](src/mmwave/model/mmwave-net-device.h)
- [src/mmwave/model/mmwave-rrc-protocol-ideal.cc](src/mmwave/model/mmwave-rrc-protocol-ideal.cc)
- [src/mmwave/model/mmwave-ue-net-device.cc](src/mmwave/model/mmwave-ue-net-device.cc)
- [src/mmwave/model/mmwave-ue-net-device.h](src/mmwave/model/mmwave-ue-net-device.h)

</details>



## Overview

The Multi-Connectivity User Equipment (UE) provides dual connectivity capabilities to enable a UE to simultaneously connect to both LTE and mmWave networks in ns3-mmwave. This implementation allows for seamless switching between different radio access technologies and enhances reliability by maintaining multiple active connections.

The McUeNetDevice (Multi-Connectivity UE NetDevice) extends the standard NetDevice class in NS-3 to support connections to both LTE and mmWave base stations, allowing for more robust communications in scenarios where mmWave links may be unstable due to blockage or mobility.

For information about the standard mmWave UE without multi-connectivity features, see [MmWave UE Net Device](#7.1).

Sources: [src/mmwave/model/mc-ue-net-device.h:65-66](). [src/mmwave/model/mc-ue-net-device.cc:46-47]()

## Architecture

### Component Structure

```mermaid
classDiagram
    class NetDevice {
        <<NS-3 base class>>
    }
    
    class McUeNetDevice {
        -Mac64Address m_macaddress
        -Ptr~Node~ m_node
        -uint16_t m_mtu
        -bool m_linkUp
        -Ptr~LteEnbNetDevice~ m_lteTargetEnb
        -Ptr~MmWaveEnbNetDevice~ m_mmWaveTargetEnb
        -Ptr~LteUeRrc~ m_lteRrc
        -Ptr~LteUeRrc~ m_mmWaveRrc
        -Ptr~EpcUeNas~ m_nas
        -uint64_t m_imsi
        +bool DoSend()
        +Receive()
        +GetLteRrc()
        +GetMmWaveRrc()
        +GetNas()
        +GetLteTargetEnb()
        +GetMmWaveTargetEnb()
    }
    
    class MmWaveUeNetDevice {
        -Ptr~MmWaveEnbNetDevice~ m_targetEnb
        -Ptr~LteUeRrc~ m_rrc
        -Ptr~EpcUeNas~ m_nas
        +GetPhy()
        +GetMac()
        +GetRrc()
    }
    
    class LteUeNetDevice {
        -Ptr~LteEnbNetDevice~ m_targetEnb
        -Ptr~LteUeRrc~ m_rrc
        -Ptr~EpcUeNas~ m_nas
        +GetPhy()
        +GetMac()
        +GetRrc()
    }
    
    NetDevice <|-- McUeNetDevice
    NetDevice <|-- MmWaveUeNetDevice
    NetDevice <|-- LteUeNetDevice
```

Sources: [src/mmwave/model/mc-ue-net-device.h:65-276](). [src/mmwave/model/mmwave-ue-net-device.h:63-113]()

### McUeNetDevice Internals

```mermaid
graph TB
    subgraph "McUeNetDevice"
        NAS["EpcUeNas"] 
        LtePHY["LteUePhy"]
        LteMAC["LteueMac"]
        LteRRC["LteUeRrc"]
        LteCCM["LteUeComponentCarrierManager"]
        
        MmWPHY["MmWaveUePhy"]
        MmWMAC["MmWaveUeMac"]
        MmWRRC["MmWaveRrc (LteUeRrc)"]
        MmWCCM["MmWaveComponentCarrierManager"]
    end
    
    subgraph "LTE Network"
        LteENB["LteEnbNetDevice"]
    end
    
    subgraph "mmWave Network"
        MmWENB["MmWaveEnbNetDevice"]
    end
    
    NAS <--> LteRRC
    NAS <--> MmWRRC
    
    LteRRC <--> LteCCM
    LteRRC <--> LtePHY
    LteRRC <--> LteMAC
    
    MmWRRC <--> MmWCCM
    MmWRRC <--> MmWPHY
    MmWRRC <--> MmWMAC
    
    LteRRC <--> LteENB
    MmWRRC <--> MmWENB
    
    LteCCM -.-> LtePHY
    LteCCM -.-> LteMAC
    
    MmWCCM -.-> MmWPHY
    MmWCCM -.-> MmWMAC
```

Sources: [src/mmwave/model/mc-ue-net-device.h:253-267](). [src/mmwave/model/mc-ue-net-device.cc:147-205]()

## Key Classes and Components

The Multi-Connectivity UE architecture consists of the following key components:

| Component | Description | Role |
|-----------|-------------|------|
| `McUeNetDevice` | Main class that implements the multi-connectivity UE | Manages both LTE and mmWave interfaces, handles routing between them |
| `EpcUeNas` | Non-access stratum | Handles IP-level connectivity and provides common NAS for both RATs |
| `LteUeRrc` | LTE Radio Resource Control | Manages radio resources for LTE connection |
| `LteUeComponentCarrierManager` | LTE Component Carrier Manager | Manages multiple carriers in LTE |
| `MmWaveComponentCarrierUe` | mmWave Component Carrier | Manages mmWave carriers |
| `MmWaveUePhy` | mmWave Physical layer | Handles physical layer operations for mmWave |
| `MmWaveUeMac` | mmWave MAC layer | Handles medium access control for mmWave |

Sources: [src/mmwave/model/mc-ue-net-device.h:235-275](). [src/mmwave/model/mc-ue-net-device.cc:133-142]()

### Inheritance and Relationship with Other Devices

Unlike the regular `MmWaveUeNetDevice` which inherits from `MmWaveNetDevice`, the `McUeNetDevice` inherits directly from the NS-3 `NetDevice` class. This design allows it to independently implement features for both LTE and mmWave technologies rather than extending one of them.

The `McUeNetDevice` doesn't inherit from either LTE or mmWave UE devices, but instead contains both of their functionalities, allowing for true multi-connectivity.

Sources: [src/mmwave/model/mc-ue-net-device.h:65](). [src/mmwave/model/mmwave-ue-net-device.h:63]()

## Initialization and Operation

### Initialization Process

```mermaid
sequenceDiagram
    participant S as Simulation
    participant MC as McUeNetDevice
    participant LRRC as LteUeRrc
    participant MRRC as MmWaveRrc
    participant NAS as EpcUeNas
    
    S->>MC: Create()
    S->>MC: SetNode()
    S->>MC: SetCcMap() for LTE and mmWave
    S->>MC: Set NAS, RRCs, CCMs
    MC->>MC: DoInitialize()
    MC->>MC: m_isConstructed = true
    MC->>MC: UpdateConfig()
    MC->>NAS: SetImsi()
    MC->>LRRC: SetImsi()
    MC->>MRRC: SetImsi()
    MC->>NAS: SetCsgId()
    MC->>MC: Initialize component carriers
    MC->>LRRC: Initialize()
    MC->>MRRC: Initialize()
```

Sources: [src/mmwave/model/mc-ue-net-device.cc:148-175](). [src/mmwave/model/mc-ue-net-device.cc:436-456]()

### Packet Flow

1. **Downlink Path**:
   - Packets arrive at the UE through either the LTE or mmWave interface
   - The `Receive()` method processes incoming packets
   - IP packets are forwarded to the appropriate upper layer protocol

2. **Uplink Path**:
   - Applications send packets via the `Send()` method
   - `DoSend()` routes the packet to the NAS
   - NAS determines the appropriate technology (LTE or mmWave) to use
   - The packet is then transmitted using the selected technology

Sources: [src/mmwave/model/mc-ue-net-device.cc:391-410](). [src/mmwave/model/mc-ue-net-device.cc:658-666]()

## Multi-Connectivity Features

### Dual Connectivity

The McUeNetDevice supports true dual connectivity by maintaining simultaneous connections to both LTE and mmWave networks. This is accomplished through:

1. Maintaining separate RRC instances for LTE and mmWave
2. Managing separate component carriers for each technology
3. Supporting separate target eNBs for each technology
4. Using a common NAS layer to provide a unified interface to upper layers

Dual connectivity enhances both reliability and throughput by allowing the UE to utilize both radio access technologies simultaneously.

Sources: [src/mmwave/model/mc-ue-net-device.h:253-267](). [src/mmwave/examples/mc-twoenbs.cc:46-51]()

### Handover Support

The Multi-Connectivity UE supports various handover modes between mmWave cells while maintaining LTE connectivity:

| Handover Mode | Description |
|---------------|-------------|
| THRESHOLD | Standard threshold-based handover |
| FIXED_TTT | Fixed Time-To-Trigger handover |
| DYNAMIC_TTT | Dynamic Time-To-Trigger handover |

These handover mechanisms are particularly important for mmWave networks due to the high susceptibility to blockage and the need for rapid handovers to maintain connectivity.

Sources: [src/mmwave/examples/mc-twoenbs.cc:493-507]()

### RRC Protocol Implementation

The dual connectivity implementation relies on an ideal RRC protocol to coordinate between the UE and eNBs:

```mermaid
graph TD
    subgraph "UE Side"
        UeRRC["LteUeRrc"]
        MmWUeRRC["MmWaveRrc (LteUeRrc)"]
        UeRRCProt["MmWaveUeRrcProtocolIdeal"]
    end
    
    subgraph "Network Side"
        EnbRRC["LteEnbRrc"]
        MmWEnbRRC["MmWaveEnbRrc (LteEnbRrc)"]
        EnbRRCProt["MmWaveEnbRrcProtocolIdeal"]
    end
    
    UeRRC <--> UeRRCProt
    MmWUeRRC <--> UeRRCProt
    UeRRCProt <--> EnbRRCProt
    EnbRRCProt <--> EnbRRC
    EnbRRCProt <--> MmWEnbRRC
```

The RRC protocol enables important signaling functions including:
- Connection establishment
- Handover messaging
- Measurement reporting
- Secondary cell connection notifications

Sources: [src/mmwave/model/mmwave-rrc-protocol-ideal.cc:60-67](). [src/mmwave/model/mmwave-rrc-protocol-ideal.cc:192-201]()

## Simulation Example

The following example from `mc-twoenbs.cc` demonstrates the use of McUeNetDevice in a simulation scenario:

```mermaid
graph LR
    UE["UE with McUeNetDevice"]
    LTE["LTE eNB"]
    mmW1["mmWave eNB 1"]
    mmW2["mmWave eNB 2"]
    RH["Remote Host"]
    PGW["PGW/SGW"]
    
    UE <--> LTE
    UE <--> mmW1
    UE -.-> mmW2
    LTE <--> PGW
    mmW1 <--> PGW
    mmW2 <--> PGW
    PGW <--> RH
    
    style UE fill:white
    style LTE fill:white
    style mmW1 fill:white
    style mmW2 fill:white
    style RH fill:white
    style PGW fill:white
```

In this example:
1. One UE is equipped with multi-connectivity capabilities
2. The UE initially connects to both LTE and mmWave eNB 1
3. As the UE moves, it performs handovers between mmWave eNBs
4. The LTE connection is maintained as a reliable anchor

The simulation demonstrates the ability of the UE to maintain connectivity through multiple handovers, as it would in real-world deployment scenarios.

Sources: [src/mmwave/examples/mc-twoenbs.cc:44-51](). [src/mmwave/examples/mc-twoenbs.cc:660-683]()

## Implementation Details

### UpLink Control Selection

The McUeNetDevice can be configured to always use LTE for uplink signaling by setting the `lteUplink` flag. This is useful in scenarios where the mmWave link might be unstable:

```cpp
Config::SetDefault("ns3::McUePdcp::LteUplink", BooleanValue(lteUplink));
```

This configuration is set in the `McUePdcp` class and affects how packets are routed on the uplink path.

Sources: [src/mmwave/examples/mc-twoenbs.cc:525-526]()

### Component Carrier Management

Both the LTE and mmWave interfaces in the McUeNetDevice support component carrier aggregation:

1. LTE Component Carriers:
   - Managed by `LteUeComponentCarrierManager`
   - Stored in `m_lteCcMap`

2. mmWave Component Carriers:
   - Managed by `LteUeComponentCarrierManager` (reused for mmWave)
   - Stored in `m_mmWaveCcMap`

The component carrier managers handle the allocation of radio resources across multiple carriers for each technology.

Sources: [src/mmwave/model/mc-ue-net-device.h:106-123](). [src/mmwave/model/mc-ue-net-device.cc:158-166]()

### Antenna Configuration

The McUeNetDevice supports configurable antenna arrays for mmWave interfaces:

```cpp
void SetAntennaNum(uint16_t antennaNum);
uint16_t GetAntennaNum() const;
Ptr<PhasedArrayModel> GetAntenna(uint8_t ccId) const;
```

These methods allow simulation scenarios to specify the number of antenna elements and access the antenna model for beamforming purposes.

Sources: [src/mmwave/model/mc-ue-net-device.h:211-220](). [src/mmwave/model/mc-ue-net-device.cc:644-673]()

## Usage in Simulation Scripts

The McUeNetDevice is typically used in simulation scripts as follows:

1. Create nodes for UE, LTE eNB, and mmWave eNBs
2. Install mobility models
3. Create and configure helpers (MmWaveHelper, EpcHelper)
4. Install the multi-connectivity device:
   ```cpp
   NetDeviceContainer mcUeDevs = mmwaveHelper->InstallMcUeDevice(ueNodes);
   ```
5. Set up the internet stack and IP addresses
6. Attach the UE to both LTE and mmWave eNBs:
   ```cpp
   mmwaveHelper->AttachToClosestEnb(mcUeDevs, mmWaveEnbDevs, lteEnbDevs);
   ```
7. Install and configure applications
8. Configure UE movement for handover scenarios
9. Run the simulation

Sources: [src/mmwave/examples/mc-twoenbs.cc:594-616](). [src/mmwave/examples/mc-twoenbs.cc:662-683]()

## Summary

The Multi-Connectivity UE implementation in the ns3-mmwave module enables realistic simulation of dual-connectivity scenarios where UEs can maintain simultaneous connections to both LTE and mmWave networks. This feature is crucial for evaluating the performance of mmWave networks in real-world conditions where maintaining reliable connectivity is challenging due to the highly directional and blockage-sensitive nature of mmWave links.

By providing both LTE and mmWave connectivity, the McUeNetDevice enables robust communications with high throughput from mmWave when conditions are favorable, while maintaining reliable control signaling and basic connectivity through LTE when mmWave links are temporarily unavailable.

---

# Page: Channel Models

# Channel Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mmwave/helper/mmwave-helper.cc](src/mmwave/helper/mmwave-helper.cc)
- [src/mmwave/helper/mmwave-helper.h](src/mmwave/helper/mmwave-helper.h)
- [src/mmwave/model/mmwave-enb-phy.h](src/mmwave/model/mmwave-enb-phy.h)
- [src/mmwave/model/mmwave-propagation-loss-model.cc](src/mmwave/model/mmwave-propagation-loss-model.cc)
- [src/mmwave/model/mmwave-propagation-loss-model.h](src/mmwave/model/mmwave-propagation-loss-model.h)
- [src/mmwave/model/mmwave-spectrum-phy.cc](src/mmwave/model/mmwave-spectrum-phy.cc)
- [src/mmwave/model/mmwave-spectrum-phy.h](src/mmwave/model/mmwave-spectrum-phy.h)

</details>



This document describes the channel models used in the ns3-mmwave module for simulating millimeter wave propagation. The module provides several channel model implementations to accurately simulate the unique propagation characteristics of mmWave frequencies, including high path loss, atmospheric absorption, and blockage effects. For information about physical layer implementation details, see [PHY Layer](#3).

## Overview

Channel models in ns3-mmwave simulate how the wireless signal propagates through the environment between transmitters and receivers. These models are crucial for obtaining realistic simulation results as they capture the unique characteristics of mmWave propagation, including:

- High path loss and atmospheric absorption
- Sensitivity to blockage (buildings, human body, etc.)
- Different behavior in Line-of-Sight (LOS) vs Non-Line-of-Sight (NLOS) conditions
- Frequency-dependent propagation characteristics
- Spatial and temporal channel correlation

The channel models are integrated with the physical layer and are used to calculate the signal power, interference, and signal-to-noise ratio (SINR) that determine the performance of the mmWave link.

Sources: [src/mmwave/helper/mmwave-helper.cc:338-444](), [src/mmwave/model/mmwave-spectrum-phy.cc:199-240]()

## Channel Model Architecture

The ns3-mmwave module has a flexible architecture that allows different channel model components to be combined to create a complete channel model. The overall architecture can be visualized as follows:

```mermaid
graph TB
    subgraph "Channel Model Components"
        CCM["ChannelConditionModel"]
        PLM["PropagationLossModel"]
        SPLM["SpectrumPropagationLossModel"]
    end
    
    subgraph "Channel"
        MSC["MultiModelSpectrumChannel"]
    end
    
    subgraph "Physical Layer"
        MMSP["MmWaveSpectrumPhy"]
        MMEP["MmWaveEnbPhy"]
        MMUP["MmWaveUePhy"]
    end
    
    subgraph "Configuration"
        MMH["MmWaveHelper"]
    end
    
    MMH -->|"SetChannelConditionModelType()"| CCM
    MMH -->|"SetPathlossModelType()"| PLM
    MMH -->|"SetChannelModelType()"| SPLM
    
    CCM -.->|"Provides channel\ncondition info"| PLM
    PLM -->|"AddPropagationLossModel()"| MSC
    SPLM -->|"AddSpectrumPropagationLossModel() or\nAddPhasedArraySpectrumPropagationLossModel()"| MSC
    
    MSC -->|"SetChannel()"| MMSP
    MMSP -->|"Part of"| MMEP
    MMSP -->|"Part of"| MMUP
```

Sources: [src/mmwave/helper/mmwave-helper.cc:338-444](), [src/mmwave/helper/mmwave-helper.h:401-415]()

## Channel Model Types

The ns3-mmwave module supports several types of channel models:

### Propagation Loss Models

These models calculate the path loss based on distance and other factors. The base class is `PropagationLossModel`, and there are specific implementations for mmWave, such as `MmWavePropagationLossModel`.

The `MmWavePropagationLossModel` implements path loss calculations based on the following formula:

PL(dB) = α + β × 10 × log10(d) + ξ

Where:
- PL is the path loss in dB
- d is the distance in meters
- α and β are frequency-dependent parameters
- ξ is a random variable representing shadowing (ξ ~ N(0, σ²))

This model supports different channel scenarios (LOS, NLOS, outage) with different parameter values for each scenario.

### Spectrum Propagation Loss Models

These models operate on the spectrum level and can incorporate frequency-dependent effects. The base class is `SpectrumPropagationLossModel`, and there are specific implementations for mmWave, such as `ThreeGppSpectrumPropagationLossModel`.

### Channel Condition Models

These models determine the condition of the channel (LOS, NLOS, or outage) based on the propagation environment. The base class is `ChannelConditionModel`.

```mermaid
classDiagram
    class PropagationLossModel {
        +DoCalcRxPower()
        +DoAssignStreams()
    }
    
    class MmWavePropagationLossModel {
        -m_lambda: double
        -m_frequency: double
        -m_minLoss: double
        -m_channelScenarioMap: map
        +DoCalcRxPower()
        +SetConfigurationParameters()
        +GetFrequency()
        +SetMinLoss()
        +GetMinLoss()
    }
    
    class SpectrumPropagationLossModel {
        +DoCalcRxPowerSpectralDensity()
    }
    
    class ThreeGppSpectrumPropagationLossModel {
        +DoCalcRxPowerSpectralDensity()
        +SetChannelModelAttribute()
    }
    
    class ChannelConditionModel {
        +GetChannelCondition()
    }
    
    PropagationLossModel <|-- MmWavePropagationLossModel
    SpectrumPropagationLossModel <|-- ThreeGppSpectrumPropagationLossModel
```

Sources: [src/mmwave/model/mmwave-propagation-loss-model.h:54-103](), [src/mmwave/model/mmwave-propagation-loss-model.cc:53-276]()

## Channel Scenario Handling

The `MmWavePropagationLossModel` handles different channel scenarios as follows:

| Scenario | Description | Parameters (28 GHz) | Parameters (73 GHz) |
|----------|-------------|---------------------|---------------------|
| LOS      | Line of Sight | α = 61.4, β = 2, σ = 5.8 | α = 69.8, β = 2, σ = 5.8 |
| NLOS     | Non-Line of Sight | α = 72.0, β = 2.92, σ = 8.7 | α = 82.7, β = 2.69, σ = 7.7 |
| Outage   | Complete blockage | High loss (500 dB) | High loss (500 dB) |

The probability of each scenario depends on the distance between transmitter and receiver:
- Outage probability: P_Out = max(0, 1 - exp((-aOut × d) + bOut))
- LOS probability: P_LOS = (1 - P_Out) × exp(-aLos × d)
- NLOS probability: P_NLOS = 1 - P_Out - P_LOS

Where aOut = 0.0334, bOut = 5.2, and aLos = 0.0149.

Sources: [src/mmwave/model/mmwave-propagation-loss-model.cc:100-251]()

## 3GPP Channel Model

The ns3-mmwave module also supports the 3GPP channel model through the `ThreeGppSpectrumPropagationLossModel` class. This is a more sophisticated model that includes:

- Detailed path loss modeling
- Fast fading
- Spatial correlation
- Beamforming effects

This model requires special handling in the channel initialization:

```mermaid
graph TD
    A["MmWaveHelper::MmWaveChannelModelInitialization()"] -->|"if model type is ThreeGppSpectrumPropagationLossModel"| B["Create ThreeGppSpectrumPropagationLossModel"]
    B --> C["Set frequency attribute"]
    C --> D["Get or create ChannelConditionModel"]
    D --> E["Set ChannelConditionModel attribute"]
    E --> F["Add to MultiModelSpectrumChannel"]
```

Sources: [src/mmwave/helper/mmwave-helper.cc:394-425]()

## Configuring Channel Models

Channel models are configured using the `MmWaveHelper` class. Here are the key methods for configuring channel models:

1. `SetChannelConditionModelType(std::string type)`: Sets the type of channel condition model to use.
2. `SetPathlossModelType(std::string type)`: Sets the type of propagation loss model to use.
3. `SetChannelModelType(std::string type)`: Sets the type of spectrum propagation loss model to use.
4. `SetChannelModelAttribute(std::string name, const AttributeValue& value)`: Sets specific attributes for the channel model.

Example configuration code:

```cpp
// Create a MmWaveHelper instance
Ptr<MmWaveHelper> mmwaveHelper = CreateObject<MmWaveHelper>();

// Configure channel models
mmwaveHelper->SetChannelConditionModelType("ns3::ThreeGppChannelConditionModel");
mmwaveHelper->SetPathlossModelType("ns3::ThreeGppUmaPropagationLossModel");
mmwaveHelper->SetChannelModelType("ns3::ThreeGppSpectrumPropagationLossModel");

// Set specific channel model attributes
mmwaveHelper->SetChannelModelAttribute("Frequency", DoubleValue(28e9));
mmwaveHelper->SetChannelModelAttribute("Scenario", StringValue("UMa"));
```

The default channel model configuration is defined in the `MmWaveHelper` constructor and `GetTypeId()` method:

```cpp
// Default channel model is ThreeGppUmaPropagationLossModel
.AddAttribute("PathlossModel",
              "The type of path-loss model to be used. "
              "The allowed values for this attributes are the type names "
              "of any class inheriting from ns3::PropagationLossModel.",
              StringValue("ns3::ThreeGppUmaPropagationLossModel"),
              MakeStringAccessor(&MmWaveHelper::SetPathlossModelType),
              MakeStringChecker())
// Default spectrum model is ThreeGppSpectrumPropagationLossModel
.AddAttribute("ChannelModel",
              "The type of MIMO channel model to be used. "
              "The allowed values for this attributes are the type names "
              "of any class inheriting from ns3::SpectrumPropagationLossModel.",
              StringValue("ns3::ThreeGppSpectrumPropagationLossModel"),
              MakeStringAccessor(&MmWaveHelper::SetChannelModelType),
              MakeStringChecker())
```

Sources: [src/mmwave/helper/mmwave-helper.cc:121-139](), [src/mmwave/helper/mmwave-helper.cc:531-572]()

## Channel Initialization Process

The channel models are initialized during the initialization of the MmWaveHelper class. The following diagram shows the initialization process:

```mermaid
sequenceDiagram
    participant App as Application
    participant MMH as MmWaveHelper
    participant MSC as MultiModelSpectrumChannel
    participant CCM as ChannelConditionModel
    participant PLM as PropagationLossModel
    participant SPLM as SpectrumPropagationLossModel
    
    App->>MMH: SetChannelConditionModelType()
    App->>MMH: SetPathlossModelType()
    App->>MMH: SetChannelModelType()
    App->>MMH: DoInitialize()
    MMH->>MMH: MmWaveChannelModelInitialization()
    
    loop For each component carrier
        MMH->>MSC: Create()
        
        opt If channel condition model type is set
            MMH->>CCM: Create()
        end
        
        opt If pathloss model type is set
            MMH->>PLM: Create()
            MMH->>PLM: SetAttributeFailSafe("Frequency", centerFrequency)
            
            opt If channel condition model exists
                MMH->>PLM: SetAttributeFailSafe("ChannelConditionModel", ccm)
            end
            
            MMH->>MSC: AddPropagationLossModel(plm)
        end
        
        opt If spectrum propagation loss model type is set
            alt If model is ThreeGppSpectrumPropagationLossModel
                MMH->>SPLM: Create()
                MMH->>SPLM: SetChannelModelAttribute("Frequency", centerFrequency)
                
                opt If channel condition model exists
                    MMH->>SPLM: SetChannelModelAttribute("ChannelConditionModel", ccm)
                end
                
                MMH->>MSC: AddPhasedArraySpectrumPropagationLossModel(splm)
            else
                MMH->>SPLM: Create()
                MMH->>SPLM: SetAttributeFailSafe("Frequency", centerFrequency)
                MMH->>MSC: AddSpectrumPropagationLossModel(splm)
            end
        end
    end
```

Sources: [src/mmwave/helper/mmwave-helper.cc:338-444]()

## Integration with Physical Layer

The channel models interact with the physical layer components, particularly the `MmWaveSpectrumPhy` class. Key interactions include:

1. The `MmWaveSpectrumPhy` class calls channel model methods to calculate received power and interference.
2. Signal propagation and reception are handled through the spectrum channel.
3. Beamforming is integrated with channel models to account for directional transmissions.

```mermaid
graph TB
    subgraph "Signal Flow"
        A["Transmitter\n(MmWaveEnbPhy/MmWaveUePhy)"]
        B["MmWaveSpectrumPhy\n(Tx side)"]
        C["MultiModelSpectrumChannel"]
        D["Channel Models"]
        E["MmWaveSpectrumPhy\n(Rx side)"]
        F["Receiver\n(MmWaveEnbPhy/MmWaveUePhy)"]
        
        A -->|"Generate signal"| B
        B -->|"StartTx()"| C
        C -->|"Calculate propagation\neffects"| D
        D -->|"Apply path loss,\nfading, etc."| E
        E -->|"StartRx()"| F
        F -->|"Process received\nsignal"| F
    end
```

Integration with beamforming:

```mermaid
graph TB
    subgraph "Beamforming Integration"
        A["MmWaveSpectrumPhy"]
        B["MmWaveBeamformingModel"]
        C["PhasedArrayModel"]
        D["ChannelModel\n(e.g., ThreeGppChannelModel)"]
        E["ThreeGppSpectrumPropagationLossModel"]
        
        A -->|"SetBeamformingModel()"| B
        A -->|"ConfigureBeamforming()"| B
        B -->|"Uses"| C
        B -->|"Uses"| D
        D -->|"Provides channel\nstate information"| E
        E -->|"Calculates received\npower with beamforming"| A
    end
```

Sources: [src/mmwave/model/mmwave-spectrum-phy.cc:227-240](), [src/mmwave/model/mmwave-spectrum-phy.cc:316-336]()

## Conclusion

The ns3-mmwave module provides a comprehensive framework for modeling mmWave channels with various levels of detail and complexity. The channel models capture the unique characteristics of mmWave propagation, including high path loss, sensitivity to blockage, and different behavior in LOS vs NLOS conditions.

The modular architecture allows researchers to choose the appropriate models for their specific scenarios or develop new models that integrate with the existing framework. The integration of channel models with the physical layer and beamforming capabilities enables realistic simulation of mmWave systems.

Sources: [src/mmwave/helper/mmwave-helper.cc:338-444](), [src/mmwave/model/mmwave-propagation-loss-model.cc:53-276]()

---

# Page: 3GPP Channel Model

# 3GPP Channel Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mmwave/helper/mmwave-helper.cc](src/mmwave/helper/mmwave-helper.cc)
- [src/mmwave/helper/mmwave-helper.h](src/mmwave/helper/mmwave-helper.h)
- [src/mmwave/model/mmwave-enb-phy.h](src/mmwave/model/mmwave-enb-phy.h)
- [src/mmwave/model/mmwave-spectrum-phy.cc](src/mmwave/model/mmwave-spectrum-phy.cc)
- [src/mmwave/model/mmwave-spectrum-phy.h](src/mmwave/model/mmwave-spectrum-phy.h)

</details>



## Purpose and Scope

This document describes the 3GPP channel model implementation in the ns3-mmwave module. The 3GPP channel model provides a standardized approach to modeling radio wave propagation for millimeter wave frequencies (30-300 GHz) according to 3GPP TR 38.901 specifications. This model is essential for accurate simulation of mmWave communications as it captures unique propagation characteristics including higher path loss, increased sensitivity to blockage, and complex multipath behavior.

For information about beamforming techniques that work closely with this channel model, see [Beamforming](#3.4).

## Model Architecture

The 3GPP channel model in ns3-mmwave consists of several interacting components that work together to simulate realistic mmWave propagation:

```mermaid
graph TB
    subgraph "Channel Model Components"
        CCM["ChannelConditionModel"]
        PLM["PropagationLossModel<br>(ThreeGppPropagationLossModel)"]
        SPLM["SpectrumPropagationLossModel<br>(ThreeGppSpectrumPropagationLossModel)"]
    end
    
    subgraph "Helper Class"
        MH["MmWaveHelper"]
    end
    
    subgraph "Channel"
        SC["SpectrumChannel"]
    end
    
    subgraph "Physical Layer"
        MSP["MmWaveSpectrumPhy"]
        BF["BeamformingModel"]
    end
    
    MH -->|"configures"| CCM
    MH -->|"configures"| PLM
    MH -->|"configures"| SPLM
    
    CCM -->|"provides condition to"| PLM
    CCM -->|"provides condition to"| SPLM
    
    SC -->|"uses"| SPLM
    SC -->|"uses"| PLM
    
    MSP -->|"uses"| SC
    MSP -->|"configures"| BF
    
    SPLM <-->|"interacts with"| BF
```

The initialization and configuration of these components happen in the MmWaveHelper class, which provides methods to set model types and attributes.

Sources: [src/mmwave/helper/mmwave-helper.cc:339-444](), [src/mmwave/helper/mmwave-helper.h:398-414]()

## Component Description

### Channel Condition Model

The channel condition model determines whether a link between transmitter and receiver is in Line-of-Sight (LOS) or Non-Line-of-Sight (NLOS) condition. This determination is crucial for mmWave communications which are particularly sensitive to blockage.

Key functionality:
- Calculates LOS probability based on environment type, distance, and heights
- Determines channel condition (LOS/NLOS) for each transmitter-receiver pair
- Used by both propagation loss model and spectrum propagation loss model

Configuration in MmWaveHelper:

```cpp
helper.SetChannelConditionModelType("ns3::ThreeGppChannelConditionModel");
```

Sources: [src/mmwave/helper/mmwave-helper.cc:531-540]()

### Propagation Loss Model

The propagation loss model calculates the path loss and shadowing based on 3GPP specifications. Different formulas are used depending on the environment scenario and LOS/NLOS condition.

Key functionality:
- Calculates path loss based on frequency, distance, and environment
- Applies shadowing with spatial consistency
- Uses channel condition model to determine which formula to use

Default configuration in MmWaveHelper:

```cpp
helper.SetPathlossModelType("ns3::ThreeGppUmaPropagationLossModel");
```

Sources: [src/mmwave/helper/mmwave-helper.cc:126-131](), [src/mmwave/helper/mmwave-helper.cc:543-552]()

### Spectrum Propagation Loss Model

The ThreeGppSpectrumPropagationLossModel implements frequency-selective fading effects. It calculates the channel matrix between transmitter and receiver antennas, accounting for multipath components.

Key functionality:
- Generates channel matrices with multiple paths, each with delay, angle, and power
- Supports spatial consistency as users move
- Integrates with beamforming for directional communication
- Handles phased antenna arrays

Default configuration in MmWaveHelper:

```cpp
helper.SetChannelModelType("ns3::ThreeGppSpectrumPropagationLossModel");
```

Sources: [src/mmwave/helper/mmwave-helper.cc:134-139](), [src/mmwave/helper/mmwave-helper.cc:564-573]()

## Model Initialization

The 3GPP channel model is initialized in the MmWaveChannelModelInitialization method of the MmWaveHelper class. The initialization process follows this sequence:

```mermaid
sequenceDiagram
    participant MH as MmWaveHelper
    participant CC as ComponentCarrier
    participant SC as SpectrumChannel
    participant CCM as ChannelConditionModel
    participant PLM as PropagationLossModel
    participant SPLM as SpectrumPropagationLossModel
    
    MH->>MH: DoInitialize()
    MH->>MH: MmWaveChannelModelInitialization()
    loop For each component carrier
        MH->>SC: Create SpectrumChannel
        alt ChannelConditionModel specified
            MH->>CCM: Create ChannelConditionModel
        end
        alt PathlossModel specified
            MH->>PLM: Create PropagationLossModel
            MH->>PLM: SetFrequency(carrierFreq)
            opt If ChannelConditionModel exists
                MH->>PLM: SetChannelConditionModel(ccm)
            end
            MH->>SC: AddPropagationLossModel(plm)
        end
        alt SpectrumPropagationLossModel is ThreeGppSpectrumPropagationLossModel
            MH->>SPLM: Create ThreeGppSpectrumPropagationLossModel
            MH->>SPLM: SetFrequency(carrierFreq)
            opt If ChannelConditionModel exists
                MH->>SPLM: SetChannelConditionModel(ccm)
            end
            opt If ChannelConditionModel in PathLossModel
                MH->>PLM: GetChannelConditionModel()
                PLM-->>MH: channelConditionModel
                MH->>SPLM: SetChannelConditionModel(ccm)
            end
            MH->>SC: AddPhasedArraySpectrumPropagationLossModel(splm)
        else Other SpectrumPropagationLossModel
            MH->>SPLM: Create SpectrumPropagationLossModel
            MH->>SPLM: SetFrequency(carrierFreq)
            MH->>SC: AddSpectrumPropagationLossModel(splm)
        end
    end
```

Sources: [src/mmwave/helper/mmwave-helper.cc:339-444]()

## Integration with Physical Layer

The 3GPP channel model is used by the MmWaveSpectrumPhy class during signal transmission and reception:

### Signal Reception Flow

```mermaid
graph TD
    SR["StartRx()"] -->|"incoming signal"| CF{"Check transmitter type"}
    CF -->|"mmWave DATA"| IR{"Is receiver allocated?"}
    IR -->|"Yes"| AS["Add signal to interference"]
    AS --> CC{"Check cell ID"}
    CC -->|"Same cell"| SRD["StartRxData()"]
    CC -->|"Different cell"| I["Treat as interference"]
    CF -->|"mmWave CTRL"| SRC["StartRxCtrl()"]
    CF -->|"Other signal"| AI["Add to interference"]
```

During signal reception, MmWaveSpectrumPhy adds the signal to the interference calculation and, if from the same cell, processes it as data or control information.

Sources: [src/mmwave/model/mmwave-spectrum-phy.cc:339-421]()

### Beamforming Configuration

The channel model is also used when configuring beamforming:

```mermaid
graph TD
    CB["ConfigureBeamforming()"] --> GA["Get antenna from device"]
    GA --> GCM["Get channel model from ThreeGppSpectrumPropagationLossModel"]
    GCM --> CBM["Create beamforming model"]
    CBM --> SBM["Set device, antenna, and channel model in beamforming model"]
    SBM --> UBM["Update beamforming vector"]
```

The beamforming model uses the channel model to calculate appropriate beamforming vectors for directional communication. This is especially important for mmWave communications which rely heavily on beamforming to overcome high path loss.

Sources: [src/mmwave/model/mmwave-spectrum-phy.cc:315-336](), [src/mmwave/model/mmwave-spectrum-phy.cc:946-960]()

## Configuration Examples

The 3GPP channel model is highly configurable. Here are examples of how to configure it for different scenarios:

### Urban Macro Scenario (Default)

```cpp
Ptr<MmWaveHelper> helper = CreateObject<MmWaveHelper>();
// Default is already ThreeGppUmaPropagationLossModel and ThreeGppSpectrumPropagationLossModel
```

### Urban Micro Scenario

```cpp
Ptr<MmWaveHelper> helper = CreateObject<MmWaveHelper>();
helper.SetPathlossModelType("ns3::ThreeGppUmiPropagationLossModel");
helper.SetChannelModelType("ns3::ThreeGppSpectrumPropagationLossModel");
helper.SetChannelConditionModelType("ns3::ThreeGppChannelConditionModel");
helper.SetChannelModelAttribute("Scenario", StringValue("UMi-StreetCanyon"));
```

### Indoor Office Scenario

```cpp
Ptr<MmWaveHelper> helper = CreateObject<MmWaveHelper>();
helper.SetPathlossModelType("ns3::ThreeGppIndoorOfficePropagationLossModel");
helper.SetChannelModelType("ns3::ThreeGppSpectrumPropagationLossModel");
helper.SetChannelConditionModelType("ns3::ThreeGppChannelConditionModel");
helper.SetChannelModelAttribute("Scenario", StringValue("InH-OfficeOpen"));
```

## Setting Channel Model Attributes

The channel model can be customized by setting various attributes:

| Attribute | Description | Default Value | Example |
|-----------|-------------|---------------|---------|
| Frequency | Center frequency in Hz | From component carrier config | `helper.SetChannelModelAttribute("Frequency", DoubleValue(28e9))` |
| Scenario | Environment scenario | "UMa" | `helper.SetChannelModelAttribute("Scenario", StringValue("UMi-StreetCanyon"))` |
| ChannelConditionModel | Model for LOS/NLOS | None | Set through `SetChannelConditionModelType` |
| ShadowingEnabled | Enable shadowing | true | `helper.SetChannelModelAttribute("ShadowingEnabled", BooleanValue(true))` |
| SpatialConsistencyDistance | Distance for spatial consistency | 50m | `helper.SetChannelModelAttribute("SpatialConsistencyDistance", DoubleValue(50.0))` |

Sources: [src/mmwave/helper/mmwave-helper.cc:576-581]()

## Antenna and Beamforming Integration

The 3GPP channel model works closely with antenna arrays and beamforming models to enable realistic directional communication:

```mermaid
graph LR
    subgraph "Physical Layer"
        MSP["MmWaveSpectrumPhy"]
        PA["PhasedArrayModel"]
        BF["BeamformingModel"]
    end
    
    subgraph "Channel Model"
        SPLM["ThreeGppSpectrumPropagationLossModel"]
        CCM["ChannelConditionModel"]
    end
    
    MSP -->|"configures"| BF
    BF -->|"uses"| PA
    BF -->|"uses"| SPLM
    SPLM -->|"uses"| CCM
    PA -->|"provides antenna pattern to"| SPLM
```

Key relationships:
1. MmWaveHelper configures PhasedArrayModel for UEs and eNBs
2. MmWaveSpectrumPhy retrieves the channel model from ThreeGppSpectrumPropagationLossModel
3. BeamformingModel uses the channel model to calculate beamforming vectors
4. PhasedArrayModel provides antenna patterns to the channel model

Sources: [src/mmwave/helper/mmwave-helper.cc:100-105](), [src/mmwave/model/mmwave-spectrum-phy.cc:945-960]()

## Implementation Details

The 3GPP channel model implementation follows the specifications in 3GPP TR 38.901. Key implementation details include:

1. Channel matrix calculation based on clusters and rays
2. Spatial consistency implementation for user mobility
3. Support for different antenna array types (UPA, ULA)
4. Integration with beamforming for directional communication

The model accounts for large-scale fading (path loss and shadowing) through the propagation loss model and small-scale fading (multipath effects) through the spectrum propagation loss model.

When configured with ThreeGppSpectrumPropagationLossModel, the MmWaveHelper performs special initialization to ensure the model has the correct frequency settings and is properly linked to the channel condition model. This ensures that the same channel conditions are used for both path loss and fast fading calculations.

Sources: [src/mmwave/helper/mmwave-helper.cc:394-425]()

## Summary

The 3GPP channel model in ns3-mmwave provides a comprehensive and standard-compliant approach to modeling mmWave propagation. It accurately represents the unique characteristics of mmWave frequencies and integrates with beamforming to enable realistic directional communication. The model is highly configurable, supporting different scenarios and parameter settings for various research needs.

By default, the MmWaveHelper uses ThreeGppUmaPropagationLossModel for path loss and ThreeGppSpectrumPropagationLossModel for fast fading, providing a realistic modeling environment for mmWave communications without requiring extensive configuration.

---

# Page: Buildings Obstacle Model

# Buildings Obstacle Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mmwave/examples/mmwave-amc-test.cc](src/mmwave/examples/mmwave-amc-test.cc)
- [src/mmwave/examples/mmwave-amc-test2.cc](src/mmwave/examples/mmwave-amc-test2.cc)
- [src/mmwave/examples/mmwave-ca-diff-bandwidth.cc](src/mmwave/examples/mmwave-ca-diff-bandwidth.cc)
- [src/mmwave/examples/mmwave-ca-same-bandwidth.cc](src/mmwave/examples/mmwave-ca-same-bandwidth.cc)
- [src/mmwave/examples/mmwave-epc-amc-test.cc](src/mmwave/examples/mmwave-epc-amc-test.cc)
- [src/mmwave/examples/mmwave-epc-tdma.cc](src/mmwave/examples/mmwave-epc-tdma.cc)
- [src/mmwave/examples/mmwave-example.cc](src/mmwave/examples/mmwave-example.cc)
- [src/mmwave/examples/mmwave-simple-epc-ipv6.cc](src/mmwave/examples/mmwave-simple-epc-ipv6.cc)
- [src/mmwave/examples/mmwave-simple-epc.cc](src/mmwave/examples/mmwave-simple-epc.cc)
- [src/mmwave/examples/mmwave-tcp-building-example.cc](src/mmwave/examples/mmwave-tcp-building-example.cc)
- [src/mmwave/examples/mmwave-tcp-example.cc](src/mmwave/examples/mmwave-tcp-example.cc)
- [src/mmwave/examples/mmwave-tdma.cc](src/mmwave/examples/mmwave-tdma.cc)
- [src/mmwave/model/mmwave-propagation-loss-model.cc](src/mmwave/model/mmwave-propagation-loss-model.cc)
- [src/mmwave/model/mmwave-propagation-loss-model.h](src/mmwave/model/mmwave-propagation-loss-model.h)

</details>



The Buildings Obstacle Model in the ns3-mmwave module enables realistic simulation of mmWave signal propagation in environments with buildings and other obstacles. This model integrates the ns-3 Buildings module with mmWave propagation models to account for signal blockage, reflections, and diffraction caused by physical structures in the environment.

## Overview

The Buildings Obstacle Model allows simulations to consider the physical obstructions that affect mmWave signals, which is critical given that mmWave frequencies are particularly sensitive to blockage due to their short wavelength. This model provides:

1. Spatial representation of buildings as 3D structures
2. Integration with channel condition models (LOS/NLOS determination)
3. Effects on signal propagation and path loss

This page focuses specifically on how buildings are modeled as obstacles in mmWave simulations. For information about general channel models, see [Channel Models](#8).

Sources:
- [src/mmwave/examples/mmwave-tcp-building-example.cc:249-379]()
- [src/mmwave/model/mmwave-propagation-loss-model.cc:129-245]()

## Building Representation

Buildings are represented as 3D rectangular boxes defined by their physical dimensions in the x, y, and z coordinates. The ns3-mmwave module uses the standard ns-3 Buildings module for the physical representation of buildings.

```mermaid
graph TD
    subgraph "Building Representation"
        A["Building Object"] --> B["Box Boundaries (x, y, z)"]
        B --> C1["Min/Max X Coordinates"]
        B --> C2["Min/Max Y Coordinates"]
        B --> C3["Min/Max Z Coordinates (Height)"]
    end
```

Sources:
- [src/mmwave/examples/mmwave-tcp-building-example.cc:335-338]()
- [src/mmwave/examples/mmwave-tcp-building-example.cc:341-351]()

### Creating Buildings

Buildings are created using the standard ns-3 Building class and are configured with specific dimensions using the `SetBoundaries()` method, which takes a Box parameter defining the x, y, and z coordinates of the building boundaries.

```mermaid
sequenceDiagram
    participant Simulation
    participant Building
    participant BuildingsHelper
    participant Node
    
    Simulation->>Building: Create<Building>()
    Simulation->>Building: SetBoundaries(Box(xMin, xMax, yMin, yMax, zMin, zMax))
    Simulation->>BuildingsHelper: Install(nodeContainer)
    BuildingsHelper->>Node: Associate with buildings
```

Typical code for creating a building:

```cpp
// Create a single building
Ptr<Building> building;
building = Create<Building>();
building->SetBoundaries(Box(40.0, 60.0, 0.0, 6, 0.0, 15.0));

// Install buildings to be considered in the mobility model
BuildingsHelper::Install(enbNodes);
BuildingsHelper::Install(ueNodes);
```

Sources:
- [src/mmwave/examples/mmwave-tcp-building-example.cc:333-338]()
- [src/mmwave/examples/mmwave-tcp-building-example.cc:396-397]()
- [src/mmwave/examples/mmwave-tcp-building-example.cc:407]()

## Integration with Channel Models

The buildings obstacle model integrates with the mmWave propagation models through the channel condition model, which determines whether a link is in Line-of-Sight (LOS), Non-Line-of-Sight (NLOS), or outage conditions based on the presence of buildings between the transmitter and receiver.

### Building-Aware Channel Condition Model

The mmWave module provides a `BuildingsChannelConditionModel` that considers building obstacles to determine the channel condition between two nodes. This model is used by setting the appropriate channel condition model type in the mmWave helper.

```mermaid
graph LR
    subgraph "Channel Condition Determination"
        H["MmWaveHelper"] --> |Sets| CCM["Channel Condition Model"]
        CCM --> |Default| BCCM["BuildingsChannelConditionModel"]
        BCCM --> LOS["Line of Sight (LOS)"]
        BCCM --> NLOS["Non-Line of Sight (NLOS)"]
        BCCM --> OUT["Outage"]
    end
```

Example configuration:

```cpp
// Set the BuildingsChannelConditionModel as the channel condition model type
mmwaveHelper->SetChannelConditionModelType("ns3::BuildingsChannelConditionModel");
mmwaveHelper->Initialize();
```

Sources:
- [src/mmwave/examples/mmwave-tcp-building-example.cc:299-300]()
- [src/mmwave/model/mmwave-propagation-loss-model.cc:143-176]()

### Channel State Determination

The propagation loss model uses the channel condition model to determine the channel state:

1. **Line of Sight (LOS)**: Clear path between transmitter and receiver
2. **Non-Line of Sight (NLOS)**: Path blocked by obstacles (buildings)
3. **Outage**: Extreme blockage leading to signal loss

These channel states affect the parameters used in the path loss equations, which in turn affect the received signal power.

```mermaid
flowchart TD
    subgraph "Channel State Determination Flow"
        Start["Start"] --> Check["Check for buildings between Tx and Rx"]
        Check --> Decision{"Building blocks path?"}
        Decision -->|"Yes"| NLOS["Non-Line of Sight (NLOS)"]
        Decision -->|"No"| LOS["Line of Sight (LOS)"]
        NLOS --> CalcNLOS["Calculate NLOS Path Loss\n(Higher alpha and beta values)"]
        LOS --> CalcLOS["Calculate LOS Path Loss\n(Lower alpha and beta values)"]
        CalcNLOS --> End["End"]
        CalcLOS --> End
    end
```

Sources:
- [src/mmwave/model/mmwave-propagation-loss-model.cc:161-189]()
- [src/mmwave/model/mmwave-propagation-loss-model.cc:195-237]()

## Path Loss Calculation with Buildings

The mmWave propagation loss model calculates the path loss based on the channel state, which is determined based on the presence of buildings between the transmitter and receiver.

### Path Loss Equation

The general path loss equation used is:

PL(dB) = α + β * 10 * log10(d) + ξ

Where:
- PL: Path Loss in dB
- d: distance in meters
- α, β: constants that depend on the channel state (LOS/NLOS)
- ξ: shadow fading (ξ ~ N(0,σ²))

The values of α, β, and σ are different for LOS and NLOS conditions, with NLOS having higher values to account for the additional attenuation caused by buildings.

| Channel State | α (28 GHz) | β (28 GHz) | σ (28 GHz) | α (73 GHz) | β (73 GHz) | σ (73 GHz) |
|---------------|------------|------------|------------|------------|------------|------------|
| LOS           | 61.4       | 2.0        | 5.8        | 69.8       | 2.0        | 5.8        |
| NLOS          | 72.0       | 2.92       | 8.7        | 82.7       | 2.69       | 7.7        |

Sources:
- [src/mmwave/model/mmwave-propagation-loss-model.cc:119-128]()
- [src/mmwave/model/mmwave-propagation-loss-model.cc:195-237]()

## Simulating Multiple Building Scenarios

The mmWave module supports different building scenarios that can be configured in simulations:

1. **Single Building Scenario**: A simple scenario with one building
2. **Multiple Buildings Scenario**: Multiple buildings with varied placements
3. **Small Objects Scenario**: Multiple small obstacles simulating trees and human blockage

```mermaid
graph TB
    subgraph "Building Scenarios"
        S["Scenario Selection"] --> S1["Scenario 1: Single Building"]
        S --> S2["Scenario 2: Multiple Buildings"]
        S --> S3["Scenario 3: Small Objects"]
        
        S1 --> B1["1 Building\n(large structure)"]
        S2 --> B2["3 Buildings\n(varied placements)"]
        S3 --> B3["6 Small Buildings\n(trees/human blockage)"]
    end
```

Example configuration for different scenarios:

```cpp
// Scenario 1: Single Building
Ptr<Building> building;
building = Create<Building>();
building->SetBoundaries(Box(40.0, 60.0, 0.0, 6, 0.0, 15.0));

// Scenario 2: Multiple Buildings
Ptr<Building> building1;
building1 = Create<Building>();
building1->SetBoundaries(Box(60.0, 64.0, 0.0, 2.0, 0.0, 1.5));

Ptr<Building> building2;
building2 = Create<Building>();
building2->SetBoundaries(Box(60.0, 64.0, 6.0, 8.0, 0.0, 15.0));

Ptr<Building> building3;
building3 = Create<Building>();
building3->SetBoundaries(Box(60.0, 64.0, 10.0, 11.0, 0.0, 15.0));
```

Sources:
- [src/mmwave/examples/mmwave-tcp-building-example.cc:332-383]()

## Example Usage

The mmWave module includes examples demonstrating the use of the Buildings Obstacle Model. The most notable example is `mmwave-tcp-building-example.cc`, which shows how to set up different building scenarios and how they affect TCP performance over mmWave links.

The basic steps to set up a simulation with buildings are:

1. Create building objects with appropriate dimensions
2. Install buildings to node containers
3. Configure the mmWave helper to use the buildings channel condition model
4. Run the simulation

```mermaid
sequenceDiagram
    participant Sim as Simulation
    participant Blg as Building
    participant BH as BuildingsHelper
    participant MH as MmWaveHelper
    participant Node as Nodes
    
    Sim->>Blg: Create buildings with dimensions
    Sim->>Node: Create and position nodes
    Sim->>BH: Install(nodeContainer)
    Sim->>MH: SetChannelConditionModelType("ns3::BuildingsChannelConditionModel")
    Sim->>MH: Initialize()
    MH->>Node: Install devices
    Sim->>Sim: Run simulation
```

Sources:
- [src/mmwave/examples/mmwave-tcp-building-example.cc:247-502]()

## Complete System Architecture

The following diagram illustrates how the Buildings Obstacle Model integrates with the overall mmWave simulation framework:

```mermaid
graph TD
    subgraph "MmWave Simulation with Buildings"
        MH["MmWaveHelper"] --> CCM["Channel Condition Model"]
        MH --> PLM["Propagation Loss Model"]
        
        CCM --> BCCM["BuildingsChannelConditionModel"]
        BCCM --> BM["Buildings Module"]
        
        PLM --> CSM["Channel State Manager"]
        CSM --> LOS["LOS State"]
        CSM --> NLOS["NLOS State"]
        CSM --> OUT["Outage State"]
        
        BM --> BuildingClass["Building Class"]
        BuildingClass --> BoxGeometry["Box Geometry"]
        
        Node["Mobile Nodes"] --> Mobility["Mobility Model"]
        Mobility --> BHP["BuildingsHelper"]
        BHP --> BM
        
        BCCM --> PLCALC["Path Loss Calculation"]
        LOS --> PLCALC
        NLOS --> PLCALC
        OUT --> PLCALC
    end
```

Sources:
- [src/mmwave/examples/mmwave-tcp-building-example.cc:297-300]()
- [src/mmwave/model/mmwave-propagation-loss-model.h:52-103]()
- [src/mmwave/model/mmwave-propagation-loss-model.cc:54-275]()

## Conclusion

The Buildings Obstacle Model in the ns3-mmwave module provides a realistic way to simulate the effects of physical obstacles on mmWave signal propagation. By integrating with the ns-3 Buildings module, it enables researchers to study mmWave performance in various urban and indoor scenarios where buildings significantly affect signal propagation.

The model considers how buildings affect channel conditions (LOS, NLOS, outage) and incorporates these effects into the path loss calculations used to determine received signal power. This allows for more accurate simulation of mmWave networks in realistic environments.

Sources:
- [src/mmwave/examples/mmwave-tcp-building-example.cc]()
- [src/mmwave/model/mmwave-propagation-loss-model.cc]()
- [src/mmwave/model/mmwave-propagation-loss-model.h]()

---

# Page: Schedulers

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

# Page: Flex TTI Scheduler

# Flex TTI Scheduler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mmwave/model/mmwave-flex-tti-mac-scheduler.cc](src/mmwave/model/mmwave-flex-tti-mac-scheduler.cc)
- [src/mmwave/model/mmwave-flex-tti-mac-scheduler.h](src/mmwave/model/mmwave-flex-tti-mac-scheduler.h)
- [src/mmwave/model/mmwave-flex-tti-maxrate-mac-scheduler.cc](src/mmwave/model/mmwave-flex-tti-maxrate-mac-scheduler.cc)
- [src/mmwave/model/mmwave-flex-tti-maxweight-mac-scheduler.cc](src/mmwave/model/mmwave-flex-tti-maxweight-mac-scheduler.cc)
- [src/mmwave/model/mmwave-flex-tti-maxweight-mac-scheduler.h](src/mmwave/model/mmwave-flex-tti-maxweight-mac-scheduler.h)
- [src/mmwave/model/mmwave-flex-tti-pf-mac-scheduler.cc](src/mmwave/model/mmwave-flex-tti-pf-mac-scheduler.cc)

</details>



The Flexible Transmission Time Interval (Flex TTI) Scheduler is the core scheduling framework in the mmWave module, responsible for dynamic resource allocation in mmWave networks. It enables symbol-level granularity for scheduling decisions, allowing efficient adaptation to varying channel conditions and traffic demands. This document describes the base Flex TTI scheduler architecture and functionality, upon which specialized scheduling algorithms are implemented. For information about specific scheduling algorithms like Proportional Fair, Maximum Rate, or Maximum Weight, see [Proportional Fair Scheduler](#9.2), [Max Rate Scheduler](#9.3), and [Max Weight Scheduler](#9.4).

## Architecture Overview

The Flex TTI Scheduler is positioned at the MAC layer of the mmWave protocol stack, where it interfaces with both higher layers (RLC) and lower layers (PHY). It's designed to support flexible-length transmission time intervals by allowing variable symbol allocation based on buffer status, channel conditions, and QoS requirements.

```mermaid
graph TB
    subgraph "MAC Layer Components"
        FlexTTI["MmWaveFlexTtiMacScheduler"]
        PF["MmWaveFlexTtiPfMacScheduler"]
        MR["MmWaveFlexTtiMaxRateMacScheduler"]
        MW["MmWaveFlexTtiMaxWeightMacScheduler"]
        
        FlexTTI --> PF
        FlexTTI --> MR
        FlexTTI --> MW
    end
    
    subgraph "External Interfaces"
        MAC_SCHED["MmWaveMacSchedSapProvider/User"]
        MAC_CSCHED["MmWaveMacCschedSapProvider/User"]
        PHY_MAC["MmWavePhyMacCommon"]
        AMC["MmWaveAmc"]
    end
    
    FlexTTI --- MAC_SCHED
    FlexTTI --- MAC_CSCHED
    FlexTTI --- PHY_MAC
    FlexTTI --- AMC
```

Sources: [src/mmwave/model/mmwave-flex-tti-mac-scheduler.h:61-73](), [src/mmwave/model/mmwave-flex-tti-mac-scheduler.cc:47-51]()

## Class Structure and Components

The `MmWaveFlexTtiMacScheduler` class implements the base scheduler functionality, serving as the parent class for specific scheduling algorithms. It implements the `MmWaveMacScheduler` interface and provides the framework for resource allocation.

```mermaid
classDiagram
    MmWaveMacScheduler <|-- MmWaveFlexTtiMacScheduler
    MmWaveFlexTtiMacScheduler <|-- MmWaveFlexTtiPfMacScheduler
    MmWaveFlexTtiMacScheduler <|-- MmWaveFlexTtiMaxRateMacScheduler
    MmWaveFlexTtiMacScheduler <|-- MmWaveFlexTtiMaxWeightMacScheduler
    
    MmWaveFlexTtiMacScheduler : +ConfigureCommonParameters()
    MmWaveFlexTtiMacScheduler : +DoSchedTriggerReq()
    MmWaveFlexTtiMacScheduler : +DoSchedDlRlcBufferReq()
    MmWaveFlexTtiMacScheduler : +DoSchedUlCqiInfoReq()
    MmWaveFlexTtiMacScheduler : #UpdateDlHarqProcessId()
    MmWaveFlexTtiMacScheduler : #UpdateUlHarqProcessId()
    MmWaveFlexTtiMacScheduler : #RefreshHarqProcesses()
    MmWaveFlexTtiMacScheduler : #CalcMinTbSizeNumSym()
    
    class MmWaveFlexTtiMacScheduler {
        -UeSchedInfo struct
        -UlCqiMapElem struct
        -AllocMapElem struct
        -HarqProcesses maps
        -CQI maps and timers
        -Configurable parameters
    }
```

Sources: [src/mmwave/model/mmwave-flex-tti-mac-scheduler.h:46-73](), [src/mmwave/model/mmwave-flex-tti-mac-scheduler.cc:197-207]()

### Key Data Structures

The scheduler uses several key data structures to manage resource allocation:

1. **UeSchedInfo**: Contains scheduling information for each UE including MCS, buffer sizes, symbol allocations, and transmission status.

2. **HARQ Process Structures**: Multiple maps and vectors to track HARQ processes for both downlink and uplink, including:
   - Status maps (`m_dlHarqProcessesStatus`, `m_ulHarqProcessesStatus`)
   - Timer maps (`m_dlHarqProcessesTimer`, `m_ulHarqProcessesTimer`)
   - DCI info maps (`m_dlHarqProcessesDciInfoMap`, `m_ulHarqProcessesDciInfoMap`)
   - RLC PDU maps (`m_dlHarqProcessesRlcPduMap`)

3. **CQI Management Structures**:
   - Wideband CQI maps (`m_wbCqiRxed`) 
   - CQI timers (`m_wbCqiTimers`, `m_ueCqiTimers`)
   - UL CQI map (`m_ueUlCqi`)

4. **Allocation Maps**:
   - UL allocation map (`m_ulAllocationMap`) for tracking allocated resources

Sources: [src/mmwave/model/mmwave-flex-tti-mac-scheduler.h:88-125](), [src/mmwave/model/mmwave-flex-tti-mac-scheduler.h:240-252](), [src/mmwave/model/mmwave-flex-tti-mac-scheduler.h:280-292]()

## Service Access Points (SAPs)

The scheduler implements and exposes SAPs (Service Access Points) to communicate with other components in the mmWave protocol stack:

1. **MAC Scheduler SAP**: Interface for scheduling operations
   - Implemented by `MmWaveFlexTtiMacSchedSapProvider`
   - Used by the MAC to interact with the scheduler

2. **MAC Control Scheduler SAP**: Interface for control operations
   - Implemented by `MmWaveFlexTtiMacCschedSapProvider`
   - Handles configuration requests for cell, UE, and logical channels

These SAPs allow for clean separation of concerns between the scheduler and other components.

```mermaid
sequenceDiagram
    participant ENB_MAC as "MmWaveEnbMac"
    participant SCHED_SAP as "MmWaveFlexTtiMacSchedSapProvider"
    participant SCHEDULER as "MmWaveFlexTtiMacScheduler"
    
    ENB_MAC->>SCHED_SAP: SchedTriggerReq()
    SCHED_SAP->>SCHEDULER: DoSchedTriggerReq()
    SCHEDULER->>SCHEDULER: RefreshDlCqiMaps()
    SCHEDULER->>SCHEDULER: RefreshUlCqiMaps()
    SCHEDULER->>SCHEDULER: RefreshHarqProcesses()
    SCHEDULER->>SCHEDULER: Perform scheduling
    SCHEDULER-->>ENB_MAC: Return allocation via SAP user
```

Sources: [src/mmwave/model/mmwave-flex-tti-mac-scheduler.cc:52-117](), [src/mmwave/model/mmwave-flex-tti-mac-scheduler.cc:119-189]()

## Scheduling Operation

The Flex TTI scheduler performs the following key operations:

### Initialization and Configuration

When initialized, the scheduler configures common parameters with `ConfigureCommonParameters()`, which sets up AMC (Adaptive Modulation and Coding), HARQ processes, and data symbols based on the provided physical layer configuration.

Sources: [src/mmwave/model/mmwave-flex-tti-mac-scheduler.cc:315-324]()

### Main Scheduling Process

The main scheduling function is `DoSchedTriggerReq()`, which is called periodically to generate slot allocations. It performs the following steps:

1. Creates a slot allocation with control symbols reserved
2. Refreshes CQI maps and HARQ processes
3. Processes HARQ retransmissions
4. Schedules new transmissions based on buffer status
5. Returns the slot allocation to the MAC layer

The scheduler allocates resources at the symbol level, allowing for fine-grained control over the resource assignment.

Sources: [src/mmwave/model/mmwave-flex-tti-mac-scheduler.cc:703-829]()

### HARQ Management

The scheduler implements HARQ for both downlink and uplink:

- `RefreshHarqProcesses()`: Updates HARQ process timers and resets expired processes
- `UpdateDlHarqProcessId()`: Returns an available downlink HARQ process ID
- `UpdateUlHarqProcessId()`: Returns an available uplink HARQ process ID

HARQ enables reliable transmission through retransmissions when errors occur.

Sources: [src/mmwave/model/mmwave-flex-tti-mac-scheduler.cc:500-649]()

### Traffic Buffer Management

The scheduler tracks buffer status for both downlink and uplink:

- `DoSchedDlRlcBufferReq()`: Updates downlink buffer information from RLC
- `DoSchedUlMacCtrlInfoReq()`: Processes buffer status reports for uplink

This information is used to determine how many resources to allocate to each UE.

Sources: [src/mmwave/model/mmwave-flex-tti-mac-scheduler.cc:327-356]()

### Channel Quality Feedback

Channel quality information is crucial for adaptive scheduling:

- `DoSchedDlCqiInfoReq()`: Processes downlink CQI reports
- `DoSchedUlCqiInfoReq()`: Processes uplink CQI reports

The scheduler uses this information to select appropriate MCS values.

Sources: [src/mmwave/model/mmwave-flex-tti-mac-scheduler.cc:367-497]()

## Resource Allocation Process

The scheduler implements a symbol-level resource allocation approach, which is a key feature of the Flex TTI concept:

```mermaid
flowchart TD
    START["Start Scheduling"] --> RESERVE["Reserve symbols for control"]
    RESERVE --> HARQ["Process HARQ retransmissions"]
    HARQ --> CHECK_SYM["Check remaining available symbols"]
    CHECK_SYM --> DLUL["Decide between DL/UL allocation"]
    DLUL --> BSR["Check buffer status for each UE"]
    BSR --> CQI["Consider CQI for MCS selection"]
    CQI --> CALC["Calculate required symbols based on buffer and MCS"]
    CALC --> ALLOC["Allocate symbols to UEs"]
    ALLOC --> UPD["Update allocation info"]
    UPD --> END["Return slot allocation"]
    
    subgraph "Symbol-Level Granularity"
        CALC
        ALLOC
    end
```

The function `CalcMinTbSizeNumSym()` is particularly important, as it calculates the minimum number of symbols needed to encode a given buffer size at a particular MCS.

Sources: [src/mmwave/model/mmwave-flex-tti-mac-scheduler.cc:651-701]()

## Configuration Parameters

The scheduler exposes several configurable attributes through the ns-3 attribute system:

| Parameter | Description | Default |
|-----------|-------------|---------|
| CqiTimerThreshold | Number of TTIs a CQI is valid | 100 |
| HarqEnabled | Enable/disable HARQ | true |
| FixedMcsDl | Use fixed MCS for downlink | false |
| McsDefaultDl | Default fixed MCS for downlink | 1 |
| FixedMcsUl | Use fixed MCS for uplink | false |
| McsDefaultUl | Default fixed MCS for uplink | 1 |
| DlSchedOnly | Schedule only downlink (for testing) | false |
| UlSchedOnly | Schedule only uplink (for testing) | false |
| FixedTti | Fix slot size | false |
| SymPerSlot | Number of symbols per slot in Fixed TTI mode | 6 |

These parameters allow customization of the scheduler behavior to meet specific simulation needs.

Sources: [src/mmwave/model/mmwave-flex-tti-mac-scheduler.cc:230-286]()

## Specialized Scheduling Algorithms

The Flex TTI Scheduler serves as a foundation for different scheduling algorithms, each implemented as a derived class:

1. **Proportional Fair (PF)**: `MmWaveFlexTtiPfMacScheduler` - Balances throughput and fairness by considering both channel quality and past allocation history.

2. **Maximum Rate**: `MmWaveFlexTtiMaxRateMacScheduler` - Maximizes throughput by allocating resources to UEs with the best channel conditions.

3. **Maximum Weight**: `MmWaveFlexTtiMaxWeightMacScheduler` - Uses weighted metrics (like deadline or queue status) to prioritize UEs.

These specialized schedulers inherit the flexible TTI framework but implement different allocation algorithms to achieve specific performance objectives.

Sources: [src/mmwave/model/mmwave-flex-tti-pf-mac-scheduler.cc:174-188](), [src/mmwave/model/mmwave-flex-tti-maxrate-mac-scheduler.cc:178-188](), [src/mmwave/model/mmwave-flex-tti-maxweight-mac-scheduler.cc:178-187]()

## Integration with mmWave Module

The Flex TTI Scheduler integrates with other components of the mmWave module through well-defined interfaces:

```mermaid
graph TB
    subgraph "MAC Layer"
        ENB_MAC["MmWaveEnbMac"]
        FlexTTI["MmWaveFlexTtiMacScheduler"]
        
        ENB_MAC <--> FlexTTI
    end
    
    subgraph "Upper Layers"
        RLC["RLC Layer"]
        RLC --> |Buffer Status| FlexTTI
    end
    
    subgraph "Lower Layers"
        PHY["MmWavePhy"]
        CQI["CQI Feedback"]
        
        PHY --> |Channel Status| CQI
        CQI --> FlexTTI
    end
    
    subgraph "Configuration"
        PHY_MAC_CONFIG["MmWavePhyMacCommon"]
        AMC["MmWaveAmc"]
        
        PHY_MAC_CONFIG --> FlexTTI
        FlexTTI --> |Uses| AMC
    end
```

The scheduler uses the `MmWaveAmc` class for link adaptation and the `MmWavePhyMacCommon` class for physical layer configuration.

Sources: [src/mmwave/model/mmwave-flex-tti-mac-scheduler.cc:315-324]()

## Summary

The Flex TTI Scheduler provides a flexible framework for resource allocation in mmWave networks with the following key features:

1. Symbol-level granularity for fine-grained resource allocation
2. Support for HARQ for reliable transmission
3. Adaptation to channel conditions through CQI feedback
4. Consideration of buffer status for efficient allocation
5. Extensible design that supports different scheduling algorithms

This architecture enables efficient utilization of radio resources in mmWave networks, which is crucial due to the challenging propagation characteristics at higher frequencies.

---

# Page: Proportional Fair Scheduler

# Proportional Fair Scheduler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mmwave/model/mmwave-flex-tti-mac-scheduler.cc](src/mmwave/model/mmwave-flex-tti-mac-scheduler.cc)
- [src/mmwave/model/mmwave-flex-tti-mac-scheduler.h](src/mmwave/model/mmwave-flex-tti-mac-scheduler.h)
- [src/mmwave/model/mmwave-flex-tti-maxrate-mac-scheduler.cc](src/mmwave/model/mmwave-flex-tti-maxrate-mac-scheduler.cc)
- [src/mmwave/model/mmwave-flex-tti-maxweight-mac-scheduler.cc](src/mmwave/model/mmwave-flex-tti-maxweight-mac-scheduler.cc)
- [src/mmwave/model/mmwave-flex-tti-maxweight-mac-scheduler.h](src/mmwave/model/mmwave-flex-tti-maxweight-mac-scheduler.h)
- [src/mmwave/model/mmwave-flex-tti-pf-mac-scheduler.cc](src/mmwave/model/mmwave-flex-tti-pf-mac-scheduler.cc)

</details>



## Overview

The Proportional Fair (PF) scheduler is a channel-aware scheduling algorithm implemented in the ns3-mmwave module that balances throughput maximization with fairness among users. This page describes the implementation of the PF scheduler within the Flexible Transmission Time Interval (FlexTTI) framework, focusing on its design, functionality, and configuration parameters.

The PF scheduler is one of several MAC layer schedulers available in the mmWave module. For information about other schedulers, see the [Flex TTI Scheduler](#9.1), [Max Rate Scheduler](#9.3), and [Max Weight Scheduler](#9.4) pages.

## Scheduler Architecture

The Proportional Fair scheduler is implemented as a concrete subclass of the mmWave MAC scheduler hierarchy, extending the FlexTTI framework. It's located in the class `MmWaveFlexTtiPfMacScheduler`, which inherits from `MmWaveMacScheduler`.

```mermaid
classDiagram
    direction TB
    class MmWaveMacScheduler {
        <<abstract>>
        +SetMacSchedSapUser()
        +SetMacCschedSapUser()
        +GetMacSchedSapProvider()
        +GetMacCschedSapProvider()
        +ConfigureCommonParameters()
    }
    
    class MmWaveFlexTtiMacScheduler {
        -m_timeWindow: double
        +DoSchedTriggerReq()
        +DoSchedDlRlcBufferReq()
        +DoSchedUlCqiInfoReq()
        +CalcMinTbSizeNumSym()
        +RefreshHarqProcesses()
    }
    
    class MmWaveFlexTtiPfMacScheduler {
        -m_timeWindow: double = 99.0
        +DoSchedDlRlcBufferReq()
        +DoSchedTriggerReq()
        +DoSchedTbSizeConfig()
        +AssignResources()
    }
    
    class MmWaveFlexTtiMaxRateMacScheduler {
        +DoSchedDlRlcBufferReq()
        +DoSchedTriggerReq()
    }
    
    class MmWaveFlexTtiMaxWeightMacScheduler {
        -m_algorithm: AlgType
        +DoSchedDlRlcBufferReq()
        +DoSchedTriggerReq()
    }
    
    MmWaveMacScheduler <|-- MmWaveFlexTtiMacScheduler
    MmWaveFlexTtiMacScheduler <|-- MmWaveFlexTtiPfMacScheduler
    MmWaveFlexTtiMacScheduler <|-- MmWaveFlexTtiMaxRateMacScheduler
    MmWaveFlexTtiMacScheduler <|-- MmWaveFlexTtiMaxWeightMacScheduler
```

Sources: [src/mmwave/model/mmwave-flex-tti-pf-mac-scheduler.cc:178-188](), [src/mmwave/model/mmwave-flex-tti-mac-scheduler.h:46-47]()

## Proportional Fair Algorithm Principles

The Proportional Fair scheduling algorithm attempts to maximize the total network throughput while maintaining fairness between UEs by considering both current channel conditions and historical throughput. The key metrics it uses are:

1. **Instantaneous data rate** - What a UE could achieve in the current slot based on channel conditions
2. **Average historical throughput** - What a UE has achieved over time

The priority (P) for each UE is calculated as:

$$P = \frac{\text{Instantaneous data rate}}{\text{Average historical throughput}}$$

This priority metric ensures that:
- Users with good channel conditions get higher priority (increasing total throughput)
- Users who have received less service historically get higher priority (improving fairness)

The PF scheduler maintains a time window parameter (set to 99.0) that determines how quickly historical throughput is updated, affecting the balance between throughput and fairness.

```mermaid
graph TD
    A["Start Scheduling"] --> B["Process CQIs and HARQs"]
    B --> C["Compute Resource Requirements for each UE"]
    C --> D["Compute PF metric for each UE\n(Potential Rate / Historical Rate)"]
    D --> E["Sort UEs by PF metric"]
    E --> F["Allocate TTIs to UEs in PF metric order"]
    F --> G["Update UE historical throughput"]
    G --> H["Send scheduling decisions to PHY"]
```

Sources: [src/mmwave/model/mmwave-flex-tti-pf-mac-scheduler.cc:178-184]()

## Implementation Details

### Key Data Structures

The PF scheduler maintains several important data structures to track UE performance and make scheduling decisions:

1. **UE Scheduling Information Map** (`m_ueSchedInfoMap`): Tracks per-UE scheduling information
2. **Flow Statistics** (`FlowStats`): Maintains per-flow information like buffer sizes, transmission queue delays, and packet sizes
3. **CQI Maps**: Track channel quality indicators for both uplink and downlink
   - `m_wbCqiRxed`: Wideband CQI for downlink
   - `m_ueUlCqi`: CQI for uplink

These structures are used to calculate the PF metric and make scheduling decisions.

### Resource Allocation Process

The scheduling process is triggered by the `DoSchedTriggerReq()` method, which is called for each slot. The main steps are:

1. **Resource preparation**: Reserve symbols for control signaling
2. **CQI and HARQ processing**: Refresh CQI information and process HARQ feedback
3. **HARQ retransmissions**: Schedule pending HARQ retransmissions with highest priority
4. **New transmissions**: Sort UEs by PF metric and allocate resources for new transmissions
5. **Assignment finalization**: Generate DCIs (Downlink Control Information) and finalize the allocation

```mermaid
flowchart TD
    subgraph "DoSchedTriggerReq Function"
        A["Create scheduling allocation info"] --> B["Add TTI for DL control\nat beginning of slot"]
        B --> C["Process received CQIs"]
        C --> D["Process HARQ feedback"]
        D --> E["Schedule HARQ retransmissions\nwith highest priority"]
        E --> F["Compute UE metrics"]
        F --> G["Sort UEs by PF metric"]
        G --> H["Allocate resources for DL transmissions"]
        H --> I["Allocate resources for UL transmissions"]
        I --> J["Return scheduling decision"]
    end
```

Sources: [src/mmwave/model/mmwave-flex-tti-pf-mac-scheduler.cc:810-830]()

### Flow Monitoring and Metric Calculation

The PF scheduler monitors traffic flows through:

1. **RLC buffer status reports**: Track downlink buffer sizes via `DoSchedDlRlcBufferReq()`
2. **BSR (Buffer Status Reports)**: Track uplink buffer sizes via `DoSchedUlMacCtrlInfoReq()`
3. **Channel quality reports**: Track channel conditions via `DoSchedDlCqiInfoReq()` and `DoSchedUlCqiInfoReq()`

Based on this information, the scheduler calculates:
- Required resources for each UE's buffer
- Achievable data rates based on MCS (Modulation and Coding Scheme)
- PF metric for ranking UEs

Sources: [src/mmwave/model/mmwave-flex-tti-pf-mac-scheduler.cc:314-383](), [src/mmwave/model/mmwave-flex-tti-pf-mac-scheduler.cc:386-444]()

## Configuration Parameters

The PF scheduler can be configured through several attributes, which can be set during simulation setup:

| Attribute | Description | Default Value |
|-----------|-------------|---------------|
| `CqiTimerThreshold` | Number of TTIs a CQI is considered valid | 100 |
| `HarqEnabled` | Whether HARQ is enabled | false |
| `FixedMcsDl` | Use fixed MCS for downlink | false |
| `McsDefaultDl` | Fixed DL MCS value when enabled | 1 |
| `FixedMcsUl` | Use fixed MCS for uplink | false |
| `McsDefaultUl` | Fixed UL MCS value when enabled | 1 |
| `DlSchedOnly` | Only schedule downlink traffic | false |
| `UlSchedOnly` | Only schedule uplink traffic | false |
| `FixedTti` | Use fixed slot size | false |
| `SymPerSlot` | Number of symbols per slot in Fixed TTI mode | 6 |

These parameters can be used to tune scheduler behavior or to simplify testing by fixing certain variables.

Sources: [src/mmwave/model/mmwave-flex-tti-pf-mac-scheduler.cc:212-270]()

## Integration with MAC Layer

The PF scheduler integrates with the rest of the mmWave module through Service Access Point (SAP) interfaces:

```mermaid
graph TB
    subgraph "MAC Layer Components"
        ENB_MAC["MmWaveEnbMac"]
        UE_MAC["MmWaveUeMac"]
    end
    
    subgraph "Scheduler Components"
        SCHED["MmWaveFlexTtiPfMacScheduler"]
        SCHED_PROV["MmWaveFlexTtiPfMacSchedSapProvider"]
        CSCHED_PROV["MmWaveFlexTtiPfMacCschedSapProvider"]
        SCHED_USER["MmWaveMacSchedSapUser"]
        CSCHED_USER["MmWaveMacCschedSapUser"]
    end
    
    ENB_MAC -- "Uses" --> SCHED_USER
    ENB_MAC -- "Uses" --> CSCHED_USER
    
    SCHED -- "Creates & owns" --> SCHED_PROV
    SCHED -- "Creates & owns" --> CSCHED_PROV
    
    SCHED_PROV -- "Implements" --> SCHED
    CSCHED_PROV -- "Implements" --> SCHED
    
    SCHED -- "Points to" --> SCHED_USER
    SCHED -- "Points to" --> CSCHED_USER
    
    SCHED_PROV -. "Called by" .-> ENB_MAC
    CSCHED_PROV -. "Called by" .-> ENB_MAC
```

The scheduler provides two main interfaces:

1. **MmWaveMacSchedSapProvider**: Handles scheduling-related requests
   - Processes buffer status updates (`SchedDlRlcBufferReq`)
   - Processes CQI reports (`SchedDlCqiInfoReq`, `SchedUlCqiInfoReq`)
   - Triggers scheduling decisions (`SchedTriggerReq`)

2. **MmWaveMacCschedSapProvider**: Handles configuration-related requests
   - Cell configuration (`CschedCellConfigReq`)
   - UE configuration (`CschedUeConfigReq`)
   - Logical channel configuration (`CschedLcConfigReq`)

The scheduler communicates decisions back to the eNB MAC through:

1. **MmWaveMacSchedSapUser**: For scheduling decisions
2. **MmWaveMacCschedSapUser**: For configuration confirmations

Sources: [src/mmwave/model/mmwave-flex-tti-pf-mac-scheduler.cc:33-172](), [src/mmwave/model/mmwave-flex-tti-pf-mac-scheduler.cc:273-295]()

## Scheduling Decision Process

The actual scheduling decision is made in the `DoSchedTriggerReq()` method, which follows these key steps:

1. Process HARQ feedback and schedule retransmissions with highest priority
2. For new transmissions, select UEs based on their PF metric
3. Allocate OFDM symbols to each selected UE based on their buffer size and channel conditions
4. Generate Downlink Control Information (DCI) for each allocation
5. Update UE metrics for the next scheduling interval

```mermaid
flowchart TD
    A["DoSchedTriggerReq() called"] --> B["Process CQIs and HARQs"]
    B --> C["Schedule HARQ retransmissions"]
    C --> D["Create DL allocation lists"]
    D --> E["For each UE sorted by PF metric:"]
    E --> F["Calculate required resources\nbased on buffer and MCS"]
    F --> G["Allocate DL symbols\nif resources available"]
    G --> H["Create DL allocations and DCIs"]
    H --> I["Create UL allocation lists"]
    I --> J["For each UE with UL data:"]
    J --> K["Calculate required UL resources"]
    K --> L["Allocate UL symbols\nif resources available"]
    L --> M["Create UL allocations and DCIs"]
    M --> N["Add UL control at end of slot"]
    N --> O["Return scheduling decision"]
```

The scheduler uses the `CalcMinTbSizeNumSym()` function to determine the minimum number of symbols needed to encode a given buffer size with a selected MCS, ensuring efficient resource utilization.

Sources: [src/mmwave/model/mmwave-flex-tti-pf-mac-scheduler.cc:758-808](), [src/mmwave/model/mmwave-flex-tti-pf-mac-scheduler.cc:810-3010]()

## Comparison with Other Schedulers

The PF scheduler offers a balance between throughput maximization and fairness, positioning it between the other schedulers in the mmWave module:

| Scheduler | Primary Goal | Key Characteristic |
|-----------|--------------|-------------------|
| **Proportional Fair** | Balance of throughput and fairness | Prioritizes based on potential rate divided by average throughput |
| **Max Rate** | Maximum system throughput | Prioritizes UEs with best channel conditions |
| **Max Weight** | QoS guarantees | Prioritizes based on queue length and deadlines |

The PF scheduler adapts to varying channel conditions while preventing starvation of UEs with poor channels, making it suitable for scenarios where both throughput and fairness are important considerations.

Sources: [src/mmwave/model/mmwave-flex-tti-pf-mac-scheduler.cc](), [src/mmwave/model/mmwave-flex-tti-maxrate-mac-scheduler.cc](), [src/mmwave/model/mmwave-flex-tti-maxweight-mac-scheduler.cc]()

---

# Page: Max Rate Scheduler

# Max Rate Scheduler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mmwave/model/mmwave-flex-tti-mac-scheduler.cc](src/mmwave/model/mmwave-flex-tti-mac-scheduler.cc)
- [src/mmwave/model/mmwave-flex-tti-mac-scheduler.h](src/mmwave/model/mmwave-flex-tti-mac-scheduler.h)
- [src/mmwave/model/mmwave-flex-tti-maxrate-mac-scheduler.cc](src/mmwave/model/mmwave-flex-tti-maxrate-mac-scheduler.cc)
- [src/mmwave/model/mmwave-flex-tti-maxweight-mac-scheduler.cc](src/mmwave/model/mmwave-flex-tti-maxweight-mac-scheduler.cc)
- [src/mmwave/model/mmwave-flex-tti-maxweight-mac-scheduler.h](src/mmwave/model/mmwave-flex-tti-maxweight-mac-scheduler.h)
- [src/mmwave/model/mmwave-flex-tti-pf-mac-scheduler.cc](src/mmwave/model/mmwave-flex-tti-pf-mac-scheduler.cc)

</details>



The Max Rate Scheduler is a resource allocation algorithm implemented in the mmWave module that prioritizes users with the best channel conditions to maximize system throughput. Unlike the Proportional Fair Scheduler (see [9.2](#9.2)) that balances throughput and fairness, or the Max Weight Scheduler (see [9.4](#9.4)) that uses weights based on different metrics, the Max Rate Scheduler focuses solely on achieving the highest possible data rates across the network.

## Overview

The Max Rate Scheduler is derived from the Flex TTI Mac Scheduler framework and implements a greedy scheduling algorithm that allocates resources to User Equipment (UE) with the best channel quality indicators (CQI). By prioritizing UEs with better channel conditions, the scheduler maximizes the overall system throughput at the expense of fairness among users.

```mermaid
flowchart TB
    subgraph "Max Rate Scheduler Overview"
        A["CQI Collection"] --> B["Sort UEs by Channel Quality"]
        B --> C["Allocate Resources to Best UEs First"]
        C --> D["Update Scheduling Information"]
    end
```

Sources: [src/mmwave/model/mmwave-flex-tti-maxrate-mac-scheduler.cc:804-855]()

## Architecture

The Max Rate Scheduler is implemented as a derived class of the `MmWaveFlexTtiMacScheduler`, which provides the common scheduling framework. The implementation follows the Service Access Point (SAP) design pattern, allowing it to interact with other components of the mmWave module.

```mermaid
classDiagram
    class MmWaveMacScheduler {
        <<abstract>>
        +ConfigureCommonParameters()
        +GetMacSchedSapProvider()
        +GetMacCschedSapProvider()
    }
    
    class MmWaveFlexTtiMacScheduler {
        +DoSchedTriggerReq()
        +RefreshHarqProcesses()
        +RefreshDlCqiMaps()
        +RefreshUlCqiMaps()
    }
    
    class MmWaveFlexTtiMaxRateMacScheduler {
        +DoSchedDlTriggerReq()
        +DoSchedUlTriggerReq()
        -SortRlcBufferReq()
    }
    
    class MmWaveFlexTtiPfMacScheduler {
        +DoSchedDlTriggerReq()
        +DoSchedUlTriggerReq()
        -SortRlcBufferReq()
    }
    
    class MmWaveFlexTtiMaxWeightMacScheduler {
        +DoSchedDlTriggerReq()
        +DoSchedUlTriggerReq()
        -CompareFlowWeights()
    }
    
    MmWaveMacScheduler <|-- MmWaveFlexTtiMacScheduler
    MmWaveFlexTtiMacScheduler <|-- MmWaveFlexTtiMaxRateMacScheduler
    MmWaveFlexTtiMacScheduler <|-- MmWaveFlexTtiPfMacScheduler
    MmWaveFlexTtiMacScheduler <|-- MmWaveFlexTtiMaxWeightMacScheduler
```

Sources: [src/mmwave/model/mmwave-flex-tti-maxrate-mac-scheduler.cc:27-33](), [src/mmwave/model/mmwave-flex-tti-maxrate-mac-scheduler.cc:178-188]()

## Key Components

### Service Access Points (SAPs)

The Max Rate Scheduler implements and uses two main SAPs:

1. **MmWaveMacSchedSapProvider**: Interface through which the MAC entity can access scheduling operations
2. **MmWaveMacCschedSapProvider**: Interface for control plane scheduling operations

```mermaid
flowchart LR
    subgraph "MAC Layer"
        MACEntity["MAC Entity"]
    end
    
    subgraph "Scheduler"
        SchedSAP["MacSchedSapProvider"]
        CSchedSAP["MacCschedSapProvider"]
        MaxRateSched["MmWaveFlexTtiMaxRateMacScheduler"]
    end
    
    MACEntity -- "Requests scheduling" --> SchedSAP
    MACEntity -- "Control plane operations" --> CSchedSAP
    SchedSAP -- "Implements" --- MaxRateSched
    CSchedSAP -- "Implements" --- MaxRateSched
```

Sources: [src/mmwave/model/mmwave-flex-tti-maxrate-mac-scheduler.cc:34-172]()

### Data Structures

The scheduler maintains several key data structures:

- **CQI Maps**: Track channel quality information for both downlink and uplink
- **HARQ Processes**: Manage retransmissions for packets that weren't successfully delivered
- **Buffer Information**: Store and manage data about UE buffer status

Sources: [src/mmwave/model/mmwave-flex-tti-maxrate-mac-scheduler.cc:196-210]()

## Scheduling Algorithm

The Max Rate Scheduler follows a specific algorithm when allocating resources, which can be summarized in the following steps:

```mermaid
flowchart TB
    subgraph "Scheduling Process"
        Start([Start Scheduling]) --> Refresh["Refresh CQI Maps & HARQ Processes"]
        Refresh --> HARQ{Check HARQ Retransmissions}
        HARQ -- "Retransmissions needed" --> Alloc1["Allocate resources for retransmissions"]
        HARQ -- "No retransmissions" --> Continue
        Alloc1 --> Continue["Continue with new transmissions"]
        Continue --> SortUE["Sort UEs by Channel Quality (CQI/MCS)"]
        SortUE --> AllocDL["Allocate DL resources to highest CQI UEs first"]
        AllocDL --> AllocUL["Allocate UL resources to highest CQI UEs first"]
        AllocUL --> UpdateInfo["Update scheduling information"]
        UpdateInfo --> End([End Scheduling])
    end
```

The key difference between the Max Rate Scheduler and other schedulers lies in the sorting criteria. While the Proportional Fair Scheduler aims to balance throughput and fairness, and the Max Weight Scheduler uses various metrics for prioritization, the Max Rate Scheduler simply sorts UEs by their channel quality to maximize data rates.

Sources: [src/mmwave/model/mmwave-flex-tti-maxrate-mac-scheduler.cc:804-855]()

### Resource Allocation

The scheduler allocates OFDM symbols to UEs based on their reported channel quality. The allocation process involves:

1. Processing HARQ retransmissions first
2. Sorting UEs by their CQI values
3. Allocating symbols to UEs with the highest CQI values
4. Calculating the appropriate MCS and TB (Transport Block) size for each allocation

Sources: [src/mmwave/model/mmwave-flex-tti-maxrate-mac-scheduler.cc:750-802]()

## Configuration Parameters

The Max Rate Scheduler can be configured with several parameters through NS-3 attributes:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `CqiTimerThreshold` | UInt | 100 | Number of TTIs for which a CQI is valid |
| `HarqEnabled` | Bool | false | Enable/disable HARQ functionality |
| `FixedMcsDl` | Bool | false | Use a fixed MCS for downlink |
| `McsDefaultDl` | UInt | 1 | Default MCS value for downlink if fixed |
| `FixedMcsUl` | Bool | false | Use a fixed MCS for uplink |
| `McsDefaultUl` | UInt | 1 | Default MCS value for uplink if fixed |
| `DlSchedOnly` | Bool | false | Schedule only downlink traffic |
| `UlSchedOnly` | Bool | false | Schedule only uplink traffic |
| `FixedTti` | Bool | false | Use fixed slot size |
| `SymPerSlot` | UInt | 6 | Number of symbols per slot if fixed TTI is enabled |

Sources: [src/mmwave/model/mmwave-flex-tti-maxrate-mac-scheduler.cc:212-272]()

## Usage Example

To use the Max Rate Scheduler in an NS-3 simulation, you need to create and configure the scheduler through the mmWave helper. Here's a conceptual example of how to use it:

1. Create a mmWave helper object
2. Set the scheduler type to `MmWaveFlexTtiMaxRateMacScheduler`
3. Configure scheduler parameters if needed
4. Create and set up the network topology
5. Run the simulation

## Performance Characteristics

The Max Rate Scheduler provides:

- **High System Throughput**: By prioritizing UEs with the best channel conditions, the overall system throughput is maximized
- **Low Fairness**: UEs with poor channel conditions may experience starvation
- **Efficient Resource Utilization**: Resources are allocated to UEs that can use them most efficiently

This scheduler is most suitable for applications where maximizing the overall system throughput is more important than ensuring fairness among users, such as in certain bulk data transfer scenarios or in testing the maximum capacity of a network.

## Implementation Details

The Max Rate Scheduler is implemented in the following files:

- `src/mmwave/model/mmwave-flex-tti-maxrate-mac-scheduler.h`: Header file with class declaration
- `src/mmwave/model/mmwave-flex-tti-maxrate-mac-scheduler.cc`: Implementation file

The scheduler inherits most of its functionality from the `MmWaveFlexTtiMacScheduler` base class, with specific modifications to the sorting and prioritization logic to focus on maximizing throughput based on channel quality.

Sources: [src/mmwave/model/mmwave-flex-tti-maxrate-mac-scheduler.cc:8-33]()

---

# Page: Max Weight Scheduler

# Max Weight Scheduler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mmwave/model/mmwave-flex-tti-mac-scheduler.cc](src/mmwave/model/mmwave-flex-tti-mac-scheduler.cc)
- [src/mmwave/model/mmwave-flex-tti-mac-scheduler.h](src/mmwave/model/mmwave-flex-tti-mac-scheduler.h)
- [src/mmwave/model/mmwave-flex-tti-maxrate-mac-scheduler.cc](src/mmwave/model/mmwave-flex-tti-maxrate-mac-scheduler.cc)
- [src/mmwave/model/mmwave-flex-tti-maxweight-mac-scheduler.cc](src/mmwave/model/mmwave-flex-tti-maxweight-mac-scheduler.cc)
- [src/mmwave/model/mmwave-flex-tti-maxweight-mac-scheduler.h](src/mmwave/model/mmwave-flex-tti-maxweight-mac-scheduler.h)
- [src/mmwave/model/mmwave-flex-tti-pf-mac-scheduler.cc](src/mmwave/model/mmwave-flex-tti-pf-mac-scheduler.cc)

</details>



## Overview

The Max Weight Scheduler is one of the scheduling algorithms available in the mmWave module for ns-3, specifically designed for resource allocation in mmWave networks. It prioritizes flows based on calculated weights through different algorithms, providing flexibility in balancing network efficiency and user fairness. This scheduler extends the FlexTTI framework for flexible-sized transmission time intervals.

For other schedulers, see [Proportional Fair Scheduler](#9.2) and [Max Rate Scheduler](#9.3). For the general Flex TTI scheduler framework, see [Flex TTI Scheduler](#9.1).

Sources: [src/mmwave/model/mmwave-flex-tti-maxweight-mac-scheduler.h:28-63](), [src/mmwave/model/mmwave-flex-tti-maxweight-mac-scheduler.cc:8-32]()

## Architecture

The Max Weight Scheduler inherits from the core Flex TTI scheduler framework, maintaining the ability to allocate variable-sized TTIs (Time Transmission Intervals) while implementing a weight-based prioritization mechanism.

### Class Hierarchy

```mermaid
classDiagram
    class MmWaveMacScheduler {
        <<abstract>>
        +ConfigureCommonParameters()
        +SetMacSchedSapUser()
        +SetMacCschedSapUser()
        +GetMacSchedSapProvider()
        +GetMacCschedSapProvider()
    }
    
    class MmWaveFlexTtiMacScheduler {
        -m_harqOn: bool
        -m_fixedMcsDl: bool
        -m_fixedMcsUl: bool
        -m_fixedTti: bool
        -m_symPerSlot: uint8_t
        +DoSchedTriggerReq()
        +CalcMinTbSizeNumSym()
        +RefreshHarqProcesses()
    }
    
    class MmWaveFlexTtiMaxWeightMacScheduler {
        -m_algorithm: AlgType
        -m_flowHeap: vector<FlowStats*>
        +static CompareFlowWeightsEdf()
        +static CompareFlowWeightsDeliveryDebt()
        +DoSchedDlTriggerReq()
        +DoSchedUlTriggerReq()
    }
    
    MmWaveMacScheduler <|-- MmWaveFlexTtiMacScheduler
    MmWaveFlexTtiMacScheduler <|-- MmWaveFlexTtiMaxWeightMacScheduler
```

The Max Weight scheduler extends the FlexTTI framework by implementing weight-based prioritization algorithms for different traffic flows. It utilizes the Service Access Points (SAPs) from the base classes to interface with other components of the mmWave protocol stack.

Sources: [src/mmwave/model/mmwave-flex-tti-maxweight-mac-scheduler.h:28-462](), [src/mmwave/model/mmwave-flex-tti-mac-scheduler.h:46-340]()

### Internal Data Structures

```mermaid
classDiagram
    class MmWaveFlexTtiMaxWeightMacScheduler {
        -m_algorithm: AlgType
        -m_flowHeap: vector<FlowStats*>
    }
    
    class FlowStats {
        +m_isUplink: bool
        +m_ueSchedInfo: UeSchedInfo*
        +m_lcid: uint8_t
        +m_arrivalRate: double
        +m_grantedRate: double
        +m_qci: uint8_t
        +m_txQueueHolDelay: double
        +m_deadlineUs: double
        +m_totalBufSize: uint32_t
        +m_totalSchedSize: uint32_t
    }
    
    class UeSchedInfo {
        +m_rnti: uint16_t
        +m_dlMcs: uint8_t
        +m_ulMcs: uint8_t
        +m_maxDlSymbols: uint8_t
        +m_maxUlSymbols: uint8_t
        +m_flowStatsDl: vector<FlowStats>
        +m_flowStatsUl: vector<FlowStats>
    }
    
    MmWaveFlexTtiMaxWeightMacScheduler --> FlowStats: uses
    FlowStats --> UeSchedInfo: references
```

The scheduler maintains information about each flow (logical channel) in `FlowStats` objects, which are owned by `UeSchedInfo` objects that track per-user scheduling information. The flows are prioritized using a heap data structure based on their calculated weights.

Sources: [src/mmwave/model/mmwave-flex-tti-maxweight-mac-scheduler.h:72-123](), [src/mmwave/model/mmwave-flex-tti-maxweight-mac-scheduler.h:125-183]()

## Weight Calculation Algorithms

The Max Weight Scheduler supports two algorithms for calculating weights to prioritize flows:

1. **Earliest Deadline First (EDF)**: Prioritizes flows based on their relative deadlines
2. **Delivery Debt**: Prioritizes flows based on the difference between arrival rate and granted rate

### EDF Algorithm

The EDF algorithm calculates the weight of a flow using:

```
relative deadline = deadline - current queue head-of-line delay
```

Flows with smaller relative deadlines get higher priority. This approach is particularly effective for delay-sensitive applications.

Sources: [src/mmwave/model/mmwave-flex-tti-maxweight-mac-scheduler.h:217-222]()

### Delivery Debt Algorithm

The Delivery Debt algorithm calculates the weight as:

```
debt = (arrival_rate / (1 - error_probability)) - granted_rate
```

This approach favors flows that haven't received their fair share of resources relative to their arrival rates, accounting for transmission errors. Flows with larger debt values receive higher priority.

Sources: [src/mmwave/model/mmwave-flex-tti-maxweight-mac-scheduler.h:224-228]()

## Scheduler Operation

### Flow Prioritization Process

```mermaid
flowchart TD
    Start["Scheduling Trigger"] --> CollectInfo["Collect UE & Flow Information"]
    CollectInfo --> ProcessHARQ["Process HARQ Feedback"]
    ProcessHARQ --> CalculateWeights["Calculate Flow Weights"]
    
    subgraph "Weight Calculation"
        CalculateWeights --> AlgorithmCheck{"Algorithm Type?"}
        AlgorithmCheck -- "EDF" --> CalcEDF["Calculate Based on Relative Deadline"]
        AlgorithmCheck -- "Delivery Debt" --> CalcDebt["Calculate Based on Rate Difference"]
    end
    
    CalcEDF --> SortFlows["Sort Flows by Weight"]
    CalcDebt --> SortFlows
    
    SortFlows --> AllocateResources["Allocate Resources to Prioritized Flows"]
    AllocateResources --> CreateSchedule["Create Schedule Configuration"]
    CreateSchedule --> End["Finish Scheduling"]
```

The scheduler uses a priority-based approach where each flow's weight is calculated based on the selected algorithm (EDF or Delivery Debt). Flows are then sorted by their weights, and resources are allocated to the highest priority flows first.

Sources: [src/mmwave/model/mmwave-flex-tti-maxweight-mac-scheduler.cc:809-824](), [src/mmwave/model/mmwave-flex-tti-maxweight-mac-scheduler.cc:2165-2192]()

### Resource Allocation

Once flows are prioritized, the scheduler allocates time-frequency resources (symbols in the mmWave context) to each flow based on:

1. The flow's buffer size
2. The user's channel quality (CQI)
3. The selected MCS (Modulation and Coding Scheme)

The scheduler first allocates resources for HARQ retransmissions and then distributes the remaining resources to new transmissions according to the priority order.

Sources: [src/mmwave/model/mmwave-flex-tti-maxweight-mac-scheduler.cc:844-877](), [src/mmwave/model/mmwave-flex-tti-maxweight-mac-scheduler.cc:2193-2224]()

## Configuration Parameters

The Max Weight Scheduler provides several configurable parameters through the ns-3 attribute system:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `Algorithm` | Enum | EDF | Weight calculation algorithm (EDF or DeliveryDebt) |
| `CqiTimerThreshold` | UInteger | 100 | Number of TTIs a CQI is considered valid |
| `HarqEnabled` | Boolean | false | Enable/disable HARQ mechanisms |
| `FixedMcsDl` | Boolean | false | Use fixed MCS for downlink |
| `McsDefaultDl` | UInteger | 1 | Default downlink MCS if fixed |
| `FixedMcsUl` | Boolean | false | Use fixed MCS for uplink |
| `McsDefaultUl` | UInteger | 1 | Default uplink MCS if fixed |
| `DlSchedOnly` | Boolean | false | Schedule only downlink traffic |
| `UlSchedOnly` | Boolean | false | Schedule only uplink traffic |
| `FixedTti` | Boolean | false | Use fixed-size TTIs |
| `SymPerSlot` | UInteger | 6 | Number of symbols per slot in fixed TTI mode |

These parameters can be configured when setting up a simulation to test different scheduling strategies and their impact on network performance.

Sources: [src/mmwave/model/mmwave-flex-tti-maxweight-mac-scheduler.cc:212-279]()

## Integration with Protocol Stack

```mermaid
graph TB
    subgraph "Protocol Stack"
        LLC["LLC Layer"]
        RLC["RLC Layer"]
        MAC["MAC Layer"]
        PHY["PHY Layer"]
        
        subgraph "Scheduler Components"
            MmWaveMac["MmWaveEnbMac"] --> SchedSAP["MacSchedSapUser / Provider"]
            SchedSAP <--> MaxWeight["MmWaveFlexTtiMaxWeightMacScheduler"]
            MaxWeight --> SchedConfig["SchedConfigIndParameters"]
        end
        
        LLC --> RLC
        RLC --> MAC
        MAC --> PHY
    end
    
    subgraph "External Inputs"
        ULCqi["UL-CQI Reports"]
        DLCqi["DL-CQI Reports"]
        BSR["Buffer Status Reports"] 
        HARQ["HARQ Feedback"]
    end
    
    ULCqi --> MaxWeight
    DLCqi --> MaxWeight
    BSR --> MaxWeight
    HARQ --> MaxWeight
    
    MaxWeight --> SlotAlloc["Slot Allocation"]
    SlotAlloc --> TTIAlloc["TTI Allocation Info"]
    TTIAlloc --> DCI["DCI Information"]
```

The Max Weight Scheduler interfaces with the rest of the protocol stack through Service Access Points (SAPs). It receives inputs from various sources including:

1. Buffer Status Reports (BSRs) indicating UE buffer sizes
2. CQI reports indicating channel quality
3. HARQ feedback for retransmissions

Based on these inputs and its prioritization algorithm, it produces scheduling decisions that are sent to the MAC layer for execution.

Sources: [src/mmwave/model/mmwave-flex-tti-maxweight-mac-scheduler.cc:38-99](), [src/mmwave/model/mmwave-flex-tti-maxweight-mac-scheduler.cc:101-172]()

## Performance Considerations

The Max Weight Scheduler offers unique advantages and tradeoffs:

- **Delay Sensitivity**: With the EDF algorithm, the scheduler is particularly effective for applications with strict latency requirements, as it prioritizes flows that are closer to their deadlines.

- **Fairness**: Using the Delivery Debt algorithm, the scheduler can ensure long-term fairness by prioritizing flows that haven't received their fair share of resources.

- **Computational Complexity**: The weight calculation and sorting of flows adds computational overhead compared to simpler algorithms like Round Robin.

- **Customization**: The configurable algorithm type allows researchers to tailor the scheduler behavior to different traffic patterns and QoS requirements.

The choice between EDF and Delivery Debt algorithms should be based on the specific requirements of the application scenarios being simulated.

Sources: [src/mmwave/model/mmwave-flex-tti-maxweight-mac-scheduler.h:217-228](), [src/mmwave/model/mmwave-flex-tti-maxweight-mac-scheduler.cc:259-267]()

## Usage Example

The Max Weight Scheduler can be configured in an ns-3 simulation script as follows:

```cpp
// Create helper and scheduler
Ptr<MmWaveHelper> mmwaveHelper = CreateObject<MmWaveHelper>();

// Set scheduler type to Max Weight with EDF algorithm
Config::SetDefault("ns3::MmWaveFlexTtiMaxWeightMacScheduler::Algorithm", 
                  EnumValue(MmWaveFlexTtiMaxWeightMacScheduler::EDF));

// Configure other scheduler parameters
Config::SetDefault("ns3::MmWaveFlexTtiMaxWeightMacScheduler::HarqEnabled", BooleanValue(true));
Config::SetDefault("ns3::MmWaveFlexTtiMaxWeightMacScheduler::FixedTti", BooleanValue(false));

// Set the scheduler type
mmwaveHelper->SetSchedulerType("ns3::MmWaveFlexTtiMaxWeightMacScheduler");

// Install and proceed with simulation
```

This example shows how to configure the Max Weight Scheduler with the EDF algorithm and enable HARQ, while keeping variable-sized TTIs.

---

# Page: Statistics Collection

# Statistics Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lte/helper/mac-tx-stats-calculator.cc](src/lte/helper/mac-tx-stats-calculator.cc)
- [src/lte/helper/mac-tx-stats-calculator.h](src/lte/helper/mac-tx-stats-calculator.h)
- [src/lte/helper/radio-bearer-stats-connector.cc](src/lte/helper/radio-bearer-stats-connector.cc)
- [src/lte/helper/radio-bearer-stats-connector.h](src/lte/helper/radio-bearer-stats-connector.h)
- [src/lte/helper/retx-stats-calculator.cc](src/lte/helper/retx-stats-calculator.cc)
- [src/lte/helper/retx-stats-calculator.h](src/lte/helper/retx-stats-calculator.h)
- [src/mmwave/helper/mmwave-bearer-stats-calculator.cc](src/mmwave/helper/mmwave-bearer-stats-calculator.cc)
- [src/mmwave/helper/mmwave-bearer-stats-calculator.h](src/mmwave/helper/mmwave-bearer-stats-calculator.h)
- [src/mmwave/helper/mmwave-bearer-stats-connector.cc](src/mmwave/helper/mmwave-bearer-stats-connector.cc)
- [src/mmwave/helper/mmwave-bearer-stats-connector.h](src/mmwave/helper/mmwave-bearer-stats-connector.h)

</details>



The Statistics Collection system in the ns3-mmwave module provides a comprehensive framework for gathering, processing, and recording performance metrics during simulations. This enables researchers to collect quantitative data about network behavior, including packet transmission statistics, delays, signal quality measurements, and handover events. This page explains the architecture and usage of the statistics collection components.

## Overview of the Statistics Collection Framework

The statistics collection framework consists of connectors that hook into simulation events and calculators that process and record the data. The system can track metrics at different protocol layers, including RLC, PDCP, and MAC.

```mermaid
graph TD
    subgraph "Simulation Events"
        TS1["PHY Layer Events"]
        TS2["MAC Layer Events"]
        TS3["RLC Layer Events"]
        TS4["PDCP Layer Events"]
        TS5["RRC Layer Events"]
    end
    
    subgraph "Connectors"
        BSC["MmWaveBearerStatsConnector"]
    end
    
    subgraph "Calculators"
        RLC["MmWaveBearerStatsCalculator (RLC)"]
        PDCP["MmWaveBearerStatsCalculator (PDCP)"]
        MC["McStatsCalculator"]
        RETX["RetxStatsCalculator"]
        MACTX["MacTxStatsCalculator"]
    end
    
    subgraph "Output Files"
        RF["RLC Stats Files"]
        PF["PDCP Stats Files"]
        HF["Handover Stats Files"]
        SF["SINR Stats Files"]
        RTF["Retransmission Stats Files"]
        MTF["MAC Tx Stats Files"]
        MCF["Multi-Connectivity Stats Files"]
    end
    
    TS1 --> BSC
    TS2 --> BSC
    TS3 --> BSC
    TS4 --> BSC
    TS5 --> BSC
    
    BSC --> RLC
    BSC --> PDCP
    BSC --> MC
    BSC --> RETX
    BSC --> MACTX
    
    BSC --> HF
    BSC --> SF
    
    RLC --> RF
    PDCP --> PF
    MC --> MCF
    RETX --> RTF
    MACTX --> MTF
```

Sources: [src/mmwave/helper/mmwave-bearer-stats-connector.h:56-70](), [src/mmwave/helper/mmwave-bearer-stats-calculator.h:80-81](), [src/lte/helper/mac-tx-stats-calculator.h:39-40](), [src/lte/helper/retx-stats-calculator.h:39-40]()

## Key Components

### MmWaveBearerStatsConnector

The `MmWaveBearerStatsConnector` class acts as the central hub that connects trace sources in the simulation to the statistics calculators. It:

- Connects to trace sources in the RRC, RLC, PDCP, and PHY layers
- Routes event data to the appropriate statistics calculators
- Directly manages handover and SINR statistics

The connector monitors events such as:
- UE random access procedure completion
- Connection reconfigurations
- Handover events (start and end)
- SINR measurements for mmWave and LTE

```mermaid
classDiagram
    class MmWaveBearerStatsConnector {
        -m_rlcStats: Ptr<MmWaveBearerStatsCalculator>
        -m_pdcpStats: Ptr<MmWaveBearerStatsCalculator>
        -m_mcStats: Ptr<McStatsCalculator>
        -m_connected: bool
        +EnableRlcStats(rlcStats)
        +EnablePdcpStats(pdcpStats)
        +EnableMcStats(mcStats)
        +EnsureConnected()
        -ConnectSrb0Traces()
        -ConnectSrb1TracesUe()
        -ConnectDrbTracesUe()
        -ConnectSrb1TracesEnb()
        -ConnectDrbTracesEnb()
    }
```

Sources: [src/mmwave/helper/mmwave-bearer-stats-connector.h:72-109](), [src/mmwave/helper/mmwave-bearer-stats-connector.cc:296-315]()

### MmWaveBearerStatsCalculator

The `MmWaveBearerStatsCalculator` class calculates and records bearer-level statistics for both RLC and PDCP layers:

- Tracks packet counts (transmitted and received)
- Measures data volumes (bytes transmitted and received)
- Calculates packet delays (mean, standard deviation, min, max)
- Records PDU sizes (mean, standard deviation, min, max)
- Periodically writes statistics to output files

```mermaid
classDiagram
    class MmWaveBearerStatsCalculator {
        -m_startTime: Time
        -m_epochDuration: Time
        -m_aggregatedStats: bool
        -m_protocolType: string
        +UlTxPdu(cellId, imsi, rnti, lcid, packetSize)
        +DlTxPdu(cellId, imsi, rnti, lcid, packetSize)
        +UlRxPdu(cellId, imsi, rnti, lcid, packetSize, delay)
        +DlRxPdu(cellId, imsi, rnti, lcid, packetSize, delay)
        +GetUlTxPackets(imsi, lcid)
        +GetDlTxPackets(imsi, lcid)
        +GetUlDelayStats(imsi, lcid)
        +GetDlDelayStats(imsi, lcid)
        -ShowResults()
        -EndEpoch()
    }
```

Sources: [src/mmwave/helper/mmwave-bearer-stats-calculator.h:80-124](), [src/mmwave/helper/mmwave-bearer-stats-calculator.cc:52-121]()

### Additional Calculators

- **RetxStatsCalculator**: Collects statistics about packet retransmissions
- **MacTxStatsCalculator**: Gathers MAC-level transmission statistics
- **McStatsCalculator**: Tracks statistics related to multi-connectivity

Sources: [src/lte/helper/retx-stats-calculator.h:39-68](), [src/lte/helper/mac-tx-stats-calculator.h:39-62]()

## Data Flow

The statistics collection follows this sequence:

```mermaid
sequenceDiagram
    participant Event as "Simulation Event"
    participant Connector as "MmWaveBearerStatsConnector"
    participant Calculator as "Statistics Calculator"
    participant File as "Output File"
    
    Event->>Connector: Trigger trace source
    Connector->>Connector: Process event data
    Connector->>Calculator: Forward to appropriate calculator
    Calculator->>Calculator: Update statistics
    
    Note over Calculator: At end of epoch
    Calculator->>File: Write aggregated statistics
    Calculator->>Calculator: Reset counters
```

Sources: [src/mmwave/helper/mmwave-bearer-stats-connector.cc:318-374](), [src/mmwave/helper/mmwave-bearer-stats-calculator.cc:322-357](), [src/mmwave/helper/mmwave-bearer-stats-calculator.cc:504-511]()

## Types of Statistics Collected

### Bearer Statistics

Bearer statistics provide information about the data flow at the RLC and PDCP layers:

| Statistic | Description |
|-----------|-------------|
| Tx Packets | Number of transmitted packets |
| Rx Packets | Number of received packets |
| Tx Bytes | Volume of transmitted data |
| Rx Bytes | Volume of received data |
| Delay | Packet latency statistics (mean, std dev, min, max) |
| PDU Size | Size statistics of Protocol Data Units |

Sources: [src/mmwave/helper/mmwave-bearer-stats-calculator.cc:166-319]()

### Handover Statistics

Handover statistics track mobility management events:

| Statistic | Description |
|-----------|-------------|
| Handover Start Time | When a handover procedure begins |
| Handover End Time | When a handover procedure completes |
| Source Cell ID | The cell the UE is leaving |
| Target Cell ID | The cell the UE is moving to |
| IMSI | Identifier of the UE |
| RNTI | Radio Network Temporary Identifier |

Sources: [src/mmwave/helper/mmwave-bearer-stats-connector.cc:623-682]()

### SINR Statistics

SINR (Signal to Interference plus Noise Ratio) measurements:

| Statistic | Description |
|-----------|-------------|
| mmWave SINR | SINR measurements for mmWave links |
| LTE SINR | SINR measurements for LTE links (in dual connectivity) |

Sources: [src/mmwave/helper/mmwave-bearer-stats-connector.cc:493-537]()

### Retransmission Statistics

Statistics about packet retransmissions:

| Statistic | Description |
|-----------|-------------|
| Retransmission Count | Number of times a packet was retransmitted |
| Packet Size | Size of the retransmitted packet |
| LCID | Logical Channel ID |

Sources: [src/lte/helper/retx-stats-calculator.cc:77-109]()

### MAC Transmission Statistics

MAC-level transmission details:

| Statistic | Description |
|-----------|-------------|
| Transmission Count | Number of transmissions per packet |
| Packet Size | Size of the transmitted packet |
| Cell ID | Identifier of the cell |
| RNTI | Radio Network Temporary Identifier |

Sources: [src/lte/helper/mac-tx-stats-calculator.cc:76-106]()

## Configuration Options

The statistics collection system offers various configuration options:

### MmWaveBearerStatsCalculator Configuration

- **StartTime**: When to start collecting statistics (default: 0s)
- **EpochDuration**: How often to aggregate and write statistics (default: 0.25s)
- **AggregatedStats**: Whether to use aggregated or per-event statistics (default: true)
- **Output Filenames**: File paths for storing statistics

Sources: [src/mmwave/helper/mmwave-bearer-stats-calculator.cc:77-119]()

### MmWaveBearerStatsConnector Configuration

- **EnbHandoverStartOutputFilename**: File for eNB handover start events
- **EnbHandoverEndOutputFilename**: File for eNB handover end events
- **UeHandoverStartOutputFilename**: File for UE handover start events
- **UeHandoverEndOutputFilename**: File for UE handover end events
- **CellIdStatsHandoverOutputFilename**: File for cell ID tracking
- **MmWaveSinrOutputFilename**: File for mmWave SINR measurements
- **LteSinrOutputFilename**: File for LTE SINR measurements

Sources: [src/mmwave/helper/mmwave-bearer-stats-connector.cc:241-286]()

## Using the Statistics Collection System

To enable statistics collection in your simulation:

1. Create calculator objects for the types of statistics you want to collect
2. Configure the calculators (output filenames, epoch duration, etc.)
3. Create a connector and enable the statistics types
4. Run your simulation

Example code for enabling RLC and PDCP statistics:

```cpp
// Create statistics calculators
Ptr<MmWaveBearerStatsCalculator> rlcStats = CreateObject<MmWaveBearerStatsCalculator>("RLC");
Ptr<MmWaveBearerStatsCalculator> pdcpStats = CreateObject<MmWaveBearerStatsCalculator>("PDCP");

// Configure calculators
rlcStats->SetAttribute("EpochDuration", TimeValue(Seconds(1.0)));
pdcpStats->SetAttribute("EpochDuration", TimeValue(Seconds(1.0)));

// Create connector and enable statistics
Ptr<MmWaveBearerStatsConnector> statsConnector = CreateObject<MmWaveBearerStatsConnector>();
statsConnector->EnableRlcStats(rlcStats);
statsConnector->EnablePdcpStats(pdcpStats);
```

In practice, statistics collection is often enabled through helper classes:

```cpp
// Create mmWave helper
Ptr<MmWaveHelper> mmwaveHelper = CreateObject<MmWaveHelper>();

// Enable RLC and PDCP traces
mmwaveHelper->EnableRlcTraces();
mmwaveHelper->EnablePdcpTraces();
```

Sources: [src/mmwave/helper/mmwave-bearer-stats-connector.cc:296-315]()

## Output File Formats

### RLC and PDCP Statistics Files (Aggregated Mode)

```
% start end CellId IMSI RNTI LCID nTxPDUs TxBytes nRxPDUs RxBytes delay stdDev min max PduSize stdDev min max
0.0 0.25 1 1 1 3 100 150000 98 147000 0.015 0.002 0.010 0.020 1500 0 1500 1500
```

Sources: [src/mmwave/helper/mmwave-bearer-stats-calculator.cc:347-354](), [src/mmwave/helper/mmwave-bearer-stats-calculator.cc:379-420]()

### Handover Statistics Files

```
time IMSI RNTI sourceCellId targetCellId
10.5 1 1 1 2
```

Sources: [src/mmwave/helper/mmwave-bearer-stats-connector.cc:630-636](), [src/mmwave/helper/mmwave-bearer-stats-connector.cc:655-663]()

### SINR Statistics Files

```
time IMSI/RNTI cellId SINR
5.2 1 1 25.7
```

Sources: [src/mmwave/helper/mmwave-bearer-stats-connector.cc:511-512](), [src/mmwave/helper/mmwave-bearer-stats-connector.cc:535-536]()

### Retransmission Statistics Files

```
time cellId IMSI RNTI LCID packetSize numRetx
7.3 1 1 1 3 1500 2
```

Sources: [src/lte/helper/retx-stats-calculator.cc:90-91]()

### MAC Transmission Statistics Files

```
time cellId RNTI packetSize numTx
6.1 1 1 1500 3
```

Sources: [src/lte/helper/mac-tx-stats-calculator.cc:89-90]()

## Implementation Details

### Trace Connection Mechanism

The `MmWaveBearerStatsConnector` uses NS3's `Config::Connect` mechanism to hook into trace sources:

```cpp
Config::ConnectFailSafe("/NodeList/*/DeviceList/*/LteEnbRrc/NewUeContext",
                      MakeBoundCallback(&MmWaveBearerStatsConnector::NotifyNewUeContextEnb, this));
Config::ConnectFailSafe("/NodeList/*/DeviceList/*/LteUeRrc/RandomAccessSuccessful",
                      MakeBoundCallback(&MmWaveBearerStatsConnector::NotifyRandomAccessSuccessfulUe, this));
```

When a trace source is triggered, the corresponding callback function processes the event data and forwards it to the appropriate calculator.

Sources: [src/mmwave/helper/mmwave-bearer-stats-connector.cc:323-372]()

### Callback Mechanism

The system uses bound callback arguments to pass both event data and calculator references to the callback functions:

```cpp
struct MmWaveBoundCallbackArgument : public SimpleRefCount<MmWaveBoundCallbackArgument>
{
  public:
    Ptr<MmWaveBearerStatsCalculator> stats; // statistics calculator
    uint64_t imsi;                          // imsi
    uint16_t cellId;                        // cellId
};
```

This allows the callback functions to have access to both the event context and the calculator that should process the data.

Sources: [src/mmwave/helper/mmwave-bearer-stats-connector.cc:74-80]()

## Summary

The Statistics Collection system provides comprehensive tools for gathering performance metrics from mmWave network simulations. By connecting to trace sources throughout the protocol stack, it captures a wide range of statistics that provide insights into different aspects of network performance, including data throughput, latency, signal quality, and mobility management.

The modular design with separate connectors and calculators makes the system flexible and extensible, allowing researchers to focus on the specific metrics relevant to their research questions.

---

# Page: Bearer Statistics

# Bearer Statistics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lte/helper/mac-tx-stats-calculator.cc](src/lte/helper/mac-tx-stats-calculator.cc)
- [src/lte/helper/mac-tx-stats-calculator.h](src/lte/helper/mac-tx-stats-calculator.h)
- [src/lte/helper/radio-bearer-stats-connector.cc](src/lte/helper/radio-bearer-stats-connector.cc)
- [src/lte/helper/radio-bearer-stats-connector.h](src/lte/helper/radio-bearer-stats-connector.h)
- [src/lte/helper/retx-stats-calculator.cc](src/lte/helper/retx-stats-calculator.cc)
- [src/lte/helper/retx-stats-calculator.h](src/lte/helper/retx-stats-calculator.h)
- [src/mmwave/helper/mmwave-bearer-stats-connector.cc](src/mmwave/helper/mmwave-bearer-stats-connector.cc)
- [src/mmwave/helper/mmwave-bearer-stats-connector.h](src/mmwave/helper/mmwave-bearer-stats-connector.h)

</details>



This page documents the bearer statistics collection system in the ns3-mmwave module, which provides comprehensive monitoring of radio bearer performance metrics at different protocol layers. The bearer statistics system enables users to capture, log, and analyze key performance indicators for mmWave communications, focusing on packet transmission, reception, and delivery performance.

## Overview

The bearer statistics system consists of connector classes that link network simulation events to statistics calculators, capturing performance metrics at the RLC and PDCP layers for both uplink and downlink transmissions. It also records handover events, signal quality measurements, and other network performance indicators.

```mermaid
graph TB
    subgraph "Bearer Statistics Framework"
        Connector["MmWaveBearerStatsConnector"]
        RlcStats["MmWaveBearerStatsCalculator (RLC)"]
        PdcpStats["MmWaveBearerStatsCalculator (PDCP)"]
        McStats["McStatsCalculator"]
        
        Connector --> |"EnableRlcStats()"| RlcStats
        Connector --> |"EnablePdcpStats()"| PdcpStats
        Connector --> |"EnableMcStats()"| McStats
    end
    
    subgraph "Trace Sources"
        RrcEvents["RRC Events\n- New UE Context\n- Random Access\n- Connection Reconfiguration\n- Handover Start/End"]
        DataEvents["Data Path Events\n- Packet Tx/Rx\n- Protocol Processing"]
        SinrEvents["SINR Reports\n- mmWave SINR\n- LTE SINR"]
    end
    
    subgraph "Output Files"
        RlcFiles["RLC Statistics Files"]
        PdcpFiles["PDCP Statistics Files"]
        HandoverFiles["Handover Statistics Files"]
        SinrFiles["SINR Statistics Files"]
    end
    
    RrcEvents --> Connector
    DataEvents --> Connector
    SinrEvents --> Connector
    
    RlcStats --> RlcFiles
    PdcpStats --> PdcpFiles
    Connector --> HandoverFiles
    Connector --> SinrFiles
```

Sources: [src/mmwave/helper/mmwave-bearer-stats-connector.h:71-478](), [src/mmwave/helper/mmwave-bearer-stats-connector.cc:194-201]()

## Architecture and Components

The bearer statistics system comprises several key components:

### Statistics Connector

The `MmWaveBearerStatsConnector` serves as the central component that connects trace sources to the appropriate statistics calculators. It:

1. Registers with various trace sources in the simulation
2. Routes event data to the correct statistics calculators
3. Manages connections and disconnections during network events (e.g., handovers)
4. Maintains output files for statistics not handled by calculators

```mermaid
classDiagram
    class MmWaveBearerStatsConnector {
        -m_rlcStats: Ptr~MmWaveBearerStatsCalculator~
        -m_pdcpStats: Ptr~MmWaveBearerStatsCalculator~
        -m_mcStats: Ptr~McStatsCalculator~
        -m_connected: bool
        +EnableRlcStats()
        +EnablePdcpStats()
        +EnableMcStats()
        +EnsureConnected()
        -ConnectSrb0Traces()
        -ConnectSrb1TracesUe()
        -ConnectDrbTracesUe()
        -ConnectSrb1TracesEnb()
        -ConnectDrbTracesEnb()
    }
    
    class MmWaveBoundCallbackArgument {
        +stats: Ptr~MmWaveBearerStatsCalculator~
        +imsi: uint64_t
        +cellId: uint16_t
    }
    
    class McMmWaveBoundCallbackArgument {
        +stats: Ptr~McStatsCalculator~
    }
    
    MmWaveBearerStatsConnector --> MmWaveBoundCallbackArgument: creates
    MmWaveBearerStatsConnector --> McMmWaveBoundCallbackArgument: creates
```

Sources: [src/mmwave/helper/mmwave-bearer-stats-connector.h:72-105](), [src/mmwave/helper/mmwave-bearer-stats-connector.cc:194-315]()

### Statistics Calculators

Several calculator classes process and store the statistics:

1. **MmWaveBearerStatsCalculator**: Calculates statistics for RLC and PDCP layers
2. **McStatsCalculator**: Tracks dual connectivity events between LTE and mmWave
3. **RetxStatsCalculator**: Tracks retransmission events
4. **MacTxStatsCalculator**: Tracks MAC layer transmission statistics

### Integration with NS-3 Trace System

The statistics framework uses NS-3's trace system to capture events. The connector attaches to trace sources using the `Config::ConnectFailSafe` mechanism.

```mermaid
sequenceDiagram
    participant Helper as "MmWaveHelper"
    participant Connector as "MmWaveBearerStatsConnector"
    participant Config as "ns3::Config"
    participant RLC as "RLC Layer"
    participant PDCP as "PDCP Layer"
    participant Calculator as "Stats Calculator"
    
    Helper->>Connector: EnableRlcStats(rlcStats)
    Helper->>Connector: EnablePdcpStats(pdcpStats)
    Connector->>Connector: EnsureConnected()
    Connector->>Config: ConnectFailSafe("/NodeList/*/DeviceList/*/LteEnbRrc/NewUeContext", Callback)
    Connector->>Config: ConnectFailSafe("/NodeList/*/DeviceList/*/LteUeRrc/RandomAccessSuccessful", Callback)
    Connector->>Config: ConnectFailSafe(other trace paths...)
    
    Note over RLC: Packet transmission occurs
    RLC-->>Config: Fire trace (Tx/Rx event)
    Config-->>Connector: Execute callback
    Connector->>Calculator: Record statistics (DlTxPdu/UlRxPdu/etc.)
    Calculator->>Calculator: Write to output file
```

Sources: [src/mmwave/helper/mmwave-bearer-stats-connector.cc:318-372]()

## Statistics Collection and Data Flow

The bearer statistics system collects data through a chain of callbacks:

1. **Event Detection**: Network events trigger trace sources
2. **Callback Execution**: The appropriate callback function processes the event data
3. **Statistics Recording**: Event data is passed to the relevant statistics calculator
4. **Output Generation**: Statistics are written to output files

### Callback Structure

For each type of event, a specialized callback function processes the data:

```mermaid
graph LR
    subgraph "Trace Sources"
        TX["Packet Transmission"]
        RX["Packet Reception"]
        HO["Handover Events"]
        SINR["SINR Reports"]
    end
    
    subgraph "Callback Functions"
        DlTx["DlTxPduCallback"]
        UlTx["UlTxPduCallback"]
        DlRx["DlRxPduCallback"]
        UlRx["UlRxPduCallback"]
        HOStart["NotifyHandoverStart"]
        HOEnd["NotifyHandoverEndOk"]
        SINRReport["NotifyMmWaveSinr/NotifyLteSinr"]
    end
    
    subgraph "Statistics Calculators"
        RLC["MmWaveBearerStatsCalculator (RLC)"]
        PDCP["MmWaveBearerStatsCalculator (PDCP)"]
        HOStats["Handover Statistics"]
        SINRStats["SINR Statistics"]
    end
    
    TX --> DlTx
    TX --> UlTx
    RX --> DlRx
    RX --> UlRx
    HO --> HOStart
    HO --> HOEnd
    SINR --> SINRReport
    
    DlTx --> RLC
    DlTx --> PDCP
    UlTx --> RLC
    UlTx --> PDCP
    DlRx --> RLC
    DlRx --> PDCP
    UlRx --> RLC
    UlRx --> PDCP
    
    HOStart --> HOStats
    HOEnd --> HOStats
    SINRReport --> SINRStats
```

Sources: [src/mmwave/helper/mmwave-bearer-stats-connector.cc:96-168](), [src/mmwave/helper/mmwave-bearer-stats-connector.cc:377-501]()

### Connection Management

The system intelligently manages connections to trace sources:

1. **Initial Connection**: Occurs when statistics collection is enabled via the helper
2. **Radio Bearer Connection**: Traces for specific radio bearers are connected when they are established
3. **Handover Handling**: During handovers, traces are disconnected from the source cell and connected to the target cell

Sources: [src/mmwave/helper/mmwave-bearer-stats-connector.cc:708-813](), [src/mmwave/helper/mmwave-bearer-stats-connector.cc:845-963]()

## Output Files and Formats

The statistics system produces multiple output files:

| File Type | Default Filename | Description | Content Format |
|-----------|------------------|-------------|----------------|
| RLC Statistics | Set by RLC calculator | RLC layer packet statistics | `time cellId imsi rnti lcid packetSize [delay]` |
| PDCP Statistics | Set by PDCP calculator | PDCP layer packet statistics | `time cellId imsi rnti lcid packetSize [delay]` |
| eNB Handover Start | EnbHandoverStartStats.txt | Records when handovers start at eNB | `time imsi rnti sourceCellId targetCellId` |
| eNB Handover End | EnbHandoverEndStats.txt | Records when handovers complete at eNB | `time imsi rnti targetCellId` |
| UE Handover Start | UeHandoverStartStats.txt | Records when handovers start at UE | `time imsi rnti sourceCellId targetCellId` |
| UE Handover End | UeHandoverEndStats.txt | Records when handovers complete at UE | `time imsi rnti targetCellId` |
| Cell ID Tracking | CellIdStatsHandover.txt | Tracks current cell ID for UEs | `time imsi rnti cellId` |
| mmWave SINR | MmWaveSinrTime.txt | Records mmWave SINR measurements | `time imsi cellId sinr_dB` |
| LTE SINR | LteSinrTime.txt | Records LTE SINR measurements | `time rnti cellId sinr` |

Sources: [src/mmwave/helper/mmwave-bearer-stats-connector.cc:507-513](), [src/mmwave/helper/mmwave-bearer-stats-connector.cc:528-536](), [src/mmwave/helper/mmwave-bearer-stats-connector.cc:623-682]()

## Usage Example

To enable bearer statistics collection in a simulation:

1. Create the statistics calculators
2. Configure the statistics connector
3. Enable the desired statistics via the MmWaveHelper

```cpp
// Create statistics calculator objects
Ptr<MmWaveBearerStatsCalculator> rlcStats = CreateObject<MmWaveBearerStatsCalculator>();
Ptr<MmWaveBearerStatsCalculator> pdcpStats = CreateObject<MmWaveBearerStatsCalculator>();

// Configure file names if needed
rlcStats->SetDlOutputFilename("DlRlcStats.txt");
rlcStats->SetUlOutputFilename("UlRlcStats.txt");
pdcpStats->SetDlOutputFilename("DlPdcpStats.txt");
pdcpStats->SetUlOutputFilename("UlPdcpStats.txt");

// Enable statistics via MmWaveHelper
Ptr<MmWaveHelper> helper = CreateObject<MmWaveHelper>();
helper->EnableRlcStats(rlcStats);
helper->EnablePdcpStats(pdcpStats);

// For handover, SINR, and other statistics, they will be automatically collected
// once RLC/PDCP statistics are enabled
```

## Configuration Options

The `MmWaveBearerStatsConnector` class provides several configuration attributes:

| Attribute | Description | Default |
|-----------|-------------|---------|
| EnbHandoverStartOutputFilename | File for eNB handover start events | EnbHandoverStartStats.txt |
| EnbHandoverEndOutputFilename | File for eNB handover end events | EnbHandoverEndStats.txt |
| UeHandoverStartOutputFilename | File for UE handover start events | UeHandoverStartStats.txt |
| UeHandoverEndOutputFilename | File for UE handover end events | UeHandoverEndStats.txt |
| CellIdStatsHandoverOutputFilename | File for cell ID tracking | CellIdStatsHandover.txt |
| MmWaveSinrOutputFilename | File for mmWave SINR statistics | MmWaveSinrTime.txt |
| LteSinrOutputFilename | File for LTE SINR statistics | LteSinrTime.txt |

Sources: [src/mmwave/helper/mmwave-bearer-stats-connector.cc:241-286]()

## Internal Workings

### Trace Connection Process

The trace connection process is handled by the `EnsureConnected` method, which connects to all relevant trace sources in the simulation:

1. UE and eNB RRC events (connection establishment, reconfiguration, handovers)
2. Data path events (packet transmission and reception)
3. Signal quality measurements (SINR reporting)

Sources: [src/mmwave/helper/mmwave-bearer-stats-connector.cc:318-372]()

### Bearer-specific Traces

Different types of radio bearers are connected differently:

1. **SRB0 (Signaling Radio Bearer 0)**: Connected in `ConnectSrb0Traces`
2. **SRB1 (Signaling Radio Bearer 1)**: Connected in `ConnectSrb1TracesUe` and `ConnectSrb1TracesEnb`
3. **DRBs (Data Radio Bearers)**: Connected in `ConnectDrbTracesUe` and `ConnectDrbTracesEnb`

The system tracks which bearers have been connected to avoid duplicate connections.

Sources: [src/mmwave/helper/mmwave-bearer-stats-connector.cc:703-813](), [src/mmwave/helper/mmwave-bearer-stats-connector.cc:845-913]()

## Relationship with LTE Statistics

The mmWave bearer statistics system is an extension of the LTE radio bearer statistics framework, with additional capabilities for mmWave-specific metrics and dual-connectivity scenarios. The key differences include:

1. Support for mmWave SINR measurements
2. Support for tracking transitions between LTE and mmWave networks
3. Enhanced handover statistics for multi-RAT scenarios

Sources: [src/lte/helper/radio-bearer-stats-connector.h:57-354](), [src/mmwave/helper/mmwave-bearer-stats-connector.h:72-478]()

---

# Page: PHY Statistics

# PHY Statistics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mmwave/helper/mmwave-bearer-stats-calculator.cc](src/mmwave/helper/mmwave-bearer-stats-calculator.cc)
- [src/mmwave/helper/mmwave-bearer-stats-calculator.h](src/mmwave/helper/mmwave-bearer-stats-calculator.h)
- [src/mmwave/helper/mmwave-mac-trace.cc](src/mmwave/helper/mmwave-mac-trace.cc)
- [src/mmwave/helper/mmwave-mac-trace.h](src/mmwave/helper/mmwave-mac-trace.h)
- [src/mmwave/helper/mmwave-phy-trace.cc](src/mmwave/helper/mmwave-phy-trace.cc)
- [src/mmwave/helper/mmwave-phy-trace.h](src/mmwave/helper/mmwave-phy-trace.h)

</details>



## Purpose and Scope

This document describes the physical layer (PHY) statistics collection and tracing capabilities in the ns3-mmwave module. It covers the classes and mechanisms used to collect, process, and output PHY-related metrics during simulations. For information about bearer statistics at higher layers (RLC, PDCP), see [Bearer Statistics](#10.1).

## Overview

The mmWave module provides comprehensive PHY-layer statistics gathering mechanisms that allow researchers to collect detailed information about physical layer performance. These statistics include packet reception information, SINR values, transmission parameters, and error rates for both uplink and downlink communications.

The PHY statistics system consists of several trace collection classes that:
1. Connect to PHY-layer events through callback functions
2. Process and aggregate statistics
3. Output results to formatted text files for post-simulation analysis

Sources: [src/mmwave/helper/mmwave-phy-trace.h:48-111](), [src/mmwave/helper/mmwave-phy-trace.cc:48-115]()

## Key Classes and Components

### PHY Tracing Classes

The primary class for PHY statistics collection is `MmWavePhyTrace`, which provides trace sources and listeners for various PHY layer events.

```mermaid
classDiagram
    class MmWavePhyTrace {
        +SetPhyRxOutputFilename(string)
        +SetUlPhyTxOutputFilename(string)
        +SetDlPhyTxOutputFilename(string)
        +ReportCurrentCellRsrpSinrCallback()
        +ReportDownLinkTBSize()
        +RxPacketTraceUeCallback()
        +RxPacketTraceEnbCallback()
        +ReportUlPhyTransmissionCallback()
        +ReportDlPhyTransmissionCallback()
        -m_rxPacketTraceFile
        -m_rxPacketTraceFilename
        -m_ulPhyTraceFile
        -m_ulPhyTraceFilename
        -m_dlPhyTraceFile
        -m_dlPhyTraceFilename
    }
    
    class MmWaveMacTrace {
        +SetOutputFilename(string)
        +ReportEnbSchedulingInfo()
        -m_schedAllocTraceFile
        -m_schedAllocTraceFilename
    }
    
    class MmWaveBearerStatsCalculator {
        +UlTxPdu()
        +UlRxPdu()
        +DlTxPdu()
        +DlRxPdu()
        +GetUlTxPackets()
        +GetUlRxPackets()
        +GetDlTxPackets()
        +GetDlRxPackets()
        +ShowResults()
        -m_ulCellId
        -m_dlCellId
        -m_ulTxPackets
        -m_ulRxPackets
        -m_dlTxPackets
        -m_dlRxPackets
    }
    
    MmWavePhyTrace --> "uses" MmWaveMacTrace
    MmWaveBearerStatsCalculator --> "complements" MmWavePhyTrace
```

Sources: [src/mmwave/helper/mmwave-phy-trace.h:48-111](), [src/mmwave/helper/mmwave-mac-trace.h:43-72](), [src/mmwave/helper/mmwave-bearer-stats-calculator.h:80-451]()

## PHY Statistics Collection

### Types of Statistics Collected

The PHY statistics system collects various metrics from different perspectives:

| Statistic Type | Description | Collection Point |
|----------------|-------------|------------------|
| Packet Reception | SINR, corruption status, TB size, MCS | UE and eNB |
| PHY Transmission | Frame/subframe/slot numbers, RNTI, symbols, transmission type | UE and eNB |
| RSRP/SINR | Reference signal received power and signal-to-interference-plus-noise ratio | UE |
| Transport Block Size | Size of transport blocks | DL to UE |

Sources: [src/mmwave/helper/mmwave-phy-trace.cc:242-313]()

### Data Flow in Statistics Collection

The following diagram illustrates how PHY statistics are collected and processed in the simulation:

```mermaid
flowchart TD
    A["PHY Layer Events"] --> B["Trace Sources/Callbacks"]
    B --> C["MmWavePhyTrace"]
    C --> D["Statistics Processing"]
    D --> E["Trace Files"]
    
    subgraph "Events"
        A
    end
    
    subgraph "Connection"
        B
    end
    
    subgraph "Collection"
        C
    end
    
    subgraph "Processing"
        D
    end
    
    subgraph "Output"
        E
    end
    
    F["UE PHY Rx Event"] --> G["RxPacketTraceUeCallback"]
    G --> C
    
    H["eNB PHY Rx Event"] --> I["RxPacketTraceEnbCallback"]
    I --> C
    
    J["UL PHY Tx Event"] --> K["ReportUlPhyTransmissionCallback"]
    K --> C
    
    L["DL PHY Tx Event"] --> M["ReportDlPhyTransmissionCallback"]
    M --> C
```

Sources: [src/mmwave/helper/mmwave-phy-trace.cc:196-239](), [src/mmwave/helper/mmwave-phy-trace.cc:242-313]()

## Trace Output Formats

The PHY statistics system generates multiple output files, each with a specific format:

### RX Packet Trace (RxPacketTrace.txt)

This file records detailed information about packet reception at both UE and eNB sides:

```
DL/UL time frame subF slot 1stSym symbol# cellId rnti ccId tbSize mcs rv SINR(dB) corrupt TBler
```

Each column represents:
- DL/UL: Direction (Downlink or Uplink)
- time: Simulation time in seconds
- frame/subF/slot: Frame, subframe, and slot numbers
- 1stSym: First symbol index
- symbol#: Number of symbols
- cellId: Cell identifier
- rnti: Radio Network Temporary Identifier
- ccId: Component Carrier ID
- tbSize: Transport Block size
- mcs: Modulation and Coding Scheme
- rv: Redundancy Version
- SINR(dB): Signal-to-Interference-plus-Noise Ratio in dB
- corrupt: Packet corruption flag (0 or 1)
- TBler: Transport Block Error Rate

Sources: [src/mmwave/helper/mmwave-phy-trace.cc:246-265](), [src/mmwave/helper/mmwave-phy-trace.cc:283-301]()

### PHY Transmission Traces (UlPhyTransmissionTrace.txt, DlPhyTransmissionTrace.txt)

These files record transmission parameters for uplink and downlink:

```
frame subF slot rnti firstSym numSym type tddMode retxNum ccId
```

Each column represents:
- frame/subF/slot: Frame, subframe, and slot numbers
- rnti: Radio Network Temporary Identifier
- firstSym: First symbol index
- numSym: Number of symbols
- type: Transmission type
- tddMode: TDD mode
- retxNum: Retransmission number
- ccId: Component Carrier ID

Sources: [src/mmwave/helper/mmwave-phy-trace.cc:199-215](), [src/mmwave/helper/mmwave-phy-trace.cc:222-238]()

## Relationship to Other Statistics Components

The PHY statistics system works alongside other statistics collection mechanisms in the mmWave module:

```mermaid
graph TD
    subgraph "Statistics Collection System"
        A["MmWavePhyTrace"] --> B["PHY Layer Statistics"]
        C["MmWaveMacTrace"] --> D["MAC Layer Statistics"]
        E["MmWaveBearerStatsCalculator"] --> F["RLC/PDCP Layer Statistics"]
        
        B --"complements"--> D
        D --"complements"--> F
    end
    
    subgraph "Simulation Components"
        G["MmWaveSpectrumPhy"]
        H["MmWaveEnbPhy/MmWaveUePhy"]
        I["MmWaveEnbMac/MmWaveUeMac"]
        J["RLC/PDCP Layers"]
        
        G --> H
        H --> I
        I --> J
    end
    
    G --"reports to"--> A
    H --"reports to"--> A
    I --"reports to"--> C
    J --"reports to"--> E
```

Sources: [src/mmwave/helper/mmwave-phy-trace.h:48-111](), [src/mmwave/helper/mmwave-mac-trace.h:43-72](), [src/mmwave/helper/mmwave-bearer-stats-calculator.h:80-451]()

## Using the PHY Statistics System

### Configuration

The PHY statistics system can be configured through attributes:

| Attribute | Description | Default Value |
|-----------|-------------|---------------|
| OutputFilename | Name of the RX packet trace file | RxPacketTrace.txt |
| UlPhyTransmissionFilename | Name of the UL PHY transmission trace file | UlPhyTransmissionTrace.txt |
| DlPhyTransmissionFilename | Name of the DL PHY transmission trace file | DlPhyTransmissionTrace.txt |

Sources: [src/mmwave/helper/mmwave-phy-trace.cc:76-95]()

### Example Configuration

To configure the PHY statistics system in a simulation script:

1. Create an instance of `MmWavePhyTrace`
2. Configure the output filenames
3. Connect the trace sources to the appropriate callbacks

The statistics will then be collected and written to the specified files during the simulation.

## Implementation Details

### Callback Functions

The main callback functions used for PHY statistics collection are:

1. **RxPacketTraceUeCallback**: Records downlink packet reception at UE
   - Captures SINR, error indicators, and packet details

2. **RxPacketTraceEnbCallback**: Records uplink packet reception at eNB
   - Similar to UE callback but for uplink direction

3. **ReportUlPhyTransmissionCallback**: Records UL PHY transmission parameters
   - Captures frame/slot/subframe, symbols, and transmission type

4. **ReportDlPhyTransmissionCallback**: Records DL PHY transmission parameters
   - Similar to UL callback but for downlink direction

5. **ReportCurrentCellRsrpSinrCallback**: Records RSRP and SINR values

Sources: [src/mmwave/helper/mmwave-phy-trace.cc:122-130](), [src/mmwave/helper/mmwave-phy-trace.cc:196-239](), [src/mmwave/helper/mmwave-phy-trace.cc:242-313]()

### Data Structures

The key structure used to pass PHY reception data is `RxPacketTraceParams`, which contains fields for:
- Frame, subframe, and slot numbers
- RNTI and Cell ID
- Transport Block size and MCS
- SINR values
- Error indicators

Sources: [src/mmwave/helper/mmwave-phy-trace.cc:242-276]()

## Summary

The PHY statistics system in the ns3-mmwave module provides a comprehensive framework for collecting, processing, and analyzing physical layer performance metrics. It offers detailed insight into signal quality, packet reception, and transmission parameters for both uplink and downlink communications, making it a valuable tool for evaluating mmWave network performance under different conditions.

---

# Page: Helper Classes

# Helper Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mmwave/helper/mmwave-helper.cc](src/mmwave/helper/mmwave-helper.cc)
- [src/mmwave/helper/mmwave-helper.h](src/mmwave/helper/mmwave-helper.h)
- [src/mmwave/helper/mmwave-point-to-point-epc-helper.cc](src/mmwave/helper/mmwave-point-to-point-epc-helper.cc)
- [src/mmwave/helper/mmwave-point-to-point-epc-helper.h](src/mmwave/helper/mmwave-point-to-point-epc-helper.h)
- [src/mmwave/model/mmwave-enb-phy.h](src/mmwave/model/mmwave-enb-phy.h)
- [src/mmwave/model/mmwave-spectrum-phy.cc](src/mmwave/model/mmwave-spectrum-phy.cc)
- [src/mmwave/model/mmwave-spectrum-phy.h](src/mmwave/model/mmwave-spectrum-phy.h)

</details>



This page documents the helper classes in the ns3-mmwave module that facilitate the setup and configuration of mmWave network simulations. Helper classes abstract away the complexity of creating and connecting network components, allowing users to quickly establish functioning simulations with minimal code.

For information about specific physical layer components, see [PHY Layer](#3), and for radio resource control details, see [RRC Layer](#6).

## Overview of Helper Classes

The ns3-mmwave module provides two primary helper classes:

1. **MmWaveHelper** - The main helper for configuring and installing mmWave network devices and their associated components
2. **MmWavePointToPointEpcHelper** - A specialized helper for setting up the Evolved Packet Core (EPC) infrastructure to support mmWave networks

These helper classes work together to create end-to-end mmWave network simulations with minimal configuration code.

## MmWaveHelper

The `MmWaveHelper` class is the central configuration point for mmWave simulations. It provides methods to create and install mmWave network devices on nodes, configure channel models, setup beamforming, and manage many other aspects of the mmWave network.

### Key Responsibilities

- Installation of mmWave UE (User Equipment) and eNB (evolved NodeB) devices on nodes
- Configuration of channel models, propagation loss models, and spectrum channels
- Setup of protocol stacks for mmWave devices
- Management of carrier aggregation
- Configuration of beamforming models and antenna arrays
- Creation of X2 interfaces between eNBs
- Helper for dual connectivity scenarios

### Class Structure and Attributes

```mermaid
classDiagram
    class MmWaveHelper {
        -m_componentCarrierPhyParams: map<uint8_t, MmWaveComponentCarrier>
        -m_channel: map<uint8_t, SpectrumChannel>
        -m_pathlossModel: map<uint8_t, PropagationLossModel>
        -m_enbNetDeviceFactory: ObjectFactory
        -m_ueNetDeviceFactory: ObjectFactory
        -m_schedulerFactory: ObjectFactory
        -m_lteSchedulerFactory: ObjectFactory
        -m_uePhasedArrayModelFactory: ObjectFactory
        -m_enbPhasedArrayModelFactory: ObjectFactory
        -m_bfModelFactory: ObjectFactory
        +InstallEnbDevice(nodes: NodeContainer): NetDeviceContainer
        +InstallUeDevice(nodes: NodeContainer): NetDeviceContainer
        +InstallMcUeDevice(nodes: NodeContainer): NetDeviceContainer
        +SetPathlossModelType(type: string): void
        +SetChannelModelType(type: string): void
        +SetSchedulerType(type: string): void
        +SetBeamformingModelType(type: string): void
        +AddX2Interface(enb1: Ptr<Node>, enb2: Ptr<Node>): void
        +AttachToClosestEnb(ues: NetDeviceContainer, enbs: NetDeviceContainer): void
    }
```

Sources: [src/mmwave/helper/mmwave-helper.h:97-519](). [src/mmwave/helper/mmwave-helper.cc:80-111]().

### Configuration Options

The `MmWaveHelper` class provides numerous attributes to configure different aspects of the mmWave network:

| Attribute | Description | Default Value |
|-----------|-------------|---------------|
| PathlossModel | Type of path-loss model to use | "ns3::ThreeGppUmaPropagationLossModel" |
| ChannelModel | Type of channel model to use | "ns3::ThreeGppSpectrumPropagationLossModel" |
| Scheduler | Scheduler type for mmWave eNBs | "ns3::MmWaveFlexTtiMacScheduler" |
| BeamformingModel | Type of beamforming model | "ns3::MmWaveSvdBeamforming" |
| HarqEnabled | Enable/disable Hybrid ARQ | true |
| RlcAmEnabled | Enable/disable RLC Acknowledged Mode | false |
| UseIdealRrc | Use ideal or real RRC | false |
| UseCa | Enable Carrier Aggregation for mmWave | false |
| NumberOfComponentCarriers | Number of mmWave component carriers | 1 |

Sources: [src/mmwave/helper/mmwave-helper.cc:121-272]().

### Installation Methods

The `MmWaveHelper` provides methods to install mmWave devices on nodes:

```mermaid
flowchart TD
    subgraph "MmWaveHelper Installation Methods"
        A["InstallEnbDevice(NodeContainer)"] --> B["InstallSingleEnbDevice(Node)"]
        C["InstallUeDevice(NodeContainer)"] --> D["InstallSingleUeDevice(Node)"]
        E["InstallMcUeDevice(NodeContainer)"] --> F["InstallSingleMcUeDevice(Node)"]
        G["InstallInterRatHoCapableUeDevice(NodeContainer)"] --> H["InstallSingleInterRatHoCapableUeDevice(Node)"]
    end
    
    B --> I["Creates MmWaveEnbNetDevice"]
    B --> J["Configures Phy/Mac/Scheduler"]
    B --> K["Creates Protocol Stack"]
    
    D --> L["Creates MmWaveUeNetDevice"]
    D --> M["Configures Phy/Mac/RRC"]
    D --> N["Sets up Beamforming"]
    
    F --> O["Creates McUeNetDevice for<br>multi-connectivity"]
    H --> P["Creates UE with handover<br>capabilities"]
```

Sources: [src/mmwave/helper/mmwave-helper.cc:755-817]().

### Initialization Process

The `MmWaveHelper` performs several initialization steps when it is used:

1. Create and configure spectrum channels for each component carrier
2. Initialize channel models and propagation loss models
3. Set up beamforming models and antenna arrays
4. Create and configure statistics calculators
5. Initialize the LTE channel models (for dual connectivity)

Sources: [src/mmwave/helper/mmwave-helper.cc:285-336](), [src/mmwave/helper/mmwave-helper.cc:339-444]().

## MmWavePointToPointEpcHelper

The `MmWavePointToPointEpcHelper` class creates and configures the Evolved Packet Core (EPC) components needed for a complete end-to-end mmWave network simulation. It sets up the core network elements and provides connectivity between mmWave eNBs and the EPC.

### Key Responsibilities

- Creation of SGW/PGW (Serving Gateway/Packet Gateway) and MME (Mobility Management Entity) nodes
- Setup of S1-U, S1-AP, and X2 interfaces
- Configuration of EPS bearers for data transfer
- Management of UE attachment to the network
- Assignment of IP addresses to UEs

### Network Topology

```mermaid
graph TB
    subgraph "Core Network"
        SGW_PGW["SGW/PGW Node"]
        MME["MME Node"]
        SGW_PGW --- |"S1-AP"| MME
    end
    
    subgraph "Radio Access Network"
        ENB1["eNB 1"]
        ENB2["eNB 2"]
        UE1["UE 1"]
        UE2["UE 2"]
        
        ENB1 --- |"X2"| ENB2
        UE1 --- ENB1
        UE2 --- ENB2
    end
    
    ENB1 --- |"S1-U"| SGW_PGW
    ENB2 --- |"S1-U"| SGW_PGW
    ENB1 --- |"S1-AP"| MME
    ENB2 --- |"S1-AP"| MME
```

Sources: [src/mmwave/helper/mmwave-point-to-point-epc-helper.cc:70-169]().

### Class Structure

```mermaid
classDiagram
    class MmWavePointToPointEpcHelper {
        -m_sgwPgw: Ptr<Node>
        -m_mmeNode: Ptr<Node>
        -m_sgwPgwApp: Ptr<EpcSgwPgwApplication>
        -m_mmeApp: Ptr<EpcMmeApplication>
        -m_tunDevice: Ptr<VirtualNetDevice>
        -m_s1uIpv4AddressHelper: Ipv4AddressHelper
        -m_s1apIpv4AddressHelper: Ipv4AddressHelper
        -m_x2Ipv4AddressHelper: Ipv4AddressHelper
        -m_uePgwAddressHelper: Ipv4AddressHelper
        -m_uePgwAddressHelper6: Ipv6AddressHelper
        +AddEnb(enbNode: Ptr<Node>, lteEnbNetDevice: Ptr<NetDevice>, cellId: uint16_t): void
        +AddUe(ueDevice: Ptr<NetDevice>, imsi: uint64_t): void
        +AddX2Interface(enb1: Ptr<Node>, enb2: Ptr<Node>): void
        +ActivateEpsBearer(ueDevice: Ptr<NetDevice>, imsi: uint64_t, tft: Ptr<EpcTft>, bearer: EpsBearer): uint8_t
        +AssignUeIpv4Address(ueDevices: NetDeviceContainer): Ipv4InterfaceContainer
        +AssignUeIpv6Address(ueDevices: NetDeviceContainer): Ipv6InterfaceContainer
        +GetUeDefaultGatewayAddress(): Ipv4Address
        +GetUeDefaultGatewayAddress6(): Ipv6Address
    }
```

Sources: [src/mmwave/helper/mmwave-point-to-point-epc-helper.h:72-243]().

### Configuration Options

The `MmWavePointToPointEpcHelper` provides attributes to configure the EPC interfaces:

| Attribute | Description | Default Value |
|-----------|-------------|---------------|
| S1uLinkDataRate | Data rate for S1-U links | "10Gb/s" |
| S1uLinkDelay | Delay for S1-U links | 0.001 seconds |
| S1uLinkMtu | MTU for S1-U links | 2000 |
| S1apLinkDataRate | Data rate for S1-AP links | "10Gb/s" |
| S1apLinkDelay | Delay for S1-AP links | 15 milliseconds |
| X2LinkDataRate | Data rate for X2 links | "100Gb/s" |
| X2LinkDelay | Delay for X2 links | 0.001 seconds |
| X2LinkMtu | MTU for X2 links | 10000 |

Sources: [src/mmwave/helper/mmwave-point-to-point-epc-helper.cc:179-233]().

### Key Methods

#### Adding eNBs and UEs to the EPC

The `AddEnb` method performs these actions:
1. Adds an IPv4 stack to the eNB node
2. Creates a point-to-point link between the eNB and SGW/PGW
3. Creates a point-to-point link between the eNB and MME
4. Configures S1-U and S1-AP sockets
5. Creates an EpcEnbApplication on the eNB
6. Sets up the X2 interface
7. Connects the S1-AP interface

The `AddUe` method:
1. Adds the UE to the MME
2. Adds the UE to the SGW/PGW

Sources: [src/mmwave/helper/mmwave-point-to-point-epc-helper.cc:248-383](), [src/mmwave/helper/mmwave-point-to-point-epc-helper.cc:476-483]().

#### Setting up X2 Interfaces

The `AddX2Interface` method:
1. Creates a point-to-point link between two eNBs
2. Assigns IP addresses to the link
3. Sets up the X2 interface on both eNBs
4. Configures the RRC layer to recognize the neighbor eNB

Sources: [src/mmwave/helper/mmwave-point-to-point-epc-helper.cc:386-474]().

#### Activating EPS Bearers

The `ActivateEpsBearer` method:
1. Retrieves the UE's IP address
2. Notifies the SGW/PGW of the UE's address
3. Adds the bearer to the MME
4. Activates the bearer on the UE's NAS

Sources: [src/mmwave/helper/mmwave-point-to-point-epc-helper.cc:485-575]().

## Helper Class Interaction

The following diagram shows how the helper classes interact with other components in the mmWave module:

```mermaid
flowchart TD
    subgraph "Helper Classes"
        MmWaveHelper["MmWaveHelper"]
        EpcHelper["MmWavePointToPointEpcHelper"]
    end
    
    subgraph "Network Devices"
        EnbNetDevice["MmWaveEnbNetDevice"]
        UeNetDevice["MmWaveUeNetDevice"]
        McUeNetDevice["McUeNetDevice"]
    end
    
    subgraph "Channel & Propagation"
        ChannelModel["SpectrumChannel"]
        PropModel["PropagationLossModel"]
        SpectrumModel["SpectrumPropagationLossModel"]
    end
    
    subgraph "Protocol Stack"
        EnbPhy["MmWaveEnbPhy"]
        UePhy["MmWaveUePhy"]
        SpectrumPhy["MmWaveSpectrumPhy"]
        EnbMac["MmWaveEnbMac"]
        UeMac["MmWaveUeMac"]
        Scheduler["MmWaveScheduler"]
        RRC["LteEnbRrc / LteUeRrc"]
    end
    
    subgraph "EPC Components"
        SGW_PGW["SGW/PGW Node"]
        MME["MME Node"]
        S1AP["EpcS1apEnb / EpcS1apMme"]
        X2["EpcX2"]
    end
    
    MmWaveHelper --> EnbNetDevice
    MmWaveHelper --> UeNetDevice
    MmWaveHelper --> McUeNetDevice
    MmWaveHelper --> ChannelModel
    MmWaveHelper --> PropModel
    MmWaveHelper --> SpectrumModel
    MmWaveHelper --> EnbPhy
    MmWaveHelper --> UePhy
    MmWaveHelper --> SpectrumPhy
    MmWaveHelper --> EnbMac
    MmWaveHelper --> UeMac
    MmWaveHelper --> Scheduler
    MmWaveHelper --> RRC
    
    MmWaveHelper --> |SetEpcHelper| EpcHelper
    
    EpcHelper --> SGW_PGW
    EpcHelper --> MME
    EpcHelper --> S1AP
    EpcHelper --> X2
    
    EnbNetDevice --> EnbPhy
    EnbNetDevice --> EnbMac
    EnbNetDevice --> RRC
    
    UeNetDevice --> UePhy
    UeNetDevice --> UeMac
    UeNetDevice --> RRC
    
    EnbPhy --> SpectrumPhy
    UePhy --> SpectrumPhy
    
    SpectrumPhy --> ChannelModel
    ChannelModel --> PropModel
    ChannelModel --> SpectrumModel
```

Sources: [src/mmwave/helper/mmwave-helper.cc:80-111](), [src/mmwave/helper/mmwave-helper.cc:339-444](), [src/mmwave/helper/mmwave-point-to-point-epc-helper.cc:70-169]().

## Typical Usage Pattern

The following steps outline a typical usage pattern for setting up a mmWave simulation using these helper classes:

1. Create a `MmWaveHelper` instance
2. Configure channel models, schedulers, and other parameters
3. Create a `MmWavePointToPointEpcHelper` instance
4. Connect the EPC helper to the mmWave helper
5. Create nodes for eNBs and UEs
6. Install mobility models on the nodes
7. Install mmWave devices on the nodes using the mmWave helper
8. Set up the EPC and attach UEs to eNBs
9. Configure and install applications on the nodes
10. Run the simulation

```mermaid
sequenceDiagram
    participant SimScript as "Simulation Script"
    participant MmWaveHelper as "MmWaveHelper"
    participant EpcHelper as "MmWavePointToPointEpcHelper"
    participant Nodes as "Nodes"
    participant Devices as "Network Devices"
    participant Apps as "Applications"
    
    SimScript->>MmWaveHelper: Create()
    SimScript->>MmWaveHelper: SetPathlossModelType()
    SimScript->>MmWaveHelper: SetChannelModelType()
    SimScript->>MmWaveHelper: SetSchedulerType()
    
    SimScript->>EpcHelper: Create()
    SimScript->>MmWaveHelper: SetEpcHelper(epcHelper)
    
    SimScript->>Nodes: Create eNB and UE nodes
    SimScript->>Nodes: Install mobility models
    
    SimScript->>MmWaveHelper: InstallEnbDevice(enbNodes)
    MmWaveHelper->>Devices: Create and configure eNB devices
    
    SimScript->>MmWaveHelper: InstallUeDevice(ueNodes)
    MmWaveHelper->>Devices: Create and configure UE devices
    
    SimScript->>MmWaveHelper: AttachToClosestEnb(ueDevices, enbDevices)
    MmWaveHelper->>EpcHelper: AddUe() for each UE
    
    SimScript->>EpcHelper: ActivateEpsBearer(ueDevice, imsi, tft, bearer)
    EpcHelper->>Devices: Configure bearer on UE device
    
    SimScript->>Apps: Create and install applications
    SimScript->>Simulator: Run()
```

Sources: [src/mmwave/helper/mmwave-helper.cc:755-817](), [src/mmwave/helper/mmwave-point-to-point-epc-helper.cc:248-383](), [src/mmwave/helper/mmwave-point-to-point-epc-helper.cc:485-575]().

## Summary

The helper classes in the ns3-mmwave module provide a convenient interface for setting up and configuring mmWave simulations. The `MmWaveHelper` handles the creation and configuration of mmWave network devices, channel models, and protocol stacks, while the `MmWavePointToPointEpcHelper` sets up the EPC components needed for a complete end-to-end network simulation. By using these helper classes, users can quickly establish functional mmWave network simulations with minimal configuration code.

---

# Page: MmWaveHelper

# MmWaveHelper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mmwave/helper/mmwave-helper.cc](src/mmwave/helper/mmwave-helper.cc)
- [src/mmwave/helper/mmwave-helper.h](src/mmwave/helper/mmwave-helper.h)
- [src/mmwave/model/mmwave-enb-phy.h](src/mmwave/model/mmwave-enb-phy.h)
- [src/mmwave/model/mmwave-spectrum-phy.cc](src/mmwave/model/mmwave-spectrum-phy.cc)
- [src/mmwave/model/mmwave-spectrum-phy.h](src/mmwave/model/mmwave-spectrum-phy.h)

</details>



The MmWaveHelper class serves as the primary configuration and setup helper for millimeter wave (mmWave) network simulations in ns-3. It provides methods for creating and configuring mmWave devices, channels, propagation models, beamforming, and other components necessary for simulating 5G networks using millimeter wave technology.

## Purpose and Scope

The MmWaveHelper acts as a central point for setting up and configuring mmWave network simulations. Its main responsibilities include:

- Creating and configuring mmWave User Equipment (UE) and evolved NodeB (eNB) devices
- Setting up channel models, propagation loss models, and beamforming
- Managing carrier aggregation and multi-connectivity 
- Providing methods for attaching UEs to eNBs and establishing connections
- Enabling tracing and statistics collection for performance analysis

For information about the overall mmWave module architecture, see [Architecture](#2). For details on the EPC (Evolved Packet Core) integration, see [EPC Helper](#11.2).

## Class Overview and Initialization

MmWaveHelper inherits from `ns3::Object` and initializes with default values for various parameters. The initialization process includes setting up channel factories, device factories, and default models for antennas and beamforming.

```mermaid
flowchart TD
    A["MmWaveHelper Constructor"] --> B["Set default configuration values"]
    B --> C["Initialize channel factories"]
    C --> D["Initialize device factories"]
    D --> E["Set default antenna models"]
    E --> F["Configure default beamforming"]
    
    G["DoInitialize()"] --> H["Set up component carriers"]
    H --> I["Initialize MmWave channels"]
    I --> J["Initialize LTE channels"]
    J --> K["Set up statistics calculators"]
```

Key member variables of MmWaveHelper include:

| Variable | Type | Description |
|----------|------|-------------|
| `m_channel` | `std::map<uint8_t, Ptr<SpectrumChannel>>` | MmWave channels for different component carriers |
| `m_pathlossModel` | `std::map<uint8_t, Ptr<Object>>` | Pathloss models for component carriers |
| `m_componentCarrierPhyParams` | `std::map<uint8_t, MmWaveComponentCarrier>` | Physical parameters for mmWave component carriers |
| `m_lteComponentCarrierPhyParams` | `std::map<uint8_t, ComponentCarrier>` | Physical parameters for LTE component carriers |
| `m_useCa` | `bool` | Flag indicating whether carrier aggregation is enabled for mmWave |
| `m_schedulerFactory` | `ObjectFactory` | Factory for creating mmWave schedulers |
| `m_harqEnabled` | `bool` | Flag indicating whether HARQ is enabled |

Sources: [src/mmwave/helper/mmwave-helper.h:401-518](), [src/mmwave/helper/mmwave-helper.cc:80-111]()

## Key Attributes

MmWaveHelper exposes numerous attributes that can be configured:

| Attribute | Type | Description | Default Value |
|-----------|------|-------------|---------------|
| `PathlossModel` | string | Type of path-loss model | "ns3::ThreeGppUmaPropagationLossModel" |
| `ChannelModel` | string | Type of MIMO channel model | "ns3::ThreeGppSpectrumPropagationLossModel" |
| `Scheduler` | string | Type of scheduler for mmWave eNBs | "ns3::MmWaveFlexTtiMacScheduler" |
| `HarqEnabled` | boolean | Enable Hybrid ARQ | true |
| `RlcAmEnabled` | boolean | Enable RLC Acknowledged Mode | false |
| `BeamformingModel` | string | Type of beamforming model | "ns3::MmWaveSvdBeamforming" |
| `UseCa` | boolean | Enable Carrier Aggregation for mmWave | false |
| `NumberOfComponentCarriers` | uint16_t | Number of mmWave component carriers | 1 |

Sources: [src/mmwave/helper/mmwave-helper.cc:121-272]()

## Device Installation

MmWaveHelper provides methods for installing mmWave devices on nodes. These methods create and configure the appropriate device types with all necessary layers (PHY, MAC, RRC).

```mermaid
graph TD
    A["MmWaveHelper"] --> B["InstallUeDevice()"]
    A --> C["InstallEnbDevice()"]
    A --> D["InstallMcUeDevice()"]
    A --> E["InstallLteEnbDevice()"]
    
    B --> G["MmWaveUeNetDevice"]
    C --> H["MmWaveEnbNetDevice"]
    D --> I["McUeNetDevice"]
    E --> J["LteEnbNetDevice"]
    
    G --> K["UE PHY/MAC Setup"]
    H --> L["eNB PHY/MAC Setup"]
    I --> M["Multi-RAT PHY/MAC Setup"]
    
    K --> N["MmWaveUePhy"]
    K --> O["MmWaveUeMac"]
    K --> P["LteUeRrc"]
    
    L --> Q["MmWaveEnbPhy"]
    L --> R["MmWaveEnbMac"]
    L --> S["LteEnbRrc"]
```

The device installation process creates network devices and configures all their components, including PHY, MAC, RRC layers and beamforming.

Sources: [src/mmwave/helper/mmwave-helper.cc:755-833]()

### Installation Flow

The following diagram shows the flow for UE device installation:

```mermaid
flowchart TD
    A["InstallUeDevice(NodeContainer)"] --> B["For each node in container"]
    B --> C["InstallSingleUeDevice(node)"]
    C --> D["Create MmWaveUeNetDevice"]
    D --> E["Configure component carriers"]
    E --> F["Setup PHY layer"]
    F --> G["Setup MAC layer"]
    G --> H["Configure beamforming"]
    H --> I["Return device"]
```

Key device installation methods:

| Method | Description |
|--------|-------------|
| `InstallUeDevice(NodeContainer c)` | Installs mmWave UE devices on nodes |
| `InstallEnbDevice(NodeContainer c)` | Installs mmWave eNB devices on nodes |
| `InstallMcUeDevice(NodeContainer c)` | Installs multi-connectivity UE devices that can connect to both mmWave and LTE |
| `InstallLteEnbDevice(NodeContainer c)` | Installs LTE eNB devices on nodes |

Sources: [src/mmwave/helper/mmwave-helper.cc:755-833]()

## Channel and Propagation Model Configuration

One of the key responsibilities of MmWaveHelper is to configure the channel and propagation models for mmWave communications.

```mermaid
graph TB
    A["MmWaveHelper"] -- "configures" --> B["Channel Models"]
    A -- "configures" --> C["Propagation Loss Models"]
    A -- "configures" --> D["Channel Condition Models"]
    
    B --> E["MultiModelSpectrumChannel"]
    C --> F["ThreeGppPropagationLossModel"]
    D --> G["ThreeGppChannelConditionModel"]
    
    A -- "MmWaveChannelModelInitialization()" --> H["Setup channels for each CC"]
    H --> I["Create SpectrumChannel"]
    I --> J["Create PropagationLossModel"]
    J --> K["Create SpectrumPropagationLossModel"]
```

Key configuration methods:

| Method | Description |
|--------|-------------|
| `SetChannelModelType(std::string type)` | Sets the type of spectrum propagation loss model |
| `SetPathlossModelType(std::string type)` | Sets the type of pathloss model |
| `SetChannelConditionModelType(std::string type)` | Sets the type of channel condition model |
| `SetChannelModelAttribute(std::string name, const AttributeValue& value)` | Sets an attribute of the channel model |

Sources: [src/mmwave/helper/mmwave-helper.cc:339-491](), [src/mmwave/helper/mmwave-helper.cc:543-580]()

## Beamforming Configuration

MmWaveHelper provides methods for configuring beamforming, which is crucial for mmWave communications.

```mermaid
graph TB
    A["MmWaveHelper"] -- "configures" --> B["Beamforming Models"]
    A -- "configures" --> C["Phased Array Models"]
    
    B --> D["MmWaveSvdBeamforming"]
    C --> E["UniformPlanarArray"]
    
    F["MmWaveSpectrumPhy"] -- "uses" --> B
    F -- "uses" --> C
    
    A -- "InstallSingleUeDevice()" --> G["Configure beamforming"]
    G --> H["Set beamforming model"]
    H --> I["Connect to channel model"]
```

Key beamforming configuration methods:

| Method | Description |
|--------|-------------|
| `SetBeamformingModelType(std::string type)` | Sets the type of beamforming model |
| `SetUePhasedArrayModelType(std::string type)` | Sets the type of phased array model for UEs |
| `SetEnbPhasedArrayModelType(std::string type)` | Sets the type of phased array model for eNBs |
| `SetBeamformingModelAttribute(std::string name, const AttributeValue& value)` | Sets an attribute of the beamforming model |

Sources: [src/mmwave/helper/mmwave-helper.cc:524-636](), [src/mmwave/model/mmwave-spectrum-phy.cc:202-240]()

## Connection Setup

After installing devices, MmWaveHelper provides methods for establishing connections between UEs and eNBs.

```mermaid
graph LR
    A["MmWaveHelper"] -- "provides" --> B["AttachToClosestEnb()"]
    A -- "provides" --> C["AddX2Interface()"]
    A -- "provides" --> D["ActivateDataRadioBearer()"]
    
    B --> E["Distance-based attachment"]
    C --> F["X2 interface for handover"]
    D --> G["Data bearer activation"]
    
    B -- "calls" --> H["AssignStreams()"]
    B -- "calls" --> I["ConfigureUeAntennas()"]
```

Key connection setup methods:

| Method | Description |
|--------|-------------|
| `AttachToClosestEnb(NetDeviceContainer ueDevices, NetDeviceContainer enbDevices)` | Attaches UEs to closest eNB based on distance |
| `AttachToClosestEnb(NetDeviceContainer ueDevices, NetDeviceContainer mmWaveEnbDevices, NetDeviceContainer lteEnbDevices)` | Attaches multi-connectivity UEs to both RATs |
| `AddX2Interface(NodeContainer enbNodes)` | Sets up X2 interfaces between eNBs for handover |
| `ActivateDataRadioBearer(NetDeviceContainer ueDevices, EpsBearer bearer)` | Activates data radio bearers on UE devices |

Sources: [src/mmwave/helper/mmwave-helper.h:226-266]()

## Carrier Aggregation and Multi-Connectivity

MmWaveHelper supports carrier aggregation and multi-connectivity, which are important features for 5G networks.

```mermaid
graph TD
    A["MmWaveHelper"] -- "SetCcPhyParams()" --> B["mmWave CA Configuration"]
    A -- "SetLteCcPhyParams()" --> C["LTE CA Configuration"]
    A -- "InstallMcUeDevice()" --> D["Multi-Connectivity Setup"]
    
    B --> E["MmWaveComponentCarrier Map"]
    C --> F["ComponentCarrier Map"]
    D --> G["McUeNetDevice"]
    
    E -- "contains" --> H["MmWaveComponentCarrier"]
    F -- "contains" --> I["ComponentCarrier"]
    G -- "combines" --> J["mmWave + LTE Radio Access"]
```

Key carrier aggregation methods:

| Method | Description |
|--------|-------------|
| `SetCcPhyParams(std::map<uint8_t, MmWaveComponentCarrier> ccMapParams)` | Sets the mmWave component carrier map |
| `GetCcPhyParams()` | Gets the mmWave component carrier map |
| `SetLteCcPhyParams(std::map<uint8_t, ComponentCarrier> ccMapParams)` | Sets the LTE component carrier map |

Sources: [src/mmwave/helper/mmwave-helper.cc:734-753]()

## Tracing and Statistics

MmWaveHelper provides extensive support for tracing and collecting statistics from mmWave simulations.

```mermaid
graph TD
    A["MmWaveHelper"] -- "EnableTraces()" --> B["All Traces"]
    A -- "EnablePdcpTraces()" --> C["PDCP Traces"]
    A -- "EnableRlcTraces()" --> D["RLC Traces"]
    A -- "EnableDlPhyTrace()" --> E["DL PHY Traces"]
    A -- "EnableUlPhyTrace()" --> F["UL PHY Traces"]
    
    C --> G["m_pdcpStats"]
    D --> H["m_rlcStats"]
    E --> I["MmWavePhyTrace"]
    F --> I
    
    G -- "uses" --> J["MmWaveBearerStatsCalculator"]
    H -- "uses" --> J
```

Key tracing methods:

| Method | Description |
|--------|-------------|
| `EnableTraces()` | Enables all traces |
| `EnablePdcpTraces()` | Enables PDCP traces |
| `EnableRlcTraces()` | Enables RLC traces |
| `EnableDlPhyTrace()` | Enables downlink PHY traces |
| `EnableUlPhyTrace()` | Enables uplink PHY traces |

Sources: [src/mmwave/helper/mmwave-helper.h:361-366](), [src/mmwave/helper/mmwave-helper.cc:311-314]()

## Example Usage

Below is a basic example showing how to use MmWaveHelper to set up a mmWave simulation:

```cpp
// Create and configure the helper
Ptr<MmWaveHelper> helper = CreateObject<MmWaveHelper>();
helper->SetPathlossModelType("ns3::ThreeGppUmaPropagationLossModel");
helper->SetChannelModelType("ns3::ThreeGppSpectrumPropagationLossModel");
helper->SetSchedulerType("ns3::MmWaveFlexTtiPfMacScheduler");

// Create nodes
NodeContainer enbNodes;
NodeContainer ueNodes;
enbNodes.Create(1);
ueNodes.Create(2);

// Install devices
NetDeviceContainer enbDevices = helper->InstallEnbDevice(enbNodes);
NetDeviceContainer ueDevices = helper->InstallUeDevice(ueNodes);

// Set up mobility
MobilityHelper mobility;
mobility.SetMobilityModel("ns3::ConstantPositionMobilityModel");
mobility.Install(enbNodes);
mobility.Install(ueNodes);
enbNodes.Get(0)->GetObject<MobilityModel>()->SetPosition(Vector(0, 0, 10));
ueNodes.Get(0)->GetObject<MobilityModel>()->SetPosition(Vector(10, 0, 1.5));
ueNodes.Get(1)->GetObject<MobilityModel>()->SetPosition(Vector(20, 0, 1.5));

// Attach UEs to eNBs
helper->AttachToClosestEnb(ueDevices, enbDevices);

// Activate bearers
EpsBearer bearer(EpsBearer::NGBR_VIDEO_TCP_DEFAULT);
helper->ActivateDataRadioBearer(ueDevices, bearer);

// Enable traces
helper->EnablePdcpTraces();
helper->EnableRlcTraces();

// Run simulation
Simulator::Stop(Seconds(1.0));
Simulator::Run();
Simulator::Destroy();
```

This example demonstrates creating and configuring a MmWaveHelper, installing devices, setting up connections, activating bearers, and enabling traces.

Sources: [src/mmwave/helper/mmwave-helper.cc:755-833](), [src/mmwave/helper/mmwave-helper.h:226-266]()

---

# Page: EPC Helper

# EPC Helper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mmwave/helper/mmwave-point-to-point-epc-helper.cc](src/mmwave/helper/mmwave-point-to-point-epc-helper.cc)
- [src/mmwave/helper/mmwave-point-to-point-epc-helper.h](src/mmwave/helper/mmwave-point-to-point-epc-helper.h)

</details>



## Purpose and Scope

The EPC Helper provides functionality for creating and configuring an Evolved Packet Core (EPC) network topology that integrates with mmWave-based Radio Access Networks. This component specifically implements a Point-to-Point-based EPC network structure where network elements are connected using Point-to-Point links. The EPC Helper handles the creation of core network elements (SGW/PGW and MME), configuring interfaces between them, and managing connections to mmWave eNBs. For information about the general mmWave module architecture, see [Architecture](#2).

Sources: [src/mmwave/helper/mmwave-point-to-point-epc-helper.h:62-72](https://github.com/nyuwireless-unipd/ns3-mmwave/blob/master/src/mmwave/helper/mmwave-point-to-point-epc-helper.h), [src/mmwave/helper/mmwave-point-to-point-epc-helper.cc:62-69](https://github.com/nyuwireless-unipd/ns3-mmwave/blob/master/src/mmwave/helper/mmwave-point-to-point-epc-helper.cc)

## Key Components

The `MmWavePointToPointEpcHelper` class implements the `EpcHelper` interface and creates a network topology consisting of:

1. **SGW/PGW Node**: A single node implementing both Serving Gateway and Packet Data Network Gateway functionality
2. **MME Node**: Mobility Management Entity responsible for control plane functions
3. **S1-U Interface**: Data plane interface between eNBs and SGW
4. **S1-AP Interface**: Control plane interface between eNBs and MME
5. **X2 Interface**: Interconnection between eNBs for handover support and coordination

The helper provides methods to add eNBs and UEs to the EPC network, establish X2 interfaces between eNBs, and activate EPS bearers for data transmission.

Sources: [src/mmwave/helper/mmwave-point-to-point-epc-helper.h:114-242](https://github.com/nyuwireless-unipd/ns3-mmwave/blob/master/src/mmwave/helper/mmwave-point-to-point-epc-helper.h)

## Network Architecture

### EPC Network Topology

```mermaid
graph TB
    subgraph "Core Network"
        SGW_PGW["m_sgwPgw<br>SGW/PGW Node"]
        MME["m_mmeNode<br>MME Node"]
        SGW_PGW_APP["m_sgwPgwApp<br>EpcSgwPgwApplication"]
        MME_APP["m_mmeApp<br>EpcMmeApplication"]
        TUN["m_tunDevice<br>VirtualNetDevice"]
        
        SGW_PGW --> SGW_PGW_APP
        SGW_PGW --> TUN
        MME --> MME_APP
        SGW_PGW_APP <--> MME_APP
    end
    
    subgraph "Radio Access Network"
        ENB1["eNB Node 1"]
        ENB2["eNB Node 2"]
        UE["UE Node"]
        
        ENB1 <--> ENB2
        UE <--> ENB1
        UE <--> ENB2
    end
    
    subgraph "Internet"
        REMOTE["Remote Host"]
    end
    
    ENB1 <--> SGW_PGW
    ENB1 <--> MME
    ENB2 <--> SGW_PGW
    ENB2 <--> MME
    SGW_PGW <--> REMOTE
```

Sources: [src/mmwave/helper/mmwave-point-to-point-epc-helper.cc:70-169](https://github.com/nyuwireless-unipd/ns3-mmwave/blob/master/src/mmwave/helper/mmwave-point-to-point-epc-helper.cc)

### Interfaces and Connections

```mermaid
graph TB
    subgraph "eNB"
        ENB_DEV["MmWaveEnbNetDevice<br>or LteEnbNetDevice"]
        ENB_APP["EpcEnbApplication"]
        ENB_S1U["S1-U Socket"]
        ENB_S1AP["S1-AP Socket"]
        ENB_X2["EpcX2"]
        
        ENB_DEV --> ENB_APP
        ENB_APP --> ENB_S1U
        ENB_APP --> ENB_S1AP
        ENB_DEV --> ENB_X2
    end
    
    subgraph "Core Network"
        SGW_PGW["SGW/PGW Node"]
        MME["MME Node"]
        SGW_PGW_APP["EpcSgwPgwApplication"]
        MME_APP["EpcMmeApplication"]
        SGW_S1U["S1-U Socket"]
        MME_S1AP["S1-AP Socket"]
        S1AP_MME["EpcS1apMme"]
        
        SGW_PGW --> SGW_PGW_APP
        SGW_PGW_APP --> SGW_S1U
        MME --> MME_APP
        MME --> S1AP_MME
        MME_APP <--> S1AP_MME
        MME_S1AP <--> S1AP_MME
    end
    
    ENB_S1U <--> SGW_S1U
    ENB_S1AP <--> MME_S1AP
    ENB_X2 <--> |"X2 Interface"| ENB_X2
```

Sources: [src/mmwave/helper/mmwave-point-to-point-epc-helper.cc:247-383](https://github.com/nyuwireless-unipd/ns3-mmwave/blob/master/src/mmwave/helper/mmwave-point-to-point-epc-helper.cc), [src/mmwave/helper/mmwave-point-to-point-epc-helper.cc:384-474](https://github.com/nyuwireless-unipd/ns3-mmwave/blob/master/src/mmwave/helper/mmwave-point-to-point-epc-helper.cc)

## Implementation Details

### Initialization and Setup

The `MmWavePointToPointEpcHelper` constructor initializes the helper with default configurations:

- Sets up IP addressing for S1-U, S1-AP, and X2 interfaces
- Creates SGW/PGW and MME nodes
- Installs Internet stack on these nodes
- Creates and configures necessary sockets and applications
- Sets up the TUN (tunnel) device for the SGW/PGW

The SGW/PGW node runs the `EpcSgwPgwApplication`, while the MME node runs the `EpcMmeApplication`. These applications handle the control and data plane functionality of the EPC.

Sources: [src/mmwave/helper/mmwave-point-to-point-epc-helper.cc:70-169](https://github.com/nyuwireless-unipd/ns3-mmwave/blob/master/src/mmwave/helper/mmwave-point-to-point-epc-helper.cc)

### Address Allocation

The helper manages different address ranges for different interfaces:

| Interface | IP Address Range | Purpose |
|-----------|------------------|---------|
| S1-U      | 10.0.0.0/30      | Data plane between eNB and SGW |
| S1-AP     | 11.0.0.0/30      | Control plane between eNB and MME |
| X2        | 12.0.0.0/30      | Communication between eNBs |
| UE-PGW    | 7.0.0.0/8        | UE addressing (IPv4) |
| UE-PGW6   | 7777:f00d::/64   | UE addressing (IPv6) |

Sources: [src/mmwave/helper/mmwave-point-to-point-epc-helper.cc:77-88](https://github.com/nyuwireless-unipd/ns3-mmwave/blob/master/src/mmwave/helper/mmwave-point-to-point-epc-helper.cc)

## Key Methods

### Adding eNBs to the EPC

The `AddEnb` method connects an eNB to the EPC:

1. Installs Internet stack on the eNB node
2. Creates a point-to-point link between eNB and SGW/PGW for S1-U
3. Creates a point-to-point link between eNB and MME for S1-AP
4. Configures necessary sockets and interfaces
5. Creates EPC applications and connects them together

```mermaid
sequenceDiagram
    participant User as "Simulation Script"
    participant Helper as "MmWavePointToPointEpcHelper"
    participant eNB as "eNB Node"
    participant SGW as "SGW/PGW Node"
    participant MME as "MME Node"
    
    User->>Helper: AddEnb(enbNode, enbNetDevice, cellId)
    Helper->>eNB: Install Internet Stack
    Helper->>Helper: Create P2P devices for S1-U
    Helper->>SGW: Connect S1-U link
    Helper->>Helper: Create P2P devices for S1-AP
    Helper->>MME: Connect S1-AP link
    Helper->>eNB: Create EpcEnbApplication
    Helper->>eNB: Create EpcX2 entity
    Helper->>eNB: Create EpcS1apEnb
    Helper->>MME: Add eNB to MME's list
    Helper->>SGW: Add eNB to SGW's list
```

Sources: [src/mmwave/helper/mmwave-point-to-point-epc-helper.cc:247-383](https://github.com/nyuwireless-unipd/ns3-mmwave/blob/master/src/mmwave/helper/mmwave-point-to-point-epc-helper.cc)

### Adding X2 Interfaces

The `AddX2Interface` method establishes an X2 connection between two eNBs:

1. Creates a point-to-point link between the eNBs
2. Assigns IP addresses to the link
3. Retrieves the eNB X2 interfaces
4. Configures the X2 interfaces with appropriate cell IDs and addresses

This allows handovers and coordination between eNBs, which is especially important for dual connectivity and mobility in mmWave networks.

Sources: [src/mmwave/helper/mmwave-point-to-point-epc-helper.cc:384-474](https://github.com/nyuwireless-unipd/ns3-mmwave/blob/master/src/mmwave/helper/mmwave-point-to-point-epc-helper.cc)

### Adding UEs and Activating Bearers

The helper provides methods to:

1. Add UEs to the EPC network using the `AddUe` method
2. Assign IP addresses (both IPv4 and IPv6) to UE devices
3. Activate EPS bearers for data transmission using `ActivateEpsBearer`

The EPS bearer activation involves:
- Retrieving the UE's IP address
- Notifying the SGW/PGW of the UE's address
- Creating a bearer in the MME
- Activating the bearer in the UE's NAS (Non-Access Stratum) layer

Sources: [src/mmwave/helper/mmwave-point-to-point-epc-helper.cc:476-531](https://github.com/nyuwireless-unipd/ns3-mmwave/blob/master/src/mmwave/helper/mmwave-point-to-point-epc-helper.cc), [src/mmwave/helper/mmwave-point-to-point-epc-helper.cc:532-575](https://github.com/nyuwireless-unipd/ns3-mmwave/blob/master/src/mmwave/helper/mmwave-point-to-point-epc-helper.cc)

## Configuration Options

The `MmWavePointToPointEpcHelper` class exposes several attributes that can be configured:

| Attribute | Description | Default Value |
|-----------|-------------|---------------|
| S1uLinkDataRate | Data rate for S1-U links | 10 Gbps |
| S1uLinkDelay | Delay for S1-U links | 1 ms |
| S1uLinkMtu | MTU for S1-U links | 2000 bytes |
| S1apLinkDataRate | Data rate for S1-AP links | 10 Gbps |
| S1apLinkDelay | Delay for S1-AP links | 15 ms |
| S1apLinkMtu | MTU for S1-AP links | 10000 bytes |
| X2LinkDataRate | Data rate for X2 links | 100 Gbps |
| X2LinkDelay | Delay for X2 links | 1 ms |
| X2LinkMtu | MTU for X2 links | 10000 bytes |

These attributes allow customizing the performance characteristics of the EPC network to match different simulation scenarios.

Sources: [src/mmwave/helper/mmwave-point-to-point-epc-helper.cc:176-234](https://github.com/nyuwireless-unipd/ns3-mmwave/blob/master/src/mmwave/helper/mmwave-point-to-point-epc-helper.cc)

## Integration with mmWave Module

The EPC Helper is designed to work with both LTE and mmWave network devices:

1. It can connect to `MmWaveEnbNetDevice` or `LteEnbNetDevice`
2. It supports UEs with `MmWaveUeNetDevice`
3. It enables dual connectivity scenarios where UEs can connect to both LTE and mmWave eNBs

When adding an X2 interface, the helper checks the device type (mmWave or LTE) and configures the X2 interface accordingly. This flexibility allows simulating heterogeneous networks with both LTE and mmWave access technologies.

```mermaid
graph TB
    subgraph "Simulation Setup"
        MMWAVE_HELPER["MmWaveHelper"]
        EPC_HELPER["MmWavePointToPointEpcHelper"]
        
        MMWAVE_HELPER --> EPC_HELPER
    end
    
    subgraph "Network Nodes"
        MMW_ENB["MmWave eNB"]
        LTE_ENB["LTE eNB"]
        UE["UE with MmWaveUeNetDevice<br>or McUeNetDevice"]
        
        MMWAVE_HELPER --> MMW_ENB
        MMWAVE_HELPER --> LTE_ENB
        MMWAVE_HELPER --> UE
    end
    
    subgraph "Core Network"
        SGW_PGW["SGW/PGW"]
        MME["MME"]
        
        EPC_HELPER --> SGW_PGW
        EPC_HELPER --> MME
    end
    
    MMW_ENB <--> SGW_PGW
    MMW_ENB <--> MME
    LTE_ENB <--> SGW_PGW
    LTE_ENB <--> MME
    MMW_ENB <--> LTE_ENB
    UE <--> MMW_ENB
    UE <--> LTE_ENB
```

Sources: [src/mmwave/helper/mmwave-point-to-point-epc-helper.cc:384-448](https://github.com/nyuwireless-unipd/ns3-mmwave/blob/master/src/mmwave/helper/mmwave-point-to-point-epc-helper.cc), [src/mmwave/helper/mmwave-point-to-point-epc-helper.cc:523-528](https://github.com/nyuwireless-unipd/ns3-mmwave/blob/master/src/mmwave/helper/mmwave-point-to-point-epc-helper.cc)

## IPv6 Support

The EPC Helper includes support for IPv6:

1. It can assign IPv6 addresses to UE devices
2. It configures IPv6 routing on the SGW/PGW node
3. It supports EPS bearer activation for both IPv4 and IPv6 traffic

The IPv6 addressing uses the prefix `7777:f00d::/64` for UEs.

Sources: [src/mmwave/helper/mmwave-point-to-point-epc-helper.cc:87-107](https://github.com/nyuwireless-unipd/ns3-mmwave/blob/master/src/mmwave/helper/mmwave-point-to-point-epc-helper.cc), [src/mmwave/helper/mmwave-point-to-point-epc-helper.cc:595-618](https://github.com/nyuwireless-unipd/ns3-mmwave/blob/master/src/mmwave/helper/mmwave-point-to-point-epc-helper.cc)

## Other Useful Methods

The helper provides additional utility methods:

1. `GetPgwNode()` and `GetMmeNode()`: Retrieve pointers to the SGW/PGW and MME nodes
2. `GetUeDefaultGatewayAddress()` and `GetUeDefaultGatewayAddress6()`: Get the gateway addresses for UEs
3. `AssignStreams()`: Assign random number streams for reproducible simulations

These methods are useful for configuring applications, setting up routing, and ensuring reproducible simulation results.

Sources: [src/mmwave/helper/mmwave-point-to-point-epc-helper.cc:576-631](https://github.com/nyuwireless-unipd/ns3-mmwave/blob/master/src/mmwave/helper/mmwave-point-to-point-epc-helper.cc)

---

# Page: Examples

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [src/lte/model/lte-rrc-protocol-ideal.cc](src/lte/model/lte-rrc-protocol-ideal.cc)
- [src/mmwave/examples/mc-twoenbs-ipv6.cc](src/mmwave/examples/mc-twoenbs-ipv6.cc)
- [src/mmwave/examples/mc-twoenbs.cc](src/mmwave/examples/mc-twoenbs.cc)
- [src/mmwave/examples/mmwave-amc-test.cc](src/mmwave/examples/mmwave-amc-test.cc)
- [src/mmwave/examples/mmwave-amc-test2.cc](src/mmwave/examples/mmwave-amc-test2.cc)
- [src/mmwave/examples/mmwave-ca-diff-bandwidth.cc](src/mmwave/examples/mmwave-ca-diff-bandwidth.cc)
- [src/mmwave/examples/mmwave-ca-same-bandwidth.cc](src/mmwave/examples/mmwave-ca-same-bandwidth.cc)
- [src/mmwave/examples/mmwave-epc-amc-test.cc](src/mmwave/examples/mmwave-epc-amc-test.cc)
- [src/mmwave/examples/mmwave-epc-tdma.cc](src/mmwave/examples/mmwave-epc-tdma.cc)
- [src/mmwave/examples/mmwave-example.cc](src/mmwave/examples/mmwave-example.cc)
- [src/mmwave/examples/mmwave-simple-epc-ipv6.cc](src/mmwave/examples/mmwave-simple-epc-ipv6.cc)
- [src/mmwave/examples/mmwave-simple-epc.cc](src/mmwave/examples/mmwave-simple-epc.cc)
- [src/mmwave/examples/mmwave-tcp-building-example.cc](src/mmwave/examples/mmwave-tcp-building-example.cc)
- [src/mmwave/examples/mmwave-tcp-example.cc](src/mmwave/examples/mmwave-tcp-example.cc)
- [src/mmwave/examples/mmwave-tdma.cc](src/mmwave/examples/mmwave-tdma.cc)
- [src/mmwave/model/mmwave-lte-rrc-protocol-real.cc](src/mmwave/model/mmwave-lte-rrc-protocol-real.cc)
- [src/mmwave/model/mmwave-rrc-protocol-ideal.cc](src/mmwave/model/mmwave-rrc-protocol-ideal.cc)
- [src/mmwave/model/mmwave-rrc-protocol-ideal.h](src/mmwave/model/mmwave-rrc-protocol-ideal.h)

</details>



This page provides an overview of the example simulations included in the ns3-mmwave module. These examples demonstrate various capabilities of the mmWave module, from basic simulations to more complex scenarios involving multi-connectivity, carrier aggregation, and different channel models.

The examples serve as both a learning resource for new users and reference implementations that can be extended for research purposes. For information about the mmWave module architecture, see [Architecture](#2).

## Example Classification and Organization

The mmWave module includes several example simulations organized by functionality:

```mermaid
flowchart TD
    Examples["mmWave Examples"]
    Basic["Basic mmWave Examples"]
    Channel["Channel and Propagation Examples"]
    Multi["Multi-Connectivity Examples"]
    Scheduling["Scheduling Examples"]
    Transport["Transport Protocol Examples"]
    CA["Carrier Aggregation Examples"]
    AMC["Adaptive Modulation and Coding Examples"]
    
    Examples --> Basic
    Examples --> Channel
    Examples --> Multi
    Examples --> Scheduling
    Examples --> Transport
    Examples --> CA
    Examples --> AMC
    
    Basic --> Basic1["mmwave-example.cc: Simple mmWave simulation"]
    Basic --> Basic2["mmwave-simple-epc.cc: mmWave with EPC"]
    Basic --> Basic3["mmwave-simple-epc-ipv6.cc: mmWave with EPC using IPv6"]
    
    Channel --> Channel1["mmwave-tcp-building-example.cc: \n TCP over mmWave with buildings"]
    
    Multi --> Multi1["mc-twoenbs.cc: Dual connectivity \n with LTE and mmWave"]
    Multi --> Multi2["mc-twoenbs-ipv6.cc: Dual connectivity \n with IPv6 support"]
    
    Scheduling --> Sched1["mmwave-tdma.cc: \n TDMA scheduling"]
    Scheduling --> Sched2["mmwave-epc-tdma.cc: \n TDMA with EPC"]
    
    Transport --> TCP1["mmwave-tcp-example.cc: \n TCP over mmWave"]
    Transport --> TCP2["mmwave-tcp-building-example.cc: \n TCP with buildings"]
    
    CA --> CA1["mmwave-ca-same-bandwidth.cc: \n Carrier aggregation with equal bandwidth"]
    CA --> CA2["mmwave-ca-diff-bandwidth.cc: \n Carrier aggregation with different bandwidth"]
    
    AMC --> AMC1["mmwave-amc-test.cc: \n AMC testing with varying SINR"]
    AMC --> AMC2["mmwave-amc-test2.cc: \n AMC testing with path loss"]
    AMC --> AMC3["mmwave-epc-amc-test.cc: \n AMC testing with EPC"]
```

Sources: [src/mmwave/examples/mmwave-example.cc](), [src/mmwave/examples/mmwave-simple-epc.cc](), [src/mmwave/examples/mmwave-tcp-building-example.cc](), [src/mmwave/examples/mc-twoenbs.cc](), [src/mmwave/examples/mmwave-tdma.cc](), [src/mmwave/examples/mmwave-ca-same-bandwidth.cc](), [src/mmwave/examples/mmwave-amc-test.cc]()

## Common Example Structure

Most mmWave examples follow a similar structure, which is illustrated in the following diagram:

```mermaid
sequenceDiagram
    participant Config
    participant Helper
    participant Nodes
    participant Mobility
    participant NetDevice
    participant Internet
    participant Apps
    participant Simulator
    
    Config->>Config: Set default configuration parameters
    Helper->>Helper: Create MmWaveHelper and EpcHelper
    Helper->>Helper: Connect MmWaveHelper to EpcHelper
    Nodes->>Nodes: Create eNB and UE nodes
    Mobility->>Nodes: Set mobility models and positions
    Helper->>NetDevice: Install mmWave devices
    Internet->>Nodes: Install Internet Stack
    Helper->>NetDevice: Attach UEs to eNBs
    Apps->>Nodes: Create and install applications
    Helper->>Helper: Enable traces
    Simulator->>Simulator: Schedule events and run simulation
```

Sources: [src/mmwave/examples/mmwave-example.cc](), [src/mmwave/examples/mmwave-simple-epc.cc]()

### Key Components in Examples

Below is a table describing the key components used in mmWave examples:

| Component | Purpose | Typical Usage |
|-----------|---------|---------------|
| `MmWaveHelper` | Main helper class for mmWave configuration | Creates and configures mmWave-specific devices |
| `MmWavePointToPointEpcHelper` | Provides EPC functionality | Connects mmWave devices to core network |
| `NodeContainer` | Contains network nodes | Holds eNBs and UEs |
| `MobilityHelper` | Sets node positions and movement | Places eNBs and UEs in the simulation space |
| `NetDeviceContainer` | Contains network devices | Holds mmWave devices installed on nodes |
| `InternetStackHelper` | Installs IP stack | Provides IP connectivity |
| `ApplicationContainer` | Contains applications | Manages traffic-generating applications |

## Basic mmWave Examples

The basic examples provide a starting point for understanding mmWave simulations. They demonstrate fundamental setup and configurations.

### mmwave-example.cc

This is the simplest example, showing a basic mmWave network with one eNB and two UEs with fixed positions.

Key components:
- Single eNodeB and two UEs
- Fixed positions (eNB at origin, UEs at 80 meters distance)
- GBR_CONV_VOICE bearer activation

```cpp
// Create and position nodes
NodeContainer enbNodes;
NodeContainer ueNodes;
enbNodes.Create(1);
ueNodes.Create(2);

// Set positions
enbPositionAlloc->Add(Vector(0.0, 0.0, 0.0)); // eNB at origin
uePositionAlloc->Add(Vector(80.0, 10.0, 0.0)); // UE1
uePositionAlloc->Add(Vector(80.0, -10.0, 0.0)); // UE2

// Install devices and activate data bearer
NetDeviceContainer enbNetDev = ptr_mmWave->InstallEnbDevice(enbNodes);
NetDeviceContainer ueNetDev = ptr_mmWave->InstallUeDevice(ueNodes);
ptr_mmWave->AttachToClosestEnb(ueNetDev, enbNetDev);
ptr_mmWave->EnableTraces();
ptr_mmWave->ActivateDataRadioBearer(ueNetDev, bearer);
```

Sources: [src/mmwave/examples/mmwave-example.cc:43-101]()

### mmwave-simple-epc.cc

This example extends the basic mmWave scenario by adding EPC (Evolved Packet Core) functionality, allowing for end-to-end IP connectivity.

Key features:
- EPC integration with mmWave
- Random UE positioning
- UDP traffic generation
- Configurable parameters for number of UEs, simulation time, etc.

```cpp
// Create and configure helpers
Ptr<MmWaveHelper> mmwaveHelper = CreateObject<MmWaveHelper>();
Ptr<MmWavePointToPointEpcHelper> epcHelper = CreateObject<MmWavePointToPointEpcHelper>();
mmwaveHelper->SetEpcHelper(epcHelper);

// Create remote host and internet
NodeContainer remoteHostContainer;
remoteHostContainer.Create(1);
InternetStackHelper internet;
internet.Install(remoteHostContainer);

// Create UEs and eNBs with random distances
for (unsigned i = 0; i < numUe; i++) {
    double dist = distRv->GetValue(minDistance, maxDistance);
    uePositionAlloc->Add(Vector(dist, 0.0, 0.0));
}
```

Sources: [src/mmwave/examples/mmwave-simple-epc.cc:47-216]()

### mmwave-simple-epc-ipv6.cc

Similar to mmwave-simple-epc.cc but uses IPv6 instead of IPv4. This example is useful for testing mmWave networks in next-generation IP environments.

Key differences from IPv4 example:
- Uses `Ipv6AddressHelper` instead of `Ipv4AddressHelper`
- IPv6 addressing and routing
- Demonstrates IPv6 compatibility of the mmWave module

Sources: [src/mmwave/examples/mmwave-simple-epc-ipv6.cc:47-214]()

## Channel and Propagation Examples

These examples demonstrate the channel and propagation models available in the mmWave module.

### mmwave-tcp-building-example.cc

This example illustrates the effect of buildings on mmWave propagation with TCP traffic. Buildings act as obstacles that block line-of-sight paths.

Key features:
- Building obstacles affecting propagation
- TCP traffic over mmWave
- Mobile UE with changing velocity
- Three different building scenarios to choose from

```mermaid
graph TD
    A["Simulation Setup"]
    B["Create Network Topology"]
    C["Define Building Scenario"]
    D["Create Buildings"]
    E["Position Nodes"]
    F["Install Internet Stack"]
    G["Install mmWave Devices"]
    H["Configure TCP Parameters"]
    I["Install Applications"]
    J["Run Simulation"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    
    subgraph "Building Scenarios"
        C1["Scenario 1: Single Building"]
        C2["Scenario 2: Three Buildings"]
        C3["Scenario 3: Six Small Buildings"]
        
        C --> C1
        C --> C2
        C --> C3
    end
    
    subgraph "TCP Configuration"
        H1["TcpCubic"]
        H2["Segment Size: 2500"]
        H3["DelAckCount: 1"]
        H4["Buffer Sizes"]
        
        H --> H1
        H --> H2
        H --> H3
        H --> H4
    end
```

Sources: [src/mmwave/examples/mmwave-tcp-building-example.cc:1-504]()

## Multi-Connectivity Examples

These examples demonstrate dual connectivity between LTE and mmWave networks, which is a key feature for 5G deployments.

### mc-twoenbs.cc

This example simulates a scenario with one LTE eNB and two mmWave eNBs with a mobile UE that can connect to multiple cells simultaneously.

Key features:
- Dual connectivity between LTE and mmWave technologies
- UE mobility along a line path
- Buildings affecting signal propagation
- Handover between cells
- Configurable parameters for deployment

```mermaid
graph TD
    A[Dual Connectivity Setup]
    B[Create LTE eNB]
    C[Create mmWave eNBs]
    D[Create Mobile UE]
    E[Create Buildings]
    F[Set Mobility]
    G[Install Devices]
    H[Install Applications]
    I[Run Simulation]
    
    A --> B
    A --> C
    A --> D
    A --> E
    E --> F
    B --> G
    C --> G
    D --> G
    G --> H
    H --> I
    
    subgraph "Mobility"
        F1["Initial position"]
        F2["Constant velocity"]
        F3["Position changes"]
        
        F --> F1
        F --> F2
        F --> F3
    end
    
    subgraph "Devices"
        G1["LteEnbNetDevice"]
        G2["MmWaveEnbNetDevice"]
        G3["McUeNetDevice"]
        
        G --> G1
        G --> G2
        G --> G3
    end
```

The example includes multiple configuration options through command-line parameters:
- Number of buildings between mmWave eNBs
- Distance between mmWave eNBs
- UE mobility speed
- RLC mode (AM or UM)
- X2 and MME latency values
- Handover mode (threshold-based, fixed-TTT, dynamic-TTT)

Sources: [src/mmwave/examples/mc-twoenbs.cc:1-762]()

### mc-twoenbs-ipv6.cc

Similar to mc-twoenbs.cc but uses IPv6 instead of IPv4. Useful for testing multi-connectivity in IPv6 networks.

Key differences:
- IPv6 addressing and routing
- Demonstrates IPv6 compatibility with multi-connectivity

Sources: [src/mmwave/examples/mc-twoenbs-ipv6.cc:1-762]()

## Scheduling Examples

These examples focus on different scheduling mechanisms, particularly TDMA (Time Division Multiple Access).

### mmwave-tdma.cc

Demonstrates the TDMA scheduler for mmWave without EPC integration. The UE distance from the eNB increases over time to show performance at different distances.

Key features:
- TDMA scheduling
- Dynamic UE distance
- Traces of SINR and transport block size
- Configurable channel conditions (LOS/NLOS)

```cpp
// Update UE distance periodically
void updateDistance(double dist, Ptr<Node> ue) {
    std::cout << "************* distance changing to " << dist << " *************" << std::endl;
    Ptr<MobilityModel> mobModel = ue->GetObject<MobilityModel>();
    mobModel->SetPosition(Vector(dist, 0.0, 0.0));
    Simulator::Schedule(MilliSeconds(distUpdateInterval), &updateDistance, dist + distInc, ue);
}
```

Sources: [src/mmwave/examples/mmwave-tdma.cc:1-167]()

### mmwave-epc-tdma.cc

Similar to mmwave-tdma.cc but integrates EPC functionality for end-to-end connectivity.

Key features:
- TDMA scheduling with EPC integration
- Random UE positioning
- OnOff application for traffic generation
- Configurable parameters (HARQ, RLC mode, etc.)

Sources: [src/mmwave/examples/mmwave-epc-tdma.cc:1-257]()

## Transport Protocol Examples

These examples focus on transport layer protocols over mmWave networks.

### mmwave-tcp-example.cc

Demonstrates TCP performance over mmWave networks without buildings. Useful for baseline TCP performance evaluation.

Key features:
- TCP Cubic congestion control
- Traces of TCP congestion window, RTT, and data transfer
- Configurable TCP parameters
- Fixed node positions

```cpp
// TCP configuration
Config::SetDefault("ns3::TcpL4Protocol::SocketType", TypeIdValue(TcpCubic::GetTypeId()));
Config::SetDefault("ns3::TcpSocketBase::MinRto", TimeValue(MilliSeconds(200)));
Config::SetDefault("ns3::TcpSocket::SegmentSize", UintegerValue(2500));
Config::SetDefault("ns3::TcpSocket::DelAckCount", UintegerValue(1));
Config::SetDefault("ns3::TcpSocket::SndBufSize", UintegerValue(131072 * 100));
Config::SetDefault("ns3::TcpSocket::RcvBufSize", UintegerValue(131072 * 100));
```

Sources: [src/mmwave/examples/mmwave-tcp-example.cc:1-312]()

### mmwave-tcp-building-example.cc

Already covered in the Channel and Propagation Examples section. It combines TCP with building obstacles.

## Carrier Aggregation Examples

These examples demonstrate carrier aggregation capabilities in mmWave networks.

### mmwave-ca-same-bandwidth.cc

Shows carrier aggregation with two component carriers of equal bandwidth.

Key features:
- Two component carriers with equal bandwidth
- Configurable carrier frequencies
- Channel condition models (LOS/NLOS)
- Single UE with fixed position

```cpp
// Create component carriers
Ptr<MmWaveComponentCarrier> cc0 = CreateObject<MmWaveComponentCarrier>();
cc0->SetConfigurationParameters(phyMacConfig0);
cc0->SetAsPrimary(true);

if (useCa) {
    // Create second CC
    Ptr<MmWaveComponentCarrier> cc1 = CreateObject<MmWaveComponentCarrier>();
    cc1->SetConfigurationParameters(phyMacConfig1);
    cc1->SetAsPrimary(false);
    ccMap[1] = *cc1;
}
```

Sources: [src/mmwave/examples/mmwave-ca-same-bandwidth.cc:1-216]()

### mmwave-ca-diff-bandwidth.cc

Demonstrates carrier aggregation with component carriers having different bandwidths.

Key features:
- Two component carriers with different bandwidths
- Bandwidth division configurable via parameter
- Choice of scheduler type (round-robin or bandwidth-based)
- Random UE mobility

Sources: [src/mmwave/examples/mmwave-ca-diff-bandwidth.cc:1-348]()

## Adaptive Modulation and Coding Examples

These examples test the Adaptive Modulation and Coding (AMC) capabilities of the mmWave module.

### mmwave-amc-test.cc

Tests AMC by varying the SINR values over time and observing the selected MCS (Modulation and Coding Scheme).

Key features:
- Scheduled SINR updates
- Traces of MCS selection
- Fixed UE position
- Configurable SINR range and step size

```cpp
// Update SINR and observe MCS selection
void updateSnr(double snrInit, Ptr<MmWaveEnbNetDevice> enbDev, 
              Ptr<SpectrumModel> model, Ptr<MmWaveAmc> amc) {
    // Create spectrum values with the given SNR
    SpectrumValue specVals(model);
    for (unsigned ichunk = 0; ichunk < model->GetNumBands(); ichunk++) {
        *specIt = std::pow(10, snrInit / 10);
        specIt++;
    }
    
    // Select MCS based on the SINR
    int mcsTmp = 28;
    uint8_t mcs = 0;
    amc->CreateCqiFeedbackWbTdma(specVals, mcs);
    
    // Update the eNB with selected MCS
    enbDev->GetMac()->SetMcs(mcs);
    
    // Schedule next update
    if (snrInit <= snrMaxDb) {
        Simulator::Schedule(MilliSeconds(snrUpdateIntervalMs),
                          &updateSnr, snrInit + 0.1, enbDev, model, amc);
    }
}
```

Sources: [src/mmwave/examples/mmwave-amc-test.cc:1-208]()

### mmwave-amc-test2.cc

Tests AMC by varying path loss rather than SINR directly.

Key features:
- Scheduled path loss updates
- Fixed MCS option
- Configurable path loss range and step size
- RLC AM/UM selection

```cpp
// Update path loss and observe performance
void updateLoss(double loss, Ptr<MmWavePropagationLossModel> model) {
    NS_LOG_INFO("************* Path loss changing to " << loss << " *************");
    model->SetLossFixedDb(loss);
    if (loss < lossMax) {
        Simulator::Schedule(MilliSeconds(updateInterval), &updateLoss, loss + increment, model);
    }
}
```

Sources: [src/mmwave/examples/mmwave-amc-test2.cc:1-190]()

### mmwave-epc-amc-test.cc

Similar to mmwave-amc-test2.cc but includes EPC integration for end-to-end testing.

Key features:
- EPC integration
- Path loss variation
- UDP or TCP traffic options
- Configurable parameters for testing different scenarios

Sources: [src/mmwave/examples/mmwave-epc-amc-test.cc:1-254]()

## Running Examples

Examples can be run from the ns-3 root directory using the `./ns3` command. For example:

```bash
./ns3 run "mmwave-example"
```

To pass command-line arguments to the example:

```bash
./ns3 run "mmwave-simple-epc --numUe=5 --simTime=10.0"
```

For examples with multiple configuration options, use the `--PrintHelp` option to see available parameters:

```bash
./ns3 run "mc-twoenbs --PrintHelp"
```

## Common Configuration Parameters

Here's a table of common configuration parameters used across multiple examples:

| Parameter | Class | Description | Default |
|-----------|-------|-------------|---------|
| `RlcAmEnabled` | `MmWaveHelper` | Enable RLC Acknowledged Mode | Varies |
| `HarqEnabled` | `MmWaveHelper` | Enable Hybrid ARQ | `true` |
| `FixedMcsDl` | `MmWaveFlexTtiMacScheduler` | Use fixed MCS for downlink | `false` |
| `McsDefaultDl` | `MmWaveFlexTtiMacScheduler` | Default downlink MCS if fixed | - |
| `FixedMcsUl` | `MmWaveFlexTtiMacScheduler` | Use fixed MCS for uplink | `false` |
| `McsDefaultUl` | `MmWaveFlexTtiMacScheduler` | Default uplink MCS if fixed | - |
| `UseIdealRrc` | `MmWaveHelper` | Use ideal RRC protocol | `true` |
| `Blockage` | `ThreeGppChannelModel` | Enable blockage modeling | `false` |
| `UpdatePeriod` | `ThreeGppChannelModel` | Channel update period | Varies |
| `Ber` | `MmWaveAmc` | Target bit error rate | `0.01` |

Sources: Multiple example files

## Conclusion

The mmWave module provides a comprehensive set of examples that demonstrate its various capabilities, from basic functionality to advanced features like multi-connectivity and carrier aggregation. These examples serve as a starting point for creating your own simulations and can be extended to meet specific research requirements.

For more detailed information about the mmWave module architecture, see [Architecture](#2). For information about specific components like PHY layer, MAC layer, or channel models, refer to their respective wiki pages.

---

# Page: Basic Examples

# Basic Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mmwave/examples/mmwave-amc-test.cc](src/mmwave/examples/mmwave-amc-test.cc)
- [src/mmwave/examples/mmwave-amc-test2.cc](src/mmwave/examples/mmwave-amc-test2.cc)
- [src/mmwave/examples/mmwave-ca-diff-bandwidth.cc](src/mmwave/examples/mmwave-ca-diff-bandwidth.cc)
- [src/mmwave/examples/mmwave-ca-same-bandwidth.cc](src/mmwave/examples/mmwave-ca-same-bandwidth.cc)
- [src/mmwave/examples/mmwave-epc-amc-test.cc](src/mmwave/examples/mmwave-epc-amc-test.cc)
- [src/mmwave/examples/mmwave-epc-tdma.cc](src/mmwave/examples/mmwave-epc-tdma.cc)
- [src/mmwave/examples/mmwave-example.cc](src/mmwave/examples/mmwave-example.cc)
- [src/mmwave/examples/mmwave-simple-epc-ipv6.cc](src/mmwave/examples/mmwave-simple-epc-ipv6.cc)
- [src/mmwave/examples/mmwave-simple-epc.cc](src/mmwave/examples/mmwave-simple-epc.cc)
- [src/mmwave/examples/mmwave-tcp-building-example.cc](src/mmwave/examples/mmwave-tcp-building-example.cc)
- [src/mmwave/examples/mmwave-tcp-example.cc](src/mmwave/examples/mmwave-tcp-example.cc)
- [src/mmwave/examples/mmwave-tdma.cc](src/mmwave/examples/mmwave-tdma.cc)

</details>



This page documents the basic examples provided in the ns3-mmwave module that demonstrate fundamental functionality for mmWave network simulations. These examples serve as starting points for users who want to understand how to set up and run mmWave simulations with different configurations and features. For more advanced examples featuring multi-connectivity, see [Multi-Connectivity Examples](#12.2), and for examples demonstrating carrier aggregation, see [Carrier Aggregation Examples](#12.3).

## Overview of Basic Examples

The mmWave module provides several basic examples that demonstrate different aspects of mmWave network simulation. These examples cover simple point-to-point communications, TCP/UDP data transfer, channel modeling, and adaptive modulation and coding (AMC).

```mermaid
flowchart TD
    start["Basic mmWave Examples"]
    
    cat1["Simple Topology Examples"]
    cat2["Channel/Propagation Examples"]
    cat3["Application Layer Examples"]
    cat4["Scheduler Examples"]
    
    ex1["mmwave-example.cc: Basic mmWave simulation"]
    ex2["mmwave-simple-epc.cc: mmWave with EPC"]
    ex3["mmwave-simple-epc-ipv6.cc: mmWave with IPv6"]
    ex4["mmwave-tcp-example.cc: TCP over mmWave"]
    ex5["mmwave-tcp-building-example.cc: TCP with building obstacles"]
    ex6["mmwave-amc-test.cc: Adaptive Modulation and Coding"]
    ex7["mmwave-amc-test2.cc: AMC with fixed path loss"]
    ex8["mmwave-tdma.cc: TDMA scheduling"]
    ex9["mmwave-epc-tdma.cc: TDMA with EPC"]
    ex10["mmwave-epc-amc-test.cc: AMC with EPC"]
    
    start --> cat1
    start --> cat2
    start --> cat3
    start --> cat4
    
    cat1 --> ex1
    cat1 --> ex2
    cat1 --> ex3
    
    cat3 --> ex4
    cat3 --> ex5
    
    cat2 --> ex6
    cat2 --> ex7
    cat2 --> ex10
    
    cat4 --> ex8
    cat4 --> ex9
```

Sources: 
- [src/mmwave/examples/mmwave-example.cc]()
- [src/mmwave/examples/mmwave-simple-epc.cc]()
- [src/mmwave/examples/mmwave-simple-epc-ipv6.cc]()
- [src/mmwave/examples/mmwave-tcp-example.cc]()
- [src/mmwave/examples/mmwave-tcp-building-example.cc]()
- [src/mmwave/examples/mmwave-amc-test.cc]()
- [src/mmwave/examples/mmwave-amc-test2.cc]()
- [src/mmwave/examples/mmwave-tdma.cc]()
- [src/mmwave/examples/mmwave-epc-tdma.cc]()
- [src/mmwave/examples/mmwave-epc-amc-test.cc]()

## Common Simulation Structure

Most examples in the mmWave module follow a similar structure for setting up and running a simulation:

```mermaid
flowchart TD
    a1["Parse command line arguments"]
    a2["Set default configurations"]
    a3["Create mmWave helper and EPC helper"]
    a4["Set up network topology"]
    a5["Create and position nodes"]
    a6["Install mmWave devices"]
    a7["Configure Internet stack"]
    a8["Install applications"]
    a9["Enable traces and statistics"]
    a10["Run simulation"]
    a11["Process results"]
    
    a1 --> a2 --> a3 --> a4 --> a5 --> a6 --> a7 --> a8 --> a9 --> a10 --> a11
```

Sources:
- [src/mmwave/examples/mmwave-simple-epc.cc:47-215]()
- [src/mmwave/examples/mmwave-example.cc:43-102]()

## Basic Example: mmwave-example.cc

This example demonstrates the most fundamental mmWave setup with 1 eNB and 2 UEs. It creates a simple network topology where UEs are connected to a single base station and basic data bearers are activated.

### Key Components

```mermaid
graph TB
    subgraph "Network Entities"
        eNB["1 eNodeB"]
        UE1["UE 1"]
        UE2["UE 2"]
    end
    
    subgraph "Helper Classes"
        mmWaveHelper["MmWaveHelper"]
    end
    
    subgraph "Configuration"
        phyMacCommon["MmWavePhyMacCommon"]
        bearerSetup["EpsBearer (GBR_CONV_VOICE)"]
    end
    
    mmWaveHelper -->|"InstallEnbDevice()"| eNB
    mmWaveHelper -->|"InstallUeDevice()"| UE1
    mmWaveHelper -->|"InstallUeDevice()"| UE2
    mmWaveHelper -->|"AttachToClosestEnb()"| UE1
    mmWaveHelper -->|"AttachToClosestEnb()"| UE2
    mmWaveHelper -->|"EnableTraces()"| traces["Simulation Traces"]
    mmWaveHelper -->|"ActivateDataRadioBearer()"| bearerSetup
```

### Example Usage

```
./waf --run "mmwave-example"
```

### Key Parameters
- eNB position: (0.0, 0.0, 0.0)
- UE positions: (80.0, 10.0, 0.0) and (80.0, -10.0, 0.0)
- Simulation time: 1 second
- Bearer type: GBR_CONV_VOICE

### Generated Output
- UE SINR traces (UE_X_SINR.txt)
- Transport block size traces (UE_X_Tb_size.txt)

Sources:
- [src/mmwave/examples/mmwave-example.cc:44-102]()

## EPC Example: mmwave-simple-epc.cc

This example demonstrates an end-to-end mmWave network with EPC (Evolved Packet Core) integration. It sets up a connection between UEs and a remote host through the EPC, and includes both downlink and uplink traffic.

### Network Architecture

```mermaid
graph TD
    subgraph "Core Network"
        pgw["PGW Node"]
        remoteHost["Remote Host"]
    end
    
    subgraph "Radio Access Network"
        enb["eNodeB"]
        ue["UE"]
    end
    
    subgraph "Helpers & Configuration"
        mmwaveHelper["MmWaveHelper"]
        epcHelper["MmWavePointToPointEpcHelper"]
        internetStack["InternetStackHelper"]
    end
    
    subgraph "Applications"
        dlClient["UdpClient (DL)"]
        ulClient["UdpClient (UL)"]
        dlSink["PacketSink (DL)"]
        ulSink["PacketSink (UL)"]
    end
    
    mmwaveHelper -->|"SetEpcHelper()"| epcHelper
    mmwaveHelper -->|"InstallEnbDevice()"| enb
    mmwaveHelper -->|"InstallUeDevice()"| ue
    mmwaveHelper -->|"AttachToClosestEnb()"| enb
    
    internetStack -->|"Install()"| ue
    epcHelper -->|"GetPgwNode()"| pgw
    
    remoteHost -->|"Internet P2P Link"| pgw
    pgw --- enb
    enb --- ue
    
    remoteHost --- dlClient
    remoteHost --- ulSink
    ue --- dlSink
    ue --- ulClient
    
    dlClient -->|"UDP Traffic"| dlSink
    ulClient -->|"UDP Traffic"| ulSink
```

### Key Parameters

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| numEnb | 1 | Number of eNodeBs |
| numUe | 1 | Number of UEs per eNodeB |
| simTime | 2.0 | Simulation time in seconds |
| interPacketInterval | 100 | Interval between packets in microseconds |
| minDistance | 10.0 | Minimum eNB-UE distance in meters |
| maxDistance | 150.0 | Maximum eNB-UE distance in meters |
| harqEnabled | true | Enable HARQ (Hybrid ARQ) |
| rlcAmEnabled | false | Enable RLC Acknowledged Mode |

### Example Usage

```
./waf --run "mmwave-simple-epc --numUe=2 --simTime=3.0"
```

### Generated Output
- PCAP traces (if enabled through p2ph.EnablePcapAll)
- Standard mmWave module traces (SINR, MAC stats, etc.)

Sources:
- [src/mmwave/examples/mmwave-simple-epc.cc:47-216]()

## Building Example: mmwave-tcp-building-example.cc

This example demonstrates TCP data transmission over mmWave links in an environment with building obstacles. It shows how buildings affect signal propagation and network performance.

### Simulation Scenario

```mermaid
graph TD
    subgraph "End Hosts"
        remoteHost["Remote Host"]
        ue["UE"]
    end
    
    subgraph "Network Infrastructure"
        pgw["PGW"]
        enb["eNodeB (25m height)"]
    end
    
    subgraph "Building Scenarios"
        building1["Scenario 1: Single Building"]
        building2["Scenario 2: Three Buildings"]
        building3["Scenario 3: Six Small Buildings"]
    end
    
    subgraph "Applications"
        tcpSocket["TcpSocket"]
        appTraffic["MyApp (TCP Traffic)"]
        sink["PacketSink"]
    end
    
    subgraph "Helpers"
        mmWaveHelper["MmWaveHelper"]
        epcHelper["MmWavePointToPointEpcHelper"]
        buildingsHelper["BuildingsHelper"]
    end
    
    remoteHost -->|"P2P Link"| pgw
    pgw --> enb
    enb -->|"mmWave Link"| ue
    
    mmWaveHelper -->|"SetChannelConditionModelType"| buildModel["BuildingsChannelConditionModel"]
    buildingsHelper -->|"Install"| enb
    buildingsHelper -->|"Install"| ue
    
    building1 -.->|"Affects"| buildModel
    building2 -.->|"Affects"| buildModel
    building3 -.->|"Affects"| buildModel
    
    remoteHost -->|"Hosts"| appTraffic
    appTraffic -->|"Sends data via"| tcpSocket
    tcpSocket -->|"Connects to"| sink
    ue -->|"Hosts"| sink
```

### Mobility Pattern

The example implements a simple mobility scenario where the UE moves along the Y-axis:
1. UE starts at position (70, -2.0, 1.8)
2. Moves at 1.0 m/s along Y-axis
3. At 0.5s, speed increases to 1.5 m/s
4. At 1.0s, UE stops moving

### Building Scenario Options

| Scenario | Description |
|----------|-------------|
| 1 | Single building with dimensions (40.0-60.0, 0.0-6.0, 0.0-15.0) |
| 2 | Three buildings positioned to create partial blockage |
| 3 | Six small randomly located buildings simulating trees and human blockage |

### Key Parameters

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| scenario | 1 | Building scenario selection (1-3) |
| stopTime | 1.0 | Traffic stop time in seconds |
| simStopTime | 1.5 | Simulation stop time in seconds |
| harqEnabled | true | Enable HARQ (Hybrid ARQ) |
| rlcAmEnabled | true | Enable RLC Acknowledged Mode |
| tcp | true | Use TCP (true) or UDP (false) |

### Example Usage

```
./waf --run "mmwave-tcp-building-example --scenario=2 --simStopTime=2.0"
```

### Output Traces
- TCP congestion window size (mmWave-tcp-window-newreno.txt)
- TCP RTT values (mmWave-tcp-rtt-newreno.txt)
- Received data (mmWave-tcp-data-newreno.txt)

Sources:
- [src/mmwave/examples/mmwave-tcp-building-example.cc:53-503]()

## TDMA Example: mmwave-tdma.cc

This example demonstrates TDMA (Time Division Multiple Access) scheduling in mmWave networks. It focuses on how distance affects the performance with a UE that increases its distance from the eNB over time.

### Distance Update Pattern

```mermaid
sequenceDiagram
    participant s as Simulator
    participant u as UE Node
    participant m as MobilityModel
    
    Note over s,m: UE starts at minimum distance (distMin)
    s->>m: Set initial position
    loop Every distUpdateInterval ms
        s->>u: updateDistance(dist + distInc)
        u->>m: SetPosition(new Vector)
        Note over m: UE position updated
    end
    Note over s,m: Continues until maximum distance (distMax) is reached
```

### Key Parameters

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| numEnb | 1 | Number of eNodeBs |
| numUe | 1 | Number of UEs |
| distMin | 15.0 | Initial eNB-UE distance in meters |
| distMax | 250.0 | Final eNB-UE distance in meters |
| distInc | 5.0 | Distance increment in meters |
| distUpdateInterval | 100.0 | Time between distance updates in milliseconds |
| harqEnabled | true | Enable HARQ (Hybrid ARQ) |
| mcsDl | -1 | Fixed DL MCS (-1 for adaptive) |
| channelState | "n" | Channel state: "l"=LOS, "n"=NLOS |

### Example Usage

```
./waf --run "mmwave-tdma --distMin=20 --distMax=200 --distInc=10"
```

### Expected Output

The simulation produces trace files that show how performance metrics change as the UE's distance from the eNB increases:
- UE SINR traces (UE_X_SINR.txt)
- Transport block size traces (UE_X_Tb_size.txt)

Sources:
- [src/mmwave/examples/mmwave-tdma.cc:46-167]()

## AMC Test Examples

The mmWave module provides two AMC (Adaptive Modulation and Coding) test examples:

1. **mmwave-amc-test.cc**: Tests AMC by increasing the SNR over time
2. **mmwave-amc-test2.cc**: Tests AMC by varying the path loss over time

### mmwave-amc-test.cc

This example demonstrates how the AMC adapts the modulation and coding scheme based on changing SNR conditions.

```mermaid
flowchart TD
    start["Simulation Start"]
    setup["Setup Network with Fixed Positions"]
    init["Initialize SNR to Minimum Value"]
    updateSNR["Schedule SNR Update (snrInit + increment)"]
    amc["AMC Module Selects MCS Based on New SNR"]
    
    loop["Loop until SNR reaches maximum"]
    
    finish["Simulation Complete"]
    
    start --> setup --> init --> updateSNR --> amc
    amc --> loop
    loop -->|"SNR < snrMaxDb"| updateSNR
    loop -->|"SNR >= snrMaxDb"| finish
```

### mmwave-amc-test2.cc

This example focuses on path loss variation to test the AMC mechanism.

```mermaid
flowchart TD
    start["Simulation Start"]
    setup["Setup Network with Fixed Positions"]
    init["Initialize Path Loss to Minimum Value"]
    updateLoss["Schedule Path Loss Update (loss + increment)"]
    propagation["Path Loss Model Updates Loss Value"]
    sinr["Resulting SINR Changes"]
    amc["AMC Module Selects New MCS"]
    
    loop["Loop until path loss reaches maximum"]
    
    finish["Simulation Complete"]
    
    start --> setup --> init --> updateLoss --> propagation --> sinr --> amc
    amc --> loop
    loop -->|"Loss < lossMax"| updateLoss
    loop -->|"Loss >= lossMax"| finish
```

### Key Parameters (mmwave-amc-test2)

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| harqEnabled | true | Enable HARQ (Hybrid ARQ) |
| rlcAmEnabled | true | Enable RLC Acknowledged Mode |
| mcs | -1 | Fixed MCS value (-1 for adaptive) |
| channelState | "n" | Channel state: "l"=LOS, "n"=NLOS |
| lossMin | 100.0 | Initial path loss in dB |
| lossMax | 145.0 | Final path loss in dB |
| increment | 0.5 | Path loss increment in dB |
| updateInterval | 100.0 | Time between updates in milliseconds |

### Example Usage

```
./waf --run "mmwave-amc-test2 --lossMin=90 --lossMax=150 --increment=1.0"
```

Sources:
- [src/mmwave/examples/mmwave-amc-test.cc:52-208]()
- [src/mmwave/examples/mmwave-amc-test2.cc:52-189]()

## EPC-AMC Test Example

The `mmwave-epc-amc-test.cc` example combines EPC integration with the AMC testing framework. It provides a more realistic end-to-end scenario where AMC adapts to varying channel conditions in a complete network setup.

```mermaid
graph TD
    subgraph "End-to-End Network"
        remoteHost["Remote Host"]
        pgw["PGW"]
        enb["eNodeB"]
        ue["UE"]
    end
    
    subgraph "Path Loss Testing"
        lossUpdate["UpdateLoss() Function"]
        pathLossModel["MmWavePropagationLossModel"]
    end
    
    subgraph "Applications"
        dlClient["UdpClient (DL)"]
        ulClient["UdpClient (UL)"]
        dlSink["PacketSink (DL)"]
        ulSink["PacketSink (UL)"]
    end
    
    remoteHost -->|"P2P link"| pgw
    pgw --> enb
    enb -->|"mmWave Link"| ue
    
    lossUpdate -->|"SetLossFixedDb()"| pathLossModel
    pathLossModel -->|"Affects"| enb
    pathLossModel -->|"Affects"| ue
    
    remoteHost -->|"Hosts"| dlClient
    remoteHost -->|"Hosts"| ulSink
    ue -->|"Hosts"| dlSink
    ue -->|"Hosts"| ulClient
```

### Key Parameters

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| numEnb | 1 | Number of eNodeBs |
| numUe | 1 | Number of UEs |
| harqEnabled | true | Enable HARQ (Hybrid ARQ) |
| rlcAmEnabled | true | Enable RLC Acknowledged Mode |
| mcsDl | -1 | Fixed MCS value (-1 for adaptive) |
| channelState | "n" | Channel state: "l"=LOS, "n"=NLOS |
| lossMin | 100.0 | Initial path loss in dB |
| lossMax | 145.0 | Final path loss in dB |
| increment | 5.0 | Path loss increment in dB |
| updateInterval | 100.0 | Time between updates in milliseconds |
| interPacketInterval | 1000 | Interval between packets in microseconds |

### Example Usage

```
./waf --run "mmwave-epc-amc-test --lossMin=95 --lossMax=140 --updateInterval=200"
```

Sources:
- [src/mmwave/examples/mmwave-epc-amc-test.cc:52-274]()

## Command Line Arguments

Most examples support various command line arguments for customizing the simulation. Here's a summary of common arguments across multiple examples:

| Argument | Description | Example Values |
|----------|-------------|----------------|
| --numEnb | Number of eNodeBs | 1, 2, 3... |
| --numUe | Number of UEs per eNodeB | 1, 2, 3... |
| --simTime | Simulation duration in seconds | 1.0, 2.0, 5.0... |
| --harq | Enable/disable HARQ | true, false |
| --rlcAm | Enable/disable RLC Acknowledged Mode | true, false |
| --interPacketInterval | Interval between packets (μs) | 100, 1000, 10000... |
| --mcsDl | Fixed downlink MCS (if < 0, adaptive) | -1, 0-28 |
| --channelState | Channel state model | "l" (LOS), "n" (NLOS) |
| --lossMin | Initial path loss (dB) | 100.0, 95.0... |
| --lossMax | Final path loss (dB) | 145.0, 150.0... |
| --updateInterval | Update interval for dynamic params (ms) | 100.0, 200.0... |

Example of using command line arguments:

```
./waf --run "mmwave-simple-epc --numUe=3 --simTime=5.0 --harq=true --rlcAm=true"
```

## Trace Output Files

The examples produce various trace files that can be used to analyze the behavior and performance of the mmWave network:

| Trace File | Description | Generated By |
|------------|-------------|--------------|
| UE_X_SINR.txt | SINR values for each sub-band | Most examples |
| UE_X_Tb_size.txt | Transport block sizes | Most examples |
| mmWave-tcp-window[-newreno].txt | TCP congestion window sizes | TCP examples |
| mmWave-tcp-rtt[-newreno].txt | TCP RTT measurements | TCP examples |
| mmWave-tcp-data[-newreno].txt | TCP received data | TCP examples |
| mmWave-udp-data[-am].txt | UDP received data | UDP examples |
| mmwave-sgi-capture-*.pcap | PCAP traces of packets | When enabled |

---

# Page: Multi-Connectivity Examples

# Multi-Connectivity Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [src/lte/model/lte-rrc-protocol-ideal.cc](src/lte/model/lte-rrc-protocol-ideal.cc)
- [src/mmwave/examples/mc-twoenbs-ipv6.cc](src/mmwave/examples/mc-twoenbs-ipv6.cc)
- [src/mmwave/examples/mc-twoenbs.cc](src/mmwave/examples/mc-twoenbs.cc)
- [src/mmwave/model/mmwave-lte-rrc-protocol-real.cc](src/mmwave/model/mmwave-lte-rrc-protocol-real.cc)
- [src/mmwave/model/mmwave-rrc-protocol-ideal.cc](src/mmwave/model/mmwave-rrc-protocol-ideal.cc)
- [src/mmwave/model/mmwave-rrc-protocol-ideal.h](src/mmwave/model/mmwave-rrc-protocol-ideal.h)

</details>



This page explains the multi-connectivity examples available in the ns3-mmwave module, demonstrating how UE devices can simultaneously connect to LTE and mmWave networks. These examples showcase dual connectivity scenarios where devices can maintain connections to both radio access technologies, enabling more reliable communications by leveraging the high bandwidth of mmWave while maintaining the stability of LTE connections. For information about carrier aggregation, see [Carrier Aggregation Examples](#12.3).

## Overview of Multi-Connectivity Examples

The ns3-mmwave module provides simulation examples that demonstrate dual connectivity between LTE and mmWave networks. These examples include scenarios where a UE connects to both radio access technologies and can switch between them as environmental conditions change. The examples demonstrate handover procedures, connection management, and the benefits of maintaining connections to multiple radio access networks.

### Available Examples

The module provides two main multi-connectivity examples:

1. **mc-twoenbs** - A simulation with one LTE eNB and two mmWave eNBs, demonstrating handovers as a UE moves across the simulation area
2. **mc-twoenbs-ipv6** - Similar to the first example but using IPv6 addressing instead of IPv4

Sources: [src/mmwave/examples/mc-twoenbs.cc](), [src/mmwave/examples/mc-twoenbs-ipv6.cc]()

## Multi-Connectivity Architecture

The multi-connectivity examples use a specialized `McUeNetDevice` that can connect to both LTE and mmWave networks simultaneously. This enables the implementation of dual connectivity scenarios where a device maintains connections to both radio access technologies.

### Architecture Diagram

```mermaid
flowchart TB
    subgraph "Core Network"
        pgw["PGW (Packet Gateway)"]
        sgw["SGW (Serving Gateway)"]
        mme["MME (Mobility Management Entity)"]
    end
    
    subgraph "LTE Radio Access Network"
        lteENB["LteEnbNetDevice"]
        lteRRC["LteEnbRrc"]
        ltePDCP["PDCP Layer"]
        lteRLC["RLC Layer"]
        lteMAC["MAC Layer"]
        ltePHY["PHY Layer"]
        
        lteRRC --- lteENB
        ltePDCP --- lteRRC
        lteRLC --- ltePDCP
        lteMAC --- lteRLC
        ltePHY --- lteMAC
    end
    
    subgraph "mmWave Radio Access Network"
        mmENB1["MmWaveEnbNetDevice (1)"]
        mmENB2["MmWaveEnbNetDevice (2)"]
        mmRRC1["LteEnbRrc for mmWave (1)"]
        mmRRC2["LteEnbRrc for mmWave (2)"]
        mmPDCP1["PDCP Layer (1)"]
        mmPDCP2["PDCP Layer (2)"]
        mmRLC1["RLC Layer (1)"]
        mmRLC2["RLC Layer (2)"]
        mmMAC1["MmWaveEnbMac (1)"]
        mmMAC2["MmWaveEnbMac (2)"]
        mmPHY1["MmWaveEnbPhy (1)"]
        mmPHY2["MmWaveEnbPhy (2)"]
        
        mmRRC1 --- mmENB1
        mmPDCP1 --- mmRRC1
        mmRLC1 --- mmPDCP1
        mmMAC1 --- mmRLC1
        mmPHY1 --- mmMAC1
        
        mmRRC2 --- mmENB2
        mmPDCP2 --- mmRRC2
        mmRLC2 --- mmPDCP2
        mmMAC2 --- mmRLC2
        mmPHY2 --- mmMAC2
    end
    
    subgraph "UE Device"
        mcUE["McUeNetDevice"]
        lteUE["LteUeRrc"]
        mmUE["MmWaveUeRrc"]
        mcPDCP["McUePdcp"]
        ueRLC["RLC Layer"]
        lteMAC_UE["LteMacSapProvider"]
        mmMAC_UE["MmWaveMacSapProvider"]
        ltePHY_UE["LteUePhy"]
        mmPHY_UE["MmWaveUePhy"]
        
        lteUE --- mcUE
        mmUE --- mcUE
        mcPDCP --- lteUE
        mcPDCP --- mmUE
        ueRLC --- mcPDCP
        lteMAC_UE --- ueRLC
        mmMAC_UE --- ueRLC
        ltePHY_UE --- lteMAC_UE
        mmPHY_UE --- mmMAC_UE
    end
    
    pgw --- sgw
    sgw --- mme
    mme --- lteENB
    mme --- mmENB1
    mme --- mmENB2
    
    lteENB --- lteUE
    mmENB1 --- mmUE
    mmENB2 --- mmUE
    
    X2link1["X2 Interface"] --- lteENB
    X2link1 --- mmENB1
    X2link2["X2 Interface"] --- lteENB
    X2link2 --- mmENB2
    X2link3["X2 Interface"] --- mmENB1
    X2link3 --- mmENB2
```

Sources: [src/mmwave/examples/mc-twoenbs.cc:660-667](), [src/mmwave/examples/mc-twoenbs.cc:680]()

In this architecture:

1. The `McUeNetDevice` manages both LTE and mmWave connections
2. The X2 interface connects the LTE and mmWave eNodeBs to facilitate handovers and coordination
3. The core network (EPC) provides services to both radio access networks

## The mc-twoenbs Example

The `mc-twoenbs` example demonstrates a scenario with one LTE eNodeB and two mmWave eNodeBs. A multi-connectivity UE device moves between the coverage areas, triggering handovers between the mmWave cells with LTE as a backup connection.

### Simulation Setup

```mermaid
sequenceDiagram
    participant Main as Main Program
    participant Helper as MmWaveHelper
    participant EpcHelper as MmWavePointToPointEpcHelper
    participant Nodes as Node Containers
    participant NetDevs as Network Devices
    participant Apps as Applications
    
    Main->>Helper: Create MmWaveHelper
    Main->>EpcHelper: Create EpcHelper
    Main->>Helper: SetEpcHelper(epcHelper)
    Main->>Helper: Initialize()
    
    Main->>Nodes: Create UE node
    Main->>Nodes: Create LTE eNB node
    Main->>Nodes: Create mmWave eNB nodes (2)
    
    Main->>Nodes: Install mobility model on eNBs (static)
    Main->>Nodes: Install mobility model on UE (moving)
    
    Main->>Helper: InstallLteEnbDevice(lteEnbNodes)
    Main->>Helper: InstallEnbDevice(mmWaveEnbNodes)
    Main->>Helper: InstallMcUeDevice(ueNodes)
    
    Main->>Helper: AddX2Interface(lteEnbNodes, mmWaveEnbNodes)
    Main->>Helper: AttachToClosestEnb(mcUeDevs, mmWaveEnbDevs, lteEnbDevs)
    
    Main->>Apps: Create and install UDP server on UE
    Main->>Apps: Create and install UDP client on remote host
    Main->>Apps: Start applications
    
    Main->>Main: Schedule UE movement
    Main->>Main: Enable traces
    Main->>Main: Run simulation
```

Sources: [src/mmwave/examples/mc-twoenbs.cc:348-761]()

### Key Components of the Example

1. **Environment Setup**:
   - Buildings are created as obstacles for mmWave propagation
   - Three eNodeBs (one LTE and two mmWave) are positioned on the map
   - The UE is initially positioned closer to one mmWave eNB

2. **Movement Pattern**:
   - The UE moves from one side of the simulation area to the other
   - This movement causes the UE to transition from the coverage area of one mmWave eNB to the other

3. **Handover Mechanism**:
   - The example supports three handover modes:
     - Threshold-based (mode 1)
     - Fixed TTT (Time-To-Trigger) (mode 2)
     - Dynamic TTT (mode 3)

4. **Data Traffic**:
   - UDP traffic is generated from a remote host to the UE
   - Statistics are collected to measure performance during handovers

Sources: [src/mmwave/examples/mc-twoenbs.cc:490-507](), [src/mmwave/examples/mc-twoenbs.cc:685-721]()

### Customizable Parameters

The example allows customization of several parameters through command-line arguments or global values:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| numBlocks | Number of buildings between mmWave eNBs | 8 |
| mmWaveDist | Distance between mmWave eNB 1 and 2 | 200 m |
| interPckInterval | Interarrival time of UDP packets | 20 μs |
| bufferSize | RLC tx buffer size | 20 MB |
| x2Latency | Latency on X2 interface | 500 μs |
| mmeLatency | Latency on MME interface | 10000 μs |
| mobileSpeed | Speed of the UE | 2 m/s |
| rlcAmEnabled | Use RLC AM (true) or UM (false) | true |
| handoverMode | Handover mode (1, 2, or 3) | 3 |
| lteUplink | Always use LTE for uplink signaling | false |

Sources: [src/mmwave/examples/mc-twoenbs.cc:264-342](), [src/mmwave/examples/mc-twoenbs.cc:486-526]()

## Multi-Connectivity Handover Process

The handover process in multi-connectivity scenarios involves coordination between LTE and mmWave networks using the X2 interface. The examples implement different handover strategies with varying degrees of complexity.

### Handover State Diagram

```mermaid
stateDiagram-v2
    [*] --> LTEonly: Initial State
    LTEonly --> MmWaveAndLTE: Initial Access to mmWave
    MmWaveAndLTE --> MmWaveHandover: Handover Preparation
    MmWaveHandover --> MmWaveAndLTE: Handover Completion
    MmWaveAndLTE --> LTEonly: mmWave Connection Loss
    MmWaveAndLTE --> [*]: End of Simulation
    LTEonly --> [*]: End of Simulation
    
    state MmWaveHandover {
        [*] --> MeasurementReport: UE reports measurements
        MeasurementReport --> HandoverDecision: eNB decides handover
        HandoverDecision --> X2HandoverPreparation: Prepare target eNB
        X2HandoverPreparation --> HandoverCommand: Send command to UE
        HandoverCommand --> HandoverCompletion: UE connects to target
        HandoverCompletion --> PathSwitch: Update data path
        PathSwitch --> [*]
    }
```

Sources: [src/mmwave/model/mmwave-rrc-protocol-ideal.cc:192-201](), [src/mmwave/model/mmwave-rrc-protocol-ideal.cc:496-503]()

### RRC Protocol Implementation

The multi-connectivity examples use the Radio Resource Control (RRC) protocol to manage connections between UEs and eNodeBs. Two implementations are available:

1. **Ideal RRC Protocol** (`MmWaveRrcProtocolIdeal`):
   - Simplified implementation without packet encoding/decoding
   - Messages are delivered directly with fixed delays
   - Used primarily for testing and demonstration

2. **Real RRC Protocol** (`MmWaveLteRrcProtocolReal`):
   - More realistic implementation with proper packet handling
   - Supports headers and encodes/decodes messages
   - Closer to actual 3GPP specifications

Sources: [src/mmwave/model/mmwave-rrc-protocol-ideal.cc:52-503](), [src/mmwave/model/mmwave-lte-rrc-protocol-real.cc:49-220]()

## RRC Messages for Multi-Connectivity

The following table shows the key RRC messages used in the multi-connectivity handover process:

| Message | Purpose | Direction |
|---------|---------|-----------|
| MeasurementReport | Report signal measurements | UE → eNB |
| RrcConnectionReconfiguration | Configure handover parameters | eNB → UE |
| RrcConnectionReconfigurationCompleted | Confirm handover configuration | UE → eNB |
| RrcConnectionSwitch | Switch between RATs | eNB → UE |
| NotifySecondaryCellConnected | Inform primary cell of successful connection | UE → eNB |
| RrcConnectToMmWave | Direct UE to connect to mmWave cell | eNB → UE |

Sources: [src/mmwave/model/mmwave-rrc-protocol-ideal.cc:182-201](), [src/mmwave/model/mmwave-rrc-protocol-ideal.cc:444-512]()

## Running the Examples

To run the multi-connectivity examples, use the following commands:

For basic mc-twoenbs example:
```
./ns3 run "src/mmwave/examples/mc-twoenbs"
```

With custom parameters:
```
./ns3 run "src/mmwave/examples/mc-twoenbs --numBlocks=5 --mobileSpeed=3 --handoverMode=2"
```

For the IPv6 version:
```
./ns3 run "src/mmwave/examples/mc-twoenbs-ipv6"
```

## Network Configuration in Examples

The examples create a network topology as follows:

```mermaid
graph TD
    subgraph "Network Topology"
        RemoteHost["Remote Host"] --> PGW["PGW (P2P Link)"]
        
        subgraph "EPC"
            PGW
        end
        
        PGW --> LteENB["LTE eNB (cellId 1)"]
        PGW --> MmWaveENB1["mmWave eNB 1 (cellId 2)"]
        PGW --> MmWaveENB2["mmWave eNB 2 (cellId 3)"]
        
        LteENB -.X2 Link.- MmWaveENB1
        LteENB -.X2 Link.- MmWaveENB2
        MmWaveENB1 -.X2 Link.- MmWaveENB2
        
        McUE["MC UE"] <--> LteENB
        McUE <--> MmWaveENB1
        McUE <--> MmWaveENB2
        
        Building1["Building 1"] --- Building2["Building 2"] --- BuildingN["Building N"]
    end
```

Sources: [src/mmwave/examples/mc-twoenbs.cc:567-603](), [src/mmwave/examples/mc-twoenbs.cc:609-632]()

In this configuration:
- The Remote Host connects to the Packet Gateway (PGW) via a point-to-point link
- The PGW connects to all eNodeBs
- The eNodeBs connect to each other via X2 interfaces
- Buildings are placed between mmWave eNodeBs to create obstructions
- The MC UE connects to both LTE and mmWave eNodeBs

## Debugging and Visualization

The examples include utilities for visualization and debugging:

1. **Position Tracking**:
   - The `PrintPosition` function outputs the UE position at specified intervals
   - This helps track movement and correlate with handover events

2. **Gnuplot Output**:
   - Functions for generating Gnuplot-compatible output files are provided
   - These include building locations, UE positions, and eNodeB positions

3. **Statistics Collection**:
   - Various statistics are collected during simulation, including handover times, cell IDs, and packet loss

Sources: [src/mmwave/examples/mc-twoenbs.cc:55-192](), [src/mmwave/examples/mc-twoenbs.cc:744-752]()

## Conclusion

The multi-connectivity examples in the ns3-mmwave module demonstrate how UE devices can maintain simultaneous connections to LTE and mmWave networks. This approach combines the reliability of LTE with the high bandwidth of mmWave, making it suitable for scenarios where mmWave connectivity may be intermittent due to blockages or other environmental factors.

The examples are highly configurable and provide a foundation for exploring different aspects of multi-connectivity, including handover strategies, mobility patterns, and the impact of network parameters on performance.

---

# Page: Carrier Aggregation Examples

# Carrier Aggregation Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mmwave/examples/mmwave-amc-test.cc](src/mmwave/examples/mmwave-amc-test.cc)
- [src/mmwave/examples/mmwave-amc-test2.cc](src/mmwave/examples/mmwave-amc-test2.cc)
- [src/mmwave/examples/mmwave-ca-diff-bandwidth.cc](src/mmwave/examples/mmwave-ca-diff-bandwidth.cc)
- [src/mmwave/examples/mmwave-ca-same-bandwidth.cc](src/mmwave/examples/mmwave-ca-same-bandwidth.cc)
- [src/mmwave/examples/mmwave-epc-amc-test.cc](src/mmwave/examples/mmwave-epc-amc-test.cc)
- [src/mmwave/examples/mmwave-epc-tdma.cc](src/mmwave/examples/mmwave-epc-tdma.cc)
- [src/mmwave/examples/mmwave-example.cc](src/mmwave/examples/mmwave-example.cc)
- [src/mmwave/examples/mmwave-simple-epc-ipv6.cc](src/mmwave/examples/mmwave-simple-epc-ipv6.cc)
- [src/mmwave/examples/mmwave-simple-epc.cc](src/mmwave/examples/mmwave-simple-epc.cc)
- [src/mmwave/examples/mmwave-tcp-building-example.cc](src/mmwave/examples/mmwave-tcp-building-example.cc)
- [src/mmwave/examples/mmwave-tcp-example.cc](src/mmwave/examples/mmwave-tcp-example.cc)
- [src/mmwave/examples/mmwave-tdma.cc](src/mmwave/examples/mmwave-tdma.cc)

</details>



This document describes the carrier aggregation (CA) examples provided in the ns3-mmwave module. Carrier aggregation allows multiple frequency carriers to be used simultaneously, increasing the available bandwidth and thus improving data rates in mmWave communications.

For information about multi-connectivity between LTE and mmWave, see [Multi-Connectivity Examples](#12.2).

## Overview of Carrier Aggregation

Carrier Aggregation is a technique used in cellular networks to increase system bandwidth by combining multiple component carriers (CCs). In the ns3-mmwave module, CA is implemented to allow simulation of mmWave networks using multiple frequency bands simultaneously.

The examples demonstrate:
- Configuration of component carriers with different or same bandwidth allocations
- Use of different carrier aggregation schedulers
- Performance evaluation with carrier aggregation enabled

Sources: [src/mmwave/examples/mmwave-ca-same-bandwidth.cc](), [src/mmwave/examples/mmwave-ca-diff-bandwidth.cc]()

### Key Components in Carrier Aggregation

```mermaid
graph TB
    subgraph "Carrier Aggregation Architecture"
        UE["MmWaveUeNetDevice"]
        ENB["MmWaveEnbNetDevice"]
        
        subgraph "UE Side"
            UECC0["Component Carrier 0"]
            UECC1["Component Carrier 1"]
            UEMAC0["MmWaveUeMac (CC0)"]
            UEMAC1["MmWaveUeMac (CC1)"]
            UEPHY0["MmWaveUePhy (CC0)"]
            UEPHY1["MmWaveUePhy (CC1)"]
            UECARRIERMANAGER["UE Component Carrier Manager"]
        end
        
        subgraph "ENB Side"
            ENBCC0["Component Carrier 0"]
            ENBCC1["Component Carrier 1"]
            ENBMAC0["MmWaveEnbMac (CC0)"]
            ENBMAC1["MmWaveEnbMac (CC1)"]
            ENBPHY0["MmWaveEnbPhy (CC0)"]
            ENBPHY1["MmWaveEnbPhy (CC1)"]
            ENBCARRIERMANAGER["ENB Component Carrier Manager"]
        end
        
        UE --- UECARRIERMANAGER
        UECARRIERMANAGER --- UECC0
        UECARRIERMANAGER --- UECC1
        UECC0 --- UEMAC0
        UECC0 --- UEPHY0
        UECC1 --- UEMAC1
        UECC1 --- UEPHY1
        
        ENB --- ENBCARRIERMANAGER
        ENBCARRIERMANAGER --- ENBCC0
        ENBCARRIERMANAGER --- ENBCC1
        ENBCC0 --- ENBMAC0
        ENBCC0 --- ENBPHY0
        ENBCC1 --- ENBMAC1
        ENBCC1 --- ENBPHY1
        
        UEPHY0 -.->|"Channel 0"| ENBPHY0
        UEPHY1 -.->|"Channel 1"| ENBPHY1
    end
```

Sources: [src/mmwave/examples/mmwave-ca-same-bandwidth.cc:54-114](), [src/mmwave/examples/mmwave-ca-diff-bandwidth.cc:90-123]()

## Carrier Aggregation with Same Bandwidth

This example demonstrates a scenario where carrier aggregation is used with two component carriers of equal bandwidth. A single UE is connected to a single mmWave base station, with the UE at a fixed distance from the BS.

### Configuration

```mermaid
graph LR
    subgraph "Carrier Aggregation (Same Bandwidth)"
        TotalBW["Total Bandwidth (800 MHz)"]
        TotalBW --> CC0["Component Carrier 0\n400 MHz @ 28 GHz"]
        TotalBW --> CC1["Component Carrier 1\n400 MHz @ 73 GHz"]
        CC0 --> UE["User Equipment"]
        CC1 --> UE
        ENB["Base Station"] --> CC0
        ENB --> CC1
    end
```

Key parameters:
- `useCa`: Enable/disable carrier aggregation (default: true)
- `totalBandwidth`: System bandwidth in Hz (default: 800e6)
- `ueDist`: Distance between eNB and UE in meters (default: 50)
- `frequency0`: Center frequency for CC0 (default: 28 GHz)
- `frequency1`: Center frequency for CC1 (default: 73 GHz)
- `condition`: Channel condition ('l' for LOS, 'n' for NLOS)

### Implementation Details

The example creates two component carriers with equal bandwidth (half of the total bandwidth) but different center frequencies:

```
Component Carrier 0 frequency: 28 GHz, bandwidth: 400 MHz
Component Carrier 1 frequency: 73 GHz, bandwidth: 400 MHz
```

The eNB is placed at the center of the simulation area at a height of 15m, while the UE is positioned at a configurable distance from the eNB at a height of 1.6m.

The key steps in the example are:

1. Creating component carrier configurations
   ```cpp
   // Configure first component carrier (CC0)
   Ptr<MmWavePhyMacCommon> phyMacConfig0 = CreateObject<MmWavePhyMacCommon>();
   phyMacConfig0->SetBandwidth(totalBandwidth / 2);
   phyMacConfig0->SetCentreFrequency(frequency0);
   
   // Create CC0 component carrier object
   Ptr<MmWaveComponentCarrier> cc0 = CreateObject<MmWaveComponentCarrier>();
   cc0->SetConfigurationParameters(phyMacConfig0);
   cc0->SetAsPrimary(true);
   ```

2. Enabling carrier aggregation
   ```cpp
   // Set carrier aggregation parameters
   Config::SetDefault("ns3::MmWaveHelper::UseCa", BooleanValue(useCa));
   Config::SetDefault("ns3::MmWaveHelper::NumberOfComponentCarriers", UintegerValue(2));
   Config::SetDefault("ns3::MmWaveHelper::EnbComponentCarrierManager", 
                     StringValue("ns3::MmWaveRrComponentCarrierManager"));
   ```

3. Creating and installing devices
   ```cpp
   // Install devices
   NetDeviceContainer enbNetDevices = helper->InstallEnbDevice(enbNodes);
   NetDeviceContainer ueNetDevices = helper->InstallUeDevice(ueNodes);
   ```

Sources: [src/mmwave/examples/mmwave-ca-same-bandwidth.cc]()

## Carrier Aggregation with Different Bandwidths

This example demonstrates a scenario where carrier aggregation is used with two component carriers having different bandwidth allocations. A single UE is randomly placed within a circle of radius 150m around the BS and moves with a random velocity between 2m/s and 4m/s.

### Configuration

```mermaid
graph LR
    subgraph "Carrier Aggregation (Different Bandwidth)"
        TotalBW["Total Bandwidth (800 MHz)"]
        TotalBW --> CC0["Component Carrier 0\n(1-1/bandDiv)*totalBW @ 28 GHz"]
        TotalBW --> CC1["Component Carrier 1\n(1/bandDiv)*totalBW @ 73 GHz"]
        CC0 --> UE["User Equipment\n(Random position & movement)"]
        CC1 --> UE
        ENB["Base Station"] --> CC0
        ENB --> CC1
    end
```

Key parameters:
- `useCa`: Enable/disable carrier aggregation (default: true)
- `bandDiv`: Bandwidth division factor - CC0 gets (1-1/bandDiv) of total bandwidth, CC1 gets (1/bandDiv) (default: 2)
- `totalBandwidth`: System bandwidth in Hz (default: 800e6)
- `useRR`: If true, use MmWaveRrComponentCarrierManager, else use MmWaveBaRrComponentCarrierManager (default: false)
- `frequency0`: Center frequency for CC0 (default: 28 GHz)
- `frequency1`: Center frequency for CC1 (default: 73 GHz)
- `blockage`: Enable/disable blockage model (default: false)
- `condition`: Channel condition ('l' for LOS, 'n' for NLOS)

### Implementation Details

The example creates two component carriers with different bandwidth allocations controlled by the `bandDiv` parameter:

```
Component Carrier 0 bandwidth: (bandDiv-1)/bandDiv * totalBandwidth
Component Carrier 1 bandwidth: 1/bandDiv * totalBandwidth
```

With the default value of `bandDiv=2`, CC0 gets 50% of the total bandwidth and CC1 gets 50%. Adjusting `bandDiv` allows asymmetric allocation.

The key steps specific to this example are:

1. Creating component carriers with different bandwidths
   ```cpp
   // Configure CC0 with larger bandwidth
   Ptr<MmWavePhyMacCommon> phyMacConfig0 = CreateObject<MmWavePhyMacCommon>();
   phyMacConfig0->SetBandwidth(totalBandwidth * (bandDiv - 1) / bandDiv);
   phyMacConfig0->SetNumerology(MmWavePhyMacCommon::Numerology::NrNumerology2);
   phyMacConfig0->SetCentreFrequency(frequency0);
   
   // Configure CC1 with smaller bandwidth
   Ptr<MmWavePhyMacCommon> phyMacConfig1 = CreateObject<MmWavePhyMacCommon>();
   phyMacConfig1->SetBandwidth(totalBandwidth / bandDiv);
   phyMacConfig1->SetNumerology(MmWavePhyMacCommon::Numerology::NrNumerology2);
   phyMacConfig1->SetCentreFrequency(frequency1);
   ```

2. Selecting the carrier aggregation scheduler
   ```cpp
   if (useRR)
   {
       Config::SetDefault("ns3::MmWaveHelper::EnbComponentCarrierManager",
                         StringValue("ns3::MmWaveRrComponentCarrierManager"));
   }
   else
   {
       Config::SetDefault("ns3::MmWaveHelper::EnbComponentCarrierManager",
                         StringValue("ns3::MmWaveBaRrComponentCarrierManager"));
   }
   ```

3. Setting up UE with random position and mobility
   ```cpp
   // Configure UE mobility
   MobilityHelper uemobility;
   uemobility.SetMobilityModel("ns3::RandomWalk2dMobilityModel",
                              "Bounds", RectangleValue(Rectangle(-200, 200, -200, 200)));
   Config::SetDefault("ns3::UniformDiscPositionAllocator::rho", DoubleValue(150));
   Config::SetDefault("ns3::UniformDiscPositionAllocator::Z", DoubleValue(1.6));
   ```

4. Enabling MAC traces for analysis
   ```cpp
   // Enable UL MAC traces for analyzing carrier usage
   helper->EnableTraces();
   Traces("./"); // enable UL MAC traces
   ```

Sources: [src/mmwave/examples/mmwave-ca-diff-bandwidth.cc]()

## Component Carrier Managers

The ns3-mmwave module provides two types of component carrier managers for scheduling transmission across multiple carriers:

### CC Manager Class Hierarchy

```mermaid
graph TB
    Base["ns3::ComponentCarrierManager"] --> RR["ns3::MmWaveRrComponentCarrierManager"]
    Base --> BARR["ns3::MmWaveBaRrComponentCarrierManager"]
    
    subgraph "Component Carrier Managers"
        RR --> |"Uses"| RRAlgorithm["Round Robin"]
        BARR --> |"Uses"| BARRAlgorithm["Buffer-Aware Round Robin"]
    end
    
    RRAlgorithm -.-> |"Allocates equally"| CC["Component Carriers"]
    BARRAlgorithm -.-> |"Allocates based on buffer status"| CC
```

1. **Round Robin (RR) Manager**
   - Class: `MmWaveRrComponentCarrierManager`
   - Distribution method: Cyclically assigns traffic to component carriers
   - Fairness: Evenly distributes traffic across available CCs
   - Configuration: `Config::SetDefault("ns3::MmWaveHelper::EnbComponentCarrierManager", StringValue("ns3::MmWaveRrComponentCarrierManager"));`

2. **Buffer-Aware Round Robin (BARR) Manager**
   - Class: `MmWaveBaRrComponentCarrierManager`
   - Distribution method: Considers buffer status when assigning traffic to carriers
   - Benefit: Can better adapt to varying traffic patterns and channel conditions
   - Configuration: `Config::SetDefault("ns3::MmWaveHelper::EnbComponentCarrierManager", StringValue("ns3::MmWaveBaRrComponentCarrierManager"));`

Sources: [src/mmwave/examples/mmwave-ca-diff-bandwidth.cc:142-150]()

## Running the Examples

Both carrier aggregation examples can be run with various command-line parameters to experiment with different configurations.

### Running the Same Bandwidth Example

```
./waf --run "mmwave-ca-same-bandwidth --useCa=true --ueDist=100 --frequency0=28e9 --frequency1=73e9"
```

### Running the Different Bandwidth Example

```
./waf --run "mmwave-ca-diff-bandwidth --useCa=true --bandDiv=4 --useRR=true --blockage=true"
```

### Expected Output

When you run these examples, you'll see output similar to this:

```
Component Carrier 0 frequency: 28 GHz, bandwidth: 400 MHz
Component Carrier 1 frequency: 73 GHz, bandwidth: 400 MHz
eNB device installed
Distance: 50 m
UE device installed
```

The Different Bandwidth example also generates a trace file `TxMacPacketTraceUe.txt` that records packet transmissions over each component carrier:

```
Time    CC    Packet size
0.001   0     100
0.002   1     200
...
```

This output can be used to analyze the distribution of traffic across the different component carriers.

## Performance Analysis

To analyze the performance gain from carrier aggregation, you can run the examples with and without CA enabled and compare metrics such as:

- Throughput
- Latency
- Packet loss

You can collect these metrics by enabling the appropriate traces in the simulation:

```cpp
// Enable traces for analysis
mmwaveHelper->EnableTraces();
```

## Summary

The carrier aggregation examples demonstrate how to:

1. Configure and use multiple component carriers in mmWave communications
2. Allocate bandwidth symmetrically or asymmetrically between carriers
3. Use different carrier management strategies (RR vs. BARR)
4. Analyze the performance of carrier aggregation in various scenarios

By experimenting with these examples, you can evaluate the benefits of carrier aggregation in mmWave networks and understand the impact of different configuration parameters on system performance.

Sources: [src/mmwave/examples/mmwave-ca-same-bandwidth.cc](), [src/mmwave/examples/mmwave-ca-diff-bandwidth.cc]()

---

# Page: Python Bindings

# Python Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mmwave/bindings/callbacks_list.py](src/mmwave/bindings/callbacks_list.py)
- [src/mmwave/bindings/modulegen__gcc_ILP32.py](src/mmwave/bindings/modulegen__gcc_ILP32.py)
- [src/mmwave/bindings/modulegen__gcc_LP64.py](src/mmwave/bindings/modulegen__gcc_LP64.py)

</details>



This document describes the Python bindings for the ns3-mmwave module, which allow simulation scripts to be written in Python instead of C++. These bindings provide Python access to the classes, functions, and other elements of the mmwave module through a Python API that closely mirrors the native C++ API.

## Purpose and Architecture

The Python bindings serve several key purposes:

1. **Ease of Use**: Python's simpler syntax and dynamic nature make it easier to create and modify simulation scripts quickly.
2. **Rapid Prototyping**: Python allows for faster iteration cycles during the prototyping phase.
3. **Integration**: Enables the use of Python libraries (e.g., NumPy, Matplotlib) for processing and visualizing simulation results.
4. **Learning Curve**: Lowers the barrier to entry for users less familiar with C++.

The mmwave module's Python bindings are automatically generated using a tool called PyBindGen. This tool creates wrapper code that bridges between the C++ implementation and Python.

```mermaid
graph TD
    subgraph "Python Binding Architecture"
        PY["Python Script"]
        BIND["Python Bindings"]
        CPP["C++ Implementation"]
        
        PY --> |"Calls"| BIND
        BIND --> |"Wraps"| CPP
        CPP --> |"Returns Data"| BIND
        BIND --> |"Returns Python Objects"| PY
    end
```

Sources: [src/mmwave/bindings/modulegen__gcc_LP64.py:1-20]()

## Binding Generation Process

The bindings are generated using a specific process that transforms C++ declarations into Python-compatible wrappers. The key components in this process are:

```mermaid
flowchart TB
    subgraph "Binding Generation Process"
        SCAN["Scan Module Headers"]
        MODULE["Create Module Structure"]
        REGISTER["Register Types"]
        CALLBACKS["Register Callbacks"]
        GENERATE["Generate Binding Code"]
        
        SCAN --> MODULE
        MODULE --> REGISTER
        REGISTER --> CALLBACKS
        CALLBACKS --> GENERATE
    end
```

The key files involved in this process:

1. **modulegen files**: Define the module structure and register types ([src/mmwave/bindings/modulegen__gcc_LP64.py]() and [src/mmwave/bindings/modulegen__gcc_ILP32.py]())
2. **callbacks_list.py**: Contains the callbacks definitions that will be exposed to Python ([src/mmwave/bindings/callbacks_list.py]())

Sources: [src/mmwave/bindings/modulegen__gcc_LP64.py:1-50](), [src/mmwave/bindings/callbacks_list.py:1-10]()

## Module Structure

The Python bindings create a module called `ns.mmwave` that contains all the wrapped classes and functions. This module exists within the broader ns-3 Python ecosystem.

```mermaid
graph TD
    subgraph "NS-3 Python Module Hierarchy"
        NS3["ns3"]
        CORE["ns.core"]
        NETWORK["ns.network"]
        LTE["ns.lte"]
        MMWAVE["ns.mmwave"]
        
        NS3 --> CORE
        NS3 --> NETWORK
        NS3 --> LTE
        NS3 --> MMWAVE
    end
```

Sources: [src/mmwave/bindings/modulegen__gcc_LP64.py:15-20]()

## Key Classes and Types

The mmwave Python bindings expose a wide variety of classes and types. The diagram below shows the most important classes and their relationships:

```mermaid
classDiagram
    class MmWaveHelper {
        Configure()
        CreateChannelModel()
        Install()
    }
    
    class MmWaveEnbNetDevice {
        GetPhy()
        GetMac()
        GetRrc()
    }
    
    class MmWaveUeNetDevice {
        GetPhy()
        GetMac()
        GetRrc()
    }
    
    class McUeNetDevice {
        GetMmWaveRrc()
        GetLteRrc()
    }
    
    class MmWavePhyMacCommon {
        GetNumRb()
        GetNumRefScPerSymbol()
    }
    
    class MmWaveSpectrumPhy {
        CreateChannelModel()
    }
    
    class ThreeGppChannelModel {
        SetAttribute()
        GetChannelParams()
    }
    
    MmWaveHelper --> MmWaveEnbNetDevice: creates
    MmWaveHelper --> MmWaveUeNetDevice: creates
    MmWaveHelper --> McUeNetDevice: creates
    MmWaveHelper --> ThreeGppChannelModel: configures
    MmWaveEnbNetDevice --> MmWaveSpectrumPhy: contains
    MmWaveUeNetDevice --> MmWaveSpectrumPhy: contains
    MmWaveSpectrumPhy --> ThreeGppChannelModel: uses
```

Sources: [src/mmwave/bindings/modulegen__gcc_LP64.py:132-145]()

## Type Conversion

The Python bindings include type conversion mechanisms that allow Python types to be converted to C++ types and vice versa. The table below shows some of the key type conversions:

| Python Type | C++ Type |
|-------------|----------|
| int | uint16_t, uint32_t, etc. |
| float | double, long double |
| str | std::string |
| list | std::vector, std::list |
| dict | std::map |
| tuple | custom structs |
| None | nullptr |
| bool | bool |

Sources: [src/mmwave/bindings/modulegen__gcc_LP64.py:49-52](), [src/mmwave/bindings/modulegen__gcc_LP64.py:344-346]()

## Callback Handling

Callbacks are an important part of ns-3, allowing for event-driven programming. In the Python bindings, callbacks are represented as Python callables (functions or methods) that can be passed to C++ code.

```mermaid
sequenceDiagram
    participant PyScript as "Python Script"
    participant Bindings as "Python Bindings"
    participant C++ as "C++ Implementation"
    
    PyScript->>Bindings: Register callback function
    Bindings->>C++: Create C++ callback
    C++-->>Bindings: Store callback
    
    Note over C++: Event occurs
    
    C++->>Bindings: Invoke callback
    Bindings->>PyScript: Call Python function
    PyScript-->>Bindings: Return result
    Bindings-->>C++: Convert and return result
```

The `callbacks_list.py` file defines all the callback signatures that are available in the Python bindings:

Sources: [src/mmwave/bindings/callbacks_list.py:1-57]()

## Using the Python Bindings

To use the mmwave Python bindings, you need to:

1. Build ns-3 with Python bindings enabled
2. Import the required modules in your Python script
3. Create and configure your simulation using the Python API

Here's the basic structure of a Python script using the mmwave module:

```python
# Import ns-3 modules
import ns.core
import ns.network
import ns.mobility
import ns.internet
import ns.mmwave
import ns.lte

# Create simulation helpers
mmwave_helper = ns.mmwave.MmWaveHelper()
epc_helper = ns.mmwave.MmWavePointToPointEpcHelper()
mmwave_helper.SetEpcHelper(epc_helper)

# Configure the mmwave module
mmwave_helper.SetSchedulerType("ns3::MmWaveFlexTtiMacScheduler")
mmwave_helper.SetPathlossModelType("ns3::ThreeGppUmaPropagationLossModel")

# Create nodes
ue_nodes = ns.network.NodeContainer()
enb_nodes = ns.network.NodeContainer()
ue_nodes.Create(1)
enb_nodes.Create(1)

# Install mmwave devices
mmwave_helper.InstallEnbDevice(enb_nodes)
mmwave_helper.InstallUeDevice(ue_nodes)

# Run the simulation
ns.core.Simulator.Stop(ns.core.Seconds(1.0))
ns.core.Simulator.Run()
ns.core.Simulator.Destroy()
```

## Example Use Cases

The Python bindings are particularly useful for:

1. **Parameter sweeps**: Quickly testing different parameter combinations
2. **Complex scenarios**: Building sophisticated simulation scenarios with fewer lines of code
3. **Data analysis**: Processing and visualizing simulation results using Python's data science libraries
4. **Integration with other tools**: Connecting ns-3 simulations with other Python-based systems

## Available Python Bindings

The mmwave module includes Python bindings for many key components:

1. **Helper classes**: MmWaveHelper, MmWavePointToPointEpcHelper
2. **Physical layer**: MmWaveSpectrumPhy, MmWaveEnbPhy, MmWaveUePhy
3. **MAC layer**: MmWaveEnbMac, MmWaveUeMac
4. **Scheduling**: MmWaveFlexTtiMacScheduler and its variants
5. **Propagation models**: ThreeGppChannelModel, BuildingsObstaclePropagationLossModel
6. **Device models**: MmWaveEnbNetDevice, MmWaveUeNetDevice, McUeNetDevice
7. **Beamforming**: MmWaveBeamformingModel and derived classes

Sources: [src/mmwave/bindings/modulegen__gcc_LP64.py:132-145]()

## Error Handling

The Python bindings include error handling to manage exceptions that might occur in the C++ code:

```mermaid
flowchart LR
    subgraph "Error Handling"
        PY["Python Code"]
        WRAPPER["Binding Wrapper"]
        CPP["C++ Function"]
        HANDLER["Error Handler"]
        
        PY --> WRAPPER
        WRAPPER --> CPP
        CPP -- "Exception" --> HANDLER
        HANDLER -- "Python Warning" --> PY
    end
```

This is implemented through an `ErrorHandler` class that converts C++ exceptions to Python warnings.

Sources: [src/mmwave/bindings/modulegen__gcc_LP64.py:4-11](), [src/mmwave/bindings/modulegen__gcc_ILP32.py:4-11]()

## Limitations

While the Python bindings provide access to most of the mmwave module's functionality, there are some limitations to be aware of:

1. **Performance**: Python simulations may run slower than equivalent C++ simulations
2. **Memory usage**: The Python interpreter and bindings introduce additional memory overhead
3. **API coverage**: Not all C++ functions and classes may have Python equivalents
4. **Debug information**: Stack traces may be less informative due to crossing the language boundary

## Conclusion

The Python bindings for the ns3-mmwave module provide a powerful and flexible way to create and run mmWave network simulations using Python. They combine the comprehensive simulation capabilities of ns-3 with the ease of use and rich ecosystem of Python, making them an excellent choice for research, development, and educational purposes.