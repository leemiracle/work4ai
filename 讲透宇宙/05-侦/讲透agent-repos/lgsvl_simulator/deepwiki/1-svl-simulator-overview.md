<!-- source: DeepWiki mcp.deepwiki.com · repo lgsvl/simulator · page 1 SVL Simulator Overview · fetched 2026-11-19 -->

# SVL Simulator Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Assets/Scenes/LoaderScene.unity](Assets/Scenes/LoaderScene.unity)
- [Assets/Scripts/Api/Commands/AddAgent.cs](Assets/Scripts/Api/Commands/AddAgent.cs)
- [Assets/Scripts/Api/Commands/LoadScene.cs](Assets/Scripts/Api/Commands/LoadScene.cs)
- [Assets/Scripts/Components/ConnectionUI.cs](Assets/Scripts/Components/ConnectionUI.cs)
- [Assets/Scripts/Components/LoaderUI.cs](Assets/Scripts/Components/LoaderUI.cs)
- [Assets/Scripts/Editor/DevelopmentSettingsWindow.cs](Assets/Scripts/Editor/DevelopmentSettingsWindow.cs)
- [Assets/Scripts/Editor/DevelopmentSettingsWindow.cs.meta](Assets/Scripts/Editor/DevelopmentSettingsWindow.cs.meta)
- [Assets/Scripts/Managers/AgentManager.cs](Assets/Scripts/Managers/AgentManager.cs)
- [Assets/Scripts/Managers/MapManager.cs](Assets/Scripts/Managers/MapManager.cs)
- [Assets/Scripts/Managers/NPCManager.cs](Assets/Scripts/Managers/NPCManager.cs)
- [Assets/Scripts/Managers/PedestrianManager.cs](Assets/Scripts/Managers/PedestrianManager.cs)
- [Assets/Scripts/Managers/SimulatorManager.cs](Assets/Scripts/Managers/SimulatorManager.cs)
- [Assets/Scripts/Map/MapIntersection.cs](Assets/Scripts/Map/MapIntersection.cs)
- [Assets/Scripts/Utilities/DevelopmentSettingsAsset.cs](Assets/Scripts/Utilities/DevelopmentSettingsAsset.cs)
- [Assets/Scripts/Utilities/DevelopmentSettingsAsset.cs.meta](Assets/Scripts/Utilities/DevelopmentSettingsAsset.cs.meta)
- [Assets/Scripts/Utilities/SDF/SDFPluginStub.cs](Assets/Scripts/Utilities/SDF/SDFPluginStub.cs)
- [Assets/Scripts/Utilities/Utility.cs](Assets/Scripts/Utilities/Utility.cs)
- [Assets/Scripts/Utilities/WaypointQueue.cs](Assets/Scripts/Utilities/WaypointQueue.cs)
- [Assets/Scripts/Web/Config.cs](Assets/Scripts/Web/Config.cs)
- [Assets/Scripts/Web/ConnectionManager.cs](Assets/Scripts/Web/ConnectionManager.cs)
- [Assets/Scripts/Web/DataModels.cs](Assets/Scripts/Web/DataModels.cs)
- [Assets/Scripts/Web/Loader.cs](Assets/Scripts/Web/Loader.cs)
- [README.md](README.md)

</details>



This document provides a technical overview of the SVL Simulator, an autonomous vehicle simulator built on Unity that allows for testing, validation, and development of autonomous driving systems. This page explains the core architecture, key components, and how they work together to create a comprehensive simulation environment.

