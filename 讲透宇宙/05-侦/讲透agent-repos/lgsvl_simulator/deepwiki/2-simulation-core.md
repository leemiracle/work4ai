<!-- source: DeepWiki mcp.deepwiki.com · repo lgsvl/simulator · page 2 Simulation Core · fetched 2026-11-19 -->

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

