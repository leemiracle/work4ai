# Page: SVL Simulator Overview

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

# Page: Simulation Core

# Simulation Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Assets/Materials/EnvironmentMaterials/CloudsSky.mat](Assets/Materials/EnvironmentMaterials/CloudsSky.mat)
- [Assets/Materials/EnvironmentMaterials/MoonSurfaceTexture.png](Assets/Materials/EnvironmentMaterials/MoonSurfaceTexture.png)
- [Assets/Materials/EnvironmentMaterials/MoonSurfaceTexture.png.meta](Assets/Materials/EnvironmentMaterials/MoonSurfaceTexture.png.meta)
- [Assets/Prefabs/Environment/Moon.prefab](Assets/Prefabs/Environment/Moon.prefab)
- [Assets/Prefabs/Environment/Moon.prefab.meta](Assets/Prefabs/Environment/Moon.prefab.meta)
- [Assets/Prefabs/Environment/Sun.prefab](Assets/Prefabs/Environment/Sun.prefab)
- [Assets/Prefabs/Managers/EnvironmentEffectsManager.prefab](Assets/Prefabs/Managers/EnvironmentEffectsManager.prefab)
- [Assets/Scenes/LoaderScene.unity](Assets/Scenes/LoaderScene.unity)
- [Assets/Scripts/Api/Commands/AddAgent.cs](Assets/Scripts/Api/Commands/AddAgent.cs)
- [Assets/Scripts/Api/Commands/LoadScene.cs](Assets/Scripts/Api/Commands/LoadScene.cs)
- [Assets/Scripts/Components/ConnectionUI.cs](Assets/Scripts/Components/ConnectionUI.cs)
- [Assets/Scripts/Components/LoaderUI.cs](Assets/Scripts/Components/LoaderUI.cs)
- [Assets/Scripts/Components/RainVolume.cs](Assets/Scripts/Components/RainVolume.cs)
- [Assets/Scripts/Editor/DevelopmentSettingsWindow.cs](Assets/Scripts/Editor/DevelopmentSettingsWindow.cs)
- [Assets/Scripts/Editor/DevelopmentSettingsWindow.cs.meta](Assets/Scripts/Editor/DevelopmentSettingsWindow.cs.meta)
- [Assets/Scripts/Managers/AgentManager.cs](Assets/Scripts/Managers/AgentManager.cs)
- [Assets/Scripts/Managers/EnvironmentEffectsManager.cs](Assets/Scripts/Managers/EnvironmentEffectsManager.cs)
- [Assets/Scripts/Map/SunMoonPosition.cs](Assets/Scripts/Map/SunMoonPosition.cs)
- [Assets/Scripts/Map/SunMoonPosition.cs.meta](Assets/Scripts/Map/SunMoonPosition.cs.meta)
- [Assets/Scripts/Utilities/DevelopmentSettingsAsset.cs](Assets/Scripts/Utilities/DevelopmentSettingsAsset.cs)
- [Assets/Scripts/Utilities/DevelopmentSettingsAsset.cs.meta](Assets/Scripts/Utilities/DevelopmentSettingsAsset.cs.meta)
- [Assets/Scripts/Utilities/SDF/SDFPluginStub.cs](Assets/Scripts/Utilities/SDF/SDFPluginStub.cs)
- [Assets/Scripts/Web/Config.cs](Assets/Scripts/Web/Config.cs)
- [Assets/Scripts/Web/ConnectionManager.cs](Assets/Scripts/Web/ConnectionManager.cs)
- [Assets/Scripts/Web/DataModels.cs](Assets/Scripts/Web/DataModels.cs)
- [Assets/Scripts/Web/Loader.cs](Assets/Scripts/Web/Loader.cs)
- [Assets/Shaders/EnvironmentShaders/CloudGenerator.shadergraph](Assets/Shaders/EnvironmentShaders/CloudGenerator.shadergraph)

</details>



The Simulation Core is the central system that manages the entire simulation lifecycle in the SVL Simulator. It orchestrates the initialization, execution, and termination of simulations, handling everything from loading assets and spawning vehicles to controlling environmental effects and communicating with external systems. This document provides a technical overview of the core simulation systems and their interactions.

