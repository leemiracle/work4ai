<!-- source: DeepWiki mcp.deepwiki.com · repo sommer/veins · page 1 Overview · fetched 2026-11-22 -->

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