For details about specific systems, refer to the appropriate sections:
- For map system details, see [Map System](#3)
- For sensor simulation, see [Sensor System](#4)
- For external communication methods, see [External Communication](#5)

## Core Architecture

The SVL Simulator is built with a modular architecture that separates concerns into distinct systems while maintaining a centralized management structure.

```mermaid
graph TD
    subgraph "Core Management"
        Loader["Loader"]
        SimManager["SimulatorManager"]
        Config["Config"]
    end
    
    subgraph "Agent Systems"
        AgentManager["AgentManager"]
        SensorsController["SensorsController"]
        Bridge["Bridge System"]
    end
    
    subgraph "Environment Systems"
        MapManager["MapManager"]
        NPCManager["NPCManager"]
        PedestrianManager["PedestrianManager"]
        EnvEffects["EnvironmentEffectsManager"]
    end
    
    subgraph "Asset Management"
        DownloadManager["DownloadManager"]
        AssetBundles["Asset Bundles"]
        CloudAPI["Cloud API"]
    end
    
    subgraph "External Systems"
        APIManager["API Manager"]
        ConnectionManager["Connection Manager"]
        UIManager["UI Manager"]
    end
    
    Loader --> SimManager
    Config --> Loader
    SimManager --> AgentManager
    SimManager --> MapManager
    SimManager --> NPCManager
    SimManager --> PedestrianManager
    SimManager --> EnvEffects
    SimManager --> UIManager
    
    Loader --> DownloadManager
    DownloadManager --> AssetBundles
    CloudAPI --> DownloadManager
    
    AgentManager --> SensorsController
    SensorsController --> Bridge
    
    ConnectionManager --> CloudAPI
    Loader --> APIManager
```

Sources:
- [Assets/Scripts/Web/Loader.cs:144-514](Assets/Scripts/Web/Loader.cs:144-514)
- [Assets/Scripts/Managers/SimulatorManager.cs:21-181](Assets/Scripts/Managers/SimulatorManager.cs:21-181)
- [Assets/Scripts/Web/Config.cs:27-132](Assets/Scripts/Web/Config.cs:27-132)

## Simulation Lifecycle

The simulation follows a well-defined lifecycle managed primarily by the `Loader` class, which coordinates initialization, execution, and cleanup of simulation resources.

```mermaid
sequenceDiagram
    participant User
    participant Loader as "Loader"
    participant Config as "Config"
    participant Download as "DownloadManager"
    participant SimManager as "SimulatorManager"
    participant AllManagers as "Specialized Managers"

    User->>Loader: Start Simulation (via UI or API)
    Loader->>Config: Initialize()
    Loader->>Loader: StartSimulation(simData)
    
    Note over Loader,Download: Asset Acquisition Phase
    Loader->>Download: GetAsset() for Map
    Download-->>Loader: Map Asset
    Loader->>Download: GetAsset() for Vehicles
    Download-->>Loader: Vehicle Assets
    Loader->>Download: GetAsset() for Bridges & Sensors
    Download-->>Loader: Plugin Assets
    
    Note over Loader,SimManager: Scene Setup Phase
    Loader->>Loader: LoadMap(assetGuid, mapName)
    Loader->>Loader: SetupScene(simulation)
    Loader->>SimManager: CreateSimulatorManager()
    SimManager->>SimManager: Init(seed)
    SimManager->>AllManagers: Initialize Specialized Managers
    
    Note over Loader,AllManagers: Running Phase
    Loader->>Loader: reportStatus(SimulatorStatus.Running)
    SimManager->>AllManagers: PhysicsUpdate() [Each Frame]
    
    Note over Loader,AllManagers: Cleanup Phase
    User->>Loader: StopAsync()
    Loader->>Loader: reportStatus(SimulatorStatus.Stopping)
    Loader->>SimManager: Save & Clean up
    Loader->>Loader: Load Loader Scene
    Loader->>Loader: reportStatus(SimulatorStatus.Idle)
```

Sources:
- [Assets/Scripts/Web/Loader.cs:308-514](Assets/Scripts/Web/Loader.cs:308-514)
- [Assets/Scripts/Web/Loader.cs:609-706](Assets/Scripts/Web/Loader.cs:609-706)
- [Assets/Scripts/Managers/SimulatorManager.cs:146-181](Assets/Scripts/Managers/SimulatorManager.cs:146-181)

## Simulation Configuration

Simulations are configured through the `SimulationConfig` and `AgentConfig` classes, which define parameters such as map, weather conditions, vehicles, and sensors.

```
SimulationConfig
├── Name - Simulation name
├── MapName & MapAssetGuid - Map reference
├── TimeOfDay, Rain, Fog, etc. - Environment settings
├── Agents[] - Array of configured vehicles
├── UseTraffic, UsePedestrians - Traffic settings
└── Seed - Random generator seed

AgentConfig
├── Name - Vehicle name
├── AssetGuid & AssetBundle - Vehicle asset reference
├── Position & Rotation - Initial placement
├── BridgeData - Bridge configuration
└── Sensors[] - Array of sensor configurations
```

Sources:
- [Assets/Scripts/Web/Loader.cs:81-132](Assets/Scripts/Web/Loader.cs:81-132)
- [Assets/Scripts/Web/Loader.cs:36-79](Assets/Scripts/Web/Loader.cs:36-79)

## Core Management Systems

### Simulator Manager

The `SimulatorManager` acts as the central coordinator for the simulation, initializing and managing all other specialized managers. It maintains simulation state, handles time control, and coordinates physics updates.

```mermaid
graph TD
    SimulatorManager["SimulatorManager"]
    
    subgraph "Managed Components"
        AgentManager["AgentManager"]
        MapManager["MapManager"]
        NPCManager["NPCManager"]
        PedestrianManager["PedestrianManager"]
        EnvironmentEffects["EnvironmentEffectsManager"]
        CameraManager["CameraManager"]
        UIManager["UIManager"]
        CustomPassManager["CustomPassManager"]
        SensorsManager["SensorsManager"]
        TimeManager["SimulatorTimeManager"]
    end
    
    SimulatorManager -- Creates/Manages --> AgentManager
    SimulatorManager -- Creates/Manages --> MapManager
    SimulatorManager -- Creates/Manages --> NPCManager
    SimulatorManager -- Creates/Manages --> PedestrianManager
    SimulatorManager -- Creates/Manages --> EnvironmentEffects
    SimulatorManager -- Creates/Manages --> CameraManager
    SimulatorManager -- Creates/Manages --> UIManager
    SimulatorManager -- Creates/Manages --> CustomPassManager
    SimulatorManager -- Owns --> SensorsManager
    SimulatorManager -- Owns --> TimeManager
    
    SimulatorManager -- "Controls" --> Simulation["Simulation Lifecycle"]
    SimulatorManager -- "Handles" --> Physics["Physics Updates"]
    SimulatorManager -- "Manages" --> Segmentation["Segmentation Colors"]
```

Key responsibilities:
- Initializes the simulation with optional random seed
- Creates and manages all specialized manager components
- Controls simulation time scale
- Manages physics update cycle
- Handles segmentation color mapping for sensors

Sources:
- [Assets/Scripts/Managers/SimulatorManager.cs:21-181](Assets/Scripts/Managers/SimulatorManager.cs:21-181)
- [Assets/Scripts/Managers/SimulatorManager.cs:182-313](Assets/Scripts/Managers/SimulatorManager.cs:182-313)

### Agent Manager

The `AgentManager` handles the ego vehicles (player-controlled or autonomous vehicles) in the simulation. It manages vehicle spawning, sensor setup, and vehicle control.

Key capabilities:
- Spawns agent vehicles from prefabs or asset bundles
- Sets up vehicle sensors and bridge connections
- Manages multiple agents with active switching
- Handles agent positioning and reset

Sources:
- [Assets/Scripts/Managers/AgentManager.cs:22-135](Assets/Scripts/Managers/AgentManager.cs:22-135)
- [Assets/Scripts/Managers/AgentManager.cs:258-297](Assets/Scripts/Managers/AgentManager.cs:258-297)

### NPC Manager

The `NPCManager` controls the non-player traffic vehicles. It manages a pool of NPC vehicles, their spawning, despawning, and behaviors.

```mermaid
graph TD
    NPCManager["NPCManager"]
    
    subgraph "NPC Components"
        NPCPool["NPC Pool"]
        NPCController["NPCController"]
        NPCBehaviors["NPCBehaviors"]
        SpawnsManager["SpawnsManager"]
    end
    
    subgraph "External Systems"
        Map["Map System"]
        Loader["Loader Network"]
    end
    
    NPCManager --> NPCPool
    NPCPool --> NPCController
    NPCController --> NPCBehaviors
    NPCManager --> SpawnsManager
    
    NPCManager -- "Uses" --> Map
    NPCManager -- "Communicates with" --> Loader
    
    NPCController -- "Types" --> Types["Compact/SUV/Truck/etc."]
    NPCBehaviors -- "Includes" --> Behaviors["LaneFollow/Waypoint/Manual"]
```

Key capabilities:
- Manages pool of NPC vehicles for performance
- Spawns and despawns NPCs based on proximity to player
- Assigns different vehicle types according to specified probabilities
- Applies traffic behaviors and rules
- Synchronizes NPCs across network for multi-machine simulations

Sources:
- [Assets/Scripts/Managers/NPCManager.cs:23-229](Assets/Scripts/Managers/NPCManager.cs:23-229)
- [Assets/Scripts/Managers/NPCManager.cs:229-356](Assets/Scripts/Managers/NPCManager.cs:229-356)

### Pedestrian Manager

Similar to the NPC Manager, the `PedestrianManager` handles pedestrian spawning, movement, and behaviors. It manages pedestrians on sidewalks and crosswalks throughout the map.

Key capabilities:
- Manages pool of pedestrian models
- Spawns and controls pedestrians using navmesh pathfinding
- Synchronizes pedestrians across network
- Allows API control of individual pedestrians

Sources:
- [Assets/Scripts/Managers/PedestrianManager.cs:25-219](Assets/Scripts/Managers/PedestrianManager.cs:25-219)
- [Assets/Scripts/Managers/PedestrianManager.cs:299-364](Assets/Scripts/Managers/PedestrianManager.cs:299-364)

### Map Manager

The `MapManager` provides access to the map data, including roads, lanes, intersections, and traffic signals. It enables navigation and traffic control for vehicles and pedestrians.

Key capabilities:
- Maintains references to map elements (lanes, intersections, signals)
- Provides methods to find closest lanes and positions
- Controls traffic signal timing and state
- Manages navigation for NPCs and pedestrians
- Handles intersection traffic control

Sources:
- [Assets/Scripts/Managers/MapManager.cs:14-62](Assets/Scripts/Managers/MapManager.cs:14-62)
- [Assets/Scripts/Managers/MapManager.cs:62-227](Assets/Scripts/Managers/MapManager.cs:62-227)
- [Assets/Scripts/Map/MapIntersection.cs:14-143](Assets/Scripts/Map/MapIntersection.cs:14-143)

## Network and API Systems

### Connection Manager

The `ConnectionManager` handles connectivity with cloud services, managing authentication, simulation state synchronization, and asset retrieval.

```mermaid
graph TD
    ConnectionManager["ConnectionManager"]
    CloudAPI["CloudAPI"]
    Config["Config"]
    ConnectionUI["ConnectionUI"]
    Loader["Loader"]
    
    ConnectionManager -- "Creates" --> CloudAPI
    ConnectionManager -- "Uses" --> Config
    ConnectionManager -- "Updates" --> ConnectionUI
    ConnectionManager -- "Communicates with" --> Loader
    
    CloudAPI -- "Connects to" --> Cloud["Cloud Server"]
    Cloud -- "Provides" --> Assets["Assets"]
    Cloud -- "Provides" --> Simulations["Simulation Configs"]
    
    subgraph "Connection States"
        Offline["Offline"]
        Connecting["Connecting"]
        Connected["Connected"]
        Online["Online"]
    end
    
    ConnectionManager -- "Manages" --> Offline
    Offline --> Connecting
    Connecting --> Connected
    Connected --> Online
    Online --> Offline
```

Key capabilities:
- Manages connection to cloud services
- Handles authentication and session management
- Receives simulation configurations
- Updates simulation status to cloud
- Provides offline capability for development and testing

Sources:
- [Assets/Scripts/Web/ConnectionManager.cs:34-365](Assets/Scripts/Web/ConnectionManager.cs:34-365)
- [Assets/Scripts/Web/ConnectionManager.cs:372-872](Assets/Scripts/Web/ConnectionManager.cs:372-872)

### API System

The API system provides programmatic control of the simulator through WebSocket commands, enabling external applications to control the simulation.

Key capabilities:
- Add and control vehicles and pedestrians
- Load maps and configure scenarios
- Control simulation time and state
- Retrieve sensor data and simulation metrics
- Distribute commands across simulation cluster

Sources:
- [Assets/Scripts/Api/Commands/AddAgent.cs:21-259](Assets/Scripts/Api/Commands/AddAgent.cs:21-259)
- [Assets/Scripts/Api/Commands/LoadScene.cs:21-159](Assets/Scripts/Api/Commands/LoadScene.cs:21-159)

## Asset Management

SVL Simulator uses a sophisticated asset management system to handle vehicles, maps, sensors, and other resources needed for simulation.

```mermaid
flowchart TD
    subgraph "Asset Request Flow"
        direction LR
        Loader["Loader"] --> |"1. Request Asset"| DownloadManager["DownloadManager"]
        DownloadManager --> |"2. Check Cache"| LocalCache["Local Cache"]
        LocalCache --> |"3. If not found"| CloudAPI["CloudAPI"]
        CloudAPI --> |"4. Download"| AssetBundle["Asset Bundle"]
        AssetBundle --> |"5. Store"| LocalCache
        LocalCache --> |"6. Return Asset"| Loader
    end
    
    subgraph "Asset Types"
        direction TB
        Vehicles["Vehicles"]
        Maps["Maps/Environments"]
        Sensors["Sensors"]
        Bridges["Bridge Plugins"]
        NPCs["NPC Models"]
        Pedestrians["Pedestrian Models"]
    end
    
    Loader --> |"Loads"| Vehicles
    Loader --> |"Loads"| Maps
    Loader --> |"Loads"| Sensors
    Loader --> |"Loads"| Bridges
    Loader --> |"Loads"| NPCs
    Loader --> |"Loads"| Pedestrians
```

The system supports:
- Asset caching for offline operation
- Version control and verification
- Runtime loading and unloading to manage memory
- Cloud-based asset distribution
- Custom development assets for testing

Sources:
- [Assets/Scripts/Web/Loader.cs:343-473](Assets/Scripts/Web/Loader.cs:343-473)
- [Assets/Scripts/Web/Config.cs:258-272](Assets/Scripts/Web/Config.cs:258-272)
- [Assets/Scripts/Web/Config.cs:330-422](Assets/Scripts/Web/Config.cs:330-422)

## Development Tools

SVL Simulator includes several development tools to aid in testing and debugging:

- Development Settings Window: Configures simulation for editor testing
- Debug visualizations for sensors and map elements
- Local asset loading for rapid iteration
- Offline mode for development without cloud connectivity

Sources:
- [Assets/Scripts/Editor/DevelopmentSettingsWindow.cs:22-95](Assets/Scripts/Editor/DevelopmentSettingsWindow.cs:22-95)
- [Assets/Scripts/Utilities/DevelopmentSettingsAsset.cs:14-24](Assets/Scripts/Utilities/DevelopmentSettingsAsset.cs:14-24)

## User Interface

The simulator provides multiple user interfaces:

1. The ConnectionUI manages the connection state and simulation launcher
2. In-simulation UI for controlling vehicles and simulation parameters
3. API interfaces for programmatic control

Sources:
- [Assets/Scripts/Components/ConnectionUI.cs:14-284](Assets/Scripts/Components/ConnectionUI.cs:14-284)
- [Assets/Scripts/Components/LoaderUI.cs:15-93](Assets/Scripts/Components/LoaderUI.cs:15-93)

## Conclusion

The SVL Simulator is a comprehensive autonomous vehicle simulation platform with a modular architecture. Its systems work together to provide high-fidelity physics, realistic sensors, and complex traffic scenarios to test autonomous driving stacks. The simulator's design allows for extension and customization while maintaining core capabilities for testing and validation.

Despite development being suspended as of January 2022, the open-source codebase remains available for building and modifying SVL Simulator.

---

