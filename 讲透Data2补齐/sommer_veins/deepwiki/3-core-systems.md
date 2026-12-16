<!-- source: DeepWiki mcp.deepwiki.com · repo sommer/veins · page 3 Core Systems · fetched 2026-11-22 -->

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

