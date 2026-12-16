<!-- source: DeepWiki mcp.deepwiki.com · repo nyuwireless-unipd/ns3-mmwave · page 1 Overview · fetched 2026-11-22 -->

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

