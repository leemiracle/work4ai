# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [bin/veins_launchd](bin/veins_launchd)
- [configure](configure)
- [doc/manual/manual.md](doc/manual/manual.md)
- [doc/manual/timermanager.md](doc/manual/timermanager.md)
- [doc/version.sh](doc/version.sh)
- [doxy.cfg](doxy.cfg)
- [examples/veins/RSUExampleScenario.ned](examples/veins/RSUExampleScenario.ned)
- [examples/veins/omnetpp.ini](examples/veins/omnetpp.ini)
- [format-code.sh](format-code.sh)
- [run](run)
- [src/scripts/veins_run.in.py](src/scripts/veins_run.in.py)
- [src/veins/modules/application/traci/TraCIDemoTrafficLightApp.cc](src/veins/modules/application/traci/TraCIDemoTrafficLightApp.cc)
- [src/veins/modules/application/traci/TraCIDemoTrafficLightApp.h](src/veins/modules/application/traci/TraCIDemoTrafficLightApp.h)
- [src/veins/modules/application/traci/TraCIDemoTrafficLightApp.ned](src/veins/modules/application/traci/TraCIDemoTrafficLightApp.ned)
- [src/veins/modules/mobility/traci/TraCICommandInterface.cc](src/veins/modules/mobility/traci/TraCICommandInterface.cc)
- [src/veins/modules/mobility/traci/TraCICommandInterface.h](src/veins/modules/mobility/traci/TraCICommandInterface.h)
- [src/veins/modules/mobility/traci/TraCIConstants.h](src/veins/modules/mobility/traci/TraCIConstants.h)
- [src/veins/modules/mobility/traci/TraCIScenarioManager.cc](src/veins/modules/mobility/traci/TraCIScenarioManager.cc)
- [src/veins/modules/mobility/traci/TraCIScenarioManager.h](src/veins/modules/mobility/traci/TraCIScenarioManager.h)
- [src/veins/modules/mobility/traci/TraCIScenarioManager.ned](src/veins/modules/mobility/traci/TraCIScenarioManager.ned)
- [src/veins/modules/obstacle/VehicleObstacleControl.cc](src/veins/modules/obstacle/VehicleObstacleControl.cc)
- [src/veins/modules/obstacle/VehicleObstacleControl.h](src/veins/modules/obstacle/VehicleObstacleControl.h)
- [src/veins/modules/obstacle/VehicleObstacleControl.ned](src/veins/modules/obstacle/VehicleObstacleControl.ned)
- [subprojects/veins_catch/Makefile](subprojects/veins_catch/Makefile)
- [subprojects/veins_catch/bin/.keep](subprojects/veins_catch/bin/.keep)
- [subprojects/veins_catch/run](subprojects/veins_catch/run)
- [subprojects/veins_catch/src/makefrag](subprojects/veins_catch/src/makefrag)
- [subprojects/veins_inet/Makefile](subprojects/veins_inet/Makefile)
- [subprojects/veins_inet3/Makefile](subprojects/veins_inet3/Makefile)
- [subprojects/veins_inet3/examples/veins_inet/run](subprojects/veins_inet3/examples/veins_inet/run)
- [subprojects/veins_testsims/Makefile](subprojects/veins_testsims/Makefile)
- [subprojects/veins_testsims/sim/veins_testsims/traci/omnetpp.ini](subprojects/veins_testsims/sim/veins_testsims/traci/omnetpp.ini)
- [subprojects/veins_testsims/sim/veins_testsims/traci/run](subprojects/veins_testsims/sim/veins_testsims/traci/run)
- [subprojects/veins_testsims/src/veins_testsims/traci/TraCITestApp.cc](subprojects/veins_testsims/src/veins_testsims/traci/TraCITestApp.cc)
- [subprojects/veins_testsims/src/veins_testsims/traci/TraCITestApp.h](subprojects/veins_testsims/src/veins_testsims/traci/TraCITestApp.h)
- [sumo-launchd.py](sumo-launchd.py)

</details>



This document provides a comprehensive overview of the Veins vehicular network simulation framework, explaining its architecture, core components, and integration with external systems. Veins enables realistic simulation of vehicular communication networks by coupling traffic simulation (SUMO) with network simulation (OMNeT++).

For information about building and configuration, see [Building and Configuration](#2.1). For details about running simulations, see [Running Simulations](#2.2). For specific implementation details of core systems, see [Core Systems](#3).

## Purpose and Architecture

Veins is a vehicular network simulation framework that provides a bidirectional coupling between traffic simulation and network simulation. The framework enables researchers to study vehicle-to-vehicle (V2V) and vehicle-to-infrastructure (V2I) communication in realistic traffic scenarios.

The framework consists of several major subsystems working together:

### System Architecture Overview

```mermaid
graph TB
    subgraph "External Systems"
        SUMO["SUMO Traffic Simulator"]
        OMNET["OMNeT++ Simulation Framework"] 
        INET["INET Network Stack"]
    end
    
    subgraph "Veins Core Framework"
        subgraph "TraCI Co-simulation"
            TSM["TraCIScenarioManager"]
            TCI["TraCICommandInterface"]
            CONN["TraCIConnection"]
        end
        
        subgraph "Communication Stack"
            MAC["Mac1609_4"]
            PHY["PhyLayer80211p"]
            SIG["Signal Processing"]
        end
        
        subgraph "Mobility Management"
            MOB["TraCIMobility"]
            BASE["BaseMobility"]
            CA["ChannelAccess"]
        end
        
        subgraph "Environment Modeling"
            OBS["ObstacleControl"]
            VOC["VehicleObstacleControl"]
        end
        
        subgraph "Utilities"
            TIM["TimerManager"]
            ANN["AnnotationManager"]
        end
    end
    
    SUMO <-->|"TraCI Protocol"| CONN
    OMNET -->|"Simulation Engine"| TSM
    INET -->|"Network Stack"| MAC
    
    TSM -->|"Manages"| MOB
    TCI -->|"Commands"| SUMO
    MOB -->|"Position Updates"| CA
    CA -->|"Channel Management"| MAC
    MAC <-->|"Frames"| PHY
    PHY -->|"Signal Processing"| SIG
    SIG -->|"Propagation Effects"| OBS
    
    VOC -->|"Vehicle Obstacles"| SIG
    TIM -->|"Event Management"| TSM
    ANN -->|"Visualization"| TSM
```

Sources: [src/veins/modules/mobility/traci/TraCIScenarioManager.h:67-211](), [src/veins/modules/mobility/traci/TraCICommandInterface.h:38-641](), [src/veins/modules/obstacle/VehicleObstacleControl.h:47-98]()

## Core Components

### TraCI Co-simulation Layer

The Traffic Control Interface (TraCI) layer provides the bidirectional coupling between SUMO and OMNeT++. The key components are:

- **`TraCIScenarioManager`**: Central orchestrator that manages the simulation lifecycle, vehicle creation/deletion, and synchronization between SUMO and OMNeT++
- **`TraCICommandInterface`**: High-level API providing convenient methods for interacting with SUMO via TraCI commands
- **`TraCIConnection`**: Low-level socket communication layer that handles the TraCI protocol messages

### Component Interaction Flow

```mermaid
graph TB
    subgraph "OMNeT++ Side"
        APP["Vehicle Applications"]
        MOB["TraCIMobility"]
        TSM["TraCIScenarioManager"]
        TCI["TraCICommandInterface"]
        CONN["TraCIConnection"]
    end
    
    subgraph "SUMO Side"  
        SUMO_CORE["SUMO Core Engine"]
        VEHICLES["Vehicle Instances"]
        ROADS["Road Network"]
    end
    
    subgraph "Communication Flow"
        SOCKET["TCP Socket"]
    end
    
    APP -->|"Speed/Route Commands"| TCI
    MOB -->|"Position Requests"| TSM
    TSM -->|"Simulation Step"| TCI
    TCI -->|"TraCI Commands"| CONN
    CONN <-->|"TraCI Protocol"| SOCKET
    SOCKET <-->|"Binary Messages"| SUMO_CORE
    SUMO_CORE -->|"Vehicle State"| VEHICLES
    VEHICLES -->|"Position/Speed Data"| SUMO_CORE
    SUMO_CORE -->|"Subscription Results"| SOCKET
    SOCKET -->|"Position Updates"| CONN
    CONN -->|"Parse Results"| TSM
    TSM -->|"Update Positions"| MOB
```

Sources: [src/veins/modules/mobility/traci/TraCIScenarioManager.cc:304-476](), [src/veins/modules/mobility/traci/TraCICommandInterface.cc:51-96]()

### Wireless Communication Stack

Veins implements the IEEE 802.11p wireless communication standard through several layers:

- **`Mac1609_4`**: IEEE 802.11p MAC layer with EDCA (Enhanced Distributed Channel Access) support
- **`PhyLayer80211p`**: Physical layer implementation for 802.11p with signal processing capabilities  
- **Signal Processing Pipeline**: Includes analogue models for path loss, fading, interference, and obstacle effects

### Mobility Management

Vehicle movement is handled through the mobility subsystem:

- **`TraCIMobility`**: Specialized mobility module that receives position updates from SUMO via TraCI
- **`BaseMobility`**: Base class providing fundamental mobility functionality
- **`ChannelAccess`**: Manages wireless channel access and neighbor discovery

### Environment and Obstacle Modeling

The framework includes sophisticated environment modeling:

- **`ObstacleControl`**: Manages static obstacles that affect radio propagation
- **`VehicleObstacleControl`**: Models vehicles themselves as dynamic obstacles affecting signal propagation

## Integration Points

### SUMO Integration

Veins integrates with SUMO through the TraCI protocol, enabling:
- Real-time traffic simulation data exchange
- Vehicle lifecycle management (spawn/despawn)
- Traffic light control and state monitoring
- Route modification and traffic flow control

### OMNeT++ Integration

Built on top of the OMNeT++ discrete event simulation framework:
- Module-based architecture following OMNeT++ conventions
- Signal-based communication between components
- Configuration through NED files and omnetpp.ini parameters

### INET Framework Support

Optional integration with the INET framework for advanced networking:
- Standard TCP/IP protocol stack support
- Integration with higher-layer network protocols
- Enhanced application layer capabilities

Sources: [examples/veins/omnetpp.ini:1-130](), [src/veins/modules/mobility/traci/TraCIScenarioManager.ned:37-85](), [subprojects/veins_testsims/sim/veins_testsims/traci/omnetpp.ini:43-59]()

## Key Features

- **Realistic Traffic Simulation**: Leverages SUMO's mature traffic modeling capabilities
- **IEEE 802.11p Support**: Complete implementation of vehicular communication standards
- **Scalable Architecture**: Supports large-scale simulations with hundreds of vehicles
- **Extensible Design**: Modular architecture allows easy extension and customization
- **Obstacle Modeling**: Advanced radio propagation modeling including vehicle obstacles
- **Multi-platform Support**: Runs on Linux, macOS, and Windows

Sources: [src/veins/modules/obstacle/VehicleObstacleControl.cc:96-274](), [configure:55-81](), [Makefile:24-106]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/veins/RSUExampleScenario.ned](examples/veins/RSUExampleScenario.ned)
- [examples/veins/omnetpp.ini](examples/veins/omnetpp.ini)
- [src/veins/base/modules/BaseMobility.ned](src/veins/base/modules/BaseMobility.ned)
- [src/veins/base/phyLayer/AnalogueModel.h](src/veins/base/phyLayer/AnalogueModel.h)
- [src/veins/base/phyLayer/BasePhyLayer.cc](src/veins/base/phyLayer/BasePhyLayer.cc)
- [src/veins/base/phyLayer/BasePhyLayer.h](src/veins/base/phyLayer/BasePhyLayer.h)
- [src/veins/base/phyLayer/BasePhyLayer.ned](src/veins/base/phyLayer/BasePhyLayer.ned)
- [src/veins/base/phyLayer/DeciderToPhyInterface.h](src/veins/base/phyLayer/DeciderToPhyInterface.h)
- [src/veins/base/phyLayer/IWirelessPhy.ned](src/veins/base/phyLayer/IWirelessPhy.ned)
- [src/veins/base/phyLayer/MacToPhyInterface.h](src/veins/base/phyLayer/MacToPhyInterface.h)
- [src/veins/base/toolbox/Signal.cc](src/veins/base/toolbox/Signal.cc)
- [src/veins/base/toolbox/Signal.h](src/veins/base/toolbox/Signal.h)
- [src/veins/base/toolbox/SignalUtils.cc](src/veins/base/toolbox/SignalUtils.cc)
- [src/veins/base/toolbox/SignalUtils.h](src/veins/base/toolbox/SignalUtils.h)
- [src/veins/base/toolbox/Spectrum.cc](src/veins/base/toolbox/Spectrum.cc)
- [src/veins/base/toolbox/Spectrum.h](src/veins/base/toolbox/Spectrum.h)
- [src/veins/modules/analogueModel/BreakpointPathlossModel.cc](src/veins/modules/analogueModel/BreakpointPathlossModel.cc)
- [src/veins/modules/analogueModel/BreakpointPathlossModel.h](src/veins/modules/analogueModel/BreakpointPathlossModel.h)
- [src/veins/modules/analogueModel/NakagamiFading.cc](src/veins/modules/analogueModel/NakagamiFading.cc)
- [src/veins/modules/analogueModel/NakagamiFading.h](src/veins/modules/analogueModel/NakagamiFading.h)
- [src/veins/modules/analogueModel/PERModel.cc](src/veins/modules/analogueModel/PERModel.cc)
- [src/veins/modules/analogueModel/PERModel.h](src/veins/modules/analogueModel/PERModel.h)
- [src/veins/modules/analogueModel/SimpleObstacleShadowing.cc](src/veins/modules/analogueModel/SimpleObstacleShadowing.cc)
- [src/veins/modules/analogueModel/SimpleObstacleShadowing.h](src/veins/modules/analogueModel/SimpleObstacleShadowing.h)
- [src/veins/modules/analogueModel/SimplePathlossModel.cc](src/veins/modules/analogueModel/SimplePathlossModel.cc)
- [src/veins/modules/analogueModel/SimplePathlossModel.h](src/veins/modules/analogueModel/SimplePathlossModel.h)
- [src/veins/modules/analogueModel/TwoRayInterferenceModel.cc](src/veins/modules/analogueModel/TwoRayInterferenceModel.cc)
- [src/veins/modules/analogueModel/TwoRayInterferenceModel.h](src/veins/modules/analogueModel/TwoRayInterferenceModel.h)
- [src/veins/modules/analogueModel/VehicleObstacleShadowing.cc](src/veins/modules/analogueModel/VehicleObstacleShadowing.cc)
- [src/veins/modules/analogueModel/VehicleObstacleShadowing.h](src/veins/modules/analogueModel/VehicleObstacleShadowing.h)
- [src/veins/modules/application/traci/TraCIDemoTrafficLightApp.cc](src/veins/modules/application/traci/TraCIDemoTrafficLightApp.cc)
- [src/veins/modules/application/traci/TraCIDemoTrafficLightApp.h](src/veins/modules/application/traci/TraCIDemoTrafficLightApp.h)
- [src/veins/modules/application/traci/TraCIDemoTrafficLightApp.ned](src/veins/modules/application/traci/TraCIDemoTrafficLightApp.ned)
- [src/veins/modules/mac/ieee80211p/Mac1609_4.cc](src/veins/modules/mac/ieee80211p/Mac1609_4.cc)
- [src/veins/modules/mac/ieee80211p/Mac1609_4.h](src/veins/modules/mac/ieee80211p/Mac1609_4.h)
- [src/veins/modules/mac/ieee80211p/Mac1609_4.ned](src/veins/modules/mac/ieee80211p/Mac1609_4.ned)
- [src/veins/modules/mac/ieee80211p/Mac80211pToPhy11pInterface.h](src/veins/modules/mac/ieee80211p/Mac80211pToPhy11pInterface.h)
- [src/veins/modules/messages/AckTimeOutMessage.msg](src/veins/modules/messages/AckTimeOutMessage.msg)
- [src/veins/modules/mobility/traci/TraCICommandInterface.cc](src/veins/modules/mobility/traci/TraCICommandInterface.cc)
- [src/veins/modules/mobility/traci/TraCICommandInterface.h](src/veins/modules/mobility/traci/TraCICommandInterface.h)
- [src/veins/modules/mobility/traci/TraCIConstants.h](src/veins/modules/mobility/traci/TraCIConstants.h)
- [src/veins/modules/mobility/traci/TraCIScenarioManager.cc](src/veins/modules/mobility/traci/TraCIScenarioManager.cc)
- [src/veins/modules/mobility/traci/TraCIScenarioManager.h](src/veins/modules/mobility/traci/TraCIScenarioManager.h)
- [src/veins/modules/mobility/traci/TraCIScenarioManager.ned](src/veins/modules/mobility/traci/TraCIScenarioManager.ned)
- [src/veins/modules/obstacle/VehicleObstacleControl.cc](src/veins/modules/obstacle/VehicleObstacleControl.cc)
- [src/veins/modules/obstacle/VehicleObstacleControl.h](src/veins/modules/obstacle/VehicleObstacleControl.h)
- [src/veins/modules/obstacle/VehicleObstacleControl.ned](src/veins/modules/obstacle/VehicleObstacleControl.ned)
- [src/veins/modules/phy/Decider80211p.cc](src/veins/modules/phy/Decider80211p.cc)
- [src/veins/modules/phy/Decider80211p.h](src/veins/modules/phy/Decider80211p.h)
- [src/veins/modules/phy/PhyLayer80211p.cc](src/veins/modules/phy/PhyLayer80211p.cc)
- [src/veins/modules/phy/PhyLayer80211p.h](src/veins/modules/phy/PhyLayer80211p.h)
- [src/veins/modules/phy/PhyLayer80211p.ned](src/veins/modules/phy/PhyLayer80211p.ned)
- [subprojects/veins_catch/src/SignalRepresentation.cc](subprojects/veins_catch/src/SignalRepresentation.cc)
- [subprojects/veins_testsims/sim/veins_testsims/traci/omnetpp.ini](subprojects/veins_testsims/sim/veins_testsims/traci/omnetpp.ini)
- [subprojects/veins_testsims/src/veins_testsims/traci/TraCITestApp.cc](subprojects/veins_testsims/src/veins_testsims/traci/TraCITestApp.cc)
- [subprojects/veins_testsims/src/veins_testsims/traci/TraCITestApp.h](subprojects/veins_testsims/src/veins_testsims/traci/TraCITestApp.h)

</details>



This document provides a high-level overview of the Veins framework architecture, focusing on how the major subsystems interact to enable vehicular network simulation. Veins integrates traffic simulation (SUMO) with network simulation (OMNeT++) through a co-simulation architecture based on the TraCI protocol.

For detailed information about building and configuring Veins, see [Building and Configuration](#2.1). For specific wireless communication protocols, see [Wireless Communication Stack](#3.2).

## System Architecture

Veins implements a layered architecture that bridges traffic simulation and wireless network simulation through several key subsystems:

### TraCI Co-simulation Layer
```mermaid
graph TB
    subgraph "SUMO Traffic Simulation"
        SUMO["SUMO Engine"]
        VEHICLES["Vehicle Instances"]
        TLS["Traffic Lights"]
        ROADS["Road Network"]
    end
    
    subgraph "TraCI Interface"
        LAUNCHER["TraCILauncher/<br/>veins_launchd"]
        CONNECTION["TraCIConnection<br/>Socket Management"]
        COMMAND["TraCICommandInterface<br/>High-level API"]
    end
    
    subgraph "OMNeT++ Simulation"
        MANAGER["TraCIScenarioManager<br/>Central Orchestrator"]
        MOBILITY["TraCIMobility<br/>Position Updates"]
        NODES["Vehicle Modules"]
    end
    
    LAUNCHER -->|"Spawns"| SUMO
    CONNECTION <-->|"TraCI Protocol"| SUMO
    COMMAND -->|"Uses"| CONNECTION
    MANAGER -->|"Uses"| COMMAND
    
    VEHICLES -->|"Position/Speed"| MANAGER
    TLS -->|"Phase/State"| MANAGER
    MANAGER -->|"Creates/Updates"| NODES
    MANAGER -->|"Position Data"| MOBILITY
    
    NODES -->|"Commands"| COMMAND
    COMMAND -->|"Vehicle Control"| VEHICLES
```

**TraCI Co-simulation Architecture**

The TraCI layer enables bidirectional communication between SUMO and OMNeT++. The `TraCIScenarioManager` serves as the central orchestrator, managing vehicle lifecycles and synchronizing simulation timesteps. Vehicle positions and states flow from SUMO to OMNeT++, while application-level commands flow back to control SUMO vehicles.

Sources: [src/veins/modules/mobility/traci/TraCIScenarioManager.cc:1-1200](), [src/veins/modules/mobility/traci/TraCICommandInterface.cc:1-200](), [src/veins/modules/mobility/traci/TraCIConnection.h:1-100]()

### Wireless Communication Stack
```mermaid
graph TB
    subgraph "Application Layer"
        APP["BaseWaveApplLayer/<br/>Application Messages"]
    end
    
    subgraph "MAC Layer - Mac1609_4"
        EDCA_CCH["EDCA CCH<br/>Control Channel"]
        EDCA_SCH["EDCA SCH<br/>Service Channel"]
        
        subgraph "Access Categories"
            AC_VO["AC_VO Voice"]
            AC_VI["AC_VI Video"]
            AC_BE["AC_BE Best Effort"]
            AC_BK["AC_BK Background"]
        end
        
        CHAN_SWITCH["Channel Switching<br/>CCH ↔ SCH"]
    end
    
    subgraph "PHY Layer - PhyLayer80211p"
        BASE_PHY["BasePhyLayer"]
        DECIDER["Decider80211p<br/>Signal Processing"]
        RADIO["Radio State Machine"]
    end
    
    subgraph "Signal Processing"
        SIGNAL["Signal Objects<br/>Spectrum + Power"]
        ANALOGUE["AnalogueModels<br/>Path Loss, Fading"]
        SPECTRUM["Spectrum<br/>Frequency Domain"]
    end
    
    APP -->|"Messages"| EDCA_CCH
    APP -->|"Messages"| EDCA_SCH
    
    EDCA_CCH --> AC_VO
    EDCA_CCH --> AC_VI
    EDCA_CCH --> AC_BE
    EDCA_CCH --> AC_BK
    
    EDCA_CCH <-->|"Time-based"| CHAN_SWITCH
    EDCA_SCH <-->|"Time-based"| CHAN_SWITCH
    
    EDCA_CCH -->|"Frames"| BASE_PHY
    EDCA_SCH -->|"Frames"| BASE_PHY
    
    BASE_PHY <-->|"Signal Processing"| DECIDER
    BASE_PHY -->|"State Changes"| RADIO
    
    BASE_PHY -->|"Creates"| SIGNAL
    SIGNAL -->|"Filtered by"| ANALOGUE
    SIGNAL -->|"Defined on"| SPECTRUM
    DECIDER -->|"Processes"| SIGNAL
```

**IEEE 802.11p Communication Stack**

The wireless stack implements IEEE 802.11p with Enhanced Distributed Channel Access (EDCA) for Quality of Service. The `Mac1609_4` layer manages channel switching between Control Channel (CCH) and Service Channels (SCH), while maintaining separate EDCA queues for different access categories. The physical layer processes signals through configurable analogue models.

Sources: [src/veins/modules/mac/ieee80211p/Mac1609_4.cc:44-161](), [src/veins/modules/phy/PhyLayer80211p.cc:49-67](), [src/veins/base/phyLayer/BasePhyLayer.cc:65-112]()

### Signal Processing and Propagation
```mermaid
graph TB
    subgraph "Signal Representation"
        SIGNAL_OBJ["Signal<br/>Power vs Frequency"]
        SPECTRUM_OBJ["Spectrum<br/>Frequency Definitions"]
        VALUES["values[freq_index]<br/>Power in mW"]
    end
    
    subgraph "AnalogueModel Pipeline"
        PATH_LOSS["SimplePathlossModel<br/>BreakpointPathlossModel"]
        FADING["NakagamiFading<br/>TwoRayInterferenceModel"]
        OBSTACLES["SimpleObstacleShadowing<br/>VehicleObstacleShadowing"]
        ANTENNA["Antenna Models<br/>SampledAntenna1D"]
    end
    
    subgraph "Channel Management"
        CHANNEL_ACCESS["ChannelAccess<br/>Spatial Grid"]
        CONNECTION_MGR["BaseConnectionManager<br/>Neighbor Discovery"]
        OBSTACLE_CTRL["ObstacleControl<br/>VehicleObstacleControl"]
    end
    
    subgraph "Decision Making"
        DECIDER_80211P["Decider80211p<br/>SINR Calculation"]
        CCA["Clear Channel Assessment"]
        BER["Bit Error Rate Models"]
    end
    
    SIGNAL_OBJ -->|"Defined on"| SPECTRUM_OBJ
    SIGNAL_OBJ -->|"Contains"| VALUES
    
    SIGNAL_OBJ -->|"Filtered by"| PATH_LOSS
    PATH_LOSS -->|"Filtered by"| FADING
    FADING -->|"Filtered by"| OBSTACLES
    OBSTACLES -->|"Filtered by"| ANTENNA
    
    CHANNEL_ACCESS -->|"Manages"| CONNECTION_MGR
    CONNECTION_MGR -->|"Uses"| OBSTACLE_CTRL
    OBSTACLE_CTRL -->|"Affects"| OBSTACLES
    
    ANTENNA -->|"Processed by"| DECIDER_80211P
    DECIDER_80211P -->|"Performs"| CCA
    DECIDER_80211P -->|"Calculates"| BER
```

**Signal Processing Architecture**

Signal processing in Veins uses a pipeline of `AnalogueModel` objects to simulate radio propagation effects. The `Signal` class represents power across frequency domains defined by `Spectrum` objects. Multiple analogue models can be chained to apply path loss, fading, and obstacle shadowing effects before the `Decider80211p` makes reception decisions.

Sources: [src/veins/base/toolbox/Signal.cc:31-62](), [src/veins/modules/phy/PhyLayer80211p.cc:69-95](), [src/veins/modules/phy/Decider80211p.cc:42-80]()

## Core Component Interactions

### TraCIScenarioManager Orchestration
The `TraCIScenarioManager` serves as the central coordinator between SUMO and OMNeT++:

| Component | Responsibility | Key Methods |
|-----------|---------------|-------------|
| `TraCIScenarioManager` | Simulation orchestration | `executeOneTimestep()`, `addModule()`, `deleteManagedModule()` |
| `TraCICommandInterface` | SUMO command API | `vehicle()`, `getVehicleIds()`, `addVehicle()` |
| `TraCIConnection` | Socket communication | `query()`, `omnet2traci()`, `traci2omnet()` |
| `TraCIMobility` | Vehicle positioning | `preInitialize()`, `nextPosition()`, `changePosition()` |

Sources: [src/veins/modules/mobility/traci/TraCIScenarioManager.cc:637-660](), [src/veins/modules/mobility/traci/TraCICommandInterface.h:149-313]()

### MAC Layer EDCA Implementation
The `Mac1609_4` implements IEEE 802.11p with dual-channel operation:

```mermaid
graph LR
    subgraph "Channel Types"
        CCH["ChannelType::control<br/>Control Channel"]
        SCH["ChannelType::service<br/>Service Channel"]
    end
    
    subgraph "EDCA Queues per Channel"
        EDCA_CCH["myEDCA[control]"]
        EDCA_SCH["myEDCA[service]"]
    end
    
    subgraph "Access Categories per EDCA"
        AC_VO_CCH["AC_VO Queue"]
        AC_VI_CCH["AC_VI Queue"] 
        AC_BE_CCH["AC_BE Queue"]
        AC_BK_CCH["AC_BK Queue"]
    end
    
    CCH -->|"Maps to"| EDCA_CCH
    SCH -->|"Maps to"| EDCA_SCH
    EDCA_CCH -->|"Contains"| AC_VO_CCH
    EDCA_CCH -->|"Contains"| AC_VI_CCH
    EDCA_CCH -->|"Contains"| AC_BE_CCH
    EDCA_CCH -->|"Contains"| AC_BK_CCH
```

**MAC Layer Channel and Queue Structure**

Each channel type maintains separate EDCA instances with four access category queues. The MAC switches between channels every 50ms (`SWITCHING_INTERVAL_11P`) while maintaining independent contention processes.

Sources: [src/veins/modules/mac/ieee80211p/Mac1609_4.cc:75-89](), [src/veins/modules/mac/ieee80211p/Mac1609_4.h:90-143]()

### Signal Processing Pipeline
The physical layer processes signals through a configurable pipeline:

```mermaid
sequenceDiagram
    participant Sender as "Sender PHY"
    participant Signal as "Signal Object"
    participant Pipeline as "AnalogueModel Pipeline"
    participant Receiver as "Receiver PHY"
    participant Decider as "Decider80211p"
    
    Sender->>Signal: "Create with Spectrum"
    Sender->>Signal: "Set power levels"
    Sender->>Pipeline: "Apply models"
    
    loop AnalogueModels
        Pipeline->>Signal: "filterSignal()"
        Note over Signal: "Modify power values"
    end
    
    Pipeline->>Receiver: "Filtered signal"
    Receiver->>Decider: "processNewSignal()"
    Decider->>Signal: "Calculate SINR"
    Decider->>Receiver: "DeciderResult80211"
```

**Signal Processing Sequence**

The `Signal` object flows through multiple `AnalogueModel` instances that modify power values based on propagation effects. The `Decider80211p` performs final SINR calculations and bit error rate analysis to determine frame reception success.

Sources: [src/veins/base/toolbox/Signal.cc:227-235](), [src/veins/modules/phy/Decider80211p.cc:42-100]()

## Module Lifecycle Management

### Vehicle Module Creation and Destruction
The scenario manager handles dynamic vehicle creation as they enter the simulation:

| Phase | Component | Action |
|-------|-----------|--------|
| Detection | `TraCIScenarioManager` | Receives departed vehicle IDs from SUMO |
| Creation | `TraCIScenarioManager::addModule()` | Creates OMNeT++ module instance |
| Initialization | `preInitializeModule()` | Sets initial position and road ID |
| Registration | `ChannelAccess` | Registers with connection manager |
| Removal | `deleteManagedModule()` | Cleanup when vehicle leaves |

Sources: [src/veins/modules/mobility/traci/TraCIScenarioManager.cc:533-594](), [src/veins/modules/mobility/traci/TraCIScenarioManager.cc:608-635]()

This architecture enables realistic vehicular network simulation by tightly coupling traffic dynamics with wireless communication, providing a comprehensive platform for V2X application development and testing.

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/veins/RSUExampleScenario.ned](examples/veins/RSUExampleScenario.ned)
- [examples/veins/omnetpp.ini](examples/veins/omnetpp.ini)
- [src/veins/base/connectionManager/BaseConnectionManager.cc](src/veins/base/connectionManager/BaseConnectionManager.cc)
- [src/veins/base/connectionManager/ChannelAccess.cc](src/veins/base/connectionManager/ChannelAccess.cc)
- [src/veins/base/connectionManager/ChannelAccess.h](src/veins/base/connectionManager/ChannelAccess.h)
- [src/veins/base/modules/BaseLayer.cc](src/veins/base/modules/BaseLayer.cc)
- [src/veins/base/modules/BaseMobility.cc](src/veins/base/modules/BaseMobility.cc)
- [src/veins/base/modules/BaseMobility.h](src/veins/base/modules/BaseMobility.h)
- [src/veins/base/modules/BaseModule.cc](src/veins/base/modules/BaseModule.cc)
- [src/veins/base/modules/BaseModule.h](src/veins/base/modules/BaseModule.h)
- [src/veins/modules/application/traci/TraCIDemoTrafficLightApp.cc](src/veins/modules/application/traci/TraCIDemoTrafficLightApp.cc)
- [src/veins/modules/application/traci/TraCIDemoTrafficLightApp.h](src/veins/modules/application/traci/TraCIDemoTrafficLightApp.h)
- [src/veins/modules/application/traci/TraCIDemoTrafficLightApp.ned](src/veins/modules/application/traci/TraCIDemoTrafficLightApp.ned)
- [src/veins/modules/mobility/traci/TraCICommandInterface.cc](src/veins/modules/mobility/traci/TraCICommandInterface.cc)
- [src/veins/modules/mobility/traci/TraCICommandInterface.h](src/veins/modules/mobility/traci/TraCICommandInterface.h)
- [src/veins/modules/mobility/traci/TraCIConstants.h](src/veins/modules/mobility/traci/TraCIConstants.h)
- [src/veins/modules/mobility/traci/TraCIMobility.cc](src/veins/modules/mobility/traci/TraCIMobility.cc)
- [src/veins/modules/mobility/traci/TraCIMobility.h](src/veins/modules/mobility/traci/TraCIMobility.h)
- [src/veins/modules/mobility/traci/TraCIMobility.ned](src/veins/modules/mobility/traci/TraCIMobility.ned)
- [src/veins/modules/mobility/traci/TraCIScenarioManager.cc](src/veins/modules/mobility/traci/TraCIScenarioManager.cc)
- [src/veins/modules/mobility/traci/TraCIScenarioManager.h](src/veins/modules/mobility/traci/TraCIScenarioManager.h)
- [src/veins/modules/mobility/traci/TraCIScenarioManager.ned](src/veins/modules/mobility/traci/TraCIScenarioManager.ned)
- [src/veins/modules/obstacle/VehicleObstacleControl.cc](src/veins/modules/obstacle/VehicleObstacleControl.cc)
- [src/veins/modules/obstacle/VehicleObstacleControl.h](src/veins/modules/obstacle/VehicleObstacleControl.h)
- [src/veins/modules/obstacle/VehicleObstacleControl.ned](src/veins/modules/obstacle/VehicleObstacleControl.ned)
- [subprojects/veins_testsims/sim/veins_testsims/traci/omnetpp.ini](subprojects/veins_testsims/sim/veins_testsims/traci/omnetpp.ini)
- [subprojects/veins_testsims/src/veins_testsims/traci/TraCITestApp.cc](subprojects/veins_testsims/src/veins_testsims/traci/TraCITestApp.cc)
- [subprojects/veins_testsims/src/veins_testsims/traci/TraCITestApp.h](subprojects/veins_testsims/src/veins_testsims/traci/TraCITestApp.h)

</details>



This document introduces the essential terminology and concepts needed to understand and work with the Veins vehicular network simulation framework. It covers the fundamental architecture patterns, communication protocols, and modeling approaches that form the foundation of Veins simulations.

For detailed implementation guides, see [Getting Started](#2). For specific component documentation, see [Core Systems](#3).

## Co-simulation Architecture

Veins implements a **co-simulation** approach where two separate simulation engines run in parallel and exchange data in real-time. This allows combining the strengths of specialized tools for different aspects of vehicular simulation.

### Co-simulation Components

```mermaid
graph TB
    subgraph "SUMO Process"
        SUMO_ENGINE["SUMO Traffic Simulation Engine"]
        VEHICLES["Vehicle Instances<br/>VehicleType Definitions<br/>Route Management"]
        NETWORK["Road Network<br/>Traffic Lights<br/>Traffic Rules"]
    end
    
    subgraph "OMNeT++ Process" 
        OMNET_ENGINE["OMNeT++ Discrete Event Engine"]
        NODE_MODULES["Vehicle Modules<br/>TraCIMobility<br/>Applications"]
        WIRELESS["Wireless PHY/MAC<br/>Channel Models<br/>Propagation"]
    end
    
    subgraph "TraCI Interface Layer"
        TRACI_CONN["TraCIConnection<br/>Socket Communication"]
        TRACI_CMD["TraCICommandInterface<br/>High-level API"]
        SCENARIO_MGR["TraCIScenarioManager<br/>Orchestration"]
    end
    
    SUMO_ENGINE <-->|"TraCI Protocol<br/>TCP Socket"| TRACI_CONN
    TRACI_CONN --> TRACI_CMD
    TRACI_CMD --> SCENARIO_MGR
    SCENARIO_MGR --> NODE_MODULES
    NODE_MODULES --> WIRELESS
    
    VEHICLES -.->|"Position/Speed/State"| SCENARIO_MGR
    SCENARIO_MGR -.->|"Control Commands"| VEHICLES
```

**Sources:** [src/veins/modules/mobility/traci/TraCIScenarioManager.h:50-67](), [src/veins/modules/mobility/traci/TraCIConnection.h](), [src/veins/modules/mobility/traci/TraCICommandInterface.h:38-40]()

The co-simulation synchronizes at discrete time steps, with each simulation advancing together through time. SUMO handles realistic vehicle mobility and traffic behavior, while OMNeT++ simulates the wireless communication networks.

## TraCI (Traffic Control Interface)

**TraCI** is the standardized protocol that enables external applications to control and monitor SUMO simulations. Veins uses TraCI to bidirectionally exchange information between SUMO and OMNeT++.

### TraCI Communication Flow

```mermaid
graph LR
    subgraph "OMNeT++ Side"
        APP["Application Layer"]
        MOBILITY["TraCIMobility"]
        CMD_IF["TraCICommandInterface"]
        CONNECTION["TraCIConnection"]
    end
    
    subgraph "Protocol Layer"
        TRACI_BUFFER["TraCIBuffer<br/>Message Serialization"]
        TCP_SOCKET["TCP Socket<br/>Port 9999"]
    end
    
    subgraph "SUMO Side"
        SUMO_SERVER["SUMO TraCI Server"]
        VEHICLE_CTRL["Vehicle Control"]
        SIM_CTRL["Simulation Control"]
    end
    
    APP --> MOBILITY
    MOBILITY --> CMD_IF
    CMD_IF --> CONNECTION
    CONNECTION --> TRACI_BUFFER
    TRACI_BUFFER --> TCP_SOCKET
    TCP_SOCKET --> SUMO_SERVER
    SUMO_SERVER --> VEHICLE_CTRL
    SUMO_SERVER --> SIM_CTRL
```

**Sources:** [src/veins/modules/mobility/traci/TraCICommandInterface.cc:51-56](), [src/veins/modules/mobility/traci/TraCIConnection.h](), [src/veins/modules/mobility/traci/TraCIBuffer.h]()

### TraCI Command Types

| Command Category | Purpose | Key Constants | Example Usage |
|-----------------|---------|---------------|---------------|
| Simulation Control | Advance simulation time | `CMD_SIMSTEP2` | Step synchronization |
| Vehicle Queries | Get vehicle state | `CMD_GET_VEHICLE_VARIABLE` | Position, speed, route |
| Vehicle Commands | Control vehicle behavior | `CMD_SET_VEHICLE_VARIABLE` | Change speed, route |
| Subscription | Automatic updates | `CMD_SUBSCRIBE_VEHICLE_VARIABLE` | Continuous monitoring |
| Traffic Light Control | Manage traffic signals | `CMD_GET_TL_VARIABLE` | Phase, timing, state |

**Sources:** [src/veins/modules/mobility/traci/TraCIConstants.h:69-138](), [src/veins/modules/mobility/traci/TraCICommandInterface.cc:662-687]()

## Vehicle Lifecycle and Mobility

### Vehicle State Management

```mermaid
stateDiagram-v2
    [*] --> SUMO_CREATED : Vehicle spawns in SUMO
    SUMO_CREATED --> OMNET_SUBSCRIBED : TraCIScenarioManager detects
    OMNET_SUBSCRIBED --> MODULE_CREATED : Create OMNeT++ module
    MODULE_CREATED --> MOBILITY_ACTIVE : TraCIMobility initialized
    MOBILITY_ACTIVE --> POSITION_UPDATE : Position synchronization
    POSITION_UPDATE --> MOBILITY_ACTIVE : Continuous updates
    MOBILITY_ACTIVE --> PARKING : Vehicle parks
    PARKING --> MOBILITY_ACTIVE : Vehicle resumes
    MOBILITY_ACTIVE --> COLLISION : Accident occurs
    COLLISION --> MOBILITY_ACTIVE : Collision resolved
    MOBILITY_ACTIVE --> MODULE_DESTROYED : Vehicle leaves simulation
    MODULE_DESTROYED --> [*]
```

**Sources:** [src/veins/modules/mobility/traci/TraCIScenarioManager.cc:532-594](), [src/veins/modules/mobility/traci/TraCIMobility.cc:152-188]()

### Coordinate System Transformation

Veins handles coordinate system differences between SUMO (uses traffic engineering coordinates) and OMNeT++ (uses simulation playground coordinates):

```mermaid
graph LR
    subgraph "SUMO Coordinates"
        SUMO_POS["TraCICoord<br/>Traffic Engineering<br/>(road-centric)"]
    end
    
    subgraph "Transformation"
        TRACI_CONN["TraCIConnection<br/>omnet2traci()<br/>traci2omnet()"]
    end
    
    subgraph "OMNeT++ Coordinates"
        OMNET_POS["Coord<br/>Simulation Playground<br/>(network-centric)"]
    end
    
    SUMO_POS <--> TRACI_CONN
    TRACI_CONN <--> OMNET_POS
```

**Sources:** [src/veins/modules/mobility/traci/TraCIConnection.h](), [src/veins/modules/mobility/traci/TraCIMobility.cc:309-319]()

## IEEE 802.11p Wireless Communication

### Protocol Stack Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        APP_LAYER["BaseWaveApplLayer<br/>TraCIDemoRSU11p<br/>Custom Applications"]
    end
    
    subgraph "MAC Layer - IEEE 802.11p"
        MAC_CTRL["Mac1609_4<br/>CSMA/CA Protocol"]
        EDCA["EDCA Queuing<br/>AC_VO, AC_VI<br/>AC_BE, AC_BK"]
        CHANNEL_SWITCH["Channel Switching<br/>CCH ↔ SCH"]
    end
    
    subgraph "PHY Layer"
        PHY_LAYER["PhyLayer80211p<br/>5.9 GHz DSRC"]
        DECIDER["Decider80211p<br/>Signal Processing"]
    end
    
    subgraph "Signal Propagation"
        ANALOGUE_MODELS["AnalogueModels<br/>Path Loss, Fading<br/>Obstacle Attenuation"]
        CHANNEL["Radio Channel<br/>Interference Modeling"]
    end
    
    APP_LAYER --> MAC_CTRL
    MAC_CTRL --> EDCA
    MAC_CTRL --> CHANNEL_SWITCH
    MAC_CTRL --> PHY_LAYER
    PHY_LAYER --> DECIDER
    DECIDER --> ANALOGUE_MODELS
    ANALOGUE_MODELS --> CHANNEL
```

**Sources:** [src/veins/modules/mac/ieee80211p/Mac1609_4.h](), [src/veins/modules/phy/PhyLayer80211p.h](), [examples/veins/omnetpp.ini:82-95]()

### Channel Access and Connection Management

The `ChannelAccess` and `BaseConnectionManager` components handle how nodes discover each other and manage wireless connectivity:

| Component | Responsibility | Key Methods |
|-----------|---------------|-------------|
| `ChannelAccess` | Physical layer interface | `sendToChannel()`, antenna positioning |
| `BaseConnectionManager` | Neighbor discovery | `registerNic()`, spatial grid management |
| `NicEntry` | Node representation | Position tracking, gate connections |

**Sources:** [src/veins/base/connectionManager/ChannelAccess.cc:83-109](), [src/veins/base/connectionManager/BaseConnectionManager.h]()

## Signal Propagation and Obstacles

### Propagation Model Pipeline

```mermaid
graph TB
    TRANSMITTER["Transmitting Node<br/>Signal Creation"]
    
    subgraph "AnalogueModel Pipeline"
        PATH_LOSS["Path Loss Models<br/>Free Space, Two-Ray"]
        FADING["Fading Models<br/>Nakagami, Rayleigh"]
        OBSTACLES["Obstacle Models<br/>Building Shadowing<br/>Vehicle Blocking"]
    end
    
    INTERFERENCE["Interference Calculation<br/>SINR Computation"]
    BER["Bit Error Rate Models<br/>Error Probability"]
    RECEIVER["Receiving Node<br/>Frame Decision"]
    
    TRANSMITTER --> PATH_LOSS
    PATH_LOSS --> FADING
    FADING --> OBSTACLES
    OBSTACLES --> INTERFERENCE
    INTERFERENCE --> BER
    BER --> RECEIVER
```

**Sources:** [src/veins/modules/obstacle/VehicleObstacleControl.h:62-89](), [src/veins/base/phyLayer/AnalogueModel.h]()

### Vehicle Obstacle Modeling

Veins includes sophisticated modeling of vehicles as obstacles that block radio transmissions:

```mermaid
graph LR
    subgraph "Vehicle Obstacle System"
        VEHICLE_OBS_CTRL["VehicleObstacleControl<br/>Dynamic Obstacle Management"]
        MOBILE_HOST_OBS["MobileHostObstacle<br/>Moving Vehicle Representation"]
        ATTENUATION_CALC["Signal Attenuation<br/>Fresnel Zone Calculation"]
    end
    
    subgraph "Integration Points"
        TRACI_MOBILITY["TraCIMobility<br/>Position Updates"]
        CHANNEL_ACCESS["ChannelAccess<br/>Transmission Events"]
        SIGNAL_PROC["Signal Processing<br/>Propagation Pipeline"]
    end
    
    TRACI_MOBILITY --> VEHICLE_OBS_CTRL
    VEHICLE_OBS_CTRL --> MOBILE_HOST_OBS
    CHANNEL_ACCESS --> ATTENUATION_CALC
    ATTENUATION_CALC --> SIGNAL_PROC
```

**Sources:** [src/veins/modules/obstacle/VehicleObstacleControl.cc:71-94](), [src/veins/modules/obstacle/MobileHostObstacle.h]()

## Subscription-Based Data Flow

Veins uses a subscription mechanism to efficiently synchronize only the needed data between SUMO and OMNeT++:

### Subscription Types

| Subscription | Target | Variables | Update Frequency |
|-------------|--------|-----------|------------------|
| Vehicle Variables | Individual vehicles | Position, speed, signals | Every simulation step |
| Simulation Variables | Global state | Departed/arrived vehicles | Every simulation step |
| Traffic Light Variables | Traffic signals | Phase, program, timing | Every simulation step |
| Context Subscriptions | Spatial queries | Vehicles in range | On demand |

**Sources:** [src/veins/modules/mobility/traci/TraCIScenarioManager.cc:662-687](), [src/veins/modules/mobility/traci/TraCIScenarioManager.cc:700-714]()

### Data Synchronization Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Mobility as "TraCIMobility" 
    participant Manager as "TraCIScenarioManager"
    participant Connection as "TraCIConnection"
    participant SUMO as "SUMO Server"
    
    Note over Manager,SUMO: Simulation Step Synchronization
    Manager->>Connection: CMD_SIMSTEP2(targetTime)
    Connection->>SUMO: Advance to targetTime
    SUMO-->>Connection: Subscription results
    Connection-->>Manager: Process subscription data
    
    Note over Manager,Mobility: Vehicle Updates
    Manager->>Mobility: nextPosition(coord, roadId, speed)
    Mobility->>App: mobilityStateChanged signal
    
    Note over App,SUMO: Vehicle Control (optional)
    App->>Mobility: getVehicleCommandInterface()
    Mobility->>Connection: TraCI commands
    Connection->>SUMO: Vehicle control commands
```

**Sources:** [src/veins/modules/mobility/traci/TraCIScenarioManager.cc:637-660](), [src/veins/modules/mobility/traci/TraCIMobility.cc:176-188]()

This subscription-based approach minimizes communication overhead and ensures that each OMNeT++ module receives only the SUMO data it needs for realistic simulation behavior.

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cproject](.cproject)
- [.gitignore](.gitignore)
- [.oppbuildspec](.oppbuildspec)
- [.project](.project)
- [Makefile](Makefile)
- [bin/veins_launchd](bin/veins_launchd)
- [configure](configure)
- [doc/manual/manual.md](doc/manual/manual.md)
- [doc/manual/timermanager.md](doc/manual/timermanager.md)
- [doc/version.sh](doc/version.sh)
- [doxy.cfg](doxy.cfg)
- [format-code.sh](format-code.sh)
- [run](run)
- [src/scripts/veins_run.in.py](src/scripts/veins_run.in.py)
- [subprojects/veins_catch/Makefile](subprojects/veins_catch/Makefile)
- [subprojects/veins_catch/bin/.keep](subprojects/veins_catch/bin/.keep)
- [subprojects/veins_catch/run](subprojects/veins_catch/run)
- [subprojects/veins_catch/src/makefrag](subprojects/veins_catch/src/makefrag)
- [subprojects/veins_inet/Makefile](subprojects/veins_inet/Makefile)
- [subprojects/veins_inet3/Makefile](subprojects/veins_inet3/Makefile)
- [subprojects/veins_inet3/examples/veins_inet/run](subprojects/veins_inet3/examples/veins_inet/run)
- [subprojects/veins_testsims/Makefile](subprojects/veins_testsims/Makefile)
- [subprojects/veins_testsims/sim/veins_testsims/traci/run](subprojects/veins_testsims/sim/veins_testsims/traci/run)
- [sumo-launchd.py](sumo-launchd.py)

</details>



This page provides essential information for setting up and running your first Veins simulation. It covers the initial configuration, build process, and execution of basic vehicular network simulations. For detailed build configuration options, see [Building and Configuration](#2.1). For comprehensive simulation execution procedures, see [Running Simulations](#2.2).

## Prerequisites and Overview

Veins is a vehicular network simulation framework that requires three main components working together: OMNeT++ (discrete event simulation engine), SUMO (traffic microsimulator), and the Veins framework itself which bridges them via the TraCI protocol.

**Required Dependencies:**
- OMNeT++ simulation framework (version 5.0 or later)  
- SUMO traffic simulator (version 0.25.0 or later)
- Python 3.x for configuration and launcher scripts
- C++ compiler with C++11 support

## Quick Start Workflow

```mermaid
graph TD
    A["Clone/Download Veins"] --> B["Run ./configure"]
    B --> C["Run make"]
    C --> D["Start SUMO launcher"]
    D --> E["Run example simulation"]
    E --> F["Analyze results"]
    
    B --> B1["Generates src/Makefile"]
    B --> B2["Creates out/config.py"]
    B --> B3["Creates bin/veins_run script"]
    
    C --> C1["Builds libveins.so"]
    C --> C2["Compiles debug/release versions"]
    
    D --> D1["bin/veins_launchd runs"]
    D --> D2["SUMO instances managed"]
    
    E --> E1["OMNeT++ simulation"]
    E --> E2["TraCI communication"]
    E --> E3["Vehicle mobility + wireless"]
```

Sources: [configure:1-81](), [Makefile:24-83](), [bin/veins_launchd:1-665]()

## Configuration and Build Process

### Initial Configuration

The configuration process uses the `configure` script to generate the necessary build files and scripts:

```bash
./configure
```

The `configure` script performs several key tasks:
- Generates `src/Makefile` using OMNeT++'s `opp_makemake` tool
- Creates `out/config.py` with library and path configurations  
- Sets up the build environment for both debug and release modes

**Configuration Components:**

```mermaid
graph LR
    CONFIGURE["./configure script"] --> MAKEFILE["src/Makefile"]
    CONFIGURE --> CONFIG["out/config.py"]
    CONFIGURE --> FLAGS["Build flags & paths"]
    
    CONFIG --> RUNLIBS["run_libs = src/veins"]
    CONFIG --> RUNNEDS["run_neds = src/veins"] 
    CONFIG --> RUNIMGS["run_imgs = images"]
    
    MAKEFILE --> OPPFLAGS["opp_makemake flags"]
    MAKEFILE --> TARGETS["Build targets"]
```

Sources: [configure:55-80](), [Makefile:27-31]()

### Building the Framework

Execute the build process using the generated Makefile:

```bash
make
```

By default, this builds both debug and release versions. The build process:
- Compiles the Veins library (`libveins.so`)
- Generates message definitions from `.msg` files
- Creates the executable `bin/veins_run` script (if configuration exists)

**Build System Architecture:**

```mermaid
graph TD
    MAKE["make command"] --> SRC["cd src && make"]
    SRC --> DEBUG["MODE=debug build"]
    SRC --> RELEASE["MODE=release build"] 
    
    DEBUG --> LIBDBG["libveins_dbg.so"]
    RELEASE --> LIBREL["libveins.so"]
    
    CONFIG["out/config.py"] --> SCRIPT["bin/veins_run"]
    SCRIPT --> TEMPLATE["src/scripts/veins_run.in.py"]
    
    LIBDBG --> OMNET["OMNeT++ libraries"]
    LIBREL --> OMNET
```

Sources: [Makefile:34-46](), [src/scripts/veins_run.in.py:1-104]()

## Running Your First Simulation

### Starting the SUMO Launcher

Before running any Veins simulation, start the SUMO launcher daemon which manages the co-simulation:

```bash
bin/veins_launchd -vv
```

The `veins_launchd` daemon:
- Listens for incoming TraCI connections (default port 9999)
- Spawns SUMO instances based on launch configurations
- Proxies TraCI messages between OMNeT++ and SUMO

### Executing Example Simulations

Navigate to an example directory and run the simulation:

```bash
cd examples/veins
./run -u Cmdenv
```

This executes the basic Veins example which demonstrates:
- Vehicle mobility synchronized with SUMO
- IEEE 802.11p wireless communication between vehicles
- Simple application-layer message exchange

**Simulation Execution Flow:**

```mermaid
sequenceDiagram
    participant VS as "bin/veins_run"
    participant LD as "bin/veins_launchd" 
    participant OMNET as "OMNeT++"
    participant SUMO as "SUMO"
    
    VS->>OMNET: Start simulation
    OMNET->>LD: TraCI connection request
    LD->>SUMO: Launch SUMO instance
    SUMO->>LD: TraCI server ready
    LD->>OMNET: Connection established
    
    loop Simulation Steps
        OMNET->>SUMO: Vehicle commands
        SUMO->>OMNET: Position updates
        OMNET->>OMNET: Wireless communication
    end
```

Sources: [bin/veins_launchd:541-578](), [src/scripts/veins_run.in.py:94-103]()

## Key Components and Files

After successful build and configuration, your Veins installation contains these essential components:

| Component | Location | Purpose |
|-----------|----------|---------|
| Main library | `src/veins.so` | Core Veins simulation library |
| Run script | `bin/veins_run` | Simulation execution wrapper |
| SUMO launcher | `bin/veins_launchd` | TraCI co-simulation manager |
| Examples | `examples/` | Sample simulation scenarios |
| Configuration | `out/config.py` | Runtime library/path settings |

### Project Structure Overview

```mermaid
graph TD
    ROOT["Veins Root"] --> SRC["src/"]
    ROOT --> BIN["bin/"]
    ROOT --> EXAMPLES["examples/"]
    ROOT --> SUBPROJECTS["subprojects/"]
    
    SRC --> VEINS_LIB["veins/ (core modules)"]
    SRC --> MAKEFILE["Makefile (generated)"]
    
    BIN --> VEINS_RUN["veins_run"]
    BIN --> VEINS_LAUNCHD["veins_launchd"]
    
    EXAMPLES --> BASIC["veins/ (basic example)"]
    
    SUBPROJECTS --> INET["veins_inet/"]
    SUBPROJECTS --> CATCH["veins_catch/"]
    SUBPROJECTS --> TESTSIMS["veins_testsims/"]
```

Sources: [.gitignore:1-84](), [.project:1-94](), [configure:57-59]()

## What's Next

Once you have successfully built and run your first simulation:

1. **Explore Examples**: Examine the example simulations in `examples/` to understand different scenarios
2. **Understand Configuration**: Learn about detailed build options in [Building and Configuration](#2.1)  
3. **Simulation Execution**: Master advanced simulation techniques in [Running Simulations](#2.2)
4. **Core Systems**: Study the framework architecture in [Core Systems](#3)
5. **Advanced Features**: Explore INET integration and obstacle modeling in [Advanced Features](#4)

The basic Veins installation provides a foundation for developing sophisticated vehicular network simulations with realistic mobility patterns and IEEE 802.11p communication protocols.

Sources: [Makefile:1-107](), [configure:1-81](), [bin/veins_launchd:645-665]()

---

# Page: Building and Configuration

# Building and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cproject](.cproject)
- [.oppbuildspec](.oppbuildspec)
- [.project](.project)
- [print-veins-version](print-veins-version)
- [src/veins/veins.h](src/veins/veins.h)
- [subprojects/veins_catch/configure](subprojects/veins_catch/configure)
- [subprojects/veins_inet/configure](subprojects/veins_inet/configure)
- [subprojects/veins_inet/print-veins_inet-version](subprojects/veins_inet/print-veins_inet-version)
- [subprojects/veins_inet/src/scripts/veins_inet_run.in.py](subprojects/veins_inet/src/scripts/veins_inet_run.in.py)
- [subprojects/veins_inet/src/veins_inet/veins_inet.h](subprojects/veins_inet/src/veins_inet/veins_inet.h)
- [subprojects/veins_inet3/configure](subprojects/veins_inet3/configure)
- [subprojects/veins_inet3/print-veins_inet-version](subprojects/veins_inet3/print-veins_inet-version)
- [subprojects/veins_inet3/src/veins_inet/veins_inet.h](subprojects/veins_inet3/src/veins_inet/veins_inet.h)
- [subprojects/veins_testsims/configure](subprojects/veins_testsims/configure)

</details>



This document covers the build system architecture, configuration procedures, and dependency management for the Veins framework. It includes instructions for configuring the main Veins project and its various subprojects, handling version compatibility, and managing dependencies such as OMNeT++ and INET Framework.

For information about running configured simulations, see [Running Simulations](#2.2). For details about INET Framework integration specifics, see [INET Framework Integration](#4.1).

## Project Structure and Build Architecture

The Veins framework employs a multi-project build architecture with a main project and several specialized subprojects. Each component has its own configuration requirements and dependency management.

### Project Organization

```mermaid
graph TB
    subgraph "Main Veins Project"
        MAIN_SRC["src/veins/"]
        MAIN_BUILD[".oppbuildspec<br/>Build Configuration"]
        MAIN_VERSION["print-veins-version<br/>Version Script"]
    end
    
    subgraph "Subprojects"
        subgraph "INET Integration"
            INET_PROJ["subprojects/veins_inet/"]
            INET_CONF["subprojects/veins_inet/configure"]
            INET_VER["print-veins_inet-version"]
        end
        
        subgraph "INET3 Integration"  
            INET3_PROJ["subprojects/veins_inet3/"]
            INET3_CONF["subprojects/veins_inet3/configure"]
            INET3_VER["print-veins_inet-version"]
        end
        
        subgraph "Test Framework"
            TEST_PROJ["subprojects/veins_testsims/"]
            TEST_CONF["subprojects/veins_testsims/configure"]
        end
        
        subgraph "Unit Testing"
            CATCH_PROJ["subprojects/veins_catch/"]
            CATCH_CONF["subprojects/veins_catch/configure"]
        end
    end
    
    subgraph "External Dependencies"
        OMNET["OMNeT++<br/>Simulation Framework"]
        INET["INET Framework<br/>Network Stack"]
        SUMO["SUMO<br/>Traffic Simulator"]
    end
    
    MAIN_PROJ --> OMNET
    INET_PROJ --> MAIN_PROJ
    INET_PROJ --> INET
    INET3_PROJ --> MAIN_PROJ
    INET3_PROJ --> INET
    TEST_PROJ --> MAIN_PROJ
    CATCH_PROJ --> MAIN_PROJ
```

Sources: [.oppbuildspec:1-6](), [subprojects/veins_inet/configure:1-166](), [subprojects/veins_inet3/configure:1-164](), [subprojects/veins_testsims/configure:1-115](), [subprojects/veins_catch/configure:1-109]()

## Main Project Configuration

The main Veins project uses OMNeT++'s build specification system rather than a configure script. The build configuration is defined in the `.oppbuildspec` file.

### Build Specification

| Component | Value | Purpose |
|-----------|-------|---------|
| Build Type | `makemake` | Uses opp_makemake for build generation |
| Source Directory | `src` | Location of C++ source files |
| Output Library | `veins` | Generated shared library name |
| Build Directory | `out` | Compilation output directory |
| Project Prefix | `VEINS` | Preprocessor prefix for exports |

### Makemake Options

The main project uses these `opp_makemake` flags as defined in [.oppbuildspec:4]():

```
--make-so --deep -o veins -O out -pVEINS -I. 
--meta:export-include-path --meta:export-library 
--meta:use-exported-libs --meta:feature-cflags --meta:feature-ldflags
```

Key options explained:
- `--make-so`: Build as shared library
- `--deep`: Include all subdirectories recursively  
- `-o veins`: Output library name
- `-O out`: Build output directory
- `-pVEINS`: Project prefix for macros
- `-I.`: Include current directory in header search

Sources: [.oppbuildspec:1-6]()

### Version Management

Version information is defined in [src/veins/veins.h:37-40]() using preprocessor constants:

```cpp
#define VEINS_VERSION_MAJOR 5
#define VEINS_VERSION_MINOR 3  
#define VEINS_VERSION_PATCH 1
#define VEINS_VERSION_ALPHA 0
```

The `print-veins-version` script extracts this information programmatically for use by configure scripts and build tools.

Sources: [src/veins/veins.h:37-40](), [print-veins-version:1-82]()

## Subproject Configuration System

Each subproject includes a Python-based configure script that handles dependency resolution, version checking, and build configuration generation.

### Configuration Workflow

```mermaid
graph TD
    START["./configure"]
    PARSE["Parse Command Line<br/>Options Parser"]
    
    subgraph "Dependency Checking"
        CHECK_VEINS["Check Veins Version<br/>print-veins-version"]
        CHECK_INET["Check INET Version<br/>Multiple Methods"]
        VALIDATE["Validate Version<br/>Compatibility"]
    end
    
    subgraph "Build Configuration"
        GEN_FLAGS["Generate makemake_flags<br/>Include/Link Paths"]
        GEN_PATHS["Generate run_libs<br/>run_neds Arrays"]
        WRITE_CONFIG["Write out/config.py<br/>Runtime Configuration"]
    end
    
    MAKEMAKE["Call opp_makemake<br/>Generate Makefile"]
    END["Configuration Complete"]
    
    START --> PARSE
    PARSE --> CHECK_VEINS
    CHECK_VEINS --> CHECK_INET
    CHECK_INET --> VALIDATE
    VALIDATE --> GEN_FLAGS
    GEN_FLAGS --> GEN_PATHS
    GEN_PATHS --> WRITE_CONFIG
    WRITE_CONFIG --> MAKEMAKE
    MAKEMAKE --> END
```

Sources: [subprojects/veins_inet/configure:50-166](), [subprojects/veins_inet3/configure:50-164]()

### Command Line Options

All subproject configure scripts support these standard options:

| Option | Default | Purpose |
|--------|---------|---------|
| `--with-veins` | `../..` | Path to Veins installation |
| `--with-inet` | `../../../inet` | Path to INET Framework (where applicable) |
| `-v, --verbose` | Off | Increase verbosity level |
| `-q, --quiet` | Off | Decrease verbosity level |

Sources: [subprojects/veins_inet/configure:51-56](), [subprojects/veins_catch/configure:51-55]()

### Version Compatibility Matrix

Each subproject enforces specific version requirements:

| Subproject | Veins Version | INET Version | Notes |
|------------|---------------|--------------|-------|
| veins_inet | 5.3.1 | 4.2.0 - 4.5.4 | INET 4.x integration |
| veins_inet3 | 5.3.1 | 3.6.5 - 3.8.2 | INET 3.x integration |
| veins_testsims | 5.3.1 | N/A | Testing framework |
| veins_catch | 5.3.1 | N/A | Unit testing |

Sources: [subprojects/veins_inet/configure:77-106](), [subprojects/veins_inet3/configure:77-106]()

## INET Integration Configuration

The INET integration subprojects require special configuration to handle the complex dependency relationships between Veins, INET, and OMNeT++.

### INET Version Detection

The configure scripts use multiple fallback methods to detect INET version:

```mermaid
graph TD
    START["INET Version Detection"]
    
    METHOD1["Try: Read Version File<br/>INET_PATH/Version"]
    METHOD2["Try: Run get_version Script<br/>INET_PATH/_scripts/get_version"] 
    METHOD3["Try: Run inet_version Binary<br/>INET_PATH/bin/inet_version"]
    
    PARSE1["Parse: inet-X.Y.Z Format"]
    PARSE2["Parse: Script Output"]
    PARSE3["Parse: Binary Output"]
    
    SUCCESS["Version Detected<br/>Continue Configuration"]
    FAIL["Error: Version Detection Failed<br/>Exit with Error"]
    
    START --> METHOD1
    METHOD1 -->|Success| PARSE1
    METHOD1 -->|Fail| METHOD2
    PARSE1 --> SUCCESS
    
    METHOD2 -->|Success| PARSE2  
    METHOD2 -->|Fail| METHOD3
    PARSE2 --> SUCCESS
    
    METHOD3 -->|Success| PARSE3
    METHOD3 -->|Fail| FAIL
    PARSE3 --> SUCCESS
```

Sources: [subprojects/veins_inet/configure:107-129](), [subprojects/veins_inet3/configure:107-129]()

### Makemake Flag Generation

For INET-enabled subprojects, the configure script generates complex makemake flags:

```python
# Include paths for headers
veins_includes = ['-I' + path for path in veins_header_dirs]
inet_includes = ['-I' + path for path in inet_header_dirs]

# Library linking flags  
veins_link = ["-L" + veins_lib_path, "-lveins$(D)"]
inet_link = ["-L" + inet_lib_path, "-lINET$(D)"]

# Preprocessor definitions
inet_defs = ["-DINET_IMPORT"]
```

Sources: [subprojects/veins_inet/configure:94-98](), [subprojects/veins_inet/configure:140-144]()

### Runtime Configuration Generation

Each configure script generates an `out/config.py` file containing runtime paths:

| Variable | Purpose | Example Value |
|----------|---------|---------------|
| `run_libs` | Shared library search paths | `['../../src/veins', 'src/veins_inet']` |
| `run_neds` | NED file search paths | `['../../src/veins', 'src/veins_inet']` |
| `run_excs` | NED package exclusions | `['../../../inet/.nedexclusions']` |
| `run_imgs` | Image resource paths | `['../../images', 'images']` |

Sources: [subprojects/veins_inet/configure:156-161](), [subprojects/veins_inet/src/scripts/veins_inet_run.in.py:51-54]()

## Eclipse IDE Integration

The project includes Eclipse CDT configuration files for development environment integration.

### Project Configuration Components

| File | Purpose | Key Settings |
|------|---------|--------------|
| `.project` | Eclipse project definition | OMNeT++ nature, CDT builders |
| `.cproject` | CDT build configuration | GCC toolchain, debug/release modes |

### Build Configurations

The Eclipse setup provides two build configurations defined in [.cproject:6-97]():

1. **gcc-debug**: Debug build with symbols
2. **gcc-release**: Optimized release build

Both configurations use the OMNeT++ Make Builder with parallel compilation enabled.

Sources: [.project:1-94](), [.cproject:1-256]()

## Configuration Best Practices

### Initial Setup Procedure

1. **Configure main Veins project**: The main project requires no explicit configuration as it uses `.oppbuildspec`
2. **Choose appropriate subproject**: Select `veins_inet` for INET 4.x or `veins_inet3` for INET 3.x
3. **Run configure script**: Execute with appropriate `--with-veins` and `--with-inet` paths
4. **Build project**: Run `make` in the configured directory

### Common Configuration Issues

| Issue | Cause | Solution |
|-------|-------|---------|
| Version mismatch warnings | Unsupported INET version | Use supported INET version or ignore warnings |
| Path resolution errors | Incorrect dependency paths | Verify `--with-veins` and `--with-inet` paths |
| Missing opp_makemake | OMNeT++ not in PATH | Source OMNeT++ environment setup |

### Dependency Path Resolution

The configure scripts use relative path resolution from the subproject directory:

```python
veins_header_dirs = [os.path.join(os.path.relpath(options.veins, 'src'), 'src')]
inet_header_dirs = [os.path.join(os.path.relpath(options.inet, 'src'), 'src')]
```

This ensures portability across different installation layouts while maintaining build reproducibility.

Sources: [subprojects/veins_inet/configure:93-94](), [subprojects/veins_inet/configure:139-140]()

---

# Page: Running Simulations

# Running Simulations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [bin/veins_launchd](bin/veins_launchd)
- [configure](configure)
- [doc/manual/manual.md](doc/manual/manual.md)
- [doc/manual/timermanager.md](doc/manual/timermanager.md)
- [doc/version.sh](doc/version.sh)
- [doxy.cfg](doxy.cfg)
- [format-code.sh](format-code.sh)
- [run](run)
- [src/scripts/veins_run.in.py](src/scripts/veins_run.in.py)
- [src/veins/modules/mobility/traci/TraCIConnection.cc](src/veins/modules/mobility/traci/TraCIConnection.cc)
- [src/veins/modules/mobility/traci/TraCILauncher.cc](src/veins/modules/mobility/traci/TraCILauncher.cc)
- [src/veins/modules/mobility/traci/TraCILauncher.h](src/veins/modules/mobility/traci/TraCILauncher.h)
- [src/veins/modules/mobility/traci/TraCIScenarioManagerForker.cc](src/veins/modules/mobility/traci/TraCIScenarioManagerForker.cc)
- [src/veins/modules/mobility/traci/TraCIScenarioManagerForker.h](src/veins/modules/mobility/traci/TraCIScenarioManagerForker.h)
- [src/veins/modules/mobility/traci/TraCIScenarioManagerForker.ned](src/veins/modules/mobility/traci/TraCIScenarioManagerForker.ned)
- [src/veins/modules/mobility/traci/TraCIScenarioManagerLaunchd.h](src/veins/modules/mobility/traci/TraCIScenarioManagerLaunchd.h)
- [src/veins/modules/mobility/traci/TraCIScenarioManagerLaunchd.ned](src/veins/modules/mobility/traci/TraCIScenarioManagerLaunchd.ned)
- [src/veins/nodes/Car.ned](src/veins/nodes/Car.ned)
- [subprojects/veins_catch/Makefile](subprojects/veins_catch/Makefile)
- [subprojects/veins_catch/bin/.keep](subprojects/veins_catch/bin/.keep)
- [subprojects/veins_catch/run](subprojects/veins_catch/run)
- [subprojects/veins_catch/src/makefrag](subprojects/veins_catch/src/makefrag)
- [subprojects/veins_inet/Makefile](subprojects/veins_inet/Makefile)
- [subprojects/veins_inet3/Makefile](subprojects/veins_inet3/Makefile)
- [subprojects/veins_inet3/examples/veins_inet/run](subprojects/veins_inet3/examples/veins_inet/run)
- [subprojects/veins_inet3/src/veins_inet/VeinsInetManager.cc](subprojects/veins_inet3/src/veins_inet/VeinsInetManager.cc)
- [subprojects/veins_inet3/src/veins_inet/VeinsInetManager.h](subprojects/veins_inet3/src/veins_inet/VeinsInetManager.h)
- [subprojects/veins_inet3/src/veins_inet/VeinsInetManagerBase.cc](subprojects/veins_inet3/src/veins_inet/VeinsInetManagerBase.cc)
- [subprojects/veins_inet3/src/veins_inet/VeinsInetManagerBase.h](subprojects/veins_inet3/src/veins_inet/VeinsInetManagerBase.h)
- [subprojects/veins_inet3/src/veins_inet/VeinsInetManagerBase.ned](subprojects/veins_inet3/src/veins_inet/VeinsInetManagerBase.ned)
- [subprojects/veins_inet3/src/veins_inet/VeinsInetManagerForker.cc](subprojects/veins_inet3/src/veins_inet/VeinsInetManagerForker.cc)
- [subprojects/veins_inet3/src/veins_inet/VeinsInetManagerForker.h](subprojects/veins_inet3/src/veins_inet/VeinsInetManagerForker.h)
- [subprojects/veins_inet3/src/veins_inet/VeinsInetManagerForker.ned](subprojects/veins_inet3/src/veins_inet/VeinsInetManagerForker.ned)
- [subprojects/veins_testsims/Makefile](subprojects/veins_testsims/Makefile)
- [subprojects/veins_testsims/sim/veins_testsims/traci/run](subprojects/veins_testsims/sim/veins_testsims/traci/run)
- [sumo-launchd.py](sumo-launchd.py)

</details>



This page explains how to execute Veins simulations after building and configuration is complete. It covers the execution scripts, SUMO integration options, and the underlying processes that coordinate the co-simulation between OMNeT++ and SUMO.

For information about building the framework and configuring dependencies, see [Building and Configuration](#2.1). For detailed documentation of the TraCI integration system, see [TraCI and SUMO Integration](#3.1).

## Execution Scripts

The primary method for running Veins simulations is through the generated `bin/veins_run` script, which provides a standardized interface for launching OMNeT++ simulations with the correct library paths and configuration.

### Generated Run Scripts

The build system creates execution scripts from templates during the `make` process:

```mermaid
graph TB
    subgraph "Build Process"
        configure["configure script"]
        makefile["Makefile"]
        template["src/scripts/veins_run.in.py"]
        config["out/config.py"]
    end
    
    subgraph "Generated Scripts"
        veins_run["bin/veins_run"]
        veins_inet_run["bin/veins_inet_run"]
        veins_catch_run["bin/veins_catch_run"]
    end
    
    configure -->|"generates"| config
    makefile -->|"reads template"| template
    makefile -->|"injects config"| config
    template -->|"combined with"| config
    config -->|"produces"| veins_run
    
    classDef build fill:#e3f2fd
    classDef script fill:#f3e5f5
    
    class configure,makefile,template,config build
    class veins_run,veins_inet_run,veins_catch_run script
```

The `veins_run` script accepts various command-line options for controlling the simulation execution:

| Option | Description | Example |
|--------|-------------|---------|
| `--mode` | Execution mode (release, debug, sanitize) | `--mode=debug` |
| `--tool` | Debugging/profiling tool (gdb, lldb, memcheck) | `--tool=gdb` |
| `--verbose` | Print command line before executing | `--verbose` |
| `--absolute` | Use absolute paths for libraries and NED files | `--absolute` |

Sources: [Makefile:42-46](), [src/scripts/veins_run.in.py:45-51]()

## SUMO Integration Methods

Veins provides multiple approaches for integrating with SUMO, each suited for different use cases and deployment scenarios.

### Scenario Manager Types

```mermaid
graph TB
    subgraph "Base System"
        TSM["TraCIScenarioManager<br/>Base coordination"]
        TCI["TraCICommandInterface<br/>TraCI communication"]
        TCon["TraCIConnection<br/>Socket management"]
    end
    
    subgraph "Integration Variants"
        TSMForker["TraCIScenarioManagerForker<br/>Auto-fork SUMO process"]
        TSMLaunchd["TraCIScenarioManagerLaunchd<br/>Use launch daemon"]
    end
    
    subgraph "External Processes"
        SUMO["SUMO Traffic Simulator"]
        Launchd["bin/veins_launchd<br/>Launch daemon"]
    end
    
    TSM --> TCI
    TCI --> TCon
    TSMForker -.->|"extends"| TSM
    TSMLaunchd -.->|"extends"| TSM
    
    TSMForker -->|"forks and manages"| SUMO
    TSMLaunchd -->|"connects to"| Launchd
    Launchd -->|"spawns and proxies"| SUMO
    
    classDef base fill:#e8f5e8
    classDef variant fill:#fff3e0
    classDef external fill:#ffebee
    
    class TSM,TCI,TCon base
    class TSMForker,TSMLaunchd variant
    class SUMO,Launchd external
```

Sources: [src/veins/modules/mobility/traci/TraCIScenarioManagerForker.ned:37-47](), [src/veins/modules/mobility/traci/TraCIScenarioManagerLaunchd.ned:41-46]()

### Forker Method

The `TraCIScenarioManagerForker` automatically spawns SUMO processes using configurable command line templates:

**Key Parameters:**
- `commandLine`: Command template with substitution variables
- `command`: SUMO executable name (default: "sumo")
- `configFile`: SUMO configuration file path
- `seed`: Random seed for reproducible simulations

The forker handles process lifecycle management, including cleanup when simulations terminate.

Sources: [src/veins/modules/mobility/traci/TraCIScenarioManagerForker.cc:94-116](), [src/veins/modules/mobility/traci/TraCILauncher.cc:34-84]()

### Launch Daemon Method

The `TraCIScenarioManagerLaunchd` connects to a running `veins_launchd` daemon process that manages SUMO instances:

```mermaid
sequenceDiagram
    participant OMNeT as "OMNeT++ Simulation"
    participant Launchd as "veins_launchd"
    participant SUMO as "SUMO Process"
    
    OMNeT->>Launchd: Send launch configuration XML
    Launchd->>Launchd: Parse configuration
    Launchd->>Launchd: Create temporary directory
    Launchd->>Launchd: Copy and modify files
    Launchd->>SUMO: Spawn SUMO with TraCI
    SUMO-->>Launchd: TraCI connection established
    Launchd->>OMNeT: Proxy TraCI messages
    Note over OMNeT,SUMO: Simulation execution
    OMNeT->>Launchd: Disconnect
    Launchd->>SUMO: Terminate process
    Launchd->>Launchd: Cleanup temporary files
```

The launch daemon supports advanced features like automatic port allocation, file templating, and process isolation.

Sources: [bin/veins_launchd:389-433](), [src/veins/modules/mobility/traci/TraCIScenarioManagerLaunchd.h:48-59]()

## Simulation Execution Flow

### Complete Execution Pipeline

```mermaid
graph TB
    subgraph "User Interface"
        CLI["Command Line<br/>bin/veins_run omnetpp.ini"]
    end
    
    subgraph "Script Processing"
        RunScript["veins_run script"]
        OppRun["opp_run executable"]
    end
    
    subgraph "OMNeT++ Simulation"
        SimEngine["Simulation Engine"]
        ScenarioMgr["TraCIScenarioManager"]
        Modules["Vehicle/RSU Modules"]
    end
    
    subgraph "SUMO Integration"
        TraCIConn["TraCI Connection"]
        SUMOProcess["SUMO Process"]
    end
    
    subgraph "Generated Output"
        Results["Result Files"]
        Logs["Log Files"]
    end
    
    CLI --> RunScript
    RunScript -->|"constructs command"| OppRun
    OppRun --> SimEngine
    SimEngine --> ScenarioMgr
    ScenarioMgr --> TraCIConn
    TraCIConn <--> SUMOProcess
    ScenarioMgr --> Modules
    SimEngine --> Results
    SimEngine --> Logs
    
    classDef user fill:#e3f2fd
    classDef script fill:#f3e5f5
    classDef omnet fill:#e8f5e8
    classDef sumo fill:#ffebee
    classDef output fill:#fafafa
    
    class CLI user
    class RunScript,OppRun script
    class SimEngine,ScenarioMgr,Modules omnet
    class TraCIConn,SUMOProcess sumo
    class Results,Logs output
```

Sources: [src/scripts/veins_run.in.py:94-102](), [src/veins/modules/mobility/traci/TraCIConnection.cc:92-151]()

### Library and Path Resolution

The `veins_run` script automatically configures the OMNeT++ execution environment:

**Library Flags:** Generated from `run_libs` configuration
- `-lveins` for core framework
- Additional libraries for subprojects

**NED Path:** Assembled from `run_neds` plus current directory
- Source directories containing `.ned` files
- Enables module discovery and instantiation

**Image Path:** From `run_imgs` configuration  
- Provides icons and graphics for GUI simulation

The script supports both relative and absolute path modes depending on deployment requirements.

Sources: [src/scripts/veins_run.in.py:56-83](), [Makefile:26-31]()

## Debugging and Development Options

### Debug Modes

The execution scripts support multiple debugging configurations:

```mermaid
graph LR
    subgraph "Execution Modes"
        Release["--mode=release<br/>opp_run_release"]
        Debug["--mode=debug<br/>opp_run_dbg"]  
        Sanitize["--mode=sanitize<br/>opp_run_sanitize"]
    end
    
    subgraph "Debugging Tools"
        GDB["--tool=gdb<br/>GNU Debugger"]
        LLDB["--tool=lldb<br/>LLVM Debugger"]
        Memcheck["--tool=memcheck<br/>Valgrind memory check"]
        Callgrind["--tool=callgrind<br/>Valgrind profiler"]
    end
    
    Release -.->|"can use"| GDB
    Debug -.->|"can use"| GDB
    Debug -.->|"can use"| LLDB
    Release -.->|"can use"| Memcheck
    Release -.->|"can use"| Callgrind
    
    classDef mode fill:#e3f2fd
    classDef tool fill:#f3e5f5
    
    class Release,Debug,Sanitize mode
    class GDB,LLDB,Memcheck,Callgrind tool
```

### Example Command Lines

**Basic execution:**
```bash
bin/veins_run -f omnetpp.ini
```

**Debug mode with GDB:**
```bash
bin/veins_run --mode=debug --tool=gdb -f omnetpp.ini
```

**Memory checking:**
```bash
bin/veins_run --tool=memcheck -f omnetpp.ini
```

Sources: [src/scripts/veins_run.in.py:65-92]()

## Legacy and Compatibility

The framework maintains backward compatibility through redirect scripts:

- Root `run` script redirects to `bin/veins_run`
- `sumo-launchd.py` redirects to `bin/veins_launchd`
- Deprecated `format-code.sh` redirects to `bin/veins_format_code`

These provide transition paths while encouraging migration to the standardized script locations.

Sources: [run:25-31](), [sumo-launchd.py:29-33](), [format-code.sh:25-28]()

---

# Page: Core Systems

# Core Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/veins/RSUExampleScenario.ned](examples/veins/RSUExampleScenario.ned)
- [examples/veins/omnetpp.ini](examples/veins/omnetpp.ini)
- [src/veins/base/modules/BaseMobility.ned](src/veins/base/modules/BaseMobility.ned)
- [src/veins/base/phyLayer/BasePhyLayer.cc](src/veins/base/phyLayer/BasePhyLayer.cc)
- [src/veins/base/phyLayer/BasePhyLayer.h](src/veins/base/phyLayer/BasePhyLayer.h)
- [src/veins/base/phyLayer/BasePhyLayer.ned](src/veins/base/phyLayer/BasePhyLayer.ned)
- [src/veins/base/phyLayer/DeciderToPhyInterface.h](src/veins/base/phyLayer/DeciderToPhyInterface.h)
- [src/veins/base/phyLayer/IWirelessPhy.ned](src/veins/base/phyLayer/IWirelessPhy.ned)
- [src/veins/base/phyLayer/MacToPhyInterface.h](src/veins/base/phyLayer/MacToPhyInterface.h)
- [src/veins/modules/application/traci/TraCIDemoTrafficLightApp.cc](src/veins/modules/application/traci/TraCIDemoTrafficLightApp.cc)
- [src/veins/modules/application/traci/TraCIDemoTrafficLightApp.h](src/veins/modules/application/traci/TraCIDemoTrafficLightApp.h)
- [src/veins/modules/application/traci/TraCIDemoTrafficLightApp.ned](src/veins/modules/application/traci/TraCIDemoTrafficLightApp.ned)
- [src/veins/modules/mac/ieee80211p/Mac1609_4.cc](src/veins/modules/mac/ieee80211p/Mac1609_4.cc)
- [src/veins/modules/mac/ieee80211p/Mac1609_4.h](src/veins/modules/mac/ieee80211p/Mac1609_4.h)
- [src/veins/modules/mac/ieee80211p/Mac1609_4.ned](src/veins/modules/mac/ieee80211p/Mac1609_4.ned)
- [src/veins/modules/mac/ieee80211p/Mac80211pToPhy11pInterface.h](src/veins/modules/mac/ieee80211p/Mac80211pToPhy11pInterface.h)
- [src/veins/modules/messages/AckTimeOutMessage.msg](src/veins/modules/messages/AckTimeOutMessage.msg)
- [src/veins/modules/mobility/traci/TraCICommandInterface.cc](src/veins/modules/mobility/traci/TraCICommandInterface.cc)
- [src/veins/modules/mobility/traci/TraCICommandInterface.h](src/veins/modules/mobility/traci/TraCICommandInterface.h)
- [src/veins/modules/mobility/traci/TraCIConstants.h](src/veins/modules/mobility/traci/TraCIConstants.h)
- [src/veins/modules/mobility/traci/TraCIScenarioManager.cc](src/veins/modules/mobility/traci/TraCIScenarioManager.cc)
- [src/veins/modules/mobility/traci/TraCIScenarioManager.h](src/veins/modules/mobility/traci/TraCIScenarioManager.h)
- [src/veins/modules/mobility/traci/TraCIScenarioManager.ned](src/veins/modules/mobility/traci/TraCIScenarioManager.ned)
- [src/veins/modules/obstacle/VehicleObstacleControl.cc](src/veins/modules/obstacle/VehicleObstacleControl.cc)
- [src/veins/modules/obstacle/VehicleObstacleControl.h](src/veins/modules/obstacle/VehicleObstacleControl.h)
- [src/veins/modules/obstacle/VehicleObstacleControl.ned](src/veins/modules/obstacle/VehicleObstacleControl.ned)
- [src/veins/modules/phy/Decider80211p.cc](src/veins/modules/phy/Decider80211p.cc)
- [src/veins/modules/phy/Decider80211p.h](src/veins/modules/phy/Decider80211p.h)
- [src/veins/modules/phy/PhyLayer80211p.cc](src/veins/modules/phy/PhyLayer80211p.cc)
- [src/veins/modules/phy/PhyLayer80211p.h](src/veins/modules/phy/PhyLayer80211p.h)
- [src/veins/modules/phy/PhyLayer80211p.ned](src/veins/modules/phy/PhyLayer80211p.ned)
- [subprojects/veins_testsims/sim/veins_testsims/traci/omnetpp.ini](subprojects/veins_testsims/sim/veins_testsims/traci/omnetpp.ini)
- [subprojects/veins_testsims/src/veins_testsims/traci/TraCITestApp.cc](subprojects/veins_testsims/src/veins_testsims/traci/TraCITestApp.cc)
- [subprojects/veins_testsims/src/veins_testsims/traci/TraCITestApp.h](subprojects/veins_testsims/src/veins_testsims/traci/TraCITestApp.h)

</details>



This page documents the main architectural components that form the foundation of the Veins vehicular network simulation framework. These core systems handle co-simulation orchestration, wireless communication, mobility management, and signal processing. For information about specific applications and examples, see [Examples and Applications](#5). For advanced features like INET integration, see [Advanced Features](#4).

## System Architecture Overview

The Veins framework consists of several interconnected core systems that work together to provide realistic vehicular network simulation capabilities.

**Core Systems Architecture**
```mermaid
graph TB
    subgraph "TraCI Co-simulation Layer"
        TSM["TraCIScenarioManager<br/>Central Orchestrator"]
        TCI["TraCICommandInterface<br/>High-level API"]
        TCONN["TraCIConnection<br/>Socket Communication"]
        TMOB["TraCIMobility<br/>Position Updates"]
    end
    
    subgraph "Wireless Communication Stack"
        MAC["Mac1609_4<br/>IEEE 802.11p MAC"]
        PHY["PhyLayer80211p<br/>Physical Layer"]
        BPHY["BasePhyLayer<br/>Base PHY"]
        DEC["Decider80211p<br/>Signal Processing"]
    end
    
    subgraph "Connection Management"
        CA["ChannelAccess<br/>Channel Interface"]
        BCM["BaseConnectionManager<br/>Connectivity"]
    end
    
    subgraph "Signal Processing Pipeline"
        AM["AnalogueModels<br/>Signal Attenuation"]
        SIG["Signal<br/>Representation"]
        ANT["Antenna<br/>Gain Calculation"]
    end
    
    subgraph "Obstacle Modeling"
        OC["ObstacleControl<br/>Static Obstacles"]
        VOC["VehicleObstacleControl<br/>Mobile Obstacles"]
    end
    
    subgraph "External Systems"
        SUMO["SUMO Traffic Simulator"]
        OMNET["OMNeT++ Framework"]
    end
    
    %% External connections
    SUMO <-->|"TraCI Protocol"| TCONN
    OMNET -->|"Simulation Engine"| TSM
    
    %% Internal system connections
    TSM -->|"Manages"| TMOB
    TCI -->|"Uses"| TCONN
    TMOB -->|"Position Updates"| CA
    CA -->|"Channel Management"| MAC
    MAC <-->|"Frames"| PHY
    PHY -->|"Inherits"| BPHY
    BPHY -->|"Uses"| DEC
    DEC -->|"Processes"| SIG
    BPHY -->|"Applies"| AM
    BPHY -->|"Uses"| ANT
    CA -->|"Managed by"| BCM
    VOC -->|"Extends"| OC
    PHY -->|"Obstacle Effects"| VOC
```

Sources: [src/veins/modules/mobility/traci/TraCIScenarioManager.h:67-220](), [src/veins/modules/mac/ieee80211p/Mac1609_4.h:68-316](), [src/veins/base/phyLayer/BasePhyLayer.h:90-400]()

## TraCI Co-simulation System

The TraCI (Traffic Control Interface) co-simulation system enables bidirectional communication between the OMNeT++ network simulator and the SUMO traffic simulator. This system is the backbone of Veins, allowing realistic vehicle mobility patterns to drive network simulation.

**TraCI System Components**
```mermaid
graph TB
    subgraph "SUMO Traffic Simulation"
        SUMO_CORE["sumo executable"]
        VEHICLES["Vehicle Instances"]
        TLS["Traffic Light Controllers"]
        NETWORK["Road Network"]
    end
    
    subgraph "TraCI Interface Layer"
        LAUNCHER["veins_launchd<br/>Process Manager"]
        TCONN["TraCIConnection<br/>TCP Socket"]
        TCMD["TraCICommandInterface<br/>Command API"]
    end
    
    subgraph "OMNeT++ Simulation"
        TSM["TraCIScenarioManager<br/>Orchestrator"]
        VMODS["Vehicle Modules<br/>node[*]"]
        TLMODS["TrafficLight Modules<br/>trafficLight[*]"]
        TMOB["TraCIMobility<br/>Position Sync"]
    end
    
    %% Data flow
    LAUNCHER -->|"spawns"| SUMO_CORE
    TCONN -->|"TraCI commands"| SUMO_CORE
    TCMD -->|"uses"| TCONN
    TSM -->|"uses"| TCMD
    
    %% Vehicle lifecycle
    VEHICLES -->|"departed/arrived"| TSM
    TSM -->|"creates/destroys"| VMODS
    VMODS -->|"contains"| TMOB
    TMOB -->|"subscribes to"| TSM
    
    %% Traffic light management
    TLS -->|"state updates"| TSM
    TSM -->|"manages"| TLMODS
    
    %% Control flow
    VMODS -->|"speed/route commands"| TCMD
    TCMD -->|"vehicle control"| VEHICLES
```

The `TraCIScenarioManager` class serves as the central orchestrator, managing the simulation lifecycle and module creation/destruction based on SUMO events.

Sources: [src/veins/modules/mobility/traci/TraCIScenarioManager.cc:47-1290](), [src/veins/modules/mobility/traci/TraCICommandInterface.cc:51-1500](), [src/veins/modules/mobility/traci/TraCIScenarioManager.h:67-220]()

### Core TraCI Classes

| Class | Purpose | Key Methods |
|-------|---------|-------------|
| `TraCIScenarioManager` | Central co-simulation orchestrator | `executeOneTimestep()`, `addModule()`, `deleteManagedModule()` |
| `TraCICommandInterface` | High-level TraCI command API | `getVehicleIds()`, `vehicle()`, `trafficlight()` |
| `TraCIConnection` | Low-level socket communication | `query()`, `sendMessage()`, `receiveMessage()` |
| `TraCIMobility` | Vehicle position synchronization | `nextPosition()`, `changePosition()` |

Sources: [src/veins/modules/mobility/traci/TraCIScenarioManager.h:67-86](), [src/veins/modules/mobility/traci/TraCICommandInterface.h:38-643]()

## Wireless Communication Stack

The wireless communication stack implements the IEEE 802.11p standard for vehicular communications, providing both MAC and PHY layer functionality with realistic channel modeling.

**IEEE 802.11p Communication Stack**
```mermaid
graph TB
    subgraph "Application Layer"
        APP["BaseApplLayer<br/>Applications"]
    end
    
    subgraph "MAC Layer Implementation"
        MAC["Mac1609_4<br/>Main Controller"]
        
        subgraph "EDCA Queues"
            CCH_EDCA["CCH EDCA<br/>Control Channel"]
            SCH_EDCA["SCH EDCA<br/>Service Channel"]
            
            subgraph "Access Categories"
                AC_VO["AC_VO<br/>Voice"]
                AC_VI["AC_VI<br/>Video"]
                AC_BE["AC_BE<br/>Best Effort"]
                AC_BK["AC_BK<br/>Background"]
            end
        end
        
        CHAN_SWITCH["Channel Switching<br/>CCH ↔ SCH"]
    end
    
    subgraph "PHY Layer Implementation"
        PHY11P["PhyLayer80211p<br/>802.11p Specific"]
        BPHY["BasePhyLayer<br/>Base Functionality"]
        DEC["Decider80211p<br/>Frame Processing"]
    end
    
    subgraph "Signal Processing"
        SIGNAL["Signal Objects<br/>Power vs Frequency"]
        AMODELS["AnalogueModel Chain<br/>Pathloss, Fading, etc."]
        ANTENNA["Antenna<br/>Gain Patterns"]
    end
    
    %% Application to MAC
    APP -->|"BaseFrame1609_4"| MAC
    
    %% MAC internal flow
    MAC -->|"queues to"| CCH_EDCA
    MAC -->|"queues to"| SCH_EDCA
    CCH_EDCA --> AC_VO
    CCH_EDCA --> AC_VI
    CCH_EDCA --> AC_BE
    CCH_EDCA --> AC_BK
    MAC <-->|"time-based"| CHAN_SWITCH
    
    %% MAC to PHY
    MAC <-->|"Mac80211Pkt"| PHY11P
    PHY11P -->|"extends"| BPHY
    BPHY <-->|"processes"| DEC
    
    %% Signal processing
    BPHY -->|"creates"| SIGNAL
    SIGNAL -->|"filtered by"| AMODELS
    AMODELS -->|"applies"| ANTENNA
    ANTENNA -->|"result to"| DEC
```

Sources: [src/veins/modules/mac/ieee80211p/Mac1609_4.cc:44-1100](), [src/veins/modules/phy/PhyLayer80211p.cc:47-300](), [src/veins/base/phyLayer/BasePhyLayer.cc:65-800]()

### Communication Stack Components

The `Mac1609_4` class implements IEEE 802.11p MAC functionality including EDCA (Enhanced Distributed Channel Access) with four priority queues and alternating channel access between CCH (Control Channel) and SCH (Service Channel).

**Key MAC Layer Features:**
- EDCA queue management with priority-based access
- Channel switching between CCH and SCH every 50ms
- Backoff algorithms and contention resolution
- Unicast acknowledgment support

**Key PHY Layer Features:**
- OFDM signal representation and processing
- Configurable analogue models for realistic channel effects
- SINR-based packet reception decisions
- Antenna pattern support

Sources: [src/veins/modules/mac/ieee80211p/Mac1609_4.h:68-316](), [src/veins/modules/phy/PhyLayer80211p.h:47-200]()

## Channel Access and Connection Management

The channel access system manages wireless connectivity between network nodes and provides the foundation for the communication stack.

**Channel Access Architecture**
```mermaid
graph TB
    subgraph "Connection Management Layer"
        BCM["BaseConnectionManager<br/>Global Connectivity"]
        CA["ChannelAccess<br/>Node Interface"]
        GRID["SpatialGrid<br/>Neighbor Discovery"]
    end
    
    subgraph "Physical Nodes"
        NODE1["Vehicle Node 1<br/>ChannelAccess"]
        NODE2["Vehicle Node 2<br/>ChannelAccess"]
        NODEN["Vehicle Node N<br/>ChannelAccess"]
        RSU["RSU Node<br/>ChannelAccess"]
    end
    
    subgraph "Network Interface Cards"
        NIC1["NIC Module<br/>Mac1609_4 + PhyLayer80211p"]
        NIC2["NIC Module<br/>Mac1609_4 + PhyLayer80211p"]
        NICN["NIC Module<br/>Mac1609_4 + PhyLayer80211p"]
        RSUNIC["RSU NIC<br/>Mac1609_4 + PhyLayer80211p"]
    end
    
    %% Management relationships
    BCM -->|"manages"| CA
    BCM -->|"uses"| GRID
    CA -->|"registers with"| BCM
    
    %% Node connections
    NODE1 -->|"contains"| NIC1
    NODE2 -->|"contains"| NIC2
    NODEN -->|"contains"| NICN
    RSU -->|"contains"| RSUNIC
    
    %% Node inheritance
    NODE1 -->|"extends"| CA
    NODE2 -->|"extends"| CA
    NODEN -->|"extends"| CA
    RSU -->|"extends"| CA
    
    %% Communication paths
    NIC1 <-->|"sendDirect()"| NIC2
    NIC1 <-->|"sendDirect()"| RSUNIC
    NIC2 <-->|"sendDirect()"| NICN
```

The `BaseConnectionManager` maintains a global view of node positions and determines which nodes are within communication range of each other. The `ChannelAccess` base class provides the interface for nodes to register with the connection manager and send messages directly to other nodes.

Sources: [src/veins/base/connectionManager/ChannelAccess.h:50-200](), [src/veins/base/phyLayer/BasePhyLayer.cc:65-112]()

## Signal Processing Pipeline

The signal processing pipeline handles the physical representation of wireless signals, including propagation effects, interference, and reception decisions.

**Signal Processing Flow**
```mermaid
graph LR
    subgraph "Signal Creation"
        TX["Transmitting PHY<br/>attachSignal()"]
        AF["AirFrame<br/>Signal Container"]
        SIG["Signal Object<br/>Power vs Frequency"]
    end
    
    subgraph "Propagation Models"
        PATHLOSS["SimplePathlossModel<br/>Distance Attenuation"]
        OBSTACLES["ObstacleShadowing<br/>Building Effects"]
        FADING["NakagamiFading<br/>Channel Fading"]
        INTERFERENCE["TwoRayInterference<br/>Multipath"]
    end
    
    subgraph "Reception Processing"
        RX["Receiving PHY<br/>handleAirFrame()"]
        DECIDER["Decider80211p<br/>checkIfSignalOk()"]
        RESULT["DeciderResult80211<br/>Success/Failure"]
    end
    
    %% Signal flow
    TX -->|"creates"| AF
    AF -->|"contains"| SIG
    
    %% Propagation chain
    SIG -->|"attenuated by"| PATHLOSS
    PATHLOSS -->|"shadowed by"| OBSTACLES  
    OBSTACLES -->|"faded by"| FADING
    FADING -->|"interfered by"| INTERFERENCE
    
    %% Reception
    INTERFERENCE -->|"received by"| RX
    RX -->|"processed by"| DECIDER
    DECIDER -->|"produces"| RESULT
```

The `Signal` class represents wireless signals as power spectral density over frequency and time. `AnalogueModel` implementations modify signal power to simulate realistic propagation effects. The `Decider80211p` makes final reception decisions based on SINR calculations.

Sources: [src/veins/base/phyLayer/BasePhyLayer.cc:325-450](), [src/veins/modules/phy/Decider80211p.cc:42-200](), [src/veins/modules/phy/PhyLayer80211p.cc:69-95]()

## System Initialization and Lifecycle

The core systems follow a specific initialization sequence to ensure proper startup and coordination between components.

**Initialization Sequence**
```mermaid
sequenceDiagram
    participant OMNET as "OMNeT++ Kernel"
    participant TSM as "TraCIScenarioManager"
    participant SUMO as "SUMO Process"
    participant PHY as "PhyLayer80211p"
    participant MAC as "Mac1609_4"
    
    OMNET->>TSM: initialize(stage=1)
    TSM->>SUMO: launch process
    TSM->>SUMO: connect TraCI socket
    TSM->>TSM: init_traci()
    TSM->>SUMO: subscribe to sim variables
    
    OMNET->>PHY: initialize(stage=0)
    PHY->>PHY: initializeAnalogueModels()
    PHY->>PHY: initializeDecider()
    PHY->>PHY: initializeAntenna()
    
    OMNET->>MAC: initialize(stage=0)
    MAC->>MAC: createQueue() for each AC
    MAC->>PHY: find phy interface
    
    TSM->>TSM: executeOneTimestep()
    TSM->>SUMO: simulation step
    SUMO->>TSM: vehicle updates
    TSM->>OMNET: create vehicle modules
```

The `TraCIScenarioManager` initializes first to establish the SUMO connection, followed by physical layer components, and finally MAC layer initialization. Vehicle modules are created dynamically as they appear in the SUMO simulation.

Sources: [src/veins/modules/mobility/traci/TraCIScenarioManager.cc:245-302](), [src/veins/base/phyLayer/BasePhyLayer.cc:65-112](), [src/veins/modules/mac/ieee80211p/Mac1609_4.cc:44-161]()

---

# Page: TraCI and SUMO Integration

# TraCI and SUMO Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/veins/RSUExampleScenario.ned](examples/veins/RSUExampleScenario.ned)
- [examples/veins/omnetpp.ini](examples/veins/omnetpp.ini)
- [src/veins/modules/application/traci/TraCIDemoTrafficLightApp.cc](src/veins/modules/application/traci/TraCIDemoTrafficLightApp.cc)
- [src/veins/modules/application/traci/TraCIDemoTrafficLightApp.h](src/veins/modules/application/traci/TraCIDemoTrafficLightApp.h)
- [src/veins/modules/application/traci/TraCIDemoTrafficLightApp.ned](src/veins/modules/application/traci/TraCIDemoTrafficLightApp.ned)
- [src/veins/modules/mobility/traci/TraCICommandInterface.cc](src/veins/modules/mobility/traci/TraCICommandInterface.cc)
- [src/veins/modules/mobility/traci/TraCICommandInterface.h](src/veins/modules/mobility/traci/TraCICommandInterface.h)
- [src/veins/modules/mobility/traci/TraCIConnection.cc](src/veins/modules/mobility/traci/TraCIConnection.cc)
- [src/veins/modules/mobility/traci/TraCIConstants.h](src/veins/modules/mobility/traci/TraCIConstants.h)
- [src/veins/modules/mobility/traci/TraCILauncher.cc](src/veins/modules/mobility/traci/TraCILauncher.cc)
- [src/veins/modules/mobility/traci/TraCILauncher.h](src/veins/modules/mobility/traci/TraCILauncher.h)
- [src/veins/modules/mobility/traci/TraCIScenarioManager.cc](src/veins/modules/mobility/traci/TraCIScenarioManager.cc)
- [src/veins/modules/mobility/traci/TraCIScenarioManager.h](src/veins/modules/mobility/traci/TraCIScenarioManager.h)
- [src/veins/modules/mobility/traci/TraCIScenarioManager.ned](src/veins/modules/mobility/traci/TraCIScenarioManager.ned)
- [src/veins/modules/mobility/traci/TraCIScenarioManagerForker.cc](src/veins/modules/mobility/traci/TraCIScenarioManagerForker.cc)
- [src/veins/modules/mobility/traci/TraCIScenarioManagerForker.h](src/veins/modules/mobility/traci/TraCIScenarioManagerForker.h)
- [src/veins/modules/mobility/traci/TraCIScenarioManagerForker.ned](src/veins/modules/mobility/traci/TraCIScenarioManagerForker.ned)
- [src/veins/modules/mobility/traci/TraCIScenarioManagerLaunchd.h](src/veins/modules/mobility/traci/TraCIScenarioManagerLaunchd.h)
- [src/veins/modules/mobility/traci/TraCIScenarioManagerLaunchd.ned](src/veins/modules/mobility/traci/TraCIScenarioManagerLaunchd.ned)
- [src/veins/modules/obstacle/VehicleObstacleControl.cc](src/veins/modules/obstacle/VehicleObstacleControl.cc)
- [src/veins/modules/obstacle/VehicleObstacleControl.h](src/veins/modules/obstacle/VehicleObstacleControl.h)
- [src/veins/modules/obstacle/VehicleObstacleControl.ned](src/veins/modules/obstacle/VehicleObstacleControl.ned)
- [src/veins/nodes/Car.ned](src/veins/nodes/Car.ned)
- [subprojects/veins_inet3/src/veins_inet/VeinsInetManager.cc](subprojects/veins_inet3/src/veins_inet/VeinsInetManager.cc)
- [subprojects/veins_inet3/src/veins_inet/VeinsInetManager.h](subprojects/veins_inet3/src/veins_inet/VeinsInetManager.h)
- [subprojects/veins_inet3/src/veins_inet/VeinsInetManagerBase.cc](subprojects/veins_inet3/src/veins_inet/VeinsInetManagerBase.cc)
- [subprojects/veins_inet3/src/veins_inet/VeinsInetManagerBase.h](subprojects/veins_inet3/src/veins_inet/VeinsInetManagerBase.h)
- [subprojects/veins_inet3/src/veins_inet/VeinsInetManagerBase.ned](subprojects/veins_inet3/src/veins_inet/VeinsInetManagerBase.ned)
- [subprojects/veins_inet3/src/veins_inet/VeinsInetManagerForker.cc](subprojects/veins_inet3/src/veins_inet/VeinsInetManagerForker.cc)
- [subprojects/veins_inet3/src/veins_inet/VeinsInetManagerForker.h](subprojects/veins_inet3/src/veins_inet/VeinsInetManagerForker.h)
- [subprojects/veins_inet3/src/veins_inet/VeinsInetManagerForker.ned](subprojects/veins_inet3/src/veins_inet/VeinsInetManagerForker.ned)
- [subprojects/veins_testsims/sim/veins_testsims/traci/omnetpp.ini](subprojects/veins_testsims/sim/veins_testsims/traci/omnetpp.ini)
- [subprojects/veins_testsims/src/veins_testsims/traci/TraCITestApp.cc](subprojects/veins_testsims/src/veins_testsims/traci/TraCITestApp.cc)
- [subprojects/veins_testsims/src/veins_testsims/traci/TraCITestApp.h](subprojects/veins_testsims/src/veins_testsims/traci/TraCITestApp.h)

</details>



## Purpose and Scope

This document covers the Traffic Control Interface (TraCI) integration system that enables co-simulation between the SUMO traffic simulator and OMNeT++ network simulation in Veins. The TraCI system provides the bridge that allows OMNeT++ to control and receive data from SUMO vehicles and infrastructure elements in real-time.

For information about the wireless communication stack, see [3.2](#3.2). For mobility management within OMNeT++ modules, see [3.3](#3.3).

## Architecture Overview

The TraCI integration forms the backbone of Veins' co-simulation capabilities, orchestrating the interaction between SUMO's traffic simulation and OMNeT++'s network simulation.

### TraCI System Architecture

```mermaid
graph TB
    subgraph "SUMO Traffic Simulation"
        SUMO_ENGINE["SUMO Engine"]
        SUMO_VEHICLES["Vehicle Instances"]
        SUMO_TLS["Traffic Light Controllers"]
        SUMO_NETWORK["Road Network"]
    end
    
    subgraph "TraCI Interface Layer"
        TRACI_CONNECTION["TraCIConnection<br/>Socket Management"]
        TRACI_COMMAND["TraCICommandInterface<br/>High-level API"]
        TRACI_BUFFER["TraCIBuffer<br/>Message Serialization"]
    end
    
    subgraph "OMNeT++ Simulation"
        SCENARIO_MGR["TraCIScenarioManager<br/>Central Orchestrator"]
        
        subgraph "Vehicle Modules"
            VEHICLE_MODULES["Vehicle[0..N]<br/>OMNeT++ Modules"]
        end
        
        subgraph "Infrastructure Modules"
            TLS_MODULES["TrafficLight[0..M]<br/>OMNeT++ Modules"]
        end
    end
    
    SUMO_ENGINE <-->|"TraCI Protocol<br/>TCP Socket"| TRACI_CONNECTION
    TRACI_CONNECTION <--> TRACI_COMMAND
    TRACI_COMMAND <--> SCENARIO_MGR
    
    SCENARIO_MGR -->|"Create/Update/Destroy"| VEHICLE_MODULES
    SCENARIO_MGR -->|"Create/Update"| TLS_MODULES
    
    SUMO_VEHICLES -.->|"Position/Speed/State"| SCENARIO_MGR
    SUMO_TLS -.->|"Phase/State"| SCENARIO_MGR
    
    VEHICLE_MODULES -.->|"Vehicle Commands"| TRACI_COMMAND
    TLS_MODULES -.->|"TLS Commands"| TRACI_COMMAND
```

Sources: [src/veins/modules/mobility/traci/TraCIScenarioManager.h:1-221](), [src/veins/modules/mobility/traci/TraCICommandInterface.h:1-644](), [src/veins/modules/mobility/traci/TraCIConnection.cc:1-301]()

## Core Components

### TraCIScenarioManager

The `TraCIScenarioManager` serves as the central orchestrator for the TraCI co-simulation. It manages the entire lifecycle of the simulation including connection establishment, vehicle/traffic light creation, and data synchronization.

#### Key Responsibilities

| Responsibility | Methods | Description |
|---|---|---|
| Connection Management | `init_traci()`, `executeOneTimestep()` | Establishes and maintains connection to SUMO |
| Vehicle Lifecycle | `addModule()`, `deleteManagedModule()` | Creates/destroys OMNeT++ modules for SUMO vehicles |
| Subscription Management | `subscribeToVehicleVariables()`, `processVehicleSubscription()` | Manages data subscriptions from SUMO |
| Coordinate Transformation | `connection->traci2omnet()`, `connection->omnet2traci()` | Converts between coordinate systems |

#### Configuration Parameters

The `TraCIScenarioManager` accepts numerous configuration parameters defined in [src/veins/modules/mobility/traci/TraCIScenarioManager.ned:37-87]():

- `connectAt` - When to connect to TraCI server
- `updateInterval` - Time interval for position updates  
- `moduleType`/`moduleName` - OMNeT++ module types for vehicles
- `host`/`port` - TraCI server connection details
- `penetrationRate` - Percentage of equipped vehicles

Sources: [src/veins/modules/mobility/traci/TraCIScenarioManager.h:67-221](), [src/veins/modules/mobility/traci/TraCIScenarioManager.cc:245-302]()

### TraCICommandInterface

The `TraCICommandInterface` provides a high-level C++ API for interacting with SUMO through TraCI commands. It abstracts the low-level protocol details and provides type-safe methods for controlling simulation entities.

#### API Structure

```mermaid
graph LR
    COMMAND_IF["TraCICommandInterface"]
    
    VEHICLE_API["Vehicle API<br/>setSpeed()<br/>setRoute()<br/>getPosition()"]
    ROAD_API["Road API<br/>getCurrentTravelTime()<br/>getMeanSpeed()"]
    TLS_API["Trafficlight API<br/>setState()<br/>setPhase()<br/>getProgramDefinition()"]
    POLY_API["Polygon API<br/>getShape()<br/>setShape()"]
    
    COMMAND_IF --> VEHICLE_API
    COMMAND_IF --> ROAD_API
    COMMAND_IF --> TLS_API
    COMMAND_IF --> POLY_API
    
    VEHICLE_API -.->|"CMD_SET_VEHICLE_VARIABLE<br/>CMD_GET_VEHICLE_VARIABLE"| TRACI_CONNECTION["TraCIConnection"]
    ROAD_API -.->|"CMD_GET_EDGE_VARIABLE"| TRACI_CONNECTION
    TLS_API -.->|"CMD_SET_TL_VARIABLE<br/>CMD_GET_TL_VARIABLE"| TRACI_CONNECTION
    POLY_API -.->|"CMD_SET_POLYGON_VARIABLE<br/>CMD_GET_POLYGON_VARIABLE"| TRACI_CONNECTION
```

#### Vehicle Command Interface

The nested `Vehicle` class provides comprehensive control over individual vehicles:

```cpp
// Example usage from TraCICommandInterface
TraCICommandInterface::Vehicle vehicle = traci->vehicle("vehicleID");
vehicle.setSpeed(30.0);                    // Set speed in m/s
vehicle.changeRoute("newEdgeID", 100.0);   // Change route with travel time
vehicle.setColor(TraCIColor::fromTkColor("red"));  // Set display color
```

Sources: [src/veins/modules/mobility/traci/TraCICommandInterface.h:38-644](), [src/veins/modules/mobility/traci/TraCICommandInterface.cc:137-160]()

### TraCIConnection

The `TraCIConnection` handles low-level TCP socket communication with the SUMO TraCI server and manages coordinate transformations between the two simulation environments.

#### Communication Protocol

```mermaid
sequenceDiagram
    participant APP as "Application"
    participant CMD as "TraCICommandInterface"
    participant CONN as "TraCIConnection"
    participant SUMO as "SUMO TraCI Server"
    
    APP->>CMD: vehicle("car1").setSpeed(25.0)
    CMD->>CONN: query(CMD_SET_VEHICLE_VARIABLE, buffer)
    CONN->>CONN: makeTraCICommand(commandId, buffer)
    CONN->>SUMO: sendMessage(command)
    SUMO->>CONN: response
    CONN->>CONN: receiveMessage()
    CONN->>CMD: TraCIBuffer response
    CMD->>APP: success/failure
```

Sources: [src/veins/modules/mobility/traci/TraCIConnection.cc:153-177](), [src/veins/modules/mobility/traci/TraCIConnection.cc:227-264]()

## Vehicle Lifecycle Management

The TraCI system manages the complete lifecycle of vehicles as they enter and leave the SUMO simulation, automatically creating and destroying corresponding OMNeT++ modules.

### Vehicle Lifecycle Flow

```mermaid
graph TD
    SUMO_SPAWN["SUMO spawns vehicle"]
    DEPARTED_SUB["VAR_DEPARTED_VEHICLES_IDS<br/>subscription triggered"]
    PRE_INIT["preInitializeModule()<br/>TraCIMobility setup"]
    CREATE_MODULE["Create OMNeT++ module<br/>addModule()"]
    INIT_MODULE["callInitialize()<br/>Module initialization"]
    POSITION_SUB["Subscribe to vehicle<br/>variables (position, speed, etc.)"]
    
    UPDATE_LOOP["Position updates<br/>executeOneTimestep()"]
    UPDATE_MOBILITY["updateModulePosition()<br/>TraCIMobility.nextPosition()"]
    
    ARRIVED_SUB["VAR_ARRIVED_VEHICLES_IDS<br/>subscription triggered"]
    CLEANUP["deleteManagedModule()<br/>Unregister from ConnectionManager"]
    DESTROY["mod->deleteModule()"]
    
    SUMO_SPAWN --> DEPARTED_SUB
    DEPARTED_SUB --> PRE_INIT
    PRE_INIT --> CREATE_MODULE
    CREATE_MODULE --> INIT_MODULE
    INIT_MODULE --> POSITION_SUB
    POSITION_SUB --> UPDATE_LOOP
    
    UPDATE_LOOP --> UPDATE_MOBILITY
    UPDATE_MOBILITY --> UPDATE_LOOP
    
    UPDATE_LOOP --> ARRIVED_SUB
    ARRIVED_SUB --> CLEANUP
    CLEANUP --> DESTROY
```

### Module Creation Process

When SUMO spawns a new vehicle, the `TraCIScenarioManager` receives this information through a subscription and creates a corresponding OMNeT++ module:

```cpp
// Key steps in addModule() method
void TraCIScenarioManager::addModule(std::string nodeId, std::string type, 
                                   std::string name, std::string displayString,
                                   const Coord& position, std::string road_id, 
                                   double speed, Heading heading, VehicleSignalSet signals) {
    // Create OMNeT++ module instance
    cModuleType* nodeType = cModuleType::get(type.c_str());
    cModule* mod = nodeType->create(name.c_str(), parentmod, nodeVectorIndex);
    
    // Pre-initialize TraCIMobility with SUMO data
    preInitializeModule(mod, nodeId, position, road_id, speed, heading, signals);
    
    // Initialize the module
    mod->callInitialize();
    hosts[nodeId] = mod;
}
```

Sources: [src/veins/modules/mobility/traci/TraCIScenarioManager.cc:533-594](), [src/veins/modules/mobility/traci/TraCIScenarioManager.cc:608-635]()

## Subscription System

The TraCI integration uses SUMO's subscription mechanism to efficiently receive bulk updates about simulation state changes.

### Subscription Types

| Subscription | Variables | Purpose |
|---|---|---|
| Simulation Variables | `VAR_DEPARTED_VEHICLES_IDS`<br/>`VAR_ARRIVED_VEHICLES_IDS`<br/>`VAR_TIME` | Monitor vehicle lifecycle events |
| Vehicle Variables | `VAR_POSITION`<br/>`VAR_SPEED`<br/>`VAR_ANGLE`<br/>`VAR_ROAD_ID` | Track individual vehicle state |
| Traffic Light Variables | `TL_CURRENT_PHASE`<br/>`TL_CURRENT_PROGRAM`<br/>`TL_RED_YELLOW_GREEN_STATE` | Monitor traffic light state |

### Subscription Processing

```mermaid
graph LR
    TIMESTEP["executeOneTimestep()"]
    SUMO_STEP["CMD_SIMSTEP2 to SUMO"]
    RESPONSES["Receive subscription<br/>responses"]
    
    SIM_SUB["processSimSubscription()<br/>Vehicle arrivals/departures"]
    VEH_SUB["processVehicleSubscription()<br/>Position updates"]
    TLS_SUB["processTrafficLightSubscription()<br/>Signal state updates"]
    
    MODULE_OPS["Module Operations<br/>Create/Update/Destroy"]
    
    TIMESTEP --> SUMO_STEP
    SUMO_STEP --> RESPONSES
    RESPONSES --> SIM_SUB
    RESPONSES --> VEH_SUB
    RESPONSES --> TLS_SUB
    
    SIM_SUB --> MODULE_OPS
    VEH_SUB --> MODULE_OPS
    TLS_SUB --> MODULE_OPS
```

Sources: [src/veins/modules/mobility/traci/TraCIScenarioManager.cc:637-660](), [src/veins/modules/mobility/traci/TraCIScenarioManager.cc:662-687]()

## Coordinate Transformation

Since SUMO and OMNeT++ use different coordinate systems, the TraCI integration includes coordinate transformation functionality through the `TraCICoordinateTransformation` system.

### Transformation Process

The coordinate transformation handles:
- **SUMO coordinates**: Real-world geographic coordinates or arbitrary coordinate system
- **OMNeT++ coordinates**: Simulation playground coordinates with (0,0) origin
- **Margins**: Configurable margins around the network boundaries

```cpp
// Coordinate transformation usage
TraCICoord sumoCoord(100.0, 200.0);
Coord omnetCoord = connection->traci2omnet(sumoCoord);

// Reverse transformation  
Coord omnetPos(50.0, 75.0);
TraCICoord sumoPos = connection->omnet2traci(omnetPos);
```

Sources: [src/veins/modules/mobility/traci/TraCIConnection.cc:276-301](), [src/veins/modules/mobility/traci/TraCICommandInterface.cc:98-135]()

## Advanced Features

### Multi-Client Support

The TraCI system supports multi-client scenarios where multiple OMNeT++ instances can connect to the same SUMO server:

- **Execution Order**: Configurable client execution order via `order` parameter
- **Subscription Filtering**: `ignoreUnknownSubscriptionResults` to handle subscriptions from other clients

### Version Compatibility

The `TraCICommandInterface` handles multiple SUMO API versions through version-specific configuration:

```cpp
const std::map<uint32_t, TraCICommandInterface::VersionConfig> versionConfigs = {
    {21, {21, TYPE_DOUBLE, TYPE_POLYGON, VAR_TIME}}, // SUMO 1.19.0+
    {20, {20, TYPE_DOUBLE, TYPE_POLYGON, VAR_TIME}}, // SUMO 1.2.0+
    {19, {19, TYPE_DOUBLE, TYPE_POLYGON, VAR_TIME}}, // SUMO 1.1.0+
    // ... earlier versions
};
```

### Region of Interest (ROI)

The system supports limiting simulation to specific geographic regions:

- **Road-based ROI**: Specify specific road IDs
- **Rectangle-based ROI**: Define geographic bounding boxes
- **Dynamic behavior**: Vehicles are created/destroyed as they enter/leave ROI

Sources: [src/veins/modules/mobility/traci/TraCICommandInterface.cc:41-49](), [src/veins/modules/mobility/traci/TraCIScenarioManager.cc:276-280]()

## Configuration Examples

### Basic TraCI Setup

```ini
# Basic TraCIScenarioManager configuration
*.manager.updateInterval = 1s
*.manager.host = "localhost" 
*.manager.port = 9999
*.manager.moduleType = "org.car2x.veins.nodes.Car"
*.manager.moduleName = "node"
*.manager.autoShutdown = true
```

### Advanced Configuration

```ini
# Advanced configuration with ROI and traffic lights
*.manager.roiRoads = "highway1 highway2"
*.manager.penetrationRate = 0.8
*.manager.trafficLightModuleType = "org.car2x.veins.nodes.TrafficLight"
*.manager.trafficLightFilter = "tls1 tls2 tls3"
*.manager.ignoreGuiCommands = true
```

Sources: [examples/veins/omnetpp.ini:39-85](), [subprojects/veins_testsims/sim/veins_testsims/traci/omnetpp.ini:43-58]()

---

# Page: Wireless Communication Stack

# Wireless Communication Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/veins/base/modules/BaseMobility.ned](src/veins/base/modules/BaseMobility.ned)
- [src/veins/base/phyLayer/AnalogueModel.h](src/veins/base/phyLayer/AnalogueModel.h)
- [src/veins/base/phyLayer/BasePhyLayer.cc](src/veins/base/phyLayer/BasePhyLayer.cc)
- [src/veins/base/phyLayer/BasePhyLayer.h](src/veins/base/phyLayer/BasePhyLayer.h)
- [src/veins/base/phyLayer/BasePhyLayer.ned](src/veins/base/phyLayer/BasePhyLayer.ned)
- [src/veins/base/phyLayer/DeciderToPhyInterface.h](src/veins/base/phyLayer/DeciderToPhyInterface.h)
- [src/veins/base/phyLayer/IWirelessPhy.ned](src/veins/base/phyLayer/IWirelessPhy.ned)
- [src/veins/base/phyLayer/MacToPhyInterface.h](src/veins/base/phyLayer/MacToPhyInterface.h)
- [src/veins/base/toolbox/Signal.cc](src/veins/base/toolbox/Signal.cc)
- [src/veins/base/toolbox/Signal.h](src/veins/base/toolbox/Signal.h)
- [src/veins/base/toolbox/SignalUtils.cc](src/veins/base/toolbox/SignalUtils.cc)
- [src/veins/base/toolbox/SignalUtils.h](src/veins/base/toolbox/SignalUtils.h)
- [src/veins/base/toolbox/Spectrum.cc](src/veins/base/toolbox/Spectrum.cc)
- [src/veins/base/toolbox/Spectrum.h](src/veins/base/toolbox/Spectrum.h)
- [src/veins/modules/analogueModel/BreakpointPathlossModel.cc](src/veins/modules/analogueModel/BreakpointPathlossModel.cc)
- [src/veins/modules/analogueModel/BreakpointPathlossModel.h](src/veins/modules/analogueModel/BreakpointPathlossModel.h)
- [src/veins/modules/analogueModel/NakagamiFading.cc](src/veins/modules/analogueModel/NakagamiFading.cc)
- [src/veins/modules/analogueModel/NakagamiFading.h](src/veins/modules/analogueModel/NakagamiFading.h)
- [src/veins/modules/analogueModel/PERModel.cc](src/veins/modules/analogueModel/PERModel.cc)
- [src/veins/modules/analogueModel/PERModel.h](src/veins/modules/analogueModel/PERModel.h)
- [src/veins/modules/analogueModel/SimpleObstacleShadowing.cc](src/veins/modules/analogueModel/SimpleObstacleShadowing.cc)
- [src/veins/modules/analogueModel/SimpleObstacleShadowing.h](src/veins/modules/analogueModel/SimpleObstacleShadowing.h)
- [src/veins/modules/analogueModel/SimplePathlossModel.cc](src/veins/modules/analogueModel/SimplePathlossModel.cc)
- [src/veins/modules/analogueModel/SimplePathlossModel.h](src/veins/modules/analogueModel/SimplePathlossModel.h)
- [src/veins/modules/analogueModel/TwoRayInterferenceModel.cc](src/veins/modules/analogueModel/TwoRayInterferenceModel.cc)
- [src/veins/modules/analogueModel/TwoRayInterferenceModel.h](src/veins/modules/analogueModel/TwoRayInterferenceModel.h)
- [src/veins/modules/analogueModel/VehicleObstacleShadowing.cc](src/veins/modules/analogueModel/VehicleObstacleShadowing.cc)
- [src/veins/modules/analogueModel/VehicleObstacleShadowing.h](src/veins/modules/analogueModel/VehicleObstacleShadowing.h)
- [src/veins/modules/mac/ieee80211p/Mac1609_4.cc](src/veins/modules/mac/ieee80211p/Mac1609_4.cc)
- [src/veins/modules/mac/ieee80211p/Mac1609_4.h](src/veins/modules/mac/ieee80211p/Mac1609_4.h)
- [src/veins/modules/mac/ieee80211p/Mac1609_4.ned](src/veins/modules/mac/ieee80211p/Mac1609_4.ned)
- [src/veins/modules/mac/ieee80211p/Mac80211pToPhy11pInterface.h](src/veins/modules/mac/ieee80211p/Mac80211pToPhy11pInterface.h)
- [src/veins/modules/messages/AckTimeOutMessage.msg](src/veins/modules/messages/AckTimeOutMessage.msg)
- [src/veins/modules/phy/Decider80211p.cc](src/veins/modules/phy/Decider80211p.cc)
- [src/veins/modules/phy/Decider80211p.h](src/veins/modules/phy/Decider80211p.h)
- [src/veins/modules/phy/PhyLayer80211p.cc](src/veins/modules/phy/PhyLayer80211p.cc)
- [src/veins/modules/phy/PhyLayer80211p.h](src/veins/modules/phy/PhyLayer80211p.h)
- [src/veins/modules/phy/PhyLayer80211p.ned](src/veins/modules/phy/PhyLayer80211p.ned)
- [subprojects/veins_catch/src/SignalRepresentation.cc](subprojects/veins_catch/src/SignalRepresentation.cc)

</details>



The wireless communication stack in Veins implements the IEEE 802.11p standard for vehicular networks. This document covers the MAC and PHY layer implementations, signal processing pipeline, and analogue models that simulate wireless propagation effects. For information about application layer protocols, see page [5.1](#5.1). For INET framework integration with alternative network stacks, see page [4.1](#4.1).

## Architecture Overview

The wireless communication stack consists of several layered components that handle frame transmission, reception, and signal processing according to the IEEE 802.11p standard.

```mermaid
graph TB
    subgraph "Application Layer Interface"
        APP["BaseWaveApplLayer"]
        INET_APP["VeinsInetApplications"]
    end
    
    subgraph "MAC Layer - IEEE 802.11p"
        MAC["Mac1609_4"]
        
        subgraph "EDCA Subsystem"
            CCH_EDCA["EDCA[ChannelType::control]"]
            SCH_EDCA["EDCA[ChannelType::service]"]
            
            subgraph "Access Categories"
                AC_VO["AC_VO (Voice)"]
                AC_VI["AC_VI (Video)"]
                AC_BE["AC_BE (Best Effort)"]
                AC_BK["AC_BK (Background)"]
            end
        end
        
        CHAN_SWITCH["Channel Switching\nCCH ↔ SCH"]
    end
    
    subgraph "PHY Layer"
        PHY_80211P["PhyLayer80211p"]
        BASE_PHY["BasePhyLayer"]
        DECIDER["Decider80211p"]
    end
    
    subgraph "Signal Processing"
        SIGNAL["Signal"]
        SPECTRUM["Spectrum"]
        ANALOGUES["AnalogueModelList"]
    end
    
    subgraph "Propagation Models"
        PATH_LOSS["SimplePathlossModel"]
        OBSTACLES["SimpleObstacleShadowing"]
        FADING["NakagamiFading"]
        VEHICLE_OBS["VehicleObstacleShadowing"]
    end
    
    APP --> MAC
    INET_APP --> MAC
    MAC --> CCH_EDCA
    MAC --> SCH_EDCA
    CCH_EDCA --> AC_VO
    CCH_EDCA --> AC_VI
    CCH_EDCA --> AC_BE
    CCH_EDCA --> AC_BK
    MAC --> CHAN_SWITCH
    MAC --> PHY_80211P
    PHY_80211P --> BASE_PHY
    BASE_PHY --> DECIDER
    BASE_PHY --> SIGNAL
    SIGNAL --> SPECTRUM
    BASE_PHY --> ANALOGUES
    ANALOGUES --> PATH_LOSS
    ANALOGUES --> OBSTACLES
    ANALOGUES --> FADING
    ANALOGUES --> VEHICLE_OBS
```

Sources: [src/veins/modules/mac/ieee80211p/Mac1609_4.h:68-321](), [src/veins/base/phyLayer/BasePhyLayer.h:90-400](), [src/veins/modules/phy/PhyLayer80211p.h:47-181]()

## MAC Layer Implementation

The `Mac1609_4` class implements IEEE 802.11p MAC functionality with Enhanced Distributed Channel Access (EDCA) and channel switching capabilities.

### EDCA Queue Management

```mermaid
graph TB
    subgraph "Mac1609_4::EDCA System"
        EDCA_CTRL["EDCA Controller"]
        
        subgraph "Channel Types"
            CCH["Control Channel (CCH)"]
            SCH["Service Channel (SCH)"]
        end
        
        subgraph "Per-Channel Queues"
            subgraph "CCH Queues"
                CCH_VO["EDCAQueue AC_VO\n(aifsn=2, cw=7-15)"]
                CCH_VI["EDCAQueue AC_VI\n(aifsn=3, cw=15-31)"]
                CCH_BE["EDCAQueue AC_BE\n(aifsn=6, cw=31-1023)"]
                CCH_BK["EDCAQueue AC_BK\n(aifsn=9, cw=31-1023)"]
            end
            
            subgraph "SCH Queues"
                SCH_VO["EDCAQueue AC_VO\n(aifsn=2, cw=7-15)"]
                SCH_VI["EDCAQueue AC_VI\n(aifsn=3, cw=15-31)"]
                SCH_BE["EDCAQueue AC_BE\n(aifsn=6, cw=31-1023)"]
                SCH_BK["EDCAQueue AC_BK\n(aifsn=9, cw=31-1023)"]
            end
        end
        
        TIMER["nextMacEvent Timer"]
    end
    
    EDCA_CTRL --> CCH
    EDCA_CTRL --> SCH
    CCH --> CCH_VO
    CCH --> CCH_VI  
    CCH --> CCH_BE
    CCH --> CCH_BK
    SCH --> SCH_VO
    SCH --> SCH_VI
    SCH --> SCH_BE
    SCH --> SCH_BK
    EDCA_CTRL --> TIMER
```

The EDCA implementation creates separate queue systems for control and service channels, each with four access categories prioritized by different AIFSN (Arbitration Inter-Frame Space Number) and contention window parameters.

Sources: [src/veins/modules/mac/ieee80211p/Mac1609_4.cc:75-89](), [src/veins/modules/mac/ieee80211p/Mac1609_4.h:90-142]()

### Channel Switching Mechanism

```mermaid
sequenceDiagram
    participant APP as "Application"
    participant MAC as "Mac1609_4" 
    participant PHY as "PhyLayer80211p"
    participant TIMER as "nextChannelSwitch"
    
    Note over MAC: Initialize with random offset
    MAC->>TIMER: Schedule first switch + syncOffset
    
    loop Every SWITCHING_INTERVAL_11P (50ms)
        TIMER->>MAC: nextChannelSwitch message
        
        alt Current: CCH
            MAC->>MAC: setActiveChannel(ChannelType::service)
            MAC->>PHY: changeListeningChannel(mySCH)
            Note over MAC: Switch to SCH for service traffic
        else Current: SCH
            MAC->>MAC: setActiveChannel(ChannelType::control)
            MAC->>PHY: changeListeningChannel(Channel::cch)
            Note over MAC: Switch to CCH for safety messages
        end
        
        MAC->>TIMER: Schedule next switch in 50ms
    end
```

Sources: [src/veins/modules/mac/ieee80211p/Mac1609_4.cc:175-196](), [src/veins/modules/mac/ieee80211p/Mac1609_4.cc:119-140]()

## Physical Layer Architecture

The physical layer consists of the generic `BasePhyLayer` extended by the 802.11p-specific `PhyLayer80211p` implementation.

### PHY Layer Class Hierarchy

```mermaid
graph TB
    subgraph "PHY Layer Implementation"
        CHANNEL_ACCESS["ChannelAccess"]
        DECIDER_INTERFACE["DeciderToPhyInterface"]
        MAC_INTERFACE["MacToPhyInterface"]
        
        BASE_PHY["BasePhyLayer"]
        PHY_80211P["PhyLayer80211p"]
        
        RADIO["Radio"]
        DECIDER_80211P["Decider80211p"]
        ANTENNA["Antenna"]
    end
    
    CHANNEL_ACCESS --> BASE_PHY
    DECIDER_INTERFACE --> BASE_PHY
    MAC_INTERFACE --> BASE_PHY
    BASE_PHY --> PHY_80211P
    
    BASE_PHY --> RADIO
    BASE_PHY --> ANTENNA
    PHY_80211P --> DECIDER_80211P
```

Sources: [src/veins/base/phyLayer/BasePhyLayer.h:90](), [src/veins/modules/phy/PhyLayer80211p.h:47]()

### Signal Creation and Processing

```mermaid
graph LR
    subgraph "Signal Creation (TX)"
        MAC_PKT["MacPacket + ControlInfo"]
        AIRFRAME["AirFrame11p"]
        SIGNAL_CREATE["attachSignal()"]
        SPECTRUM_DEF["Spectrum Definition"]
        SIGNAL_OBJ["Signal Object"]
    end
    
    subgraph "Signal Processing (RX)"  
        RX_SIGNAL["Received Signal"]
        FILTER["filterSignal()"]
        ANALOGUE_MODELS["AnalogueModels"]
        DECIDER_PROC["Decider Processing"]
        RESULT["DeciderResult80211"]
    end
    
    MAC_PKT --> AIRFRAME
    AIRFRAME --> SIGNAL_CREATE
    SPECTRUM_DEF --> SIGNAL_CREATE
    SIGNAL_CREATE --> SIGNAL_OBJ
    
    RX_SIGNAL --> FILTER
    FILTER --> ANALOGUE_MODELS
    ANALOGUE_MODELS --> DECIDER_PROC
    DECIDER_PROC --> RESULT
```

Sources: [src/veins/modules/phy/PhyLayer80211p.cc:318-336](), [src/veins/base/phyLayer/BasePhyLayer.cc:644-679]()

## Signal Representation System

The signal representation uses `Spectrum` and `Signal` classes to model frequency-domain signal characteristics.

### Spectrum and Signal Relationship

```mermaid
graph TB
    subgraph "Spectrum Definition"
        FREQ_LIST["IEEE80211ChannelFrequencies"]
        SPECTRUM_FREQS["Spectrum::Frequencies\n{f1-5MHz, f1, f1+5MHz, ...}"]
        SPECTRUM["Spectrum Object"]
    end
    
    subgraph "Signal Power Distribution"
        SIGNAL["Signal Object"]
        VALUES["Power Values Array\n[freq_index] = power_mW"]
        DATA_RANGE["Data Frequency Range\ndataOffset to dataEnd"]
        CENTER_FREQ["Center Frequency Index"]
    end
    
    subgraph "Signal Operations"
        ARITHMETIC["Arithmetic Operations\n+, -, *, /"]
        ANALOGUES["AnalogueModel::filterSignal()"]
        THRESHOLD["Threshold Comparisons"]
    end
    
    FREQ_LIST --> SPECTRUM_FREQS
    SPECTRUM_FREQS --> SPECTRUM
    SPECTRUM --> SIGNAL
    SIGNAL --> VALUES
    SIGNAL --> DATA_RANGE
    SIGNAL --> CENTER_FREQ
    
    SIGNAL --> ARITHMETIC
    SIGNAL --> ANALOGUES
    SIGNAL --> THRESHOLD
```

Sources: [src/veins/base/toolbox/Spectrum.h:38-62](), [src/veins/base/toolbox/Signal.h:44-518](), [src/veins/modules/phy/PhyLayer80211p.cc:58-65]()

## Analogue Models Pipeline

Analogue models simulate physical propagation effects by filtering signal power levels across frequencies.

### Model Application Architecture

```mermaid
graph TB
    subgraph "BasePhyLayer::filterSignal()"
        RECEIVE["Signal Reception"]
        ANTENNA_GAIN["Antenna Gain Calculation"]
        IMMEDIATE["Immediate Models"]
        THRESHOLD["Thresholding Models"]
    end
    
    subgraph "Immediate Application"
        PATHLOSS["SimplePathlossModel"]
        FADING["NakagamiFading"]
        TWO_RAY["TwoRayInterferenceModel"]
    end
    
    subgraph "Lazy Application"
        OBSTACLE["SimpleObstacleShadowing"]
        VEHICLE_OBS["VehicleObstacleShadowing"]
        PER["PERModel"]
    end
    
    subgraph "Signal Processing"
        CCA_CHECK["CCA Threshold Check"]
        SINR_CALC["SINR Calculation"]
        DECODING["Frame Decoding"]
    end
    
    RECEIVE --> ANTENNA_GAIN
    ANTENNA_GAIN --> IMMEDIATE
    ANTENNA_GAIN --> THRESHOLD
    
    IMMEDIATE --> PATHLOSS
    IMMEDIATE --> FADING
    IMMEDIATE --> TWO_RAY
    
    THRESHOLD --> OBSTACLE
    THRESHOLD --> VEHICLE_OBS
    THRESHOLD --> PER
    
    PATHLOSS --> CCA_CHECK
    FADING --> CCA_CHECK
    TWO_RAY --> CCA_CHECK
    
    CCA_CHECK --> SINR_CALC
    SINR_CALC --> DECODING
```

Sources: [src/veins/base/phyLayer/BasePhyLayer.cc:671-678](), [src/veins/base/toolbox/Signal.cc:184-194](), [src/veins/modules/phy/PhyLayer80211p.cc:69-94]()

### Key Analogue Model Implementations

| Model Class | Purpose | Key Parameters |
|-------------|---------|----------------|
| `SimplePathlossModel` | Basic distance-based attenuation | `alpha` (path loss exponent) |
| `BreakpointPathlossModel` | Two-slope path loss model | `alpha1`, `alpha2`, `breakpointDistance` |
| `SimpleObstacleShadowing` | Building/obstacle shadowing | ObstacleControl reference |
| `VehicleObstacleShadowing` | Vehicle-based shadowing | VehicleObstacleControl reference |
| `NakagamiFading` | Nakagami-m fading model | `m` parameter, distance-based |
| `TwoRayInterferenceModel` | Ground reflection effects | `dielectricConstant` |

Sources: [src/veins/modules/analogueModel/SimplePathlossModel.cc:33-58](), [src/veins/modules/analogueModel/SimpleObstacleShadowing.cc:29-47](), [src/veins/modules/analogueModel/NakagamiFading.cc:31-67]()

## Message Flow and Interfaces

### MAC to PHY Interface

```mermaid
sequenceDiagram
    participant MAC as "Mac1609_4"
    participant PHY as "PhyLayer80211p"
    participant DECIDER as "Decider80211p"
    participant CHANNEL as "Radio Channel"
    
    Note over MAC,CHANNEL: Transmission Flow
    MAC->>PHY: handleUpperMessage(frame + MacToPhyControlInfo11p)
    PHY->>PHY: encapsMsg() creates AirFrame11p
    PHY->>PHY: attachSignal() with spectrum/power
    PHY->>CHANNEL: sendMessageDown(airFrame)
    
    Note over MAC,CHANNEL: Reception Flow  
    CHANNEL->>PHY: handleAirFrame(airFrame)
    PHY->>PHY: filterSignal() applies AnalogueModels
    PHY->>DECIDER: processSignal(airFrame)
    DECIDER->>DECIDER: checkIfSignalOk() computes SINR
    DECIDER->>PHY: sendUp(airFrame, result)
    PHY->>MAC: handleLowerMsg(macPacket + PhyToMacControlInfo)
```

Sources: [src/veins/base/phyLayer/BasePhyLayer.cc:511-544](), [src/veins/modules/phy/Decider80211p.cc:42-94](), [src/veins/modules/mac/ieee80211p/Mac1609_4.cc:564-624]()

---

# Page: IEEE 802.11p MAC Layer

# IEEE 802.11p MAC Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/veins/base/modules/BaseMobility.ned](src/veins/base/modules/BaseMobility.ned)
- [src/veins/base/phyLayer/BasePhyLayer.cc](src/veins/base/phyLayer/BasePhyLayer.cc)
- [src/veins/base/phyLayer/BasePhyLayer.h](src/veins/base/phyLayer/BasePhyLayer.h)
- [src/veins/base/phyLayer/BasePhyLayer.ned](src/veins/base/phyLayer/BasePhyLayer.ned)
- [src/veins/base/phyLayer/DeciderToPhyInterface.h](src/veins/base/phyLayer/DeciderToPhyInterface.h)
- [src/veins/base/phyLayer/IWirelessPhy.ned](src/veins/base/phyLayer/IWirelessPhy.ned)
- [src/veins/base/phyLayer/MacToPhyInterface.h](src/veins/base/phyLayer/MacToPhyInterface.h)
- [src/veins/modules/mac/ieee80211p/Mac1609_4.cc](src/veins/modules/mac/ieee80211p/Mac1609_4.cc)
- [src/veins/modules/mac/ieee80211p/Mac1609_4.h](src/veins/modules/mac/ieee80211p/Mac1609_4.h)
- [src/veins/modules/mac/ieee80211p/Mac1609_4.ned](src/veins/modules/mac/ieee80211p/Mac1609_4.ned)
- [src/veins/modules/mac/ieee80211p/Mac80211pToPhy11pInterface.h](src/veins/modules/mac/ieee80211p/Mac80211pToPhy11pInterface.h)
- [src/veins/modules/messages/AckTimeOutMessage.msg](src/veins/modules/messages/AckTimeOutMessage.msg)
- [src/veins/modules/phy/Decider80211p.cc](src/veins/modules/phy/Decider80211p.cc)
- [src/veins/modules/phy/Decider80211p.h](src/veins/modules/phy/Decider80211p.h)
- [src/veins/modules/phy/PhyLayer80211p.cc](src/veins/modules/phy/PhyLayer80211p.cc)
- [src/veins/modules/phy/PhyLayer80211p.h](src/veins/modules/phy/PhyLayer80211p.h)
- [src/veins/modules/phy/PhyLayer80211p.ned](src/veins/modules/phy/PhyLayer80211p.ned)

</details>



## Purpose and Scope

This document covers the IEEE 802.11p Medium Access Control (MAC) layer implementation in Veins, specifically the `Mac1609_4` class and its associated components. The MAC layer handles frame queuing, channel access coordination, Enhanced Distributed Channel Access (EDCA), and channel switching between Control Channel (CCH) and Service Channels (SCH). For information about the physical layer signal processing, see [3.2.2](#3.2.2).

## Architecture Overview

The IEEE 802.11p MAC layer is implemented by the `Mac1609_4` class, which provides IEEE 1609.4 compliant channel switching and EDCA-based medium access control. The MAC layer sits between application layers and the PHY layer, managing frame transmission and reception according to the IEEE 802.11p standard.

```mermaid
graph TB
    subgraph "Application Layer"
        APP["BaseWaveApplLayer<br/>Applications"]
    end
    
    subgraph "Mac1609_4 Core"
        MAC_CTRL["Mac1609_4<br/>Controller"]
        
        subgraph "EDCA Systems"
            CCH_EDCA["EDCA[ChannelType::control]<br/>CCH Management"]
            SCH_EDCA["EDCA[ChannelType::service]<br/>SCH Management"]
        end
        
        subgraph "Channel Management"
            CHAN_SWITCH["Channel Switching<br/>nextChannelSwitch"]
            GUARD["Guard Interval<br/>Management"]
        end
        
        subgraph "Frame Processing"
            QUEUE_MGR["Frame Queuing<br/>queuePacket()"]
            TX_MGR["Transmission Control<br/>initiateTransmit()"]
            ACK_MGR["Acknowledgment<br/>Handling"]
        end
    end
    
    subgraph "PHY Layer Interface"
        PHY_IF["Mac80211pToPhy11pInterface<br/>phy11p"]
        PHY["PhyLayer80211p"]
    end
    
    APP -->|"BaseFrame1609_4"| MAC_CTRL
    MAC_CTRL -->|"Queue Management"| CCH_EDCA
    MAC_CTRL -->|"Queue Management"| SCH_EDCA
    MAC_CTRL -->|"Timer Events"| CHAN_SWITCH
    CCH_EDCA -->|"Frame Transmission"| TX_MGR
    SCH_EDCA -->|"Frame Transmission"| TX_MGR
    CHAN_SWITCH -->|"Channel Control"| GUARD
    MAC_CTRL -->|"Mac80211Pkt"| PHY_IF
    PHY_IF -->|"AirFrame"| PHY
    
    classDef app fill:#f9f9f9
    classDef mac fill:#e1f5fe
    classDef phy fill:#fff3e0
    
    class APP app
    class MAC_CTRL,CCH_EDCA,SCH_EDCA,CHAN_SWITCH,GUARD,QUEUE_MGR,TX_MGR,ACK_MGR mac
    class PHY_IF,PHY phy
```

**Sources:** [src/veins/modules/mac/ieee80211p/Mac1609_4.h:68-321](), [src/veins/modules/mac/ieee80211p/Mac1609_4.cc:44-161]()

## EDCA Queue System

The Enhanced Distributed Channel Access (EDCA) system manages four priority-based access categories, each with its own queue and contention parameters. Each channel type (CCH and SCH) maintains its own EDCA instance.

```mermaid
graph TB
    subgraph "EDCA Class Structure"
        EDCA["EDCA"]
        
        subgraph "Access Category Queues"
            AC_VO["EDCAQueue AC_VO<br/>Priority: 3 (Voice)<br/>aifsn=2, cwMin=7, cwMax=15"]
            AC_VI["EDCAQueue AC_VI<br/>Priority: 2 (Video)<br/>aifsn=3, cwMin=15, cwMax=31"]
            AC_BE["EDCAQueue AC_BE<br/>Priority: 1 (Best Effort)<br/>aifsn=6, cwMin=31, cwMax=1023"]
            AC_BK["EDCAQueue AC_BK<br/>Priority: 0 (Background)<br/>aifsn=9, cwMin=31, cwMax=1023"]
        end
        
        subgraph "Queue Management Functions"
            QUEUE_PKT["queuePacket()<br/>Add frames to AC queue"]
            START_CONT["startContent()<br/>Begin contention process"]
            INIT_TX["initiateTransmit()<br/>Select frame for transmission"]
            POST_TX["postTransmit()<br/>Handle post-transmission"]
        end
    end
    
    subgraph "Frame Flow"
        FRAME_IN["BaseFrame1609_4<br/>from Application"]
        MAP_PRIO["mapUserPriority()<br/>Map to AC"]
        BACKOFF["Backoff Process<br/>currentBackoff"]
        TX_OUT["Frame Transmission<br/>to PHY"]
    end
    
    FRAME_IN --> MAP_PRIO
    MAP_PRIO --> QUEUE_PKT
    QUEUE_PKT --> AC_VO
    QUEUE_PKT --> AC_VI
    QUEUE_PKT --> AC_BE
    QUEUE_PKT --> AC_BK
    
    START_CONT --> BACKOFF
    BACKOFF --> INIT_TX
    INIT_TX --> TX_OUT
    TX_OUT --> POST_TX
    
    classDef queue fill:#e8f5e8
    classDef mgmt fill:#f3e5f5
    classDef flow fill:#fff3e0
    
    class AC_VO,AC_VI,AC_BE,AC_BK queue
    class QUEUE_PKT,START_CONT,INIT_TX,POST_TX mgmt
    class FRAME_IN,MAP_PRIO,BACKOFF,TX_OUT flow
```

**Sources:** [src/veins/modules/mac/ieee80211p/Mac1609_4.h:90-142](), [src/veins/modules/mac/ieee80211p/Mac1609_4.cc:75-89](), [src/veins/modules/mac/ieee80211p/Mac1609_4.cc:648-673]()

## Channel Switching and State Management

The MAC layer implements IEEE 1609.4 channel switching between the Control Channel (CCH) and Service Channels (SCH) with configurable switching intervals and guard periods.

```mermaid
stateDiagram-v2
    [*] --> INIT: "initialize()"
    
    INIT --> CCH_ACTIVE: "useSCH=false OR<br/>even time slot"
    INIT --> SCH_ACTIVE: "useSCH=true AND<br/>odd time slot"
    
    state CCH_ACTIVE {
        [*] --> CCH_LISTENING: "setActiveChannel(ChannelType::control)"
        CCH_LISTENING --> CCH_GUARD: "SWITCHING_INTERVAL_11P expires"
        CCH_GUARD --> CCH_TRANSMIT: "guardActive()=false"
        CCH_TRANSMIT --> CCH_LISTENING: "frame transmission complete"
    }
    
    state SCH_ACTIVE {
        [*] --> SCH_LISTENING: "setActiveChannel(ChannelType::service)"
        SCH_LISTENING --> SCH_GUARD: "SWITCHING_INTERVAL_11P expires"
        SCH_GUARD --> SCH_TRANSMIT: "guardActive()=false"
        SCH_TRANSMIT --> SCH_LISTENING: "frame transmission complete"
    }
    
    CCH_ACTIVE --> SCH_ACTIVE: "nextChannelSwitch<br/>channelBusySelf(false)<br/>phy11p->changeListeningChannel(mySCH)"
    SCH_ACTIVE --> CCH_ACTIVE: "nextChannelSwitch<br/>channelBusySelf(false)<br/>phy11p->changeListeningChannel(Channel::cch)"
    
    note right of CCH_ACTIVE: "Control Channel<br/>50ms intervals"
    note left of SCH_ACTIVE: "Service Channel<br/>50ms intervals"
```

**Sources:** [src/veins/modules/mac/ieee80211p/Mac1609_4.cc:119-141](), [src/veins/modules/mac/ieee80211p/Mac1609_4.cc:175-197](), [src/veins/modules/mac/ieee80211p/Mac1609_4.cc:496-521]()

## Frame Processing and Transmission Flow

The MAC layer processes frames from upper layers through a multi-stage pipeline involving queuing, contention, and transmission phases.

```mermaid
sequenceDiagram
    participant APP as "Application Layer"
    participant MAC as "Mac1609_4"
    participant EDCA as "EDCA System"
    participant PHY as "PhyLayer80211p"
    
    APP->>MAC: "handleUpperMsg(BaseFrame1609_4)"
    MAC->>MAC: "mapUserPriority() -> t_access_category"
    MAC->>EDCA: "queuePacket(ac, frame)"
    
    alt Channel Idle and Queue Head
        MAC->>EDCA: "startContent(lastIdle, guardActive())"
        EDCA->>EDCA: "Calculate backoff time"
        EDCA-->>MAC: "Return next event time"
        MAC->>MAC: "scheduleAt(nextEvent, nextMacEvent)"
    end
    
    Note over MAC: "nextMacEvent triggered"
    MAC->>EDCA: "initiateTransmit(lastIdle)"
    EDCA->>EDCA: "Select highest priority frame"
    EDCA-->>MAC: "Return BaseFrame1609_4"
    
    MAC->>MAC: "Create Mac80211Pkt, encapsulate frame"
    MAC->>PHY: "sendFrame(mac, delay, channel, mcs, txPower)"
    PHY-->>MAC: "TX_OVER control message"
    
    alt Unicast with ACKs
        MAC->>MAC: "Schedule ack timeout"
        PHY-->>MAC: "Receive ACK or timeout"
        MAC->>EDCA: "postTransmit() - complete or retry"
    else Broadcast
        MAC->>EDCA: "postTransmit() - immediate completion"
    end
```

**Sources:** [src/veins/modules/mac/ieee80211p/Mac1609_4.cc:280-344](), [src/veins/modules/mac/ieee80211p/Mac1609_4.cc:675-715](), [src/veins/modules/mac/ieee80211p/Mac1609_4.cc:834-855]()

## Configuration Parameters

The MAC layer supports extensive configuration through NED parameters that control transmission behavior, channel access, and protocol compliance.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `useServiceChannel` | bool | true | Enable CCH/SCH channel switching |
| `serviceChannel` | int | 1 | Service channel number (1-4) |
| `bitrate` | int | 6 Mbps | Default transmission bit rate |
| `txPower` | double | - | Transmission power in mW |
| `queueSize` | int | 0 | Maximum EDCA queue size (0=unlimited) |
| `syncOffset` | double | 0.0003s | Maximum synchronization offset |
| `useAcks` | bool | false | Enable unicast acknowledgments |
| `dot11ShortRetryLimit` | int | 7 | Short frame retry limit |
| `dot11LongRetryLimit` | int | 4 | Long frame retry limit |
| `frameErrorRate` | double | 0 | Artificial frame error rate for testing |

**Sources:** [src/veins/modules/mac/ieee80211p/Mac1609_4.ned:39-72](), [src/veins/modules/mac/ieee80211p/Mac1609_4.cc:55-66]()

## Interface Integration

The MAC layer interfaces with both upper application layers and the lower PHY layer through well-defined interfaces and message passing mechanisms.

```mermaid
graph LR
    subgraph "Upper Layer Interface"
        APP_IF["DemoBaseApplLayerToMac1609_4Interface"]
        FRAME_UP["BaseFrame1609_4 messages"]
        CTRL_UP["Control messages"]
    end
    
    subgraph "Mac1609_4 Core"
        HANDLER["Message Handlers"]
        STATE["State Management"]
    end
    
    subgraph "Lower Layer Interface"
        PHY_IF["Mac80211pToPhy11pInterface"]
        FRAME_DOWN["Mac80211Pkt messages"]
        CTRL_DOWN["Control messages<br/>(CHANNEL_IDLE/BUSY, TX_OVER)"]
    end
    
    APP_IF -->|"handleUpperMsg()"| HANDLER
    FRAME_UP -->|"handleUpperMsg()"| HANDLER
    CTRL_UP -->|"handleUpperControl()"| HANDLER
    
    HANDLER -->|"Frame Processing"| STATE
    STATE -->|"Channel Management"| PHY_IF
    
    HANDLER -->|"sendFrame()"| PHY_IF
    PHY_IF -->|"AirFrame transmission"| FRAME_DOWN
    PHY_IF -->|"Status updates"| CTRL_DOWN
    
    classDef interface fill:#e3f2fd
    classDef core fill:#f3e5f5
    classDef messages fill:#e8f5e8
    
    class APP_IF,PHY_IF interface
    class HANDLER,STATE core
    class FRAME_UP,CTRL_UP,FRAME_DOWN,CTRL_DOWN messages
```

**Sources:** [src/veins/modules/mac/ieee80211p/Mac1609_4.h:33](), [src/veins/modules/mac/ieee80211p/Mac80211pToPhy11pInterface.h:40-54](), [src/veins/modules/mac/ieee80211p/Mac1609_4.cc:346-418]()

---

# Page: Physical Layer and Signal Processing

# Physical Layer and Signal Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/veins/base/modules/BaseMobility.ned](src/veins/base/modules/BaseMobility.ned)
- [src/veins/base/phyLayer/AnalogueModel.h](src/veins/base/phyLayer/AnalogueModel.h)
- [src/veins/base/phyLayer/BasePhyLayer.cc](src/veins/base/phyLayer/BasePhyLayer.cc)
- [src/veins/base/phyLayer/BasePhyLayer.h](src/veins/base/phyLayer/BasePhyLayer.h)
- [src/veins/base/phyLayer/BasePhyLayer.ned](src/veins/base/phyLayer/BasePhyLayer.ned)
- [src/veins/base/phyLayer/DeciderToPhyInterface.h](src/veins/base/phyLayer/DeciderToPhyInterface.h)
- [src/veins/base/phyLayer/IWirelessPhy.ned](src/veins/base/phyLayer/IWirelessPhy.ned)
- [src/veins/base/phyLayer/MacToPhyInterface.h](src/veins/base/phyLayer/MacToPhyInterface.h)
- [src/veins/base/toolbox/Signal.cc](src/veins/base/toolbox/Signal.cc)
- [src/veins/base/toolbox/Signal.h](src/veins/base/toolbox/Signal.h)
- [src/veins/base/toolbox/SignalUtils.cc](src/veins/base/toolbox/SignalUtils.cc)
- [src/veins/base/toolbox/SignalUtils.h](src/veins/base/toolbox/SignalUtils.h)
- [src/veins/base/toolbox/Spectrum.cc](src/veins/base/toolbox/Spectrum.cc)
- [src/veins/base/toolbox/Spectrum.h](src/veins/base/toolbox/Spectrum.h)
- [src/veins/modules/analogueModel/BreakpointPathlossModel.cc](src/veins/modules/analogueModel/BreakpointPathlossModel.cc)
- [src/veins/modules/analogueModel/BreakpointPathlossModel.h](src/veins/modules/analogueModel/BreakpointPathlossModel.h)
- [src/veins/modules/analogueModel/NakagamiFading.cc](src/veins/modules/analogueModel/NakagamiFading.cc)
- [src/veins/modules/analogueModel/NakagamiFading.h](src/veins/modules/analogueModel/NakagamiFading.h)
- [src/veins/modules/analogueModel/PERModel.cc](src/veins/modules/analogueModel/PERModel.cc)
- [src/veins/modules/analogueModel/PERModel.h](src/veins/modules/analogueModel/PERModel.h)
- [src/veins/modules/analogueModel/SimpleObstacleShadowing.cc](src/veins/modules/analogueModel/SimpleObstacleShadowing.cc)
- [src/veins/modules/analogueModel/SimpleObstacleShadowing.h](src/veins/modules/analogueModel/SimpleObstacleShadowing.h)
- [src/veins/modules/analogueModel/SimplePathlossModel.cc](src/veins/modules/analogueModel/SimplePathlossModel.cc)
- [src/veins/modules/analogueModel/SimplePathlossModel.h](src/veins/modules/analogueModel/SimplePathlossModel.h)
- [src/veins/modules/analogueModel/TwoRayInterferenceModel.cc](src/veins/modules/analogueModel/TwoRayInterferenceModel.cc)
- [src/veins/modules/analogueModel/TwoRayInterferenceModel.h](src/veins/modules/analogueModel/TwoRayInterferenceModel.h)
- [src/veins/modules/analogueModel/VehicleObstacleShadowing.cc](src/veins/modules/analogueModel/VehicleObstacleShadowing.cc)
- [src/veins/modules/analogueModel/VehicleObstacleShadowing.h](src/veins/modules/analogueModel/VehicleObstacleShadowing.h)
- [src/veins/modules/mac/ieee80211p/Mac1609_4.cc](src/veins/modules/mac/ieee80211p/Mac1609_4.cc)
- [src/veins/modules/mac/ieee80211p/Mac1609_4.h](src/veins/modules/mac/ieee80211p/Mac1609_4.h)
- [src/veins/modules/mac/ieee80211p/Mac1609_4.ned](src/veins/modules/mac/ieee80211p/Mac1609_4.ned)
- [src/veins/modules/mac/ieee80211p/Mac80211pToPhy11pInterface.h](src/veins/modules/mac/ieee80211p/Mac80211pToPhy11pInterface.h)
- [src/veins/modules/messages/AckTimeOutMessage.msg](src/veins/modules/messages/AckTimeOutMessage.msg)
- [src/veins/modules/phy/Decider80211p.cc](src/veins/modules/phy/Decider80211p.cc)
- [src/veins/modules/phy/Decider80211p.h](src/veins/modules/phy/Decider80211p.h)
- [src/veins/modules/phy/PhyLayer80211p.cc](src/veins/modules/phy/PhyLayer80211p.cc)
- [src/veins/modules/phy/PhyLayer80211p.h](src/veins/modules/phy/PhyLayer80211p.h)
- [src/veins/modules/phy/PhyLayer80211p.ned](src/veins/modules/phy/PhyLayer80211p.ned)
- [subprojects/veins_catch/src/SignalRepresentation.cc](subprojects/veins_catch/src/SignalRepresentation.cc)

</details>



This document covers the signal representation, processing pipeline, and signal modeling components of the Veins physical layer. It focuses on how radio signals are represented, modified through analogue models, and processed for reception decisions. For information about the IEEE 802.11p MAC layer implementation, see [3.2.1](#3.2.1).

## Signal Representation System

Veins uses a sophisticated signal representation system based on frequency-domain modeling. The core components are the `Signal` and `Spectrum` classes that together provide a flexible framework for representing radio signals across multiple frequencies.

### Signal and Spectrum Architecture

```mermaid
graph TB
    subgraph "Signal Representation"
        Spectrum["Spectrum<br/>Frequency Domain Definition"]
        Signal["Signal<br/>Power vs Frequency + Timing"]
        Values["values: vector&lt;double&gt;<br/>Power levels in mW"]
        
        Spectrum --> Signal
        Signal --> Values
        
        Signal --> DataRange["Data Frequency Range<br/>dataOffset, numDataValues"]
        Signal --> CenterFreq["Center Frequency<br/>centerFrequencyIndex"]
        Signal --> Timing["Timing Information<br/>sendingStart, duration, propagationDelay"]
        Signal --> POA["Position/Orientation/Antenna<br/>senderPoa, receiverPoa"]
    end
    
    subgraph "Signal Operations"
        ArithOps["Arithmetic Operations<br/>+, -, *, /"]
        Comparison["Threshold Comparisons<br/>greaterAtCenterFrequency()"]
        DataAccess["Data Access<br/>at(), atFrequency(), dataAt()"]
    end
    
    Signal --> ArithOps
    Signal --> Comparison  
    Signal --> DataAccess
```

The `Spectrum` class defines a set of frequencies and uses a singleton pattern to ensure frequency definitions are shared efficiently. The `Signal` class stores power levels (in milliwatts) for each frequency defined in its associated spectrum.

Sources: [src/veins/base/toolbox/Signal.h:44-518](), [src/veins/base/toolbox/Spectrum.h:38-62](), [src/veins/base/toolbox/Signal.cc:29-532]()

### Signal Processing Pipeline

```mermaid
graph TB
    MacPkt["MAC Packet<br/>from MAC layer"] --> CreateAirFrame["createAirFrame()<br/>PhyLayer80211p"]
    CreateAirFrame --> AttachSignal["attachSignal()<br/>Create Signal object"]
    
    AttachSignal --> InitSignal["Initialize Signal<br/>- Set spectrum frequencies<br/>- Set power levels<br/>- Set timing information"]
    
    InitSignal --> SendToChannel["Send AirFrame<br/>to channel"]
    
    SendToChannel --> ReceiveStart["AirFrame reception<br/>handleAirFrameStartReceive()"]
    
    ReceiveStart --> FilterSignal["filterSignal()<br/>BasePhyLayer"]
    
    subgraph "Signal Filtering Pipeline"
        AntennaGain["Apply Antenna Gains<br/>sender + receiver"]
        AnalogueModels["Apply AnalogueModels<br/>- Path loss<br/>- Fading<br/>- Obstacles<br/>- Interference"]
        Thresholding["Lazy Thresholding Models<br/>applied on-demand"]
        
        AntennaGain --> AnalogueModels
        AnalogueModels --> Thresholding
    end
    
    FilterSignal --> AntennaGain
    Thresholding --> ProcessSignal["processSignal()<br/>Decider80211p"]
    
    ProcessSignal --> CheckSignal["checkIfSignalOk()<br/>SINR calculation"]
    CheckSignal --> DecisionResult["DeciderResult80211<br/>success/failure + metrics"]
```

Sources: [src/veins/base/phyLayer/BasePhyLayer.cc:644-679](), [src/veins/modules/phy/PhyLayer80211p.cc:318-336](), [src/veins/modules/phy/Decider80211p.cc:42-94]()

## Analogue Models System

The analogue models system provides a modular framework for applying various physical phenomena to radio signals. Models implement the `AnalogueModel` interface and modify signals through the `filterSignal()` method.

### Analogue Model Architecture

```mermaid
graph TB
    subgraph "AnalogueModel Interface"
        BaseAnalogueModel["AnalogueModel<br/>base class"]
        FilterSignal["filterSignal(Signal* signal)<br/>pure virtual method"]
        NeverIncreases["neverIncreasesPower()<br/>optimization hint"]
        
        BaseAnalogueModel --> FilterSignal
        BaseAnalogueModel --> NeverIncreases
    end
    
    subgraph "Path Loss Models"
        SimplePathloss["SimplePathlossModel<br/>Free space path loss"]
        BreakpointPathloss["BreakpointPathlossModel<br/>Two-slope path loss"]
        
        SimplePathloss --> BaseAnalogueModel
        BreakpointPathloss --> BaseAnalogueModel
    end
    
    subgraph "Fading Models"
        NakagamiFading["NakagamiFading<br/>Nakagami-m fading"]
        TwoRayModel["TwoRayInterferenceModel<br/>Ground reflection"]
        
        NakagamiFading --> BaseAnalogueModel
        TwoRayModel --> BaseAnalogueModel
    end
    
    subgraph "Shadowing Models"
        ObstacleShadow["SimpleObstacleShadowing<br/>Building obstruction"]
        VehicleShadow["VehicleObstacleShadowing<br/>Vehicle obstruction"]
        
        ObstacleShadow --> BaseAnalogueModel
        VehicleShadow --> BaseAnalogueModel
    end
    
    subgraph "Error Models"
        PERModel["PERModel<br/>Packet error rate"]
        
        PERModel --> BaseAnalogueModel
    end
```

Sources: [src/veins/base/phyLayer/AnalogueModel.h:50-84](), [src/veins/modules/phy/PhyLayer80211p.cc:69-95]()

### Model Application Strategies

Veins supports two strategies for applying analogue models:

1. **Immediate Application**: Models in `analogueModels` list are applied immediately during signal filtering
2. **Lazy Thresholding**: Models in `analogueModelsThresholding` list are applied on-demand for optimization

```mermaid
graph LR
    Signal["Signal Object"] --> ImmediateModels["Immediate Models<br/>analogueModels list"]
    
    ImmediateModels --> ProcessedSignal["Processed Signal"]
    
    ProcessedSignal --> LazyModels["Lazy Models<br/>analogueModelsThresholding"]
    
    LazyModels --> ThresholdCheck{"Threshold Check<br/>greaterAtCenterFrequency()"}
    
    ThresholdCheck -->|"Below threshold"| EarlyExit["Early Exit<br/>No further processing"]
    ThresholdCheck -->|"Above threshold"| ApplyNext["Apply Next Model"]
    
    ApplyNext --> ThresholdCheck
```

Sources: [src/veins/base/phyLayer/BasePhyLayer.cc:671-678](), [src/veins/base/toolbox/Signal.cc:180-210]()

## Path Loss Models

Path loss models simulate the attenuation of radio signals due to distance and environmental factors.

### Simple Path Loss Model

The `SimplePathlossModel` implements free-space path loss with frequency-dependent attenuation:

**Formula**: `attenuation = (wavelength² × distanceFactor) / (16π²)`

Where `distanceFactor = distance^(-pathLossAlpha/2)`

Sources: [src/veins/modules/analogueModel/SimplePathlossModel.cc:33-58]()

### Breakpoint Path Loss Model

The `BreakpointPathlossModel` uses different path loss exponents before and after a breakpoint distance:

- **Close range**: `L = L01 + 10 × α1 × log10(d)`  
- **Far range**: `L = L02 + 10 × α2 × log10(d)`

Sources: [src/veins/modules/analogueModel/BreakpointPathlossModel.cc](), [src/veins/modules/phy/PhyLayer80211p.cc:97-150]()

## Fading and Interference Models

### Nakagami Fading

The `NakagamiFading` model simulates multipath fading using the Nakagami-m distribution:

```cpp
// Distance-dependent m parameter
m = (distance < 80m) ? 1.5 : 0.75;

// Gamma distribution sampling
double receivedPower = gamma_d(m, transmittedPower / m);
```

Sources: [src/veins/modules/analogueModel/NakagamiFading.cc:31-67]()

### Two-Ray Interference Model

The `TwoRayInterferenceModel` accounts for ground reflection effects using the two-ray propagation model with configurable dielectric constants.

Sources: [src/veins/modules/analogueModel/TwoRayInterferenceModel.cc](), [src/veins/modules/phy/PhyLayer80211p.cc:152-159]()

## Obstacle and Vehicle Shadowing

### Building Obstruction

The `SimpleObstacleShadowing` model calculates signal attenuation when buildings block the line-of-sight path between transmitter and receiver.

Sources: [src/veins/modules/analogueModel/SimpleObstacleShadowing.cc:29-60]()

### Vehicle Obstruction  

The `VehicleObstacleShadowing` model simulates signal blocking by other vehicles, using the vehicle positions from `VehicleObstacleControl`.

Sources: [src/veins/modules/analogueModel/VehicleObstacleShadowing.cc:27-61]()

## Signal Processing and SINR Calculation

### Decider80211p Processing

The `Decider80211p` class handles signal reception decisions using SINR-based packet error rate calculations:

```mermaid
graph TB
    NewSignal["processNewSignal()<br/>AirFrame received"] --> PowerCheck{"Signal power ><br/>minPowerLevel?"}
    
    PowerCheck -->|"No"| MarkUndetected["Mark as undetected<br/>setUnderMinPowerLevel(true)"]
    PowerCheck -->|"Yes"| SyncCheck{"Already synced<br/>to another frame?"}
    
    SyncCheck -->|"Yes"| TreatAsInterference["Treat as interference"]
    SyncCheck -->|"No"| SyncToSignal["Sync to this signal<br/>currentSignal.first = frame"]
    
    SyncToSignal --> ProcessEnd["processSignalEnd()<br/>at reception end"]
    
    ProcessEnd --> CheckSignalOk["checkIfSignalOk()<br/>SINR calculation"]
    
    subgraph "SINR Calculation"
        GetInterference["getMinSINR()<br/>SignalUtils"]
        CalcSINR["SINR = signal / (interference + noise)"]
        PacketOk["packetOk()<br/>Error rate calculation"]
        
        GetInterference --> CalcSINR
        CalcSINR --> PacketOk
    end
    
    CheckSignalOk --> GetInterference
    PacketOk --> Result["DeciderResult80211<br/>success/failure + metrics"]
```

Sources: [src/veins/modules/phy/Decider80211p.cc:42-94](), [src/veins/modules/phy/Decider80211p.cc:272-364](), [src/veins/modules/phy/Decider80211p.cc:107-171]()

### SINR Calculation Details

The `SignalUtils::getMinSINR()` function computes the minimum Signal-to-Interference-plus-Noise Ratio across the data frequency range:

1. Apply all analogue models to signal and interfering frames
2. Calculate maximum interference power during signal reception period
3. Compute SINR for each frequency bin: `SINR = signal_power / (interference_power + noise_floor)`
4. Return minimum SINR across all data frequencies

Sources: [src/veins/base/toolbox/SignalUtils.cc:137-159](), [src/veins/base/toolbox/SignalUtils.cc:42-83]()

### Packet Error Rate Calculation

The `packetOk()` method uses NIST error rate models to determine packet reception success based on SINR values:

```cpp
// Header success probability
double headerSuccess = NistErrorRate::getChunkSuccessRate(
    PHY_HDR_BITRATE, BANDWIDTH_11P, sinrMin, PHY_HDR_PLCPSIGNAL_LENGTH);

// Payload success probability  
double payloadSuccess = NistErrorRate::getChunkSuccessRate(
    bitrate, BANDWIDTH_11P, sinrMin, payloadLength);
```

Sources: [src/veins/modules/phy/Decider80211p.cc:173-250]()

## Configuration and Initialization

### XML Configuration

Analogue models and deciders are configured through XML specifications in NED files:

```xml
<AnalogueModel type="SimplePathlossModel">
    <Parameter name="alpha" type="double" value="2.0"/>
</AnalogueModel>

<Decider type="Decider80211p">
    <Parameter name="centerFrequency" type="double" value="5.89e9"/>
</Decider>
```

Sources: [src/veins/base/phyLayer/BasePhyLayer.cc:143-179](), [src/veins/base/phyLayer/BasePhyLayer.cc:327-372]()

### PhyLayer80211p Initialization

The IEEE 802.11p physical layer creates frequency mappings and initializes the spectrum for 802.11p channels:

```cpp
// Create frequency mappings for 802.11p channels
Spectrum::Frequencies freqs;
for (auto& channel : IEEE80211ChannelFrequencies) {
    freqs.push_back(channel.second - 5e6);  // Lower guard band
    freqs.push_back(channel.second);        // Center frequency  
    freqs.push_back(channel.second + 5e6);  // Upper guard band
}
overallSpectrum = Spectrum(freqs);
```

Sources: [src/veins/modules/phy/PhyLayer80211p.cc:49-67]()

---

# Page: Mobility Management

# Mobility Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/veins/RSUExampleScenario.ned](examples/veins/RSUExampleScenario.ned)
- [examples/veins/omnetpp.ini](examples/veins/omnetpp.ini)
- [src/veins/base/connectionManager/BaseConnectionManager.cc](src/veins/base/connectionManager/BaseConnectionManager.cc)
- [src/veins/base/connectionManager/ChannelAccess.cc](src/veins/base/connectionManager/ChannelAccess.cc)
- [src/veins/base/connectionManager/ChannelAccess.h](src/veins/base/connectionManager/ChannelAccess.h)
- [src/veins/base/modules/BaseLayer.cc](src/veins/base/modules/BaseLayer.cc)
- [src/veins/base/modules/BaseMobility.cc](src/veins/base/modules/BaseMobility.cc)
- [src/veins/base/modules/BaseMobility.h](src/veins/base/modules/BaseMobility.h)
- [src/veins/base/modules/BaseModule.cc](src/veins/base/modules/BaseModule.cc)
- [src/veins/base/modules/BaseModule.h](src/veins/base/modules/BaseModule.h)
- [src/veins/modules/application/traci/TraCIDemoTrafficLightApp.cc](src/veins/modules/application/traci/TraCIDemoTrafficLightApp.cc)
- [src/veins/modules/application/traci/TraCIDemoTrafficLightApp.h](src/veins/modules/application/traci/TraCIDemoTrafficLightApp.h)
- [src/veins/modules/application/traci/TraCIDemoTrafficLightApp.ned](src/veins/modules/application/traci/TraCIDemoTrafficLightApp.ned)
- [src/veins/modules/mobility/traci/TraCICommandInterface.cc](src/veins/modules/mobility/traci/TraCICommandInterface.cc)
- [src/veins/modules/mobility/traci/TraCICommandInterface.h](src/veins/modules/mobility/traci/TraCICommandInterface.h)
- [src/veins/modules/mobility/traci/TraCIConstants.h](src/veins/modules/mobility/traci/TraCIConstants.h)
- [src/veins/modules/mobility/traci/TraCIMobility.cc](src/veins/modules/mobility/traci/TraCIMobility.cc)
- [src/veins/modules/mobility/traci/TraCIMobility.h](src/veins/modules/mobility/traci/TraCIMobility.h)
- [src/veins/modules/mobility/traci/TraCIMobility.ned](src/veins/modules/mobility/traci/TraCIMobility.ned)
- [src/veins/modules/mobility/traci/TraCIScenarioManager.cc](src/veins/modules/mobility/traci/TraCIScenarioManager.cc)
- [src/veins/modules/mobility/traci/TraCIScenarioManager.h](src/veins/modules/mobility/traci/TraCIScenarioManager.h)
- [src/veins/modules/mobility/traci/TraCIScenarioManager.ned](src/veins/modules/mobility/traci/TraCIScenarioManager.ned)
- [src/veins/modules/obstacle/VehicleObstacleControl.cc](src/veins/modules/obstacle/VehicleObstacleControl.cc)
- [src/veins/modules/obstacle/VehicleObstacleControl.h](src/veins/modules/obstacle/VehicleObstacleControl.h)
- [src/veins/modules/obstacle/VehicleObstacleControl.ned](src/veins/modules/obstacle/VehicleObstacleControl.ned)
- [subprojects/veins_testsims/sim/veins_testsims/traci/omnetpp.ini](subprojects/veins_testsims/sim/veins_testsims/traci/omnetpp.ini)
- [subprojects/veins_testsims/src/veins_testsims/traci/TraCITestApp.cc](subprojects/veins_testsims/src/veins_testsims/traci/TraCITestApp.cc)
- [subprojects/veins_testsims/src/veins_testsims/traci/TraCITestApp.h](subprojects/veins_testsims/src/veins_testsims/traci/TraCITestApp.h)

</details>



This document covers the vehicle mobility management system in Veins, which handles vehicle positioning, movement coordination with SUMO, and integration with the wireless communication stack. The mobility system bridges the gap between SUMO's traffic simulation and OMNeT++'s network simulation by translating vehicle positions and movements between the two domains.

For information about the TraCI co-simulation architecture, see [TraCI and SUMO Integration](#3.1). For details about channel access and neighbor discovery, see [Channel Access and Connection Management](#3.4).

## System Architecture

The mobility management system consists of several interconnected components that work together to maintain vehicle positions and coordinate movement updates across the simulation framework.

### Core Mobility Components

```mermaid
graph TB
    subgraph "SUMO Traffic Simulation"
        SUMO_VEH["Vehicle Instances"]
        SUMO_POS["Position Updates"]
    end
    
    subgraph "TraCI Interface Layer"
        TSM["TraCIScenarioManager"]
        TCI["TraCICommandInterface"]
        TCONN["TraCIConnection"]
    end
    
    subgraph "OMNeT++ Vehicle Modules"
        TMOB["TraCIMobility"]
        BMOB["BaseMobility"]
        MOVE["Move (position/speed/direction)"]
    end
    
    subgraph "Communication Integration"
        CA["ChannelAccess"]
        BCM["BaseConnectionManager"]
        AP["AntennaPosition"]
    end
    
    subgraph "Environmental Integration"
        VOC["VehicleObstacleControl"]
        MHO["MobileHostObstacle"]
    end
    
    %% Position flow from SUMO
    SUMO_VEH -->|"position, speed, heading"| SUMO_POS
    SUMO_POS -->|"TraCI subscription"| TSM
    TSM -->|"updateModulePosition()"| TMOB
    TMOB -->|"extends"| BMOB
    TMOB -->|"updates"| MOVE
    
    %% Position updates to communication system
    BMOB -->|"mobilityStateChangedSignal"| CA
    CA -->|"updateNicPos()"| BCM
    CA -->|"creates"| AP
    
    %% Vehicle as obstacle integration
    TSM -->|"addModule()"| VOC
    VOC -->|"add()"| MHO
    TMOB -->|"provides position"| MHO
    
    %% Command interface
    TSM -->|"uses"| TCI
    TCI -->|"communicates via"| TCONN
    TCONN -->|"TraCI protocol"| SUMO_VEH
    TMOB -->|"getVehicleCommandInterface()"| TCI
```

**Sources:** [src/veins/modules/mobility/traci/TraCIScenarioManager.h:67-211](), [src/veins/modules/mobility/traci/TraCIMobility.h:59-200](), [src/veins/base/modules/BaseMobility.h:67-200](), [src/veins/base/connectionManager/ChannelAccess.h:29-150]()

### Position Update Flow

The position update mechanism follows a specific sequence from SUMO through the TraCI interface to the final position in OMNeT++:

```mermaid
sequenceDiagram
    participant SUMO as "SUMO"
    participant TSM as "TraCIScenarioManager"
    participant TMOB as "TraCIMobility"
    participant BMOB as "BaseMobility"
    participant CA as "ChannelAccess"
    participant BCM as "BaseConnectionManager"
    
    Note over SUMO,BCM: Position Update Cycle
    
    SUMO->>TSM: executeOneTimestep()
    TSM->>TSM: processVehicleSubscription()
    TSM->>TMOB: updateModulePosition(coord, edge, speed, heading)
    TMOB->>TMOB: nextPosition()
    TMOB->>TMOB: changePosition()
    TMOB->>BMOB: updatePosition()
    BMOB->>BMOB: emit(mobilityStateChangedSignal)
    BMOB->>CA: receiveSignal(mobilityStateChangedSignal)
    CA->>CA: update AntennaPosition
    CA->>BCM: updateNicPos()
    BCM->>BCM: update neighbor lists
```

**Sources:** [src/veins/modules/mobility/traci/TraCIScenarioManager.cc:637-660](), [src/veins/modules/mobility/traci/TraCIMobility.cc:176-188](), [src/veins/base/modules/BaseMobility.cc:238-270](), [src/veins/base/connectionManager/ChannelAccess.cc:130-149]()

## TraCI Mobility Integration

### TraCIScenarioManager Role

The `TraCIScenarioManager` serves as the central orchestrator for mobility management, handling vehicle lifecycle and position synchronization with SUMO.

#### Vehicle Lifecycle Management

The scenario manager handles three main phases of vehicle lifecycle:

| Phase | Function | Description |
|-------|----------|-------------|
| **Creation** | `addModule()` | Creates OMNeT++ module when vehicle enters simulation |
| **Updates** | `updateModulePosition()` | Synchronizes position changes from SUMO |
| **Removal** | `deleteManagedModule()` | Destroys module when vehicle exits |

**Key Functions:**
- `executeOneTimestep()` - Main synchronization loop with SUMO [src/veins/modules/mobility/traci/TraCIScenarioManager.cc:637-660]()
- `addModule()` - Creates new vehicle modules [src/veins/modules/mobility/traci/TraCIScenarioManager.cc:533-594]()
- `preInitializeModule()` - Pre-initializes TraCIMobility [src/veins/modules/mobility/traci/TraCIScenarioManager.cc:514-521]()

#### Subscription Management

The manager subscribes to essential vehicle variables from SUMO:

```cpp
// Vehicle subscription variables
variables.push_back(VAR_POSITION);
variables.push_back(VAR_ROAD_ID);
variables.push_back(VAR_SPEED);
variables.push_back(VAR_ANGLE);
variables.push_back(VAR_SIGNALS);
variables.push_back(VAR_LENGTH);
variables.push_back(VAR_HEIGHT);
variables.push_back(VAR_WIDTH);
```

**Sources:** [src/veins/modules/mobility/traci/TraCIScenarioManager.cc:662-687]()

### TraCIMobility Implementation

`TraCIMobility` extends `BaseMobility` to provide SUMO-specific mobility functionality for individual vehicles.

#### Initialization Sequence

The mobility module follows a two-phase initialization:

1. **Pre-initialization** - Called by scenario manager before module creation
2. **Standard initialization** - OMNeT++ module initialization

```mermaid
graph LR
    PSI["preInitialize()"] --> INIT["initialize(stage=0)"]
    INIT --> FIN["initialize(stage=1)"]
    PSI -->|"sets external_id,<br/>roadPosition, speed,<br/>heading"| STATE["Initial State"]
    INIT -->|"creates statistics,<br/>accident handling"| SETUP["Module Setup"]
    FIN -->|"calls parent<br/>BaseMobility"| READY["Ready for Updates"]
```

**Sources:** [src/veins/modules/mobility/traci/TraCIMobility.cc:152-174](), [src/veins/modules/mobility/traci/TraCIMobility.cc:70-121]()

#### Position Update Mechanism

Position updates flow through several transformation stages:

1. **SUMO coordinates** → **OMNeT++ coordinates** (via TraCI connection)
2. **Vehicle position** → **Host position** (with antenna offset)
3. **Position** → **Movement object** (with speed and direction)

```cpp
// Key position transformation
Coord TraCIMobility::calculateHostPosition(const Coord& vehiclePos) const {
    Coord corPos;
    if (hostPositionOffset >= 0.001) {
        // Apply offset in vehicle's heading direction
        corPos = vehiclePos + (heading.toCoord() * hostPositionOffset);
    } else {
        corPos = vehiclePos;
    }
    return corPos;
}
```

**Sources:** [src/veins/modules/mobility/traci/TraCIMobility.cc:309-321]()

## BaseMobility Foundation

### Movement Representation

The `Move` class represents vehicle state including position, speed, and orientation:

| Property | Type | Purpose |
|----------|------|---------|
| **startPos** | `Coord` | Current position |
| **speed** | `double` | Current speed magnitude |
| **direction** | `Coord` | Movement direction vector |
| **orientation** | `Coord` | Vehicle orientation (heading) |

### Signal Broadcasting

`BaseMobility` emits the `mobilityStateChangedSignal` whenever position or movement state changes. This signal is consumed by:

- `ChannelAccess` for radio positioning
- `VehicleObstacleControl` for obstacle modeling
- Application layers for location-aware functionality

**Sources:** [src/veins/base/modules/BaseMobility.cc:238-270](), [src/veins/base/modules/BaseMobility.h:40-100]()

## Integration with Communication System

### ChannelAccess Coordination

`ChannelAccess` modules receive mobility updates and translate them into radio-relevant positioning:

#### Antenna Position Calculation

```mermaid
graph TB
    MS["mobilityStateChangedSignal"] --> REC["receiveSignal()"]
    REC --> CALC["Calculate antenna position"]
    CALC --> AP["AntennaPosition(position + offset)"]
    AP --> REG_CHECK{{"isRegistered?"}}
    REG_CHECK -->|"Yes"| UPDATE["updateNicPos()"]
    REG_CHECK -->|"No"| REGISTER["registerNic()"]
    UPDATE --> CM["ConnectionManager updates"]
    REGISTER --> CM
```

The antenna position includes spatial and temporal components:
- **Position offset** from vehicle reference point
- **Heading offset** for antenna orientation  
- **Movement vector** for propagation delay calculation

**Sources:** [src/veins/base/connectionManager/ChannelAccess.cc:130-149]()

### Vehicle Obstacle Integration

Vehicles serve as radio obstacles through the `VehicleObstacleControl` system:

#### MobileHostObstacle Creation

When vehicles are added to the simulation, they're automatically registered as mobile obstacles:

```cpp
// Vehicle obstacle creation in TraCIScenarioManager
if (vehicleObstacleControl) {
    std::vector<AntennaPosition> initialAntennaPositions;
    for (auto& caModule : getSubmodulesOfType<ChannelAccess>(mod, true)) {
        initialAntennaPositions.push_back(caModule->getAntennaPosition());
    }
    const MobileHostObstacle* vo = vehicleObstacleControl->add(
        MobileHostObstacle(initialAntennaPositions, mm, length, offset, width, height));
    vehicleObstacles[mm] = vo;
}
```

**Sources:** [src/veins/modules/mobility/traci/TraCIScenarioManager.cc:581-591](), [src/veins/modules/obstacle/VehicleObstacleControl.cc:71-77]()

## Coordinate System Management

### SUMO to OMNeT++ Transformation

The `TraCIConnection` handles coordinate transformation between SUMO and OMNeT++ coordinate systems:

- **SUMO**: Road-network relative coordinates
- **OMNeT++**: Simulation playground coordinates
- **Transformation**: Includes scaling, offset, and boundary management

### Position Validation

Position updates include boundary checking to ensure vehicles remain within the simulation playground:

```cpp
void TraCIMobility::fixIfHostGetsOutside() {
    Coord pos = move.getStartPos();
    bool outsideX = (pos.x < 0) || (pos.x >= playgroundSizeX());
    bool outsideY = (pos.y < 0) || (pos.y >= playgroundSizeY());
    bool outsideZ = (!world->use2D()) && ((pos.z < 0) || (pos.z >= playgroundSizeZ()));
    if (outsideX || outsideY || outsideZ) {
        throw cRuntimeError("Tried moving host to (%f, %f) which is outside the playground", 
                          pos.x, pos.y);
    }
}
```

**Sources:** [src/veins/modules/mobility/traci/TraCIMobility.cc:260-274]()

## Configuration and Parameters

### TraCIMobility Parameters

Key configuration parameters for individual vehicle mobility:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `hostPositionOffset` | distance | 0.0m | Antenna offset from vehicle front |
| `setHostSpeed` | bool | false | Whether to update OMNeT++ speed |
| `accidentCount` | int | 0 | Number of simulated accidents |
| `accidentStart` | time | uniform(30s,60s) | Time until first accident |

### Scenario Manager Parameters

Configuration affecting the overall mobility management:

| Parameter | Type | Description |
|-----------|------|-------------|
| `updateInterval` | time | Position update frequency |
| `penetrationRate` | double | Fraction of vehicles with communication |
| `moduleType` | string | OMNeT++ module type for vehicles |
| `autoShutdown` | bool | Shutdown when no vehicles remain |

**Sources:** [src/veins/modules/mobility/traci/TraCIMobility.ned:40-52](), [src/veins/modules/mobility/traci/TraCIScenarioManager.ned:37-85]()

---

# Page: Channel Access and Connection Management

# Channel Access and Connection Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/veins/base/connectionManager/BaseConnectionManager.cc](src/veins/base/connectionManager/BaseConnectionManager.cc)
- [src/veins/base/connectionManager/ChannelAccess.cc](src/veins/base/connectionManager/ChannelAccess.cc)
- [src/veins/base/connectionManager/ChannelAccess.h](src/veins/base/connectionManager/ChannelAccess.h)
- [src/veins/base/modules/BaseLayer.cc](src/veins/base/modules/BaseLayer.cc)
- [src/veins/base/modules/BaseMobility.cc](src/veins/base/modules/BaseMobility.cc)
- [src/veins/base/modules/BaseMobility.h](src/veins/base/modules/BaseMobility.h)
- [src/veins/base/modules/BaseModule.cc](src/veins/base/modules/BaseModule.cc)
- [src/veins/base/modules/BaseModule.h](src/veins/base/modules/BaseModule.h)
- [src/veins/modules/mobility/traci/TraCIMobility.cc](src/veins/modules/mobility/traci/TraCIMobility.cc)
- [src/veins/modules/mobility/traci/TraCIMobility.h](src/veins/modules/mobility/traci/TraCIMobility.h)
- [src/veins/modules/mobility/traci/TraCIMobility.ned](src/veins/modules/mobility/traci/TraCIMobility.ned)

</details>



This document covers the spatial networking and neighbor discovery infrastructure in Veins, focusing on how nodes discover each other, maintain connectivity relationships, and deliver wireless transmissions to appropriate receivers. The system provides the foundation for realistic wireless communication simulation by managing dynamic network topology based on node positions and radio characteristics.

For information about the IEEE 802.11p MAC and PHY layer implementations that use this infrastructure, see [Wireless Communication Stack](#3.2). For mobility models that provide position updates to this system, see [Mobility Management](#3.3).

## System Overview

The channel access and connection management system consists of three primary components that work together to simulate realistic wireless networking:

**Channel Access Infrastructure**
- `ChannelAccess` class provides the interface between physical layer modules and the connection management system
- Handles antenna positioning, propagation delay calculation, and packet transmission to neighbors
- Subscribes to mobility state changes and maintains current position information

**Connection Management**  
- `BaseConnectionManager` maintains the network topology using a spatial grid optimization
- Tracks all network interface cards (NICs) and their connectivity relationships
- Automatically connects/disconnects nodes based on distance and interference range

**Spatial Grid System**
- Divides the simulation space into cells to optimize neighbor discovery
- Updates connections efficiently when nodes move between grid cells
- Supports both torus and bounded playground topologies

```mermaid
graph TB
    subgraph "Physical Layer Modules"
        PHY1["PhyLayer80211p"]
        PHY2["Other PHY Layers"]
    end
    
    subgraph "Channel Access Layer"
        CA["ChannelAccess"]
        AP["AntennaPosition"]
        HEAD["Heading"]
    end
    
    subgraph "Connection Management"
        BCM["BaseConnectionManager"]
        GRID["Spatial Grid System"]
        NICS["NicEntries"]
    end
    
    subgraph "Mobility System"
        MOB["BaseMobility/TraCIMobility"]
        SIG["mobilityStateChangedSignal"]
    end
    
    PHY1 -.->|"inherits"| CA
    PHY2 -.->|"inherits"| CA
    CA -->|"sendToChannel()"| BCM
    CA -->|"registerNic()"| BCM
    CA -->|"updateNicPos()"| BCM
    BCM -->|"manages"| GRID
    BCM -->|"tracks"| NICS
    MOB -->|"emits"| SIG
    CA -->|"receives"| SIG
    CA -->|"maintains"| AP
    CA -->|"maintains"| HEAD
```

Sources: [src/veins/base/connectionManager/ChannelAccess.h:64-148](), [src/veins/base/connectionManager/BaseConnectionManager.cc:64-158]()

## ChannelAccess Class

The `ChannelAccess` class serves as the primary interface that physical layer modules use to interact with the connection management system. All physical layer implementations must inherit from this class to participate in the wireless network topology.

### Core Functionality

The class provides several essential services:

**Registration and Positioning**
- Registers the containing NIC module with `BaseConnectionManager` during initialization
- Maintains current `AntennaPosition` and `Heading` based on mobility updates
- Handles antenna offset calculations relative to vehicle position

**Packet Transmission**
- `sendToChannel()` method distributes packets to all connected neighbors
- Calculates propagation delays based on distance between antennas
- Supports both `sendDirect()` and gate-based communication modes

**Mobility Integration**
- Subscribes to `BaseMobility::mobilityStateChangedSignal` to receive position updates
- Automatically updates connection manager when position or heading changes
- Handles antenna positioning offsets for realistic vehicle-mounted radios

```mermaid
graph LR
    subgraph "ChannelAccess Lifecycle"
        INIT["initialize()"]
        REG["registerNic()"]
        MOB_UPDATE["receiveSignal()"]
        POS_UPDATE["updateNicPos()"]
        SEND["sendToChannel()"]
    end
    
    subgraph "BaseConnectionManager Integration"
        BCM_REG["registerNic()"]
        BCM_UPDATE["updateNicPos()"]
        BCM_GATES["getGateList()"]
    end
    
    subgraph "Mobility Integration" 
        MOB_SIG["mobilityStateChangedSignal"]
        ANT_POS["antennaPosition"]
        ANT_HEAD["antennaHeading"]
    end
    
    INIT -->|"stage 0"| REG
    REG --> BCM_REG
    MOB_SIG --> MOB_UPDATE
    MOB_UPDATE --> POS_UPDATE
    POS_UPDATE --> BCM_UPDATE
    SEND --> BCM_GATES
    MOB_UPDATE -->|"updates"| ANT_POS
    MOB_UPDATE -->|"updates"| ANT_HEAD
```

Sources: [src/veins/base/connectionManager/ChannelAccess.cc:51-81](), [src/veins/base/connectionManager/ChannelAccess.cc:130-149](), [src/veins/base/connectionManager/ChannelAccess.cc:83-109]()

### Antenna Positioning System

The antenna positioning system accounts for realistic placement of wireless radios on vehicles, which may be offset from the vehicle's reference position reported by the mobility model.

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `antennaOffsetX` | X-axis offset from vehicle center | 0.0 |
| `antennaOffsetY` | Y-axis offset from vehicle center | 0.0 |
| `antennaOffsetZ` | Z-axis offset from vehicle center | 0.0 |
| `antennaOffsetYaw` | Rotational offset from vehicle heading | 0.0 |

The antenna position calculation combines the vehicle position from mobility with these offsets, rotated according to the vehicle's current heading:

```
antennaPosition = vehiclePosition + antennaOffset.rotatedYaw(-heading)
antennaHeading = vehicleHeading + antennaOffsetYaw
```

Sources: [src/veins/base/connectionManager/ChannelAccess.cc:56-70](), [src/veins/base/connectionManager/ChannelAccess.h:87-91]()

## BaseConnectionManager Architecture

The `BaseConnectionManager` implements the core networking topology management using a spatial grid optimization approach. This system efficiently tracks which nodes can communicate with each other and updates these relationships as nodes move.

### Spatial Grid System

The spatial grid divides the simulation playground into cells, with each cell containing a list of NICs currently located within that cell. This approach provides O(1) updates when nodes move and O(k) neighbor discovery where k is the average number of neighbors.

**Grid Dimension Calculation**
```
gridDim = playgroundSize / maxInterferenceDistance
if (gridDim.x <= 3 && gridDim.y <= 3 && gridDim.z <= 3):
    gridDim = (1, 1, 1)  // Use single cell for small playgrounds
```

**Cell Size Optimization**
- Each cell is sized to be at least `maxInterferenceDistance` in each dimension
- Ensures that nodes can only communicate with nodes in neighboring cells
- Reduces computation by limiting connection checks to nearby cells

```mermaid
graph TB
    subgraph "Grid Management"
        GRID_CALC["Grid Calculation"]
        CELL_MAP["Cell Mapping"]
        NEIGHBOR_SEARCH["Neighbor Search"]
    end
    
    subgraph "Connection Updates"
        POS_CHANGE["Position Change"]
        CELL_CHANGE["Cell Change Detection"]  
        CONN_UPDATE["Connection Update"]
    end
    
    subgraph "NIC Management"
        NIC_REG["NIC Registration"]
        NIC_TRACK["NIC Tracking"]
        GATE_LIST["Gate List Management"]
    end
    
    GRID_CALC -->|"playgroundSize/maxInterfDist"| CELL_MAP
    POS_CHANGE --> CELL_CHANGE
    CELL_CHANGE -->|"if different"| CONN_UPDATE
    CONN_UPDATE --> NEIGHBOR_SEARCH
    NIC_REG --> NIC_TRACK
    NIC_TRACK --> GATE_LIST
    NEIGHBOR_SEARCH -->|"updates"| GATE_LIST
```

Sources: [src/veins/base/connectionManager/BaseConnectionManager.cc:88-158](), [src/veins/base/connectionManager/BaseConnectionManager.cc:165-171]()

### NIC Entry Management

Each network interface is represented by a `NicEntry` object that contains:

| Field | Purpose |
|-------|---------|
| `nicId` | Unique identifier for the NIC module |
| `hostId` | Parent host module identifier |
| `pos` | Current antenna position |
| `heading` | Current antenna heading |
| `chAccess` | Pointer to associated ChannelAccess instance |

**Connection State Management**
- Each NIC maintains a list of gates to connected neighbors
- Connections are bidirectional and managed symmetrically
- Distance-based connection/disconnection occurs automatically

**Torus Topology Support**
- Supports both bounded and torus (wraparound) playground topologies
- Distance calculations account for topology type
- Torus mode allows nodes to communicate across playground boundaries

Sources: [src/veins/base/connectionManager/BaseConnectionManager.cc:318-353](), [src/veins/base/connectionManager/BaseConnectionManager.cc:275-286]()

### Connection Update Algorithm

When a node's position changes, the connection manager uses an efficient algorithm to update network topology:

```mermaid
flowchart TD
    START["Position Update"]
    OLD_CELL["Get Old Cell"]
    NEW_CELL["Get New Cell"] 
    CELL_CHECK{"Same Cell?"}
    MOVE_NIC["Move NIC to New Cell"]
    UNION["Create Grid Union"]
    OLD_NEIGHBORS["Add Old Cell Neighbors"]
    NEW_NEIGHBORS["Add New Cell Neighbors"]
    UPDATE_LOOP["For Each Cell in Union"]
    DISTANCE_CHECK["Check Distance to All NICs"]
    CONNECT{"In Range & Not Connected?"}
    DISCONNECT{"Out of Range & Connected?"}
    ADD_CONN["Add Connection"]
    REMOVE_CONN["Remove Connection"]
    DONE["Update Complete"]
    
    START --> OLD_CELL
    OLD_CELL --> NEW_CELL
    NEW_CELL --> CELL_CHECK
    CELL_CHECK -->|"No"| MOVE_NIC
    CELL_CHECK -->|"Yes"| UNION
    MOVE_NIC --> UNION
    UNION --> OLD_NEIGHBORS
    OLD_NEIGHBORS --> NEW_NEIGHBORS
    NEW_NEIGHBORS --> UPDATE_LOOP
    UPDATE_LOOP --> DISTANCE_CHECK
    DISTANCE_CHECK --> CONNECT
    DISTANCE_CHECK --> DISCONNECT
    CONNECT -->|"Yes"| ADD_CONN
    DISCONNECT -->|"Yes"| REMOVE_CONN
    ADD_CONN --> UPDATE_LOOP
    REMOVE_CONN --> UPDATE_LOOP
    CONNECT -->|"No"| UPDATE_LOOP
    DISCONNECT -->|"No"| UPDATE_LOOP
    UPDATE_LOOP -->|"More Cells"| DISTANCE_CHECK
    UPDATE_LOOP -->|"Done"| DONE
```

Sources: [src/veins/base/connectionManager/BaseConnectionManager.cc:191-228](), [src/veins/base/connectionManager/BaseConnectionManager.cc:288-316]()

## Integration with Mobility System

The channel access system integrates tightly with the mobility management to provide realistic dynamic networking. This integration ensures that wireless connectivity accurately reflects vehicle movement patterns.

### Signal-Based Updates

The system uses OMNeT++'s signal mechanism for efficient mobility updates:

**Signal Flow**
1. `BaseMobility` or `TraCIMobility` emits `mobilityStateChangedSignal` when position changes
2. `ChannelAccess` receives the signal and updates `antennaPosition` and `antennaHeading`
3. `ChannelAccess` calls `BaseConnectionManager::updateNicPos()` with new position
4. `BaseConnectionManager` updates grid placement and recalculates connections

**Position Calculation**
```
// From TraCIMobility - vehicle front bumper position
vehiclePos = roadPosition + calculateHostPosition(hostPositionOffset)

// From ChannelAccess - antenna position with offsets
antennaPos = vehiclePos + antennaOffset.rotatedYaw(-heading)
```

```mermaid
sequenceDiagram
    participant MOB as "TraCIMobility"
    participant SIG as "Signal System"
    participant CA as "ChannelAccess" 
    participant BCM as "BaseConnectionManager"
    participant GRID as "Spatial Grid"
    
    MOB->>SIG: emit mobilityStateChangedSignal
    SIG->>CA: receiveSignal()
    CA->>CA: update antennaPosition
    CA->>CA: update antennaHeading
    CA->>BCM: updateNicPos(nicID, newPos, heading)
    BCM->>GRID: getCellForCoordinate(newPos)
    BCM->>BCM: checkGrid(oldCell, newCell)
    BCM->>BCM: updateNicConnections()
```

Sources: [src/veins/base/connectionManager/ChannelAccess.cc:130-149](), [src/veins/modules/mobility/traci/TraCIMobility.cc:190-246](), [src/veins/base/modules/BaseMobility.cc:300-306]()

### Propagation Delay Calculation

The system calculates realistic propagation delays for wireless transmissions based on the distance between antenna positions:

**Speed of Light Propagation**
```
propagationDelay = antennaDistance / speedOfLight
where speedOfLight = 299792458 m/s (from BaseWorldUtility)
```

**Distance Calculation Modes**
- **Euclidean**: Direct distance for bounded playgrounds
- **Torus**: Minimum distance considering wraparound boundaries

The `usePropagationDelay` parameter controls whether these delays are applied to transmissions, allowing for both realistic and idealized simulation modes.

Sources: [src/veins/base/connectionManager/ChannelAccess.cc:111-128](), [src/veins/base/connectionManager/BaseConnectionManager.cc:275-286]()

## Communication Modes

The system supports two primary communication modes, configurable via the `sendDirect` parameter in `BaseConnectionManager`:

### Gate-Based Communication
- **Default mode**: Uses OMNeT++ gate connections between modules
- **Advantages**: Integrates with OMNeT++ simulation engine features, message tracing
- **Performance**: Moderate overhead due to gate management

### Direct Communication  
- **Alternative mode**: Uses OMNeT++ `sendDirect()` for direct module-to-module delivery
- **Advantages**: Lower simulation overhead, faster execution
- **Trade-offs**: Less integration with some OMNeT++ debugging features

The mode is determined during NIC registration and affects how `sendToChannel()` delivers packets to neighbors:

```
if (useSendDirect) {
    sendDirect(msg->dup(), propagationDelay, duration, targetModule, gateId)
} else {
    sendDelayed(msg->dup(), propagationDelay, targetGate)
}
```

Sources: [src/veins/base/connectionManager/ChannelAccess.cc:93-106](), [src/veins/base/connectionManager/BaseConnectionManager.cc:80-84]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [print-veins-version](print-veins-version)
- [src/veins/base/modules/BaseMacLayer.cc](src/veins/base/modules/BaseMacLayer.cc)
- [src/veins/base/modules/BaseMacLayer.h](src/veins/base/modules/BaseMacLayer.h)
- [src/veins/base/utils/FindModule.h](src/veins/base/utils/FindModule.h)
- [src/veins/modules/obstacle/Obstacle.cc](src/veins/modules/obstacle/Obstacle.cc)
- [src/veins/modules/obstacle/Obstacle.h](src/veins/modules/obstacle/Obstacle.h)
- [src/veins/modules/obstacle/ObstacleControl.cc](src/veins/modules/obstacle/ObstacleControl.cc)
- [src/veins/modules/obstacle/ObstacleControl.h](src/veins/modules/obstacle/ObstacleControl.h)
- [src/veins/modules/obstacle/ObstacleControl.ned](src/veins/modules/obstacle/ObstacleControl.ned)
- [src/veins/modules/utility/BBoxLookup.cc](src/veins/modules/utility/BBoxLookup.cc)
- [src/veins/modules/utility/BBoxLookup.h](src/veins/modules/utility/BBoxLookup.h)
- [src/veins/modules/world/annotations/AnnotationManager.cc](src/veins/modules/world/annotations/AnnotationManager.cc)
- [src/veins/modules/world/annotations/AnnotationManager.h](src/veins/modules/world/annotations/AnnotationManager.h)
- [src/veins/veins.h](src/veins/veins.h)
- [subprojects/veins_catch/configure](subprojects/veins_catch/configure)
- [subprojects/veins_inet/configure](subprojects/veins_inet/configure)
- [subprojects/veins_inet/print-veins_inet-version](subprojects/veins_inet/print-veins_inet-version)
- [subprojects/veins_inet/src/scripts/veins_inet_run.in.py](subprojects/veins_inet/src/scripts/veins_inet_run.in.py)
- [subprojects/veins_inet/src/veins_inet/veins_inet.h](subprojects/veins_inet/src/veins_inet/veins_inet.h)
- [subprojects/veins_inet3/configure](subprojects/veins_inet3/configure)
- [subprojects/veins_inet3/print-veins_inet-version](subprojects/veins_inet3/print-veins_inet-version)
- [subprojects/veins_inet3/src/veins_inet/veins_inet.h](subprojects/veins_inet3/src/veins_inet/veins_inet.h)
- [subprojects/veins_testsims/configure](subprojects/veins_testsims/configure)

</details>



This document covers the extended functionality available in Veins beyond the core communication and mobility systems. These advanced features include integration with the INET framework for full network protocol stacks, obstacle modeling for realistic signal propagation, and utility components that support simulation development and visualization.

For information about the core Veins communication stack, see [Wireless Communication Stack](#3.2). For basic mobility management, see [Mobility Management](#3.3).

## INET Framework Integration

Veins provides two separate integration packages for the INET framework: `veins_inet` for INET 4.x and `veins_inet3` for INET 3.x. These integrations enable the use of full TCP/IP protocol stacks alongside Veins' specialized vehicular communication capabilities.

### Integration Architecture

```mermaid
graph TB
    subgraph "INET Integration Subprojects"
        INET4[veins_inet<br/>INET 4.x Integration]
        INET3[veins_inet3<br/>INET 3.x Integration]
    end
    
    subgraph "Configuration System"
        CONF4[configure<br/>veins_inet]
        CONF3[configure<br/>veins_inet3]
        VER4[print-veins_inet-version<br/>veins_inet]
        VER3[print-veins_inet-version<br/>veins_inet3]
    end
    
    subgraph "Core Dependencies"
        VEINS[Veins Core<br/>src/veins]
        INET_FW[INET Framework<br/>External Dependency]
        OMNET[OMNeT++<br/>Simulation Platform]
    end
    
    subgraph "Version Compatibility"
        INET4_VERSIONS["INET 4.2.0 - 4.5.4<br/>Supported Versions"]
        INET3_VERSIONS["INET 3.6.5 - 3.8.2<br/>Supported Versions"]
    end
    
    %% Configuration relationships
    CONF4 -->|"Configures Build"| INET4
    CONF3 -->|"Configures Build"| INET3
    VER4 -->|"Version Check"| INET4
    VER3 -->|"Version Check"| INET3
    
    %% Dependency relationships
    INET4 -->|"Links Against"| VEINS
    INET4 -->|"Links Against"| INET_FW
    INET3 -->|"Links Against"| VEINS
    INET3 -->|"Links Against"| INET_FW
    VEINS -->|"Built On"| OMNET
    INET_FW -->|"Built On"| OMNET
    
    %% Version constraints
    INET4 -.->|"Requires"| INET4_VERSIONS
    INET3 -.->|"Requires"| INET3_VERSIONS
    
    classDef integration fill:#e3f2fd
    classDef config fill:#f3e5f5
    classDef core fill:#e8f5e8
    classDef version fill:#fff3e0
    
    class INET4,INET3 integration
    class CONF4,CONF3,VER4,VER3 config
    class VEINS,INET_FW,OMNET core
    class INET4_VERSIONS,INET3_VERSIONS version
```

Sources: [subprojects/veins_inet/configure:1-166](), [subprojects/veins_inet3/configure:1-164](), [subprojects/veins_inet/src/veins_inet/veins_inet.h:1-55](), [subprojects/veins_inet3/src/veins_inet/veins_inet.h:1-55]()

### Configuration and Build System

The INET integration uses Python-based configuration scripts that automatically detect and validate dependencies:

| Component | INET 4.x Path | INET 3.x Path | Purpose |
|-----------|---------------|---------------|---------|
| Main Configuration | `subprojects/veins_inet/configure` | `subprojects/veins_inet3/configure` | Build system setup |
| Version Detection | `print-veins_inet-version` | `print-veins_inet-version` | Version compatibility checking |
| Run Scripts | `veins_inet_run.in.py` | N/A | Simulation execution |

The configuration system performs several critical validation steps:

```mermaid
flowchart TD
    START[configure] --> PARSE["Parse Command Line<br/>--with-veins --with-inet"]
    PARSE --> CHECK_VEINS["Check Veins Version<br/>print-veins-version"]
    CHECK_VEINS --> VEINS_OK{{"Veins 5.3.1<br/>Compatible?"}}
    VEINS_OK -->|No| VEINS_ERROR["Error: Version Mismatch"]
    VEINS_OK -->|Yes| CHECK_INET["Check INET Version<br/>Multiple Methods"]
    
    CHECK_INET --> INET_VERSION["Read Version File<br/>or Run Scripts"]
    INET_VERSION --> INET_OK{{"INET Version<br/>Compatible?"}}
    INET_OK -->|No| INET_ERROR["Warning: Unsupported Version"]
    INET_OK -->|Yes| BUILD_FLAGS["Generate Build Flags<br/>makemake_flags"]
    
    BUILD_FLAGS --> MAKEFILE["Generate Makefile<br/>opp_makemake"]
    MAKEFILE --> CONFIG_PY["Write config.py<br/>run_libs, run_neds"]
    CONFIG_PY --> DONE["Configuration Complete"]
    
    VEINS_ERROR --> FAIL[Exit with Error]
    INET_ERROR --> BUILD_FLAGS
    FAIL --> END[Process End]
    DONE --> END
```

Sources: [subprojects/veins_inet/configure:74-149](), [subprojects/veins_inet3/configure:74-147]()

### Version Compatibility Matrix

The integration supports specific version ranges with explicit compatibility checking:

| Integration | Supported INET Versions | Veins Requirement |
|-------------|-------------------------|-------------------|
| `veins_inet` | 4.2.0, 4.2.1-4.2.5, 4.2.8-4.2.10, 4.3.0-4.3.8, 4.4.0-4.4.2, 4.5.0-4.5.4 | 5.1+ |
| `veins_inet3` | 3.6.5-3.6.8, 3.7.0-3.7.1, 3.8.1-3.8.2 | 5.1+ |

Sources: [subprojects/veins_inet/configure:106](), [subprojects/veins_inet3/configure:106](), [subprojects/veins_inet/src/veins_inet/veins_inet.h:40-45](), [subprojects/veins_inet3/src/veins_inet/veins_inet.h:40-45]()

## Obstacle Modeling and Environmental Effects

Veins provides a comprehensive obstacle modeling system that simulates the impact of physical structures on radio wave propagation. This system enables realistic simulation of urban environments where buildings, terrain, and other obstacles affect communication.

### Obstacle System Architecture

```mermaid
graph TB
    subgraph "Obstacle Management"
        OC[ObstacleControl<br/>Central Manager]
        OBS[Obstacle<br/>Individual Obstacles]
        BBOX[BBoxLookup<br/>Spatial Index]
    end
    
    subgraph "Configuration and Data"
        XML[obstacles.xml<br/>Configuration]
        TYPES[Obstacle Types<br/>Attenuation Parameters]
        SHAPES[Polygon Shapes<br/>Coordinate Lists]
    end
    
    subgraph "Signal Processing Integration"
        ANALOGUE[AnalogueModels<br/>Signal Filtering]
        ATTEN[Attenuation Calculation<br/>Path Loss]
        CACHE[Result Cache<br/>Performance Optimization]
    end
    
    subgraph "Visualization Support"
        AM[AnnotationManager<br/>Visual Representation]
        TRACI[TraCI Integration<br/>SUMO Display]
    end
    
    %% Data flow
    XML -->|"Loads"| OC
    OC -->|"Creates"| OBS
    OC -->|"Manages"| BBOX
    OBS -->|"Defines"| TYPES
    OBS -->|"Contains"| SHAPES
    
    %% Processing flow
    OC -->|"Calculates"| ATTEN
    BBOX -->|"Optimizes"| ATTEN
    ATTEN -->|"Uses"| CACHE
    ATTEN -->|"Feeds"| ANALOGUE
    
    %% Visualization
    OC -->|"Displays"| AM
    AM -->|"Shows"| TRACI
    
    classDef management fill:#e3f2fd
    classDef config fill:#f3e5f5
    classDef processing fill:#e8f5e8
    classDef visual fill:#fff3e0
    
    class OC,OBS,BBOX management
    class XML,TYPES,SHAPES config
    class ANALOGUE,ATTEN,CACHE processing
    class AM,TRACI visual
```

Sources: [src/veins/modules/obstacle/ObstacleControl.h:43-125](), [src/veins/modules/obstacle/Obstacle.h:37-72](), [src/veins/modules/utility/BBoxLookup.h:46-85]()

### ObstacleControl Implementation

The `ObstacleControl` class serves as the central coordinator for obstacle management:

```mermaid
graph LR
    subgraph "ObstacleControl Core Methods"
        INIT[initialize<br/>Stage 1-2]
        ADD[addFromXml<br/>addFromTypeAndShape]
        CALC[calculateAttenuation<br/>Main Interface]
        INTERSECT[getIntersections<br/>Ray Tracing]
    end
    
    subgraph "Data Structures"
        OWNER[obstacleOwner<br/>unique_ptr vector]
        PERCUT[perCut<br/>Type Parameters]
        PERMETER[perMeter<br/>Type Parameters]
        CACHE_MAP[cacheEntries<br/>CacheKey -> double]
    end
    
    subgraph "Spatial Optimization"
        GRID[gridCellSize<br/>250m default]
        LOOKUP[bboxLookup<br/>BBoxLookup instance]
        DIRTY[isBboxLookupDirty<br/>Rebuild Flag]
    end
    
    %% Processing relationships
    INIT -->|"Sets up"| OWNER
    ADD -->|"Populates"| OWNER
    CALC -->|"Uses"| INTERSECT
    INTERSECT -->|"Queries"| LOOKUP
    CALC -->|"Caches in"| CACHE_MAP
    
    %% Data relationships
    OWNER -->|"Rebuilds"| LOOKUP
    GRID -->|"Configures"| LOOKUP
    DIRTY -->|"Triggers"| LOOKUP
    PERCUT -->|"Parameterizes"| CALC
    PERMETER -->|"Parameterizes"| CALC
```

Sources: [src/veins/modules/obstacle/ObstacleControl.h:100-111](), [src/veins/modules/obstacle/ObstacleControl.cc:52-89]()

### Spatial Indexing with BBoxLookup

The `BBoxLookup` class provides efficient spatial queries for large numbers of obstacles:

| Component | Data Structure | Purpose |
|-----------|----------------|---------|
| `bboxes` | `std::vector<Box>` | Contiguous bounding box storage |
| `obstacleLookup` | `std::vector<Obstacle*>` | Parallel obstacle pointer array |
| `bboxCells` | `std::vector<BBoxCell>` | Grid cell index structure |
| `cellSize` | `int` | Spatial grid resolution (default 250m) |

The spatial indexing algorithm divides the simulation area into a grid and assigns obstacles to cells based on their bounding boxes:

```mermaid
flowchart TD
    START[BBoxLookup Constructor] --> INIT["Initialize Grid<br/>numCols = scenarioX / cellSize<br/>numRows = scenarioY / cellSize"]
    INIT --> PHASE1["Phase 1: Build Proto-Cells<br/>std::vector<std::vector<Box>>"]
    
    PHASE1 --> BBOX_LOOP["For each Obstacle<br/>Calculate BBox"]
    BBOX_LOOP --> CELL_RANGE["Calculate Cell Range<br/>fromCol, toCol, fromRow, toRow"]
    CELL_RANGE --> ASSIGN["Assign to Cells<br/>protoCells[cellIndex].push_back(bbox)"]
    ASSIGN --> MORE_OBS{"More Obstacles?"}
    MORE_OBS -->|Yes| BBOX_LOOP
    MORE_OBS -->|No| PHASE2["Phase 2: Optimize Memory<br/>Contiguous Storage"]
    
    PHASE2 --> COPY["Copy to Final Vectors<br/>bboxes, obstacleLookup, bboxCells"]
    COPY --> DONE["Ready for Queries<br/>findOverlapping()"]
```

Sources: [src/veins/modules/utility/BBoxLookup.cc:93-159](), [src/veins/modules/utility/BBoxLookup.h:59-82]()

### Obstacle Configuration Format

Obstacles are defined in XML with type definitions and polygon shapes:

```xml
<obstacles>
    <type id="building" db-per-cut="9" db-per-meter="0.4" />
    <poly id="building#0" type="building" color="#F00" 
          shape="16,0 8,13.8564 -8,13.8564 -16,0 -8,-13.8564 8,-13.8564" />
</obstacles>
```

| Parameter | Description | Units |
|-----------|-------------|--------|
| `db-per-cut` | Attenuation per boundary crossing | dB |
| `db-per-meter` | Attenuation per meter inside obstacle | dB/m |
| `shape` | Polygon vertices as coordinate pairs | Simulation coordinates |

Sources: [src/veins/modules/obstacle/ObstacleControl.cc:104-146](), [src/veins/modules/obstacle/ObstacleControl.ned:32]()

## Utilities and Helper Components

Veins includes several utility components that support simulation development, module discovery, and visualization.

### Utility Components Architecture

```mermaid
graph TB
    subgraph "Module Discovery"
        FM[FindModule<br/>Template Class]
        AM_WRAP[AccessModuleWrap<br/>Cached Access]
        GET_SUB[getSubmodulesOfType<br/>Helper Function]
    end
    
    subgraph "Visualization System"
        ANNO_MGR[AnnotationManager<br/>Canvas Management]
        ANNO_TYPES[Annotation Types<br/>Point, Line, Polygon]
        GROUPS[Group Management<br/>Organized Display]
    end
    
    subgraph "Framework Integration"
        VEINS_H[veins.h<br/>Core Definitions]
        MAKE_UNIQUE[make_unique<br/>C++14 Compatibility]
        FIND_MODULE_PATH[findModuleByPath<br/>OMNeT++ Wrapper]
    end
    
    %% Usage relationships
    FM -->|"Implements"| AM_WRAP
    FM -->|"Used by"| GET_SUB
    ANNO_MGR -->|"Manages"| ANNO_TYPES
    ANNO_MGR -->|"Organizes"| GROUPS
    
    %% Framework support
    VEINS_H -->|"Provides"| MAKE_UNIQUE
    VEINS_H -->|"Provides"| FIND_MODULE_PATH
    FM -->|"Uses"| FIND_MODULE_PATH
    
    classDef discovery fill:#e3f2fd
    classDef visualization fill:#f3e5f5
    classDef framework fill:#e8f5e8
    
    class FM,AM_WRAP,GET_SUB discovery
    class ANNO_MGR,ANNO_TYPES,GROUPS visualization
    class VEINS_H,MAKE_UNIQUE,FIND_MODULE_PATH framework
```

Sources: [src/veins/base/utils/FindModule.h:37-171](), [src/veins/modules/world/annotations/AnnotationManager.h:39-185](), [src/veins/veins.h:67-117]()

### FindModule Template System

The `FindModule` template provides flexible module discovery capabilities:

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `findSubModule(top)` | `T` | Find first matching submodule |
| `findSubModules(top)` | `std::vector<T>` | Find all matching submodules |
| `findGlobalModule()` | `T` | Find module in system module |
| `findHost(module)` | `cModule*` | Find host containing module |

The template supports both mutable and const pointer types, enabling safe access patterns:

```mermaid
flowchart TD
    START[Module Search Request] --> TYPE_CHECK["Template Type T<br/>Dynamic Cast Target"]
    TYPE_CHECK --> SEARCH_TYPE{"Search Type?"}
    
    SEARCH_TYPE -->|"findSubModule"| SUB_ITER["SubmoduleIterator<br/>Recursive Traversal"]
    SEARCH_TYPE -->|"findGlobalModule"| GLOBAL["getSystemModule()<br/>Top-level Search"]
    SEARCH_TYPE -->|"findHost"| HOST["Parent Traversal<br/>Until No Grandparent"]
    
    SUB_ITER --> CAST["dynamic_cast<T><br/>Type Validation"]
    GLOBAL --> SUB_ITER
    HOST --> PARENT_CHECK["Check Parent Chain<br/>Stop at Host Level"]
    
    CAST --> FOUND{"Match Found?"}
    FOUND -->|Yes| RETURN["Return Pointer"]
    FOUND -->|No| CONTINUE["Continue Search"]
    CONTINUE --> SUB_ITER
    PARENT_CHECK --> RETURN
    
    RETURN --> END[Result]
```

Sources: [src/veins/base/utils/FindModule.h:46-58](), [src/veins/base/utils/FindModule.h:86-121]()

### AnnotationManager Visualization

The `AnnotationManager` provides sophisticated visualization capabilities for both OMNeT++ GUI and SUMO integration:

| Annotation Type | GUI Representation | SUMO Representation |
|-----------------|--------------------|--------------------|
| `Point` | Text display | POI (Point of Interest) |
| `Line` | `cLineFigure` | TraCI Polygon |
| `Polygon` | `cPolygonFigure` | TraCI Polygon |

The annotation system supports grouping, scheduled erasure, and dynamic show/hide operations:

```mermaid
stateDiagram-v2
    [*] --> Created : drawPoint/Line/Polygon
    Created --> Visible : show()
    Created --> Hidden : par("draw") = false
    Visible --> Hidden : hide()
    Hidden --> Visible : show()
    Visible --> ScheduledErase : scheduleErase()
    Hidden --> ScheduledErase : scheduleErase()
    ScheduledErase --> [*] : Timer expires
    Visible --> [*] : erase()
    Hidden --> [*] : erase()
    
    note right of Created
        figure = nullptr
        traciPoiIds empty
    end note
    
    note right of Visible
        figure created
        TraCI objects added
    end note
```

Sources: [src/veins/modules/world/annotations/AnnotationManager.cc:202-412](), [src/veins/modules/world/annotations/AnnotationManager.h:43-139]()

---

# Page: INET Framework Integration

# INET Framework Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [print-veins-version](print-veins-version)
- [src/veins/veins.h](src/veins/veins.h)
- [subprojects/veins_catch/configure](subprojects/veins_catch/configure)
- [subprojects/veins_inet/configure](subprojects/veins_inet/configure)
- [subprojects/veins_inet/examples/veins_inet/Scenario.ned](subprojects/veins_inet/examples/veins_inet/Scenario.ned)
- [subprojects/veins_inet/examples/veins_inet/obstacles.xml](subprojects/veins_inet/examples/veins_inet/obstacles.xml)
- [subprojects/veins_inet/examples/veins_inet/omnetpp.ini](subprojects/veins_inet/examples/veins_inet/omnetpp.ini)
- [subprojects/veins_inet/print-veins_inet-version](subprojects/veins_inet/print-veins_inet-version)
- [subprojects/veins_inet/src/scripts/veins_inet_run.in.py](subprojects/veins_inet/src/scripts/veins_inet_run.in.py)
- [subprojects/veins_inet/src/veins_inet/VeinsInetApplicationBase.cc](subprojects/veins_inet/src/veins_inet/VeinsInetApplicationBase.cc)
- [subprojects/veins_inet/src/veins_inet/VeinsInetApplicationBase.h](subprojects/veins_inet/src/veins_inet/VeinsInetApplicationBase.h)
- [subprojects/veins_inet/src/veins_inet/VeinsInetCar.ned](subprojects/veins_inet/src/veins_inet/VeinsInetCar.ned)
- [subprojects/veins_inet/src/veins_inet/VeinsInetManager.ned](subprojects/veins_inet/src/veins_inet/VeinsInetManager.ned)
- [subprojects/veins_inet/src/veins_inet/VeinsInetMobility.cc](subprojects/veins_inet/src/veins_inet/VeinsInetMobility.cc)
- [subprojects/veins_inet/src/veins_inet/VeinsInetMobility.h](subprojects/veins_inet/src/veins_inet/VeinsInetMobility.h)
- [subprojects/veins_inet/src/veins_inet/VeinsInetMobility.ned](subprojects/veins_inet/src/veins_inet/VeinsInetMobility.ned)
- [subprojects/veins_inet/src/veins_inet/VeinsInetSampleApplication.cc](subprojects/veins_inet/src/veins_inet/VeinsInetSampleApplication.cc)
- [subprojects/veins_inet/src/veins_inet/VeinsInetSampleApplication.h](subprojects/veins_inet/src/veins_inet/VeinsInetSampleApplication.h)
- [subprojects/veins_inet/src/veins_inet/veins_inet.h](subprojects/veins_inet/src/veins_inet/veins_inet.h)
- [subprojects/veins_inet3/.oppbuildspec](subprojects/veins_inet3/.oppbuildspec)
- [subprojects/veins_inet3/configure](subprojects/veins_inet3/configure)
- [subprojects/veins_inet3/print-veins_inet-version](subprojects/veins_inet3/print-veins_inet-version)
- [subprojects/veins_inet3/src/veins_inet/VeinsInetManager.ned](subprojects/veins_inet3/src/veins_inet/VeinsInetManager.ned)
- [subprojects/veins_inet3/src/veins_inet/VeinsInetMobility.cc](subprojects/veins_inet3/src/veins_inet/VeinsInetMobility.cc)
- [subprojects/veins_inet3/src/veins_inet/VeinsInetMobility.h](subprojects/veins_inet3/src/veins_inet/VeinsInetMobility.h)
- [subprojects/veins_inet3/src/veins_inet/veins_inet.h](subprojects/veins_inet3/src/veins_inet/veins_inet.h)
- [subprojects/veins_testsims/configure](subprojects/veins_testsims/configure)

</details>



This document covers the integration between Veins and the INET Framework, which enables the use of INET's comprehensive network protocol stack within Veins vehicular simulations. The integration provides access to INET's IP networking, application frameworks, and advanced wireless models while maintaining Veins' TraCI-based mobility and IEEE 802.11p communication capabilities.

For information about the core Veins wireless communication stack without INET, see [Wireless Communication Stack](#3.2). For basic TraCI integration concepts, see [TraCI and SUMO Integration](#3.1).

## Overview and Architecture

The Veins-INET integration consists of two main subprojects that target different INET Framework versions, providing bridge components that connect Veins' TraCI-based mobility with INET's network stack.

```mermaid
graph TB
    subgraph "INET Framework Integration Architecture"
        subgraph "Veins Core"
            TraCI["TraCIScenarioManager"]
            VeinsMob["TraCIMobility"]
        end
        
        subgraph "Integration Bridge"
            VIM["VeinsInetManager"]
            VIMOB["VeinsInetMobility"]
            VIAPP["VeinsInetApplicationBase"]
        end
        
        subgraph "INET Framework"
            INET_MOB["inet::MobilityBase"]
            INET_APP["inet::ApplicationBase"]
            INET_RADIO["Ieee80211DimensionalRadio"]
            INET_NET["IPv4NetworkLayer"]
        end
        
        subgraph "Application Layer"
            SAMPLE["VeinsInetSampleApplication"]
            CUSTOM["Custom INET Applications"]
        end
    end
    
    TraCI --> VIM
    VIM --> VIMOB
    VIMOB --> INET_MOB
    VIAPP --> INET_APP
    SAMPLE --> VIAPP
    CUSTOM --> VIAPP
    INET_MOB --> INET_RADIO
    INET_APP --> INET_NET
    INET_RADIO --> INET_NET
```

**Sources:** [subprojects/veins_inet/src/veins_inet/VeinsInetManager.ned:35-39](), [subprojects/veins_inet/src/veins_inet/VeinsInetMobility.h:43](), [subprojects/veins_inet/src/veins_inet/VeinsInetApplicationBase.h:38]()

## Version Compatibility and Subprojects

Veins provides two separate INET integration subprojects to handle different INET Framework major versions, each with strict version compatibility requirements.

| Subproject | INET Versions | Location | Purpose |
|------------|---------------|----------|---------|
| `veins_inet` | 4.2.0 - 4.5.4 | `subprojects/veins_inet/` | Current INET 4.x integration |
| `veins_inet3` | 3.6.5 - 3.8.2 | `subprojects/veins_inet3/` | Legacy INET 3.x support |

### Version Checking System

The integration includes compile-time version validation to ensure compatibility:

```mermaid
graph LR
    VH["veins.h"] --> VINH["veins_inet.h"]
    INET_H["inet/common/INETDefs.h"] --> VINH
    VINH --> VERSION_CHECK["Compile-time Version Checks"]
    
    VERSION_CHECK --> VEINS_OK["VEINS_VERSION >= 5.1"]
    VERSION_CHECK --> INET4_OK["INET 4.2.0 - 4.5.4"]
    VERSION_CHECK --> INET3_OK["INET 3.6.5 - 3.8.2"]
```

**Sources:** [subprojects/veins_inet/src/veins_inet/veins_inet.h:34-45](), [subprojects/veins_inet3/src/veins_inet/veins_inet.h:34-45]()

## Configuration and Build System

### Configure Scripts

Each subproject includes a Python-based configuration script that handles dependency detection and makefile generation:

```mermaid
graph TB
    CONFIGURE["configure script"] --> VEINS_CHECK["Veins Version Check"]
    CONFIGURE --> INET_CHECK["INET Version Check"]
    
    VEINS_CHECK --> VEINS_PATH["--with-veins=../../"]
    INET_CHECK --> INET_PATH["--with-inet=../../../inet"]
    
    VEINS_PATH --> MAKEMAKE["opp_makemake flags"]
    INET_PATH --> MAKEMAKE
    MAKEMAKE --> CONFIG_PY["out/config.py"]
    MAKEMAKE --> MAKEFILE["src/Makefile"]
```

The configuration process automatically detects and validates:
- Veins installation path and version (expects 5.3.1)
- INET Framework installation and version compatibility
- Generates appropriate compiler and linker flags

**Sources:** [subprojects/veins_inet/configure:74-149](), [subprojects/veins_inet3/configure:74-147]()

### Makemake Integration

The build system generates flags for linking with both frameworks:

- **Veins integration:** `-I` include paths, `-lveins$(D)` library linking
- **INET integration:** `-I` include paths, `-lINET$(D)` library linking, `-DINET_IMPORT` preprocessor definition
- **NED paths:** Automatic inclusion of both framework NED file directories

**Sources:** [subprojects/veins_inet/configure:93-148]()

## Core Integration Components

### VeinsInetMobility

`VeinsInetMobility` serves as the primary bridge between Veins' TraCI-based mobility and INET's mobility interface system.

```mermaid
graph TB
    subgraph "Mobility Integration Flow"
        TSM["TraCIScenarioManager"]
        TCI["TraCICommandInterface"]
        
        subgraph "VeinsInetMobility"
            PRE_INIT["preInitialize()"]
            NEXT_POS["nextPosition()"]
            GET_POS["getCurrentPosition()"]
            GET_VEL["getCurrentVelocity()"]
        end
        
        subgraph "INET Mobility Interface"
            INET_BASE["inet::MobilityBase"]
            MOB_SIGNAL["mobilityStateChangedSignal"]
        end
        
        APPS["INET Applications"]
    end
    
    TSM --> PRE_INIT
    TSM --> NEXT_POS
    PRE_INIT --> GET_POS
    NEXT_POS --> GET_VEL
    GET_POS --> INET_BASE
    GET_VEL --> INET_BASE
    NEXT_POS --> MOB_SIGNAL
    INET_BASE --> APPS
```

Key responsibilities:
- **Position Updates:** Receives TraCI position data via `nextPosition()` and `preInitialize()`
- **INET Interface:** Implements `getCurrentPosition()`, `getCurrentVelocity()`, `getCurrentAngularPosition()`
- **Signal Emission:** Triggers `mobilityStateChangedSignal` for INET components
- **TraCI Access:** Provides `getVehicleCommandInterface()` for direct SUMO control

**Sources:** [subprojects/veins_inet/src/veins_inet/VeinsInetMobility.h:43-97](), [subprojects/veins_inet/src/veins_inet/VeinsInetMobility.cc:49-84]()

### VeinsInetManager

`VeinsInetManager` extends the standard `TraCIScenarioManagerLaunchd` to create and manage INET-based vehicle nodes instead of traditional Veins nodes.

**Key Features:**
- **Module Type:** Configured via `moduleType` parameter to specify INET vehicle module
- **Node Creation:** Instantiates nodes with INET network stack components
- **Lifecycle Management:** Handles INET application startup/shutdown coordination

**Sources:** [subprojects/veins_inet/src/veins_inet/VeinsInetManager.ned:35-39](), [subprojects/veins_inet/examples/veins_inet/omnetpp.ini:45]()

### VeinsInetApplicationBase

Provides a foundation for applications that combine INET's networking capabilities with Veins' TraCI mobility:

```mermaid
graph LR
    subgraph "Application Base Architecture"
        VIAB["VeinsInetApplicationBase"]
        INET_APP["inet::ApplicationBase"]
        UDP_CB["inet::UdpSocket::ICallback"]
        
        VIAB --> INET_APP
        VIAB --> UDP_CB
        
        subgraph "Integrated Access"
            MOBILITY["VeinsInetMobility*"]
            TRACI["TraCICommandInterface*"]
            VEHICLE["TraCICommandInterface::Vehicle*"]
            TIMER["TimerManager"]
        end
        
        VIAB --> MOBILITY
        VIAB --> TRACI
        VIAB --> VEHICLE
        VIAB --> TIMER
    end
```

**Capabilities:**
- **Network Stack:** UDP socket management and multicast communication
- **TraCI Integration:** Direct access to vehicle commands and mobility data
- **Lifecycle Management:** Proper INET application startup/shutdown handling
- **Timer Support:** Integration with Veins `TimerManager` for event scheduling

**Sources:** [subprojects/veins_inet/src/veins_inet/VeinsInetApplicationBase.h:38-74](), [subprojects/veins_inet/src/veins_inet/VeinsInetApplicationBase.cc:62-94]()

## Example Configuration

### Network Definition

INET integration requires specific network module configuration combining INET and Veins components:

```mermaid
graph TB
    subgraph "Scenario Network"
        RM["Ieee80211DimensionalRadioMedium"]
        MGR["VeinsInetManager"]
        VIS["IntegratedVisualizer"]
        PHY_ENV["PhysicalEnvironment"]
        
        subgraph "Vehicle Nodes"
            CAR["VeinsInetCar"]
            WLAN["wlan[0] Interface"]
            APP["VeinsInetSampleApplication"]
            MOB["VeinsInetMobility"]
        end
    end
    
    RM --> WLAN
    MGR --> CAR
    CAR --> WLAN
    CAR --> APP
    CAR --> MOB
```

**Sources:** [subprojects/veins_inet/examples/veins_inet/Scenario.ned:41-66]()

### Runtime Configuration

Key configuration parameters for INET integration:

| Component | Parameter | Purpose |
|-----------|-----------|---------|
| `VeinsInetManager` | `moduleType` | Specifies INET vehicle module type |
| `wlan[0].radio` | `typename = "Ieee80211DimensionalRadio"` | INET 802.11p radio model |
| `mobility` | `typename = "VeinsInetMobility"` | Mobility bridge component |
| `ipv4.configurator` | `typename = "HostAutoConfigurator"` | Automatic IP configuration |

**Sources:** [subprojects/veins_inet/examples/veins_inet/omnetpp.ini:10-45]()

## Application Development

### Sample Application Structure

The integration includes `VeinsInetSampleApplication` demonstrating key patterns:

```mermaid
graph LR
    subgraph "Application Lifecycle"
        START["startApplication()"]
        TIMER["TimerManager Events"]
        PACKET["processPacket()"]
        SEND["sendPacket()"]
        
        START --> TIMER
        TIMER --> SEND
        PACKET --> SEND
        
        subgraph "TraCI Operations"
            SET_SPEED["traciVehicle->setSpeed()"]
            CHANGE_ROUTE["traciVehicle->changeRoute()"]
        end
        
        TIMER --> SET_SPEED
        PACKET --> CHANGE_ROUTE
    end
```

**Key Application Patterns:**
- **Event Scheduling:** Using `TimerManager` for timed vehicle actions
- **Network Communication:** UDP multicast for vehicle-to-vehicle messaging
- **TraCI Control:** Direct vehicle manipulation via `TraCICommandInterface::Vehicle`
- **Packet Processing:** INET packet handling with custom message types

**Sources:** [subprojects/veins_inet/src/veins_inet/VeinsInetSampleApplication.cc:43-98]()

---

# Page: Obstacle Modeling and Environmental Effects

# Obstacle Modeling and Environmental Effects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/veins/base/modules/BaseMacLayer.cc](src/veins/base/modules/BaseMacLayer.cc)
- [src/veins/base/modules/BaseMacLayer.h](src/veins/base/modules/BaseMacLayer.h)
- [src/veins/base/phyLayer/AnalogueModel.h](src/veins/base/phyLayer/AnalogueModel.h)
- [src/veins/base/toolbox/Signal.cc](src/veins/base/toolbox/Signal.cc)
- [src/veins/base/toolbox/Signal.h](src/veins/base/toolbox/Signal.h)
- [src/veins/base/toolbox/SignalUtils.cc](src/veins/base/toolbox/SignalUtils.cc)
- [src/veins/base/toolbox/SignalUtils.h](src/veins/base/toolbox/SignalUtils.h)
- [src/veins/base/toolbox/Spectrum.cc](src/veins/base/toolbox/Spectrum.cc)
- [src/veins/base/toolbox/Spectrum.h](src/veins/base/toolbox/Spectrum.h)
- [src/veins/base/utils/FindModule.h](src/veins/base/utils/FindModule.h)
- [src/veins/modules/analogueModel/BreakpointPathlossModel.cc](src/veins/modules/analogueModel/BreakpointPathlossModel.cc)
- [src/veins/modules/analogueModel/BreakpointPathlossModel.h](src/veins/modules/analogueModel/BreakpointPathlossModel.h)
- [src/veins/modules/analogueModel/NakagamiFading.cc](src/veins/modules/analogueModel/NakagamiFading.cc)
- [src/veins/modules/analogueModel/NakagamiFading.h](src/veins/modules/analogueModel/NakagamiFading.h)
- [src/veins/modules/analogueModel/PERModel.cc](src/veins/modules/analogueModel/PERModel.cc)
- [src/veins/modules/analogueModel/PERModel.h](src/veins/modules/analogueModel/PERModel.h)
- [src/veins/modules/analogueModel/SimpleObstacleShadowing.cc](src/veins/modules/analogueModel/SimpleObstacleShadowing.cc)
- [src/veins/modules/analogueModel/SimpleObstacleShadowing.h](src/veins/modules/analogueModel/SimpleObstacleShadowing.h)
- [src/veins/modules/analogueModel/SimplePathlossModel.cc](src/veins/modules/analogueModel/SimplePathlossModel.cc)
- [src/veins/modules/analogueModel/SimplePathlossModel.h](src/veins/modules/analogueModel/SimplePathlossModel.h)
- [src/veins/modules/analogueModel/TwoRayInterferenceModel.cc](src/veins/modules/analogueModel/TwoRayInterferenceModel.cc)
- [src/veins/modules/analogueModel/TwoRayInterferenceModel.h](src/veins/modules/analogueModel/TwoRayInterferenceModel.h)
- [src/veins/modules/analogueModel/VehicleObstacleShadowing.cc](src/veins/modules/analogueModel/VehicleObstacleShadowing.cc)
- [src/veins/modules/analogueModel/VehicleObstacleShadowing.h](src/veins/modules/analogueModel/VehicleObstacleShadowing.h)
- [src/veins/modules/obstacle/Obstacle.cc](src/veins/modules/obstacle/Obstacle.cc)
- [src/veins/modules/obstacle/Obstacle.h](src/veins/modules/obstacle/Obstacle.h)
- [src/veins/modules/obstacle/ObstacleControl.cc](src/veins/modules/obstacle/ObstacleControl.cc)
- [src/veins/modules/obstacle/ObstacleControl.h](src/veins/modules/obstacle/ObstacleControl.h)
- [src/veins/modules/obstacle/ObstacleControl.ned](src/veins/modules/obstacle/ObstacleControl.ned)
- [src/veins/modules/utility/BBoxLookup.cc](src/veins/modules/utility/BBoxLookup.cc)
- [src/veins/modules/utility/BBoxLookup.h](src/veins/modules/utility/BBoxLookup.h)
- [src/veins/modules/world/annotations/AnnotationManager.cc](src/veins/modules/world/annotations/AnnotationManager.cc)
- [src/veins/modules/world/annotations/AnnotationManager.h](src/veins/modules/world/annotations/AnnotationManager.h)
- [subprojects/veins_catch/src/SignalRepresentation.cc](subprojects/veins_catch/src/SignalRepresentation.cc)

</details>



This page documents Veins' obstacle modeling system, which simulates how physical obstacles affect radio signal propagation in vehicular networks. The system models obstacles as geometric shapes that attenuate wireless signals based on intersection patterns and material properties.

For information about the general signal processing pipeline, see [Physical Layer and Signal Processing](#3.2.2). For details about analogue models in general, see [Physical Layer and Signal Processing](#3.2.2).

## System Overview

The obstacle modeling system provides realistic wireless propagation effects by:

- Managing collections of geometric obstacles (buildings, terrain features)
- Computing signal attenuation based on obstacle intersections
- Providing efficient spatial lookup for performance optimization
- Supporting both static obstacles and dynamic vehicle obstacles
- Integrating seamlessly with the signal processing pipeline

## Core Architecture

```mermaid
graph TB
    subgraph "Obstacle Management"
        OC["ObstacleControl<br/>Main Controller"]
        OBS["Obstacle<br/>Individual Obstacles"]
        BBOX["BBoxLookup<br/>Spatial Index"]
    end
    
    subgraph "Signal Processing"
        SIG["Signal<br/>Power Spectrum"]
        AML["AnalogueModelList<br/>Processing Chain"]
        SOS["SimpleObstacleShadowing<br/>Static Obstacles"]
        VOS["VehicleObstacleShadowing<br/>Vehicle Obstacles"]
    end
    
    subgraph "Configuration"
        XML["XML Configuration<br/>Obstacle Definitions"]
        TYPES["Obstacle Types<br/>Attenuation Parameters"]
    end
    
    %% Configuration to Management
    XML --> OC
    TYPES --> OC
    
    %% Management relationships
    OC --> OBS
    OC --> BBOX
    
    %% Signal processing relationships
    SIG --> AML
    AML --> SOS
    AML --> VOS
    SOS --> OC
    VOS --> OC
    
    %% Data flow
    OC --> |"calculateAttenuation()"| SOS
    OBS --> |"getIntersections()"| OC
    BBOX --> |"findOverlapping()"| OC
    
    classDef management fill:#e3f2fd
    classDef signal fill:#f3e5f5
    classDef config fill:#e8f5e8
    
    class OC,OBS,BBOX management
    class SIG,AML,SOS,VOS signal
    class XML,TYPES config
```

**Obstacle System Architecture**

The system consists of three main layers: obstacle management handles the geometric and spatial aspects, signal processing applies attenuation effects, and configuration defines obstacle properties and layouts.

Sources: [src/veins/modules/obstacle/ObstacleControl.h:36-125](), [src/veins/modules/analogueModel/SimpleObstacleShadowing.h:40-83](), [src/veins/base/phyLayer/AnalogueModel.h:42-84]()

## Obstacle Representation and Management

### ObstacleControl Module

The `ObstacleControl` module serves as the central coordinator for all obstacle-related functionality:

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `calculateAttenuation()` | Computes multiplicative attenuation factor | sender/receiver positions |
| `getIntersections()` | Finds obstacles intersecting transmission path | returns obstacle/intersection pairs |
| `addFromXml()` | Loads obstacles from configuration | XML obstacle definitions |
| `addFromTypeAndShape()` | Programmatically adds obstacles | obstacle ID, type, shape coordinates |

The module maintains obstacle collections and provides caching for performance optimization.

Sources: [src/veins/modules/obstacle/ObstacleControl.h:43-125](), [src/veins/modules/obstacle/ObstacleControl.cc:52-301]()

### Individual Obstacle Properties

Each `Obstacle` represents a physical obstruction with specific attenuation characteristics:

```mermaid
graph LR
    subgraph "Obstacle Properties"
        ID["id: string<br/>Unique Identifier"]
        TYPE["type: string<br/>Material Type"]
        SHAPE["coords: vector&lt;Coord&gt;<br/>Polygon Vertices"]
        CUT["attenuationPerCut: double<br/>dB per Border Crossing"]
        METER["attenuationPerMeter: double<br/>dB per Meter Inside"]
    end
    
    subgraph "Derived Properties"
        BBOX1["bboxP1: Coord<br/>Bounding Box Min"]
        BBOX2["bboxP2: Coord<br/>Bounding Box Max"]
        VIS["visualRepresentation<br/>AnnotationManager Link"]
    end
    
    subgraph "Intersection Methods"
        CONTAINS["containsPoint()<br/>Point-in-Polygon Test"]
        INTERSECT["getIntersections()<br/>Line-Polygon Intersections"]
    end
    
    ID --> INTERSECT
    TYPE --> CUT
    TYPE --> METER
    SHAPE --> BBOX1
    SHAPE --> BBOX2
    SHAPE --> CONTAINS
    SHAPE --> INTERSECT
```

**Obstacle Data Structure and Methods**

Each obstacle encapsulates geometric shape, material properties, and intersection calculation methods. The bounding box enables spatial optimization.

Sources: [src/veins/modules/obstacle/Obstacle.h:37-72](), [src/veins/modules/obstacle/Obstacle.cc:31-146]()

### Attenuation Calculation

The system calculates signal attenuation using a two-factor model:

1. **Per-Cut Attenuation**: Applied for each obstacle boundary crossing
2. **Per-Meter Attenuation**: Applied based on distance traveled through obstacle interior

```mermaid
sequenceDiagram
    participant Sender
    participant OC as ObstacleControl
    participant BBOX as BBoxLookup
    participant OBS as Obstacle
    participant Receiver
    
    Sender->>OC: calculateAttenuation(senderPos, receiverPos)
    OC->>BBOX: findOverlapping(sender, receiver)
    BBOX-->>OC: candidateObstacles[]
    
    loop For each candidate obstacle
        OC->>OBS: getIntersections(senderPos, receiverPos)
        OBS-->>OC: intersectionPoints[]
        OC->>OBS: containsPoint(senderPos)
        OC->>OBS: containsPoint(receiverPos)
        
        Note over OC: Calculate cuts and distance in obstacle
        Note over OC: attenuation = cuts*perCut + distance*perMeter
        Note over OC: factor *= pow(10, -attenuation/10)
    end
    
    OC-->>Sender: attenuationFactor
```

**Obstacle Attenuation Calculation Sequence**

The calculation process finds relevant obstacles, computes intersection points, and applies the two-factor attenuation model.

Sources: [src/veins/modules/obstacle/ObstacleControl.cc:213-274](), [src/veins/modules/obstacle/Obstacle.cc:108-125]()

## Signal Processing Integration

### AnalogueModel Integration

Obstacle effects integrate into the signal processing pipeline through the `AnalogueModel` interface:

```mermaid
graph TB
    subgraph "Signal Processing Pipeline"
        SIG["Signal<br/>Frequency Domain Power"]
        AML["analogueModelList<br/>Processing Queue"]
        
        subgraph "Obstacle Models"
            SOS["SimpleObstacleShadowing"]
            VOS["VehicleObstacleShadowing"]
        end
        
        subgraph "Other Models"
            PL["SimplePathlossModel"]
            NAK["NakagamiFading"]
            TRI["TwoRayInterferenceModel"]
        end
    end
    
    subgraph "Model Application"
        FILTER["filterSignal()<br/>Apply Attenuation"]
        MULT["signal *= attenuation<br/>Multiplicative Factor"]
    end
    
    SIG --> AML
    AML --> SOS
    AML --> VOS
    AML --> PL
    AML --> NAK
    AML --> TRI
    
    SOS --> FILTER
    VOS --> FILTER
    FILTER --> MULT
    MULT --> SIG
```

**Analogue Model Processing Pipeline**

Obstacle models are part of the analogue model chain that processes signals. Each model applies its effects multiplicatively.

Sources: [src/veins/base/toolbox/Signal.h:250-290](), [src/veins/modules/analogueModel/SimpleObstacleShadowing.cc:38-48]()

### SimpleObstacleShadowing Implementation

The `SimpleObstacleShadowing` class implements obstacle-based signal attenuation:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `filterSignal()` | Applies obstacle attenuation to signal | Calls `ObstacleControl.calculateAttenuation()` |
| Constructor | Links to `ObstacleControl` instance | Requires reference to global obstacle controller |
| `neverIncreasesPower()` | Optimization hint | Returns `true` - only attenuates |

The implementation extracts sender/receiver positions from the signal's POA (Point of Antenna) information and applies the calculated attenuation factor multiplicatively across all frequency components.

Sources: [src/veins/modules/analogueModel/SimpleObstacleShadowing.h:45-82](), [src/veins/modules/analogueModel/SimpleObstacleShadowing.cc:29-48]()

## Spatial Optimization

### BBoxLookup Spatial Index

The `BBoxLookup` class provides efficient spatial queries for obstacle intersection testing:

```mermaid
graph TB
    subgraph "Spatial Grid Structure"
        GRID["Grid Cells<br/>cellSize x cellSize"]
        BBOX_CELL["BBoxCell<br/>{index, count}"]
        BBOX_ARRAY["Bounding Box Array<br/>Contiguous Memory"]
        OBS_LOOKUP["Obstacle Lookup<br/>Parallel Array"]
    end
    
    subgraph "Query Process"
        SENDER["Sender Position"]
        RECEIVER["Receiver Position"]
        BBOX_QUERY["Query Bounding Box<br/>min(sender,receiver) to max(sender,receiver)"]
        CELL_INTERSECT["Cell Intersection Test<br/>Ray-Box Algorithm"]
        CANDIDATE["Candidate Obstacles"]
    end
    
    subgraph "Construction"
        OBSTACLES["Input Obstacles"]
        MAKE_BBOX["makeBBox Function"]
        CELL_ASSIGN["Assign to Grid Cells"]
        FLATTEN["Flatten to Arrays"]
    end
    
    %% Construction flow
    OBSTACLES --> MAKE_BBOX
    MAKE_BBOX --> CELL_ASSIGN
    CELL_ASSIGN --> GRID
    GRID --> BBOX_CELL
    BBOX_CELL --> FLATTEN
    FLATTEN --> BBOX_ARRAY
    FLATTEN --> OBS_LOOKUP
    
    %% Query flow
    SENDER --> BBOX_QUERY
    RECEIVER --> BBOX_QUERY
    BBOX_QUERY --> CELL_INTERSECT
    CELL_INTERSECT --> GRID
    GRID --> CANDIDATE
    BBOX_ARRAY --> CANDIDATE
    OBS_LOOKUP --> CANDIDATE
```

**BBoxLookup Spatial Index Structure and Query Process**

The spatial index uses a regular grid to partition obstacles and enables efficient ray-box intersection testing for query optimization.

Sources: [src/veins/modules/utility/BBoxLookup.h:46-84](), [src/veins/modules/utility/BBoxLookup.cc:93-203]()

### Performance Characteristics

The spatial indexing system provides the following performance benefits:

| Feature | Benefit | Implementation Detail |
|---------|---------|----------------------|
| Grid-based partitioning | O(1) cell lookup | `cellIndex = col + row * numCols` |
| Ray-box intersection | Early rejection | Williams et al. ray-box algorithm |
| Contiguous memory layout | Cache efficiency | All bounding boxes in single array |
| Duplicate handling | Correct results | Obstacles may appear in multiple cells |

The grid cell size is configurable (default 250m) and should be tuned based on obstacle density and typical transmission ranges.

Sources: [src/veins/modules/utility/BBoxLookup.cc:74-87](), [src/veins/modules/obstacle/ObstacleControl.cc:36-44]()

## Configuration and Usage

### XML-based Obstacle Definition

Obstacles are typically defined using XML configuration:

```xml
<obstacles>
  <!-- Define obstacle types with attenuation parameters -->
  <type id="building" db-per-cut="9" db-per-meter="0.4" />
  
  <!-- Define individual obstacles -->
  <poly id="building#0" type="building" color="#F00" 
        shape="16,0 8,13.8564 -8,13.8564 -16,0 -8,-13.8564 8,-13.8564" />
</obstacles>
```

The configuration supports:
- **Type definitions**: Specify attenuation parameters for material types
- **Polygon obstacles**: Define shapes using coordinate sequences
- **Visual properties**: Colors for simulation visualization

Sources: [src/veins/modules/obstacle/ObstacleControl.cc:92-147]()

### Integration with Physical Layer

The obstacle system integrates with the physical layer through the analogue model framework:

1. **Model registration**: Obstacle models are added to the analogue model list
2. **Signal processing**: Models are applied during signal reception
3. **Position tracking**: Sender/receiver positions are extracted from signal POA
4. **Attenuation application**: Computed factors are applied multiplicatively

The system supports both static obstacles (buildings, terrain) and dynamic vehicle obstacles, providing comprehensive environmental modeling for realistic vehicular network simulation.

Sources: [src/veins/base/toolbox/Signal.h:250-290](), [src/veins/modules/analogueModel/VehicleObstacleShadowing.cc:36-61]()

---

# Page: Utilities and Helper Components

# Utilities and Helper Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/veins/base/modules/BaseMacLayer.cc](src/veins/base/modules/BaseMacLayer.cc)
- [src/veins/base/modules/BaseMacLayer.h](src/veins/base/modules/BaseMacLayer.h)
- [src/veins/base/utils/FindModule.h](src/veins/base/utils/FindModule.h)
- [src/veins/modules/obstacle/Obstacle.cc](src/veins/modules/obstacle/Obstacle.cc)
- [src/veins/modules/obstacle/Obstacle.h](src/veins/modules/obstacle/Obstacle.h)
- [src/veins/modules/obstacle/ObstacleControl.cc](src/veins/modules/obstacle/ObstacleControl.cc)
- [src/veins/modules/obstacle/ObstacleControl.h](src/veins/modules/obstacle/ObstacleControl.h)
- [src/veins/modules/obstacle/ObstacleControl.ned](src/veins/modules/obstacle/ObstacleControl.ned)
- [src/veins/modules/utility/BBoxLookup.cc](src/veins/modules/utility/BBoxLookup.cc)
- [src/veins/modules/utility/BBoxLookup.h](src/veins/modules/utility/BBoxLookup.h)
- [src/veins/modules/utility/TimerManager.cc](src/veins/modules/utility/TimerManager.cc)
- [src/veins/modules/utility/TimerManager.h](src/veins/modules/utility/TimerManager.h)
- [src/veins/modules/world/annotations/AnnotationManager.cc](src/veins/modules/world/annotations/AnnotationManager.cc)
- [src/veins/modules/world/annotations/AnnotationManager.h](src/veins/modules/world/annotations/AnnotationManager.h)
- [subprojects/veins_testsims/opp_tests/timermanager/cancel.test](subprojects/veins_testsims/opp_tests/timermanager/cancel.test)
- [subprojects/veins_testsims/opp_tests/timermanager/end.test](subprojects/veins_testsims/opp_tests/timermanager/end.test)
- [subprojects/veins_testsims/opp_tests/timermanager/interval.test](subprojects/veins_testsims/opp_tests/timermanager/interval.test)
- [subprojects/veins_testsims/opp_tests/timermanager/oneshot.test](subprojects/veins_testsims/opp_tests/timermanager/oneshot.test)
- [subprojects/veins_testsims/opp_tests/timermanager/runtest.sh](subprojects/veins_testsims/opp_tests/timermanager/runtest.sh)
- [subprojects/veins_testsims/opp_tests/timermanager/start.test](subprojects/veins_testsims/opp_tests/timermanager/start.test)

</details>



This section covers utility classes and helper components that support simulation development within the Veins framework. These components provide essential infrastructure services including timer management, visual annotations, spatial indexing, and module discovery utilities. For core communication and mobility systems, see [Wireless Communication Stack](#3.2) and [Mobility Management](#3.3). For obstacle modeling specifically, see [Obstacle Modeling and Environmental Effects](#4.2).

## TimerManager System

The `TimerManager` provides a high-level abstraction for managing timed events in OMNeT++ modules, eliminating the need to manually handle self-messages for recurring or delayed operations.

### Architecture Overview

```mermaid
graph TB
    subgraph "Client Module"
        CLIENT["cSimpleModule<br/>Application"]
        HANDLE_MSG["handleMessage()"]
    end
    
    subgraph "TimerManager System"
        TM["TimerManager"]
        TS["TimerSpecification"]
        TMSG["TimerMessage"]
        
        subgraph "Timer Lifecycle"
            CREATE["create()"]
            CALLBACK["Callback Execution"]
            CANCEL["cancel()"]
        end
    end
    
    subgraph "OMNeT++ Framework"
        SCHEDULER["Event Scheduler"]
        SELF_MSG["Self Messages"]
    end
    
    CLIENT -->|"Uses"| TM
    CLIENT -->|"Configures"| TS
    HANDLE_MSG -->|"Delegates"| TM
    TM -->|"Creates"| TMSG
    TM <-->|"Schedules/Cancels"| SCHEDULER
    SCHEDULER -->|"Delivers"| SELF_MSG
    SELF_MSG -->|"Triggers"| CALLBACK
    CREATE -->|"Returns Handle"| CLIENT
    CLIENT -->|"Uses Handle"| CANCEL
    
    TS -->|"Defines Behavior"| CREATE
    TMSG -.->|"Carries Timer ID"| CALLBACK
```

**Timer Specification Configuration**

```mermaid
graph TB
    subgraph "TimerSpecification Builder Pattern"
        TS["TimerSpecification(callback)"]
        
        subgraph "Timing Configuration"
            INTERVAL["interval()"]
            START_REL["relativeStart()"]
            START_ABS["absoluteStart()"]
            END_REL["relativeEnd()"]
            END_ABS["absoluteEnd()"]
            REPS["repetitions()"]
        end
        
        subgraph "Convenience Methods"
            ONESHOT_IN["oneshotIn()"]
            ONESHOT_AT["oneshotAt()"]
            OPEN_END["openEnd()"]
        end
        
        subgraph "Internal State"
            START_MODE["StartMode<br/>(immediate|relative|absolute)"]
            END_MODE["EndMode<br/>(open|repetition|relative|absolute)"]
            GENERATOR["period_generator_"]
            CALLBACK_FUNC["callback_"]
        end
    end
    
    TS --> INTERVAL
    TS --> START_REL
    TS --> START_ABS
    TS --> END_REL
    TS --> END_ABS
    TS --> REPS
    
    INTERVAL --> START_MODE
    START_REL --> START_MODE
    START_ABS --> START_MODE
    
    END_REL --> END_MODE
    END_ABS --> END_MODE
    REPS --> END_MODE
    OPEN_END --> END_MODE
    
    ONESHOT_IN --> START_REL
    ONESHOT_IN --> REPS
    ONESHOT_AT --> START_ABS
    ONESHOT_AT --> REPS
    
    INTERVAL --> GENERATOR
    TS --> CALLBACK_FUNC
```

### Usage Patterns

The `TimerManager` supports several common timing patterns:

| Pattern | Configuration | Use Case |
|---------|---------------|----------|
| **One-shot Timer** | `oneshotIn(delay)` or `oneshotAt(time)` | Single delayed execution |
| **Periodic Timer** | `interval(period).openEnd()` | Recurring events until simulation end |
| **Limited Repetitions** | `interval(period).repetitions(n)` | Fixed number of periodic events |
| **Time-bounded** | `interval(period).absoluteEnd(time)` | Periodic events within time window |
| **Variable Intervals** | `interval(generator_function)` | Dynamic intervals based on function |

### Timer Lifecycle Management

```mermaid
sequenceDiagram
    participant App as "Application Module"
    participant TM as "TimerManager"
    participant OMNeT as "OMNeT++ Scheduler"
    participant CB as "Callback"
    
    App->>TM: create(TimerSpecification)
    TM->>TM: finalize() specification
    TM->>OMNeT: scheduleAt(start_time, TimerMessage)
    TM-->>App: return TimerHandle
    
    Note over OMNeT: Time advances to timer event
    
    OMNeT->>App: handleMessage(TimerMessage)
    App->>TM: handleMessage(TimerMessage)
    TM->>CB: execute callback
    
    alt Timer continues
        TM->>TM: calculate next() occurrence
        TM->>OMNeT: scheduleAt(next_time, TimerMessage)
    else Timer ends
        TM->>OMNeT: cancelAndDelete(TimerMessage)
        TM->>TM: remove from timers_ map
    end
    
    opt Manual cancellation
        App->>TM: cancel(TimerHandle)
        TM->>OMNeT: cancelAndDelete(TimerMessage)
        TM->>TM: remove from timers_ map
    end
```

**Sources:** [src/veins/modules/utility/TimerManager.h:1-267](), [src/veins/modules/utility/TimerManager.cc:1-228](), [subprojects/veins_testsims/opp_tests/timermanager/interval.test:1-94]()

## AnnotationManager System

The `AnnotationManager` provides visual debugging and annotation capabilities, supporting both OMNeT++ canvas rendering and SUMO visualization through TraCI integration.

### Annotation Architecture

```mermaid
graph TB
    subgraph "AnnotationManager Core"
        AM["AnnotationManager"]
        GROUP["Group"]
        
        subgraph "Annotation Types"
            POINT["Point<br/>(pos, color, text)"]
            LINE["Line<br/>(p1, p2, color)"]
            POLYGON["Polygon<br/>(coords, color)"]
        end
        
        subgraph "Rendering Backends"
            OMNET_FIG["OMNeT++ Figures<br/>(cLineFigure, cPolygonFigure)"]
            TRACI_VIZ["TraCI Visualization<br/>(POIs, Polygons)"]
        end
    end
    
    subgraph "Data Sources"
        XML_CONFIG["XML Configuration"]
        RUNTIME_API["Runtime API Calls"]
        OBSTACLE_VIZ["Obstacle Visualization"]
    end
    
    subgraph "External Systems"
        CANVAS["OMNeT++ Canvas"]
        SUMO["SUMO GUI"]
        TRACI["TraCI Interface"]
    end
    
    AM -->|"Manages"| POINT
    AM -->|"Manages"| LINE
    AM -->|"Manages"| POLYGON
    AM -->|"Organizes"| GROUP
    
    POINT -->|"Renders to"| OMNET_FIG
    LINE -->|"Renders to"| OMNET_FIG
    POLYGON -->|"Renders to"| OMNET_FIG
    
    POINT -->|"Sends to"| TRACI_VIZ
    LINE -->|"Sends to"| TRACI_VIZ
    POLYGON -->|"Sends to"| TRACI_VIZ
    
    XML_CONFIG -->|"Loads into"| AM
    RUNTIME_API -->|"Creates in"| AM
    OBSTACLE_VIZ -->|"Visualizes via"| AM
    
    OMNET_FIG -->|"Displays on"| CANVAS
    TRACI_VIZ -->|"Commands"| TRACI
    TRACI -->|"Visualizes in"| SUMO
```

### Annotation Lifecycle and API

```mermaid
graph LR
    subgraph "Creation APIs"
        DRAW_POINT["drawPoint(coord, color, text)"]
        DRAW_LINE["drawLine(p1, p2, color)"]
        DRAW_POLY["drawPolygon(coords, color)"]
        XML_LOAD["addFromXml(xml)"]
    end
    
    subgraph "Management APIs"
        SHOW["show(annotation)"]
        HIDE["hide(annotation)"]
        ERASE["erase(annotation)"]
        SCHEDULE_ERASE["scheduleErase(deltaT, annotation)"]
        CREATE_GROUP["createGroup(title)"]
    end
    
    subgraph "Bulk Operations"
        SHOW_ALL["showAll(group)"]
        HIDE_ALL["hideAll(group)"]
        ERASE_ALL["eraseAll(group)"]
    end
    
    DRAW_POINT --> SHOW
    DRAW_LINE --> SHOW
    DRAW_POLY --> SHOW
    XML_LOAD --> SHOW
    
    SHOW --> HIDE
    HIDE --> SHOW
    HIDE --> ERASE
    SHOW --> ERASE
    
    SCHEDULE_ERASE -.->|"Timer Event"| ERASE
    CREATE_GROUP -.->|"Organizes"| SHOW_ALL
    CREATE_GROUP -.->|"Organizes"| HIDE_ALL
    CREATE_GROUP -.->|"Organizes"| ERASE_ALL
```

**Sources:** [src/veins/modules/world/annotations/AnnotationManager.h:1-186](), [src/veins/modules/world/annotations/AnnotationManager.cc:1-412]()

## Spatial Utilities

### BBoxLookup System

The `BBoxLookup` provides efficient spatial indexing for geometric queries, primarily used by the obstacle system for fast intersection detection.

```mermaid
graph TB
    subgraph "BBoxLookup Architecture"
        subgraph "Input Data"
            OBSTACLES["std::vector<Obstacle*>"]
            BBOX_FUNC["makeBBox(Obstacle*) -> Box"]
            SCENARIO["Scenario Dimensions<br/>(scenarioX, scenarioY)"]
        end
        
        subgraph "Grid Structure"
            GRID["Grid Cells<br/>(cellSize x cellSize)"]
            BBOX_CELLS["std::vector<BBoxCell>"]
            BBOXES["std::vector<Box>"]
            LOOKUP["std::vector<Obstacle*>"]
        end
        
        subgraph "Query Operations"
            FIND_OP["findOverlapping(sender, receiver)"]
            RAY["Ray Intersection Test"]
            CANDIDATES["Candidate Obstacles"]
        end
    end
    
    subgraph "Grid Cell Organization"
        CELL_00["Cell[0,0]"]
        CELL_01["Cell[0,1]"]
        CELL_10["Cell[1,0]"]
        CELL_11["Cell[1,1]"]
        
        INDEX_MAP["BBoxCell Index Mapping<br/>col + row * numCols"]
    end
    
    OBSTACLES --> BBOX_FUNC
    BBOX_FUNC --> BBOXES
    SCENARIO --> GRID
    GRID --> BBOX_CELLS
    BBOXES --> LOOKUP
    
    FIND_OP --> RAY
    RAY --> BBOX_CELLS
    BBOX_CELLS --> CANDIDATES
    CANDIDATES --> LOOKUP
    
    CELL_00 --> INDEX_MAP
    CELL_01 --> INDEX_MAP
    CELL_10 --> INDEX_MAP
    CELL_11 --> INDEX_MAP
    INDEX_MAP --> BBOX_CELLS
```

**Spatial Query Process**

```mermaid
sequenceDiagram
    participant Client as "ObstacleControl"
    participant BBox as "BBoxLookup"
    participant Grid as "Grid Cells"
    participant Ray as "Ray Calculator"
    
    Client->>BBox: findOverlapping(sender, receiver)
    BBox->>BBox: calculate transmission bounding box
    BBox->>Grid: determine affected cells (firstCol, lastCol, firstRow, lastRow)
    BBox->>Ray: makeRay(sender, receiver)
    
    loop For each affected cell
        BBox->>Grid: get BBoxCell at (col, row)
        BBox->>Ray: intersects(ray, cellBox)?
        alt Ray intersects cell
            loop For each bbox in cell
                BBox->>BBox: check bbox overlap with transmission
                BBox->>Ray: intersects(ray, bbox)?
                alt Ray intersects bbox
                    BBox->>BBox: add obstacle to result
                end
            end
        end
    end
    
    BBox-->>Client: return overlapping obstacles
```

**Sources:** [src/veins/modules/utility/BBoxLookup.h:1-85](), [src/veins/modules/utility/BBoxLookup.cc:1-204]()

## Module Discovery Utilities

### FindModule System

The `FindModule` template provides standardized patterns for locating and accessing OMNeT++ modules within the simulation hierarchy.

```mermaid
graph TB
    subgraph "FindModule Template System"
        subgraph "Search Strategies"
            FIND_SUB["findSubModule(top)<br/>Recursive submodule search"]
            FIND_SUBS["findSubModules(top)<br/>All matching submodules"]
            FIND_GLOBAL["findGlobalModule()<br/>Search from system module"]
            FIND_HOST["findHost(module)<br/>Find parent host module"]
        end
        
        subgraph "Access Patterns"
            ACCESS_WRAP["AccessModuleWrap<T><br/>Cached module access"]
            GET_SUBMODS["getSubmodulesOfType<T><br/>Typed submodule collection"]
        end
        
        subgraph "Use Cases"
            PHY_ACCESS["Find PHY layer from MAC"]
            MOBILITY_ACCESS["Find mobility from application"]
            GLOBAL_SERVICES["Access global managers"]
            HOST_CONTEXT["Determine host context"]
        end
    end
    
    subgraph "OMNeT++ Module Hierarchy"
        SYSTEM["System Module"]
        HOST1["Host[0]"]
        HOST2["Host[1]"]
        NIC1["NIC"]
        MAC1["MAC Layer"]
        PHY1["PHY Layer"]
        APP1["Application"]
    end
    
    FIND_SUB -->|"Searches"| HOST1
    FIND_GLOBAL -->|"Starts from"| SYSTEM
    FIND_HOST -->|"Traverses up to"| HOST1
    ACCESS_WRAP -->|"Caches"| GLOBAL_SERVICES
    
    PHY_ACCESS -.->|"Uses"| FIND_SUB
    MOBILITY_ACCESS -.->|"Uses"| FIND_HOST
    GLOBAL_SERVICES -.->|"Uses"| FIND_GLOBAL
    HOST_CONTEXT -.->|"Uses"| FIND_HOST
    
    SYSTEM --> HOST1
    SYSTEM --> HOST2
    HOST1 --> NIC1
    NIC1 --> MAC1
    NIC1 --> PHY1
    HOST1 --> APP1
```

### Integration Patterns

```mermaid
graph TB
    subgraph "Common Utility Integration Patterns"
        subgraph "Base Layer Integration"
            BASE_MAC["BaseMacLayer"]
            TIMER_MGR["TimerManager timers{this}"]
            FIND_PHY["FindModule<MacToPhyInterface*>"]
        end
        
        subgraph "Obstacle System Integration"
            OBS_CTRL["ObstacleControl"]
            BBOX_LOOKUP["BBoxLookup bboxLookup"]
            ANNOTATION_GRP["AnnotationManager::Group*"]
        end
        
        subgraph "Application Integration"
            USER_APP["User Application"]
            TIMER_USAGE["Timer-based Events"]
            ANNOTATION_DEBUG["Debug Annotations"]
            MODULE_ACCESS["Module Discovery"]
        end
    end
    
    subgraph "Utility Services"
        TM_SERVICE["TimerManager"]
        AM_SERVICE["AnnotationManager"]
        FM_SERVICE["FindModule Templates"]
        BL_SERVICE["BBoxLookup"]
    end
    
    BASE_MAC -->|"Owns"| TIMER_MGR
    BASE_MAC -->|"Uses"| FIND_PHY
    TIMER_MGR -->|"Delegates to"| TM_SERVICE
    FIND_PHY -->|"Uses"| FM_SERVICE
    
    OBS_CTRL -->|"Uses"| BBOX_LOOKUP
    OBS_CTRL -->|"Creates"| ANNOTATION_GRP
    BBOX_LOOKUP -->|"Implements"| BL_SERVICE
    ANNOTATION_GRP -->|"Managed by"| AM_SERVICE
    
    USER_APP -->|"Schedules"| TIMER_USAGE
    USER_APP -->|"Creates"| ANNOTATION_DEBUG
    USER_APP -->|"Locates"| MODULE_ACCESS
    TIMER_USAGE -->|"Uses"| TM_SERVICE
    ANNOTATION_DEBUG -->|"Uses"| AM_SERVICE
    MODULE_ACCESS -->|"Uses"| FM_SERVICE
```

**Sources:** [src/veins/base/utils/FindModule.h:1-171](), [src/veins/base/modules/BaseMacLayer.h:1-198](), [src/veins/modules/obstacle/ObstacleControl.h:1-126]()

## Implementation Guidelines

### TimerManager Integration

To integrate `TimerManager` into a module:

1. **Declaration**: Add `TimerManager timers{this}` as a member variable
2. **Message Handling**: Delegate timer messages in `handleMessage()`:
   ```cpp
   void handleMessage(cMessage* msg) override {
       if (timers.handleMessage(msg)) return;
       // Handle other messages
   }
   ```
3. **Timer Creation**: Use builder pattern for configuration:
   ```cpp
   auto handle = timers.create(
       TimerSpecification([this]() { periodicTask(); })
       .interval(1.0).repetitions(10)
   );
   ```

### AnnotationManager Usage

Access the global `AnnotationManager` instance:
```cpp
AnnotationManager* annotations = AnnotationManagerAccess().getIfExists();
if (annotations) {
    auto group = annotations->createGroup("debug");
    annotations->drawLine(pos1, pos2, "red", group);
}
```

### Module Discovery Best Practices

Use appropriate search strategy based on context:
- `findSubModule()` for components within same host
- `findGlobalModule()` for singleton services
- `findHost()` for determining module context
- `AccessModuleWrap<T>` for frequently accessed modules

**Sources:** [subprojects/veins_testsims/opp_tests/timermanager/cancel.test:1-89](), [src/veins/modules/obstacle/ObstacleControl.cc:159-169](), [src/veins/base/modules/BaseMacLayer.cc:54-57]()

---

# Page: Examples and Applications

# Examples and Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/veins/RSUExampleScenario.ned](examples/veins/RSUExampleScenario.ned)
- [examples/veins/omnetpp.ini](examples/veins/omnetpp.ini)
- [src/veins/modules/application/traci/TraCIDemoTrafficLightApp.cc](src/veins/modules/application/traci/TraCIDemoTrafficLightApp.cc)
- [src/veins/modules/application/traci/TraCIDemoTrafficLightApp.h](src/veins/modules/application/traci/TraCIDemoTrafficLightApp.h)
- [src/veins/modules/application/traci/TraCIDemoTrafficLightApp.ned](src/veins/modules/application/traci/TraCIDemoTrafficLightApp.ned)
- [src/veins/modules/mobility/traci/TraCICommandInterface.cc](src/veins/modules/mobility/traci/TraCICommandInterface.cc)
- [src/veins/modules/mobility/traci/TraCICommandInterface.h](src/veins/modules/mobility/traci/TraCICommandInterface.h)
- [src/veins/modules/mobility/traci/TraCIConstants.h](src/veins/modules/mobility/traci/TraCIConstants.h)
- [src/veins/modules/mobility/traci/TraCIScenarioManager.cc](src/veins/modules/mobility/traci/TraCIScenarioManager.cc)
- [src/veins/modules/mobility/traci/TraCIScenarioManager.h](src/veins/modules/mobility/traci/TraCIScenarioManager.h)
- [src/veins/modules/mobility/traci/TraCIScenarioManager.ned](src/veins/modules/mobility/traci/TraCIScenarioManager.ned)
- [src/veins/modules/obstacle/VehicleObstacleControl.cc](src/veins/modules/obstacle/VehicleObstacleControl.cc)
- [src/veins/modules/obstacle/VehicleObstacleControl.h](src/veins/modules/obstacle/VehicleObstacleControl.h)
- [src/veins/modules/obstacle/VehicleObstacleControl.ned](src/veins/modules/obstacle/VehicleObstacleControl.ned)
- [subprojects/veins_inet/examples/veins_inet/Scenario.ned](subprojects/veins_inet/examples/veins_inet/Scenario.ned)
- [subprojects/veins_inet/examples/veins_inet/obstacles.xml](subprojects/veins_inet/examples/veins_inet/obstacles.xml)
- [subprojects/veins_inet/examples/veins_inet/omnetpp.ini](subprojects/veins_inet/examples/veins_inet/omnetpp.ini)
- [subprojects/veins_inet/src/veins_inet/VeinsInetApplicationBase.cc](subprojects/veins_inet/src/veins_inet/VeinsInetApplicationBase.cc)
- [subprojects/veins_inet/src/veins_inet/VeinsInetApplicationBase.h](subprojects/veins_inet/src/veins_inet/VeinsInetApplicationBase.h)
- [subprojects/veins_inet/src/veins_inet/VeinsInetCar.ned](subprojects/veins_inet/src/veins_inet/VeinsInetCar.ned)
- [subprojects/veins_inet/src/veins_inet/VeinsInetManager.ned](subprojects/veins_inet/src/veins_inet/VeinsInetManager.ned)
- [subprojects/veins_inet/src/veins_inet/VeinsInetMobility.cc](subprojects/veins_inet/src/veins_inet/VeinsInetMobility.cc)
- [subprojects/veins_inet/src/veins_inet/VeinsInetMobility.h](subprojects/veins_inet/src/veins_inet/VeinsInetMobility.h)
- [subprojects/veins_inet/src/veins_inet/VeinsInetMobility.ned](subprojects/veins_inet/src/veins_inet/VeinsInetMobility.ned)
- [subprojects/veins_inet/src/veins_inet/VeinsInetSampleApplication.cc](subprojects/veins_inet/src/veins_inet/VeinsInetSampleApplication.cc)
- [subprojects/veins_inet/src/veins_inet/VeinsInetSampleApplication.h](subprojects/veins_inet/src/veins_inet/VeinsInetSampleApplication.h)
- [subprojects/veins_inet3/.oppbuildspec](subprojects/veins_inet3/.oppbuildspec)
- [subprojects/veins_inet3/src/veins_inet/VeinsInetManager.ned](subprojects/veins_inet3/src/veins_inet/VeinsInetManager.ned)
- [subprojects/veins_inet3/src/veins_inet/VeinsInetMobility.cc](subprojects/veins_inet3/src/veins_inet/VeinsInetMobility.cc)
- [subprojects/veins_inet3/src/veins_inet/VeinsInetMobility.h](subprojects/veins_inet3/src/veins_inet/VeinsInetMobility.h)
- [subprojects/veins_testsims/sim/veins_testsims/traci/omnetpp.ini](subprojects/veins_testsims/sim/veins_testsims/traci/omnetpp.ini)
- [subprojects/veins_testsims/src/veins_testsims/traci/TraCITestApp.cc](subprojects/veins_testsims/src/veins_testsims/traci/TraCITestApp.cc)
- [subprojects/veins_testsims/src/veins_testsims/traci/TraCITestApp.h](subprojects/veins_testsims/src/veins_testsims/traci/TraCITestApp.h)

</details>



This page covers the sample applications, example configurations, and demonstration scenarios provided with the Veins framework. These examples serve as reference implementations showcasing different aspects of vehicular networking simulation, from basic V2X communication to advanced INET framework integration.

For information about the core framework architecture and components, see [Core Systems](#3). For details about building and running simulations, see [Getting Started](#2).

## Overview

The Veins framework provides several categories of examples and applications:

- **Basic Veins Examples**: Standalone applications using the core Veins communication stack
- **INET Integration Examples**: Applications demonstrating integration with the INET networking framework  
- **Test Applications**: Comprehensive test suites that exercise TraCI functionality
- **Traffic Infrastructure Examples**: Applications for traffic lights and roadside units

These examples demonstrate key concepts including vehicle-to-vehicle (V2V) communication, vehicle-to-infrastructure (V2I) communication, TraCI integration with SUMO, and realistic networking protocols.

## Basic Veins Examples

### Core Example Applications

The primary example applications in the core Veins framework demonstrate fundamental V2X communication patterns using IEEE 802.11p.

```mermaid
graph TB
    subgraph "Basic Veins Example Architecture"
        subgraph "Vehicle Nodes"
            Car1["node[0]<br/>TraCIDemo11p"]
            Car2["node[1]<br/>TraCIDemo11p"] 
            CarN["node[n]<br/>TraCIDemo11p"]
        end
        
        subgraph "Infrastructure"
            RSU1["rsu[0]<br/>TraCIDemoRSU11p"]
            TLS1["tls[0]<br/>TraCIDemoTrafficLightApp"]
        end
        
        subgraph "Simulation Management"
            TSM["TraCIScenarioManager"]
            SUMO["SUMO Traffic Simulator"]
        end
        
        subgraph "Communication Stack"
            MAC["Mac1609_4<br/>IEEE 802.11p"]
            PHY["PhyLayer80211p"]
        end
    end
    
    Car1 --> MAC
    Car2 --> MAC
    CarN --> MAC
    RSU1 --> MAC
    
    TSM <--> SUMO
    TSM --> Car1
    TSM --> Car2
    TSM --> CarN
    
    MAC --> PHY
```

**Basic Vehicle Application (`TraCIDemo11p`)**
The fundamental vehicle application demonstrates V2V and V2I communication with basic safety messaging and emergency scenarios.

**RSU Application (`TraCIDemoRSU11p`)**  
Roadside unit application that receives and processes messages from vehicles, typically for traffic coordination or information dissemination.

**Traffic Light Application (`TraCIDemoTrafficLightApp`)**
Infrastructure application for traffic light controllers that can communicate with approaching vehicles.

Sources: [examples/veins/omnetpp.ini:102-103](), [examples/veins/omnetpp.ini:64](), [examples/veins/RSUExampleScenario.ned:30-35]()

### Example Configuration Structure

The basic examples use a standardized configuration approach with scenario-specific parameters:

```mermaid
graph LR
    subgraph "Configuration Hierarchy"
        General["[General]<br/>Network: RSUExampleScenario<br/>Simulation: 200s"]
        Manager["TraCI Manager<br/>updateInterval: 1s<br/>port: 9999<br/>autoShutdown: true"]
        Vehicles["Vehicle Configuration<br/>applType: TraCIDemo11p<br/>beacons: optional<br/>accidents: configurable"]
        RSU["RSU Configuration<br/>applType: TraCIDemoRSU11p<br/>position: fixed<br/>beacons: optional"]
        Radio["Radio Configuration<br/>IEEE 802.11p<br/>txPower: 20mW<br/>bitrate: 6Mbps"]
    end
    
    General --> Manager
    General --> Vehicles
    General --> RSU
    General --> Radio
```

Key configuration patterns include:
- **Network Definition**: Uses `RSUExampleScenario` extending base `Scenario`
- **Traffic Integration**: Configured via `launchConfig` XML pointing to SUMO scenarios
- **Communication**: Standard IEEE 802.11p parameters with configurable power and data rates
- **Mobility**: TraCI-controlled movement with accident simulation capabilities

Sources: [examples/veins/omnetpp.ini:9-25](), [examples/veins/omnetpp.ini:40-46](), [examples/veins/omnetpp.ini:78-97]()

### Test Framework Applications

The test framework provides comprehensive validation of TraCI functionality through the `TraCITestApp`:

```mermaid
graph TB
    subgraph "TraCI Test Architecture"
        TestApp["TraCITestApp<br/>testNumber parameter"]
        
        subgraph "Test Categories"
            Mobility["Mobility Tests<br/>getHeading(), getSpeed()"]
            Commands["Command Tests<br/>getVersion(), addVehicle()"]
            Vehicle["Vehicle Control<br/>setSpeed(), changeRoute()"]
            Traffic["Traffic Control<br/>getTrafficlightIds()"]
            Geometry["Geometry Tests<br/>getDistance(), getRoadMapPos()"]
        end
        
        subgraph "TraCI Interface"
            TraCI["TraCICommandInterface"]
            Vehicle_IF["Vehicle Command Interface"]
            TLS_IF["Traffic Light Interface"]
        end
    end
    
    TestApp --> Mobility
    TestApp --> Commands
    TestApp --> Vehicle
    TestApp --> Traffic
    TestApp --> Geometry
    
    Mobility --> TraCI
    Commands --> TraCI
    Vehicle --> Vehicle_IF
    Traffic --> TLS_IF
```

The test application validates over 100 different TraCI operations, including:
- **Version Compatibility**: API version checking and feature detection
- **Vehicle Control**: Speed control, route changes, lane changes, stopping
- **Information Queries**: Position, speed, emissions, waiting times
- **Traffic Management**: Traffic light state queries and control
- **Geometry Operations**: Distance calculations, coordinate conversions

Sources: [subprojects/veins_testsims/src/veins_testsims/traci/TraCITestApp.cc:95-540](), [subprojects/veins_testsims/sim/veins_testsims/traci/omnetpp.ini:101-103]()

## INET Integration Examples

### VeinsInet Sample Application

The VeinsInet integration demonstrates realistic networking protocols by combining Veins mobility with INET's network stack:

```mermaid
graph TB
    subgraph "VeinsInet Application Architecture"
        subgraph "Application Layer"
            SampleApp["VeinsInetSampleApplication<br/>UDP-based messaging"]
        end
        
        subgraph "INET Network Stack"
            App["Application Layer<br/>UdpBasicApp base"]
            UDP["UDP Transport"]
            IP["IPv4 Network Layer"]
            MAC_INET["IEEE 802.11p MAC"]
            PHY_INET["Ieee80211DimensionalRadio"]
        end
        
        subgraph "Veins Integration"
            Mobility["VeinsInetMobility"]
            Manager["VeinsInetManager"]
            TraCI_IF["TraCI Interface"]
        end
        
        subgraph "Traffic Simulation"
            SUMO_SIM["SUMO Traffic Simulator"]
        end
    end
    
    SampleApp --> App
    App --> UDP
    UDP --> IP
    IP --> MAC_INET
    MAC_INET --> PHY_INET
    
    Manager --> Mobility
    Mobility --> TraCI_IF
    TraCI_IF <--> SUMO_SIM
    
    SampleApp --> Mobility
```

**Key Integration Features:**
- **Real Network Protocols**: Full TCP/IP stack with UDP multicast messaging
- **IP Auto-configuration**: Automatic IPv4 address assignment and multicast group membership
- **Physical Layer Modeling**: Dimensional radio modeling with obstacle loss
- **Visualization Support**: 2D canvas and 3D OSG visualization capabilities

Sources: [subprojects/veins_inet/src/veins_inet/VeinsInetSampleApplication.cc:43-99](), [subprojects/veins_inet/examples/veins_inet/omnetpp.ini:9-11]()

### VeinsInet Example Scenario

The example demonstrates practical V2X communication patterns:

```mermaid
graph LR
    subgraph "Accident Detection Scenario"
        subgraph "t=20s"
            Vehicle0["Vehicle[0]<br/>Detects Accident<br/>Stops Movement"]
            Broadcast1["Broadcasts<br/>Accident Message<br/>UDP Multicast"]
        end
        
        subgraph "t=20s+"
            OtherVehicles["Other Vehicles<br/>Receive Message<br/>Change Route"]
            Relay["Message Relay<br/>Forward Once<br/>Prevent Flooding"]
        end
        
        subgraph "t=50s"
            Recovery["Vehicle[0]<br/>Resumes Movement<br/>setSpeed(-1)"]
        end
    end
    
    Vehicle0 --> Broadcast1
    Broadcast1 --> OtherVehicles
    OtherVehicles --> Relay
    Vehicle0 --> Recovery
```

The scenario showcases:
- **Event-driven Communication**: Accident detection triggers emergency messaging
- **Route Adaptation**: Vehicles receiving warnings change routes to avoid congestion
- **Message Flooding Control**: Each vehicle forwards accident messages only once
- **Dynamic Recovery**: Automatic resumption of normal operation after incidents

Sources: [subprojects/veins_inet/src/veins_inet/VeinsInetSampleApplication.cc:45-68](), [subprojects/veins_inet/src/veins_inet/VeinsInetSampleApplication.cc:82-98]()

### Configuration and Network Setup

VeinsInet examples require specific INET framework integration:

```mermaid
graph TB
    subgraph "VeinsInet Configuration Structure"
        subgraph "Network Components"
            RadioMedium["Ieee80211DimensionalRadioMedium<br/>Physical propagation"]
            PhysEnv["PhysicalEnvironment<br/>Obstacle modeling"]
            Visualizer["IntegratedVisualizer<br/>2D/3D rendering"]
        end
        
        subgraph "Vehicle Configuration"
            Radio["802.11p Radio<br/>5.9GHz, 10MHz, 20mW"]
            Network["Network Config<br/>IPv4 autoconfiguration<br/>Multicast: 224.0.0.1"]
            Mobility_Config["Mobility<br/>VeinsInetMobility<br/>TraCI integration"]
        end
        
        subgraph "Manager Setup"
            VIM["VeinsInetManager<br/>extends TraCIScenarioManagerLaunchd"]
            LaunchConfig["Launch Configuration<br/>square.launchd.xml"]
        end
    end
    
    RadioMedium --> Radio
    PhysEnv --> RadioMedium
    Network --> Radio
    Mobility_Config --> VIM
    VIM --> LaunchConfig
```

**Configuration Highlights:**
- **Radio Medium**: Dimensional modeling with obstacle loss calculations
- **Network Layer**: Host auto-configurator for IPv4 and multicast setup  
- **Visualization**: Integrated canvas and OSG visualizers with customizable views
- **Traffic Integration**: Extended scenario manager with INET-specific vehicle types

Sources: [subprojects/veins_inet/examples/veins_inet/omnetpp.ini:31-45](), [subprojects/veins_inet/examples/veins_inet/Scenario.ned:47-58](), [subprojects/veins_inet/src/veins_inet/VeinsInetManager.ned:35-39]()

---

# Page: Basic Veins Examples

# Basic Veins Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [bin/veins_launchd](bin/veins_launchd)
- [configure](configure)
- [doc/manual/manual.md](doc/manual/manual.md)
- [doc/manual/timermanager.md](doc/manual/timermanager.md)
- [doc/version.sh](doc/version.sh)
- [doxy.cfg](doxy.cfg)
- [examples/veins/RSUExampleScenario.ned](examples/veins/RSUExampleScenario.ned)
- [examples/veins/omnetpp.ini](examples/veins/omnetpp.ini)
- [format-code.sh](format-code.sh)
- [run](run)
- [src/scripts/veins_run.in.py](src/scripts/veins_run.in.py)
- [src/veins/modules/application/traci/TraCIDemoTrafficLightApp.cc](src/veins/modules/application/traci/TraCIDemoTrafficLightApp.cc)
- [src/veins/modules/application/traci/TraCIDemoTrafficLightApp.h](src/veins/modules/application/traci/TraCIDemoTrafficLightApp.h)
- [src/veins/modules/application/traci/TraCIDemoTrafficLightApp.ned](src/veins/modules/application/traci/TraCIDemoTrafficLightApp.ned)
- [src/veins/modules/mobility/traci/TraCICommandInterface.cc](src/veins/modules/mobility/traci/TraCICommandInterface.cc)
- [src/veins/modules/mobility/traci/TraCICommandInterface.h](src/veins/modules/mobility/traci/TraCICommandInterface.h)
- [src/veins/modules/mobility/traci/TraCIConstants.h](src/veins/modules/mobility/traci/TraCIConstants.h)
- [src/veins/modules/mobility/traci/TraCIScenarioManager.cc](src/veins/modules/mobility/traci/TraCIScenarioManager.cc)
- [src/veins/modules/mobility/traci/TraCIScenarioManager.h](src/veins/modules/mobility/traci/TraCIScenarioManager.h)
- [src/veins/modules/mobility/traci/TraCIScenarioManager.ned](src/veins/modules/mobility/traci/TraCIScenarioManager.ned)
- [src/veins/modules/obstacle/VehicleObstacleControl.cc](src/veins/modules/obstacle/VehicleObstacleControl.cc)
- [src/veins/modules/obstacle/VehicleObstacleControl.h](src/veins/modules/obstacle/VehicleObstacleControl.h)
- [src/veins/modules/obstacle/VehicleObstacleControl.ned](src/veins/modules/obstacle/VehicleObstacleControl.ned)
- [subprojects/veins_catch/Makefile](subprojects/veins_catch/Makefile)
- [subprojects/veins_catch/bin/.keep](subprojects/veins_catch/bin/.keep)
- [subprojects/veins_catch/run](subprojects/veins_catch/run)
- [subprojects/veins_catch/src/makefrag](subprojects/veins_catch/src/makefrag)
- [subprojects/veins_inet/Makefile](subprojects/veins_inet/Makefile)
- [subprojects/veins_inet3/Makefile](subprojects/veins_inet3/Makefile)
- [subprojects/veins_inet3/examples/veins_inet/run](subprojects/veins_inet3/examples/veins_inet/run)
- [subprojects/veins_testsims/Makefile](subprojects/veins_testsims/Makefile)
- [subprojects/veins_testsims/sim/veins_testsims/traci/omnetpp.ini](subprojects/veins_testsims/sim/veins_testsims/traci/omnetpp.ini)
- [subprojects/veins_testsims/sim/veins_testsims/traci/run](subprojects/veins_testsims/sim/veins_testsims/traci/run)
- [subprojects/veins_testsims/src/veins_testsims/traci/TraCITestApp.cc](subprojects/veins_testsims/src/veins_testsims/traci/TraCITestApp.cc)
- [subprojects/veins_testsims/src/veins_testsims/traci/TraCITestApp.h](subprojects/veins_testsims/src/veins_testsims/traci/TraCITestApp.h)
- [sumo-launchd.py](sumo-launchd.py)

</details>



This page covers simple vehicular communication examples using the core Veins framework without INET integration. These examples demonstrate fundamental concepts like vehicle-to-vehicle communication, roadside unit (RSU) integration, traffic light coordination, and TraCI command interface usage. For examples showing VeinsInetSampleApplication and network layer integration with realistic protocol stacks, see [INET Integration Examples](#5.2).

## Example Scenarios Overview

The basic Veins examples are primarily located in the `examples/veins/` directory and demonstrate core functionality using IEEE 802.11p wireless communication directly without higher-layer network protocols.

```mermaid
graph TB
    subgraph "RSUExampleScenario Network"
        RSU["rsu[0]: RSU<br/>TraCIDemoRSU11p"]
        TLS["tls[0]: TrafficLight<br/>TraCIDemoTrafficLightApp"]
        NODES["node[*]: Car<br/>TraCIDemo11p"]
    end
    
    subgraph "Core Components"
        MANAGER["TraCIScenarioManager<br/>Vehicle lifecycle mgmt"]
        SUMO["SUMO Traffic Simulator<br/>Vehicle movement"]
        MAC["Mac1609_4<br/>IEEE 802.11p"]
    end
    
    subgraph "Applications"
        DEMO_APP["TraCIDemo11p<br/>Basic vehicle app"]
        RSU_APP["TraCIDemoRSU11p<br/>Roadside unit app"]
        TL_APP["TraCIDemoTrafficLightApp<br/>Traffic light app"]
    end
    
    MANAGER -->|"Creates/manages"| NODES
    MANAGER -->|"Creates/manages"| RSU
    MANAGER -->|"Creates/manages"| TLS
    SUMO -->|"TraCI protocol"| MANAGER
    NODES -->|"Messages"| RSU
    NODES -->|"Messages"| TLS
    DEMO_APP -->|"Implements"| NODES
    RSU_APP -->|"Implements"| RSU
    TL_APP -->|"Implements"| TLS
```

Sources: [examples/veins/RSUExampleScenario.ned:23-36](), [examples/veins/omnetpp.ini:9-130]()

## Basic Vehicle Communication Example

The `TraCIDemo11p` application demonstrates fundamental vehicle-to-vehicle communication patterns using IEEE 802.11p.

```mermaid
sequenceDiagram
    participant V1 as "Vehicle node[0]<br/>TraCIDemo11p"
    participant V2 as "Vehicle node[1]<br/>TraCIDemo11p"
    participant RSU as "rsu[0]<br/>TraCIDemoRSU11p"
    participant MAC as "Mac1609_4"
    
    Note over V1,RSU: Basic Message Exchange
    V1->>MAC: sendDown(BeaconMessage)
    MAC->>V2: receiveFrame(802.11p)
    MAC->>RSU: receiveFrame(802.11p)
    V2->>MAC: sendDown(ResponseMessage)
    MAC->>V1: receiveFrame(802.11p)
    
    Note over V1,RSU: Data on Service Channel
    V1->>MAC: sendDown(DataMessage, SCH)
    MAC->>RSU: receiveFrame(SCH)
    RSU->>MAC: sendDown(AckMessage, SCH)
    MAC->>V1: receiveFrame(SCH)
```

The basic configuration enables simple beaconing and data exchange:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `*.node[*].applType` | `"TraCIDemo11p"` | Vehicle application type |
| `*.node[*].appl.sendBeacons` | `false` (default) | Disable periodic beacons |
| `*.node[*].appl.dataOnSch` | `false` (default) | Send data on CCH |
| `*.node[*].appl.beaconInterval` | `1s` | Beacon transmission period |

Sources: [examples/veins/omnetpp.ini:102-107](), [examples/veins/omnetpp.ini:121-128]()

## RSU Integration Example

The RSU (Road Side Unit) demonstrates infrastructure-to-vehicle communication using the same IEEE 802.11p MAC layer but with different application logic.

```mermaid
graph LR
    subgraph "RSU Configuration"
        RSU_POS["Position: (2000,2000,3)"]
        RSU_APP["TraCIDemoRSU11p<br/>applType"]
        RSU_BEACON["sendBeacons: configurable"]
        RSU_POWER["txPower: 20mW"]
    end
    
    subgraph "Communication Range"
        RANGE["maxInterfDist: 2600m"]
        DIRECT["sendDirect: true"]
    end
    
    subgraph "Vehicle Nodes"
        V1["node[0]"]
        V2["node[1]"]
        VN["node[n]"]
    end
    
    RSU_POS --> RSU_APP
    RSU_APP --> RANGE
    RANGE -.->|"Wireless link"| V1
    RANGE -.->|"Wireless link"| V2
    RANGE -.->|"Wireless link"| VN
```

RSU-specific configuration parameters:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `*.rsu[0].mobility.x` | `2000` | Fixed RSU position X |
| `*.rsu[0].mobility.y` | `2000` | Fixed RSU position Y |
| `*.rsu[0].mobility.z` | `3` | RSU antenna height |
| `*.rsu[*].applType` | `"TraCIDemoRSU11p"` | RSU application type |
| `*.connectionManager.maxInterfDist` | `2600m` | Communication range |

Sources: [examples/veins/omnetpp.ini:60-72](), [examples/veins/omnetpp.ini:78-81]()

## Traffic Light Integration

The traffic light integration demonstrates coordination between SUMO traffic simulation and OMNeT++ communication simulation through TraCI.

```mermaid
graph TB
    subgraph "SUMO Traffic Simulation"
        TL_SUMO["Traffic Light '10'<br/>Signal phases & timing"]
        JUNCTION["Junction control<br/>Vehicle flow"]
    end
    
    subgraph "OMNeT++ Simulation"
        TL_MODULE["tls[0]: TrafficLight<br/>Communication module"]
        TL_APP["TraCIDemoTrafficLightApp<br/>Application logic"]
        TL_MOBILITY["BaseMobility<br/>Fixed position"]
    end
    
    subgraph "Vehicle Communication"
        VEHICLES["Vehicle nodes<br/>Receive TL messages"]
        TL_MESSAGES["Traffic light status<br/>Phase notifications"]
    end
    
    TL_SUMO <-->|"TraCI protocol<br/>Phase updates"| TL_MODULE
    TL_MODULE --> TL_APP
    TL_MODULE --> TL_MOBILITY
    TL_APP -->|"802.11p messages"| TL_MESSAGES
    TL_MESSAGES --> VEHICLES
    JUNCTION -->|"Controls"| TL_SUMO
```

Traffic light configuration:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `*.manager.trafficLightModuleType` | `"org.car2x.veins.nodes.TrafficLight"` | TL module type |
| `*.tls[*].applType` | `"org.car2x.veins.modules.application.traci.TraCIDemoTrafficLightApp"` | TL application |
| `*.tls[*].mobility.z` | `3` | Traffic light height |
| `*.manager.trafficLightFilter` | `""` | Which TLs to instantiate |

Sources: [examples/veins/omnetpp.ini:45-53](), [src/veins/modules/application/traci/TraCIDemoTrafficLightApp.ned:23-36]()

## TraCI Command Interface Usage Patterns

The `TraCITestApp` provides comprehensive examples of TraCI command interface usage for vehicle control and information retrieval.

```mermaid
graph LR
    subgraph "Vehicle Control Commands"
        SPEED["setSpeed()<br/>setMaxSpeed()"]
        ROUTE["changeRoute()<br/>newRoute()"]
        STOP["stopAt()<br/>slowDown()"]
        COLOR["setColor()<br/>Visual changes"]
    end
    
    subgraph "Information Queries"
        POS["getRoadId()<br/>getLaneId()"]
        STATE["getSpeed()<br/>getAngle()"]
        ENV["getLeader()<br/>getNextTls()"]
        EMISSIONS["getCO2Emissions()<br/>getFuelConsumption()"]
    end
    
    subgraph "TraCICommandInterface"
        VEHICLE_CMD["vehicle(nodeId)<br/>Vehicle commands"]
        GENERAL_CMD["General commands<br/>addVehicle(), getDistance()"]
    end
    
    VEHICLE_CMD --> SPEED
    VEHICLE_CMD --> ROUTE
    VEHICLE_CMD --> STOP
    VEHICLE_CMD --> COLOR
    VEHICLE_CMD --> POS
    VEHICLE_CMD --> STATE
    VEHICLE_CMD --> ENV
    VEHICLE_CMD --> EMISSIONS
    GENERAL_CMD --> VEHICLE_CMD
```

Common TraCI usage patterns from the test application:

| Operation | Method | Example Usage |
|-----------|--------|---------------|
| Speed control | `traciVehicle->setSpeed(0)` | Stop vehicle |
| Route modification | `traciVehicle->changeRoute("42", 9999)` | Avoid edge "42" |
| Position queries | `traciVehicle->getRoadId()` | Get current road |
| Leader detection | `traciVehicle->getLeader(1000)` | Find vehicle ahead |
| Traffic lights | `traciVehicle->getNextTls()` | Get upcoming TL info |

Sources: [subprojects/veins_testsims/src/veins_testsims/traci/TraCITestApp.cc:276-535](), [src/veins/modules/mobility/traci/TraCICommandInterface.h:149-312]()

## Configuration Patterns

Basic Veins examples follow common configuration patterns for IEEE 802.11p wireless communication and TraCI integration.

```mermaid
graph TB
    subgraph "Network Configuration"
        SCENARIO["RSUExampleScenario<br/>Network definition"]
        PLAYGROUND["playgroundSize: 2500x2500m<br/>Simulation area"]
        TIMELIMIT["sim-time-limit: 200s<br/>Simulation duration"]
    end
    
    subgraph "TraCI Configuration"
        MANAGER_UPDATE["updateInterval: 1s<br/>Position sync rate"]
        MANAGER_HOST["host: localhost, port: 9999<br/>SUMO connection"]
        MODULE_TYPE["moduleType: org.car2x.veins.nodes.Car<br/>Vehicle module"]
        AUTO_SHUTDOWN["autoShutdown: true<br/>End when no vehicles"]
    end
    
    subgraph "802.11p Configuration"
        TX_POWER["txPower: 20mW<br/>Transmission power"]
        BITRATE["bitrate: 6Mbps<br/>Data rate"]
        NOISE_FLOOR["noiseFloor: -98dBm<br/>Receiver sensitivity"]
        CHANNEL_SWITCH["useServiceChannel: false<br/>CCH only by default"]
    end
    
    SCENARIO --> MANAGER_UPDATE
    MANAGER_UPDATE --> TX_POWER
```

Essential configuration sections:

| Section | Purpose | Key Parameters |
|---------|---------|----------------|
| `[General]` | Global simulation settings | `network`, `sim-time-limit` |
| `*.manager.*` | TraCI scenario management | `updateInterval`, `moduleType` |
| `*.**.nic.mac1609_4.*` | IEEE 802.11p MAC settings | `txPower`, `bitrate` |
| `*.**.nic.phy80211p.*` | Physical layer settings | `minPowerLevel`, `noiseFloor` |
| `*.node[*].appl.*` | Application layer settings | `sendBeacons`, `dataOnSch` |

Sources: [examples/veins/omnetpp.ini:1-130](), [examples/veins/RSUExampleScenario.ned:27-36]()

---

# Page: INET Integration Examples

# INET Integration Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [subprojects/veins_inet/examples/veins_inet/Scenario.ned](subprojects/veins_inet/examples/veins_inet/Scenario.ned)
- [subprojects/veins_inet/examples/veins_inet/obstacles.xml](subprojects/veins_inet/examples/veins_inet/obstacles.xml)
- [subprojects/veins_inet/examples/veins_inet/omnetpp.ini](subprojects/veins_inet/examples/veins_inet/omnetpp.ini)
- [subprojects/veins_inet/src/veins_inet/VeinsInetApplicationBase.cc](subprojects/veins_inet/src/veins_inet/VeinsInetApplicationBase.cc)
- [subprojects/veins_inet/src/veins_inet/VeinsInetApplicationBase.h](subprojects/veins_inet/src/veins_inet/VeinsInetApplicationBase.h)
- [subprojects/veins_inet/src/veins_inet/VeinsInetCar.ned](subprojects/veins_inet/src/veins_inet/VeinsInetCar.ned)
- [subprojects/veins_inet/src/veins_inet/VeinsInetManager.ned](subprojects/veins_inet/src/veins_inet/VeinsInetManager.ned)
- [subprojects/veins_inet/src/veins_inet/VeinsInetMobility.cc](subprojects/veins_inet/src/veins_inet/VeinsInetMobility.cc)
- [subprojects/veins_inet/src/veins_inet/VeinsInetMobility.h](subprojects/veins_inet/src/veins_inet/VeinsInetMobility.h)
- [subprojects/veins_inet/src/veins_inet/VeinsInetMobility.ned](subprojects/veins_inet/src/veins_inet/VeinsInetMobility.ned)
- [subprojects/veins_inet/src/veins_inet/VeinsInetSampleApplication.cc](subprojects/veins_inet/src/veins_inet/VeinsInetSampleApplication.cc)
- [subprojects/veins_inet/src/veins_inet/VeinsInetSampleApplication.h](subprojects/veins_inet/src/veins_inet/VeinsInetSampleApplication.h)
- [subprojects/veins_inet3/.oppbuildspec](subprojects/veins_inet3/.oppbuildspec)
- [subprojects/veins_inet3/src/veins_inet/VeinsInetManager.ned](subprojects/veins_inet3/src/veins_inet/VeinsInetManager.ned)
- [subprojects/veins_inet3/src/veins_inet/VeinsInetMobility.cc](subprojects/veins_inet3/src/veins_inet/VeinsInetMobility.cc)
- [subprojects/veins_inet3/src/veins_inet/VeinsInetMobility.h](subprojects/veins_inet3/src/veins_inet/VeinsInetMobility.h)

</details>



This document covers practical examples demonstrating how to use Veins with the INET Framework to create realistic vehicular network simulations. These examples show how to combine INET's comprehensive network stack with Veins' TraCI-based vehicle mobility and IEEE 802.11p communication capabilities.

For basic Veins examples without INET integration, see [Basic Veins Examples](#5.1). For detailed information about the INET integration architecture, see [INET Framework Integration](#4.1).

## Example Architecture Overview

The INET integration examples demonstrate a complete vehicular communication system that combines multiple frameworks and technologies:

```mermaid
graph TB
    subgraph "SUMO Traffic Simulation"
        SUMO_SIM["SUMO Simulation"]
        VEHICLES["Vehicle Movement"]
        ROADS["Road Network"]
    end
    
    subgraph "OMNeT++ with INET Framework"
        subgraph "Network Scenario"
            RADIO_MEDIUM["Ieee80211DimensionalRadioMedium"]
            MANAGER["VeinsInetManager"]
            PHYS_ENV["PhysicalEnvironment"]
            VISUALIZER["IntegratedVisualizer"]
        end
        
        subgraph "Vehicle Nodes"
            CAR_NODE["VeinsInetCar"]
            MOBILITY["VeinsInetMobility"]
            APP["VeinsInetSampleApplication"]
            RADIO["Ieee80211DimensionalRadio"]
            UDP_STACK["UDP/IPv4 Network Stack"]
        end
    end
    
    subgraph "Configuration Files"
        OMNET_INI["omnetpp.ini"]
        SCENARIO_NED["Scenario.ned"]
        OBSTACLES_XML["obstacles.xml"]
        LAUNCH_XML["square.launchd.xml"]
    end
    
    %% Connections
    SUMO_SIM <-->|"TraCI Protocol"| MANAGER
    MANAGER -->|"Creates/Updates"| CAR_NODE
    MANAGER -->|"Position Updates"| MOBILITY
    APP -->|"TraCI Commands"| MANAGER
    APP <-->|"UDP Messages"| UDP_STACK
    UDP_STACK <-->|"802.11p Frames"| RADIO
    RADIO <-->|"Radio Signals"| RADIO_MEDIUM
    PHYS_ENV -->|"Obstacle Effects"| RADIO_MEDIUM
    
    %% Configuration
    OMNET_INI -.->|"Configures"| CAR_NODE
    SCENARIO_NED -.->|"Defines"| RADIO_MEDIUM
    OBSTACLES_XML -.->|"Defines"| PHYS_ENV
    LAUNCH_XML -.->|"Configures"| SUMO_SIM
```

**Sources:** [subprojects/veins_inet/examples/veins_inet/Scenario.ned:41-66](), [subprojects/veins_inet/examples/veins_inet/omnetpp.ini:1-53]()

## Core INET Integration Components

The following diagram shows the key C++ classes and their relationships in the INET integration:

```mermaid
graph TB
    subgraph "INET Framework Base Classes"
        INET_APP_BASE["inet::ApplicationBase"]
        INET_MOBILITY_BASE["inet::MobilityBase"]
        INET_ADHOC_HOST["inet::AdhocHost"]
        INET_UDP_SOCKET["inet::UdpSocket"]
    end
    
    subgraph "Veins Core Integration"
        TRACI_MANAGER["TraCIScenarioManager"]
        TRACI_CMD["TraCICommandInterface"]
        TIMER_MGR["TimerManager"]
    end
    
    subgraph "VeinsInet Bridge Classes"
        VEINS_INET_MANAGER["VeinsInetManager"]
        VEINS_INET_MOBILITY["VeinsInetMobility"]
        VEINS_INET_APP_BASE["VeinsInetApplicationBase"]
        VEINS_INET_SAMPLE_APP["VeinsInetSampleApplication"]
        VEINS_INET_CAR["VeinsInetCar"]
    end
    
    %% Inheritance relationships
    INET_MOBILITY_BASE -->|"extends"| VEINS_INET_MOBILITY
    INET_APP_BASE -->|"extends"| VEINS_INET_APP_BASE
    INET_ADHOC_HOST -->|"extends"| VEINS_INET_CAR
    VEINS_INET_APP_BASE -->|"extends"| VEINS_INET_SAMPLE_APP
    
    %% Composition relationships
    VEINS_INET_MANAGER -->|"creates"| VEINS_INET_CAR
    VEINS_INET_CAR o-->|"contains"| VEINS_INET_MOBILITY
    VEINS_INET_CAR o-->|"contains"| VEINS_INET_SAMPLE_APP
    VEINS_INET_APP_BASE o-->|"uses"| INET_UDP_SOCKET
    VEINS_INET_APP_BASE o-->|"uses"| TIMER_MGR
    
    %% Interface relationships
    VEINS_INET_MOBILITY -->|"accesses"| TRACI_MANAGER
    VEINS_INET_MOBILITY -->|"uses"| TRACI_CMD
    VEINS_INET_APP_BASE -->|"accesses"| VEINS_INET_MOBILITY
```

**Sources:** [subprojects/veins_inet/src/veins_inet/VeinsInetApplicationBase.h:38-74](), [subprojects/veins_inet/src/veins_inet/VeinsInetMobility.h:43-98](), [subprojects/veins_inet/src/veins_inet/VeinsInetCar.ned:31-38]()

## Sample Application Implementation

The `VeinsInetSampleApplication` demonstrates key integration patterns between INET networking and Veins vehicle control:

### Application Lifecycle and Vehicle Control

The sample application implements a realistic accident scenario where one vehicle stops and broadcasts an accident message:

```mermaid
sequenceDiagram
    participant App as "VeinsInetSampleApplication"
    participant Timer as "TimerManager"
    participant TraCI as "TraCICommandInterface"
    participant UDP as "UdpSocket"
    participant Other as "Other Vehicles"
    
    App->>Timer: Schedule stop at t=20s
    Timer->>App: Timer callback at t=20s
    App->>TraCI: setSpeed(0) - stop vehicle
    App->>UDP: Send accident message
    UDP->>Other: Broadcast packet
    Other->>App: Receive accident packet
    App->>TraCI: changeRoute() to accident location
    App->>Timer: Schedule resume at t=50s
    Timer->>App: Timer callback at t=50s
    App->>TraCI: setSpeed(-1) - resume normal speed
```

**Sources:** [subprojects/veins_inet/src/veins_inet/VeinsInetSampleApplication.cc:44-71](), [subprojects/veins_inet/src/veins_inet/VeinsInetSampleApplication.cc:82-99]()

### Integration with INET Network Stack

The `VeinsInetApplicationBase` provides the foundation for INET integration:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `UdpSocket` | Network communication | `bind()`, `sendTo()`, `joinLocalMulticastGroups()` |
| `VeinsInetMobility` | Vehicle position/control | `getVehicleCommandInterface()`, `getCurrentPosition()` |
| `TimerManager` | Event scheduling | `create()`, `handleMessage()` |
| `TraCICommandInterface` | SUMO vehicle control | `setSpeed()`, `changeRoute()`, `getRoadId()` |

**Sources:** [subprojects/veins_inet/src/veins_inet/VeinsInetApplicationBase.cc:62-94](), [subprojects/veins_inet/src/veins_inet/VeinsInetApplicationBase.h:40-48]()

## Configuration and Setup

### Network Configuration Parameters

The `omnetpp.ini` file configures the complete INET integration:

| Parameter Category | Key Settings | Values |
|-------------------|--------------|--------|
| **Application** | `*.node[*].app[0].typename` | `"VeinsInetSampleApplication"` |
| | `*.node[*].app[0].interface` | `"wlan0"` |
| **Radio Configuration** | `*.node[*].wlan[0].radio.typename` | `"Ieee80211DimensionalRadio"` |
| | `*.node[*].wlan[0].radio.bandName` | `"5.9 GHz"` |
| | `*.node[*].wlan[0].radio.channelNumber` | `3` |
| | `*.node[*].wlan[0].radio.transmitter.power` | `20mW` |
| **Mobility** | `*.node[*].mobility.typename` | `"VeinsInetMobility"` |
| **Network Setup** | `*.node[*].ipv4.configurator.typename` | `"HostAutoConfigurator"` |
| | `*.node[*].ipv4.configurator.mcastGroups` | `"224.0.0.1"` |

**Sources:** [subprojects/veins_inet/examples/veins_inet/omnetpp.ini:9-45]()

### Obstacle and Environment Configuration

The physical environment includes obstacle modeling for realistic signal propagation:

```mermaid
graph LR
    OBSTACLES_XML["obstacles.xml"]
    PHYS_ENV["PhysicalEnvironment"]
    RADIO_MEDIUM["radioMedium"]
    OBSTACLE_LOSS["IdealObstacleLoss"]
    
    OBSTACLES_XML -->|"defines"| PHYS_ENV
    PHYS_ENV -->|"provides obstacles to"| RADIO_MEDIUM
    RADIO_MEDIUM -->|"uses"| OBSTACLE_LOSS
    
    subgraph "Obstacle Definition"
        CUBOID["Cuboid Object:<br/>position: 40,50,0<br/>shape: 70x60x20<br/>material: copper"]
    end
    
    OBSTACLES_XML -.->|"contains"| CUBOID
```

**Sources:** [subprojects/veins_inet/examples/veins_inet/obstacles.xml:34-36](), [subprojects/veins_inet/examples/veins_inet/omnetpp.ini:47-49]()

## Network Module Definition

The `Scenario.ned` file defines the complete network topology and module relationships:

### Network Modules and Their Roles

| Module | Type | Purpose |
|--------|------|---------|
| `radioMedium` | `Ieee80211DimensionalRadioMedium` | Manages wireless signal propagation and interference |
| `manager` | `VeinsInetManager` | Orchestrates TraCI connection and vehicle lifecycle |
| `visualizer` | `IntegratedVisualizer` | Provides 2D/3D visualization capabilities |
| `physicalEnvironment` | `PhysicalEnvironment` | Models obstacles and environmental effects |
| `node[0]` | `VeinsInetCar` | Vehicle instances with full network stack |

**Sources:** [subprojects/veins_inet/examples/veins_inet/Scenario.ned:46-65]()

### Visualization Configuration Options

The example supports multiple visualization modes controlled by configuration:

```mermaid
graph TB
    BASE_CONFIG["[Config plain]"]
    CANVAS_CONFIG["[Config canvas]"]
    OSG_CONFIG["[Config osg]"]
    
    BASE_CONFIG -->|"extends"| CANVAS_CONFIG
    CANVAS_CONFIG -->|"extends"| OSG_CONFIG
    
    subgraph "Visualization Features"
        OBSTACLE_VIS["Obstacle Loss Visualization"]
        SIGNAL_VIS["Signal Propagation Animation"]
        LINK_VIS["Physical Link Visualization"]
        MOBILITY_VIS["Mobility Visualization"]
        OSG_3D["3D OSG Visualization"]
    end
    
    CANVAS_CONFIG -.->|"enables"| OBSTACLE_VIS
    CANVAS_CONFIG -.->|"enables"| SIGNAL_VIS
    CANVAS_CONFIG -.->|"enables"| LINK_VIS
    CANVAS_CONFIG -.->|"enables"| MOBILITY_VIS
    OSG_CONFIG -.->|"enables"| OSG_3D
```

**Sources:** [subprojects/veins_inet/examples/veins_inet/omnetpp.ini:55-90]()

## Running the Example

### Required Dependencies and Versions

The INET integration examples require specific version compatibility:

| Component | Version Requirement | Configuration |
|-----------|-------------------|---------------|
| **INET Framework** | v4.0+ (primary), v3.4+ (legacy) | Conditional compilation with `INET_VERSION` |
| **OMNeT++** | Compatible with INET version | Standard OMNeT++ installation |
| **SUMO** | Any recent version | Launched via `veins_launchd` |
| **Veins** | Current version | Core framework |

### Build Configuration

The build system uses conditional compilation for INET version compatibility:

**Sources:** [subprojects/veins_inet/src/veins_inet/VeinsInetMobility.cc:86-147](), [subprojects/veins_inet/examples/veins_inet/Scenario.ned:25-36]()

### Execution Steps

1. **Build the subproject**: `make -C subprojects/veins_inet`
2. **Launch SUMO**: The manager automatically starts SUMO using the configuration in `square.launchd.xml`
3. **Run simulation**: `opp_run -l veins_inet -n subprojects/veins_inet/examples/veins_inet -c canvas`

The example demonstrates vehicle-to-vehicle communication with realistic network protocols, mobility patterns, and environmental effects through the complete integration of SUMO, Veins, and INET frameworks.

**Sources:** [subprojects/veins_inet/examples/veins_inet/omnetpp.ini:40-44]()