For information about specific subsystems, see:
- Sensor systems are covered in [Sensor System](#4)
- Map handling is covered in [Map System](#3)
- External communication protocols are covered in [External Communication](#5)

## Architecture Overview

The Simulation Core consists of several key components that work together to create and manage the simulation environment:

```mermaid
graph TD
    subgraph "Simulation Core"
        Loader["Loader<br>Manages simulation lifecycle"]
        Config["Config<br>Handles global settings"]
        ConnManager["ConnectionManager<br>Communication with cloud"]
        SimManager["SimulatorManager<br>Main simulation controller"]
        AgentManager["AgentManager<br>Manages vehicles/agents"]
        EnvManager["EnvironmentEffectsManager<br>Weather, time of day, etc."]

        Loader --> |"creates"| SimManager
        Loader --> |"uses"| Config
        Loader --> |"communicates with"| ConnManager
        SimManager --> |"controls"| AgentManager
        SimManager --> |"controls"| EnvManager
    end

    subgraph "External Systems"
        CloudAPI["CloudAPI<br>WISE platform"]
        AssetBundles["Asset Bundles<br>Maps, vehicles, sensors"]
        ApiController["API Manager<br>External commands"]
    end

    ConnManager <--> CloudAPI
    Loader --> |"downloads"| AssetBundles
    ApiController --> |"commands"| SimManager
```

Sources:
- [Assets/Scripts/Web/Loader.cs:137-282]()
- [Assets/Scripts/Web/Config.cs:27-112]()
- [Assets/Scripts/Web/ConnectionManager.cs:32-98]()
- [Assets/Scripts/Managers/AgentManager.cs:22-43]()
- [Assets/Scripts/Managers/EnvironmentEffectsManager.cs:28-114]()

## Simulation Lifecycle

The SVL Simulator follows a well-defined lifecycle managed by the `Loader` class, which tracks the simulation state through the `SimulatorStatus` enum:

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Loading: StartSimulation()
    Loading --> Starting: StartAsync()
    Starting --> Running: SetupScene() completes
    Running --> Stopping: StopAsync()
    Stopping --> Idle: Cleanup complete
    
    Loading --> Error: Exception
    Starting --> Error: Exception
    Running --> Error: Exception
    Error --> Stopping: StopAsync()
    Error --> Idle: If scene already unloaded
```

Sources:
- [Assets/Scripts/Web/Loader.cs:133-142]()
- [Assets/Scripts/Web/Loader.cs:182-242]()
- [Assets/Scripts/Web/Loader.cs:308-486]()
- [Assets/Scripts/Web/Loader.cs:516-607]()
- [Assets/Scripts/Web/Loader.cs:609-706]()

### Initialization

Initialization begins with the `Loader.StartSimulation()` method, which is invoked either through the UI or by receiving a simulation configuration from the cloud platform. The process includes:

1. Parsing the simulation configuration
2. Downloading required assets (vehicles, maps, sensors, etc.)
3. Setting up bridge connections
4. Loading the appropriate map scene

The `Loader` transitions through various status states (Idle → Loading → Starting) to track progress.

Sources:
- [Assets/Scripts/Web/Loader.cs:308-486]()
- [Assets/Scripts/Web/Config.cs:92-132]()

### Scene Setup and Execution

Once assets are downloaded, the `Loader` sets up the scene:

1. The map is loaded
2. Vehicle prefabs are instantiated through the `AgentManager`
3. Environmental effects are initialized
4. The `SimulatorManager` is created to manage the running simulation

During execution, the simulation runs with physics updates, sensor data generation, and agent control logic. External commands can modify the simulation state through the API.

Sources:
- [Assets/Scripts/Web/Loader.cs:708-801]()
- [Assets/Scripts/Web/Loader.cs:803-887]()
- [Assets/Scripts/Managers/AgentManager.cs:43-135]()

### Termination

When the simulation needs to end (through user action or API command), the `Loader.StopAsync()` method:

1. Stops any ongoing asset downloads
2. Sends analysis data to the cloud (if connected)
3. Destroys agents and simulation components
4. Unloads the scene and returns to the loader scene
5. Transitions back to the Idle state

Sources:
- [Assets/Scripts/Web/Loader.cs:609-706]()

## Key Components

### Loader

The `Loader` is the central controller for the simulator, responsible for:

- Managing the simulation lifecycle
- Downloading and loading assets
- Creating the `SimulatorManager`
- Reporting status to external systems
- Error handling and recovery

```csharp
public class Loader : MonoBehaviour
{
    // Status management
    private SimulatorStatus status = SimulatorStatus.Idle;
    public SimulatorStatus Status { get => status; }
    
    // Network and simulation data
    public SimulationNetwork Network { get; } = new SimulationNetwork();
    public SimulationData CurrentSimulation { get; private set; }
    public SimulationConfig SimConfig;
    
    // Key methods
    public async void StartSimulation(SimulationData simData)
    public void StartAsync(SimulationData simulation)
    public void StopAsync()
    
    // Asset loading
    public static GameObject LoadVehicleBundle(string bundlePath)
    public static void LoadMap(string assetGuid, string mapName, LoadSceneMode loadMode, Action<bool, string, string> callback)
    
    // Scene setup
    void SetupScene(SimulationData simulation)
}
```

Sources:
- [Assets/Scripts/Web/Loader.cs:144-282]()
- [Assets/Scripts/Web/Loader.cs:308-607]()
- [Assets/Scripts/Web/Loader.cs:609-706]()

### Config System

The `Config` class handles global settings and manages:

- Asset loading paths
- Server/client configuration
- Database connections
- Plugin registrations (sensors, bridges, NPCs)
- Initialization of external assets
- Asset bundle loading

```csharp
public static class Config
{
    // Global settings
    public static string CloudUrl = "https://wise.svlsimulator.com";
    public static string SimID;
    public static bool Headless = false;
    public static string Root;
    public static string PersistentDataPath;
    
    // Asset registries
    public static List<Manifest> LoadedAssets = new List<Manifest>();
    public static List<SensorConfig> Sensors;
    public static Dictionary<string, SensorBase> SensorTypeLookup = new Dictionary<string, SensorBase>();
    public static Dictionary<string, IControllable> Controllables = new Dictionary<string, IControllable>();
    public static Dictionary<string, NPCAssetData> NPCVehicles = new Dictionary<string, NPCAssetData>();
    
    // Initialization
    private static void Initialize()
    public static void LoadExternalAssets()
    
    // Asset handling
    public static void CheckDir(VfsEntry dir, AssetLoadFunc loadFunc)
    public static void LoadBridgePlugin(Manifest manifest, VfsEntry dir)
    public static void LoadSensorPlugin(Manifest manifest, VfsEntry dir)
}
```

Sources:
- [Assets/Scripts/Web/Config.cs:27-134]()
- [Assets/Scripts/Web/Config.cs:258-272]()
- [Assets/Scripts/Web/Config.cs:287-328]()
- [Assets/Scripts/Web/Config.cs:330-422]()

### Agent Management

The `AgentManager` handles all autonomous vehicles and ego vehicles (those controlled by the user):

- Spawning agents from configurations
- Setting up sensors on agents
- Managing agent life cycles
- Handling agent switching
- Providing agent status to other systems

```csharp
public class AgentManager : MonoBehaviour
{
    public GameObject CurrentActiveAgent { get; private set; } = null;
    public IAgentController CurrentActiveAgentController { get; private set; } = null;
    public List<AgentConfig> ActiveAgents { get; private set; } = new List<AgentConfig>();
    
    // Key methods
    public GameObject SpawnAgent(AgentConfig config)
    public void SpawnAgents(AgentConfig[] agentConfigs)
    public void SetCurrentActiveAgent(GameObject agent)
    public void SetCurrentActiveAgent(int index)
    public void DestroyAgent(GameObject go)
    public void Reset()
}
```

Sources:
- [Assets/Scripts/Web/Loader.cs:36-79]()
- [Assets/Scripts/Managers/AgentManager.cs:22-297]()

### Environment Effects System

The `EnvironmentEffectsManager` controls environmental conditions and time of day:

- Weather effects (rain, fog, wetness)
- Time of day calculations
- Sun and moon positioning
- Cloud rendering
- Environmental lighting

```csharp
public class EnvironmentEffectsManager : MonoBehaviour
{
    // Time of day
    public float CurrentTimeOfDay = 12f;
    public DateTime CurrentDateTime;
    public TimeOfDayCycleTypes CurrentTimeOfDayCycle = TimeOfDayCycleTypes.Freeze;
    public TimeOfDayStateTypes CurrentTimeOfDayState { get; private set; } = TimeOfDayStateTypes.Day;
    
    // Environment controls
    public float Rain = 0f;
    public float Fog = 0f;
    public float Cloud = 0f;
    public float Wet = 0f;
    public float Damage = 0f;
    
    // Key components
    public Light Sun { get; private set; }
    private Light Moon;
    
    // Methods
    private void TimeOfDayCycle()
    public void SetDateTime(DateTime dateTime)
    private void UpdateSunPosition()
    private void UpdateRain()
    private void UpdateFog(bool force = false)
}
```

Sources:
- [Assets/Scripts/Managers/EnvironmentEffectsManager.cs:28-124]()
- [Assets/Scripts/Managers/EnvironmentEffectsManager.cs:339-390]()
- [Assets/Scripts/Map/SunMoonPosition.cs:16-141]()

### Connection Management

The `ConnectionManager` handles communication with the WISE cloud platform:

- Authentication and session management
- Receiving simulation configurations
- Reporting status updates
- Handling network interruptions and reconnections

```csharp
public class ConnectionManager : MonoBehaviour
{
    public enum ConnectionStatus
    {
        Offline,
        Connecting,
        Connected,
        Online
    }
    
    static ConnectionStatus _status = ConnectionStatus.Offline;
    public static ConnectionStatus Status { get => _status; }
    
    public static ConnectionManager instance;
    public static CloudAPI API;
    
    // Methods
    async Task Connect()
    async Task ReadResponseLoop(Stream stream)
    public void Disconnect()
    async Task Parse(string s)
    public async void UpdateStatus(string status, string simGuid, string message = "")
}
```

Sources:
- [Assets/Scripts/Web/ConnectionManager.cs:32-98]()
- [Assets/Scripts/Web/ConnectionManager.cs:127-221]()
- [Assets/Scripts/Web/ConnectionManager.cs:257-333]()

## Data Flow

The SVL Simulator's data flow centers around configuration data and simulation state:

```mermaid
flowchart TD
    subgraph "Configuration Sources"
        CloudJSON["WISE Cloud JSON<br>From ConnectionManager"]
        LocalJSON["Local Simulation JSON<br>From Database"]
        APIJSON["API Command JSON<br>From API interfaces"]
    end

    subgraph "Configuration Objects"
        SimData["SimulationData<br>Raw configuration"]
        SimConfig["SimulationConfig<br>Processed configuration"]
    end

    subgraph "Asset Management"
        AssetDownload["DownloadManager<br>Downloads assets"]
        AssetBundle["AssetBundle<br>Unity asset containers"]
    end

    subgraph "Runtime Components"
        AgentConfig["AgentConfig<br>Vehicle configuration"]
        SensorSystem["SensorsController<br>Sensor setup and data"]
        EnvSystem["EnvironmentEffectsManager<br>Environment state"]
    end

    CloudJSON -->|"Parse JSON"| SimData
    LocalJSON -->|"Parse JSON"| SimData
    APIJSON -->|"Command parsing"| Runtime

    SimData -->|"Loader.StartSimulation()"| Loader
    Loader -->|"Creates"| SimConfig
    Loader -->|"Request downloads"| AssetDownload
    AssetDownload -->|"Returns paths"| Loader
    Loader -->|"Loads"| AssetBundle
    
    SimConfig -->|"Configuration data"| Runtime["Runtime Simulation<br>SimulatorManager"]
    Runtime -->|"Creates"| AgentConfig
    Runtime -->|"Configures"| EnvSystem
    AgentConfig -->|"Configures"| SensorSystem
```

Sources:
- [Assets/Scripts/Web/Loader.cs:137-142]()
- [Assets/Scripts/Web/Loader.cs:308-486]()
- [Assets/Scripts/Web/DataModels.cs:259-282]()
- [Assets/Scripts/Web/Loader.cs:81-132]()

## Simulation Data Structures

The core data structures that define a simulation include:

### SimulationData

The main container for all simulation configuration data:

```csharp
public class SimulationData : CloudIdData
{
    public string Version { get; set; }
    public bool ApiOnly { get; set; }
    public bool Interactive { get; set; }
    public bool Headless { get; set; }
    public DateTime TimeOfDay { get; set; }
    public float Rain { get; set; }
    public float Fog { get; set; }
    public float Wetness { get; set; }
    public float Cloudiness { get; set; }
    public float Damage { get; set; }
    public int? Seed { get; set; }
    public bool UseTraffic { get; set; }
    public bool UseBicyclists { get; set; }
    public bool UsePedestrians { get; set; }
    public MapData Map { get; set; }
    public VehicleData[] Vehicles { get; set; }
    public ClusterData Cluster { get; set; }
    public TemplateData Template { get; set; }
    public string TestReportId { get; set; }
    public NPCAssetData[] NPCs { get; set; }
    public PedAssetData[] Peds { get; set; }
}
```

### SimulationConfig

The processed configuration used during runtime:

```csharp
public class SimulationConfig
{
    public string Name;
    public string MapName;
    public string MapAssetGuid;
    public string[] Clusters;
    public string ClusterName;
    public bool ApiOnly;
    public bool Headless;
    public bool Interactive;
    public DateTime TimeOfDay;
    public float Rain;
    public float Fog;
    public float Wetness;
    public float Cloudiness;
    public float Damage;
    public AgentConfig[] Agents;
    public bool UseTraffic;
    public bool UsePedestrians;
    public int? Seed;
    public string TestReportId;
}
```

### AgentConfig

The configuration for an individual agent (vehicle):

```csharp
public class AgentConfig
{
    public string Name;
    public uint GTID;
    public string AssetGuid;
    public string AssetBundle;
    public GameObject Prefab;
    public GameObject AgentGO;
    public BridgeData BridgeData;
    public BridgePlugin Bridge;
    public string Connection;
    public SensorData[] Sensors;
    public Vector3 Position;
    public Quaternion Rotation;
}
```

Sources:
- [Assets/Scripts/Web/DataModels.cs:259-282]()
- [Assets/Scripts/Web/Loader.cs:81-132]()
- [Assets/Scripts/Web/Loader.cs:36-79]()

## Extending the Simulation Core

The Simulation Core can be extended in several ways:

1. **Adding New Vehicle Types**: Create a new prefab and register it with the system through the appropriate APIs.

2. **Creating Environmental Effects**: Extend the `EnvironmentEffectsManager` to include new weather or lighting conditions.

3. **Custom Simulation Runners**: Implement custom simulation initialization logic by extending the simulation data models and creating handlers in the Loader.

4. **Plugin Systems**: The SVL Simulator supports various plugin types (sensors, bridges, controllables) which can be added to extend functionality.

Sources:
- [Assets/Scripts/Web/Config.cs:258-272]()
- [Assets/Scripts/Web/Config.cs:287-328]()
- [Assets/Scripts/Web/Config.cs:330-422]()
- [Assets/Scripts/Utilities/SDF/SDFPluginStub.cs:14-80]()

## Conclusion

The Simulation Core provides the foundation for all simulation activities in the SVL Simulator. It manages the lifecycle of simulations from initialization to termination, coordinates between different subsystems, and handles external communication. Understanding the Simulation Core is essential for working with or extending the SVL Simulator.

---

# Page: Loader and Configuration System

# Loader and Configuration System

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
- [Assets/Scripts/Utilities/DevelopmentSettingsAsset.cs](Assets/Scripts/Utilities/DevelopmentSettingsAsset.cs)
- [Assets/Scripts/Utilities/DevelopmentSettingsAsset.cs.meta](Assets/Scripts/Utilities/DevelopmentSettingsAsset.cs.meta)
- [Assets/Scripts/Utilities/SDF/SDFPluginStub.cs](Assets/Scripts/Utilities/SDF/SDFPluginStub.cs)
- [Assets/Scripts/Web/Config.cs](Assets/Scripts/Web/Config.cs)
- [Assets/Scripts/Web/ConnectionManager.cs](Assets/Scripts/Web/ConnectionManager.cs)
- [Assets/Scripts/Web/DataModels.cs](Assets/Scripts/Web/DataModels.cs)
- [Assets/Scripts/Web/Loader.cs](Assets/Scripts/Web/Loader.cs)

</details>



The Loader and Configuration System forms the foundation of the SVL Simulator, managing the entire simulation lifecycle from initialization to shutdown. It handles asset loading, simulation configuration, scene setup, and serves as the central coordination point between the user interface, cloud connectivity, and the simulation environment.

For information about external communication protocols with autonomous driving stacks, see [Bridge System](#5.1) and [API Manager](#5.2).

## System Architecture

The Loader and Configuration System consists of several key components that work together to create and manage simulations:

```mermaid
graph TD
    subgraph "Core Components"
        Loader["Loader Class"]
        Config["Config Static Class"]
        ConnectionManager["ConnectionManager"]
        SimConfig["SimulationConfig"]
    end
    
    subgraph "Asset Management"
        DownloadManager["DownloadManager"]
        AssetBundle["AssetBundle System"]
    end
    
    subgraph "Simulation Runtime"
        SimManager["SimulatorManager"]
        AgentManager["AgentManager"]
    end
    
    subgraph "User Interface"
        ConnectionUI["ConnectionUI"]
    end
    
    Loader -->|"creates"| SimConfig
    Loader -->|"uses"| DownloadManager
    Loader -->|"creates"| SimManager
    Loader -->|"references"| ConnectionManager
    Loader -->|"updates UI"| ConnectionUI
    
    Config -->|"provides settings to"| Loader
    ConnectionManager -->|"starts simulation via"| Loader
    SimConfig -->|"configures"| SimManager
    DownloadManager -->|"loads from"| AssetBundle
    SimManager -->|"creates"| AgentManager
```

Sources: [Assets/Scripts/Web/Loader.cs:144-183](), [Assets/Scripts/Web/Config.cs:27-55]()

## Simulation Lifecycle

The SVL Simulator operates through a well-defined state machine managed by the Loader class:

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Loading: StartSimulation()
    Loading --> Starting: StartAsync()
    Loading --> Stopping: Error/Cancel
    Starting --> Running: SetupScene()
    Starting --> Stopping: Error
    Running --> Stopping: StopAsync()
    Stopping --> Idle: Scene unloaded
    
    note right of Idle: "No simulation running"
    note right of Loading: "Downloading assets"
    note right of Starting: "Setting up scene"
    note right of Running: "Simulation active"
    note right of Stopping: "Cleanup resources"
```

Sources: [Assets/Scripts/Web/Loader.cs:134-142](), [Assets/Scripts/Web/Loader.cs:182-242]()

### Status Transitions

The Loader tracks simulation status through the `SimulatorStatus` enum and manages transitions via the `reportStatus` method. Status changes are propagated to the ConnectionManager when operating in online mode.

```csharp
public enum SimulatorStatus
{
    Idle,
    Loading,
    Starting,
    Running,
    Error,
    Stopping
}
```

Sources: [Assets/Scripts/Web/Loader.cs:134-142](), [Assets/Scripts/Web/Loader.cs:182-236]()

## Initialization Process

When the simulator starts, it performs several initialization steps:

```mermaid
sequenceDiagram
    participant App as Application
    participant Config as Config
    participant AssetSystem as "Asset System"
    participant Loader as Loader
    participant ConnectionManager as ConnectionManager
    
    App->>Config: Initialize()
    Config->>Config: Parse config.yml
    Config->>Config: Parse command line arguments
    Config->>Config: Create persistent paths
    Config->>AssetSystem: Load built-in assets
    Config->>AssetSystem: Load external assets (sensors, bridges, NPCs)
    Config->>Config: Initialize database
    
    App->>Loader: Start()
    Loader->>Loader: Initialize loader
    Loader->>ConnectionManager: Update connection status
    
    alt If in development mode
        Loader->>Loader: Load development simulation
    end
```

Sources: [Assets/Scripts/Web/Config.cs:92-132](), [Assets/Scripts/Web/Loader.cs:244-293]()

## Simulation Start Sequence

The simulation start sequence involves multiple steps for downloading assets, loading the map, and setting up the scene:

```mermaid
sequenceDiagram
    participant CM as ConnectionManager
    participant Loader
    participant DM as DownloadManager
    participant SM as SceneManager
    participant SimManager as SimulatorManager
    participant AgentManager
    
    CM->>Loader: StartSimulation(SimulationData)
    activate Loader
    
    Loader->>Loader: reportStatus(Loading)
    Loader->>DM: Download map asset
    Loader->>DM: Download vehicle assets
    Loader->>DM: Download bridge assets
    Loader->>DM: Download sensor assets
    
    Loader->>Loader: StartAsync()
    Loader->>Loader: reportStatus(Starting)
    Loader->>Loader: Create SimulationConfig
    
    alt If map exists
        Loader->>SM: LoadMap()
        SM-->>Loader: Scene loaded callback
    end
    
    Loader->>Loader: SetupScene()
    Loader->>Loader: Load vehicle prefabs
    Loader->>SimManager: CreateSimulatorManager()
    SimManager->>SimManager: Init(seed)
    SimManager->>AgentManager: SpawnAgents()
    
    Loader->>Loader: reportStatus(Running)
    deactivate Loader
```

Sources: [Assets/Scripts/Web/Loader.cs:308-514](), [Assets/Scripts/Web/Loader.cs:516-607](), [Assets/Scripts/Web/Loader.cs:803-887]()

### Starting Simulation from the Cloud

When connected to the cloud service (WISE), the system receives simulation configurations through the ConnectionManager. When a "Config" message is received with simulation data, it's passed to the Loader to start:

```csharp
// In ConnectionManager.Parse method
case "Config":
{
    Status = ConnectionStatus.Online;
    
    SimulationData simData;
    try
    {
        simData = deserialized["data"].ToObject<SimulationData>();
        SimulationConfigUtils.ProcessKnownTemplates(ref simData);
    }
    catch (Exception e)
    {
        Debug.LogError($"[CONN] Failed to parse Config data: '{s}'");
        Debug.LogException(e);
        throw;
    }
    Loader.Instance.StartSimulation(simData);
}
```

Sources: [Assets/Scripts/Web/ConnectionManager.cs:257-299]()

## Map and Asset Loading

The system handles loading different types of assets, with maps being particularly important as they define the simulation environment:

### Map Loading Process

```mermaid
graph TD
    subgraph "Map Loading Process"
        Start["LoadMap() called"]
        Open["Open map bundle (.zip)"]
        ReadManifest["Read manifest.json"]
        VersionCheck["Check asset format version"]
        LoadTextures["Load texture bundle if available"]
        LoadMap["Load map bundle for platform"]
        LoadScene["Load scene from bundle"]
        Callback["Execute callback with scene name"]
    end
    
    Start --> Open
    Open --> ReadManifest
    ReadManifest --> VersionCheck
    VersionCheck --> LoadTextures
    LoadTextures --> LoadMap
    LoadMap --> LoadScene
    LoadScene --> Callback
```

Sources: [Assets/Scripts/Web/Loader.cs:708-801]()

The `LoadMap` method handles the process of loading a map asset bundle:

1. Open the .zip file containing the asset bundle
2. Read the manifest to get asset information
3. Verify the asset format version
4. Load texture bundle if available
5. Load the appropriate platform-specific map bundle
6. Load the scene from the bundle
7. Execute callback when complete

## Configuration System

The configuration system uses multiple sources to establish simulator settings:

```mermaid
graph LR
    subgraph "Configuration Sources"
        ConfigFile["config.yml File"]
        CommandLine["Command Line Args"]
        CloudConfig["WISE Cloud Config"]
        DevSettings["Development Settings"]
    end
    
    subgraph "Configuration Storage"
        ConfigClass["Config Static Class"]
        SimData["SimulationData"]
        SimConfig["SimulationConfig"]
    end
    
    ConfigFile -->|"ParseConfigFile()"| ConfigClass
    CommandLine -->|"ParseCommandLine()"| ConfigClass
    CloudConfig -->|"Parse() message"| SimData
    DevSettings -->|"Editor only"| SimData
    
    SimData -->|"Creates"| SimConfig
    ConfigClass -->|"Global settings"| Loader
```

Sources: [Assets/Scripts/Web/Config.cs:246-397](), [Assets/Scripts/Web/Loader.cs:81-132]()

### Configuration Parameters

The configuration includes various parameters that control the simulation behavior:

| Parameter Type | Examples | Description |
|----------------|----------|-------------|
| Global Settings | `CloudUrl`, `ApiHost`, `ApiPort` | Common settings for the entire application |
| Simulation Settings | `Name`, `Seed`, `TimeOfDay`, `Weather` | Settings specific to a simulation instance |
| Map Settings | `MapName`, `MapAssetGuid` | Map configuration |
| Agent Settings | `Vehicles`, `Position`, `Rotation` | Configuration for ego vehicles |
| Environment Settings | `Rain`, `Fog`, `Wetness`, `Cloudiness` | Weather and environment conditions |
| Traffic Settings | `UseTraffic`, `UsePedestrians` | Control of NPCs and pedestrians |

Sources: [Assets/Scripts/Web/Loader.cs:81-132](), [Assets/Scripts/Web/DataModels.cs:259-282]()

## Agent Management

The `AgentManager` is responsible for spawning and managing vehicles in the simulation:

```mermaid
sequenceDiagram
    participant Loader
    participant SimManager as SimulatorManager
    participant AgentManager
    participant Agent as "Agent GameObject"
    participant SensorController
    participant Bridge
    
    Loader->>SimManager: CreateSimulatorManager()
    SimManager->>AgentManager: Create
    
    AgentManager->>Agent: SpawnAgent(AgentConfig)
    activate AgentManager
    Agent->>Agent: Add components (VehicleLane, BaseLink)
    Agent->>SensorController: SetupSensors(config.Sensors)
    
    alt If bridge data exists
        Agent->>Bridge: Init(bridge)
        Agent->>Bridge: Connect(connectionString)
    end
    
    Agent->>Agent: Init()
    AgentManager->>AgentManager: SetCurrentActiveAgent()
    deactivate AgentManager
```

Sources: [Assets/Scripts/Managers/AgentManager.cs:43-135](), [Assets/Scripts/Managers/AgentManager.cs:137-297]()

The `SpawnAgent` method in `AgentManager` is responsible for:

1. Instantiating the vehicle prefab
2. Setting up components (controller, sensors, bridge)
3. Positioning the vehicle
4. Initializing the agent controller
5. Setting up environmental effects

## Development and Testing Support

The system includes special features for development mode, particularly in the Unity Editor:

1. Support for local prefabs instead of asset bundles
2. Development settings window for configuring test simulations
3. Debug logging for asset loading and simulation steps
4. Special handling for sensor and bridge plugins in development

Sources: [Assets/Scripts/Editor/DevelopmentSettingsWindow.cs:57-73](), [Assets/Scripts/Utilities/DevelopmentSettingsAsset.cs:16-24]()

## API Integration

The Loader system integrates with the API system to allow external control. Key API commands include:

### LoadScene Command

```csharp
// API command for loading a map via external API
public async void Execute(JSONNode args)
{
    var api = ApiManager.Instance;
    var mapId = args["scene"].Value;
    int? seed = null;
    if (!args["seed"].IsNull)
    {
        seed = args["seed"].AsInt;
    }
    try
    {
        await LoadMap(args, mapId, seed);
    }
    catch (Exception e)
    {
        api.SendError(this, e.Message);
        Executed?.Invoke(this);
    }
}
```

### AddAgent Command

The AddAgent command allows API clients to spawn vehicles into the simulation:

```csharp
// Simplified add agent command
public async void Execute(JSONNode args)
{
    var name = args["name"].Value;
    var type = args["type"].AsInt;
    var position = args["state"]["transform"]["position"].ReadVector3();
    var rotation = args["state"]["transform"]["rotation"].ReadVector3();
    
    if (type == (int)AgentType.Ego)
    {
        // Download vehicle and create ego agent
        VehicleDetailData vehicleData = await ConnectionManager.API.GetByIdOrName<VehicleDetailData>(name);
        var config = new AgentConfig(vehicleData.ToVehicleData());
        config.Position = position;
        config.Rotation = Quaternion.Euler(rotation);
        // Download assets and spawn agent
    }
    else if (type == (int)AgentType.Npc)
    {
        // Create NPC vehicle
    }
    else if (type == (int)AgentType.Pedestrian)
    {
        // Create pedestrian
    }
}
```

Sources: [Assets/Scripts/Api/Commands/LoadScene.cs:31-159](), [Assets/Scripts/Api/Commands/AddAgent.cs:30-259]()

## User Interface Integration

The `ConnectionUI` class provides user interface integration for the Loader system:

```csharp
public void UpdateStatus(ConnectionManager.ConnectionStatus status, string message)
{
    switch (status)
    {
        case ConnectionManager.ConnectionStatus.Connecting:
            statusText.text = message;
            unlinkButton.interactable = false;
            linkButton.gameObject.SetActive(false);
            statusButtonIcon.color = offlineColor;
            // ...
            break;
        case ConnectionManager.ConnectionStatus.Connected:
            // Update UI for Connected state
            break;
        case ConnectionManager.ConnectionStatus.Offline:
            // Update UI for Offline state
            break;
        case ConnectionManager.ConnectionStatus.Online:
            // Update UI for Online state
            break;
    }
}
```

The UI provides different views based on the connection status and loader state:

```mermaid
graph TD
    subgraph "UI States"
        Start["Start State"]
        Progress["Progress State"]
        Ready["Ready State"]
        Online["Online State"]
        Offline["Offline State"]
    end
    
    Start -->|"StartSimulation()"| Progress
    Progress -->|"SetupComplete"| Ready
    Start -->|"Go Online"| Online
    Start -->|"Stay Offline"| Offline
    Online -->|"Go Offline"| Offline
    Offline -->|"Go Online"| Online
    Ready -->|"StopAsync()"| Start
```

Sources: [Assets/Scripts/Components/ConnectionUI.cs:102-159](), [Assets/Scripts/Components/ConnectionUI.cs:251-267]()

## Conclusion

The Loader and Configuration System forms the backbone of the SVL Simulator, providing:

1. A structured approach to simulation lifecycle management
2. Flexible configuration from multiple sources
3. Asset loading and management
4. Integration with the cloud platform (WISE)
5. User interface interaction
6. API support for external control

By understanding this system, developers can effectively work with the simulator, create custom simulations, and extend its functionality.

Sources: [Assets/Scripts/Web/Loader.cs](), [Assets/Scripts/Web/Config.cs](), [Assets/Scripts/Web/ConnectionManager.cs](), [Assets/Scripts/Managers/AgentManager.cs]()

---

# Page: NPC and Pedestrian Simulation

# NPC and Pedestrian Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Assets/Scripts/Managers/MapManager.cs](Assets/Scripts/Managers/MapManager.cs)
- [Assets/Scripts/Managers/NPCManager.cs](Assets/Scripts/Managers/NPCManager.cs)
- [Assets/Scripts/Managers/PedestrianManager.cs](Assets/Scripts/Managers/PedestrianManager.cs)
- [Assets/Scripts/Managers/SimulatorManager.cs](Assets/Scripts/Managers/SimulatorManager.cs)
- [Assets/Scripts/Map/MapIntersection.cs](Assets/Scripts/Map/MapIntersection.cs)
- [Assets/Scripts/Utilities/Utility.cs](Assets/Scripts/Utilities/Utility.cs)
- [Assets/Scripts/Utilities/WaypointQueue.cs](Assets/Scripts/Utilities/WaypointQueue.cs)

</details>



## Purpose and Scope

This document explains the systems responsible for simulating non-player vehicles (NPCs) and pedestrians in the SVL Simulator. It covers the spawning mechanisms, AI behavior control, traffic rule compliance, and despawning processes for both NPCs and pedestrians. For information about environment effects like weather that may affect NPC behavior, see [Environment Effects System](#2.3).

## System Architecture

The NPC and pedestrian simulation consists of two primary managers (`NPCManager` and `PedestrianManager`) that work together with the map system to create realistic traffic and pedestrian behaviors. Both managers follow similar patterns with pools of entities, spawn systems, and behavior controllers.

### Component Overview

```mermaid
graph TD
    subgraph "Simulation Core"
        SimMgr["SimulatorManager"]
        NPCMgr["NPCManager"]
        PedMgr["PedestrianManager"]
        MapMgr["MapManager"]
    end

    subgraph "Map Elements"
        MapInter["MapIntersection"]
        MapTLane["MapTrafficLane"]
        MapPLane["MapPedestrianLane"]
        MapSignal["MapSignal"]
    end

    subgraph "NPC Components"
        NPCCtrl["NPCController"]
        NPCBehavior["NPCLaneFollowBehaviour"]
        WpQueue["WaypointQueue"]
    end

    subgraph "Pedestrian Components"
        PedCtrl["PedestrianController"]
        NavAgent["NavMeshAgent"]
    end

    SimMgr --> NPCMgr
    SimMgr --> PedMgr
    SimMgr --> MapMgr

    NPCMgr --> NPCCtrl
    NPCCtrl --> NPCBehavior
    NPCBehavior --> WpQueue
    WpQueue --> MapTLane

    PedMgr --> PedCtrl
    PedCtrl --> NavAgent
    NavAgent --> MapPLane

    MapMgr --> MapInter
    MapMgr --> MapTLane
    MapMgr --> MapPLane
    MapInter --> MapSignal

    MapInter --> NPCCtrl
    MapTLane --> NPCCtrl
    MapPLane --> PedCtrl
```

*NPC and Pedestrian Simulation Component Architecture*

Sources: [Assets/Scripts/Managers/SimulatorManager.cs:60-70](), [Assets/Scripts/Managers/NPCManager.cs:23-41](), [Assets/Scripts/Managers/PedestrianManager.cs:25-43]()

## Initialization Process

The system initializes as follows:

1. `SimulatorManager` creates instances of `NPCManager` and `PedestrianManager`
2. Random seeds are assigned to ensure deterministic behavior
3. NPC and pedestrian asset data is loaded from the configured simulation
4. Entity pools are created to efficiently manage the simulation entities
5. Traffic and pedestrian systems are activated based on configuration

```mermaid
sequenceDiagram
    participant SimulatorManager
    participant NPCManager
    participant PedestrianManager
    participant MapManager
    
    SimulatorManager->>NPCManager: Instantiate
    SimulatorManager->>NPCManager: InitRandomGenerator(seed)
    SimulatorManager->>PedestrianManager: Instantiate
    SimulatorManager->>PedestrianManager: InitRandomGenerator(seed)
    
    SimulatorManager->>+NPCManager: SpawnNPCPool()
    NPCManager-->>-SimulatorManager: NPC Pool Created
    
    SimulatorManager->>+PedestrianManager: SpawnPedPool()
    PedestrianManager-->>-SimulatorManager: Pedestrian Pool Created
    
    SimulatorManager->>MapManager: Reset()
    MapManager->>MapManager: Initialize traffic signals
    
    Note over SimulatorManager,MapManager: System Ready
```

*Initialization Sequence*

Sources: [Assets/Scripts/Managers/SimulatorManager.cs:184-197](), [Assets/Scripts/Managers/NPCManager.cs:135-147](), [Assets/Scripts/Managers/PedestrianManager.cs:101-106]()

## NPC Simulation

### NPC Types and Configuration

The NPCManager supports various vehicle types with configurable frequency weights, allowing for realistic traffic composition. Vehicle types include sedans, SUVs, trucks, buses, and more.

| NPC Size Type | Default Weight | Description |
|---------------|----------------|-------------|
| Compact       | 5              | Small passenger cars |
| MidSize       | 6              | Medium-sized cars |
| Luxury        | 2              | Luxury cars |
| Sport         | 1              | Sports cars |
| LightTruck    | 2              | Light trucks and pickups |
| SUV           | 4              | Sport utility vehicles |
| MiniVan       | 3              | Minivans |
| Large         | 2              | Large vehicles |
| Emergency     | 1              | Emergency vehicles |
| Bus           | 1              | Buses |
| Trailer       | 0              | Trailers (disabled by default) |
| Motorcycle    | 1              | Motorcycles |
| Bicycle       | 1              | Bicycles |
| F1Tenth       | 1              | Small race cars |

Sources: [Assets/Scripts/Managers/NPCManager.cs:25-41]()

### NPC Pooling System

The NPC system uses a pooling mechanism to efficiently manage entities:

1. A pool of NPC objects is created at initialization time
2. NPCs are initially inactive (disabled GameObjects)
3. When needed, NPCs are activated and placed on the map
4. When no longer needed, NPCs are deactivated and returned to the pool
5. This approach minimizes the overhead of creating/destroying GameObjects

```mermaid
graph TD
    Init["Initialize Pool"] --> Inactive["Inactive NPC Pool"]
    Inactive --> |"SpawnNPC()"| Active["Active NPCs on Map"]
    Active --> |"DespawnNPC()"| Inactive
    Active --> |"CheckDistanceFromEgo"| OutOfRange["NPCs Out of Range"]
    OutOfRange --> |"DespawnNPC()"| Inactive
    Inactive --> |"SetNPCOnMap()"| Active
```

*NPC Pool Management Flow*

Sources: [Assets/Scripts/Managers/NPCManager.cs:221-280](), [Assets/Scripts/Managers/NPCManager.cs:311-356](), [Assets/Scripts/Managers/NPCManager.cs:373-393]()

### NPC Behavior and Navigation

NPCs navigate using a lane-based system:

1. Each NPC is assigned to a traffic lane when spawned
2. The NPC controller uses a `WaypointQueue` to follow the lane's path
3. When reaching the end of a lane, the NPC selects the next lane from connected lanes
4. NPCs can detect and respond to other vehicles, stop signs, and traffic signals
5. Speed is adjusted based on various factors like curvature and nearby vehicles

At intersections, NPCs follow these rules:

1. For traffic signals, NPCs stop on red and proceed on green
2. For stop signs, NPCs enter a queue and proceed in order
3. NPCs yield to other vehicles that have the right of way

Sources: [Assets/Scripts/Utilities/WaypointQueue.cs:17-107](), [Assets/Scripts/Map/MapIntersection.cs:206-221]()

## Pedestrian Simulation

### Pedestrian Pooling System

Similar to NPCs, pedestrians are managed through a pooling system:

1. A pool of pedestrian objects is created during initialization
2. Pedestrians are spawned from predefined spawn points associated with pedestrian lanes
3. The number of active pedestrians is limited by the map's configuration
4. Pedestrians follow paths along designated pedestrian lanes
5. When pedestrians reach their destination or are no longer needed, they are returned to the pool

```mermaid
graph TD
    Init["Initialize Pool"] --> Inactive["Inactive Pedestrian Pool"]
    Inactive --> |"SpawnPedestrian()"| Active["Active Pedestrians on Map"]
    Active --> |"DespawnPed()"| Inactive
    Inactive --> |"SetPedOnMap()"| Active
    Active --> |"Complete Path"| Inactive
```

*Pedestrian Pool Management Flow*

Sources: [Assets/Scripts/Managers/PedestrianManager.cs:221-297](), [Assets/Scripts/Managers/PedestrianManager.cs:299-330]()

### Pedestrian Navigation

Pedestrians utilize Unity's NavMesh system for navigation:

1. Pedestrians are spawned on pedestrian lanes
2. Each pedestrian is assigned a path with waypoints
3. The pedestrian controller uses NavMeshAgent to navigate between waypoints
4. Pedestrians can detect and avoid obstacles and other pedestrians
5. At intersections, pedestrians obey crosswalk signals

Sources: [Assets/Scripts/Managers/PedestrianManager.cs:310-318]()

## Map Integration

Both NPCs and pedestrians rely on the map system for navigation and behavior:

### Traffic Lanes and Intersections

```mermaid
graph LR
    subgraph "Map Elements"
        TLane["MapTrafficLane"]
        PLane["MapPedestrianLane"]
        Intersection["MapIntersection"]
        Signal["MapSignal"]
        StopLine["MapLine (StopLine)"]
    end

    Intersection --> Signal
    Intersection --> StopLine
    Intersection --> TLane
    Intersection --> PLane
    StopLine --> Signal
    
    TLane --> |"contains"| WPoints["Waypoints"]
    TLane --> |"connects to"| NextLanes["Next Connected Lanes"]
    PLane --> |"contains"| PedPoints["Pedestrian Waypoints"]
    Signal --> |"controls"| StopLine
    Signal --> |"has states"| States["Red/Yellow/Green/Off"]
```

*Map Elements Used for Navigation*

Sources: [Assets/Scripts/Map/MapIntersection.cs:39-142](), [Assets/Scripts/Managers/MapManager.cs:59-87]()

### Spawn Points and Management

The `SpawnsManager` component (used by both NPCManager and PedestrianManager) handles spawn points:

1. Valid spawn points are identified on traffic lanes and pedestrian lanes
2. When spawning entities, the system checks for available spawn points
3. Spawn points are selected based on various criteria, including distance from other entities
4. Raycasting is used to ensure there are no obstacles at the spawn location

Sources: [Assets/Scripts/Managers/NPCManager.cs:311-356](), [Assets/Scripts/Managers/PedestrianManager.cs:299-320]()

## Physics Update Loop

The simulation updates through the physics update loop:

```mermaid
sequenceDiagram
    participant SimMgr as SimulatorManager
    participant NPCMgr as NPCManager
    participant PedMgr as PedestrianManager
    participant NPCs as NPC Controllers
    participant Peds as Pedestrian Controllers

    loop Every FixedUpdate
        SimMgr->>+SimMgr: PhysicsUpdate()
        SimMgr->>+NPCMgr: PhysicsUpdate()
        
        alt NPCActive == true
            NPCMgr->>NPCMgr: SetNPCOnMap()
        else NPCActive == false
            NPCMgr->>NPCMgr: DespawnAllNPC()
        end
        
        NPCMgr->>NPCs: PhysicsUpdate()
        NPCs-->>NPCMgr: Update completed
        NPCMgr-->>-SimMgr: NPC update completed
        
        SimMgr->>+PedMgr: PhysicsUpdate()
        
        alt PedestriansActive == true
            PedMgr->>PedMgr: SetPedOnMap()
        else PedestriansActive == false
            PedMgr->>PedMgr: DespawnAllPeds()
        end
        
        PedMgr->>Peds: PhysicsUpdate()
        Peds-->>PedMgr: Update completed
        PedMgr-->>-SimMgr: Pedestrian update completed
        
        SimMgr-->>-SimMgr: Physics frame complete
    end
```

*Physics Update Loop*

Sources: [Assets/Scripts/Managers/SimulatorManager.cs:644-651](), [Assets/Scripts/Managers/NPCManager.cs:193-221](), [Assets/Scripts/Managers/PedestrianManager.cs:193-219]()

## Network Communication

For distributed simulations, both NPCManager and PedestrianManager implement network communication:

1. Both managers implement `IMessageSender` and `IMessageReceiver` interfaces
2. When entities are spawned or despawned, messages are broadcasted to all clients
3. Clients receive these messages and update their local simulation accordingly
4. Entity positions and states are synchronized across all nodes in the simulation

Sources: [Assets/Scripts/Managers/NPCManager.cs:539-643](), [Assets/Scripts/Managers/PedestrianManager.cs:375-465]()

## Resetting the Simulation

Both managers support resetting the simulation to its initial state:

1. All active entities are despawned
2. Random generators are reinitialized with the original seeds
3. Entity pools are cleared and recreated
4. Intersections are reset to their initial states
5. Callbacks are cleared

This ensures deterministic behavior when rerunning a simulation with the same configuration.

Sources: [Assets/Scripts/Managers/NPCManager.cs:436-451](), [Assets/Scripts/Managers/PedestrianManager.cs:351-364]()

---

# Page: Environment Effects System

# Environment Effects System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Assets/Materials/EnvironmentMaterials/CloudsSky.mat](Assets/Materials/EnvironmentMaterials/CloudsSky.mat)
- [Assets/Materials/EnvironmentMaterials/MoonSurfaceTexture.png](Assets/Materials/EnvironmentMaterials/MoonSurfaceTexture.png)
- [Assets/Materials/EnvironmentMaterials/MoonSurfaceTexture.png.meta](Assets/Materials/EnvironmentMaterials/MoonSurfaceTexture.png.meta)
- [Assets/Prefabs/Environment/Moon.prefab](Assets/Prefabs/Environment/Moon.prefab)
- [Assets/Prefabs/Environment/Moon.prefab.meta](Assets/Prefabs/Environment/Moon.prefab.meta)
- [Assets/Prefabs/Environment/Sun.prefab](Assets/Prefabs/Environment/Sun.prefab)
- [Assets/Prefabs/Managers/EnvironmentEffectsManager.prefab](Assets/Prefabs/Managers/EnvironmentEffectsManager.prefab)
- [Assets/Scripts/Components/RainVolume.cs](Assets/Scripts/Components/RainVolume.cs)
- [Assets/Scripts/Managers/EnvironmentEffectsManager.cs](Assets/Scripts/Managers/EnvironmentEffectsManager.cs)
- [Assets/Scripts/Map/SunMoonPosition.cs](Assets/Scripts/Map/SunMoonPosition.cs)
- [Assets/Scripts/Map/SunMoonPosition.cs.meta](Assets/Scripts/Map/SunMoonPosition.cs.meta)
- [Assets/Shaders/EnvironmentShaders/CloudGenerator.shadergraph](Assets/Shaders/EnvironmentShaders/CloudGenerator.shadergraph)

</details>



The Environment Effects System is responsible for simulating realistic environmental conditions in the SVL Simulator, including weather effects, time of day, lighting, and celestial body (sun and moon) management. This system allows for dynamic changes to the simulation environment, enhancing realism and enabling testing of autonomous vehicles under various weather and lighting conditions.

For information about NPC and pedestrian simulation, see [NPC and Pedestrian Simulation](#2.2).

## System Overview

The Environment Effects System manages several key aspects of the simulation environment:

1. Time of day and celestial bodies (sun/moon)
2. Weather effects (rain, fog, clouds)
3. Surface conditions (wetness, damage)
4. Visual effects and lighting

```mermaid
graph TD
    subgraph "Environment Effects System"
        EEM["EnvironmentEffectsManager"]
        TOD["Time of Day System"]
        WES["Weather Effects System"]
        SMP["SunMoonPosition"]
        PPV["Post-Processing Volume"]
    end

    subgraph "External Systems"
        SM["SimulatorManager"]
        UI["UIManager"]
        MAP["MapOrigin"]
        NM["Network System"]
    end

    EEM --> TOD
    EEM --> WES
    EEM --> SMP
    EEM --> PPV

    SM --> EEM
    EEM --> UI
    MAP --> EEM
    EEM --> NM

    classDef system font-weight:bold;
    class EEM,TOD,WES,SMP,PPV system;
```

Sources: [Assets/Scripts/Managers/EnvironmentEffectsManager.cs:28-612](), [Assets/Scripts/Map/SunMoonPosition.cs:17-395]()

## Core Components

### EnvironmentEffectsManager

The `EnvironmentEffectsManager` is the central controller for all environment-related effects. It's implemented as a MonoBehaviour and is responsible for initializing, updating, and coordinating all environmental systems.

Key responsibilities:
- Managing time of day and day/night cycles
- Controlling weather effects (rain, fog, clouds)
- Updating surface conditions (wetness, damage)
- Positioning sun and moon based on time and geo-location
- Synchronizing environment state across networked simulations

```mermaid
classDiagram
    class EnvironmentEffectsManager {
        +float CurrentTimeOfDay
        +DateTime CurrentDateTime
        +TimeOfDayCycleTypes CurrentTimeOfDayCycle
        +TimeOfDayStateTypes CurrentTimeOfDayState
        +float Rain
        +float Fog
        +float Cloud
        +float Wet
        +float Damage
        +Light Sun
        +Light Moon
        +InitRandomGenerator(int seed)
        +Reset()
        +SetDateTime(DateTime dateTime)
        +InitRainVFX(Transform transform)
        +ClearRainVFX(Transform transform)
    }
    
    class TimeOfDayStateTypes {
        <<enumeration>>
        Day
        Night
        Sunrise
        Sunset
    }
    
    class TimeOfDayCycleTypes {
        <<enumeration>>
        Freeze
        Normal
        Double
        Quadruple
    }
    
    EnvironmentEffectsManager --> TimeOfDayStateTypes
    EnvironmentEffectsManager --> TimeOfDayCycleTypes
```

Sources: [Assets/Scripts/Managers/EnvironmentEffectsManager.cs:28-167](), [Assets/Prefabs/Managers/EnvironmentEffectsManager.prefab:34-64]()

## Time of Day System

The Time of Day system controls the day/night cycle, sun and moon positioning, and lighting conditions in the simulation. It uses realistic astronomical calculations to position celestial bodies.

### Time of Day States

The system defines four distinct states:
- **Day**: Full daylight conditions
- **Night**: Darkness with moon illumination
- **Sunrise**: Transition from night to day
- **Sunset**: Transition from day to night

### Time Cycle Control

Time can be controlled in several ways:
- **Freeze**: Time remains fixed (default)
- **Normal**: Time passes at normal speed
- **Double**: Time passes at 2x speed
- **Quadruple**: Time passes at 4x speed

```mermaid
stateDiagram-v2
    [*] --> Day
    Night --> Sunrise: Morning
    Sunrise --> Day: Late Morning
    Day --> Sunset: Evening
    Sunset --> Night: Late Evening
    
    state "Time Cycle Control" as TCC {
        Freeze --> Normal: Start Time
        Normal --> Double: Increase Speed
        Double --> Quadruple: Increase Speed
        Quadruple --> Freeze: Pause
        Normal --> Freeze: Pause
        Double --> Freeze: Pause
    }
```

The timing of these transitions is calculated based on the geographic location set in the simulation and the date, using solar position algorithms.

Sources: [Assets/Scripts/Managers/EnvironmentEffectsManager.cs:52-401](), [Assets/Scripts/Map/SunMoonPosition.cs:165-238]()

### Sun and Moon Positioning

The `SunMoonPosition` class provides astronomical calculations to accurately position the sun and moon based on:
- Current time and date
- Geographic coordinates (latitude, longitude)
- Time zone

This creates realistic day/night cycles with proper lighting angles, shadows, and moon phases.

```mermaid
graph TD
    subgraph "Sun/Moon Positioning"
        JD["Calculate Julian Day"]
        SunP["Calculate Sun Position"]
        MoonP["Calculate Moon Position"]
        SunRS["Calculate Sun Rise/Set"]
        PosUpdate["Update Celestial Positions"]
    end

    subgraph "Position Effects"
        LightIntensity["Update Light Intensity"]
        ShadowDirection["Update Shadow Direction"]
        SkyColor["Update Sky Color"]
        TODState["Update Time of Day State"]
    end

    JD --> SunP
    JD --> MoonP
    JD --> SunRS
    SunP --> PosUpdate
    MoonP --> PosUpdate
    SunRS --> TODState
    PosUpdate --> LightIntensity
    PosUpdate --> ShadowDirection
    PosUpdate --> SkyColor
```

Sources: [Assets/Scripts/Map/SunMoonPosition.cs:94-163](), [Assets/Scripts/Map/SunMoonPosition.cs:304-393](), [Assets/Scripts/Managers/EnvironmentEffectsManager.cs:330-338]()

## Weather Effects System

The Environment Effects System simulates various weather conditions that affect both visual appearance and surface properties.

### Available Weather Effects

| Effect | Parameter Range | Description |
|--------|----------------|-------------|
| Rain | 0.0 - 1.0 | Controls rainfall intensity, affecting visibility and road wetness |
| Fog | 0.0 - 1.0 | Controls fog density, reducing visibility |
| Cloud | 0.0 - 1.0 | Controls cloud coverage in the sky |
| Wet | 0.0 - 1.0 | Controls road wetness, even without active rain |
| Damage | 0.0 - 1.0 | Controls road damage/deterioration appearance |

These effects can be controlled independently, allowing for various combinations of weather conditions.

```mermaid
graph TD
    subgraph "Weather Effects Control Flow"
        Rain["Rain Effect"] --> RainPfx["Rain Particle Systems"]
        Rain --> VFXRain["VFX Rain System"]
        Rain --> WetSurfaces["Surface Wetness"]
        Rain --> Clouds["Cloud Density"]
        
        Fog["Fog Effect"] --> VolumetricFog["Volumetric Fog Settings"]
        Fog --> MaxFog["Maximum Fog Distance"]
        
        Cloud["Cloud Effect"] --> CloudRenderer["Cloud Renderer"]
        Cloud --> CloudDensity["Cloud Density Parameter"]
        Cloud --> CloudSize["Cloud Size Parameter"]
        
        Wet["Wetness Effect"] --> DampnessProp["Surface Dampness Property"]
        Wet --> WaterLevelProp["Surface Water Level Property"]
        
        Damage["Damage Effect"] --> DamageProp["Surface Damage Property"]
    end
```

Sources: [Assets/Scripts/Managers/EnvironmentEffectsManager.cs:84-588](), [Assets/Scripts/Components/RainVolume.cs:13-33]()

### Rain Implementation

Rain is implemented through multiple systems:
1. Particle systems for rain drops
2. VFX Rain system for advanced visual effects
3. Surface material adjustments to simulate wetness
4. Additional effects like tire spray

When rain is activated, the system automatically increases cloud coverage and adds some fog to enhance realism.

### Surface Effects

The environment system maintains collections of materials that should respond to weather conditions:
- `WetMaterials`: Road and sidewalk materials that show wetness
- `DamageMaterials`: Materials that can show wear and damage

These materials have shader parameters that are adjusted based on environment conditions:
- `_RainIntensity`: Controls rain effects on surfaces
- `_Dampness`: Controls surface dampness appearance
- `_WaterLevel`: Controls puddle formation
- `_Damage`: Controls damage/wear appearance

Sources: [Assets/Scripts/Managers/EnvironmentEffectsManager.cs:427-588]()

## Sky and Cloud System

The Environment Effects System manages the sky appearance, cloud density, and atmospheric effects.

### Sky Rendering

The sky uses Unity's Physically Based Sky (PBS) system with parameters controlled by the environment manager:
- Aerosol density adjustment for rain and clouds
- Sun and moon flare/tint adjustments based on cloud coverage
- Shadow density controls for overcast conditions

### Cloud System

Clouds are implemented using a specialized shader and renderer:
- Cloud density is controlled by the `_Density` parameter
- Cloud size is controlled by the `_Size` parameter
- Rain affects cloud appearance via the `_RainAmount` parameter

```mermaid
graph TD
    subgraph "Sky and Cloud Control"
        PBS["Physically Based Sky"]
        SunEffect["Sun Visual Effects"]
        MoonEffect["Moon Visual Effects"]
        CloudSystem["Cloud System"]
    end
    
    subgraph "Parameters"
        AerosolDensity["Aerosol Density"]
        FlareTint["Flare Tint"]
        SurfaceTint["Surface Tint"]
        ShadowDimmer["Shadow Dimmer"]
        CloudDensity["Cloud Density"]
        CloudSize["Cloud Size"]
        RainAmount["Rain Amount"]
    end
    
    Rain["Rain Value"] --> AerosolDensity
    Cloud["Cloud Value"] --> AerosolDensity
    Cloud --> FlareTint
    Cloud --> SurfaceTint
    Rain --> ShadowDimmer
    Cloud --> ShadowDimmer
    
    AerosolDensity --> PBS
    FlareTint --> SunEffect
    SurfaceTint --> SunEffect
    FlareTint --> MoonEffect
    SurfaceTint --> MoonEffect
    ShadowDimmer --> SunEffect
    
    Cloud --> CloudDensity
    Cloud --> CloudSize
    Rain --> RainAmount
    
    CloudDensity --> CloudSystem
    CloudSize --> CloudSystem
    RainAmount --> CloudSystem
```

Sources: [Assets/Materials/EnvironmentMaterials/CloudsSky.mat:16-355](), [Assets/Scripts/Managers/EnvironmentEffectsManager.cs:462-552]()

## Configuration and Network Synchronization

The Environment Effects System maintains its state in a `SimulationConfig` object and can synchronize this state across networked simulations.

### Configuration Parameters

All environment settings are stored in the `SimulationConfig` object:
- Time of day (as DateTime)
- Weather effect values (Rain, Fog, Cloud, Wet, Damage)

### Network Synchronization

When running in a networked simulation:
1. The master instance controls environment conditions
2. Changes are serialized to a `EnvironmentState` message
3. This state is broadcast to all client instances
4. Client instances update their environment to match

This ensures consistent environment conditions across all simulator instances.

Sources: [Assets/Scripts/Managers/EnvironmentEffectsManager.cs:117-170](), [Assets/Scripts/Managers/EnvironmentEffectsManager.cs:590-611]()

## Integration with Other Systems

The Environment Effects System interacts with several other simulator systems:

1. **Agent System**: Rain effects are attached to vehicles when they spawn
2. **UI System**: Environment UI is updated when conditions change
3. **Map System**: Gets location information for sun/moon calculations
4. **Network System**: Synchronizes environment state across network

The system provides a clean API for other systems to access and modify environmental conditions:
- `Reset()`: Reset to default or config values
- `SetDateTime()`: Set specific time and date
- `InitRainVFX()`: Register objects for rain visual effects
- Direct property access for Rain, Fog, Cloud, Wet, and Damage values

Sources: [Assets/Scripts/Managers/EnvironmentEffectsManager.cs:125-174](), [Assets/Scripts/Managers/EnvironmentEffectsManager.cs:427-435]()

## Prefabs and Assets

The Environment Effects System uses several prefabs to implement its features:

| Prefab | Purpose |
|--------|---------|
| Sun.prefab | Provides a directional light for the sun |
| Moon.prefab | Provides a directional light for the moon |
| CloudPrefab | Renders clouds in the sky |
| RainPfx | Particle system for rain |
| VFXRainPrefab | Advanced rain effects |
| TireSprayPrefab | Spray effects for vehicle tires on wet roads |

These prefabs are instantiated and managed by the `EnvironmentEffectsManager` at runtime.

Sources: [Assets/Prefabs/Environment/Sun.prefab:3-219](), [Assets/Prefabs/Environment/Moon.prefab:3-206](), [Assets/Scripts/Managers/EnvironmentEffectsManager.cs:57-63]()

---

# Page: UI and Camera System

# UI and Camera System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Assets/Prefabs/Managers/UIManager.prefab](Assets/Prefabs/Managers/UIManager.prefab)
- [Assets/Prefabs/SimulatorCamera.prefab](Assets/Prefabs/SimulatorCamera.prefab)
- [Assets/Scripts/Api/Commands/SimulatorCameraStateSet.cs](Assets/Scripts/Api/Commands/SimulatorCameraStateSet.cs)
- [Assets/Scripts/Api/Commands/SimulatorCameraStateSet.cs.meta](Assets/Scripts/Api/Commands/SimulatorCameraStateSet.cs.meta)
- [Assets/Scripts/Controllers/Generated/SimulatorControls.cs](Assets/Scripts/Controllers/Generated/SimulatorControls.cs)
- [Assets/Scripts/Controllers/SimulatorCameraController.cs](Assets/Scripts/Controllers/SimulatorCameraController.cs)
- [Assets/Scripts/Controllers/SimulatorControls.inputactions](Assets/Scripts/Controllers/SimulatorControls.inputactions)
- [Assets/Scripts/Controllers/SimulatorControls.inputactions.meta](Assets/Scripts/Controllers/SimulatorControls.inputactions.meta)
- [Assets/Scripts/Dynamics/Examples/VehicleLaneFollowSMI.cs](Assets/Scripts/Dynamics/Examples/VehicleLaneFollowSMI.cs)
- [Assets/Scripts/Dynamics/Examples/VehicleLaneFollowSMI.cs.meta](Assets/Scripts/Dynamics/Examples/VehicleLaneFollowSMI.cs.meta)
- [Assets/Scripts/Managers/CameraManager.cs](Assets/Scripts/Managers/CameraManager.cs)
- [Assets/Scripts/Managers/UIManager.cs](Assets/Scripts/Managers/UIManager.cs)

</details>



This document describes the user interface and camera control systems in the SVL Simulator. These systems enable users to interact with the simulation environment and control the viewpoint from which they observe the simulation. This page covers the UI components, camera movement controls, camera states, and how they integrate with other simulator systems.

## System Overview

The UI and Camera System consists of two primary components: the User Interface Manager that provides interactive controls and displays simulation information, and the Camera System that handles different viewpoints and camera movement.

```mermaid
graph TD
    subgraph "UI and Camera System"
        UIManager["UIManager"]
        CameraManager["CameraManager"]
        SimulatorCameraController["SimulatorCameraController"]
        SimulatorControls["SimulatorControls\nInput System"]
    end

    subgraph "Simulator Core"
        SimulatorManager["SimulatorManager"]
        AgentManager["AgentManager"]
        EnvironmentManager["EnvironmentEffectsManager"]
    end

    subgraph "Visualization"
        Visualizers["Sensor Visualizers"]
        BridgeInfo["Bridge Information"]
    end

    UIManager -- "Updates UI based on" --> CameraManager
    UIManager -- "Controls" --> Visualizers
    UIManager -- "Displays" --> BridgeInfo
    UIManager -- "Adjusts settings in" --> EnvironmentManager
    
    CameraManager -- "Creates and Manages" --> SimulatorCameraController
    CameraManager -- "Reports to" --> UIManager
    CameraManager -- "Follows" --> AgentManager
    
    SimulatorControls -- "Controls" --> SimulatorCameraController
    
    SimulatorManager -- "Manages" --> UIManager
    SimulatorManager -- "Manages" --> CameraManager
    SimulatorManager -- "Manages" --> AgentManager
    SimulatorManager -- "Manages" --> EnvironmentManager
```

Sources:
- [Assets/Scripts/Managers/UIManager.cs:21-944]()
- [Assets/Scripts/Managers/CameraManager.cs:10-102]()
- [Assets/Scripts/Controllers/SimulatorCameraController.cs:13-475]()

## Camera System

The camera system provides different ways to view the simulation through multiple camera states and movement controls.

### Camera States

The SVL Simulator implements four distinct camera states:

```mermaid
stateDiagram-v2
    [*] --> Free
    Free --> Follow: "Select Agent"
    Free --> Cinematic: "Toggle State"
    Follow --> Free: "Toggle State"
    Follow --> Cinematic: "Toggle State"
    Follow --> Driver: "Toggle State"
    Cinematic --> Free: "Toggle State"
    Cinematic --> Follow: "Toggle State"
    Driver --> Free: "Toggle State"
    Driver --> Follow: "Toggle State"
    
    state Free {
        description: "Free-flying camera"
    }
    state Follow {
        description: "Camera follows agent"
    }
    state Cinematic {
        description: "Automated cinematic view"
    }
    state Driver {
        description: "First-person view"
    }
```

1. **Free Camera (CameraStateType.Free)** - A free-flying camera that can move anywhere in the environment
2. **Follow Camera (CameraStateType.Follow)** - Camera that follows a selected agent from a third-person perspective
3. **Cinematic Camera (CameraStateType.Cinematic)** - Automated camera that creates cinematic views of the agent and environment
4. **Driver View (CameraStateType.Driver)** - First-person view from the driver's perspective inside a vehicle

Sources:
- [Assets/Scripts/Controllers/SimulatorCameraController.cs:13-19]()
- [Assets/Scripts/Controllers/SimulatorCameraController.cs:320-408]()
- [Assets/Scripts/Managers/CameraManager.cs:53-69]()

### Cinematic Camera States

The Cinematic Camera has its own substates for different automated camera movements:

```mermaid
stateDiagram-v2
    [*] --> Static
    Static --> Follow: "Random Change"
    Static --> Rotate: "Random Change"
    Static --> Stuck: "Random Change"
    Follow --> Static: "Random Change"
    Follow --> Rotate: "Random Change"
    Follow --> Stuck: "Random Change"
    Rotate --> Static: "Random Change"
    Rotate --> Follow: "Random Change"
    Rotate --> Stuck: "Random Change"
    Stuck --> Static: "Random Change"
    Stuck --> Follow: "Random Change"
    Stuck --> Rotate: "Random Change"
    
    state Static {
        description: "Fixed position camera"
    }
    state Follow {
        description: "Follows map lane"
    }
    state Rotate {
        description: "Rotates around agent"
    }
    state Stuck {
        description: "Attached to predefined point"
    }
```

1. **Static (CinematicStateType.Static)** - Fixed position camera that looks at the agent
2. **Follow (CinematicStateType.Follow)** - Camera that follows map lanes around the agent
3. **Rotate (CinematicStateType.Rotate)** - Camera that rotates around the agent
4. **Stuck (CinematicStateType.Stuck)** - Camera attached to a predefined transform on the agent

Sources:
- [Assets/Scripts/Controllers/SimulatorCameraController.cs:21-27]()
- [Assets/Scripts/Controllers/SimulatorCameraController.cs:232-255]()
- [Assets/Scripts/Controllers/SimulatorCameraController.cs:431-473]()

### Camera Management

The `CameraManager` class creates and manages the simulator camera instance. It handles camera state changes and integrates with the `AgentManager` to follow the currently selected agent.

Key responsibilities include:
- Creating the simulator camera instance
- Handling camera state changes
- Responding to agent changes by updating the camera target

Sources:
- [Assets/Scripts/Managers/CameraManager.cs:10-102]()
- [Assets/Scripts/Managers/CameraManager.cs:16-20]()
- [Assets/Scripts/Managers/CameraManager.cs:32-35]()

### Camera Controller

The `SimulatorCameraController` class implements the actual camera behaviors for different states. It handles camera movement, rotation, and interactions with the environment.

Key features include:
- Camera input handling via the SimulatorControls system
- Different camera movement behaviors for each camera state
- Automated camera movements for cinematic views
- Integration with map data for cinematic camera paths

Sources:
- [Assets/Scripts/Controllers/SimulatorCameraController.cs:29-475]()
- [Assets/Scripts/Controllers/SimulatorCameraController.cs:80-113]()

## User Interface System

The UI system provides the visual interface elements for interacting with and monitoring the simulation.

### UI Manager

The `UIManager` class is the main controller for all UI elements in the simulator. It manages panels, buttons, and information displays.

```mermaid
graph TD
    subgraph "UIManager Components"
        UIManager["UIManager"]
        MenuHolder["MenuHolder"]
        Panels["Panels"]
        Buttons["Buttons"]
        InfoDisplays["Information Displays"]
        AgentSelector["Agent Dropdown"]
        VisualizerSystem["Visualizer System"]
    end
    
    subgraph "Panels"
        InfoPanel["InfoPanel"]
        ControlsPanel["ControlsPanel"]
        EnvironmentPanel["EnvironmentPanel"]
        VisualizerPanel["VisualizerPanel"]
        BridgePanel["BridgePanel"]
    end
    
    subgraph "Buttons"
        MenuButton["MenuButton"]
        PauseButton["PauseButton"]
        CameraButton["CameraButton"]
        EnvironmentButton["EnvironmentButton"]
        VisualizerButton["VisualizerButton"]
        BridgeButton["BridgeButton"]
        StopSimButton["StopSimButton"]
    end
    
    UIManager --> MenuHolder
    UIManager --> Panels
    UIManager --> Buttons
    UIManager --> InfoDisplays
    UIManager --> AgentSelector
    UIManager --> VisualizerSystem
    
    Panels --> InfoPanel
    Panels --> ControlsPanel
    Panels --> EnvironmentPanel
    Panels --> VisualizerPanel
    Panels --> BridgePanel
    
    Buttons --> MenuButton
    Buttons --> PauseButton
    Buttons --> CameraButton
    Buttons --> EnvironmentButton
    Buttons --> VisualizerButton
    Buttons --> BridgeButton
    Buttons --> StopSimButton
```

Sources:
- [Assets/Scripts/Managers/UIManager.cs:21-944]()
- [Assets/Scripts/Managers/UIManager.cs:44-67]()
- [Assets/Prefabs/Managers/UIManager.prefab]()

### UI Panel Types

The UI system includes several panel types that serve different purposes:

1. **Info Panel** - Displays simulator information and logs
2. **Controls Panel** - Shows keyboard and mouse controls
3. **Environment Panel** - Allows adjustment of environment settings like weather and time of day
4. **Visualizer Panel** - Enables visualization of sensor data
5. **Bridge Panel** - Shows information about bridge connections and data transfer

The active panel is controlled by the `currentPanelType` enum:

```
private enum PanelType
{
    None,
    Info,
    Controls,
    Environment,
    Visualizer,
    Bridge
};
```

Sources:
- [Assets/Scripts/Managers/UIManager.cs:23-31]()
- [Assets/Scripts/Managers/UIManager.cs:607-612]()

### Environment Controls

The Environment Panel provides controls for adjusting simulation environment parameters:

| Control | Description | Method |
|---------|-------------|--------|
| Time of Day Slider | Adjusts the time of day | `TimeOfDayOnValueChanged` |
| Rain Slider | Adjusts rain intensity | `RainOnValueChanged` |
| Fog Slider | Adjusts fog density | `FogOnValueChanged` |
| Wet Slider | Adjusts road wetness | `WetOnValueChanged` |
| Cloud Slider | Adjusts cloud coverage | `CloudOnValueChanged` |
| Damage Slider | Adjusts vehicle damage | `DamageOnValueChanged` |
| NPC Toggle | Enables/disables NPCs | `NPCOnValueChanged` |
| Pedestrian Toggle | Enables/disables pedestrians | `PedestrianOnValueChanged` |

Sources:
- [Assets/Scripts/Managers/UIManager.cs:757-822]()
- [Assets/Scripts/Managers/UIManager.cs:84-99]()

### Sensor Visualization

The UI system includes a visualizer framework for sensor data. Sensor visualizers can be toggled on/off and repositioned in the UI.

Key features include:
- Adding visualizers for sensors
- Toggling visualizers on/off
- Resetting visualizer positions
- Disabling all visualizers at once

Sources:
- [Assets/Scripts/Managers/UIManager.cs:824-888]()
- [Assets/Scripts/Managers/UIManager.cs:104-112]()

### Camera Button State

The UI provides visual feedback about the current camera state:

```mermaid
flowchart TD
    CheckCameraState{"Current Camera\nState?"}
    CheckCameraState -->|"Free"| ShowUnlocked["Show Unlocked Text\nHide Others"]
    CheckCameraState -->|"Follow"| ShowLocked["Show Locked Text\nHide Others"]
    CheckCameraState -->|"Cinematic"| ShowCinematic["Show Cinematic Text\nHide Others"]
    CheckCameraState -->|"Driver"| ShowDriver["Show Driver Text\nHide Others"]
```

The `SetCameraButtonState` method updates the camera button UI based on the current camera state, showing the appropriate text (Locked, Unlocked, Cinematic, or Driver).

Sources:
- [Assets/Scripts/Managers/UIManager.cs:308-339]()
- [Assets/Scripts/Managers/UIManager.cs:124-129]()

## Input Controls

The simulator uses Unity's Input System to handle camera and UI controls. The input actions are defined in `SimulatorControls.inputactions`.

### Camera Controls

```mermaid
graph LR
    subgraph "Camera Input Actions"
        Direction["Direction (WASD)"]
        Elevation["Elevation (Q/E)"]
        MouseDelta["Mouse Movement"]
        MouseButtons["Mouse Buttons"]
        Zoom["Zoom (Shift+W/S)"]
        ToggleState["Toggle State (`)"]
        CinematicControls["Cinematic Controls (C/V)"]
    end
    
    subgraph "Camera Controller"
        UpdateFreeCamera["UpdateFreeCamera()"]
        UpdateFollowCamera["UpdateFollowCamera()"]
        UpdateCinematicCamera["UpdateCinematicCamera()"]
    end
    
    Direction --> UpdateFreeCamera
    Elevation --> UpdateFreeCamera
    MouseDelta --> UpdateFreeCamera
    MouseDelta --> UpdateFollowCamera
    MouseButtons --> UpdateFreeCamera
    MouseButtons --> UpdateFollowCamera
    Zoom --> UpdateFollowCamera
    ToggleState --> CameraManager
    CinematicControls --> UpdateCinematicCamera
    
    CameraManager["CameraManager.ToggleCameraState()"]
```

Sources:
- [Assets/Scripts/Controllers/SimulatorControls.inputactions:1-346]()
- [Assets/Scripts/Controllers/SimulatorCameraController.cs:80-113]()
- [Assets/Scripts/Controllers/SimulatorCameraController.cs:163-226]()

### UI Controls

The UI system responds to button clicks and keyboard shortcuts for various simulator functions:

| Control | Description | Method |
|---------|-------------|--------|
| Menu Button | Shows/hides menu | `MenuButtonOnClick` |
| Pause Button | Pauses/resumes simulation | `PauseButtonOnClick` |
| Info Button | Shows info panel | `InfoButtonOnClick` |
| Controls Button | Shows controls panel | `ControlsButtonOnClick` |
| Environment Button | Shows environment panel | `EnvironmentButtonOnClick` |
| Visualizer Button | Shows visualizer panel | `VisualizerButtonOnClick` |
| Bridge Button | Shows bridge panel | `BridgeButtonOnClick` |
| Camera Button | Toggles camera state | `CameraButtonOnClick` |
| Stop Sim Button | Stops simulation | `StopSimButtonOnClick` |

Sources:
- [Assets/Scripts/Managers/UIManager.cs:218-242]()
- [Assets/Scripts/Managers/UIManager.cs:614-755]()

## API Integration

The UI and Camera System provides API endpoints for external control through the WebSocket interface.

### Camera API Commands

The `SimulatorCameraStateSet` command allows external applications to set the camera state via the API:

```csharp
// Example API command usage
{
  "name": "simulator/camera/state/set",
  "args": {
    "state": 1  // 0=Free, 1=Follow, 2=Cinematic, 3=Driver
  }
}
```

Sources:
- [Assets/Scripts/Api/Commands/SimulatorCameraStateSet.cs:14-34]()
- [Assets/Scripts/Managers/CameraManager.cs:53-69]()

## Integration with Other Systems

The UI and Camera System integrates with several other simulator systems:

1. **Agent Manager Integration**
   - Camera automatically follows the current active agent
   - Agent dropdown allows switching between agents
   - Agent sensors are visualized in the UI

2. **Environment Effects Integration**
   - Environment panel controls adjust settings in the Environment Effects Manager
   - UI reflects current environment settings

3. **Sensor System Integration**
   - Sensor visualizers display sensor data in the UI
   - Visualizers are automatically created for sensors on the active agent

4. **Bridge System Integration**
   - Bridge panel displays bridge connection status and data
   - Bridge information is updated in real-time

Sources:
- [Assets/Scripts/Managers/UIManager.cs:547-601]()
- [Assets/Scripts/Managers/UIManager.cs:430-545]()
- [Assets/Scripts/Managers/UIManager.cs:727-739]()
- [Assets/Scripts/Managers/CameraManager.cs:32-35]()

## Summary

The UI and Camera System provides a comprehensive interface for interacting with the SVL Simulator, enabling users to control the simulation view, adjust environment settings, visualize sensor data, and monitor bridge connections. The camera system offers multiple viewing modes for different purposes, from free exploration to cinematic visualization to driver perspectives.

---

# Page: Map System

# Map System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Assets/Scripts/Editor/ApolloMapImporter.cs](Assets/Scripts/Editor/ApolloMapImporter.cs)
- [Assets/Scripts/Editor/ApolloMapTool.cs](Assets/Scripts/Editor/ApolloMapTool.cs)
- [Assets/Scripts/Editor/Lanelet2MapExporter.cs](Assets/Scripts/Editor/Lanelet2MapExporter.cs)
- [Assets/Scripts/Editor/Lanelet2MapImporter.cs](Assets/Scripts/Editor/Lanelet2MapImporter.cs)
- [Assets/Scripts/Editor/Map/MapAnnotations.cs](Assets/Scripts/Editor/Map/MapAnnotations.cs)
- [Assets/Scripts/Editor/Map/MapExport.cs](Assets/Scripts/Editor/Map/MapExport.cs)
- [Assets/Scripts/Editor/Map/MapImport.cs](Assets/Scripts/Editor/Map/MapImport.cs)
- [Assets/Scripts/Editor/OpenDriveMapExporter.cs](Assets/Scripts/Editor/OpenDriveMapExporter.cs)
- [Assets/Scripts/Editor/OpenDriveMapImporter.cs](Assets/Scripts/Editor/OpenDriveMapImporter.cs)
- [Assets/Scripts/Map/MapClearArea.cs](Assets/Scripts/Map/MapClearArea.cs)
- [Assets/Scripts/Map/MapCrossWalk.cs](Assets/Scripts/Map/MapCrossWalk.cs)
- [Assets/Scripts/Map/MapData.cs](Assets/Scripts/Map/MapData.cs)
- [Assets/Scripts/Map/MapDataPoints.cs](Assets/Scripts/Map/MapDataPoints.cs)
- [Assets/Scripts/Map/MapJunction.cs](Assets/Scripts/Map/MapJunction.cs)
- [Assets/Scripts/Map/MapLane.cs](Assets/Scripts/Map/MapLane.cs)
- [Assets/Scripts/Map/MapLaneSection.cs](Assets/Scripts/Map/MapLaneSection.cs)
- [Assets/Scripts/Map/MapLine.cs](Assets/Scripts/Map/MapLine.cs)
- [Assets/Scripts/Map/MapManagerData.cs](Assets/Scripts/Map/MapManagerData.cs)
- [Assets/Scripts/Map/MapOrigin.Conversion.cs](Assets/Scripts/Map/MapOrigin.Conversion.cs)
- [Assets/Scripts/Map/MapParkingSpace.cs](Assets/Scripts/Map/MapParkingSpace.cs)
- [Assets/Scripts/Map/MapPole.cs](Assets/Scripts/Map/MapPole.cs)
- [Assets/Scripts/Map/MapSign.cs](Assets/Scripts/Map/MapSign.cs)
- [Assets/Scripts/Map/MapSignal.cs](Assets/Scripts/Map/MapSignal.cs)
- [Assets/Scripts/Map/MapSpeedBump.cs](Assets/Scripts/Map/MapSpeedBump.cs)
- [Assets/Scripts/Map/MapTargetWaypoint.cs](Assets/Scripts/Map/MapTargetWaypoint.cs)
- [Assets/Scripts/Map/MapWaypoint.cs](Assets/Scripts/Map/MapWaypoint.cs)
- [Assets/Tests/Map.meta](Assets/Tests/Map.meta)
- [Assets/Tests/Map/TestMapImportExport.cs](Assets/Tests/Map/TestMapImportExport.cs)

</details>



The Map System in SVL Simulator provides a comprehensive framework for representing, creating, editing, importing, and exporting high-definition (HD) maps that define the simulation environment. This system manages all aspects of the virtual environment structure including roads, intersections, traffic signals, signs, lane markings, and other map elements critical for autonomous vehicle simulation.

For information about working with specific import/export formats, see [Map Import and Export Tools](#3.2).

## Map System Architecture

The Map System consists of several key components working together to create a comprehensive representation of the simulation environment:

```mermaid
graph TD
    subgraph "Map System Core"
        MapHolder["MapHolder"]
        MapOrigin["MapOrigin"]
        MapManagerData["MapManagerData"]
    end

    subgraph "Map Elements"
        Lanes["Traffic Lanes"]
        Lines["Line Boundaries"]
        Intersections["Intersections"]
        Signals["Traffic Signals"]
        Signs["Traffic Signs"]
        Pedestrian["Pedestrian Lanes"]
        Others["Other Elements"]
    end

    subgraph "Tools"
        ImportTools["Import Tools"]
        ExportTools["Export Tools"]
        AnnotationTools["Annotation Tools"]
    end

    MapHolder --> Lanes
    MapHolder --> Lines
    MapHolder --> Intersections
    MapHolder --> Signals
    MapHolder --> Signs
    MapHolder --> Pedestrian
    MapHolder --> Others
    
    MapOrigin --> MapHolder
    MapManagerData --> MapHolder
    
    ImportTools --> MapHolder
    AnnotationTools --> MapHolder
    MapHolder --> ExportTools
    
    Lanes --> Lines
    Intersections --> Signals
    Intersections --> Signs
```

Sources: 
- [Assets/Scripts/Map/MapManagerData.cs:16-103]()
- [Assets/Scripts/Editor/Map/MapAnnotations.cs:21-100]()
- [Assets/Scripts/Editor/Map/MapImport.cs:14-101]()

### Key Components

1. **MapHolder**: Acts as the container for all map elements in a scene, organizing them within designated transforms for traffic lanes and intersections.

2. **MapOrigin**: Manages the coordinate system, providing conversion between real-world geographic coordinates (latitude/longitude) and Unity world coordinates.

3. **MapManagerData**: Provides access to the various map elements and handles the relationships between them.

4. **Map Elements**: The building blocks that compose the map (lanes, lines, signals, etc.).

5. **Import/Export Tools**: Utilities for converting between external map formats and the internal map representation.

6. **Annotation Tools**: Editor interfaces for creating and modifying map elements in the Unity Editor.

Sources:
- [Assets/Scripts/Map/MapOrigin.Conversion.cs:24-352]()
- [Assets/Scripts/Editor/Map/MapImport.cs:14-120]()
- [Assets/Scripts/Editor/Map/MapExport.cs:14-50]()

## Map Data Structure

### Map Elements Hierarchy

The Map System uses a class hierarchy to represent different types of map elements:

```mermaid
classDiagram
    MapData <|-- MapDataPoints
    MapData <|-- MapIntersection
    MapData <|-- MapSignal
    MapData <|-- MapSign
    MapData <|-- MapPole
    MapDataPoints <|-- MapLane
    MapDataPoints <|-- MapLine
    MapDataPoints <|-- MapCrossWalk
    MapDataPoints <|-- MapClearArea
    MapDataPoints <|-- MapJunction
    MapDataPoints <|-- MapSpeedBump
    MapDataPoints <|-- MapParkingSpace
    MapLane <|-- MapTrafficLane
    MapLane <|-- MapPedestrianLane
    
    class MapData {
      +Draw()
      +LockSelected()
    }
    
    class MapDataPoints {
      +List~Vector3~ mapLocalPositions
      +List~Vector3~ mapWorldPositions
      +RefreshWorldPositions()
    }
    
    class MapLane {
      +string id
      +bool Spawnable
    }
    
    class MapTrafficLane {
      +MapLine leftLineBoundry
      +MapLine rightLineBoundry
      +MapLine stopLine
      +LaneTurnType laneTurnType
      +float speedLimit
    }
    
    class MapIntersection {
      +List~MapSignal~ facingGroup
      +List~MapSignal~ oppFacingGroup
      +SetIntersectionData()
    }
    
    class MapSignal {
      +string id
      +MapLine stopLine
      +List~SignalData~ signalData
      +SignalType signalType
    }
    
    class MapLine {
      +LineType lineType
      +bool isStopSign
      +MapSign stopSign
    }
```

Sources:
- [Assets/Scripts/Map/MapData.cs:13-200]()
- [Assets/Scripts/Map/MapDataPoints.cs:13-36]()
- [Assets/Scripts/Map/MapLane.cs:13-76]()
- [Assets/Scripts/Map/MapLine.cs:13-74]()
- [Assets/Scripts/Map/MapSignal.cs:19-344]()
- [Assets/Scripts/Map/MapSign.cs:13-116]()

### Key Map Element Types

#### MapData

The base class for all map elements, providing common functionality such as drawing gizmos in the editor.

#### MapDataPoints

Extends `MapData` to include position information, providing both local and world coordinates for map elements.

#### MapLane

Base class for lanes in the map (both traffic and pedestrian).

#### MapTrafficLane

Represents vehicle lanes with properties for lane boundaries, stoplines, turn type, and speed limit.

#### MapLine

Represents line markings in the map, including lane boundaries and stop lines.

#### MapSignal

Represents traffic signals with properties for signal type, state, and associated stop lines.

#### MapSign

Represents road signs like stop and yield signs.

#### MapIntersection

Contains traffic signals, signs, and other elements that make up a road intersection.

Sources:
- [Assets/Scripts/Map/MapSignal.cs:19-344]()
- [Assets/Scripts/Map/MapLine.cs:13-74]()
- [Assets/Scripts/Map/MapSign.cs:13-116]()

### Coordinate System

The Map System uses a geographic coordinate system for map elements, converting between real-world GPS coordinates and Unity world coordinates:

```mermaid
flowchart LR
    subgraph "Coordinate Conversions"
        GPS["GPS Coordinates
        (Latitude, Longitude)"]
        UTM["UTM Coordinates
        (Northing, Easting)"]
        Unity["Unity World Coordinates
        (Vector3)"]
    end
    
    GPS <-->|"MapOrigin.LatLongToNorthingEasting()
    MapOrigin.NorthingEastingToLatLong()"| UTM
    UTM <-->|"MapOrigin.NorthingEastingToPosition()
    MapOrigin.PositionToNorthingEasting()"| Unity
```

Sources:
- [Assets/Scripts/Map/MapOrigin.Conversion.cs:24-352]()

## Map Element Relationships

The key relationships in the Map System connect the different elements to form a cohesive representation of the environment:

```mermaid
graph TD
    subgraph "Lane Network"
        TL1["MapTrafficLane"]
        TL2["MapTrafficLane"]
        TL3["MapTrafficLane"]
        LL1["Left Line (MapLine)"]
        RL1["Right Line (MapLine)"]
        SL1["Stop Line (MapLine)"]
    end
    
    subgraph "Intersection"
        MI["MapIntersection"]
        TS1["Traffic Signal (MapSignal)"]
        TS2["Traffic Signal (MapSignal)"]
        SS["Stop Sign (MapSign)"]
        SL2["Stop Line (MapLine)"]
    end
    
    TL1 -->|"nextConnectedLanes"| TL2
    TL2 -->|"previousConnectedLanes"| TL1
    TL1 -->|"leftLineBoundry"| LL1
    TL1 -->|"rightLineBoundry"| RL1
    TL1 -->|"stopLine"| SL1
    
    MI -->|"contains"| TS1
    MI -->|"contains"| TS2
    MI -->|"contains"| SS
    TS1 -->|"stopLine"| SL2
    SS -->|"stopLine"| SL2
    
    TL1 -.->|"intersectionLane"| MI
    TL3 -.->|"intersectionLane"| MI
```

Sources:
- [Assets/Scripts/Map/MapManagerData.cs:104-193]()
- [Assets/Scripts/Map/MapLaneSection.cs:13-140]()

### Traffic Lanes and Boundaries

Traffic lanes represent the paths vehicles can follow in the environment. Each lane has:
- Left and right boundary lines determining its borders
- Connections to predecessor and successor lanes
- Relationships with adjacent lanes (left and right)
- Optional stop lines where vehicles should stop

Traffic lanes also contain information about:
- Lane turn type (left turn, right turn, no turn, etc.)
- Speed limit
- Whether the lane is within an intersection
- Whether vehicles can spawn in this lane

Sources:
- [Assets/Scripts/Map/MapLaneSection.cs:13-195]()
- [Assets/Scripts/Map/MapManagerData.cs:104-134]()

### Intersections and Traffic Controls

Intersections group related elements such as:
- Traffic lanes passing through the intersection
- Traffic signals controlling the flow of traffic
- Stop signs and yield signs
- Stop lines indicating where vehicles should stop

Traffic signals and signs are connected to stop lines, which are then associated with the lanes they control.

Sources:
- [Assets/Scripts/Map/MapSignal.cs:19-150]()
- [Assets/Scripts/Map/MapSign.cs:13-110]()
- [Assets/Scripts/Map/MapManagerData.cs:193-257]()

## Map File Format Support

The Map System supports importing from and exporting to several industry-standard HD map formats:

| Format | Import | Export | File Extension | Description |
|--------|--------|--------|---------------|-------------|
| Apollo HD Map | ✓ | ✓ | .bin | Used by the Apollo autonomous driving platform |
| OpenDRIVE | ✓ | ✓ | .xodr | Industry standard for road network representation |
| Lanelet2 | ✓ | ✓ | .osm | Map format focused on traffic rules and regulations |
| Autoware Vector Map | ✗ | ✓ | n/a | Used by the Autoware autonomous driving stack |

The import/export flow is illustrated below:

```mermaid
flowchart TD
    subgraph "External Map Formats"
        OpenDRIVE["OpenDRIVE (.xodr)"]
        Apollo["Apollo HD Map (.bin)"]
        Lanelet2["Lanelet2 (.osm)"]
        Autoware["Autoware Vector Map"]
    end
    
    subgraph "Import Classes"
        OpenDriveImporter["OpenDriveMapImporter"]
        ApolloImporter["ApolloMapImporter"]
        Lanelet2Importer["Lanelet2MapImporter"]
    end
    
    subgraph "SVL Map Structure"
        MapHolder["MapHolder"]
        TrafficLanes["TrafficLanes"]
        Intersections["Intersections"]
        MapLineObjects["Map Line Objects"]
    end
    
    subgraph "Export Classes"
        OpenDriveExporter["OpenDriveMapExporter"]
        ApolloExporter["ApolloMapTool"]
        Lanelet2Exporter["Lanelet2MapExporter"]
        AutowareExporter["AutowareMapTool"]
    end
    
    OpenDRIVE --> OpenDriveImporter
    Apollo --> ApolloImporter
    Lanelet2 --> Lanelet2Importer
    
    OpenDriveImporter --> MapHolder
    ApolloImporter --> MapHolder
    Lanelet2Importer --> MapHolder
    
    MapHolder --> TrafficLanes
    MapHolder --> Intersections
    TrafficLanes --> MapLineObjects
    Intersections --> MapLineObjects
    
    MapHolder --> OpenDriveExporter
    MapHolder --> ApolloExporter
    MapHolder --> Lanelet2Exporter
    MapHolder --> AutowareExporter
    
    OpenDriveExporter --> OpenDRIVE
    ApolloExporter --> Apollo
    Lanelet2Exporter --> Lanelet2
    AutowareExporter --> Autoware
```

Sources:
- [Assets/Scripts/Editor/OpenDriveMapImporter.cs:27-101]()
- [Assets/Scripts/Editor/OpenDriveMapExporter.cs:80-120]()
- [Assets/Scripts/Editor/Lanelet2MapImporter.cs:21-66]()
- [Assets/Scripts/Editor/Lanelet2MapExporter.cs:40-80]()
- [Assets/Scripts/Editor/ApolloMapImporter.cs:24-100]()
- [Assets/Scripts/Editor/ApolloMapTool.cs:435-500]()
- [Assets/Tests/Map/TestMapImportExport.cs:20-93]()

### Import Process

When importing a map from an external format, the general flow is:

1. Parse the external format file into an intermediate representation
2. Create map elements (lanes, lines, signals, etc.) based on the parsed data
3. Establish relationships between map elements
4. Organize elements within the MapHolder structure

Each importer has specific logic to handle the unique characteristics of its source format.

Sources:
- [Assets/Scripts/Editor/Map/MapImport.cs:50-120]()
- [Assets/Scripts/Editor/OpenDriveMapImporter.cs:134-191]()
- [Assets/Scripts/Editor/ApolloMapImporter.cs:78-113]()
- [Assets/Scripts/Editor/Lanelet2MapImporter.cs:196-269]()

### Export Process

When exporting a map to an external format, the general flow is:

1. Collect all map elements from the scene
2. Convert the internal representation to the target format
3. Write the converted data to a file

Each exporter implements specific logic to generate the appropriate output format.

Sources:
- [Assets/Scripts/Editor/Map/MapExport.cs:40-70]()
- [Assets/Scripts/Editor/OpenDriveMapExporter.cs:106-186]()
- [Assets/Scripts/Editor/Lanelet2MapExporter.cs:55-80]()
- [Assets/Scripts/Editor/ApolloMapTool.cs:519-570]()

## Map Creation and Editing

Maps can be created and edited using the Map Annotation tools provided in the Unity Editor:

```mermaid
flowchart TD
    Start["Open Map Annotation Window
    (Simulator > Annotate HD Map)"]
    
    subgraph "Create Elements"
        CreateLane["Create Lane"]
        CreateStopLine["Create StopLine"]
        CreateBoundary["Create Boundary Line"]
        CreateSignal["Create Signal"]
        CreateSign["Create Sign"]
        CreateIntersection["Create Intersection"]
    end
    
    subgraph "Element Properties"
        LaneProps["Lane Properties:
        - Turn Type
        - Speed Limit
        - Boundary Types"]
        
        LineProps["Line Properties:
        - Line Type
        - Direction"]
        
        SignalProps["Signal Properties:
        - Signal Type
        - Orientation
        - Linked StopLine"]
    end
    
    Start --> CreateLane
    Start --> CreateStopLine
    Start --> CreateBoundary
    Start --> CreateSignal
    Start --> CreateSign
    Start --> CreateIntersection
    
    CreateLane --> LaneProps
    CreateStopLine --> LineProps
    CreateBoundary --> LineProps
    CreateSignal --> SignalProps
```

Sources:
- [Assets/Scripts/Editor/Map/MapAnnotations.cs:94-164]()
- [Assets/Scripts/Map/MapWaypoint.cs:13-61]()
- [Assets/Scripts/Map/MapTargetWaypoint.cs:13-61]()

### Creating Map Elements

The map annotation tool allows you to create various map elements:

1. **Lanes**: Define paths for vehicles to follow
2. **Boundary Lines**: Define lane boundaries with different types (solid, dashed, etc.)
3. **Stop Lines**: Define where vehicles should stop
4. **Signals**: Add traffic lights with different configurations
5. **Signs**: Add road signs such as stop and yield signs
6. **Intersections**: Group related lanes, signals, and signs

The creation process typically involves:
1. Selecting the type of element to create
2. Placing waypoints to define the element's geometry
3. Configuring properties specific to the element type
4. Finalizing the element

Sources:
- [Assets/Scripts/Editor/Map/MapAnnotations.cs:200-400]()

### Organizing Map Elements

Map elements are organized in a hierarchy under the MapHolder:

- **MapHolder**: The root object containing all map elements
  - **TrafficLanes**: Container for all traffic lanes
    - **SingleLaneRoads**: Container for individual roads
    - **LaneSections**: Groups of related lanes
  - **Intersections**: Container for all intersections
    - **MapIntersection_X**: Individual intersection objects
      - **Traffic Signals**
      - **Signs**
      - **Stop Lines**

Sources:
- [Assets/Scripts/Editor/OpenDriveMapImporter.cs:162-192]()
- [Assets/Scripts/Editor/ApolloMapImporter.cs:135-148]()

## Best Practices

When working with the Map System, consider these best practices:

1. **Map Origin**: Ensure the MapOrigin component is properly configured with the correct geographic coordinates for accurate conversion between GPS and Unity coordinates.

2. **Lane Connectivity**: Make sure lanes are properly connected to their predecessors and successors to ensure continuous navigation.

3. **Intersection Configuration**: Properly configure intersections with traffic signals, stop signs, and stop lines to enable realistic traffic behavior.

4. **Lane Boundary Types**: Use the appropriate line types for lane boundaries (solid, dashed, etc.) to properly indicate lane-changing rules.

5. **Lane Turn Types**: Set the correct turn types for lanes at intersections to enable proper navigation.

6. **Testing After Import/Export**: Always validate your map after importing or exporting to ensure all elements are properly represented.

Sources:
- [Assets/Scripts/Editor/OpenDriveMapImporter.cs:92-96]()
- [Assets/Scripts/Editor/Lanelet2MapImporter.cs:46-49]()
- [Assets/Scripts/Editor/ApolloMapImporter.cs:62-64]()

---

# Page: Map Data Structure

# Map Data Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Assets/Scripts/Map/MapClearArea.cs](Assets/Scripts/Map/MapClearArea.cs)
- [Assets/Scripts/Map/MapCrossWalk.cs](Assets/Scripts/Map/MapCrossWalk.cs)
- [Assets/Scripts/Map/MapData.cs](Assets/Scripts/Map/MapData.cs)
- [Assets/Scripts/Map/MapDataPoints.cs](Assets/Scripts/Map/MapDataPoints.cs)
- [Assets/Scripts/Map/MapJunction.cs](Assets/Scripts/Map/MapJunction.cs)
- [Assets/Scripts/Map/MapLane.cs](Assets/Scripts/Map/MapLane.cs)
- [Assets/Scripts/Map/MapLaneSection.cs](Assets/Scripts/Map/MapLaneSection.cs)
- [Assets/Scripts/Map/MapLine.cs](Assets/Scripts/Map/MapLine.cs)
- [Assets/Scripts/Map/MapManagerData.cs](Assets/Scripts/Map/MapManagerData.cs)
- [Assets/Scripts/Map/MapParkingSpace.cs](Assets/Scripts/Map/MapParkingSpace.cs)
- [Assets/Scripts/Map/MapPole.cs](Assets/Scripts/Map/MapPole.cs)
- [Assets/Scripts/Map/MapSign.cs](Assets/Scripts/Map/MapSign.cs)
- [Assets/Scripts/Map/MapSignal.cs](Assets/Scripts/Map/MapSignal.cs)
- [Assets/Scripts/Map/MapSpeedBump.cs](Assets/Scripts/Map/MapSpeedBump.cs)
- [Assets/Scripts/Map/MapTargetWaypoint.cs](Assets/Scripts/Map/MapTargetWaypoint.cs)
- [Assets/Scripts/Map/MapWaypoint.cs](Assets/Scripts/Map/MapWaypoint.cs)

</details>



This page documents the data structures used to represent map elements in the SVL Simulator. The map system is a fundamental component of the simulator, providing the spatial environment in which the simulation takes place. This document covers the class hierarchy, relationships, and key components that make up the map representation.

For information about map import and export functionality, see [Map Import and Export Tools](#3.2).

## Map Class Hierarchy

The map system is built on a hierarchical class structure that enables different types of map elements to share common functionality while maintaining their specific behaviors.

```mermaid
classDiagram
    MapData <|-- MapDataPoints
    MapData <|-- MapSignal
    MapData <|-- MapSign
    MapData <|-- MapLaneSection
    MapData <|-- MapPole
    MapData <|-- MapWaypoint
    MapData <|-- MapTargetWaypoint
    
    MapDataPoints <|-- MapLane
    MapDataPoints <|-- MapLine
    MapDataPoints <|-- MapCrossWalk
    MapDataPoints <|-- MapSpeedBump
    MapDataPoints <|-- MapClearArea
    MapDataPoints <|-- MapJunction
    MapDataPoints <|-- MapParkingSpace
    MapDataPoints <|-- MapPedestrianLane
    
    MapLane <|-- MapTrafficLane
    
    class MapData {
        +Color laneColor
        +Color whiteLineColor
        +Color yellowLineColor
        +Draw()
    }
    
    class MapDataPoints {
        +List~Vector3~ mapLocalPositions
        +List~Vector3~ mapWorldPositions
        +RefreshWorldPositions()
    }
    
    class IMapType {
        +string id
    }
    
    class ISpawnable {
        +bool Spawnable
    }
    
    MapLane ..|> IMapType
    MapLane ..|> ISpawnable
    MapLine ..|> IMapType
    MapSignal ..|> IMapType
    MapSign ..|> IMapType
    MapCrossWalk ..|> IMapType
    MapSpeedBump ..|> IMapType
    MapClearArea ..|> IMapType
    MapJunction ..|> IMapType
    MapParkingSpace ..|> IMapType
    MapParkingSpace ..|> ISpawnable
```

Sources: [Assets/Scripts/Map/MapData.cs:13-145](), [Assets/Scripts/Map/MapDataPoints.cs:13-36](), [Assets/Scripts/Map/MapLane.cs:13-76]()

## Base Classes and Interfaces

### MapData

`MapData` is the base class for all map elements. It provides:

- Common visualization properties like colors for different map elements
- Basic drawing functionality through the `Draw()` method
- Visualization utilities through `AnnotationGizmos` static class

```
public class MapData : MonoBehaviour
{
    // Color definitions for different map elements
    public Color laneColor, whiteLineColor, yellowLineColor, etc...
    
    // Drawing functionality
    public virtual void Draw() { }
    
    // Helper class for visualization
    public static class AnnotationGizmos { ... }
}
```

Sources: [Assets/Scripts/Map/MapData.cs:13-227]()

### MapDataPoints

`MapDataPoints` extends `MapData` to represent map elements defined by a sequence of points:

- Stores positions in both local and world coordinates
- Handles conversion between coordinate systems

```
public class MapDataPoints : MapData
{
    // Points data
    public List<Vector3> mapLocalPositions = new List<Vector3>();
    public List<Vector3> mapWorldPositions = new List<Vector3>();
    
    // Convert local to world coordinates
    public void RefreshWorldPositions() { ... }
}
```

Sources: [Assets/Scripts/Map/MapDataPoints.cs:13-36]()

### Interfaces

Two key interfaces are used across the map system:

1. **IMapType**: Provides a unique identifier for map elements
   ```
   public interface IMapType
   {
       string id { get; set; }
   }
   ```

2. **ISpawnable**: Indicates map elements that can serve as spawn points
   ```
   public interface ISpawnable
   {
       bool Spawnable { get; set; }
   }
   ```

Sources: [Assets/Scripts/Map/MapDataPoints.cs:28-35](), [Assets/Scripts/Map/MapLane.cs:72-75]()

## Key Map Elements

### Lanes and Lane Sections

Lanes are the primary elements that define the roadways in the map:

- **MapLane**: Base lane class implementing `IMapType` and `ISpawnable`
- **MapTrafficLane**: Extended lane type with traffic-specific properties
- **MapLaneSection**: Groups and manages relationships between related lanes

Lane relationships include:
- Forward connections (next lanes in driving direction)
- Reverse connections (previous lanes in driving direction)
- Left/right adjacent lanes in both directions

```mermaid
classDiagram
    direction LR
    
    MapLaneSection "1" --> "*" MapTrafficLane: contains
    
    MapTrafficLane --> "0..1" MapTrafficLane: leftLaneForward
    MapTrafficLane --> "0..1" MapTrafficLane: rightLaneForward
    MapTrafficLane --> "0..1" MapTrafficLane: leftLaneReverse
    MapTrafficLane --> "0..1" MapTrafficLane: rightLaneReverse
    MapTrafficLane --> "*" MapTrafficLane: nextConnectedLanes
    MapTrafficLane --> "*" MapTrafficLane: prevConnectedLanes
    
    MapTrafficLane --> "0..1" MapLine: leftLineBoundry
    MapTrafficLane --> "0..1" MapLine: rightLineBoundry
    MapTrafficLane --> "0..1" MapLine: stopLine
    
    class MapLaneSection {
        +List~MapTrafficLane~ lanes
        +List~MapTrafficLane~ lanesForward
        +List~MapTrafficLane~ lanesReverse
        +SetLaneData()
        +UpdateLaneRelationsByBoundaryLines()
    }
    
    class MapTrafficLane {
        +bool isTrafficLane
        +int laneNumber
        +int laneCount
        +MapTrafficLane leftLaneForward
        +MapTrafficLane rightLaneForward
        +MapTrafficLane leftLaneReverse
        +MapTrafficLane rightLaneReverse
    }
```

Sources: [Assets/Scripts/Map/MapLane.cs:13-76](), [Assets/Scripts/Map/MapLaneSection.cs:13-310]()

### Lines and Boundaries

Map lines represent various types of lane markings and boundaries:

- **MapLine**: Represents different types of lane markings (solid, dashed, etc.)
- Line types include: SOLID_WHITE, SOLID_YELLOW, DOTTED_WHITE, DOTTED_YELLOW, STOP, etc.
- Lines connect lanes and define their boundaries

```
public class MapLine : MapDataPoints, IMapLaneLineCommon<MapLine>
{
    public LineType lineType;
    public bool isVirtual = false;
    public bool isStopSign = false;
    public MapSign stopSign;
    public SignalLightStateType currentState = SignalLightStateType.Yellow;
    
    public List<MapLine> befores { get; set; } = new List<MapLine>();
    public List<MapLine> afters { get; set; } = new List<MapLine>();
}
```

Sources: [Assets/Scripts/Map/MapLine.cs:13-74](), [Assets/Scripts/Map/MapData.cs:62-74]()

### Traffic Signals and Signs

Signals and signs are critical elements for traffic control:

#### MapSignal

Represents traffic lights with properties:
- Signal type (vertical, horizontal arrangements)
- Signal state (red, yellow, green, black)
- Associated stop line
- Control behaviors for simulation

```
public class MapSignal : MapData, IControllable, IMapType
{
    public string id;
    public string UID;
    public Vector3 boundOffsets;
    public Vector3 boundScale;
    public List<SignalData> signalData = new List<SignalData>();
    public MapLine stopLine;
    public SignalLight CurrentSignalLight;
    public SignalType signalType = SignalType.MIX_3_VERTICAL;
    
    // State management
    public string CurrentState { get; set; }
    public string[] ValidStates { get; set; } = new string[] { "green", "yellow", "red", "black" };
    
    // Control methods
    public void Control(List<ControlAction> controlActions) { ... }
    public void SetSignalState(string state) { ... }
}
```

#### MapSign

Represents traffic signs such as stop signs and yield signs:
- Sign type
- Associated stop line
- Bounding box for physical representation

```
public class MapSign : MapData, IMapType
{
    public string id;
    public SignType signType;
    public MapLine stopLine;
    public Vector3 boundOffsets;
    public Vector3 boundScale;
}
```

Sources: [Assets/Scripts/Map/MapSignal.cs:18-344](), [Assets/Scripts/Map/MapSign.cs:13-116]()

## Relations Between Map Elements

Map elements form a complex web of relationships to represent the road network:

```mermaid
graph TD
    subgraph "Map Elements"
        MapHolder["MapHolder\n(Root container)"]
        Lanes["TrafficLanes"]
        Intersections["Intersections"]
        Signals["Signals"]
        Signs["Signs"]
        Lines["Lines"]
        OtherElements["Other Map Elements\n(Crosswalks, Junctions, etc.)"]
    end
    
    subgraph "Relationships"
        Intersections --> Signals
        Intersections --> Signs
        
        Lanes --> |"next/prev"| Lanes
        Lanes --> |"left/right"| Lanes
        Lanes --> |"boundaries"| Lines
        Lanes --> |"stop at"| Lines
        
        Signals --> |"controls"| Lines
        Signs --> |"controls"| Lines
        
        Lines --> |"befores/afters"| Lines
    end
    
    MapHolder --> Lanes
    MapHolder --> Intersections
    MapHolder --> OtherElements
```

Sources: [Assets/Scripts/Map/MapManagerData.cs:29-236](), [Assets/Scripts/Map/MapLaneSection.cs:22-166]()

## Map Data Processing

The `MapManagerData` class serves as the central manager for processing map data:

- Retrieves and processes all map elements
- Computes relationships between elements
- Converts local coordinates to world coordinates
- Links lanes, signals, signs, and other elements together

Key processing steps include:

1. **Lane Processing**:
   - Converts local positions to world positions
   - Establishes connections between lanes
   - Determines which lanes are spawnable

2. **Line Processing**:
   - Processes lane markings and boundaries
   - Associates stop lines with appropriate lanes

3. **Lane Section Processing**:
   - Groups lanes into sections
   - Establishes lane relationships within sections

4. **Signal and Sign Processing**:
   - Associates signals and signs with stop lines
   - Sets up control relationships

```
public class MapManagerData
{
    public MapHolder MapHolder { get; set; }
    
    // Methods to get map elements
    public List<MapTrafficLane> GetTrafficLanes() { ... }
    public List<MapIntersection> GetIntersections() { ... }
    public List<MapPedestrianLane> GetPedestrianLanes() { ... }
    // ... other getters
    
    // Processing methods
    private void ProcessLaneData(List<MapTrafficLane> lanes) { ... }
    private void ProcessLineData(List<MapLine> allMapLines, List<MapTrafficLane> lanes) { ... }
    private void ProcessLaneSections(List<MapLaneSection> laneSections) { ... }
    private void ProcessSignalData(List<MapSignal> signals) { ... }
    // ... other processing methods
}
```

Sources: [Assets/Scripts/Map/MapManagerData.cs:15-283]()

## Line Type System

The map system uses a variety of line types to represent different road markings:

| Line Type | Value | Description |
|-----------|-------|-------------|
| UNKNOWN | -1 | Undefined line type |
| SOLID_WHITE | 0 | Solid white line (lane boundary) |
| SOLID_YELLOW | 1 | Solid yellow line (center line, no passing) |
| DOTTED_WHITE | 2 | Dotted white line (lane boundary, passing allowed) |
| DOTTED_YELLOW | 3 | Dotted yellow line (center line, passing allowed) |
| DOUBLE_WHITE | 4 | Double solid white line |
| DOUBLE_YELLOW | 5 | Double solid yellow line (no passing) |
| CURB | 6 | Curb marking |
| VIRTUAL | 7 | Virtual line (not physically marked) |
| STOP | 8 | Stop line at intersections |

Sources: [Assets/Scripts/Map/MapData.cs:62-74](), [Assets/Scripts/Map/MapLine.cs:15-62]()

## Traffic Signal System

The map system defines traffic signals with various configurations and states:

### Signal Types

| Signal Type | Description |
|-------------|-------------|
| MIX_2_HORIZONTAL | Two lights in horizontal arrangement |
| MIX_2_VERTICAL | Two lights in vertical arrangement |
| MIX_3_HORIZONTAL | Three lights in horizontal arrangement |
| MIX_3_VERTICAL | Three lights in vertical arrangement (standard) |
| SINGLE | Single light signal |

### Signal States

| State | Description |
|-------|-------------|
| Green | Proceed |
| Yellow | Prepare to stop |
| Red | Stop |
| Black | Signal inactive |

Sources: [Assets/Scripts/Map/MapData.cs:83-107](), [Assets/Scripts/Map/MapSignal.cs:64-188]()

## Unique Identifier System

The map system uses unique identifiers for different map elements:

- Each map element has an ID property (often prefixed by element type)
- MapSignal elements also have a UID property (generated as GUID)
- ID generation uses the `IdGenerator.AutogenerateNextId<T>()` method
- IDs facilitate references between map elements

Sources: [Assets/Scripts/Map/MapSignal.cs:33-57](), [Assets/Scripts/Map/MapLane.cs:16-65](), [Assets/Scripts/Map/MapSign.cs:23-73]()

---

# Page: Map Import and Export Tools

# Map Import and Export Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Assets/Scripts/Editor/ApolloMapImporter.cs](Assets/Scripts/Editor/ApolloMapImporter.cs)
- [Assets/Scripts/Editor/ApolloMapTool.cs](Assets/Scripts/Editor/ApolloMapTool.cs)
- [Assets/Scripts/Editor/Lanelet2MapExporter.cs](Assets/Scripts/Editor/Lanelet2MapExporter.cs)
- [Assets/Scripts/Editor/Lanelet2MapImporter.cs](Assets/Scripts/Editor/Lanelet2MapImporter.cs)
- [Assets/Scripts/Editor/Map/MapAnnotations.cs](Assets/Scripts/Editor/Map/MapAnnotations.cs)
- [Assets/Scripts/Editor/Map/MapExport.cs](Assets/Scripts/Editor/Map/MapExport.cs)
- [Assets/Scripts/Editor/Map/MapImport.cs](Assets/Scripts/Editor/Map/MapImport.cs)
- [Assets/Scripts/Editor/OpenDriveMapExporter.cs](Assets/Scripts/Editor/OpenDriveMapExporter.cs)
- [Assets/Scripts/Editor/OpenDriveMapImporter.cs](Assets/Scripts/Editor/OpenDriveMapImporter.cs)
- [Assets/Scripts/Map/MapOrigin.Conversion.cs](Assets/Scripts/Map/MapOrigin.Conversion.cs)
- [Assets/Tests/Map.meta](Assets/Tests/Map.meta)
- [Assets/Tests/Map/TestMapImportExport.cs](Assets/Tests/Map/TestMapImportExport.cs)

</details>



## Purpose and Overview

The SVL Simulator includes comprehensive tools for importing and exporting HD maps in various formats, allowing users to convert between industry-standard map representations and the simulator's internal map format. This document describes the available map import and export tools, their architecture, and usage.

The map import and export system supports the following formats:
- OpenDRIVE (.xodr) - a standard XML-based format for road networks
- Lanelet2 (.osm) - an OSM-based format for highly accurate map representation
- Apollo HD Map (.bin) - used by Baidu's Apollo autonomous driving platform
- Autoware Vector Map - used by the Autoware open-source autonomous driving stack

For information about the internal map data structure, see [Map Data Structure](#3.1).

## System Architecture

The map import/export system consists of specialized importers and exporters for each supported format, along with unified UI tools to access them. The system translates between external map formats and SVL's internal map representation.

```mermaid
graph TD
    subgraph "External Map Formats"
        OpenDRIVE["OpenDRIVE (.xodr)"]
        Lanelet2["Lanelet2 (.osm)"]
        ApolloHD["Apollo HD Map (.bin)"]
        Autoware["Autoware Vector Map"]
    end

    subgraph "Map Tools"
        ImportUI["Map Import UI"]
        ExportUI["Map Export UI"]
        
        ImportInterface["Import Tools"]
        ExportInterface["Export Tools"]
        
        OD_Importer["OpenDriveMapImporter"]
        OD_Exporter["OpenDriveMapExporter"]
        L2_Importer["Lanelet2MapImporter"]
        L2_Exporter["Lanelet2MapExporter"]
        Apollo_Importer["ApolloMapImporter"]
        Apollo_Exporter["ApolloMapTool"]
        Auto_Exporter["AutowareMapTool"]
    end
    
    subgraph "SVL Map Representation"
        MapHolder["MapHolder"]
        MapIntersection["MapIntersection"]
        MapLane["MapTrafficLane"]
        MapLine["MapLine"]
        MapSignal["MapSignal"]
        MapSign["MapSign"]
        MapOrigin["MapOrigin"]
    end
    
    ImportUI --> ImportInterface
    ExportUI --> ExportInterface
    
    ImportInterface --> OD_Importer
    ImportInterface --> L2_Importer
    ImportInterface --> Apollo_Importer
    
    ExportInterface --> OD_Exporter
    ExportInterface --> L2_Exporter
    ExportInterface --> Apollo_Exporter
    ExportInterface --> Auto_Exporter
    
    OpenDRIVE <--> OD_Importer
    OpenDRIVE <--> OD_Exporter
    Lanelet2 <--> L2_Importer
    Lanelet2 <--> L2_Exporter
    ApolloHD <--> Apollo_Importer
    ApolloHD <--> Apollo_Exporter
    Autoware <--> Auto_Exporter
    
    OD_Importer --> MapHolder
    L2_Importer --> MapHolder
    Apollo_Importer --> MapHolder
    
    MapHolder --> OD_Exporter
    MapHolder --> L2_Exporter
    MapHolder --> Apollo_Exporter
    MapHolder --> Auto_Exporter
    
    MapHolder --- MapIntersection
    MapHolder --- MapLane
    MapIntersection --- MapLine
    MapIntersection --- MapSignal
    MapIntersection --- MapSign
    MapOrigin --- MapHolder
    MapLane --- MapLine
```

**Map Import/Export System Architecture**

Sources:
- [Assets/Scripts/Editor/Map/MapImport.cs:1-169]()
- [Assets/Scripts/Editor/Map/MapExport.cs:1-156]()
- [Assets/Scripts/Editor/OpenDriveMapImporter.cs:1-4288]()
- [Assets/Scripts/Editor/OpenDriveMapExporter.cs:1-3388]()
- [Assets/Scripts/Editor/Lanelet2MapImporter.cs:1-2165]()
- [Assets/Scripts/Editor/Lanelet2MapExporter.cs:1-1797]()
- [Assets/Scripts/Editor/ApolloMapImporter.cs:1-1685]()
- [Assets/Scripts/Editor/ApolloMapTool.cs:1-3569]()

## Import Process Flow

The map import process follows a general pattern regardless of the format being imported, though specific details vary. The process involves reading the source file, creating a simulation-compatible representation, and organizing it into the SVL map structure.

```mermaid
sequenceDiagram
    participant User
    participant ImportUI as "Map Import UI"
    participant Importer as "Format-Specific Importer"
    participant MapOrigin as "MapOrigin"
    participant Map as "Map Components"
    
    User->>ImportUI: Select format & file
    User->>ImportUI: Configure import parameters
    User->>ImportUI: Start import
    ImportUI->>Importer: Import(filePath)
    Importer->>Importer: Parse file
    Importer->>MapOrigin: Find/Update MapOrigin
    
    Importer->>Map: Create MapHolder
    Importer->>Map: Create containers (TrafficLanes, Intersections)
    
    Note over Importer,Map: Format-specific processes
    
    alt OpenDRIVE Format
        Importer->>Map: Import roads
        Importer->>Map: Import junctions
        Importer->>Map: Connect lanes
        Importer->>Map: Import signals
    else Lanelet2 Format
        Importer->>Map: Import lanelets
        Importer->>Map: Import regulatory elements
        Importer->>Map: Process traffic signals
        Importer->>Map: Process stop signs
    else Apollo HD Format
        Importer->>Map: Import junctions
        Importer->>Map: Import lanes
        Importer->>Map: Import roads
        Importer->>Map: Connect lanes
        Importer->>Map: Import overlaps
        Importer->>Map: Import traffic elements
    end
    
    Importer->>Map: Update references
    Importer-->>ImportUI: Complete status
    ImportUI-->>User: Show completion message
```

**Map Import Process Flow**

Sources:
- [Assets/Scripts/Editor/OpenDriveMapImporter.cs:85-108]()
- [Assets/Scripts/Editor/Lanelet2MapImporter.cs:35-63]()
- [Assets/Scripts/Editor/ApolloMapImporter.cs:49-75]()
- [Assets/Scripts/Editor/Map/MapImport.cs:102-129]()

## Export Process Flow

The export process extracts data from the simulator's internal map representation and translates it to the target format's structure. The specific steps vary by format.

```mermaid
sequenceDiagram
    participant User
    participant ExportUI as "Map Export UI"
    participant Exporter as "Format-Specific Exporter"
    participant MapManager as "MapManagerData"
    participant Map as "Map Components"
    
    User->>ExportUI: Select format
    User->>ExportUI: Specify output location
    User->>ExportUI: Start export
    ExportUI->>Exporter: Export(filePath)
    
    Exporter->>MapManager: Create MapManagerData
    MapManager->>Map: GetData<MapTrafficLane>
    MapManager->>Map: GetData<MapLine>
    MapManager->>Map: GetData<MapSignal>
    MapManager->>Map: GetData<MapIntersection>
    
    Note over Exporter,Map: Format-specific processes
    
    alt OpenDRIVE Format
        Exporter->>Exporter: Process lane data
        Exporter->>Exporter: Compute roads
        Exporter->>Exporter: Create junctions
        Exporter->>Exporter: Add signals and signs
    else Lanelet2 Format
        Exporter->>Exporter: Process lanes data
        Exporter->>Exporter: Create lanelets
        Exporter->>Exporter: Create regulatory elements
        Exporter->>Exporter: Process signals and signs
    else Apollo HD Format
        Exporter->>Exporter: Make lane info
        Exporter->>Exporter: Make junction info
        Exporter->>Exporter: Make signal and sign info
        Exporter->>Exporter: Process overlaps
    end
    
    Exporter->>Exporter: Serialize to file
    Exporter-->>ExportUI: Return success/failure
    ExportUI-->>User: Show completion message
```

**Map Export Process Flow**

Sources:
- [Assets/Scripts/Editor/OpenDriveMapExporter.cs:106-186]()
- [Assets/Scripts/Editor/Lanelet2MapExporter.cs:55-196]()
- [Assets/Scripts/Editor/ApolloMapTool.cs:519-627]()
- [Assets/Scripts/Editor/Map/MapExport.cs:125-152]()

## Supported Map Formats

### OpenDRIVE

OpenDRIVE is an XML-based international standard format for road networks that focuses on road topology and includes detailed information about road geometry, lanes, and traffic signs.

**Key Characteristics:**
- XML-based format (.xodr extension)
- Detailed road network topology
- Parametric curve descriptions for roads
- Support for complex junctions
- Rich traffic sign representation

**Implementation Details:**
- Import: [OpenDriveMapImporter.cs](Assets/Scripts/Editor/OpenDriveMapImporter.cs)
- Export: [OpenDriveMapExporter.cs](Assets/Scripts/Editor/OpenDriveMapExporter.cs)

The importer processes OpenDRIVE roads, which are represented by reference lines with lanes defined relative to those lines using s-t coordinates (along path and lateral offset). It converts these to Unity world space coordinates to create SVL map objects.

During export, the opposite transformation happens - SVL's explicit coordinate map objects are converted to OpenDRIVE's relative coordinate system.

Sources:
- [Assets/Scripts/Editor/OpenDriveMapImporter.cs:134-191]()
- [Assets/Scripts/Editor/OpenDriveMapExporter.cs:155-178]()

### Lanelet2

Lanelet2 is a C++ library for handling HD maps with a strong focus on automated driving. The map format is based on OpenStreetMap (OSM) and represents lane-level information.

**Key Characteristics:**
- OSM-based format (.osm extension)
- Lane-level representation
- Regulatory elements for traffic rules
- Explicit point coordinates

**Implementation Details:**
- Import: [Lanelet2MapImporter.cs](Assets/Scripts/Editor/Lanelet2MapImporter.cs)
- Export: [Lanelet2MapExporter.cs](Assets/Scripts/Editor/Lanelet2MapExporter.cs)

The importer extracts lanes (lanelets) from the OSM format, which define lanes by their left and right boundaries. It creates MapLine objects for these boundaries and MapTrafficLane objects for the lanes themselves.

The exporter creates OSM nodes, ways, and relations to represent the SVL map elements in Lanelet2 format.

Sources:
- [Assets/Scripts/Editor/Lanelet2MapImporter.cs:193-250]()
- [Assets/Scripts/Editor/Lanelet2MapExporter.cs:55-110]()

### Apollo HD Map

Apollo HD Map is the map format used by Baidu's Apollo autonomous driving platform. It uses Protocol Buffers for serialization.

**Key Characteristics:**
- Binary format (.bin extension)
- Highly detailed road elements
- Explicit lane boundaries
- Traffic sign and signal information
- Overlap information between map elements

**Implementation Details:**
- Import: [ApolloMapImporter.cs](Assets/Scripts/Editor/ApolloMapImporter.cs)
- Export: [ApolloMapTool.cs](Assets/Scripts/Editor/ApolloMapTool.cs)

The Apollo map format is highly detailed, including explicit lane boundaries, traffic elements, and complex overlap information between different map elements. Both importer and exporter handle these specifications while converting to and from SVL's internal representation.

Sources:
- [Assets/Scripts/Editor/ApolloMapImporter.cs:78-112]()
- [Assets/Scripts/Editor/ApolloMapTool.cs:519-583]()

## Map Coordinate System and Transformation

A critical aspect of map import/export is handling coordinate transformations. SVL Simulator uses a Unity coordinate system, while most map formats use real-world geographic coordinates. The `MapOrigin` class handles these conversions.

```mermaid
graph TD
    subgraph "Geographic Coordinate Systems"
        LL["Latitude/Longitude"]
        UTM["UTM Northing/Easting"]
    end
    
    subgraph "Unity Coordinate System"
        Unity["Unity World Coordinates"]
    end
    
    subgraph "MapOrigin"
        OriginPoint["Origin Point (lat/long)"]
        UTMZone["UTM Zone"]
        Conversions["Coordinate Conversion Methods"]
    end
    
    LL <--> Conversions
    UTM <--> Conversions
    Conversions <--> Unity
    
    OriginPoint -->|"Defines"| Conversions
    UTMZone -->|"Defines"| Conversions
```

**Map Coordinate System Transformation**

The `MapOrigin` component defines a reference point that anchors the map in the real world. It provides methods to convert between:
- Latitude/longitude
- UTM northing/easting
- Unity world coordinates

Each importer updates the `MapOrigin` based on the imported map's metadata, ensuring accurate positioning.

Sources:
- [Assets/Scripts/Map/MapOrigin.Conversion.cs:53-181]()
- [Assets/Scripts/Editor/OpenDriveMapImporter.cs:262-292]()
- [Assets/Scripts/Editor/Lanelet2MapImporter.cs:165-192]()
- [Assets/Scripts/Editor/ApolloMapImporter.cs:152-182]()

## User Interface

The Map Import and Export tools are accessible through the Unity Editor menu under "Simulator". They provide simple interfaces for selecting import/export formats and defining file paths.

### Import UI

The import UI allows users to:
1. Select a map format (Apollo, Lanelet2, OpenDRIVE)
2. Configure format-specific import parameters
3. Specify the input file path
4. Execute the import operation

Key import parameters include:
- Distance threshold for point downsampling
- Delta threshold for curve simplification
- Option to create signal/sign meshes
- Option to connect lanes based on links (OpenDRIVE only)

### Export UI

The export UI allows users to:
1. Select a map format (Apollo, Autoware, Lanelet2, OpenDRIVE)
2. Specify the output file path
3. Execute the export operation

For folder-based formats like Autoware Vector Map, users select a directory rather than a file.

Sources:
- [Assets/Scripts/Editor/Map/MapImport.cs:36-169]()
- [Assets/Scripts/Editor/Map/MapExport.cs:23-155]()

## Common Data Structures

The map importers and exporters share several common data structures to facilitate the conversion process.

| Data Structure | Purpose | Used By |
|----------------|---------|---------|
| `PositionsData` | Base class for storing position data with local and world coordinates | Lanelet2, OpenDRIVE exporters |
| `LineData` | Contains information about a map line | Lanelet2, OpenDRIVE exporters |
| `LaneData` | Contains information about a traffic lane | Lanelet2, OpenDRIVE exporters |
| `ADMapLane` | Apollo-specific lane representation | Apollo exporter |
| `LaneOverlapInfo` | Stores lane overlap information | Apollo exporter |
| `SignalOverlapInfo` | Stores signal overlap information | Apollo exporter |

During import, these data structures are populated from the source format, then processed to create the appropriate Unity GameObjects with attached map components. During export, these data structures are filled from the Unity scene objects and then serialized to the target format.

Sources:
- [Assets/Scripts/Editor/OpenDriveMapExporter.cs:28-77]()
- [Assets/Scripts/Editor/Lanelet2MapExporter.cs:22-40]()
- [Assets/Scripts/Editor/ApolloMapTool.cs:51-433]()

## Best Practices and Troubleshooting

### Best Practices for Map Import

1. **Ensure MapOrigin is properly set**
   - If you have already established a MapOrigin in your scene, make sure it's correctly positioned
   - Importers will attempt to update the MapOrigin based on map metadata

2. **Delete existing map data before importing**
   - To avoid conflicts, delete any existing MapHolder before importing a new map
   - The import UI will warn you if a MapHolder already exists

3. **Adjust import parameters for map complexity**
   - For large maps, increase the downsampling threshold to reduce point density
   - For maps with complex curves, use a smaller delta threshold to preserve curve accuracy

### Common Issues and Solutions

| Issue | Potential Cause | Solution |
|-------|-----------------|----------|
| Map is incorrectly positioned | Incorrect MapOrigin | Check and adjust MapOrigin settings |
| Lane connections are wrong | Connection threshold too small/large | Adjust connection thresholds in importer |
| Missing elements after import | Unsupported element types | Check if elements are supported in the target format |
| Lines or lanes don't match exactly | Downsampling threshold too large | Reduce downsampling thresholds |
| "Failed to import" error | Format incompatibility | Check map format version compatibility |
| Intersections not properly grouped | Complex junction topology | Manually adjust intersection groupings after import |

After import, review and adjust:
- Intersection trigger bounds
- Traffic signal orientations
- Stop line positions

Sources:
- [Assets/Scripts/Editor/OpenDriveMapImporter.cs:92-106]()
- [Assets/Scripts/Editor/Lanelet2MapImporter.cs:44-52]()
- [Assets/Scripts/Editor/ApolloMapImporter.cs:61-75]()
- [Assets/Scripts/Editor/Map/MapImport.cs:133-139]()

## Summary

The Map Import and Export tools provide a comprehensive system for converting between various HD map formats and SVL's internal map representation. These tools enable users to utilize maps from different sources and export simulator-created maps to standard formats for use in other systems.

The system supports OpenDRIVE, Lanelet2, Apollo HD Map, and Autoware Vector Map formats through specialized importers and exporters. The transformation process handles coordinate system conversions, data structure mapping, and detailed map element representation.

For map creation and editing within the simulator, see the [Map Annotation Tools](#map-annotations).

---

# Page: Sensor System

# Sensor System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Assets/Scripts/Api/Commands/GetAPIVersion.cs](Assets/Scripts/Api/Commands/GetAPIVersion.cs)
- [Assets/Scripts/Api/Commands/GetAPIVersion.cs.meta](Assets/Scripts/Api/Commands/GetAPIVersion.cs.meta)
- [Assets/Scripts/Controllers/SensorsController.cs](Assets/Scripts/Controllers/SensorsController.cs)
- [Assets/Scripts/Editor/Build.cs](Assets/Scripts/Editor/Build.cs)
- [Assets/Scripts/Sensors/CameraSensorBase.cs](Assets/Scripts/Sensors/CameraSensorBase.cs)
- [Assets/Scripts/Sensors/Postprocessing/DefaultPostprocessingAttribute.cs](Assets/Scripts/Sensors/Postprocessing/DefaultPostprocessingAttribute.cs)
- [Assets/Scripts/Sensors/Postprocessing/DefaultPostprocessingAttribute.cs.meta](Assets/Scripts/Sensors/Postprocessing/DefaultPostprocessingAttribute.cs.meta)
- [Assets/Scripts/Sensors/SensorBase.cs](Assets/Scripts/Sensors/SensorBase.cs)
- [Assets/Scripts/Sensors/SensorRenderTarget.cs](Assets/Scripts/Sensors/SensorRenderTarget.cs)
- [Assets/Scripts/Utilities/BundleConfig.cs](Assets/Scripts/Utilities/BundleConfig.cs)
- [Assets/Scripts/Utilities/CustomAttributes.cs](Assets/Scripts/Utilities/CustomAttributes.cs)
- [Assets/Scripts/Utilities/LensDistortion.cs](Assets/Scripts/Utilities/LensDistortion.cs)
- [Assets/Scripts/Utilities/LensDistortion.cs.meta](Assets/Scripts/Utilities/LensDistortion.cs.meta)
- [Assets/Scripts/Utilities/Manifest.cs](Assets/Scripts/Utilities/Manifest.cs)
- [Assets/Scripts/Utilities/SensorTypes.cs](Assets/Scripts/Utilities/SensorTypes.cs)
- [Assets/Shaders/LensDistortion.compute](Assets/Shaders/LensDistortion.compute)
- [Assets/Shaders/LensDistortion.compute.meta](Assets/Shaders/LensDistortion.compute.meta)

</details>



The Sensor System is a core component of the SVL Simulator responsible for creating, configuring, and managing virtual sensors attached to simulated agents. It provides a framework to simulate various sensor types including cameras, LiDAR, GPS, IMU, and more, along with mechanisms to distribute sensor processing across networked instances and communicate sensor data to external systems via bridges. For information about specific sensor implementations, see [Camera Sensors](#4.1), [Point Cloud System](#4.2), and [Ground Truth Sensors](#4.3).

## System Architecture

The Sensor System follows a modular, hierarchical design that allows for flexible extension and configuration.

### High-Level Architecture

```mermaid
graph TD
    subgraph "Sensor Management"
        SController["SensorsController"]
        SBase["SensorBase (Abstract)"]
        SManager["SimulatorManager.Sensors"]
    end
    
    subgraph "Sensor Types"
        CameraBase["CameraSensorBase"]
        Lidar["LidarSensor"]
        GPS["GPSSensor"]
        IMU["ImuSensor"]
        GroundTruth["GroundTruth Sensors"]
        Other["Other Sensors"]
    end
    
    subgraph "Configuration"
        SensorData["SensorData Configuration"]
        SensorParams["SensorParameter System"]
        SensorTypes["SensorType Attributes"]
    end
    
    subgraph "Integration Points"
        Bridge["Bridge System"]
        LoadBalancer["Load Balancer"]
        Visualizer["Sensor Visualizer"]
    end
    
    SController --> SBase
    SBase --> CameraBase
    SBase --> Lidar
    SBase --> GPS
    SBase --> IMU
    SBase --> GroundTruth
    SBase --> Other
    
    SController --> SensorData
    SensorData --> SensorParams
    SBase --> SensorTypes
    
    SController --> Bridge
    SController --> LoadBalancer
    SBase --> Visualizer
    SController --> SManager
```

Sources: [Assets/Scripts/Controllers/SensorsController.cs:32-609](Assets/Scripts/Controllers/SensorsController.cs:32-609), [Assets/Scripts/Sensors/SensorBase.cs:18-77](Assets/Scripts/Sensors/SensorBase.cs:18-77)

### Sensor Class Hierarchy

```mermaid
graph TD
    SensorBase["SensorBase (Abstract)"] --> CameraSensorBase
    CameraSensorBase --> ColorCamera["ColorCameraSensor"]
    CameraSensorBase --> DepthCamera["DepthCameraSensor"]
    CameraSensorBase --> SemanticCamera["SemanticCameraSensor"]
    CameraSensorBase --> SegmentCamera["SegmentationCameraSensor"]
    
    SensorBase --> LidarSensor
    SensorBase --> GroundTruth2D["GroundTruth2DSensor"]
    SensorBase --> GroundTruth3D["GroundTruth3DSensor"]
    SensorBase --> GPSSensor
    SensorBase --> IMUSensor
    SensorBase --> RadarSensor
```

Sources: [Assets/Scripts/Sensors/SensorBase.cs:18-77](Assets/Scripts/Sensors/SensorBase.cs:18-77), [Assets/Scripts/Sensors/CameraSensorBase.cs:29-566](Assets/Scripts/Sensors/CameraSensorBase.cs:29-566)

## Sensor Configuration System

The Sensor System provides a flexible configuration mechanism through a combination of sensor parameters, attributes, and runtime instantiation.

### Sensor Parameters

Sensors expose configurable parameters using the `SensorParameter` attribute, which enables automatic handling of parameters from JSON configuration:

```mermaid
graph TD
    JSON["JSON Sensor Configuration"] --> SController["SensorsController"]
    SController --> ParamParsing["Parameter Parsing"]
    SController --> Instantiation["Sensor Instantiation"]
    ParamParsing --> SetFields["Set Sensor Fields"]
    SetFields --> ProcessEnum["Process Enum Parameters"]
    SetFields --> ProcessColor["Process Color Parameters"]
    SetFields --> ProcessList["Process List Parameters"]
    SetFields --> ProcessCustom["Process Custom Type Parameters"]
```

Sources: [Assets/Scripts/Controllers/SensorsController.cs:270-468](Assets/Scripts/Controllers/SensorsController.cs:270-468), [Assets/Scripts/Utilities/CustomAttributes.cs:28-127](Assets/Scripts/Utilities/CustomAttributes.cs:28-127)

### Sensor Type System

Each sensor is identified by a `SensorType` attribute that specifies its name and required bridge types:

```mermaid
graph TD
    SensorType["SensorType Attribute"] --> SensorName["Sensor Name"]
    SensorType --> RequiredTypes["Required Bridge Types"]
    
    SensorUtils["SensorTypes Utility"] --> GetConfig["GetConfig()"]
    GetConfig --> ListParameters["List Parameters"]
    GetConfig --> ExtractTypes["Extract Types"]
    GetConfig --> BuildConfig["Build SensorConfig"]
```

Sources: [Assets/Scripts/Utilities/CustomAttributes.cs:16-26](Assets/Scripts/Utilities/CustomAttributes.cs:16-26), [Assets/Scripts/Utilities/SensorTypes.cs:38-187](Assets/Scripts/Utilities/SensorTypes.cs:38-187)

The sensor type system serves multiple purposes:
- Identifies sensor type for configuration UI
- Determines bridge data type compatibility
- Specifies sensor parameter metadata

The SensorConfig structure contains:

| Field | Purpose |
|-------|---------|
| Name | Friendly name of the sensor |
| AssetGuid | Unique identifier for the sensor asset |
| Types | Required bridge data types |
| Parameters | List of configurable parameters |

## Sensor Lifecycle Management

The SensorsController manages the complete lifecycle of sensors attached to an agent.

### Sensor Instantiation Process

```mermaid
sequenceDiagram
    participant Agent as "Agent/Vehicle"
    participant SController as "SensorsController"
    participant SensorPrefab as "Sensor Prefab"
    participant Bridge as "Bridge"
    
    Agent->>SController: SetupSensors(sensorConfigs)
    SController->>SController: InstantiateSensors()
    
    loop For each sensor
        SController->>SensorPrefab: Instantiate()
        SController->>SensorPrefab: ApplyParameters()
        SController->>SensorPrefab: OnBridgeSetup()
        SensorPrefab->>Bridge: RegisterPublishers()
        SController->>SController: sensorsInstances.Add()
    end
    
    SController->>SController: SensorsChanged.Invoke()
```

Sources: [Assets/Scripts/Controllers/SensorsController.cs:166-268](Assets/Scripts/Controllers/SensorsController.cs:166-268)

### Sensor Distribution

For performance optimization, the system can distribute sensor processing across networked instances:

```mermaid
graph TD
    SController["SensorsController"] --> DistributeSensors["DistributeSensors()"]
    DistributeSensors --> LoadBalancer["Load Balancer"]
    
    subgraph "Distribution Types"
        MainOnly["SensorDistributionType.MainOnly"]
        MainOrClient["SensorDistributionType.MainOrClient"]
        ClientOnly["SensorDistributionType.ClientOnly"]
    end
    
    MainOnly --> Master["Master Node"]
    MainOrClient --> DynamicAssign["Dynamic Assignment"]
    DynamicAssign --> Master
    DynamicAssign --> Clients["Client Nodes"]
    ClientOnly --> Clients
    
    LoadBalancer --> SendSensorData["Send Sensor Data to Clients"]
```

Sources: [Assets/Scripts/Controllers/SensorsController.cs:484-563](Assets/Scripts/Controllers/SensorsController.cs:484-563), [Assets/Scripts/Sensors/SensorBase.cs:20-25](Assets/Scripts/Sensors/SensorBase.cs:20-25)

## Camera Sensor Rendering Pipeline

Camera sensors have a sophisticated rendering pipeline to generate realistic camera effects including lens distortion.

### Camera Rendering Process

```mermaid
graph TD
    CameraBase["CameraSensorBase"] --> CheckCapture["Check Capture Time"]
    CheckCapture --> RenderCamera["RenderCamera()"]
    RenderCamera --> CheckTexture["Check Texture Resources"]
    CheckTexture --> RenderToTarget["Render to Target"]
    RenderToTarget --> ApplyDistortion["Apply Lens Distortion (if enabled)"]
    RenderToTarget --> FinalRenderTarget["Final Render Target"]
    FinalRenderTarget --> ReadbackGPU["GPU Readback"]
    ReadbackGPU --> EncodeJPEG["Encode to JPEG"]
    EncodeJPEG --> PublishData["Publish to Bridge"]
```

Sources: [Assets/Scripts/Sensors/CameraSensorBase.cs:163-424](Assets/Scripts/Sensors/CameraSensorBase.cs:163-424)

### Lens Distortion Processing

The system supports camera lens distortion effects, which are essential for realistic camera simulation:

```mermaid
graph TD
    CameraBase["CameraSensorBase"] --> CheckDistortion["Check Distortion Parameters"]
    CheckDistortion --> InitDistortion["Initialize Distortion"]
    InitDistortion --> DistortionModel["Distortion Models"]
    
    DistortionModel --> PlumbBob["Plumb Bob Model"]
    DistortionModel --> Fisheye["Fisheye (Unified Projection)"]
    
    PlumbBob --> ComputeShader["LensDistortion.compute"]
    Fisheye --> ComputeShader
    ComputeShader --> DistortedTexture["Distorted Texture"]
```

Sources: [Assets/Scripts/Sensors/CameraSensorBase.cs:218-244](Assets/Scripts/Sensors/CameraSensorBase.cs:218-244), [Assets/Scripts/Utilities/LensDistortion.cs:16-120](Assets/Scripts/Utilities/LensDistortion.cs:16-120), [Assets/Shaders/LensDistortion.compute:1-91](Assets/Shaders/LensDistortion.compute:1-91)

## Render Target System

The system uses a custom `SensorRenderTarget` class to manage render textures for camera-based sensors.

```mermaid
graph TD
    SensorRenderTarget["SensorRenderTarget"] --> Create2D["Create2D()"]
    SensorRenderTarget --> CreateCube["CreateCube()"]
    
    Create2D --> Texture2D["2D Render Texture"]
    CreateCube --> TextureCube["Cubemap Render Texture"]
    
    SensorRenderTarget --> ColorTexture["Color Texture"]
    SensorRenderTarget --> DepthTexture["Depth Texture"]
    SensorRenderTarget --> UiTexture["UI Texture"]
    
    SensorRenderTarget --> BlitTo2D["BlitTo2D()"]
    BlitTo2D --> DisplayUI["Visualization UI"]
    BlitTo2D --> GPUReadback["GPU Readback"]
```

Sources: [Assets/Scripts/Sensors/SensorRenderTarget.cs:20-309](Assets/Scripts/Sensors/SensorRenderTarget.cs:20-309)

## Bridge Integration

Sensors publish data to external autonomous driving stacks through a bridge system, which handles data format conversion and communication protocols.

```mermaid
sequenceDiagram
    participant Sensor as "SensorBase"
    participant Bridge as "BridgeInstance"
    participant Publisher as "Data Publisher"
    participant External as "External System"
    
    Sensor->>Bridge: OnBridgeSetup(bridge)
    Bridge->>Publisher: AddPublisher<T>(topic)
    Publisher-->>Sensor: Publisher<T> instance
    
    loop During Simulation
        Sensor->>Sensor: Capture Data
        Sensor->>Sensor: Process Data
        Sensor->>Publisher: Publish(data)
        Publisher->>External: Send via Protocol (ROS, etc.)
    end
```

Sources: [Assets/Scripts/Sensors/SensorBase.cs:71](Assets/Scripts/Sensors/SensorBase.cs:71), [Assets/Scripts/Sensors/CameraSensorBase.cs:181-189](Assets/Scripts/Sensors/CameraSensorBase.cs:181-189)

## Asset Bundle System Integration

The Sensor System integrates with the asset bundle system, allowing sensors to be loaded as plugins.

```mermaid
graph TD
    BundleConfig["BundleConfig"] --> BundleTypes["BundleTypes.Sensor"]
    BundleTypes --> BundleVersion["com.svlsimulator.6"]
    
    SController["SensorsController"] --> LoadSensor["Load Sensor Plugin"]
    LoadSensor --> CheckAssetGuid["Check Asset GUID"]
    CheckAssetGuid --> LoadFromVFS["Load from VFS"]
    LoadFromVFS --> InstantiateSensor["Instantiate Sensor"]
```

Sources: [Assets/Scripts/Utilities/BundleConfig.cs:16-38](Assets/Scripts/Utilities/BundleConfig.cs:16-38), [Assets/Scripts/Controllers/SensorsController.cs:208-229](Assets/Scripts/Controllers/SensorsController.cs:208-229)

## Manifest Generation

When building sensor bundles, the system generates a manifest containing sensor configuration information:

```mermaid
graph TD
    BuildProcess["Build Process"] --> PreparePrefab["Prepare Prefab Manifest"]
    PreparePrefab --> ExtractSensorParams["Extract Sensor Parameters"]
    ExtractSensorParams --> GetSensorParams["SensorTypes.GetConfig()"]
    GetSensorParams --> BuildManifest["Build Manifest"]
    BuildManifest --> AssetBundle["Create Asset Bundle"]
```

Sources: [Assets/Scripts/Editor/Build.cs:699-723](Assets/Scripts/Editor/Build.cs:699-723), [Assets/Scripts/Utilities/Manifest.cs:11-37](Assets/Scripts/Utilities/Manifest.cs:11-37)

## API Version Management

The Sensor System maintains versioning information to ensure compatibility:

```mermaid
graph TD
    BundleConfig["BundleConfig"] --> Versions["Versions Dictionary"]
    Versions --> SensorVersion["Sensor: com.svlsimulator.6"]
    ApiCommand["GetAPIVersion Command"] --> ReturnVersion["Return API Version"]
```

Sources: [Assets/Scripts/Utilities/BundleConfig.cs:28-38](Assets/Scripts/Utilities/BundleConfig.cs:28-38), [Assets/Scripts/Api/Commands/GetAPIVersion.cs:14-23](Assets/Scripts/Api/Commands/GetAPIVersion.cs:14-23)

## Performance Considerations

The Sensor System includes several features to optimize performance:

1. **Sensor Distribution** - Distributes sensor processing across networked instances
2. **Performance Load Tracking** - Each sensor defines its performance impact
3. **Load Balancing** - Assigns sensors to nodes based on capacity
4. **GPU Readback Pool** - Efficient handling of GPU-to-CPU data transfers
5. **FPS Monitoring** - Tracks sensor frame rates and detects performance issues

Sources: [Assets/Scripts/Sensors/CameraSensorBase.cs:144-159](Assets/Scripts/Sensors/CameraSensorBase.cs:144-159), [Assets/Scripts/Sensors/SensorBase.cs:39](Assets/Scripts/Sensors/SensorBase.cs:39)

## Summary

The Sensor System provides a comprehensive framework for simulating various sensor types in the SVL Simulator. Its modular architecture, configuration flexibility, and performance optimization features make it suitable for simulating complex sensor arrays for autonomous vehicle testing and development.

---

# Page: Camera Sensors

# Camera Sensors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Assets/Scripts/Sensors/CameraSensorBase.cs](Assets/Scripts/Sensors/CameraSensorBase.cs)
- [Assets/Scripts/Sensors/SensorRenderTarget.cs](Assets/Scripts/Sensors/SensorRenderTarget.cs)
- [Assets/Scripts/Utilities/LensDistortion.cs](Assets/Scripts/Utilities/LensDistortion.cs)
- [Assets/Scripts/Utilities/LensDistortion.cs.meta](Assets/Scripts/Utilities/LensDistortion.cs.meta)
- [Assets/Shaders/LensDistortion.compute](Assets/Shaders/LensDistortion.compute)
- [Assets/Shaders/LensDistortion.compute.meta](Assets/Shaders/LensDistortion.compute.meta)

</details>



This document describes the camera sensor system in the SVL Simulator, which provides virtual camera feeds for autonomous vehicles. Camera sensors are a core part of the sensor simulation architecture that generates realistic camera data for training and testing perception systems. For other sensor types like LiDAR, see [Point Cloud System](#4.2) or [Ground Truth Sensors](#4.3).

## Camera Sensor Architecture

The camera sensor system is built around a hierarchical class structure with `CameraSensorBase` as the foundation. This abstract class provides common functionality for all camera-based sensors, handling rendering, distortion, and data publishing.

```mermaid
classDiagram
    class SensorBase {
        +string Name
        +string Topic
        +uint Frame
        +virtual Initialize()
        +virtual Deinitialize()
        +virtual OnBridgeSetup()
    }
    
    class CameraSensorBase {
        +int Width
        +int Height
        +int Frequency
        +int JpegQuality
        +float FieldOfView
        +bool Distorted
        +List~float~ DistortionParameters
        +bool Fisheye
        +float Xi
        #SensorRenderTarget renderTarget
        #LensDistortion LensDistortion
        #Update()
        #RenderCamera()
        #CheckCapture()
        #CheckTexture()
    }
    
    class ColorCameraSensor {
        // Specific implementation for RGB cameras
    }
    
    class DepthCameraSensor {
        // Specific implementation for depth cameras
    }
    
    class SemanticCameraSensor {
        // Specific implementation for semantic segmentation
    }
    
    class SegmentationCameraSensor {
        // Specific implementation for instance segmentation
    }
    
    SensorBase <|-- CameraSensorBase
    CameraSensorBase <|-- ColorCameraSensor
    CameraSensorBase <|-- DepthCameraSensor
    CameraSensorBase <|-- SemanticCameraSensor
    CameraSensorBase <|-- SegmentationCameraSensor
```

Sources: [Assets/Scripts/Sensors/CameraSensorBase.cs]()

## Camera Sensor Parameters

Camera sensors are highly configurable through a set of parameters exposed in the `CameraSensorBase` class. These parameters control the camera's behavior, output quality, and physical properties.

| Parameter | Type | Description |
|-----------|------|-------------|
| Width | int | Width of the camera image in pixels (1-1920) |
| Height | int | Height of the camera image in pixels (1-1080) |
| Frequency | int | Capture frequency in Hz (1-100) |
| JpegQuality | int | JPEG compression quality (0-100) |
| FieldOfView | float | Vertical field of view in degrees (1.0-90.0) |
| MinDistance | float | Near clipping plane distance (0.01-1000.0) |
| MaxDistance | float | Far clipping plane distance (0.01-2000.0) |
| Distorted | bool | Enable lens distortion |
| DistortionParameters | List\<float\> | Lens distortion parameters (k1, k2, p1, p2) |
| Fisheye | bool | Enable fisheye lens distortion |
| Xi | float | Fisheye distortion parameter |
| CameraInfoTopic | string | Topic for publishing camera calibration data |

Sources: [Assets/Scripts/Sensors/CameraSensorBase.cs:33-74]()

## Camera Rendering Pipeline

The camera rendering pipeline is responsible for generating realistic camera images based on the virtual environment. This process involves several steps from rendering to data output.

```mermaid
sequenceDiagram
    participant Main as "Update Loop"
    participant Camera as "CameraSensorBase"
    participant RT as "SensorRenderTarget"
    participant Distortion as "LensDistortion"
    participant Bridge as "Bridge System"
    
    Main->>Camera: Update()
    Camera->>Camera: CheckTexture()
    Note over Camera: Allocate/validate render targets
    Camera->>Camera: CheckCapture()
    Note over Camera: Check if it's time to capture
    Camera->>Camera: RenderCamera()
    Camera->>RT: Create RenderTexture
    
    alt Distorted Camera
        Camera->>Distortion: PlumbBobDistort() / UnifiedProjectionDistort()
        Distortion->>RT: Apply distortion to texture
    end
    
    Camera->>Camera: ReadbackPool.StartReadback()
    Note over Camera: Asynchronous GPU readback
    Camera-->>Camera: OnReadbackComplete()
    Camera->>Camera: JpegEncoder.Encode()
    Camera->>Bridge: Publish ImageData
    
    alt Has CameraInfoTopic
        Camera->>Bridge: Publish CameraInfoData
    end
```

Sources: [Assets/Scripts/Sensors/CameraSensorBase.cs:162-424](), [Assets/Scripts/Sensors/SensorRenderTarget.cs:96-308]()

### Render Target Management

The `SensorRenderTarget` class manages rendering resources for camera sensors, handling allocation and release of textures. It supports both standard 2D rendering and cubemap rendering for fisheye cameras.

```mermaid
graph TD
    subgraph "SensorRenderTarget"
        Create2D["Create2D(width, height)"]
        CreateCube["CreateCube(width, height)"]
        Alloc2D["Alloc2D()"]
        AllocCube["AllocCube()"]
        Release["Release()"]
        BlitTo2D["BlitTo2D()"]
    end
    
    Create2D --> Alloc2D
    CreateCube --> AllocCube
    
    subgraph "Camera Processing"
        CheckTexture["CheckTexture()"]
        RenderCamera["RenderCamera()"]
    end
    
    CheckTexture --> Create2D
    CheckTexture --> CreateCube
    RenderCamera --> BlitTo2D
```

Sources: [Assets/Scripts/Sensors/SensorRenderTarget.cs:96-308]()

## Lens Distortion

The camera sensor system supports realistic lens distortion models to simulate real camera optics. Two main distortion models are implemented:

1. **PlumbBob Distortion**: Standard radial and tangential distortion model used in most cameras
2. **Unified Projection (Fisheye)**: Wide-angle fisheye lens model for simulating fisheye cameras

The distortion is applied via a compute shader for efficient GPU processing.

```mermaid
graph TD
    subgraph "LensDistortion"
        InitDistortion["InitDistortion(parameters, FOV, xi, width, height)"]
        PlumbBobDistort["PlumbBobDistort(cmd, inputTexture, distortedTexture)"]
        UnifiedProjectionDistort["UnifiedProjectionDistort(cmd, inputCubemapTexture, distortedTexture)"]
    end
    
    subgraph "CameraSensorBase"
        CheckDistortion["CheckDistortion()"]
        RenderCamera["RenderCamera()"]
    end
    
    subgraph "LensDistortion.compute"
        PlumbBobKernel["PlumBobDistortion Kernel"]
        UnifiedProjectionKernel["UnifiedProjectionDistortion Kernel"]
    end
    
    CheckDistortion --> InitDistortion
    RenderCamera --> PlumbBobDistort
    RenderCamera --> UnifiedProjectionDistort
    PlumbBobDistort --> PlumbBobKernel
    UnifiedProjectionDistort --> UnifiedProjectionKernel
```

Sources: [Assets/Scripts/Utilities/LensDistortion.cs](), [Assets/Shaders/LensDistortion.compute]()

### Distortion Parameters

The PlumbBob distortion model uses a standard set of distortion parameters that match real-world camera calibration:

- **k1, k2**: Radial distortion coefficients
- **p1, p2**: Tangential distortion coefficients

For fisheye cameras, an additional parameter **Xi** controls the strength of the fisheye effect.

Sources: [Assets/Scripts/Utilities/LensDistortion.cs:54-101](), [Assets/Shaders/LensDistortion.compute:29-74]()

## Data Publishing

Camera sensor data is published to external systems through the Bridge system, which supports various autonomous driving frameworks (ROS, Cyber, ROS2, etc.).

Two types of data are published:

1. **ImageData**: Compressed JPEG image data
   - Topic defined by `Topic` property
   - Includes metadata like timestamp, sequence number, dimensions

2. **CameraInfoData** (optional): Camera calibration information
   - Topic defined by `CameraInfoTopic` property
   - Includes intrinsic matrix parameters and distortion coefficients

The image data is processed asynchronously to minimize performance impact:

1. Camera image is captured and GPU readback is initiated
2. Once readback completes, JPEG compression is performed on a separate thread
3. Compressed data is published to the Bridge
4. Camera calibration data is published if configured

Sources: [Assets/Scripts/Sensors/CameraSensorBase.cs:381-423]()

## Performance Considerations

Camera sensors can be performance-intensive, especially at high resolutions or frequencies. The system includes built-in performance monitoring capabilities:

1. **FPS Calculation**: Tracks actual frame rate versus target
2. **Low FPS Detection**: Reports when performance falls below threshold
3. **Asynchronous Processing**: GPU readback and JPEG compression are performed asynchronously
4. **Resource Pool**: Uses a pool of buffers to minimize allocations

Sources: [Assets/Scripts/Sensors/CameraSensorBase.cs:144-159](), [Assets/Scripts/Sensors/CameraSensorBase.cs:489-531]()

---

# Page: Point Cloud System

# Point Cloud System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Assets/Scripts/Editor/PointCloud/PointCloudRendererEditor.cs](Assets/Scripts/Editor/PointCloud/PointCloudRendererEditor.cs)
- [Assets/Scripts/PointCloud/PointCloudManager.cs](Assets/Scripts/PointCloud/PointCloudManager.cs)
- [Assets/Scripts/PointCloud/PointCloudRenderPass.cs](Assets/Scripts/PointCloud/PointCloudRenderPass.cs)
- [Assets/Scripts/PointCloud/PointCloudRenderer.cs](Assets/Scripts/PointCloud/PointCloudRenderer.cs)
- [Assets/Scripts/PointCloud/PointCloudResources.cs](Assets/Scripts/PointCloud/PointCloudResources.cs)
- [Assets/Scripts/PointCloud/PointCloudShaderIDs.cs](Assets/Scripts/PointCloud/PointCloudShaderIDs.cs)
- [Assets/Scripts/PointCloud/RTUsage.cs](Assets/Scripts/PointCloud/RTUsage.cs)
- [Assets/Scripts/PointCloud/Trees/MeshData.cs](Assets/Scripts/PointCloud/Trees/MeshData.cs)
- [Assets/Scripts/Sensors/LidarSensorBase.cs](Assets/Scripts/Sensors/LidarSensorBase.cs)
- [Assets/Scripts/Utilities/SensorPassRenderer.cs](Assets/Scripts/Utilities/SensorPassRenderer.cs)
- [Assets/Shaders/PointCloudCircles_HDRP.shader](Assets/Shaders/PointCloudCircles_HDRP.shader)
- [Assets/Shaders/PointCloudCompose.shader](Assets/Shaders/PointCloudCompose.shader)
- [Assets/Shaders/PointCloudSolid.compute](Assets/Shaders/PointCloudSolid.compute)
- [Assets/Shaders/PointCloudSolidBlit.shader](Assets/Shaders/PointCloudSolidBlit.shader)
- [Assets/Shaders/PointCloudSolidRender.shader](Assets/Shaders/PointCloudSolidRender.shader)
- [Packages/com.unity.render-pipelines.high-definition/Runtime/RenderPipeline/HDRenderPipeline.SvlExtensions.cs](Packages/com.unity.render-pipelines.high-definition/Runtime/RenderPipeline/HDRenderPipeline.SvlExtensions.cs)

</details>



This document describes the Point Cloud System in the SVL Simulator, which enables efficient rendering and processing of 3D point cloud data. Point clouds are collections of 3D points that represent the surfaces of objects and environments. This system provides high-performance visualization of large point datasets, supports various rendering modes, and integrates closely with LiDAR sensors in the simulator.

For information about LiDAR sensors specifically, see [Sensor System](#4).

## System Overview

The Point Cloud System is a sophisticated rendering pipeline designed to efficiently visualize massive point cloud datasets in real-time. It supports multiple rendering techniques, colorization options, and integrates with the High Definition Render Pipeline (HDRP) in Unity.

```mermaid
graph TD
    subgraph "Point Cloud Core Components"
        PCManager["PointCloudManager"]
        PCRenderer["PointCloudRenderer"]
        PCResources["PointCloudResources"]
        PCRenderPass["PointCloudRenderPass"]
    end
    
    subgraph "Rendering Pipeline Integration"
        HDRP["HDRenderPipeline"]
        CustomPass["CustomPassVolume"]
    end
    
    subgraph "Rendering Resources"
        ComputeShaders["Compute Shaders"]
        Materials["Materials"]
        RTHandles["Render Textures"]
    end
    
    subgraph "Sensor Integration"
        LidarSensor["LidarSensorBase"]
    end
    
    PCManager --> PCRenderer
    PCManager --> PCRenderPass
    PCRenderer --> PCResources
    PCRenderPass --> HDRP
    PCManager --> CustomPass
    
    PCResources --> ComputeShaders
    PCResources --> Materials
    PCResources --> RTHandles
    
    LidarSensor --> PCRenderer
```

Sources:
- [Assets/Scripts/PointCloud/PointCloudManager.cs:10-207]()
- [Assets/Scripts/PointCloud/PointCloudRenderer.cs:16-142]()
- [Assets/Scripts/PointCloud/PointCloudResources.cs:9-192]()
- [Assets/Scripts/PointCloud/PointCloudRenderPass.cs:8-134]()

## Core Components

### PointCloudManager

The `PointCloudManager` serves as the central coordinator for all point cloud rendering in the scene. It:
- Manages all point cloud renderer instances
- Initializes custom pass components for HDRP integration
- Handles initialization and cleanup of system resources
- Provides static methods for LiDAR rendering

```csharp
// PointCloudManager provides access to shared resources and manages renderer registration
public static PointCloudResources Resources { get { ... } }
public static void HandleRendererAdded(PointCloudRenderer renderer) { ... }
public static void HandleRendererRemoved(PointCloudRenderer renderer) { ... }
public static void RenderLidar(...) { ... }
```

### PointCloudRenderer

`PointCloudRenderer` is an abstract base class that provides the core rendering functionality for point clouds. Key features include:
- Multiple rendering modes (Points, Solid, Cones)
- Hidden point removal algorithms
- Shadow rendering support
- Various colorization options
- HDRP integration

```csharp
// Main rendering modes supported by the system
public enum RenderType
{
    Points,  // Renders each point as a simple point
    Solid,   // Renders as a continuous surface using advanced techniques
    Cones    // Renders as cones with perspective
}

// Colorization options
public enum ColorizeType
{
    Colors = 0,           // Use actual point colors
    Intensity = 1,        // Use intensity values
    RainbowIntensity = 2, // Map intensity to rainbow colors
    RainbowHeight = 3,    // Map height to rainbow colors
}
```

### PointCloudResources

The `PointCloudResources` class manages all resources needed by the point cloud system, including:
- Render textures and buffers
- Shader instances and materials
- Compute shader kernels
- Resource allocation and cleanup

```csharp
// Resource types managed by PointCloudResources
public PointCloudPasses Passes { get; }       // Shader passes
public PointCloudKernels Kernels { get; }     // Compute shader kernels
public Material PointsMaterial { get; }       // Points rendering material
public Material CirclesMaterial { get; }      // Circles rendering material
public Material SolidRenderMaterial { get; }  // Solid rendering material
public Material SolidComposeMaterial { get; } // Composition material
public ComputeShader SolidComputeShader { get; } // Compute shader for solid rendering
```

Sources:
- [Assets/Scripts/PointCloud/PointCloudManager.cs:22-35]()
- [Assets/Scripts/PointCloud/PointCloudRenderer.cs:19-63]()
- [Assets/Scripts/PointCloud/PointCloudResources.cs:181-193]()

## Rendering Pipeline

The point cloud rendering process follows a sophisticated pipeline integrated with Unity's HDRP:

```mermaid
sequenceDiagram
    participant PM as PointCloudManager
    participant PR as PointCloudRenderer
    participant PRP as PointCloudRenderPass
    participant HDRP as HDRenderPipeline
    participant PCR as PointCloudResources
    
    PM->>PRP: UpdateRenderers(renderers)
    PRP->>HDRP: Register to pipeline events
    
    Note over HDRP: Rendering begins
    
    HDRP->>PRP: Execute(customPassContext)
    
    alt Unlit Rendering
        PRP->>PR: Render(cmd, camera, rtIds, depthBuffer)
        PR->>PCR: GetRTHandle(RTUsage)
        PR->>PR: RenderAsPoints/RenderAsSolid
    else Lit Rendering (GBuffer)
        HDRP->>PRP: RenderLit(data)
        PRP->>PR: Render(cmd, camera, gBuffer, depthBuffer)
    else Shadow Rendering
        HDRP->>PRP: RenderShadows(cmd, worldTexelSize)
        PRP->>PR: RenderShadows(cmd, worldTexelSize)
    end
    
    PR->>PCR: Use compute shaders/materials
    PR->>HDRP: DrawProcedural or DrawFullScreen
```

When a point cloud is rendered, the process varies depending on the selected rendering mode:

1. **Points/Cones Mode**
   - Uses procedural drawing to render points or cones directly
   - Applies colorization based on selected mode
   - Can use pixel-size or world-size scaling

2. **Solid Mode**
   - Uses compute shaders for complex surface reconstruction
   - Employs multiple passes including setup, sky blending, downsampling
   - Utilizes pull-push algorithm to fill gaps between points
   - Calculates and smooths normals for lighting

3. **Shadow Casting**
   - Specialized rendering path for shadow map generation
   - Adjusts point size and applies bias for shadow quality

Sources:
- [Assets/Scripts/PointCloud/PointCloudRenderPass.cs:35-63]()
- [Assets/Scripts/PointCloud/PointCloudRenderer.cs:261-746]()

## Rendering Modes

The Point Cloud System supports three primary rendering modes, each with specific visual characteristics and performance implications:

### Points Mode

The simplest and most efficient rendering mode, where each point is rendered as a simple dot or square. This mode:
- Has the lowest performance impact
- Maintains accurate point representation
- Can use constant pixel size or distance-based sizing
- Is ideal for visualizing raw point cloud data

### Cones Mode

An extension of Points mode where each point is rendered as a cone projecting from the viewer. This mode:
- Creates a more volumetric appearance
- Helps visualize point cloud density
- Uses the same rendering pipeline as Points mode with a different shader
- Is useful for distance visualization

### Solid Mode

The most sophisticated mode that reconstructs a continuous surface from discrete points. This complex rendering process:

1. Renders points to initial buffers
2. Applies multi-level downsampling to create a mipmap chain
3. Performs hidden point removal to eliminate occluded points
4. Uses pull-push algorithm to fill gaps between points
5. Calculates normal vectors for proper lighting
6. Blends with the scene with optional sky reflection

```mermaid
graph TD
    subgraph "Solid Mode Rendering Pipeline"
        A["Initial Point Render"] --> B["Depth Buffer Setup"]
        B --> C["Multi-Resolution Downsampling"]
        C --> D["Hidden Point Removal"]
        D --> E["Pull-Push Algorithm"]
        E --> F["Normal Calculation (Optional)"]
        F --> G["Normal Smoothing (Optional)"]
        G --> H["Sky/Scene Blending"]
        H --> I["Final Composition"]
    end
```

Sources:
- [Assets/Scripts/PointCloud/PointCloudRenderer.cs:656-689]() - Points/Cones rendering
- [Assets/Scripts/PointCloud/PointCloudRenderer.cs:388-414]() - Solid rendering
- [Assets/Scripts/PointCloud/PointCloudRenderer.cs:425-654]() - Solid rendering core pipeline

## Hidden Point Removal

A critical component for realistic point cloud rendering is hidden point removal (HPR), which ensures that points occluded by other points aren't visible. The system provides two approaches:

### Screen Space HPR

This approach:
- Works by analyzing the point cloud at multiple resolution levels
- Uses a cascaded approach based on distance
- Compares neighboring points to detect occlusions
- Is more accurate but computationally intensive
- Adapts resolution based on distance from camera

```mermaid
graph TD
    SS["Screen Space HPR"] --> DP["Downsample Point Data"]
    DP --> CL["Determine Cascade Level"]
    CL --> NA["Neighbor Analysis"]
    NA --> OR["Occlusion Resolution"]
    OR --> RH["Remove Hidden Points"]
```

### Depth Prepass HPR

This approach:
- Renders points to a depth buffer in a prepass
- Compares actual point depth with the prepass depth
- Removes points that are behind other points
- Is faster but potentially less accurate
- Works better for denser point clouds

```mermaid
graph TD
    DP["Depth Prepass HPR"] --> RD["Render to Depth Buffer"]
    RD --> CD["Compare Depths"]
    CD --> CO["Calculate Offset"]
    CO --> TH["Apply Threshold"]
    TH --> RP["Remove Occluded Points"]
```

Sources:
- [Assets/Scripts/PointCloud/PointCloudRenderer.cs:547-590]() - Hidden point removal implementation
- [Assets/Shaders/PointCloudSolid.compute:328-400]() - Hidden point removal compute shader kernels

## Colorization Options

The Point Cloud System offers multiple colorization methods to visualize point data effectively:

| Mode | Description | Use Case |
|------|-------------|----------|
| Colors | Uses the actual color data stored in each point | Visualizing photorealistic point clouds |
| Intensity | Colors points based on their intensity values using a grayscale | Visualizing LiDAR intensity data |
| RainbowIntensity | Maps intensity values to a rainbow color gradient | Highlighting intensity variations |
| RainbowHeight | Maps height values to a rainbow color gradient | Visualizing elevation data |

The colorization process is implemented in shader code and can be selected through the renderer interface.

Sources:
- [Assets/Scripts/PointCloud/PointCloudRenderer.cs:34-40]() - Colorization type enum
- [Assets/Scripts/PointCloud/PointCloudRenderer.cs:80]() - Colorization property

## Integration with LiDAR Sensors

The Point Cloud System is tightly integrated with the simulator's LiDAR sensors, enabling realistic LiDAR visualization and data generation:

```mermaid
graph TD
    subgraph "LiDAR Sensor Integration"
        L["LidarSensorBase"] --> B["Buffer Creation"]
        B --> RC["Render Camera Setup"]
        RC --> PC["Point Cloud Rendering"]
        PC --> DT["Data Transfer"]
        DT --> TP["Topic Publishing"]
    end
    
    subgraph "Point Cloud System"
        PC --> PCM["PointCloudManager.RenderLidar()"]
        PCM --> PCR["PointCloudRenderer.RenderLidar()"]
        PCR --> CRT["Composition"]
        CRT --> DE["Depth Encoding"]
    end
```

The LiDAR sensor:
1. Creates a specialized camera setup
2. Configures the point cloud rendering system for LiDAR use
3. Rotates the rendering camera to simulate the LiDAR sweep
4. Captures rendered data and converts it to point cloud format
5. Publishes the point cloud data through the bridge system

This integration allows:
- Accurate simulation of LiDAR sensor data
- Visualization of LiDAR data in the simulator
- Point cloud data capture and export
- Integration with autonomous driving stacks

Sources:
- [Assets/Scripts/Sensors/LidarSensorBase.cs:24-547]() - LiDAR sensor implementation
- [Assets/Scripts/PointCloud/PointCloudManager.cs:125-156]() - LiDAR rendering functions
- [Assets/Scripts/PointCloud/PointCloudRenderer.cs:326-356]() - LiDAR-specific rendering

## Resource Management

Point cloud rendering requires careful resource management to maintain performance. The system:

1. **Allocates render textures** with appropriate formats and sizes
2. **Manages compute buffers** for point data
3. **Handles shader instances** and material properties
4. **Releases resources** when no longer needed
5. **Validates resources** to ensure proper configuration

The `PointCloudResources` class manages all these resources centrally, providing:
- Automatic cleanup of unused resources
- Resource sharing between renderers
- Dynamic resolution handling
- Memory optimization

Sources:
- [Assets/Scripts/PointCloud/PointCloudResources.cs:207-273]() - Resource allocation
- [Assets/Scripts/PointCloud/PointCloudResources.cs:292-305]() - Resource cleanup
- [Assets/Scripts/PointCloud/RTUsage.cs:10-21]() - Resource usage types

## Advanced Features

### Temporal Smoothing

The system can use data from previous frames to reduce flickering and provide a more stable visualization, though this feature is temporarily disabled in current versions due to compatibility issues with HDRP's camera-relative rendering.

### Lighting Support

The solid rendering mode can integrate with Unity's lighting system to provide:
- Shadow reception
- Ambient lighting
- Full deferred lighting with normals

### FOV Reprojection

Handles perspective distortion near the edges of the view by rendering a slightly wider field of view and reprojecting it to the final view.

Sources:
- [Assets/Scripts/PointCloud/PointCloudRenderer.cs:173-192]() - Lighting support
- [Assets/Scripts/PointCloud/PointCloudRenderer.cs:136-140]() - Temporal smoothing
- [Assets/Scripts/PointCloud/PointCloudRenderer.cs:131-132]() - FOV reprojection

## Performance Considerations

For optimal performance when working with point clouds:

1. **Choose the appropriate rendering mode**:
   - Points mode for highest performance
   - Solid mode for visual quality at the cost of performance

2. **Adjust point cloud density** based on visualization needs

3. **Use appropriate colorization** for your use case

4. **Configure hidden point removal** based on point cloud characteristics:
   - Screen space for accuracy
   - Depth prepass for performance

5. **Enable shadow casting** only when necessary

Sources:
- [Assets/Scripts/Editor/PointCloud/PointCloudRendererEditor.cs:159-464]() - Configuration options and settings

---

# Page: Ground Truth Sensors

# Ground Truth Sensors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Assets/Scripts/Bridge/Data/Detected3DObject.cs](Assets/Scripts/Bridge/Data/Detected3DObject.cs)
- [Assets/Scripts/Bridge/Data/SignalData.cs](Assets/Scripts/Bridge/Data/SignalData.cs)
- [Assets/Scripts/Sensors/RangeTrigger.cs](Assets/Scripts/Sensors/RangeTrigger.cs)

</details>



## Purpose and Overview

Ground Truth Sensors in the SVL Simulator provide perfect, noise-free information about the simulation environment. Unlike real-world or simulated physical sensors which have limitations like range constraints, occlusion issues, and noise, ground truth sensors deliver exact data about objects, their positions, velocities, and other attributes directly from the simulation engine. This documentation covers the implementation, architecture, and usage of ground truth sensors within the SVL Simulator.

For information about physical sensor simulation (cameras, LiDAR, etc.), see [Camera Sensors](#4.1) and [Point Cloud System](#4.2).

Sources: [Assets/Scripts/Sensors/RangeTrigger.cs:1-31](), [Assets/Scripts/Bridge/Data/Detected3DObject.cs:1-47]()

## Types of Ground Truth Sensors

The SVL Simulator implements several types of ground truth sensors to provide different kinds of perfect information to autonomous driving stacks:

```mermaid
graph TD
    SB["SensorBase"] --> GT["Ground Truth Sensors"]
    GT --> GT2D["GroundTruth2DSensor"]
    GT --> GT3D["GroundTruth3DSensor"]
    GT --> GTS["Ground Truth Signal Sensor"]
    
    GT2D --> |"Provides"| D2D["2D Bounding Boxes, Labels"]
    GT3D --> |"Provides"| D3D["3D Object Data, Velocity, Tracking"]
    GTS --> |"Provides"| DSig["Traffic Signal States, Traffic Signs"]
    
    style SB fill:white,stroke:black
    style GT fill:white,stroke:black
    style GT2D fill:white,stroke:black
    style GT3D fill:white,stroke:black
    style GTS fill:white,stroke:black
    style D2D fill:white,stroke:black
    style D3D fill:white,stroke:black
    style DSig fill:white,stroke:black
```

**Diagram: Ground Truth Sensor Types in SVL Simulator**

- **2D Ground Truth Sensors**: Provide 2D bounding boxes, object labels, and classification scores for objects visible from a specific viewpoint
- **3D Ground Truth Sensors**: Provide complete 3D information about objects in the environment, including position, rotation, scale, velocity, and other dynamic properties
- **Signal Ground Truth Sensors**: Provide information about traffic signals, their states, and traffic signs in the environment

Sources: [Assets/Scripts/Bridge/Data/Detected3DObject.cs:10-47](), [Assets/Scripts/Bridge/Data/SignalData.cs:10-30]()

## Detection Architecture

Ground truth sensors use a specialized detection mechanism based on Unity's physics system to identify and track objects in the simulation environment:

```mermaid
graph TD
    subgraph "Ground Truth Detection"
        RS["RangeTrigger Component"] --> |"OnTriggerStay"| LM["Layer Mask Check\n(GroundTruth Layer)"]
        LM --> |"Pass"| CB["Trigger Callback"]
        CB --> OD["Object Detection"]
        OD --> DD["Data Extraction"]
    end
    
    subgraph "Object Processing"
        DD --> OP["Object Properties\n- Position\n- Rotation\n- Velocity\n- etc."]
        OP --> DS["Data Structures\n- Detected3DObject\n- SignalData"]
    end
    
    subgraph "Data Output"
        DS --> BR["Bridge System"]
        BR --> |"ROS/Cyber/ROS2"| AD["Autonomous Driving Stack"]
    end
    
    style RS fill:white,stroke:black
    style LM fill:white,stroke:black
    style CB fill:white,stroke:black
    style OD fill:white,stroke:black
    style DD fill:white,stroke:black
    style OP fill:white,stroke:black
    style DS fill:white,stroke:black
    style BR fill:white,stroke:black
    style AD fill:white,stroke:black
```

**Diagram: Ground Truth Sensor Detection Flow**

The detection process works as follows:

1. A `RangeTrigger` component is attached to the ground truth sensor's game object, creating a trigger collider
2. The trigger is configured to only detect objects on the "GroundTruth" layer (Layer 17)
3. When an object enters the sensor's range, the `OnTriggerStay` method is called
4. The method checks if the colliding object is on the GroundTruth layer
5. If the check passes, the callback function is invoked to process the detected object
6. The object's properties are extracted and packaged into appropriate data structures
7. These data structures are then sent to the Bridge system for external communication

Sources: [Assets/Scripts/Sensors/RangeTrigger.cs:11-31]()

## Data Structures

Ground truth sensors use specific data structures to represent the detected objects and signals:

### 3D Object Detection Data

```mermaid
classDiagram
    class Detected3DObject {
        +uint Id
        +string Label
        +double Score
        +Vector3 Position
        +Quaternion Rotation
        +Vector3 Scale
        +Vector3 LinearVelocity
        +Vector3 AngularVelocity
        +Vector3 Velocity
        +Vector3 Acceleration
        +GpsData Gps
        +double Heading
        +double TrackingTime
    }
    
    class Detected3DObjectData {
        +string Name
        +string Frame
        +double Time
        +uint Sequence
        +Detected3DObject[] Data
    }
    
    Detected3DObjectData --> Detected3DObject : contains
```

**Diagram: 3D Ground Truth Data Structures**

### Signal Detection Data

```mermaid
classDiagram
    class SignalData {
        +uint SeqId
        +string Id
        +string Label
        +double Score
        +Vector3 Position
        +Quaternion Rotation
        +Vector3 Scale
    }
    
    class SignalDataArray {
        +double Time
        +string Frame
        +uint Sequence
        +SignalData[] Data
    }
    
    SignalDataArray --> SignalData : contains
```

**Diagram: Signal Ground Truth Data Structures**

The data structures include comprehensive information about the detected objects and signals, including:

- **Identification**: IDs, labels, and classification scores
- **Spatial information**: Position, rotation, and scale in 3D space
- **Dynamic properties**: Velocity, acceleration, angular velocity (for 3D objects)
- **Temporal information**: Tracking time, sequence numbers, and timestamps
- **Metadata**: Frame references and other contextual information

Sources: [Assets/Scripts/Bridge/Data/Detected3DObject.cs:12-46](), [Assets/Scripts/Bridge/Data/SignalData.cs:12-29]()

## Integration with Sensor System

Ground truth sensors integrate with the SVL Simulator's sensor framework like other sensors, while having special access to perfect information:

```mermaid
graph TD
    subgraph "Sensor Framework"
        SC["SensorsController"] --> SB["SensorBase"]
        SB --> GT["Ground Truth Sensors"]
    end
    
    subgraph "Ground Truth Access"
        GT --> RTG["RangeTrigger"]
        RTG --> |"Layer Check"| GTL["GroundTruth Layer Objects"]
    end
    
    subgraph "Data Flow"
        GTL --> PRC["Process Objects"]
        PRC --> DS["Data Structures\n- Detected3DObject\n- SignalData"]
        DS --> BRG["Bridge Instance"]
        BRG --> |"Serialization"| ROSB["ROS/Cyber/ROS2 Bridge"]
        ROSB --> |"Topic Publication"| EXT["External Systems"]
    end
    
    style SC fill:white,stroke:black
    style SB fill:white,stroke:black
    style GT fill:white,stroke:black
    style RTG fill:white,stroke:black
    style GTL fill:white,stroke:black
    style PRC fill:white,stroke:black
    style DS fill:white,stroke:black
    style BRG fill:white,stroke:black
    style ROSB fill:white,stroke:black
    style EXT fill:white,stroke:black
```

**Diagram: Ground Truth Integration with Sensor Framework**

Key integration points:
- Ground truth sensors derive from the common `SensorBase` class
- They use a specialized `RangeTrigger` component for detection
- They specifically target objects on the "GroundTruth" layer
- They process detected objects into standardized data structures
- Data is transmitted through the Bridge system like other sensor data

Sources: [Assets/Scripts/Sensors/RangeTrigger.cs:11-31](), [Assets/Scripts/Bridge/Data/Detected3DObject.cs:10-47](), [Assets/Scripts/Bridge/Data/SignalData.cs:10-30]()

## Usage and Configuration

Ground truth sensors can be configured on any agent (vehicle) in the simulator. The typical configuration involves:

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| Type | Sensor type identifier | "GroundTruth2D", "GroundTruth3D" |
| Frame | Coordinate frame name | "ground_truth", "base_link" |
| Topic | Topic name for data publishing | "/ground_truth/objects", "/vision/detection" |
| MaxDistance | Maximum detection range | 100.0 (meters) |
| Frequency | Update frequency | 10 (Hz) |
| DetectionParams | Detection parameters | {"maxDistance": 100.0} |

Ground truth sensors are particularly useful for:

1. **Training perception algorithms**: Providing perfect labels for supervised learning
2. **Evaluation of perception systems**: Comparing actual sensor output against perfect ground truth
3. **Debugging autonomous systems**: Identifying where perception errors occur in the full stack
4. **Providing fallback data**: When testing control systems independently from perception

Sources: [Assets/Scripts/Sensors/RangeTrigger.cs:16-20]()

## Special Considerations

- Ground truth sensors only detect objects on the "GroundTruth" layer (layer 17)
- Objects must have appropriate colliders to be detected
- The simulator places relevant objects (vehicles, pedestrians, traffic signs, etc.) on the GroundTruth layer automatically
- Detection performance is significantly faster than realistic sensor simulation
- Ground truth data bypasses the perception-related challenges of real sensors (occlusion, noise, limited range, etc.)

Sources: [Assets/Scripts/Sensors/RangeTrigger.cs:19-30]()

## Conclusion

Ground truth sensors provide an essential capability for autonomous vehicle development in the SVL Simulator by delivering perfect environmental information. They enable efficient training, evaluation, and debugging of perception systems and autonomous driving stacks without the complexities introduced by physical sensor simulation.

For information about realistic sensor simulation, refer to [Camera Sensors](#4.1) and [Point Cloud System](#4.2).

---

# Page: External Communication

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

# Page: Bridge System

# Bridge System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Assets/Resources/RuntimeSettings.asset](Assets/Resources/RuntimeSettings.asset)
- [Assets/Scripts/Bridge/Data/GpsData.cs](Assets/Scripts/Bridge/Data/GpsData.cs)
- [Assets/Scripts/Bridge/Data/LaneLineData.cs](Assets/Scripts/Bridge/Data/LaneLineData.cs)
- [Assets/Scripts/Bridge/Data/LaneLineData.cs.meta](Assets/Scripts/Bridge/Data/LaneLineData.cs.meta)
- [Assets/Scripts/Bridge/Data/UltrasonicData.cs](Assets/Scripts/Bridge/Data/UltrasonicData.cs)
- [Assets/Scripts/Bridge/Data/UltrasonicData.cs.meta](Assets/Scripts/Bridge/Data/UltrasonicData.cs.meta)
- [Assets/Scripts/Utilities/RuntimeSettings.cs](Assets/Scripts/Utilities/RuntimeSettings.cs)

</details>



## Purpose and Scope

The Bridge System is a core communication framework within the SVL Simulator that enables data exchange between the simulation environment and external autonomous driving software stacks. It acts as a middleware layer that translates simulation data into formats compatible with robotics frameworks such as ROS, ROS2, and Apollo Cyber, allowing autonomous driving algorithms to interact with the simulator as they would with a real vehicle.

For information about the API-based control of the simulator, see [API Manager](#5.2). For distributed simulation capabilities, see [Network Simulation](#5.3).

## System Overview

The Bridge System serves as a translation layer between simulated sensor data and external autonomous driving stacks. It enables bidirectional communication, allowing both the transmission of sensor data from the simulation and the reception of control commands from autonomous driving algorithms.

```mermaid
graph TD
    subgraph "SVL Simulator"
        SensorSystem["SensorsController"]
        
        subgraph "Bridge System"
            BridgeInstance["BridgeInstance"]
            BridgeDataTypes["Bridge Data Types"]
            BridgeFactory["Bridge Factory"]
        end
    end
    
    subgraph "External AD Stacks"
        ROSStack["ROS"]
        ROS2Stack["ROS2"]
        CyberStack["Apollo Cyber RT"]
        CustomStack["Custom Frameworks"]
    end
    
    SensorSystem -->|"Sensor Data"| BridgeInstance
    BridgeInstance -->|"Commands"| SensorSystem
    
    BridgeInstance -->|"Uses"| BridgeDataTypes
    BridgeFactory -->|"Creates"| BridgeInstance
    
    BridgeInstance -->|"Publishes To"| ROSStack
    BridgeInstance -->|"Publishes To"| ROS2Stack
    BridgeInstance -->|"Publishes To"| CyberStack
    BridgeInstance -->|"Publishes To"| CustomStack
    
    ROSStack -->|"Commands"| BridgeInstance
    ROS2Stack -->|"Commands"| BridgeInstance
    CyberStack -->|"Commands"| BridgeInstance
    CustomStack -->|"Commands"| BridgeInstance
```

Sources: 
- [Assets/Scripts/Bridge/Data/GpsData.cs]()
- [Assets/Scripts/Bridge/Data/LaneLineData.cs]()
- [Assets/Scripts/Bridge/Data/UltrasonicData.cs]()

## Bridge Data Types

The Bridge System uses standardized data structures to represent different types of sensor information. These data types serve as the common language between the simulation and external autonomous driving stacks.

### Core Data Structures

Each data type typically includes common fields for identification and synchronization:

- `Name`: Identifier for the sensor or data source
- `Frame`: Reference coordinate frame
- `Time`: Timestamp of the data
- `Sequence`: Sequential counter for tracking data packets

The system supports various sensor data types including:

#### GPS Data

```mermaid
classDiagram
    class GpsData {
        +string Name
        +string Frame
        +double Time
        +uint Sequence
        +bool IgnoreMapOrigin
        +double Latitude
        +double Longitude
        +double Altitude
        +double Northing
        +double Easting
        +double[] PositionCovariance
        +Quaternion Orientation
    }
    
    class GpsOdometryData {
        +string Name
        +string Frame
        +double Time
        +uint Sequence
        +string ChildFrame
        +bool IgnoreMapOrigin
        +double Latitude
        +double Longitude
        +double Altitude
        +double Northing
        +double Easting
        +Quaternion Orientation
        +float ForwardSpeed
        +Vector3 Velocity
        +Vector3 AngularVelocity
        +float WheelAngle
    }
    
    class GpsInsData {
        +string Name
        +string Frame
        +double Time
        +uint Sequence
        +uint Status
        +uint PositionType
    }
```

Sources: [Assets/Scripts/Bridge/Data/GpsData.cs:12-65]()

#### Lane Line Data

```mermaid
classDiagram
    class LaneLinesData {
        +uint Sequence
        +string Frame
        +double Time
        +List~LaneLineData~ lineData
    }
    
    class LaneLineData {
        +float LineWidth
        +LaneLineType Type
        +LaneLinePositionType PositionType
        +LaneLineCubicCurve CurveCameraCoord
    }
    
    class LaneLineCubicCurve {
        +float MinX
        +float MaxX
        +float C0
        +float C1
        +float C2
        +float C3
        +Sample(float x) float
    }
    
    LaneLinesData --> LaneLineData : contains
    LaneLineData --> LaneLineCubicCurve : contains
```

Sources: [Assets/Scripts/Bridge/Data/LaneLineData.cs:8-73]()

#### Ultrasonic Data

Represents distance measurements from ultrasonic sensors:

```mermaid
classDiagram
    class UltrasonicData {
        +string Name
        +string Frame
        +double Time
        +uint Sequence
        +float MinimumDistance
    }
```

Sources: [Assets/Scripts/Bridge/Data/UltrasonicData.cs:10-21]()

## Bridge Connection Flow

The following sequence diagram shows the typical data flow through the Bridge System:

```mermaid
sequenceDiagram
    participant Sensor as "Sensor Component"
    participant Controller as "SensorsController"
    participant Bridge as "BridgeInstance"
    participant Protocol as "Protocol Bridge Implementation"
    participant External as "External AD Stack"
    
    note over Sensor,External: Initialization Phase
    Controller->>Bridge: OnBridgeSetup()
    Bridge->>Protocol: Initialize Protocol
    Protocol->>External: Establish Connection
    
    note over Sensor,External: Runtime Data Flow
    Sensor->>Controller: Capture Sensor Data
    Controller->>Bridge: Publish(sensorData)
    Bridge->>Bridge: Convert to Bridge Data Type
    Bridge->>Protocol: Serialize Data
    Protocol->>External: Send Data Packet
    
    External->>Protocol: Send Command
    Protocol->>Bridge: Deserialize Command
    Bridge->>Controller: Forward Command
    Controller->>Sensor: Apply Command (if applicable)
```

Sources:
- [Assets/Scripts/Bridge/Data/GpsData.cs]()
- [Assets/Scripts/Bridge/Data/LaneLineData.cs]()
- [Assets/Scripts/Bridge/Data/UltrasonicData.cs]()

## Integration with Sensor System

The Bridge System is tightly integrated with the SVL Simulator's Sensor System. Each sensor that needs to communicate with external systems connects to a bridge instance.

```mermaid
graph TD
    subgraph "Vehicle Agent"
        subgraph "Sensors"
            GPS["GPS Sensor"]
            Camera["Camera Sensor"]
            Lidar["Lidar Sensor"]
            Ultrasonic["Ultrasonic Sensor"]
        end
        
        SensorCtrl["SensorsController"]
    end
    
    subgraph "Bridge System"
        BridgeInst["BridgeInstance"]
        subgraph "Protocol Implementations" 
            ROSBridge["ROS Bridge"]
            ROS2Bridge["ROS2 Bridge"]
            CyberBridge["Cyber Bridge"]
        end
    end
    
    GPS -->|"Data"| SensorCtrl
    Camera -->|"Data"| SensorCtrl
    Lidar -->|"Data"| SensorCtrl
    Ultrasonic -->|"Data"| SensorCtrl
    
    SensorCtrl -->|"Setup"| BridgeInst
    SensorCtrl -->|"Publish"| BridgeInst
    
    BridgeInst -->|"Instantiates"| ROSBridge
    BridgeInst -->|"Instantiates"| ROS2Bridge
    BridgeInst -->|"Instantiates"| CyberBridge
```

Sources:
- [Assets/Scripts/Bridge/Data/GpsData.cs]()
- [Assets/Scripts/Bridge/Data/UltrasonicData.cs]()

## Configuration and Runtime Settings

The Bridge System leverages the simulator's runtime settings to manage resources and configurations. These settings are loaded when the simulator initializes.

```mermaid
graph TD
    RunSettings["RuntimeSettings"]
    BridgeSystem["Bridge System"]
    
    RunSettings -->|"Provides Configuration"| BridgeSystem
```

Sources:
- [Assets/Resources/RuntimeSettings.asset:1-30]()
- [Assets/Scripts/Utilities/RuntimeSettings.cs:12-48]()

## Data Flow Architecture

The following diagram illustrates how data flows from the simulation environment through the Bridge System to external autonomous driving stacks:

```mermaid
flowchart LR
    subgraph "Simulation Environment"
        PhysicalSim["Physical Simulation"]
        SensorSim["Sensor Simulation"]
    end
    
    subgraph "Bridge System"
        DataCapture["Data Capture"]
        DataConversion["Data Conversion"]
        BridgeImpl["Bridge Implementation"]
    end
    
    subgraph "External Systems"
        AutonomousStack["Autonomous Driving Stack"]
        VizTools["Visualization Tools"]
        Analytics["Analytics Systems"]
    end
    
    PhysicalSim -->|"Provides World State"| SensorSim
    SensorSim -->|"Raw Sensor Data"| DataCapture
    DataCapture -->|"Simulator Formats"| DataConversion
    DataConversion -->|"Bridge Data Types"| BridgeImpl
    BridgeImpl -->|"Protocol-Specific Format"| AutonomousStack
    BridgeImpl -->|"Protocol-Specific Format"| VizTools
    BridgeImpl -->|"Protocol-Specific Format"| Analytics
    
    AutonomousStack -->|"Control Commands"| BridgeImpl
    BridgeImpl -->|"Deserialized Commands"| PhysicalSim
```

Sources:
- [Assets/Scripts/Bridge/Data/GpsData.cs]()
- [Assets/Scripts/Bridge/Data/LaneLineData.cs]()
- [Assets/Scripts/Bridge/Data/UltrasonicData.cs]()

## Summary

The Bridge System serves as a critical component of the SVL Simulator, enabling real-time bidirectional communication between the simulation environment and external autonomous driving software. By providing a standardized interface for data exchange, it allows for seamless testing and development of autonomous driving algorithms in a simulated environment before deployment to real vehicles.

The system supports various data types representing different sensor information and can integrate with multiple autonomous driving frameworks through protocol-specific bridge implementations.

---

# Page: API Manager

# API Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Assets/Scripts/Api/ApiManager.cs](Assets/Scripts/Api/ApiManager.cs)
- [Assets/Scripts/Api/Commands/Continue.cs](Assets/Scripts/Api/Commands/Continue.cs)
- [Assets/Scripts/Api/Commands/RemoveAgent.cs](Assets/Scripts/Api/Commands/RemoveAgent.cs)
- [Assets/Scripts/Api/Commands/Reset.cs](Assets/Scripts/Api/Commands/Reset.cs)
- [Assets/Scripts/Api/Commands/Run.cs](Assets/Scripts/Api/Commands/Run.cs)

</details>



## Purpose and Scope

The API Manager is a core component of the SVL Simulator that provides a WebSocket interface for external control and monitoring of the simulation. It enables programmatic interaction with the simulator through a set of well-defined commands, allowing users to create, control, and observe simulation scenarios remotely. This document describes the API Manager's architecture, command processing system, event handling, and WebSocket communication protocol.

For information about the Bridge System that enables communication with autonomous driving stacks, see [Bridge System](#5.1). For information about other network capabilities, see [Network Simulation](#5.3).

Sources: [Assets/Scripts/Api/ApiManager.cs:28-657]()

## Architecture Overview

The API Manager acts as an intermediary between external clients and the simulator's internal systems. It listens for WebSocket connections, processes incoming commands, manages the simulation state, and reports events back to connected clients.

```mermaid
graph TD
    subgraph "External Clients"
        Client["External Client"]
    end

    subgraph "API Manager"
        WebSocketServer["WebSocketServer"]
        ApiManager["ApiManager Class"]
        CommandsDict["Commands Dictionary"]
        EventTracking["Event Tracking System"]
        ClientActions["Actions Queue"]
        ApiLock["ApiLockingSemaphore"]
    end

    subgraph "Simulator Systems"
        SimManager["SimulatorManager"]
        AgentManager["AgentManager"]
        NPCManager["NPCManager"]
        MapManager["MapManager"]
        SensorSystem["Sensors"]
    end

    Client -- "WebSocket (JSON)" --> WebSocketServer
    WebSocketServer --> ApiManager
    ApiManager -- "Dispatch" --> CommandsDict
    CommandsDict -- "Execute" --> SimManager
    ApiManager -- "Track" --> EventTracking
    ApiManager -- "Queue" --> ClientActions
    ApiManager -- "Synchronize" --> ApiLock
    
    SimManager -- "Control" --> AgentManager
    SimManager -- "Control" --> NPCManager
    SimManager -- "Control" --> MapManager
    SimManager -- "Control" --> SensorSystem
    
    AgentManager -- "Events" --> EventTracking
    NPCManager -- "Events" --> EventTracking
    
    EventTracking -- "Report" --> ApiManager
    ApiManager -- "JSON Response" --> WebSocketServer
    WebSocketServer -- "WebSocket (JSON)" --> Client
```

Sources: [Assets/Scripts/Api/ApiManager.cs:31-96](), [Assets/Scripts/Api/ApiManager.cs:235-288]()

## Command Processing System

The API Manager uses a command pattern to process requests from clients. Commands are discovered through reflection at initialization and stored in a static dictionary. When a client sends a command, it's queued and executed in the next Update cycle.

### Command Types

- **ICommand**: Basic command interface
- **IDistributedCommand**: Commands that are distributed to all nodes in cluster simulations
- **IDelegatedCommand**: Commands that can be delegated to specific nodes
- **ILockingCommand**: Commands that require exclusive access to the simulator

```mermaid
classDiagram
    class ICommand {
        +string Name
        +Execute(JSONNode args)
    }
    
    class IDistributedCommand {
        +string Name
        +Execute(JSONNode args)
    }
    
    class IDelegatedCommand {
        +string Name
        +Execute(JSONNode args)
        +IPEndPoint TargetNodeEndPoint(JSONNode args)
    }
    
    class ILockingCommand {
        +string Name
        +Execute(JSONNode args)
    }
    
    ICommand <|-- IDistributedCommand
    ICommand <|-- IDelegatedCommand
    ICommand <|-- ILockingCommand
    
    class Reset {
        +string Name
        +Execute(JSONNode args)
    }
    
    class Run {
        +string Name
        +Execute(JSONNode args)
    }
    
    class RemoveAgent {
        +string Name
        +Execute(JSONNode args)
    }
    
    class Continue {
        +string Name
        +Execute(JSONNode args)
    }
    
    IDistributedCommand <|-- Reset
    IDistributedCommand <|-- Run
    IDistributedCommand <|-- RemoveAgent
    ICommand <|-- Continue
```

Sources: [Assets/Scripts/Api/ApiManager.cs:97-107](), [Assets/Scripts/Api/Commands/Reset.cs:13-28](), [Assets/Scripts/Api/Commands/Run.cs:13-47](), [Assets/Scripts/Api/Commands/RemoveAgent.cs:16-56](), [Assets/Scripts/Api/Commands/Continue.cs:13-22]()

### Command Processing Flow

When the API Manager receives a command from a client, it queues the command and processes it in the next Update cycle. The command is executed, and the result or error is sent back to the client.

```mermaid
sequenceDiagram
    participant Client
    participant WebSocket as WebSocketServer
    participant API as ApiManager
    participant Command as ICommand Implementation
    participant Sim as SimulatorManager

    Client->>WebSocket: Send JSON Command
    WebSocket->>API: OnMessage(data)
    API->>API: Parse Command & Arguments
    API->>API: Enqueue ClientAction
    
    Note over API: Update() cycle
    
    API->>API: Dequeue ClientAction
    API->>Command: Execute(arguments)
    
    alt Command is IDelegatedCommand and IsMaster
        API->>API: Determine Target Node
        API->>API: Forward Message to Node
    else Command is IDistributedCommand and IsMaster
        Command->>Sim: Execute Logic
        API->>API: Broadcast Command to Clients
    else Normal Command
        Command->>Sim: Execute Logic
    end
    
    alt Success
        API->>WebSocket: SendResult(data)
    else Error
        API->>WebSocket: SendError(message)
    end
    WebSocket->>Client: Send JSON Response
```

Sources: [Assets/Scripts/Api/ApiManager.cs:492-566](), [Assets/Scripts/Api/ApiManager.cs:142-160]()

## Event System

The API Manager tracks various events that occur during simulation and reports them back to clients. These events include collisions, waypoint reached, stop line crossed, and custom events. When events are detected, they are added to an event queue and sent to the client during the next FixedUpdate cycle.

### Event Types

1. **Collision Events**: When agents collide with other objects
2. **Waypoint Events**: When agents reach waypoints
3. **StopLine Events**: When agents cross stop lines
4. **LaneChange Events**: When agents change lanes
5. **Destination Events**: When agents reach their destinations
6. **Custom Events**: Application-defined events

```mermaid
graph TD
    subgraph "Event Sources"
        AgentCol["Agent Collisions"]
        AgentWP["Agent Waypoints"]
        AgentSL["Agent StopLines"]
        AgentLC["Agent LaneChanges"]
        AgentDest["Agent Destinations"]
        Custom["Custom Events"]
    end
    
    subgraph "API Manager Event System"
        Collisions["Collisions HashSet"]
        Waypoints["Waypoints HashSet"]
        StopLine["StopLine HashSet"]
        LaneChange["LaneChange HashSet"]
        Destinations["Destinations HashSet"]
        EventsList["Events List"]
    end
    
    subgraph "Client Notification"
        FixedUpdate["FixedUpdate Cycle"]
        JSONEvents["JSON Events Array"]
        Response["SendResult with Events"]
    end
    
    AgentCol -- "AddCollision()" --> Collisions
    AgentWP -- "AddWaypointReached()" --> Waypoints
    AgentSL -- "AddStopLine()" --> StopLine
    AgentLC -- "AddLaneChange()" --> LaneChange
    AgentDest -- "AddDestinationReached()" --> Destinations
    Custom -- "AddCustom()" --> EventsList
    
    Collisions --> EventsList
    Waypoints --> EventsList
    StopLine --> EventsList
    LaneChange --> EventsList
    Destinations --> EventsList
    
    EventsList -- "Check in" --> FixedUpdate
    FixedUpdate -- "Convert to" --> JSONEvents
    JSONEvents -- "Send via" --> Response
```

Sources: [Assets/Scripts/Api/ApiManager.cs:350-490](), [Assets/Scripts/Api/ApiManager.cs:570-607]()

## WebSocket Communication

The API Manager uses WebSocketSharp to establish a WebSocket server that listens for client connections. It supports a single active client connection at a time, with additional connection attempts being rejected.

### Connection Management

The API Manager binds to a network interface specified in the configuration (ApiHost) and listens on the configured port (ApiPort). When a client connects, it's assigned a unique ID and becomes the active client for the simulator.

### Message Format

Communication uses JSON messages with the following structure:

#### Command Messages (Client to Server)
```json
{
  "command": "command_name",
  "arguments": { ... }
}
```

#### Result Messages (Server to Client)
```json
{
  "result": { ... }
}
```

#### Error Messages (Server to Client)
```json
{
  "error": "error_message"
}
```

#### Event Messages (Server to Client)
```json
{
  "events": [
    { "type": "collision", "agent": "agent_id", ... },
    { "type": "waypoint_reached", "agent": "agent_id", ... },
    ...
  ]
}
```

Sources: [Assets/Scripts/Api/ApiManager.cs:110-166](), [Assets/Scripts/Api/ApiManager.cs:186-227]()

## Simulation Control

The API Manager provides commands to control the simulation, including starting, stopping, continuing, and resetting the simulation. It tracks the simulation time, frame count, and can impose time limits on simulation runs.

### Time and Frame Management

The API Manager maintains several properties to track the simulation state:

- **CurrentTime**: The total elapsed simulation time
- **CurrentFrame**: The current simulation frame number
- **FrameLimit**: Maximum number of frames to simulate (if set)
- **TimeScale**: The simulation speed multiplier

When a simulation reaches its frame limit or when events are detected, the time scale is set to zero to pause the simulation until the client sends a continue command.

Sources: [Assets/Scripts/Api/ApiManager.cs:48-60](), [Assets/Scripts/Api/ApiManager.cs:570-607](), [Assets/Scripts/Api/Commands/Run.cs:13-47]()

## Distributed Simulation Support

The API Manager supports distributed simulations through the network system. It implements the `IMessageSender` and `IMessageReceiver` interfaces to communicate with other nodes in a cluster.

### Message Types in Distributed Mode

- **Command**: Forwards a command to another node
- **Result**: Returns a command result from a node
- **Error**: Returns an error from a node

```mermaid
graph TD
    subgraph "Master Node"
        MasterAPI["ApiManager"]
        MasterNet["Network.MessagesManager"]
    end
    
    subgraph "Client Node"
        ClientAPI["ApiManager"]
        ClientNet["Network.MessagesManager"]
    end
    
    subgraph "External Client"
        Client["External WebSocket Client"]
    end
    
    Client -- "1. Command" --> MasterAPI
    
    MasterAPI -- "2. Check Command Type" --> MasterAPI
    
    alt IDelegatedCommand
        MasterAPI -- "3a. Forward to Target Node" --> MasterNet
        MasterNet -- "4a. Send Command Message" --> ClientNet
        ClientNet -- "5a. Handle Command" --> ClientAPI
        ClientAPI -- "6a. Send Result/Error" --> ClientNet
        ClientNet -- "7a. Send Result/Error" --> MasterNet
        MasterNet -- "8a. Forward Result/Error" --> MasterAPI
    else IDistributedCommand
        MasterAPI -- "3b. Execute Locally" --> MasterAPI
        MasterAPI -- "4b. Broadcast to All Nodes" --> MasterNet
        MasterNet -- "5b. Send Command Message" --> ClientNet
        ClientNet -- "6b. Execute Command" --> ClientAPI
    else Normal Command
        MasterAPI -- "3c. Execute Locally" --> MasterAPI
    end
    
    MasterAPI -- "9. Send Result/Error" --> Client
```

Sources: [Assets/Scripts/Api/ApiManager.cs:609-655](), [Assets/Scripts/Api/ApiManager.cs:498-536]()

## Locking Mechanism

The API Manager includes a locking mechanism (`ApiLockingSemaphore`) to prevent concurrent command execution when necessary. Commands that implement the `ILockingCommand` interface can request exclusive access to the simulator.

Sources: [Assets/Scripts/Api/ApiManager.cs:96](), [Assets/Scripts/Api/ApiManager.cs:494-500]()

## Key Commands

The API Manager provides several built-in commands for controlling the simulation:

1. **simulator/reset**: Resets the simulation to its initial state
2. **simulator/run**: Starts the simulation with specified time scale and time limit
3. **simulator/continue**: Continues a paused simulation
4. **simulator/agent/remove**: Removes an agent from the simulation

Sources: [Assets/Scripts/Api/Commands/Reset.cs:13-28](), [Assets/Scripts/Api/Commands/Run.cs:13-47](), [Assets/Scripts/Api/Commands/Continue.cs:13-22](), [Assets/Scripts/Api/Commands/RemoveAgent.cs:16-56]()

---

# Page: Network Simulation

# Network Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Assets/Scripts/Managers/AnalysisManager.cs](Assets/Scripts/Managers/AnalysisManager.cs)
- [Assets/Scripts/Network/Client/ClientManager.cs](Assets/Scripts/Network/Client/ClientManager.cs)
- [Assets/Scripts/Network/Core/Components/DistributedComponentWithDeltas.cs](Assets/Scripts/Network/Core/Components/DistributedComponentWithDeltas.cs)
- [Assets/Scripts/Network/Core/Connection/IConnectionManager.cs](Assets/Scripts/Network/Core/Connection/IConnectionManager.cs)
- [Assets/Scripts/Network/Core/Connection/LiteNetLibClient.cs](Assets/Scripts/Network/Core/Connection/LiteNetLibClient.cs)
- [Assets/Scripts/Network/Core/Connection/LiteNetLibServer.cs](Assets/Scripts/Network/Core/Connection/LiteNetLibServer.cs)
- [Assets/Scripts/Network/Core/Identification/SimpleIdManager.cs](Assets/Scripts/Network/Core/Identification/SimpleIdManager.cs)
- [Assets/Scripts/Network/Core/Log.cs](Assets/Scripts/Network/Core/Log.cs)
- [Assets/Scripts/Network/Core/Messaging/Data/ByteCompression.cs](Assets/Scripts/Network/Core/Messaging/Data/ByteCompression.cs)
- [Assets/Scripts/Network/Core/Messaging/Data/BytesStack.cs](Assets/Scripts/Network/Core/Messaging/Data/BytesStack.cs)
- [Assets/Scripts/Network/Core/Messaging/IdsRegister.cs](Assets/Scripts/Network/Core/Messaging/IdsRegister.cs)
- [Assets/Scripts/Network/Core/Messaging/MessagesManager.cs](Assets/Scripts/Network/Core/Messaging/MessagesManager.cs)
- [Assets/Scripts/Network/Core/Tests/Editor/Shared/Messaging/Data/ByteCompressionTests.cs](Assets/Scripts/Network/Core/Tests/Editor/Shared/Messaging/Data/ByteCompressionTests.cs)
- [Assets/Scripts/Network/Core/Tests/Editor/Shared/Messaging/Data/BytesStackTests.cs](Assets/Scripts/Network/Core/Tests/Editor/Shared/Messaging/Data/BytesStackTests.cs)
- [Assets/Scripts/Network/Master/MasterManager.cs](Assets/Scripts/Network/Master/MasterManager.cs)
- [Assets/Scripts/Network/Shared/Commands.cs](Assets/Scripts/Network/Shared/Commands.cs)
- [Assets/Scripts/Network/Shared/SimulationNetwork.cs](Assets/Scripts/Network/Shared/SimulationNetwork.cs)
- [Assets/Scripts/Network/Shared/SimulationState.cs](Assets/Scripts/Network/Shared/SimulationState.cs)

</details>



This document describes the distributed simulation capabilities of the SVL simulator that allow running simulations across multiple machines. The Network Simulation system enables complex scenarios that may be too resource-intensive for a single machine or require coordination between multiple simulation instances.

For information about the Bridge system that allows communication with autonomous driving stacks like ROS, see [Bridge System](#5.1). For information about the API that allows external control of the simulator, see [API Manager](#5.2).

## Architecture Overview

The Network Simulation system follows a master-client architecture where one node acts as the master coordinator while multiple client nodes connect to it. The master node manages the simulation state, distributes tasks, and synchronizes all nodes.

```mermaid
graph TD
    subgraph "Master Node"
        MasterManager["MasterManager"]
        NetServer["LiteNetLibServer"]
        MasterMsgMgr["MessagesManager"]
        MasterObjectsRoot["MasterObjectsRoot"]
        LoadBalancer["NetworkLoadBalancer"]
    end
    
    subgraph "Client Node"
        ClientManager["ClientManager"]
        NetClient["LiteNetLibClient"]
        ClientMsgMgr["MessagesManager"]
        ClientObjectsRoot["ClientObjectsRoot"]
    end
    
    MasterManager --> NetServer
    ClientManager --> NetClient
    NetServer <--> NetClient: "Network Communication"
    
    MasterManager --> MasterMsgMgr
    ClientManager --> ClientMsgMgr
    
    MasterManager --> MasterObjectsRoot
    ClientManager --> ClientObjectsRoot
    
    MasterManager --> LoadBalancer
    
    Loader["Loader"] --> SimNetwork["SimulationNetwork"]
    SimNetwork --> MasterManager: "If master"
    SimNetwork --> ClientManager: "If client"
```

Sources:
- [Assets/Scripts/Network/Shared/SimulationNetwork.cs:28-349]()
- [Assets/Scripts/Network/Master/MasterManager.cs:28-105]()
- [Assets/Scripts/Network/Client/ClientManager.cs:27-58]()

## Simulation States

The simulation progresses through several states during its lifecycle. Both master and client nodes track their state to coordinate the distributed simulation.

```mermaid
stateDiagram-v2
    [*] --> Initial: "Start"
    Initial --> Connecting: "Start Connection"
    Connecting --> Connected: "All Peers Connected"
    Connected --> Ready: "All Nodes Ready"
    Ready --> Loading: "Run Command"
    Loading --> Running: "All Loaded"
    Running --> Stopping: "Stop Command"
    Stopping --> Initial: "Cleanup Complete"
```

States:
- **Initial**: System just created
- **Connecting**: Attempting to establish connections
- **Connected**: Connections established, waiting for ready signal
- **Ready**: All nodes are ready to start simulation
- **Loading**: Loading the simulation
- **Running**: Simulation in progress
- **Stopping**: Simulation being stopped

Sources:
- [Assets/Scripts/Network/Shared/SimulationState.cs:10-21]()
- [Assets/Scripts/Network/Client/ClientManager.cs:57]()
- [Assets/Scripts/Network/Master/MasterManager.cs:93-102]()

## Core Components

### SimulationNetwork

`SimulationNetwork` is the central class that coordinates the distributed simulation. It determines whether the current instance should operate as a master or client based on configuration, and initializes the appropriate manager.

Key responsibilities:
- Determines node type (Master, Client, or NotClusterNode)
- Initializes and manages either MasterManager or ClientManager
- Handles connection and disconnection
- Manages simulation data

```mermaid
classDiagram
    class SimulationNetwork {
        +ClusterNodeType Type
        +bool IsMaster
        +bool IsClient
        +NetworkSettings Settings
        +MasterManager Master
        +ClientManager Client
        +List~IPEndPoint~ LocalAddresses
        +List~IPEndPoint~ MasterAddresses
        +Initialize(simulationId, clusterData, settings)
        +Deinitialize()
        +SetSimulationData(simulationData)
        +InitializeSimulationScene(simulationRoot)
        +StopConnection()
        +BroadcastStopCommand()
    }
    
    class ClusterNodeType {
        <<enumeration>>
        NotClusterNode
        Master
        Client
    }
    
    SimulationNetwork ..> ClusterNodeType
```

Sources:
- [Assets/Scripts/Network/Shared/SimulationNetwork.cs:28-349]()

### MasterManager

`MasterManager` manages the master node of a distributed simulation. It coordinates all client nodes and is responsible for overall simulation control.

Key responsibilities:
- Accepts and manages connections from clients
- Tracks the state of all connected clients
- Coordinates simulation state across all nodes
- Broadcasts simulation commands (run, stop, etc.)
- Load balances tasks across clients

```mermaid
classDiagram
    class MasterManager {
        -SimulationState state
        +MessagesManager MessagesManager
        +NetPacketProcessor PacketsProcessor
        +List~ClientConnection~ Clients
        +NetworkLoadBalancer LoadBalancer
        +event StateChanged
        +event ClientConnected
        +event ClientDisconnected
        +SetSettings(networkSettings)
        +StartConnection(acceptableIdentifiers)
        +StopConnection()
        +InitializeSimulationScene(rootGameObject)
        +TryStartSimulation()
        +TryLoadSimulation()
        +BroadcastStopCommand()
        +RunSimulation()
        +DisconnectFromClients()
    }
    
    class ClientConnection {
        +IPeerManager Peer
        +SimulationState State
    }
    
    MasterManager *-- ClientConnection
    MasterManager --|> IMessageSender
    MasterManager --|> IMessageReceiver
```

Sources:
- [Assets/Scripts/Network/Master/MasterManager.cs:27-521]()

### ClientManager

`ClientManager` manages a client node in a distributed simulation. It connects to the master node and executes commands received from it.

Key responsibilities:
- Connects to the master node
- Processes commands from the master
- Manages local simulation objects
- Reports status back to master
- Synchronizes simulation state with master

```mermaid
classDiagram
    class ClientManager {
        -SimulationState State
        +MessagesManager MessagesManager
        +NetPacketProcessor PacketsProcessor
        +LiteNetLibClient Connection
        +ClientObjectsRoot ObjectsRoot
        +bool IsConnected
        +SetSettings(networkSettings)
        +StartConnection()
        +StopConnection()
        +InitializeSimulationScene(rootGameObject)
        +TryConnectToMaster()
        +SendReadyCommand()
        +SendLoadedCommand()
        +BroadcastStopCommand()
    }
    
    ClientManager --|> IMessageSender
    ClientManager --|> IMessageReceiver
```

Sources:
- [Assets/Scripts/Network/Client/ClientManager.cs:27-496]()

## Connection Management

The network simulation uses the LiteNetLib library for reliable UDP communication. Two main connection managers handle network operations:

### Connection Managers

```mermaid
classDiagram
    class IConnectionManager {
        <<interface>>
        +bool IsServer
        +int Port
        +int Timeout
        +List~string~ AcceptableIdentifiers
        +Dictionary~IPEndPoint, IPeerManager~ ConnectedPeers
        +bool Start(int timeout)
        +void Stop()
        +IPeerManager Connect(IPEndPoint, string)
        +void PoolEvents()
        +void Unicast(IPEndPoint, DistributedMessage)
        +void Broadcast(DistributedMessage)
        +IPeerManager GetConnectedPeerManager(IPEndPoint)
    }
    
    class LiteNetLibServer {
        +const string ApplicationKey
        +bool IsServer
        +int Port
        +int Timeout
        +Start(timeout)
        +Stop()
        +Connect(endPoint, identifier)
        +Unicast(endPoint, message)
        +Broadcast(message)
    }
    
    class LiteNetLibClient {
        +const string ApplicationKey
        +bool IsServer
        +int Port
        +int Timeout
        +int Latency
        +IPeerManager MasterPeer
        +Start(timeout)
        +Stop()
        +Connect(endPoint, identifier)
        +Unicast(endPoint, message)
        +Broadcast(message)
    }
    
    LiteNetLibServer ..|> IConnectionManager
    LiteNetLibClient ..|> IConnectionManager
```

Sources:
- [Assets/Scripts/Network/Core/Connection/IConnectionManager.cs:18-108]()
- [Assets/Scripts/Network/Core/Connection/LiteNetLibServer.cs:24-244]()
- [Assets/Scripts/Network/Core/Connection/LiteNetLibClient.cs:24-298]()

## Messaging System

The messaging system handles communication between distributed nodes. It ensures proper serialization, addressing, and delivery of messages.

### Connection Flow

```mermaid
sequenceDiagram
    participant Master as MasterManager
    participant Client as ClientManager
    
    Note over Master,Client: Connection Phase
    Client->>Master: Connection Request
    Master->>Client: Accept Connection
    
    Note over Master,Client: Preparation Phase
    Client->>Master: Ready Command
    Master->>Client: Run Command
    Client->>Master: Loaded Command
    
    Note over Master,Client: Simulation Execution
    Master->>Client: Environment State Updates
    Master->>Client: Ping Commands
    Client->>Master: Pong Responses
    
    Note over Master,Client: Termination
    Client->>Master: Stop Command
    alt or
        Master->>Client: Stop Command
    end
```

Sources:
- [Assets/Scripts/Network/Client/ClientManager.cs:379-408]()
- [Assets/Scripts/Network/Master/MasterManager.cs:382-437]()

### Messaging Architecture

```mermaid
classDiagram
    class MessagesManager {
        -IdsRegister idsRegister
        -IConnectionManager connectionManager
        -TimeManager timeManager
        +UnicastMessage(endPoint, distributedMessage)
        +BroadcastMessage(distributedMessage)
        +RegisterObject(identifiedObject)
        +UnregisterObject(identifiedObject)
        +RevokeIdentifiers()
    }
    
    class IMessageSender {
        <<interface>>
        +string Key
        +UnicastMessage(endPoint, distributedMessage)
        +BroadcastMessage(distributedMessage)
        +UnicastInitialMessages(endPoint)
    }
    
    class IMessageReceiver {
        <<interface>>
        +string Key
        +ReceiveMessage(sender, distributedMessage)
    }
    
    class IdsRegister {
        -bool assignIds
        -Dictionary idToObjectDictionary
        -Dictionary keyToIdDictionary
        +RegisterObject(newObject)
        +UnregisterObject(unregisteredObject)
        +ResolveId(identifiedObject)
        +ResolveObject(id)
    }
    
    class DistributedMessage {
        +string AddressKey
        +BytesStack Content
        +DistributedMessageType Type
        +IPeerManager Sender
        +DateTime ServerTimestamp
        +Release()
    }
    
    IMessageSender <|-- MasterManager
    IMessageSender <|-- ClientManager
    IMessageReceiver <|-- MasterManager
    IMessageReceiver <|-- ClientManager
    MessagesManager --> IdsRegister
    MessagesManager --> "1" IConnectionManager
    IMessageSender --> DistributedMessage: "uses"
    IMessageReceiver --> DistributedMessage: "receives"
```

Sources:
- [Assets/Scripts/Network/Core/Messaging/MessagesManager.cs:21-359]()
- [Assets/Scripts/Network/Core/Messaging/IdsRegister.cs:24-561]()

## Data Serialization

The system uses highly optimized serialization to minimize bandwidth usage and latency.

### Serialization Components

```mermaid
classDiagram
    class BytesStack {
        -byte[] data
        -int position
        +int Count
        +PushBytes(byte[])
        +PopBytes(bytesCount)
        +PushInt(value, bytesCount)
        +PopInt(bytesCount)
        +PushFloat(value)
        +PopFloat()
        +PushString(value)
        +PopString()
    }
    
    class ByteCompression {
        +static int RequiredBytes(int number)
        +static int CompressFloatToInt(float, min, max, bytesCount)
        +static float DecompressFloatFromInt(int, min, max, bytesCount)
        +static void PushCompressedVector3(BytesStack, vector3, min, max, bytes)
        +static Vector3 PopDecompressedVector3(BytesStack, min, max, bytes)
    }
    
    ByteCompression --> BytesStack: "operates on"
```

Sources:
- [Assets/Scripts/Network/Core/Messaging/Data/BytesStack.cs:20-688]()
- [Assets/Scripts/Network/Core/Messaging/Data/ByteCompression.cs:18-1236]()

## Analysis Data Collection

For distributed simulations, the AnalysisManager collects data from all nodes to generate comprehensive simulation reports.

```mermaid
graph TD
    subgraph "Master Node"
        AM_Master["AnalysisManager"]
        SM_Master["SimulatorManager"]
    end
    
    subgraph "Client Node"
        AM_Client["AnalysisManager"]
        SM_Client["SimulatorManager"]
        Sensors["Sensors"]
    end
    
    AM_Client --> Sensors: "Collects data from"
    AM_Client --> AM_Master: "Sends analysis data"
    AM_Master --> "Analysis Report": "Generates"
    SM_Master --> AM_Master: "Provides simulation data"
    SM_Client --> AM_Client: "Provides simulation data"
```

Sources:
- [Assets/Scripts/Managers/AnalysisManager.cs:29-525]()

## Commands System

Network nodes communicate using command objects that are serialized and transmitted between peers.

| Command | Purpose | Direction |
|---------|---------|-----------|
| Ready | Indicates client is ready to start | Client → Master |
| Loaded | Indicates client has loaded the simulation | Client → Master |
| Run | Instructs client to run the simulation | Master → Client |
| Stop | Instructs to stop the simulation | Bidirectional |
| EnvironmentState | Updates environment parameters | Master → Client |
| Ping | Network health check | Master → Client |
| Pong | Response to ping | Client → Master |

Sources:
- [Assets/Scripts/Network/Shared/Commands.cs:23-61]()
- [Assets/Scripts/Network/Client/ClientManager.cs:379-494]()
- [Assets/Scripts/Network/Master/MasterManager.cs:382-520]()

## Connection Establishment

The connection process between master and clients involves several steps to ensure proper synchronization.

```mermaid
sequenceDiagram
    participant Loader as Loader
    participant SimNet as SimulationNetwork
    participant Master as MasterManager
    participant Client as ClientManager
    
    Loader->>SimNet: Initialize(simulationId, clusterData, settings)
    
    alt Master Node
        SimNet->>Master: Create MasterManager
        SimNet->>Master: SetSettings(settings)
        SimNet->>Master: StartConnection(clientsIdentifiers)
        Master-->>SimNet: State = Connecting
    else Client Node
        SimNet->>Client: Create ClientManager
        SimNet->>Client: SetSettings(settings)
        SimNet->>Client: StartConnection()
        SimNet->>Client: TryConnectToMaster()
        Client-->>SimNet: State = Connecting
        Client->>Master: Connection Request
        Master->>Client: Accept Connection
        Client-->>SimNet: State = Connected
    end
    
    SimNet->>SimNet: SetSimulationData(simulationData)
    
    alt Master Node
        Master-->>SimNet: TryLoadSimulation()
    else Client Node
        Client->>Master: SendReadyCommand()
    end
```

Sources:
- [Assets/Scripts/Network/Shared/SimulationNetwork.cs:140-282]()
- [Assets/Scripts/Network/Client/ClientManager.cs:289-295]()
- [Assets/Scripts/Network/Master/MasterManager.cs:229-241]()

## Error Handling and Timeout Management

The system includes robust error handling for network timeouts and disconnections.

```mermaid
graph TD
    Client["ClientManager"] --> CheckTimeout["CheckInitialTimeout()"]
    CheckTimeout --> |"No connection after timeout"| StopSimulation["Stop simulation"]
    CheckTimeout --> |"Connection established"| Continue["Continue simulation"]
    
    Master["MasterManager"] --> DetectDisconnect["OnClientDisconnected()"]
    DetectDisconnect --> |"Client disconnected"| StopDistributed["Stop distributed simulation"]
```

Sources:
- [Assets/Scripts/Network/Client/ClientManager.cs:342-373]()
- [Assets/Scripts/Network/Master/MasterManager.cs:326-341]()

## Practical Usage

To use the Network Simulation system:

1. Configure the network settings with appropriate connection parameters
2. Define the cluster configuration with master and client node information
3. Initialize the SimulationNetwork on each node with the appropriate simulation ID
4. Start the simulation on the master node, which will automatically coordinate with clients
5. Monitor the simulation progress through state changes

The Network Simulation system automatically handles:
- Connection establishment and maintenance
- Synchronization of simulation state
- Distribution of environment updates
- Collection of analysis data from all nodes
- Graceful termination of the distributed simulation

Sources:
- [Assets/Scripts/Network/Shared/SimulationNetwork.cs:140-208]()
- [Assets/Scripts/Network/Master/MasterManager.cs:443-456]()
- [Assets/Scripts/Network/Client/ClientManager.cs:436-461]()

---

# Page: Asset Management

# Asset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Assets/Scripts/Api/Commands/GetAPIVersion.cs](Assets/Scripts/Api/Commands/GetAPIVersion.cs)
- [Assets/Scripts/Api/Commands/GetAPIVersion.cs.meta](Assets/Scripts/Api/Commands/GetAPIVersion.cs.meta)
- [Assets/Scripts/Controllers/SensorsController.cs](Assets/Scripts/Controllers/SensorsController.cs)
- [Assets/Scripts/Database/Services/ISimulationService.cs](Assets/Scripts/Database/Services/ISimulationService.cs)
- [Assets/Scripts/Database/Services/SimulationService.cs](Assets/Scripts/Database/Services/SimulationService.cs)
- [Assets/Scripts/Editor/Build.cs](Assets/Scripts/Editor/Build.cs)
- [Assets/Scripts/Sensors/Postprocessing/DefaultPostprocessingAttribute.cs](Assets/Scripts/Sensors/Postprocessing/DefaultPostprocessingAttribute.cs)
- [Assets/Scripts/Sensors/Postprocessing/DefaultPostprocessingAttribute.cs.meta](Assets/Scripts/Sensors/Postprocessing/DefaultPostprocessingAttribute.cs.meta)
- [Assets/Scripts/Sensors/SensorBase.cs](Assets/Scripts/Sensors/SensorBase.cs)
- [Assets/Scripts/Utilities/BundleConfig.cs](Assets/Scripts/Utilities/BundleConfig.cs)
- [Assets/Scripts/Utilities/CustomAttributes.cs](Assets/Scripts/Utilities/CustomAttributes.cs)
- [Assets/Scripts/Utilities/Manifest.cs](Assets/Scripts/Utilities/Manifest.cs)
- [Assets/Scripts/Utilities/SensorTypes.cs](Assets/Scripts/Utilities/SensorTypes.cs)
- [Assets/Scripts/Utilities/TaskProgressManager.cs](Assets/Scripts/Utilities/TaskProgressManager.cs)
- [Assets/Scripts/Utilities/TaskProgressManager.cs.meta](Assets/Scripts/Utilities/TaskProgressManager.cs.meta)
- [Assets/Scripts/Web/DownloadManager.cs](Assets/Scripts/Web/DownloadManager.cs)
- [Assets/Scripts/Web/WebUtilities.cs](Assets/Scripts/Web/WebUtilities.cs)

</details>



This document provides a technical overview of the asset management system in the SVL Simulator. The system handles the acquisition, storage, loading, and lifecycle of assets such as vehicles, environments, sensors, and other simulator components. It serves as the foundation for making simulation content available to the runtime environment.

For information about specific asset types, see their respective documentation pages: [Sensor System](#4), [Map System](#3), [Bridge System](#5.1).

## Asset System Architecture

The asset management system consists of several key components that work together to provide assets to the simulator:

```mermaid
graph TD
    subgraph "Asset Management System"
        DownloadMgr["DownloadManager"]
        BundleConfig["BundleConfig"]
        WebUtil["WebUtilities"]
        AssetDB["AssetService/Database"]
        TaskProgress["TaskProgressManager"]
        Manifest["Manifest"]
    end
    
    subgraph "External Resource"
        CloudAPI["Cloud Asset Service"]
    end
    
    subgraph "Local Storage"
        Vehicles["Vehicles/"]
        Environments["Environments/"]
        Sensors["Sensors/"]
        NPCs["NPCs/"]
        Bridges["Bridges/"]
        Others["Other Asset Types"]
    end
    
    subgraph "Simulator Components"
        Loader["Loader"]
        SensorCtrl["SensorsController"]
        SimManager["SimulatorManager"]
    end
    
    CloudAPI --> DownloadMgr
    DownloadMgr --> TaskProgress
    DownloadMgr --> WebUtil
    WebUtil --> Vehicles
    WebUtil --> Environments
    WebUtil --> Sensors
    WebUtil --> NPCs
    WebUtil --> Bridges
    WebUtil --> Others
    BundleConfig --> DownloadMgr
    DownloadMgr --> AssetDB
    
    Loader --> DownloadMgr
    SensorCtrl --> DownloadMgr
    SimManager --> DownloadMgr
```

Sources: [Assets/Scripts/Web/DownloadManager.cs](), [Assets/Scripts/Utilities/BundleConfig.cs](), [Assets/Scripts/Web/WebUtilities.cs](), [Assets/Scripts/Utilities/TaskProgressManager.cs]()

## Asset Types and Bundle Configuration

The SVL Simulator organizes assets into distinct bundle types defined in the `BundleConfig` class:

```mermaid
classDiagram
    class BundleConfig {
        +enum BundleTypes
        +Dictionary~BundleTypes,string~ Versions
        +string ExternalBase
        +string singularOf(BundleTypes)
        +string pluralOf(BundleTypes)
    }
    
    class BundleTypes {
        Vehicle
        Environment
        Sensor
        Controllable
        NPC
        Bridge
        Pedestrian
        API
    }
    
    BundleConfig --> BundleTypes
```

Each asset type has an associated version identifier to ensure compatibility between assets and the simulator:

| Asset Type | Version Identifier |
|------------|-------------------|
| Vehicle | com.svlsimulator.7 |
| Environment | com.svlsimulator.5 |
| Sensor | com.svlsimulator.6 |
| Controllable | com.svlsimulator.3 |
| NPC | com.svlsimulator.3 |
| Bridge | com.svlsimulator.4 |
| Pedestrian | com.svlsimulator.3 |
| API | com.svlsimulator.0 |

Sources: [Assets/Scripts/Utilities/BundleConfig.cs:16-39]()

## Asset Manifest

Each asset bundle contains a manifest that describes its contents. The manifest includes metadata like name, type, GUID, and various parameters depending on the asset type:

```mermaid
classDiagram
    class Manifest {
        +string assetName
        +string assetType
        +string assetGuid
        +string assetFormat
        +double[] mapOrigin
        +double[] baseLink
        +string description
        +string fmuName
        +Dictionary~string,object~ attachments
        +List~SensorParam~ sensorParams
        +string[] bridgeDataTypes
        +string[] supportedBridgeTypes
        +string bridgeType
    }
    
    class SensorParam {
        +string Name
        +string Type
        +object DefaultValue
        +string[] Values
        +float? Min
        +float? Max
        +string Unit
    }
    
    class HdMaps {
        +string apollo50
        +string autoware
        +string lanelet2
        +string opendrive
    }
    
    Manifest --> SensorParam : contains for sensors
    Manifest --> HdMaps : contains for maps
```

Sources: [Assets/Scripts/Utilities/Manifest.cs](), [Assets/Scripts/Utilities/SensorTypes.cs:26-35]()

## Download Manager

The `DownloadManager` is responsible for retrieving assets from remote sources. It exposes a `GetAsset` method that other components use to request assets:

```mermaid
sequenceDiagram
    participant Component as Simulator Component
    participant DM as DownloadManager
    participant AS as AssetService
    participant WU as WebUtilities
    participant Cloud as Cloud Service
    participant TPM as TaskProgressManager
    
    Component->>DM: GetAsset(type, assetGuid)
    DM->>AS: Get(assetGuid)
    
    alt Asset exists locally
        AS-->>DM: AssetModel
        DM-->>Component: AssetModel
    else Asset not found locally
        AS-->>DM: null
        DM->>WU: GenerateLocalPath(assetGuid, type)
        WU-->>DM: localPath
        DM->>DM: Create Download task
        DM->>TPM: AddTask(download)
        DM->>Cloud: Request asset
        loop Until download completes
            Cloud-->>DM: Stream data
            DM->>TPM: Update progress
            TPM-->>Component: Progress callback
        end
        DM->>AS: Add(new AssetModel)
        DM-->>Component: AssetModel
    end
```

The `Download` class implements the `IProgressTask` interface to provide progress tracking for asset downloads:

```csharp
public static Task<AssetModel> GetAsset(BundleConfig.BundleTypes type, string assetGuid, string name = null,
    IProgress<Tuple<string, float>> progressCallback = null)
{
    var assetService = new AssetService();
    var found = assetService.Get(assetGuid);
    if (found != null && File.Exists(found.LocalPath))
    {
        return Task.FromResult(found); // Return existing asset
    }
    
    // Download the asset
    string localPath = WebUtilities.GenerateLocalPath(assetGuid, type);
    Uri uri = new Uri(Config.CloudUrl + "/api/v1/assets/download/bundle/" + assetGuid);
    // ...
}
```

Sources: [Assets/Scripts/Web/DownloadManager.cs:122-204]()

### Download Queue Management

The `DownloadManager` maintains a queue of download tasks and processes them sequentially:

```csharp
static ConcurrentQueue<Download> downloads = new ConcurrentQueue<Download>();
static WebClient client;

static async void ManageDownloads()
{
    while (true)
    {
        if (downloads.TryDequeue(out Download download))
        {
            if (download.valid)
            {
                currentUrl = download.uri.OriginalString;
                await DownloadFile(download);
            }
            else
            {
                download.Cancelled();
            }
        }
        else
        {
            await Task.Delay(1000);
        }
    }
}
```

Sources: [Assets/Scripts/Web/DownloadManager.cs:232-254]()

## Local Asset Storage

Assets are stored locally with paths generated based on their type and GUID:

```csharp
public static string GenerateLocalPath(string assetGuid, BundleConfig.BundleTypes type)
{
    string directoryPath = Path.Combine(Config.PersistentDataPath, BundleConfig.pluralOf(type));
    if (!Directory.Exists(directoryPath))
    {
        Directory.CreateDirectory(directoryPath);
    }

    return Path.Combine(directoryPath, assetGuid);
}
```

This creates a directory structure like:
```
Config.PersistentDataPath/
├── Vehicles/
│   ├── <asset-guid-1>
│   └── <asset-guid-2>
├── Environments/
│   └── <asset-guid-3>
├── Sensors/
│   └── <asset-guid-4>
└── ...
```

Sources: [Assets/Scripts/Web/WebUtilities.cs]()

## Database Integration

The asset manager uses a database to track downloaded assets. Each asset is represented by an `AssetModel` with the following structure:

```csharp
var model = new AssetModel()
{
    AssetGuid = assetGuid,
    Type = typeString,
    Name = name,
    LocalPath = localPath,
    DateAdded = DateTime.UtcNow.ToString()
};
assetService.Add(model);
```

The `AssetService` provides methods to retrieve, add, and manage asset records in the database.

Sources: [Assets/Scripts/Web/DownloadManager.cs:175-187]()

## Asset Building Process

Assets are built using the `Build` class in the editor, which:
1. Creates asset bundles for different platforms (Windows, Linux)
2. Generates a manifest file with asset metadata
3. Includes necessary textures, scripts, and other dependencies
4. Exports additional data like HD map files for environments

Here's a simplified overview of the build process for an asset:

```mermaid
graph TD
    subgraph "Build Process"
        DetectAssets["Detect Assets"]
        PrepareManifest["Prepare Manifest"]
        BuildAssetBundles["Build Asset Bundles"]
        ExportAttachments["Export Attachments"]
        CreateZip["Create ZIP Archive"]
    end
    
    DetectAssets --> PrepareManifest
    PrepareManifest --> BuildAssetBundles
    BuildAssetBundles --> ExportAttachments
    ExportAttachments --> CreateZip
    
    subgraph "Asset Bundle Output"
        MainAsset["Main Asset Bundle"]
        TextureAsset["Texture Asset Bundle"]
        DLLFiles["Script DLLs"]
        ManifestFile["Manifest.json"]
        AttachmentFiles["Attachments"]
    end
    
    BuildAssetBundles --> MainAsset
    BuildAssetBundles --> TextureAsset
    BuildAssetBundles --> DLLFiles
    PrepareManifest --> ManifestFile
    ExportAttachments --> AttachmentFiles
```

Sources: [Assets/Scripts/Editor/Build.cs]()

## Integration with Simulator Components

The Asset Management system integrates with several simulator components:

### Sensor System Integration

The `SensorsController` loads sensor assets as plugins:

```csharp
var dir = Path.Combine(Config.PersistentDataPath, "Sensors");
var vfs = VfsEntry.makeRoot(dir);
Config.CheckDir(vfs.GetChild(item.Plugin.AssetGuid), Config.LoadSensorPlugin);
if (Config.SensorTypeLookup.ContainsKey(item.Plugin.AssetGuid))
{
    prefab = Config.SensorTypeLookup[item.Plugin.AssetGuid]?.gameObject;
}
```

Sources: [Assets/Scripts/Controllers/SensorsController.cs:223-229]()

### Loader Integration

The `Loader` class uses the Asset Management system to load assets for simulation:

```csharp
// Example of loading a map asset
var mapAsset = await DownloadManager.GetAsset(
    BundleConfig.BundleTypes.Environment, 
    mapAssetGuid,
    mapName,
    ProgressCallback
);
```

When sensors are configured, they may reference asset GUIDs that need to be downloaded:

```csharp
// Instantiating sensors that reference assets
private void InstantiateSensors(SensorData[] sensors)
{
    // For each sensor configuration
    foreach (var item in sensors)
    {
        // If the sensor references a plugin asset
        if (item.Plugin?.AssetGuid != null)
        {
            // Get the sensor prefab from the asset system
            prefab = Config.SensorTypeLookup[item.Plugin.AssetGuid]?.gameObject;
        }
        // ...
    }
}
```

Sources: [Assets/Scripts/Controllers/SensorsController.cs:182-268]()

## Asset Loading Flow

The complete flow of an asset from request to usage:

```mermaid
graph TD
    subgraph "Asset Request"
        RequestAsset["Component requests asset"]
        CheckLocal["Check local database"]
    end
    
    subgraph "Asset Acquisition"
        DownloadAsset["Download asset from cloud"]
        StoreLocally["Store in local filesystem"]
        RegisterInDB["Register in database"]
    end
    
    subgraph "Asset Loading"
        LoadAssetBundle["Load asset bundle"]
        InstantiatePrefab["Instantiate prefab/asset"]
        ConfigureComponent["Configure component"]
    end
    
    RequestAsset --> CheckLocal
    
    CheckLocal -->|"Not found"| DownloadAsset
    CheckLocal -->|"Found"| LoadAssetBundle
    
    DownloadAsset --> StoreLocally
    StoreLocally --> RegisterInDB
    RegisterInDB --> LoadAssetBundle
    
    LoadAssetBundle --> InstantiatePrefab
    InstantiatePrefab --> ConfigureComponent
```

Sources: [Assets/Scripts/Web/DownloadManager.cs](), [Assets/Scripts/Controllers/SensorsController.cs]()

## Conclusion

The Asset Management system provides a robust mechanism for handling the various assets required by the SVL Simulator. Through a combination of remote downloads, local storage, database tracking, and integration with other simulator systems, it ensures that the necessary resources are available when needed for simulation.

---

# Page: Asset Bundle System

# Asset Bundle System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Assets/Scripts/Api/Commands/GetAPIVersion.cs](Assets/Scripts/Api/Commands/GetAPIVersion.cs)
- [Assets/Scripts/Api/Commands/GetAPIVersion.cs.meta](Assets/Scripts/Api/Commands/GetAPIVersion.cs.meta)
- [Assets/Scripts/Controllers/SensorsController.cs](Assets/Scripts/Controllers/SensorsController.cs)
- [Assets/Scripts/Editor/Build.cs](Assets/Scripts/Editor/Build.cs)
- [Assets/Scripts/Sensors/Postprocessing/DefaultPostprocessingAttribute.cs](Assets/Scripts/Sensors/Postprocessing/DefaultPostprocessingAttribute.cs)
- [Assets/Scripts/Sensors/Postprocessing/DefaultPostprocessingAttribute.cs.meta](Assets/Scripts/Sensors/Postprocessing/DefaultPostprocessingAttribute.cs.meta)
- [Assets/Scripts/Sensors/SensorBase.cs](Assets/Scripts/Sensors/SensorBase.cs)
- [Assets/Scripts/Utilities/BundleConfig.cs](Assets/Scripts/Utilities/BundleConfig.cs)
- [Assets/Scripts/Utilities/CustomAttributes.cs](Assets/Scripts/Utilities/CustomAttributes.cs)
- [Assets/Scripts/Utilities/Manifest.cs](Assets/Scripts/Utilities/Manifest.cs)
- [Assets/Scripts/Utilities/SensorTypes.cs](Assets/Scripts/Utilities/SensorTypes.cs)

</details>



The Asset Bundle System in SVL Simulator manages how various simulation assets (vehicles, environments, sensors, etc.) are packaged, distributed, and loaded. This system ensures modular component management, allowing developers to extend the simulator with custom assets without modifying the core codebase.

For information about downloading assets from the cloud, see [Download Manager](#6.2). For information about local asset storage, see [Database System](#6.3).

## Asset Bundle Types

SVL Simulator supports various types of asset bundles, each serving different purposes within the simulation:

```mermaid
graph TD
    subgraph "BundleTypes"
        Vehicle["Vehicle Bundles"]
        Environment["Environment Bundles"]
        Sensor["Sensor Bundles"]
        Controllable["Controllable Bundles"]
        NPC["NPC Bundles"]
        Bridge["Bridge Bundles"]
        Pedestrian["Pedestrian Bundles"]
        API["API Bundles"]
    end

    subgraph "Bundle Usage"
        Simulation["Simulation Core"]
        SensorSystem["Sensor System"]
        AgentSystem["Agent System"]
        TrafficSystem["Traffic System"]
    end

    Vehicle --> AgentSystem
    Environment --> Simulation
    Sensor --> SensorSystem
    Controllable --> Simulation
    NPC --> TrafficSystem
    Bridge --> SensorSystem
    Pedestrian --> TrafficSystem
    API --> Simulation
```

Sources: [Assets/Scripts/Utilities/BundleConfig.cs:16-38]()

The bundle types are defined in the `BundleConfig.BundleTypes` enum with corresponding version identifiers stored in the `Versions` dictionary. These version identifiers follow a specific format (e.g., "com.svlsimulator.7" for vehicles) and are used to ensure compatibility between assets and the simulator.

| Bundle Type | Version Identifier | Description |
|-------------|-------------------|-------------|
| Vehicle | com.svlsimulator.7 | Autonomous or manually controlled vehicles |
| Environment | com.svlsimulator.5 | Maps and simulation environments |
| Sensor | com.svlsimulator.6 | Sensor components like cameras, LiDAR, etc. |
| Controllable | com.svlsimulator.3 | Interactive objects within the simulation |
| NPC | com.svlsimulator.3 | Non-player controlled vehicles |
| Bridge | com.svlsimulator.4 | Communication bridges to external systems |
| Pedestrian | com.svlsimulator.3 | Pedestrian characters |
| API | com.svlsimulator.0 | API extensions |

Sources: [Assets/Scripts/Utilities/BundleConfig.cs:28-38]()

## Asset Bundle Structure

Each asset bundle consists of the following components:

1. **Main Asset Bundle** - Contains the primary assets (prefabs, scenes, scripts)
2. **Texture Bundle** - Contains textures used by the assets
3. **Platform-specific Bundles** - Separate bundles for Windows and Linux
4. **Manifest File** - Contains metadata about the bundle

```mermaid
graph TD
    subgraph "Asset Bundle Structure"
        Bundle["Complete Asset Bundle"]
        MainBundle["Main Asset Bundle"]
        TextureBundle["Texture Bundle"]
        ManifestFile["Manifest File"]
        
        subgraph "Platform-specific"
            WindowsBundle["Windows Bundle"]
            LinuxBundle["Linux Bundle"]
        end

        subgraph "Additional Assets"
            GLTFFiles["GLTF Files"]
            ImagesFiles["Preview Images"]
            MapFiles["Map Data Files"]
            AssemblyFiles["Assembly Files (.dll)"]
        end
    end

    Bundle --> MainBundle
    Bundle --> TextureBundle
    Bundle --> ManifestFile
    
    MainBundle --> WindowsBundle
    MainBundle --> LinuxBundle
    
    Bundle --> GLTFFiles
    Bundle --> ImagesFiles
    Bundle --> MapFiles
    Bundle --> AssemblyFiles
```

Sources: [Assets/Scripts/Editor/Build.cs:568-614](), [Assets/Scripts/Utilities/Manifest.cs:1-37]()

### Manifest Structure

The manifest file contains essential metadata about the asset bundle:

```mermaid
classDiagram
    class Manifest {
        +string assetName
        +string assetType
        +string assetGuid
        +string assetFormat
        +double[] mapOrigin
        +double[] baseLink
        +string description
        +string fmuName
        +Dictionary~string,object~ attachments
        +List~SensorParam~ sensorParams
        +string[] bridgeDataTypes
        +string[] supportedBridgeTypes
        +string bridgeType
    }

    class HdMaps {
        +string apollo50
        +string autoware
        +string lanelet2
        +string opendrive
    }

    class SensorParam {
        +string Name
        +string Type
        +object DefaultValue
        +string[] Values
        +float? Min
        +float? Max
        +string Unit
    }
    
    Manifest --> HdMaps : "contains for environments"
    Manifest --> SensorParam : "contains for sensors"
```

Sources: [Assets/Scripts/Utilities/Manifest.cs:13-28](), [Assets/Scripts/Utilities/SensorTypes.cs:26-35]()

## Asset Bundle Building Process

The asset bundle building process is primarily handled in the `Build` class, which takes source assets and packages them into platform-specific bundles with appropriate metadata.

```mermaid
sequenceDiagram
    participant Editor as "Unity Editor"
    participant Builder as "Build Class"
    participant AssetDB as "AssetDatabase"
    participant BuildPipeline as "BuildPipeline"
    participant FileSystem as "File System"
    
    Editor->>Builder: Select assets to build
    Builder->>Builder: Create BundleData instance
    Builder->>Builder: Refresh() to find available assets
    
    loop For each selected asset
        Builder->>Builder: Prepare manifest
        
        alt Environment Bundle
            Builder->>Builder: PrepareSceneManifest()
            Builder->>FileSystem: Export map data (Lanelet2, OpenDRIVE, etc.)
            Builder->>Builder: Render scene preview
        else Vehicle/Sensor Bundle
            Builder->>Builder: PreparePrefabManifest()
            Builder->>FileSystem: Export GLTF
            Builder->>Builder: Render vehicle preview
        end
        
        Builder->>AssetDB: GetDependencies() for textures
        Builder->>Builder: Create asset bundle builds
        
        loop For each platform (Windows, Linux)
            Builder->>BuildPipeline: BuildAssetBundles()
            BuildPipeline->>FileSystem: Write bundle files
        end
        
        Builder->>FileSystem: Write manifest file
        Builder->>FileSystem: Copy additional artifacts
    end
```

Sources: [Assets/Scripts/Editor/Build.cs:454-680]()

Key functions in the build process:

1. `RunBuild` - Orchestrates the entire build process
2. `PrepareSceneManifest` - Prepares manifest for environment bundles
3. `PreparePrefabManifest` - Prepares manifest for prefab-based bundles (vehicles, sensors, etc.)
4. `BuildAssetBundles` - Uses Unity's BuildPipeline to create the actual bundle files

## Asset Bundle Loading

Asset bundles are loaded at runtime through a multi-step process. First, the asset is requested (typically via the Download Manager), then loaded and instantiated.

```mermaid
flowchart TD
    subgraph "Asset Bundle Loading Process"
        A["Request Asset"] --> B["Check Local Cache"]
        B -->|"Not Found"| C["Download Bundle"]
        B -->|"Found"| D["Load Bundle"]
        C --> D
        D --> E["Parse Manifest"]
        E --> F["Instantiate Assets"]
        
        subgraph "Sensor Loading Example"
            G["SensorsController.SetupSensors()"]
            H["InstantiateSensors()"]
            I["CreateSensor()"]
            J["Load from Config.SensorTypeLookup"]
            K["Load from VFS if not in lookup"]
        end
        
        F --> G
        G --> H
        H --> I
        I --> J
        J -->|"Not Found"| K
    end
```

Sources: [Assets/Scripts/Controllers/SensorsController.cs:166-268](), [Assets/Scripts/Controllers/SensorsController.cs:217-245]()

For sensors specifically, the loading process is handled by the `SensorsController` class:

1. `SetupSensors` - Initiates the sensor setup process
2. `InstantiateSensors` - Creates instances of sensors based on configuration
3. `CreateSensor` - Creates a specific sensor instance

When loading sensor bundles, the system first checks if the sensor is already in the `Config.SensorTypeLookup` dictionary. If not, it attempts to load it from the virtual file system:

```
var dir = Path.Combine(Config.PersistentDataPath, "Sensors");
var vfs = VfsEntry.makeRoot(dir);
Config.CheckDir(vfs.GetChild(item.Plugin.AssetGuid), Config.LoadSensorPlugin);
```

Sources: [Assets/Scripts/Controllers/SensorsController.cs:223-225]()

## Asset Bundle Management

### Bundle Identification and Versioning

Each asset bundle is uniquely identified by:

1. `assetName` - Human-readable name
2. `assetGuid` - Unique identifier
3. `assetType` - Type of asset (vehicle, environment, etc.)
4. `assetFormat` - Version identifier from `BundleConfig.Versions`

The version identifiers ensure compatibility between assets and the simulator. When the simulator is updated, incompatible assets can be detected by comparing version identifiers.

Sources: [Assets/Scripts/Utilities/BundleConfig.cs:28-38](), [Assets/Scripts/Api/Commands/GetAPIVersion.cs:13-23]()

### Bundle Dependencies

Asset bundles can have dependencies on other assets, such as:

1. Textures - Stored in separate texture bundles
2. Scripts - Compiled into assemblies (.dll files)
3. External files - Such as GLTF models, map data, etc.

These dependencies are packaged together with the main asset bundle to ensure all required components are available when the asset is loaded.

Sources: [Assets/Scripts/Editor/Build.cs:568-614]()

## Sensor Parameters and Attributes

For sensors loaded through asset bundles, the system supports parameter customization through attributes:

1. `SensorParameter` - Marks a field as a configurable parameter for a sensor
2. `SensorType` - Specifies the type and required components for a sensor
3. `DefaultPostprocessingAttribute` - Provides default postprocessing configuration for camera sensors

These attributes allow sensor bundles to define their configurable parameters and default values, which can be overridden through configuration.

Sources: [Assets/Scripts/Utilities/CustomAttributes.cs:16-226](), [Assets/Scripts/Sensors/Postprocessing/DefaultPostprocessingAttribute.cs:15-59]()

The `SensorTypes` class provides functionality to extract configuration information from sensor bundles:

```csharp
public static SensorConfig GetConfig(object sb)
{
    // Extract parameters from sensor object using reflection
    // ...
    return new SensorConfig()
    {
        Name = sensorType.Name,
        Types = sensorType.RequiredTypes.Select(t => t.ToString()).ToArray(),
        Parameters = parameters,
    };
}
```

Sources: [Assets/Scripts/Utilities/SensorTypes.cs:48-155]()

## Best Practices

When working with asset bundles in SVL Simulator:

1. Always use the correct bundle type for your asset
2. Ensure all dependencies are included in the bundle
3. Use the latest version identifiers to ensure compatibility
4. Provide clear descriptive metadata in the manifest
5. Include preview images and documentation for your assets
6. Test bundles on all supported platforms (Windows, Linux)

For sensor bundles specifically:
1. Use `SensorParameter` attributes to mark configurable fields
2. Provide default values for all parameters
3. Specify required component types in the `SensorType` attribute
4. Implement the `SensorBase` class and override required methods

Sources: [Assets/Scripts/Sensors/SensorBase.cs:18-76]()

---

# Page: Download Manager

# Download Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Assets/Scripts/Database/Services/ISimulationService.cs](Assets/Scripts/Database/Services/ISimulationService.cs)
- [Assets/Scripts/Database/Services/SimulationService.cs](Assets/Scripts/Database/Services/SimulationService.cs)
- [Assets/Scripts/Utilities/TaskProgressManager.cs](Assets/Scripts/Utilities/TaskProgressManager.cs)
- [Assets/Scripts/Utilities/TaskProgressManager.cs.meta](Assets/Scripts/Utilities/TaskProgressManager.cs.meta)
- [Assets/Scripts/Web/DownloadManager.cs](Assets/Scripts/Web/DownloadManager.cs)
- [Assets/Scripts/Web/WebUtilities.cs](Assets/Scripts/Web/WebUtilities.cs)

</details>



The Download Manager is a critical component in the SVL Simulator's asset management system, responsible for downloading simulation assets such as vehicles, maps, sensors, and environments from cloud servers. It integrates with the Asset Bundle System ([6.1](#6.1)) and the Database System ([6.3](#6.3)) to ensure that required assets are available for simulations.

## Purpose and Scope

This document explains the Download Manager's architecture, operation, and integration with other subsystems. The Download Manager provides:

- Asynchronous downloading of simulation assets
- Progress tracking and reporting
- Automatic registration of downloaded assets in the local database
- Checking for existing local assets before downloading
- Support for cancelling ongoing downloads

For information about asset bundles and how they're loaded after downloading, see [Asset Bundle System](#6.1). For details on how downloaded assets are stored in the database, see [Database System](#6.3).

## Architecture Overview

The Download Manager is implemented as a static class in the `Simulator.Web` namespace that manages a queue of download tasks, processes them sequentially, and reports progress to the UI.

**Download Manager Architecture**
```mermaid
flowchart TD
    subgraph "Client Code"
        Client["Loader or API Manager"]
    end
    
    subgraph "DownloadManager"
        GetAsset["GetAsset()"]
        Download["Download Class (IProgressTask)"]
        Queue["downloads: ConcurrentQueue<Download>"]
        ManageDownloads["ManageDownloads() loop"]
    end
    
    subgraph "Dependencies"
        AssetSvc["AssetService"]
        WebCli["WebClient"]
        TaskMgr["TaskProgressManager"]
        WebUtil["WebUtilities"]
    end
    
    Client -->|"1. Requests asset"| GetAsset
    GetAsset -->|"2. Checks if exists"| AssetSvc
    GetAsset -->|"3. Creates"| Download
    GetAsset -->|"4. Gets path"| WebUtil
    GetAsset -->|"5. Enqueues"| Queue
    Download -->|"6. Reports progress"| TaskMgr
    Queue -->|"7. Processes"| ManageDownloads
    ManageDownloads -->|"8. Downloads"| WebCli
    WebCli -->|"9. Completes"| Download
    Download -->|"10. Saves"| AssetSvc
```

Sources: [Assets/Scripts/Web/DownloadManager.cs]()

## Key Components

### Download Class

The Download Manager contains an inner class called `Download` that implements the `IProgressTask` interface:

```mermaid
classDiagram
    class IProgressTask {
        <<interface>>
        +OnUpdated: event Action<IProgressTask>
        +OnCompleted: event Action<IProgressTask, bool, Exception>
        +Progress: float
        +Description: string
    }
    
    class Download {
        +uri: Uri
        +path: string
        +valid: bool
        +ExpectedBytes: long
        +BytesReceived: long
        +Progress: float
        +Description: string
        +OnUpdated: event
        +OnCompleted: event
        +Update(sender, args): void
        +Completed(sender, args): void
        +Cancelled(): void
    }
    
    IProgressTask <|-- Download
```

The `Download` class:
- Tracks download progress (bytes received vs. expected)
- Provides progress updates through events
- Signals completion or failure
- Contains information about the download location

Sources: [Assets/Scripts/Web/DownloadManager.cs:24-92]()

### Download Queue and Management

The Download Manager maintains a concurrent queue of download tasks and processes them sequentially:

```csharp
static ConcurrentQueue<Download> downloads = new ConcurrentQueue<Download>();
```

The `ManageDownloads()` method runs as a continuous background task, processing the download queue one item at a time:

```csharp
static async void ManageDownloads()
{
    initialized = true;
    while (true)
    {
        if (downloads.TryDequeue(out Download download))
        {
            if (download.valid)
            {
                currentUrl = download.uri.OriginalString;
                await DownloadFile(download);
            }
            else
            {
                download.Cancelled();
            }
        }
        else
        {
            await Task.Delay(1000);
        }
    }
}
```

Sources: [Assets/Scripts/Web/DownloadManager.cs:93-100](), [Assets/Scripts/Web/DownloadManager.cs:232-254]()

### WebClient Configuration

The Download Manager uses a `WebClient` for performing HTTP downloads:

```csharp
private static void Init()
{
    if (initialized)
    {
        return;
    }

    client = new WebClient();
    client.Headers.Add("SimId", Config.SimID);
    // Initialize proxy here
    if (!string.IsNullOrEmpty(Config.CloudProxy))
    {
        proxy = new WebProxy(new Uri(Config.CloudProxy));
        client.Proxy = proxy;
    }

    ManageDownloads();
}
```

The WebClient is configured with:
- The simulator's ID in the request headers
- Proxy settings if specified in the configuration

Sources: [Assets/Scripts/Web/DownloadManager.cs:103-120]()

## Main Workflows

### Asset Download Process

**Download Process Sequence**
```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant DM as "DownloadManager.GetAsset()"
    participant AS as "AssetService.Get()"
    participant WU as "WebUtilities.GenerateLocalPath()"
    participant DL as "Download class"
    participant TPM as "TaskProgressManager.AddTask()"
    participant WC as "WebClient.DownloadFileTaskAsync()"
    
    Client->>DM: GetAsset(type, assetGuid, name)
    DM->>AS: Get(assetGuid)
    
    alt Asset exists locally
        AS-->>DM: AssetModel (found)
        DM-->>Client: AssetModel
    else Asset needs download
        AS-->>DM: null (not found)
        DM->>WU: GenerateLocalPath(assetGuid, type)
        WU-->>DM: localPath
        DM->>DL: new Download(uri, localPath, name)
        DM->>TPM: AddTask(download)
        DM->>DM: downloads.Enqueue(download)
        
        note over DM: ManageDownloads() processes queue
        DM->>WC: DownloadFileTaskAsync(uri, path)
        WC-->>DL: DownloadProgressChanged events
        DL-->>TPM: OnUpdated events
        WC-->>DL: DownloadFileCompleted event
        DL->>DM: OnCompleted event
        DM->>AS: Add(new AssetModel())
        DM-->>Client: AssetModel
    end
```

The workflow for downloading an asset using the `GetAsset` method:

1. Check if the asset already exists locally using `AssetService.Get(assetGuid)`
2. If found and file exists, return the asset model immediately
3. If not found or file missing:
   - Generate a local path for the asset using `WebUtilities.GenerateLocalPath()`
   - Create a download URI pointing to the cloud asset server
   - Create a new `Download` task and add it to the queue
   - Register the task with `TaskProgressManager` for progress tracking
   - When download completes, register the asset in the database

Sources: [Assets/Scripts/Web/DownloadManager.cs:130-204]()

### Stopping Downloads

The Download Manager provides methods to stop ongoing or queued downloads:

```csharp
public static void StopAssetDownload(string assetGuid)
{
    var uri = new Uri(Config.CloudUrl + "/api/v1/assets/download/bundle/" + assetGuid);
    StopDownload(uri.OriginalString);
}

public static void StopDownload(string url)
{
    if (url == currentUrl)
    {
        cancelled = true;
        client.CancelAsync();
    }
    else
    {
        Download download = downloads.FirstOrDefault(d => d.uri.OriginalString == url);
        if (download == null)
        {
            Debug.LogWarning($"Cannot remove download from download queue: {url} is not in the download queue.");
            return;
        }

        download.valid = false;
    }
}
```

If the download is currently in progress, it calls `CancelAsync()` on the WebClient. If the download is still in the queue, it marks it as invalid so it will be skipped when processed.

Sources: [Assets/Scripts/Web/DownloadManager.cs:206-230]()

## Integration with Other Systems

### Asset Service

The Download Manager uses the `AssetService` (part of the Database System) to:

1. Check if assets already exist locally before downloading
2. Register newly downloaded assets in the database

```csharp
var assetService = new AssetService();
var found = assetService.Get(assetGuid);
if (found != null && File.Exists(found.LocalPath))
{
    return Task.FromResult(found);
}
```

When a download completes successfully, a new `AssetModel` is created and added to the database:

```csharp
var model = new AssetModel()
{
    AssetGuid = assetGuid,
    Type = typeString,
    Name = name,
    LocalPath = localPath,
    DateAdded = DateTime.UtcNow.ToString()
};
assetService.Add(model);
```

Sources: [Assets/Scripts/Web/DownloadManager.cs:134-149](), [Assets/Scripts/Web/DownloadManager.cs:175-188]()

### Task Progress Manager

The Download Manager integrates with the `TaskProgressManager` to report download progress and completion:

```csharp
TaskProgressManager.Instance.AddTask(download);
```

The `Download` class reports progress through the `IProgressTask` interface, which allows the UI to display progress bars and status updates.

Sources: [Assets/Scripts/Web/DownloadManager.cs:202](), [Assets/Scripts/Utilities/TaskProgressManager.cs:31-38]()

### WebUtilities

The Download Manager uses the `WebUtilities` class to generate local paths for downloaded assets:

```csharp
string localPath = WebUtilities.GenerateLocalPath(assetGuid, type);
```

The `GenerateLocalPath` method creates a directory structure based on asset type and ensures the directories exist before downloading.

Sources: [Assets/Scripts/Web/DownloadManager.cs:155](), [Assets/Scripts/Web/WebUtilities.cs:16-26]()

## Technical Details

### Download Progress Rate Limiting

To prevent excessive UI updates, the Download Manager implements a rate limit for progress updates:

```csharp
public const float rateLimit = 0.5f; // in seconds
```

Progress updates are throttled to no more than once every 0.5 seconds, which helps reduce UI overhead while still providing responsive feedback.

Sources: [Assets/Scripts/Web/DownloadManager.cs:26](), [Assets/Scripts/Web/DownloadManager.cs:79-91]()

### Download Validation

The Download Manager performs validation on download responses to ensure they are of the expected content type:

```csharp
static void ValidateDownloadPreflight(object sender, DownloadProgressChangedEventArgs args)
{
    if (!(client.ResponseHeaders["content-type"].StartsWith("application") || client.ResponseHeaders["content-type"].StartsWith("binary")))
    {
        StopDownload(currentUrl);
        Debug.LogError($"Failed to download: Content-Type {client.ResponseHeaders["content-type"]} not supported.");
    }

    client.DownloadProgressChanged -= ValidateDownloadPreflight;
}
```

This helps prevent unwanted files or error responses from being saved as assets.

Sources: [Assets/Scripts/Web/DownloadManager.cs:286-295]()

## Summary

The Download Manager is a fundamental part of the SVL Simulator's asset management system. It handles the downloading of simulation assets, integration with the local database, and progress reporting to the UI. Its design allows for asynchronous downloading with proper progress tracking and error handling.

The system is designed to work seamlessly with the Asset Bundle System ([6.1](#6.1)) and Database System ([6.3](#6.3)), forming a complete asset pipeline from cloud storage to in-simulation use.

---

# Page: Database System

# Database System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Assets/Resources/Database/simulator.txt](Assets/Resources/Database/simulator.txt)
- [Assets/Resources/Database/simulator.txt.meta](Assets/Resources/Database/simulator.txt.meta)
- [Assets/Scripts/Database/DatabaseManager.cs](Assets/Scripts/Database/DatabaseManager.cs)
- [Assets/Scripts/Database/Models/DatabaseModels.cs](Assets/Scripts/Database/Models/DatabaseModels.cs)
- [Assets/Scripts/Sensors/DefaultSensors.cs](Assets/Scripts/Sensors/DefaultSensors.cs)

</details>



The Database System in the SVL Simulator provides persistent storage for simulation data, asset metadata, and client settings. It manages the storage, retrieval, and versioning of data required by various components of the simulator. This document describes the database architecture, schema, and operations within the SVL Simulator.

For information about how assets are downloaded, see [Download Manager](#6.2). For details on how assets are loaded and used at runtime, see [Asset Bundle System](#6.1).

## Database Architecture

The Database System uses SQLite as its underlying storage engine with PetaPoco as an Object-Relational Mapper (ORM) to provide a convenient interface between C# objects and database tables.

```mermaid
graph TD
    subgraph "Application Layer"
        App["Simulator Components"]
    end
    
    subgraph "Database Layer"
        DbMgr["DatabaseManager"]
        Models["Database Models"]
        PetaPoco["PetaPoco ORM"]
        SQLite["SQLite Provider"]
    end
    
    subgraph "Storage Layer"
        MainDB[("data.db")]
        BackupDB[("backup.db")]
        Patches["Database Patches"]
    end
    
    App --> DbMgr
    DbMgr --> Models
    DbMgr --> PetaPoco
    PetaPoco --> SQLite
    SQLite --> MainDB
    DbMgr --> BackupDB
    DbMgr --> Patches
```

Sources: [Assets/Scripts/Database/DatabaseManager.cs:1-189]()

## Database Schema

The database consists of three primary tables that store different aspects of simulation data:

```mermaid
erDiagram
    ASSETS {
        string assetGuid PK
        string type
        string name
        string localPath
        string dateAdded
    }
    
    CLIENT_SETTINGS {
        int id PK
        string simid FK
        boolean onlineStatus
    }
    
    SIMULATIONS {
        string simid PK
        string simData
    }
    
    CLIENT_SETTINGS ||--o{ SIMULATIONS : "references"
```

Sources: [Assets/Resources/Database/simulator.txt:1-34](), [Assets/Scripts/Database/Models/DatabaseModels.cs:1-41]()

### Table Definitions

| Table | Purpose | Key Fields |
|-------|---------|------------|
| assets | Stores metadata about simulator assets (vehicles, maps, sensors, etc.) | assetGuid (PK), type, localPath |
| clientSettings | Stores client configuration and connection status | id (PK), simid, onlineStatus |
| simulations | Stores simulation configurations as JSON data | simid (PK), simData |

Sources: [Assets/Resources/Database/simulator.txt:8-28]()

## Database Manager

The `DatabaseManager` class is the central component that handles all database operations. It provides methods for initialization, connection management, and database versioning.

### Key Responsibilities

1. **Database Initialization** - Creates and initializes the database when the simulator starts
2. **Connection Management** - Provides methods to open and access the database
3. **Backup & Recovery** - Maintains a backup copy of the database and handles recovery
4. **Schema Versioning** - Applies patches to update the database schema as needed

Sources: [Assets/Scripts/Database/DatabaseManager.cs:16-188]()

### Initialization Flow

The database initialization process includes database creation, recovery from backup if needed, and schema patching:

```mermaid
sequenceDiagram
    participant App as Simulator
    participant DM as DatabaseManager
    participant DB as "data.db"
    participant Backup as "backup.db"
    participant Resources as "Resources"
    
    App->>DM: Init()
    DM->>DM: GetConnectionString()
    DM->>DM: GetConfig()
    DM->>DB: Open Connection
    
    alt Connection Success
        DB-->>DM: Connection Open
    else Connection Failure
        DB-->>DM: SqliteException
        DM->>Backup: Copy to data.db
        DM->>DB: Try Open Again
        
        alt Backup Recovery Success
            DB-->>DM: Connection Open
        else Backup Also Corrupted
            DM->>DB: Delete Database
            DM->>Backup: Delete Backup
            DM->>DB: Create New Database
        end
    end
    
    DM->>DM: CheckForPatches()
    DM->>DB: PRAGMA user_version
    DB-->>DM: Current Version
    
    loop For Each Available Patch
        DM->>Resources: Load Patch
        Resources-->>DM: Patch SQL
        DM->>DB: Execute Patch
    end
    
    DM->>DB: Update user_version
    DM->>Backup: Create Backup Copy
```

Sources: [Assets/Scripts/Database/DatabaseManager.cs:62-96](), [Assets/Scripts/Database/DatabaseManager.cs:98-168]()

## Database Models

The database system uses model classes that map directly to database tables through the PetaPoco ORM. These models define the structure of the data stored in each table.

### Asset Model

The `AssetModel` class represents various assets used in the simulator, such as vehicles, maps, and environments.

```csharp
[TableName("assets")]
[PrimaryKey("AssetGuid", AutoIncrement = false)]
public class AssetModel
{
    public string AssetGuid { get; set; }
    public string Type { get; set; }
    public string Name { get; set; }
    public string LocalPath { get; set; }
    public string DateAdded { get; set; }
}
```

### Client Settings Model

The `ClientSettings` class stores configuration information for the simulator client.

```csharp
[TableName("clientSettings")]
[PrimaryKey("id")]
public class ClientSettings
{
    public int id { get; set; }
    public string simid { get; set; }
    public bool onlineStatus { get; set; }
}
```

### Simulation Model

The `Simulation` class stores simulation configurations as JSON strings.

```csharp
[TableName("simulations")]
[PrimaryKey("simid", AutoIncrement = false)]
public class Simulation
{
    public string simid { get; set; }
    public string simData { get; set; }
}
```

Sources: [Assets/Scripts/Database/Models/DatabaseModels.cs:11-40]()

## Database Versioning and Patching

The Database System includes a versioning mechanism that allows schema evolution over time. This is implemented using SQLite's `PRAGMA user_version` to track the current schema version.

### Patching Process

1. The system stores the current database version in the SQLite `user_version` pragma
2. During initialization, it checks for available patches in the Resources folder
3. It applies any patches with version numbers higher than the current database version
4. After applying all patches, it updates the `user_version` pragma

This approach ensures that databases are automatically upgraded when a new version of the simulator is installed.

```mermaid
graph TD
    subgraph "Patching System"
        CP["CheckForPatches()"]
        GV["Get Current Version"]
        LP["Load Patches"]
        AP["Apply Patches"]
        UV["Update Version"]
    end
    
    CP --> GV
    GV --> LP
    LP --> AP
    AP --> UV
    
    subgraph "Resources"
        P1["Patch 1"]
        P2["Patch 2"]
        PN["Patch N"]
    end
    
    LP --> P1
    LP --> P2
    LP --> PN
```

Sources: [Assets/Scripts/Database/DatabaseManager.cs:98-168]()

## Backup and Recovery

The Database System implements a simple backup and recovery mechanism to protect against database corruption:

1. After successful initialization, the system creates a backup of the database file
2. If the main database file becomes corrupted, the system attempts to restore from the backup
3. If both the main database and backup are corrupted, the system creates a new empty database

This approach provides basic protection against data loss while keeping the implementation simple.

Sources: [Assets/Scripts/Database/DatabaseManager.cs:62-96]()

## Database Usage

The database is used throughout the simulator to store various types of data:

1. **Asset Management** - Storing metadata about downloaded assets like maps, vehicles, and environments
2. **Simulation Configuration** - Storing and retrieving simulation settings
3. **Client Settings** - Storing client configuration and status

To access the database, components use the `DatabaseManager.Open()` method which returns a database connection that can be used to query or modify data.

```csharp
using (var db = DatabaseManager.Open())
{
    // Query or modify database
    var assets = db.Query<AssetModel>("WHERE Type = @0", "Vehicle");
}
```

Sources: [Assets/Scripts/Database/DatabaseManager.cs:22-25]()

## Integration with Other Systems

The Database System interacts with several other systems in the simulator:

1. **Download Manager** - Uses the database to store metadata about downloaded assets
2. **Asset Bundle System** - Retrieves asset information from the database to load assets
3. **Simulator Core** - Stores and retrieves simulation configurations

Sources: [Assets/Scripts/Database/DatabaseManager.cs:1-189](), [Assets/Scripts/Database/Models/DatabaseModels.cs:1-41]()

---

# Page: Development and Deployment

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Assets/Scripts/Database/Providers/UnityDatabaseProvider.cs](Assets/Scripts/Database/Providers/UnityDatabaseProvider.cs)
- [Assets/Scripts/Editor/Apollo.cs](Assets/Scripts/Editor/Apollo.cs)
- [Assets/Scripts/Editor/Autoware.cs](Assets/Scripts/Editor/Autoware.cs)
- [Assets/Scripts/Editor/Autoware.cs.meta](Assets/Scripts/Editor/Autoware.cs.meta)
- [Assets/Scripts/Editor/AutowareMapTool.cs](Assets/Scripts/Editor/AutowareMapTool.cs)
- [Assets/Scripts/Editor/AutowareMapTool.cs.meta](Assets/Scripts/Editor/AutowareMapTool.cs.meta)
- [Assets/Scripts/Editor/Check.cs](Assets/Scripts/Editor/Check.cs)
- [Assets/Scripts/Editor/OpenDriveMapExporter.cs.meta](Assets/Scripts/Editor/OpenDriveMapExporter.cs.meta)
- [Assets/Scripts/Editor/PointCloudExport.cs.meta](Assets/Scripts/Editor/PointCloudExport.cs.meta)
- [Assets/Scripts/Editor/SimulatorManagerEditor.cs](Assets/Scripts/Editor/SimulatorManagerEditor.cs)
- [Assets/Scripts/Editor/SpatialIndex.cs](Assets/Scripts/Editor/SpatialIndex.cs)
- [Assets/Scripts/Editor/SpatialIndex.cs.meta](Assets/Scripts/Editor/SpatialIndex.cs.meta)
- [Assets/Scripts/Map/MapAnnotationTool.cs](Assets/Scripts/Map/MapAnnotationTool.cs)
- [Jenkins/Dockerfile](Jenkins/Dockerfile)
- [Jenkins/Jenkinsfile](Jenkins/Jenkinsfile)
- [Jenkins/Jenkinsfile-Bundles](Jenkins/Jenkinsfile-Bundles)
- [Jenkins/Jenkinsfile-Bundles-Release](Jenkins/Jenkinsfile-Bundles-Release)
- [Jenkins/Jenkinsfile-Release](Jenkins/Jenkinsfile-Release)
- [Jenkins/README.md](Jenkins/README.md)
- [Jenkins/build-bundles.sh](Jenkins/build-bundles.sh)
- [Jenkins/build-simulator.sh](Jenkins/build-simulator.sh)
- [Jenkins/docker-compose.yml](Jenkins/docker-compose.yml)
- [Jenkins/upload-bundles-wise.sh](Jenkins/upload-bundles-wise.sh)
- [Jenkins/upload-bundles.sh](Jenkins/upload-bundles.sh)
- [config.yml.template](config.yml.template)

</details>



This document describes the development and deployment infrastructure used for building, testing, and releasing the SVL Simulator. It covers the CI/CD pipeline architecture, build processes for different platforms, quality assurance procedures, and deployment workflows. For information about specific asset management systems, see [Asset Management](#6).

## CI/CD Pipeline Architecture

The SVL Simulator uses Jenkins for continuous integration and deployment, with Docker containers to ensure consistent build environments. The pipeline automates building, testing, and deploying the simulator across multiple platforms.

### Workflow Overview

```mermaid
flowchart TD
    subgraph "Source Control"
        Git["Git Repository"]
    end

    subgraph "Jenkins Pipeline"
        Checkout["Repository Checkout"]
        ExternalAssets["External Assets Checkout"]
        DockerBuild["Docker Image Build"]
        Check["Code Quality Check"]
        Test["Unit Tests"]
        BuildWin["Windows Build"]
        BuildLinux["Linux Build"]
        BuildMac["macOS Build"]
        BuildBundles["Asset Bundles Build"]
        UploadS3["S3 Upload"]
        UploadECR["ECR Upload"]
    end

    subgraph "Artifacts"
        SimulatorZip["Simulator Zip Files"]
        AssetBundles["Asset Bundles"]
        DockerImages["Docker Images"]
    end

    Git --> Checkout
    Checkout --> ExternalAssets
    ExternalAssets --> DockerBuild
    DockerBuild --> Check
    Check --> Test
    Test --> BuildWin
    Test --> BuildLinux
    Test --> BuildMac
    BuildWin --> SimulatorZip
    BuildLinux --> SimulatorZip
    BuildMac --> SimulatorZip
    BuildLinux --> DockerImages
    DockerBuild --> BuildBundles
    BuildBundles --> AssetBundles
    AssetBundles --> UploadS3
    SimulatorZip --> UploadECR
```

Sources: [Jenkins/Jenkinsfile:44-392](), [Jenkins/Jenkinsfile-Release:44-314]()

### Jenkins Job Types

The CI/CD system includes multiple Jenkins job types for different purposes:

| Job Type | Description | Primary Jenkinsfile |
|----------|-------------|---------------------|
| Regular Build | Builds simulator for testing branches | Jenkinsfile |
| Release Build | Builds official releases from tags | Jenkinsfile-Release |
| Asset Bundles | Builds environment and vehicle bundles | Jenkinsfile-Bundles |
| Release Bundles | Builds bundles for official releases | Jenkinsfile-Bundles-Release |

Sources: [Jenkins/Jenkinsfile:44-392](), [Jenkins/Jenkinsfile-Release:44-314](), [Jenkins/Jenkinsfile-Bundles:3-427](), [Jenkins/Jenkinsfile-Bundles-Release:3-429]()

## Build Environment

The build environment is defined using Docker, ensuring consistency across different build machines and developers.

### Docker Container Configuration

```mermaid
flowchart TD
    subgraph "Docker Image Layers"
        Unity["Unity Base Image<br>unityci/editor"]
        Dependencies["Dependencies Layer<br>Vulkan, Tools, Utilities"]
        Simulator["Simulator Build Image<br>with Unity and Tools"]
    end

    subgraph "Docker Compose Services"
        BuildSimulator["build-simulator<br>Simulator builds"]
        BuildBundles["build-bundles<br>Asset bundles"]
        UploadBundles["upload-bundles<br>S3 upload"]
        UploadBundlesWise["upload-bundles-wise<br>WISE upload"]
        AwsCli["aws-cli<br>AWS operations"]
    end

    Unity --> Dependencies
    Dependencies --> Simulator
    Simulator --> BuildSimulator
    Simulator --> BuildBundles
    AwsCli --> UploadBundles
    AwsCli --> UploadBundlesWise
```

The build uses a custom Docker image extending the Unity CI editor image with additional dependencies required for building the simulator. The Docker image includes:

- Unity Editor (specified version, currently 2020.3.19f1)
- Vulkan libraries and drivers for graphics rendering
- Code signing tools
- AWS CLI for uploading artifacts

Sources: [Jenkins/Dockerfile:1-76](), [Jenkins/docker-compose.yml:1-110]()

## Build Process

### Platform Builds

The build system supports generating simulator builds for multiple platforms:

```mermaid
sequenceDiagram
    participant Jenkins
    participant Docker as "Docker Container"
    participant Unity as "Unity Editor"
    participant Storage

    Jenkins->>Docker: Run build-simulator container
    Docker->>Unity: Fetch Unity license
    Docker->>Unity: Execute build script
    Unity->>Unity: Build player for platform
    Note over Unity: Windows, Linux, or macOS
    Unity->>Storage: Save build artifacts
    Docker->>Storage: Package as ZIP
    Docker->>Jenkins: Archive artifacts
```

For each supported platform, the build system:

1. Sets up the Docker container with necessary environment
2. Fetches a Unity license
3. Builds the simulator for the target platform
4. Signs the executable (for Windows builds)
5. Packages the build into a ZIP file
6. Archives the artifact in Jenkins

Sources: [Jenkins/build-simulator.sh:1-298](), [Jenkins/Jenkinsfile:255-312]()

### Asset Bundle Building

Asset bundles (environments, vehicles, sensors, and bridges) are built separately from the main simulator:

```mermaid
flowchart TD
    subgraph "Asset Repository Checkouts"
        EnvRepos["Environment Repositories"]
        VehicleRepos["Vehicle Repositories"]
        SensorRepos["Sensor Repositories"]
        BridgeRepos["Bridge Repositories"]
    end

    subgraph "Build Process"
        PrepAssets["Prepare Asset Sources"]
        BuildAssetBundle["Build Individual Bundles"]
        PackageBundles["Package Asset Bundles"]
    end

    subgraph "Deployment"
        S3Upload["Upload to S3"]
        WiseUpload["Upload to WISE Platform"]
    end

    EnvRepos --> PrepAssets
    VehicleRepos --> PrepAssets
    SensorRepos --> PrepAssets
    BridgeRepos --> PrepAssets
    
    PrepAssets --> BuildAssetBundle
    BuildAssetBundle --> PackageBundles
    PackageBundles --> S3Upload
    PackageBundles --> WiseUpload
```

The asset building process:
1. Checks out external repositories containing asset source files
2. Processes each asset individually through Unity
3. Creates asset bundles that can be loaded dynamically by the simulator
4. Uploads bundles to S3 and/or the WISE platform

Sources: [Jenkins/build-bundles.sh:1-229](), [Jenkins/Jenkinsfile-Bundles:70-227](), [Jenkins/upload-bundles.sh:1-42](), [Jenkins/upload-bundles-wise.sh:1-97]()

## Quality Assurance

### Code Quality Checks

The simulator uses automated checks to ensure code quality and proper organization:

```mermaid
flowchart LR
    subgraph "Quality Checks"
        FolderStructure["Folder Structure Validation"]
        FileNaming["File Naming Conventions"]
        MetaFiles["Unity Meta Files Check"]
        CodeHeaders["License Headers Check"]
        PluginChecks["Plugin Organization"]
        AssetDependencies["Asset Dependencies"]
    end

    Code["Source Code"] --> FolderStructure
    Code --> FileNaming
    Code --> MetaFiles
    Code --> CodeHeaders
    Code --> PluginChecks
    Code --> AssetDependencies
    
    FolderStructure --> Report["HTML Report"]
    FileNaming --> Report
    MetaFiles --> Report
    CodeHeaders --> Report
    PluginChecks --> Report
    AssetDependencies --> Report
```

The automated checks verify:
- Proper folder structure according to Unity conventions
- File naming (no spaces, proper extensions)
- Copyright headers in code files
- Meta file consistency
- Plugin organization and licensing
- Dependencies between components

Sources: [Assets/Scripts/Editor/Check.cs:1-995](), [Jenkins/Jenkinsfile:215-233]()

### Automated Testing

The system includes Unity Editor tests that are run as part of the CI pipeline:

```mermaid
flowchart TD
    UnitTests["Unit Tests"] --> TestResults["NUnit XML Results"]
    TestResults --> Jenkins["Jenkins Test Report"]
```

Test results are exported in NUnit format and processed by Jenkins to provide test reports and failure notifications.

Sources: [Jenkins/Jenkinsfile:235-253](), [Jenkins/build-simulator.sh:158-173]()

## Deployment Process

### Container Image Publication

For Linux builds, the system creates Docker container images:

```mermaid
sequenceDiagram
    participant Build as "Build Process"
    participant Docker as "Docker"
    participant ECR as "AWS ECR"
    
    Build->>Build: Create Linux build
    Build->>Docker: Build container image
    Docker->>Docker: Package simulator in container
    Docker->>ECR: Push to ECR repository
    Note over ECR: Tagged with build ID or release version
```

The container images:
1. Are based on a minimal Linux image
2. Include the simulator Linux build
3. Are tagged with build IDs for development builds or version numbers for releases
4. Are pushed to Amazon ECR for cloud deployment

Sources: [Jenkins/Jenkinsfile:314-364](), [Jenkins/Jenkinsfile-Release:260-298]()

### Artifact Publication

Artifacts from the build process are published to multiple destinations:

| Artifact Type | Destination | Use Case |
|---------------|-------------|----------|
| Simulator Builds | Jenkins artifacts | Manual downloads |
| Simulator Builds | AWS ECR (as containers) | Cloud deployments |
| Asset Bundles | S3 | Runtime downloading by simulator |
| Asset Bundles | WISE platform | Content management |

Sources: [Jenkins/upload-bundles.sh:1-42](), [Jenkins/upload-bundles-wise.sh:1-97](), [Jenkins/Jenkinsfile:368-388]()

## Local Development Setup

To run builds locally, developers can use the same Docker-based infrastructure:

```mermaid
flowchart LR
    subgraph "Local Environment"
        Docker["Docker + Compose"]
        GitRepo["SVL Simulator Repository"]
        EnvVars["Environment Variables"]
    end
    
    subgraph "Build Commands"
        Check["docker-compose run build-simulator check"]
        Test["docker-compose run build-simulator test"]
        BuildWin["docker-compose run build-simulator windows"]
        BuildLinux["docker-compose run build-simulator linux"]
        BuildMac["docker-compose run build-simulator macos"]
        Bundles["docker-compose run build-bundles"]
    end
    
    Docker --> Check
    Docker --> Test
    Docker --> BuildWin
    Docker --> BuildLinux
    Docker --> BuildMac
    Docker --> Bundles
    
    GitRepo --> Check
    GitRepo --> Test
    GitRepo --> BuildWin
    GitRepo --> BuildLinux
    GitRepo --> BuildMac
    GitRepo --> Bundles
    
    EnvVars --> Check
    EnvVars --> Test
    EnvVars --> BuildWin
    EnvVars --> BuildLinux
    EnvVars --> BuildMac
    EnvVars --> Bundles
```

The required environment variables for local development include:
- `UNITY_USERNAME`, `UNITY_PASSWORD`, `UNITY_SERIAL` - Unity licensing information
- `UNITY_VERSION` - Version of Unity to use
- `UNITY_DOCKER_IMAGE` and `UNITY_DOCKER_IMAGE_TAG` - Docker image information
- `UID` - Current user ID for file permissions
- `CODE_SIGNING_FILE` - Optional code signing certificate

Sources: [Jenkins/README.md:1-103](), [Jenkins/build-simulator.sh:1-298]()

## Configuration Management

The simulator supports configuration management through a YAML template system. The `config.yml.template` file provides default configuration which can be customized during the build process.

```yaml
headless: false
read_only: false
api_hostname: "localhost"
api_port: 8181
cloud_url: "https://wise.preview.svlsimulator.com"
```

The CI/CD process can modify this configuration (particularly the `cloud_url` parameter) to target different environments based on the build type (development vs. release).

Sources: [config.yml.template:1-6](), [Jenkins/build-simulator.sh:265-275]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Jenkins/Dockerfile](Jenkins/Dockerfile)
- [Jenkins/Jenkinsfile](Jenkins/Jenkinsfile)
- [Jenkins/Jenkinsfile-Bundles](Jenkins/Jenkinsfile-Bundles)
- [Jenkins/Jenkinsfile-Bundles-Release](Jenkins/Jenkinsfile-Bundles-Release)
- [Jenkins/Jenkinsfile-Release](Jenkins/Jenkinsfile-Release)
- [Jenkins/README.md](Jenkins/README.md)
- [Jenkins/build-bundles.sh](Jenkins/build-bundles.sh)
- [Jenkins/build-simulator.sh](Jenkins/build-simulator.sh)
- [Jenkins/docker-compose.yml](Jenkins/docker-compose.yml)
- [Jenkins/upload-bundles-wise.sh](Jenkins/upload-bundles-wise.sh)
- [Jenkins/upload-bundles.sh](Jenkins/upload-bundles.sh)
- [config.yml.template](config.yml.template)

</details>



This document details the Continuous Integration and Continuous Deployment (CI/CD) pipeline set up for the SVL Simulator. The pipeline automates building, testing, and deploying the simulator across multiple platforms, along with managing asset bundles. For information about code quality tools used in the development process, see [Code Quality Tools](#7.2).

## Overview

The SVL Simulator uses Jenkins for its CI/CD automation, with multiple specialized pipelines for different build scenarios. The pipeline leverages Docker to ensure consistent build environments and supports building for Windows, Linux, and macOS platforms.

### Pipeline Types

```mermaid
graph TD
    subgraph "SVL Simulator CI/CD"
        MainPipeline["Main Pipeline (Jenkinsfile)"]
        ReleasePipeline["Release Pipeline (Jenkinsfile-Release)"]
        BundlesPipeline["Asset Bundles Pipeline (Jenkinsfile-Bundles)"]
        BundlesReleasePipeline["Asset Bundles Release Pipeline (Jenkinsfile-Bundles-Release)"]
    end
    
    MainPipeline --> WindowsBuild["Windows Build"]
    MainPipeline --> LinuxBuild["Linux Build"]
    MainPipeline --> MacOSBuild["macOS Build"]
    
    ReleasePipeline --> WindowsRelease["Windows Release"]
    ReleasePipeline --> LinuxRelease["Linux Release"]
    
    BundlesPipeline --> EnvBundles["Environment Bundles"]
    BundlesPipeline --> VehicleBundles["Vehicle Bundles"]
    BundlesPipeline --> SensorBundles["Sensor Bundles"]
    BundlesPipeline --> BridgeBundles["Bridge Bundles"]
    
    BundlesReleasePipeline --> EnvReleaseBundles["Environment Release Bundles"]
    BundlesReleasePipeline --> VehicleReleaseBundles["Vehicle Release Bundles"]
    BundlesReleasePipeline --> SensorReleaseBundles["Sensor Release Bundles"]
    BundlesReleasePipeline --> BridgeReleaseBundles["Bridge Release Bundles"]
```

Sources: [Jenkins/Jenkinsfile:44-394](), [Jenkins/Jenkinsfile-Release:44-314](), [Jenkins/Jenkinsfile-Bundles:3-427](), [Jenkins/Jenkinsfile-Bundles-Release:3-429]()

## Main Build Pipeline

The main build pipeline handles regular development builds, triggered automatically by pushes to the repository or merge requests. It's defined in `Jenkinsfile`.

### Pipeline Stages

```mermaid
flowchart TD
    Start["Pipeline Start"] --> Git["Git Checkout"]
    Git --> PrepAssets["Prepare Assets/External Settings"]
    PrepAssets --> CheckoutAssets["Checkout External Assets"]
    CheckoutAssets --> BuildInfo["Build Environment Info"]
    BuildInfo --> Docker["Docker Build"]
    
    Docker --> CheckStage{"Check Stage?"}
    CheckStage -- "Yes\n(master/tag/forced)" --> Check["Static Code Check"]
    CheckStage -- "No" --> TestStage
    
    Check --> TestStage{"Test Stage?"}
    TestStage -- "Yes\n(master/tag/forced)" --> Test["Run Unit Tests"]
    TestStage -- "No" --> WindowsStage
    
    Test --> WindowsStage{"Build Windows?"}
    WindowsStage -- "Yes" --> Windows["Build Windows Binary"]
    WindowsStage -- "No" --> LinuxStage
    
    Windows --> LinuxStage{"Build Linux?"}
    LinuxStage -- "Yes" --> Linux["Build Linux Binary"]
    LinuxStage -- "No" --> MacOSStage
    
    Linux --> MacOSStage{"Build macOS?"}
    MacOSStage -- "Yes" --> MacOS["Build macOS Binary"]
    MacOSStage -- "No" --> UploadStage
    
    MacOS --> UploadStage{"Upload to ECR?"}
    UploadStage -- "Yes\n(master/tag/forced)" --> Upload["Upload Docker Image to ECR"]
    UploadStage -- "No" --> PostActions
    
    Upload --> PostActions["Post-build Actions:\n- Update GitLab Status\n- Send Notifications\n- Archive Artifacts"]
    
    PostActions --> End["Pipeline End"]
```

Sources: [Jenkins/Jenkinsfile:104-389]()

### Key Pipeline Parameters

The main pipeline uses several parameters to control its behavior:

| Parameter | Type | Description |
|-----------|------|-------------|
| BUILD_WINDOWS | Boolean | Enable Windows build |
| BUILD_LINUX | Boolean | Enable Linux build |
| BUILD_MACOS | Boolean | Enable macOS build |
| FORCE_CHECK | Boolean | Force running static code check |
| FORCE_TEST | Boolean | Force running unit tests |
| FORCE_DEV_BUILD | Boolean | Enable development build flag |
| UPLOAD_TO_ECR | Boolean | Enable uploading to ECR |
| CLOUD_URL | String | URL for simulator cloud service |
| SIM_CONTROLLABLES | String | Controllables to build |
| SIMULATOR_NPCS | String | NPCs to build |
| SIMULATOR_PEDESTRIANS | String | Pedestrians to build |

Sources: [Jenkins/Jenkinsfile:64-84]()

## Release Pipeline

The release pipeline (`Jenkinsfile-Release`) is specialized for building official releases from git tags. It differs from the main pipeline in several ways:

1. Sends email notifications at start and end of the build process
2. Uses different S3 and ECR credentials for production releases
3. Builds from git tags rather than branches
4. Always runs checks and tests
5. Different versioning scheme in artifacts

Sources: [Jenkins/Jenkinsfile-Release:94-307]()

## Asset Bundle Pipelines

Asset bundles (environments, vehicles, sensors, bridges) are built in separate pipelines (`Jenkinsfile-Bundles` and `Jenkinsfile-Bundles-Release`). These pipelines handle:

1. Checking out external asset repositories
2. Building asset bundles using Unity
3. Uploading bundles to S3 and/or the WISE platform

### Asset Bundle Build Flow

```mermaid
sequenceDiagram
    participant CI as Jenkins CI
    participant Git as Git Repos
    participant Unity as Unity Builder
    participant S3 as S3 Bucket
    participant WISE as WISE Platform
    
    CI->>Git: Checkout Simulator
    CI->>Git: Checkout Environment Repos
    CI->>Git: Checkout Vehicle Repos
    CI->>Git: Checkout Sensor Repos
    CI->>Git: Checkout Bridge Repos
    
    CI->>Unity: Build Docker Image
    
    CI->>Unity: Build Environment Bundles
    CI->>Unity: Build Vehicle Bundles
    CI->>Unity: Build Sensor Bundles
    CI->>Unity: Build Bridge Bundles
    
    alt Upload to S3 enabled
        Unity->>S3: Upload Bundles to S3
    end
    
    alt Upload to WISE enabled
        Unity->>WISE: Upload Bundles to WISE
    end
```

Sources: [Jenkins/Jenkinsfile-Bundles:70-410](), [Jenkins/build-bundles.sh:36-228]()

## Build Environment

The build environment is a Docker container with Unity and necessary dependencies. This approach ensures build consistency across different machines.

### Docker Environment Components

```mermaid
graph TD
    subgraph "Build Container"
        UnityImage["Unity Editor Docker Image"]
        VulkanSupport["Vulkan Graphics Support"]
        BuildTools["Build Tools:\n- zip\n- osslsigncode\n- uuid-runtime"]
        NvidiaDrivers["NVIDIA GPU Support"]
    end
    
    UnityImage --> BuildProcess["Build Process"]
    VulkanSupport --> BuildProcess
    BuildTools --> BuildProcess
    NvidiaDrivers --> BuildProcess
    
    BuildProcess --> WindowsOutput["Windows Build Output"]
    BuildProcess --> LinuxOutput["Linux Build Output"]
    BuildProcess --> MacOSOutput["macOS Build Output"]
    BuildProcess --> AssetBundles["Asset Bundles"]
```

Sources: [Jenkins/Dockerfile:1-76](), [Jenkins/docker-compose.yml:1-110]()

## Build Scripts

The pipeline relies on several key scripts to perform the build:

1. `build-simulator.sh` - Builds simulator binaries for target platforms
2. `build-bundles.sh` - Builds asset bundles
3. `upload-bundles.sh` - Uploads asset bundles to S3
4. `upload-bundles-wise.sh` - Uploads asset bundles to WISE platform

### Build Simulator Script Flow

```mermaid
flowchart TD
    Start["Start build-simulator.sh"] --> CheckEnv["Check Environment Variables"]
    CheckEnv --> GetLicense["Get Unity License"]
    GetLicense --> Command{"Command?"}
    
    Command -- "check" --> RunChecks["Run Code Checks"]
    Command -- "test" --> RunTests["Run Unit Tests"]
    Command -- "windows/linux/macos" --> SetupBuild["Set Build Target"]
    
    RunChecks --> End["End Script"]
    RunTests --> End
    
    SetupBuild --> CleanAssetBundles["Clean AssetBundles Directory"]
    CleanAssetBundles --> BuildBinary["Build Target Binary"]
    BuildBinary --> CodeSigning{"Windows Build?"}
    
    CodeSigning -- "Yes" --> SignCode["Sign Windows Executable"]
    CodeSigning -- "No" --> PackageArtifacts
    
    SignCode --> PackageArtifacts["Package Build Artifacts"]
    PackageArtifacts --> CreateZip["Create ZIP Archive"]
    CreateZip --> End
```

Sources: [Jenkins/build-simulator.sh:1-298]()

## Deployment and Artifacts

The CI/CD pipeline produces several artifacts:

1. Windows, Linux, and macOS binaries (ZIP archives)
2. Docker images in Amazon ECR
3. Asset bundles in S3 storage
4. Static analysis and test reports

### Artifact Naming Convention

Artifacts follow this naming pattern:
- Regular builds: `svlsimulator-<platform>-<branch>-<build_id>.zip`
- Release builds: `svlsimulator-<platform>-<tag>.zip`

For example:
- `svlsimulator-windows64-master-123.zip`
- `svlsimulator-linux64-2.0.0.zip`

Sources: [Jenkins/build-simulator.sh:194-208]()

## Integration with External Services

The CI/CD pipeline integrates with several external services:

| Service | Purpose |
|---------|---------|
| GitLab | Source code repository and status updates |
| Docker Registry | Storage for build images |
| Amazon S3 | Storage for asset bundles and builds |
| Amazon ECR | Storage for Docker images |
| WISE Platform | Asset management platform |
| Email | Build notifications |

Sources: [Jenkins/Jenkinsfile:357-390](), [Jenkins/Jenkinsfile-Release:262-298]()

## Setup Requirements

To set up the CI/CD pipeline, the following are required:

1. Jenkins server with the Pipeline plugin
2. Docker and docker-compose
3. NVIDIA GPU with appropriate drivers
4. Unity Pro license
5. Appropriate credentials for Docker registry, S3, ECR, and Git
6. Environment variables defined in the Jenkins configuration

Sources: [Jenkins/README.md:1-100]()

## Conclusion

The SVL Simulator CI/CD pipeline provides a robust system for automating the build, test, and deployment processes. It handles multiple platforms, asset bundles, and both development and release builds. The containerized build environment ensures consistency, while the modular structure allows for flexibility in the build process.

---

# Page: Code Quality Tools

# Code Quality Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Assets/Scripts/Database/Providers/UnityDatabaseProvider.cs](Assets/Scripts/Database/Providers/UnityDatabaseProvider.cs)
- [Assets/Scripts/Editor/Apollo.cs](Assets/Scripts/Editor/Apollo.cs)
- [Assets/Scripts/Editor/Autoware.cs](Assets/Scripts/Editor/Autoware.cs)
- [Assets/Scripts/Editor/Autoware.cs.meta](Assets/Scripts/Editor/Autoware.cs.meta)
- [Assets/Scripts/Editor/AutowareMapTool.cs](Assets/Scripts/Editor/AutowareMapTool.cs)
- [Assets/Scripts/Editor/AutowareMapTool.cs.meta](Assets/Scripts/Editor/AutowareMapTool.cs.meta)
- [Assets/Scripts/Editor/Check.cs](Assets/Scripts/Editor/Check.cs)
- [Assets/Scripts/Editor/OpenDriveMapExporter.cs.meta](Assets/Scripts/Editor/OpenDriveMapExporter.cs.meta)
- [Assets/Scripts/Editor/PointCloudExport.cs.meta](Assets/Scripts/Editor/PointCloudExport.cs.meta)
- [Assets/Scripts/Editor/SimulatorManagerEditor.cs](Assets/Scripts/Editor/SimulatorManagerEditor.cs)
- [Assets/Scripts/Editor/SpatialIndex.cs](Assets/Scripts/Editor/SpatialIndex.cs)
- [Assets/Scripts/Editor/SpatialIndex.cs.meta](Assets/Scripts/Editor/SpatialIndex.cs.meta)
- [Assets/Scripts/Map/MapAnnotationTool.cs](Assets/Scripts/Map/MapAnnotationTool.cs)

</details>



This document describes the code quality tools implemented in the SVL Simulator codebase. These tools help maintain code consistency, enforce project standards, and ensure proper organization of assets and scripts throughout the codebase.

## Overview

The SVL Simulator implements a custom consistency checking system built as a Unity Editor extension. This system validates various aspects of the codebase against established project standards, including folder structure, file naming conventions, script formatting, and dependency management.

```mermaid
flowchart TB
    subgraph "Code Quality Systems"
        ConsistencyChecker["Consistency Checker"]
        FolderValidator["Folder Structure Validator"]
        ScriptValidator["Script Format Validator"]
        MetafileValidator["Meta File Validator"]
        DependencyValidator["Dependency Validator"]
        LicenseValidator["License Validator"]
    end

    ConsistencyChecker --> FolderValidator
    ConsistencyChecker --> ScriptValidator
    ConsistencyChecker --> MetafileValidator
    ConsistencyChecker --> DependencyValidator
    ConsistencyChecker --> LicenseValidator

    Developer["Developer"] -- "Run Checks" --> ConsistencyChecker
    ConsistencyChecker -- "Report Issues" --> Developer
```

Sources: [Assets/Scripts/Editor/Check.cs:18-717]()

## Consistency Checker

The main code quality tool is the Consistency Checker, which performs a comprehensive analysis of the codebase and reports issues based on severity categories.

### Checker Categories

Issues found by the consistency checker are categorized as:

| Category | Description | Visual Indicator |
|----------|-------------|------------------|
| Info | Informational messages | Plain text |
| Warning | Potential issues that should be addressed | Yellow warning text |
| Error | Critical issues that must be fixed | Red error text |

Sources: [Assets/Scripts/Editor/Check.cs:38-43](), [Assets/Scripts/Editor/Check.cs:771-781]()

### Using the Consistency Checker

The checker can be accessed through Unity's menu at "Simulator > Check..." which opens a window with the following functionality:

1. Run a full consistency check
2. Filter checks to a specific base folder
3. View results in a scrollable text area

```mermaid
sequenceDiagram
    participant Developer
    participant CheckWindow as "Check EditorWindow"
    participant Checker as "Checker Class"
    participant Filesystem

    Developer->>CheckWindow: Open "Simulator > Check..."
    CheckWindow->>Checker: Create with baseFolder
    Checker->>Checker: Run()
    Checker->>Filesystem: Scan project structure
    Checker->>CheckWindow: Report issues via callback
    CheckWindow->>Developer: Display formatted results
```

Sources: [Assets/Scripts/Editor/Check.cs:718-785]()

## Validation Types

The consistency checker validates several aspects of the codebase:

### 1. Folder Structure Validation

The system enforces a specific folder organization within the Unity project. It validates:

- Required root folders (Assets, Packages, ProjectSettings, WebUI)
- Allowed folders within the Assets directory
- Specialized folder contents (e.g., Scripts should only contain .cs files)

For example, the Assets folder must contain specific subfolders:

```mermaid
flowchart TD
    Assets["Assets/"] --> External["External/"]
    Assets --> Scripts["Scripts/"]
    Assets --> Tests["Tests/"]
    Assets --> OtherFolders["Other Allowed Folders"]
    
    OtherFolders --> Animations
    OtherFolders --> Audio
    OtherFolders --> Editor
    OtherFolders --> Materials
    OtherFolders --> Models
    OtherFolders --> Prefabs
    OtherFolders --> Resources
    OtherFolders --> Scenes
    OtherFolders --> Shaders
    OtherFolders --> Textures
```

Sources: [Assets/Scripts/Editor/Check.cs:97-138](), [Assets/Scripts/Editor/Check.cs:541-589]()

### 2. Script Validation

Script files (.cs) are validated for:

- Proper copyright headers
- Absence of UTF-8 BOM characters
- Proper file extensions for script folders

```
/**
 * Copyright (c) 2019-2020 LG Electronics, Inc.
 *
 * This software contains code licensed as described in LICENSE.
 *
 */
```

Sources: [Assets/Scripts/Editor/Check.cs:371-461]()

### 3. Meta File Validation

The checker ensures:

- Each asset has a corresponding .meta file
- No orphaned .meta files exist (meta files without corresponding assets)
- Warning for empty folders

Sources: [Assets/Scripts/Editor/Check.cs:262-332]()

### 4. File Naming Validation

Validates that:

- No spaces are allowed in file or folder names
- Files follow Unity's organizational patterns

Sources: [Assets/Scripts/Editor/Check.cs:334-369]()

### 5. Dependency Validation

The checker enforces proper dependency management:

- Main scene dependencies are checked to ensure they don't depend on external content
- External assets (environments and vehicles) are validated to ensure they don't have improper dependencies on other components

Sources: [Assets/Scripts/Editor/Check.cs:655-716]()

### 6. Plugin License Validation

For third-party plugins, the checker verifies:

- Plugin folders contain a license file (checking for 'license', 'licence', or 'copying' in filename)
- Plugins only contain appropriate content

Sources: [Assets/Scripts/Editor/Check.cs:492-524]()

## Command Line Interface

The consistency checking tool can also be used from the command line, enabling integration with automated build processes and CI/CD pipelines:

```mermaid
flowchart LR
    CI["CI/CD Pipeline"] -- "-saveCheck filename" --> Check["Check.Run()"]
    Check --> HTMLReport["HTML Report"]
    Check --> ConsoleOutput["Console Output"]
```

The command-line version can generate:
- Console output with formatted messages
- HTML reports with color-coded issues

Sources: [Assets/Scripts/Editor/Check.cs:787-846]()

## Extensibility

The checker is designed to be extensible. New validation rules can be added by:

1. Adding methods to the `Checker` class
2. Calling these methods from the `Run()` method
3. Using the `Log` callback to report issues

Sources: [Assets/Scripts/Editor/Check.cs:54-95]()

## Best Practices

To maintain code quality when working with the SVL Simulator:

1. Run the consistency checker before submitting changes
2. Address all errors and review warnings
3. Maintain proper folder structure when adding new assets
4. Ensure copyright headers are included in all new script files
5. Verify dependencies are appropriate when integrating external content

For information on continuous integration and deployment processes that incorporate these checks, see [CI/CD Pipeline](#7.1).

Sources: [Assets/Scripts/Editor/Check.cs:18-846]()