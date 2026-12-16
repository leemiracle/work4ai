<!-- source: DeepWiki mcp.deepwiki.com · repo sommer/veins · page 5 Examples and Applications · fetched 2026-11-22 -->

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

