<!-- source: DeepWiki mcp.deepwiki.com · repo lgsvl/simulator · page 5 External Communication · fetched 2026-11-19 -->

# External Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Assets/Resources/RuntimeSettings.asset](Assets/Resources/RuntimeSettings.asset)
- [Assets/Scripts/Api/ApiManager.cs](Assets/Scripts/Api/ApiManager.cs)
- [Assets/Scripts/Api/Commands/Continue.cs](Assets/Scripts/Api/Commands/Continue.cs)
- [Assets/Scripts/Api/Commands/RemoveAgent.cs](Assets/Scripts/Api/Commands/RemoveAgent.cs)
- [Assets/Scripts/Api/Commands/Reset.cs](Assets/Scripts/Api/Commands/Reset.cs)
- [Assets/Scripts/Api/Commands/Run.cs](Assets/Scripts/Api/Commands/Run.cs)
- [Assets/Scripts/Bridge/Data/GpsData.cs](Assets/Scripts/Bridge/Data/GpsData.cs)
- [Assets/Scripts/Bridge/Data/LaneLineData.cs](Assets/Scripts/Bridge/Data/LaneLineData.cs)
- [Assets/Scripts/Bridge/Data/LaneLineData.cs.meta](Assets/Scripts/Bridge/Data/LaneLineData.cs.meta)
- [Assets/Scripts/Bridge/Data/UltrasonicData.cs](Assets/Scripts/Bridge/Data/UltrasonicData.cs)
- [Assets/Scripts/Bridge/Data/UltrasonicData.cs.meta](Assets/Scripts/Bridge/Data/UltrasonicData.cs.meta)
- [Assets/Scripts/Utilities/RuntimeSettings.cs](Assets/Scripts/Utilities/RuntimeSettings.cs)

</details>



The External Communication system in the SVL Simulator provides interfaces for interacting with the simulator from external software and systems. This includes API access for controlling simulation parameters, sensor data bridges for communicating with autonomous driving stacks, and network capabilities for distributed simulation.

This page covers the high-level architecture and components of the external communication system. For specific details about the Bridge System, see [Bridge System](#5.1). For details about the API Manager, see [API Manager](#5.2). For information about Network Simulation, see [Network Simulation](#5.3).

## System Overview

The External Communication system consists of three primary components:

1. **API Manager**: Provides a WebSocket interface for external clients to control the simulator
2. **Bridge System**: Enables communication between the simulator and various autonomous driving stacks
3. **Network Manager**: Facilitates distributed simulation across multiple machines

These components work together to provide a comprehensive interface for external software to interact with the SVL Simulator.

```mermaid
graph TD
    subgraph "External Communication System"
        ApiManager["API Manager"]
        Bridge["Bridge System"]
        NetworkManager["Network Manager"]
    end
    
    subgraph "External Software"
        WebClients["Web Clients"]
        ADStacks["Autonomous Driving Stacks<br/>(ROS, Cyber RT, ROS2)"]
        DistributedNodes["Distributed Simulation Nodes"]
    end
    
    subgraph "Simulator Core"
        SimManager["Simulator Manager"]
        AgentManager["Agent Manager"]
        SensorSystem["Sensor System"]
    end
    
    ApiManager <--> WebClients
    Bridge <--> ADStacks
    NetworkManager <--> DistributedNodes
    
    ApiManager <--> SimManager
    Bridge <--> SensorSystem
    NetworkManager <--> SimManager
```

Sources: [Assets/Scripts/Api/ApiManager.cs:1-657]()

## API Manager

The API Manager provides a WebSocket interface that allows external clients to control the simulator. It handles commands such as starting, pausing, and resetting simulations, as well as managing agents within the simulation.

### Architecture

The API Manager is implemented as a singleton class (`ApiManager`) that initializes a WebSocket server to listen for commands from external clients. It uses a command pattern to process incoming requests and send responses.

```mermaid
sequenceDiagram
    participant ExtClient as "External Client"
    participant WebSocket as "WebSocket Server"
    participant APIManager as "API Manager"
    participant Commands as "Command System"
    participant SimCore as "Simulator Core"
    
    ExtClient->>WebSocket: Send command JSON
    WebSocket->>APIManager: OnMessage()
    APIManager->>Commands: Lookup command
    APIManager->>APIManager: Enqueue action
    APIManager->>Commands: Execute command
    Commands->>SimCore: Perform action
    SimCore-->>Commands: Action result
    Commands-->>APIManager: Result
    APIManager-->>WebSocket: SendResult()
    WebSocket-->>ExtClient: Send result JSON
```

Sources: [Assets/Scripts/Api/ApiManager.cs:109-166](), [Assets/Scripts/Api/ApiManager.cs:167-205](), [Assets/Scripts/Api/ApiManager.cs:492-568]()

### Command System

The API Manager uses a command pattern with the following key components:

- **ICommand Interface**: Defines the contract for commands
- **Command Classes**: Implement specific commands (Run, Reset, Continue, etc.)
- **Command Registry**: A dictionary that maps command names to implementations

Commands are registered automatically using reflection during initialization and are executed when the corresponding JSON command is received from a client.

```mermaid
classDiagram
    class ICommand {
        <<interface>>
        +String Name
        +Execute(JSONNode args)
    }
    
    class IDistributedCommand {
        <<interface>>
    }
    
    class IDelegatedCommand {
        <<interface>>
        +IPEndPoint TargetNodeEndPoint(JSONNode args)
    }
    
    class ApiManager {
        -Dictionary~string,ICommand~ Commands
        -ConcurrentQueue~ClientAction~ Actions
        +SendResult(ICommand source, JSONNode data)
        +SendError(ICommand source, string message)
    }
    
    class Run {
        +String Name = "simulator/run"
        +Execute(JSONNode args)
    }
    
    class Reset {
        +String Name = "simulator/reset"
        +Execute(JSONNode args)
    }
    
    class Continue {
        +String Name = "simulator/continue"
        +Execute(JSONNode args)
    }
    
    class RemoveAgent {
        +String Name = "simulator/agent/remove"
        +Execute(JSONNode args)
    }
    
    ICommand <|-- IDistributedCommand
    ICommand <|-- Run
    ICommand <|-- Continue
    IDistributedCommand <|-- Reset
    IDistributedCommand <|-- RemoveAgent
    
    ApiManager --> ICommand
```

Sources: [Assets/Scripts/Api/Commands/Run.cs:1-48](), [Assets/Scripts/Api/Commands/Reset.cs:1-30](), [Assets/Scripts/Api/Commands/Continue.cs:1-23](), [Assets/Scripts/Api/Commands/RemoveAgent.cs:1-58]()

## Bridge System

The Bridge System provides an interface between the simulator's sensor data and various autonomous driving stacks, such as ROS, Cyber RT, and ROS2. It translates data from the simulator's sensors into formats that can be understood by these external systems.

### Architecture

The Bridge System consists of a `BridgeInstance` base class with specialized implementations for different autonomous driving stacks (RosBridge, CyberBridge, Ros2Bridge). Each sensor in the simulator can be configured to publish its data to one or more bridges.

```mermaid
graph TD
    subgraph "Bridge System"
        BridgeInstance["BridgeInstance (Base)"]
        ROSBridge["RosBridge"]
        CyberBridge["CyberBridge"]
        ROS2Bridge["Ros2Bridge"]
    end
    
    subgraph "Sensors"
        SensorBase["SensorBase"]
        CameraSensor["CameraSensor"]
        LidarSensor["LidarSensor"]
        GpsSensor["GPSSensor"]
        IMUSensor["IMUSensor"]
    end
    
    subgraph "Data Structures"
        SensorData["Sensor Data Classes"]
        GpsData["GpsData"]
        LaneLineData["LaneLineData"]
        UltrasonicData["UltrasonicData"]
    end
    
    BridgeInstance --> ROSBridge
    BridgeInstance --> CyberBridge
    BridgeInstance --> ROS2Bridge
    
    SensorBase --> SensorData
    SensorBase --> BridgeInstance
    
    CameraSensor --> BridgeInstance
    LidarSensor --> BridgeInstance
    GpsSensor --> BridgeInstance
    IMUSensor --> BridgeInstance
    
    SensorData --> GpsData
    SensorData --> LaneLineData
    SensorData --> UltrasonicData
```

Sources: [Assets/Scripts/Bridge/Data/GpsData.cs:1-66](), [Assets/Scripts/Bridge/Data/LaneLineData.cs:1-74](), [Assets/Scripts/Bridge/Data/UltrasonicData.cs:1-22]()

### Data Structures

The Bridge System defines various data structures to standardize sensor output:

| Data Structure | Description | Key Fields |
|----------------|-------------|------------|
| GpsData | GPS sensor data | Latitude, Longitude, Altitude, Orientation |
| GpsOdometryData | GPS with odometry | Latitude, Longitude, Velocity, AngularVelocity |
| GpsInsData | GPS with INS data | Status, PositionType |
| LaneLinesData | Lane line detection | LineWidth, Type, PositionType, CurveCameraCoord |
| UltrasonicData | Ultrasonic sensor data | MinimumDistance |

These data structures serve as intermediaries between the simulator's internal representation and the formats expected by external autonomous driving stacks.

Sources: [Assets/Scripts/Bridge/Data/GpsData.cs:12-64](), [Assets/Scripts/Bridge/Data/LaneLineData.cs:13-72](), [Assets/Scripts/Bridge/Data/UltrasonicData.cs:12-20]()

## Network Simulation

The Network Simulation component enables distributed simulation across multiple machines. This functionality is particularly useful for large-scale simulations or when different components of the autonomous driving stack need to run on separate machines.

### Architecture

The Network Simulation system uses a master-client architecture, where one instance of the simulator acts as the master and coordinates with multiple client instances. The `ApiManager` implements the `IMessageSender` and `IMessageReceiver` interfaces to participate in this distributed communication.

```mermaid
graph TD
    subgraph "Master Node"
        MasterApiManager["API Manager"]
        MasterMessagesManager["Messages Manager"]
        MasterSimulator["Simulator Manager"]
    end
    
    subgraph "Client Node 1"
        Client1ApiManager["API Manager"]
        Client1MessagesManager["Messages Manager"]
        Client1Simulator["Simulator Manager"]
    end
    
    subgraph "Client Node 2"
        Client2ApiManager["API Manager"]
        Client2MessagesManager["Messages Manager"]
        Client2Simulator["Simulator Manager"]
    end
    
    MasterApiManager <--> MasterMessagesManager
    MasterMessagesManager <--> Client1MessagesManager
    MasterMessagesManager <--> Client2MessagesManager
    
    Client1MessagesManager <--> Client1ApiManager
    Client2MessagesManager <--> Client2ApiManager
    
    MasterApiManager <--> MasterSimulator
    Client1ApiManager <--> Client1Simulator
    Client2ApiManager <--> Client2Simulator
```

Sources: [Assets/Scripts/Api/ApiManager.cs:31-32](), [Assets/Scripts/Api/ApiManager.cs:610-655]()

### Command Distribution

Commands received by the master node can be distributed to client nodes based on command type:

1. **Local Commands**: Executed only on the master node
2. **Distributed Commands**: Executed on the master node and broadcast to all client nodes
3. **Delegated Commands**: Executed on a specific client node determined by the command

This distribution system allows for efficient handling of simulation tasks across multiple machines.

```mermaid
sequenceDiagram
    participant ExternalClient
    participant MasterNode
    participant ClientNode
    
    ExternalClient->>MasterNode: Send command
    
    alt Local Command
        MasterNode->>MasterNode: Execute locally
    else Distributed Command
        MasterNode->>MasterNode: Execute locally
        MasterNode->>ClientNode: Broadcast command
        ClientNode->>ClientNode: Execute command
    else Delegated Command
        MasterNode->>ClientNode: Send command to specific node
        ClientNode->>ClientNode: Execute command
        ClientNode->>MasterNode: Send result
    end
    
    MasterNode->>ExternalClient: Send result
```

Sources: [Assets/Scripts/Api/ApiManager.cs:492-536](), [Assets/Scripts/Api/Commands/Run.cs:13-14](), [Assets/Scripts/Api/Commands/Reset.cs:13-14](), [Assets/Scripts/Api/Commands/RemoveAgent.cs:16-17]()

## Integration with Simulator Core

The External Communication system integrates with the core simulator components to provide a complete interface for external software:

1. **API Manager**: Interacts with the Simulator Manager to control the simulation state
2. **Bridge System**: Connects with sensors to receive and translate data
3. **Network Manager**: Coordinates with other simulator instances in distributed mode

```mermaid
graph TD
    subgraph "External Communication"
        ApiManager["API Manager"]
        Bridge["Bridge System"]
        NetworkManager["Network Manager"]
    end
    
    subgraph "Simulator Core"
        SimManager["Simulator Manager"]
        AgentManager["Agent Manager"]
        NPCManager["NPC Manager"]
        PedManager["Pedestrian Manager"]
        EnvEffects["Environment Effects Manager"]
        SensorSystem["Sensors Controller"]
    end
    
    ApiManager --> SimManager
    ApiManager --> AgentManager
    ApiManager --> NPCManager
    ApiManager --> PedManager
    ApiManager --> EnvEffects
    
    Bridge --> SensorSystem
    
    NetworkManager --> SimManager
    NetworkManager --> ApiManager
```

Sources: [Assets/Scripts/Api/ApiManager.cs:305-347](), [Assets/Scripts/Api/Commands/Run.cs:17-46](), [Assets/Scripts/Api/Commands/RemoveAgent.cs:25-49]()

## Configuration

The External Communication system can be configured through various settings:

- **API Host**: The hostname or IP address to bind the WebSocket server to
- **API Port**: The port to listen on for API connections
- **Bridge Configurations**: Settings for each bridge type (ROS, Cyber RT, ROS2)

These settings can be configured through the `Config` class, which loads values from the `RuntimeSettings` asset.

Sources: [Assets/Scripts/Utilities/RuntimeSettings.cs:1-48](), [Assets/Resources/RuntimeSettings.asset:1-30](), [Assets/Scripts/Api/ApiManager.cs:243-276]()

---

