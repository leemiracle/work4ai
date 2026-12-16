<!-- source: DeepWiki mcp.deepwiki.com · repo praveen-palanisamy/macad-gym · page 3 Core Architecture · fetched 2026-12-07 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/macad_gym/carla/multi_env.py](src/macad_gym/carla/multi_env.py)
- [src/macad_gym/core/sensors/hud.py](src/macad_gym/core/sensors/hud.py)
- [src/macad_gym/envs/intersection/stop_sign_urban_intersection_3c.json](src/macad_gym/envs/intersection/stop_sign_urban_intersection_3c.json)
- [src/macad_gym/multi_actor_env.py](src/macad_gym/multi_actor_env.py)

</details>



This page provides a comprehensive overview of the MACAD-Gym core architecture, including the major components, their relationships, and how they interact to provide a multi-agent learning environment built on top of the CARLA simulator. 

For detailed information about individual components, see:
- [MultiCarlaEnv implementation details](#3.1)
- [MultiActorEnv interface specification](#3.2)
- [Actor spawning and lifecycle management](#3.3)
- [CARLA server connection and management](#3.4)

For information about configuration specifics, see [Configuration System](#4). For sensor implementation details, see [Observation System](#6).

---

## System Overview

MACAD-Gym implements a layered architecture where the `MultiCarlaEnv` class serves as the central orchestrator, coordinating between the CARLA simulator, sensor systems, reward computation, and environment state management. The system follows the OpenAI Gym interface conventions while extending them to support multi-agent scenarios.

```mermaid
graph TB
    subgraph "Interface Layer"
        MultiActorEnv["MultiActorEnv<br/>(multi_actor_env.py)"]
        GymEnv["gym.Env<br/>(OpenAI Gym)"]
    end
    
    subgraph "Core Implementation Layer"
        MultiCarlaEnv["MultiCarlaEnv<br/>(multi_env.py:246)"]
    end
    
    subgraph "Configuration Layer"
        ConfigDict["configs dict<br/>{env, actors, scenarios}"]
        Scenarios["Scenarios<br/>(scenarios.py)"]
        DefaultConfig["DEFAULT_MULTIENV_CONFIG<br/>(multi_env.py:88-134)"]
    end
    
    subgraph "Sensor and Control Layer"
        CameraManager["CameraManager<br/>(camera_manager.py)"]
        CollisionSensor["CollisionSensor<br/>(derived_sensors.py)"]
        LaneInvasionSensor["LaneInvasionSensor<br/>(derived_sensors.py)"]
        KeyboardControl["KeyboardControl<br/>(keyboard_control.py)"]
    end
    
    subgraph "Navigation and Reward Layer"
        PathTracker["PathTracker<br/>(nav_utils.py)"]
        GlobalRoutePlanner["GlobalRoutePlanner<br/>(PythonAPI)"]
        Reward["Reward<br/>(reward.py)"]
    end
    
    subgraph "Rendering Layer"
        Render["Render<br/>(render.py)"]
        HUD["HUD<br/>(hud.py:15)"]
    end
    
    subgraph "CARLA Simulator Layer"
        CarlaClient["carla.Client<br/>(multi_env.py:579)"]
        CarlaWorld["carla.World<br/>(multi_env.py:595)"]
        TrafficManager["TrafficManager<br/>(multi_env.py:606)"]
    end
    
    MultiActorEnv --> GymEnv
    MultiCarlaEnv --> MultiActorEnv
    MultiCarlaEnv --> GymEnv
    
    ConfigDict --> MultiCarlaEnv
    Scenarios --> ConfigDict
    DefaultConfig --> ConfigDict
    
    MultiCarlaEnv --> CameraManager
    MultiCarlaEnv --> CollisionSensor
    MultiCarlaEnv --> LaneInvasionSensor
    MultiCarlaEnv --> KeyboardControl
    
    MultiCarlaEnv --> PathTracker
    PathTracker --> GlobalRoutePlanner
    MultiCarlaEnv --> Reward
    
    MultiCarlaEnv --> Render
    Render --> HUD
    
    MultiCarlaEnv --> CarlaClient
    CarlaClient --> CarlaWorld
    CarlaWorld --> TrafficManager
```

**Sources:** [src/macad_gym/carla/multi_env.py:1-1400](), [src/macad_gym/multi_actor_env.py:1-80]()

---

## Component Hierarchy and Relationships

The following diagram shows the inheritance and compositional relationships between major components:

```mermaid
classDiagram
    class gym_Env {
        <<interface>>
        +reset()
        +step(action)
        +render()
        +close()
    }
    
    class MultiActorEnv {
        <<interface>>
        +reset() dict
        +step(action_dict) tuple
    }
    
    class MultiCarlaEnv {
        -_client: carla.Client
        -_actors: dict
        -_cameras: dict
        -_collisions: dict
        -_lane_invasions: dict
        -_path_trackers: dict
        -_reward_policy: Reward
        -_scenario_config: dict
        -_env_config: dict
        -_actor_configs: dict
        +__init__(configs)
        +reset() dict
        +step(action_dict) tuple
        -_init_server()
        -_spawn_new_actor(actor_id)
        -_read_observation(actor_id)
        -_encode_obs(actor_id, image, measurements)
    }
    
    class Reward {
        +compute_reward(prev_measurement, curr_measurement)
    }
    
    class CameraManager {
        -_parent: carla.Actor
        -sensor: carla.Sensor
        +image: np.array
        +callback_count: int
        +set_sensor(index, pos)
    }
    
    class CollisionSensor {
        +sensor: carla.Sensor
        +history: list
        -_on_collision(event)
    }
    
    class LaneInvasionSensor {
        +sensor: carla.Sensor
        -_on_invasion(event)
    }
    
    class PathTracker {
        -_world: carla.World
        -_planner: GlobalRoutePlanner
        +get_distance_to_goal()
        +get_next_command()
    }
    
    class Scenarios {
        +resolve_scenarios_parameter(param)
        +build_scenario()
        +build_ma_scenario()
    }
    
    gym_Env <|-- MultiActorEnv
    MultiActorEnv <|-- MultiCarlaEnv
    gym_Env <|-- MultiCarlaEnv
    
    MultiCarlaEnv *-- Reward
    MultiCarlaEnv *-- CameraManager
    MultiCarlaEnv *-- CollisionSensor
    MultiCarlaEnv *-- LaneInvasionSensor
    MultiCarlaEnv *-- PathTracker
    MultiCarlaEnv ..> Scenarios
```

**Sources:** [src/macad_gym/multi_actor_env.py:9-80](), [src/macad_gym/carla/multi_env.py:246-440]()

---

## Configuration Flow

The configuration system follows a hierarchical merge pattern where actor-specific configurations override environment-level defaults:

```mermaid
graph LR
    subgraph "Input Sources"
        UserConfig["User Config<br/>gym.make(env_id, configs)"]
        DefaultConfig["DEFAULT_MULTIENV_CONFIG<br/>(multi_env.py:88)"]
        ScenarioConfig["Scenario Configs<br/>Scenarios.resolve_scenarios_parameter()"]
        JSONConfig["JSON Config Files<br/>(e.g., stop_sign_urban_intersection_3c.json)"]
    end
    
    subgraph "Resolution Process"
        ConfigMerge["Configuration Merge<br/>(multi_env.py:270-280)"]
    end
    
    subgraph "Configuration Objects"
        EnvConfig["_env_config<br/>(multi_env.py:279)"]
        ActorConfigs["_actor_configs<br/>(multi_env.py:280)"]
        ScenarioConfigObj["_scenario_config<br/>(multi_env.py:278)"]
    end
    
    subgraph "Usage"
        ActionSpace["action_space<br/>(multi_env.py:357-370)"]
        ObsSpace["observation_space<br/>(multi_env.py:383-401)"]
        ActorSpawn["Actor Spawning<br/>_spawn_new_actor()"]
        SensorSetup["Sensor Setup<br/>(multi_env.py:935-967)"]
    end
    
    UserConfig --> ConfigMerge
    DefaultConfig --> ConfigMerge
    ScenarioConfig --> ConfigMerge
    JSONConfig --> ConfigMerge
    
    ConfigMerge --> EnvConfig
    ConfigMerge --> ActorConfigs
    ConfigMerge --> ScenarioConfigObj
    
    EnvConfig --> ActionSpace
    EnvConfig --> ObsSpace
    ActorConfigs --> ActionSpace
    ActorConfigs --> ObsSpace
    ActorConfigs --> ActorSpawn
    ActorConfigs --> SensorSetup
```

**Key Configuration Components:**

| Configuration Level | Purpose | Source Location |
|-------------------|---------|----------------|
| `DEFAULT_MULTIENV_CONFIG` | Base fallback values | [multi_env.py:88-134]() |
| `_env_config` | Environment-wide settings (map, render, sync) | [multi_env.py:279]() |
| `_actor_configs` | Per-actor settings (sensors, rewards, control) | [multi_env.py:280]() |
| `_scenario_config` | Scenario definition (start/end positions, NPCs) | [multi_env.py:278]() |

**Sources:** [src/macad_gym/carla/multi_env.py:88-134](), [src/macad_gym/carla/multi_env.py:247-280](), [src/macad_gym/envs/intersection/stop_sign_urban_intersection_3c.json:1-80]()

---

## Initialization Sequence

The initialization sequence orchestrates server startup, actor spawning, and sensor attachment:

```mermaid
sequenceDiagram
    participant User
    participant MultiCarlaEnv as MultiCarlaEnv<br/>__init__()
    participant Scenarios
    participant InitServer as _init_server()
    participant Reset as reset()
    participant SpawnActor as _spawn_new_actor()
    participant Sensors as Sensor Setup
    participant CARLA as CARLA Server
    
    User->>MultiCarlaEnv: __init__(configs)
    MultiCarlaEnv->>MultiCarlaEnv: Validate configs (284-294)
    MultiCarlaEnv->>Scenarios: resolve_scenarios_parameter() (274-275)
    Scenarios-->>MultiCarlaEnv: scenario_config
    MultiCarlaEnv->>MultiCarlaEnv: Setup action_space (357-370)
    MultiCarlaEnv->>MultiCarlaEnv: Setup observation_space (383-401)
    MultiCarlaEnv->>MultiCarlaEnv: Initialize internal state (411-439)
    MultiCarlaEnv-->>User: env instance
    
    User->>Reset: reset()
    Reset->>Reset: _load_scenario() (690)
    Reset->>InitServer: _init_server() (695)
    InitServer->>CARLA: Start server process (483-564)
    InitServer->>CARLA: Create carla.Client (579)
    InitServer->>CARLA: Load world (594)
    InitServer->>CARLA: Configure sync mode (597-604)
    InitServer-->>Reset: Server ready
    
    Reset->>Reset: _reset() (696)
    
    loop For each actor
        Reset->>SpawnActor: _spawn_new_actor(actor_id) (909)
        SpawnActor->>CARLA: try_spawn_actor() (835)
        CARLA-->>SpawnActor: actor instance
        SpawnActor-->>Reset: actor
        
        Reset->>Sensors: Create PathTracker (918-932)
        Reset->>Sensors: Attach CollisionSensor (935-937)
        Reset->>Sensors: Attach LaneInvasionSensor (938-940)
        Reset->>Sensors: Create CameraManager (945)
        Reset->>Sensors: Set camera type (953-964)
    end
    
    Reset->>Reset: Wait for camera callbacks (718-722)
    Reset->>Reset: Read initial observations (713-726)
    Reset-->>User: obs_dict
```

**Sources:** [src/macad_gym/carla/multi_env.py:247-440](), [src/macad_gym/carla/multi_env.py:454-627](), [src/macad_gym/carla/multi_env.py:683-730](), [src/macad_gym/carla/multi_env.py:743-854](), [src/macad_gym/carla/multi_env.py:856-1014]()

---

## Runtime Execution: The Step Cycle

The `step()` method orchestrates action execution, world simulation, observation collection, and reward computation:

```mermaid
graph TB
    subgraph "Input"
        ActionDict["action_dict<br/>{actor_id: action}"]
    end
    
    subgraph "Action Processing (multi_env.py:1158-1159)"
        StepMethod["_step(actor_id, action)<br/>(multi_env.py:1216)"]
        ActionConversion["Action Type Conversion<br/>discrete/continuous (1229-1244)"]
        ControlMode["Control Mode Selection<br/>manual/auto/model (1246-1264)"]
        ApplyControl["Apply carla.VehicleControl<br/>(1265-1266)"]
    end
    
    subgraph "World Simulation"
        WorldTick["world.tick()<br/>(multi_env.py:1268)"]
        SyncMode{"sync_server?<br/>(multi_env.py:329)"}
    end
    
    subgraph "Sensor Data Collection"
        CameraCallbacks["Camera Callbacks<br/>_parse_image()"]
        CollisionCallbacks["Collision Callbacks<br/>_on_collision()"]
        LaneCallbacks["Lane Invasion Callbacks<br/>_on_invasion()"]
    end
    
    subgraph "Observation Processing (multi_env.py:1270-1271)"
        ReadObs["_read_observation(actor_id)<br/>(multi_env.py:1391-1554)"]
        PyMeasurements["py_measurements dict<br/>23 fields (1391-1554)"]
        PathTracking["PathTracker.get_distance_to_goal()<br/>PathTracker.get_next_command()"]
        EncodeObs["_encode_obs(actor_id, image, py_measurements)<br/>(multi_env.py:1067-1100)"]
        ImagePreprocess["preprocess_image() (1081)"]
        Framestack["Framestack concat (1087-1089)"]
    end
    
    subgraph "Reward and Termination (multi_env.py:1272-1283)"
        ComputeReward["Reward.compute_reward()<br/>(multi_env.py:1272)"]
        CheckDone["Check done conditions<br/>collision/goal/max_steps (1276-1283)"]
    end
    
    subgraph "Rendering (optional)"
        DecodeObs["_decode_obs() (1176-1177)"]
        MultiViewRender["Render.multi_view_render() (1181)"]
    end
    
    subgraph "Output"
        ObsDict["obs_dict"]
        RewardDict["reward_dict"]
        DoneDict["done_dict<br/>(includes __all__)"]
        InfoDict["info_dict"]
    end
    
    ActionDict --> StepMethod
    StepMethod --> ActionConversion
    ActionConversion --> ControlMode
    ControlMode --> ApplyControl
    ApplyControl --> WorldTick
    
    WorldTick --> SyncMode
    SyncMode -->|Yes| CameraCallbacks
    SyncMode -->|No| CameraCallbacks
    
    CameraCallbacks --> ReadObs
    CollisionCallbacks --> ReadObs
    LaneCallbacks --> ReadObs
    
    ReadObs --> PyMeasurements
    ReadObs --> PathTracking
    PathTracking --> PyMeasurements
    PyMeasurements --> EncodeObs
    CameraCallbacks --> EncodeObs
    EncodeObs --> ImagePreprocess
    ImagePreprocess --> Framestack
    Framestack --> ObsDict
    
    PyMeasurements --> ComputeReward
    ComputeReward --> RewardDict
    PyMeasurements --> CheckDone
    CheckDone --> DoneDict
    
    ObsDict --> DecodeObs
    DecodeObs --> MultiViewRender
    
    ObsDict --> InfoDict
    RewardDict --> InfoDict
    DoneDict --> InfoDict
```

**Sources:** [src/macad_gym/carla/multi_env.py:1102-1211](), [src/macad_gym/carla/multi_env.py:1216-1389]()

---

## State Management

`MultiCarlaEnv` maintains extensive internal state across multiple dictionaries to track per-actor information:

| State Dictionary | Type | Purpose | Initialization |
|-----------------|------|---------|----------------|
| `_actors` | `dict[str, carla.Actor]` | Maps actor_id to spawned CARLA actor instances | [multi_env.py:434]() |
| `_cameras` | `dict[str, CameraManager]` | Maps actor_id to camera sensor manager | [multi_env.py:435]() |
| `_collisions` | `dict[str, CollisionSensor]` | Maps actor_id to collision sensor | [multi_env.py:437]() |
| `_lane_invasions` | `dict[str, LaneInvasionSensor]` | Maps actor_id to lane invasion sensor | [multi_env.py:438]() |
| `_path_trackers` | `dict[str, PathTracker]` | Maps actor_id to navigation path tracker | [multi_env.py:436]() |
| `_obs_dict` | `dict[str, Any]` | Current observations per actor | [multi_env.py:426]() |
| `_done_dict` | `dict[str, bool]` | Done status per actor (includes `__all__`) | [multi_env.py:427]() |
| `_num_steps` | `dict[str, int]` | Step count per actor | [multi_env.py:411]() |
| `_total_reward` | `dict[str, float]` | Cumulative reward per actor | [multi_env.py:412]() |
| `_prev_measurement` | `dict[str, dict]` | Previous measurement for reward computation | [multi_env.py:413]() |
| `_start_pos` | `dict[str, list]` | Start position [x, y, z] per actor | [multi_env.py:418]() |
| `_end_pos` | `dict[str, list]` | End position [x, y, z] per actor | [multi_env.py:419]() |

**Sources:** [src/macad_gym/carla/multi_env.py:411-439]()

---

## Actor Management and Lifecycle

Actors progress through a well-defined lifecycle managed by `MultiCarlaEnv`:

```mermaid
stateDiagram-v2
    [*] --> Configured: __init__(configs)
    Configured --> Spawning: reset() calls _spawn_new_actor()
    Spawning --> AttachingSensors: Actor spawned successfully
    AttachingSensors --> Active: Sensors attached
    
    Active --> Active: step(action_dict) executed
    Active --> Done: Collision OR Goal Reached OR Max Steps
    Done --> Destroyed: _clean_world() called
    Destroyed --> [*]
    
    Spawning --> Destroyed: Spawn failed after retries
    
    note right of Configured
        _actor_configs populated
        _start_pos and _end_pos set
    end note
    
    note right of Spawning
        _spawn_new_actor() (multi_env.py:743)
        Blueprint selection
        try_spawn_actor() with retries
    end note
    
    note right of AttachingSensors
        CameraManager created (945)
        CollisionSensor attached (935-937)
        LaneInvasionSensor attached (938-940)
        PathTracker initialized (918-932)
    end note
    
    note right of Active
        _step() processes actions
        Sensors collect data
        Observations returned
    end note
    
    note right of Done
        _done_dict[actor_id] = True
        early_terminate_on_collision check
        max_steps exceeded
        distance_to_goal < threshold
    end note
```

**Supported Actor Types** (defined in `_supported_active_actor_types`):
- `vehicle_4W`: Four-wheeled vehicles (cars, trucks)
- `vehicle_2W`: Two-wheeled vehicles (bicycles, motorcycles)
- `pedestrian`: Pedestrian walkers
- `traffic_light`: Traffic light controllers (existing actors, not spawned)

**Sources:** [src/macad_gym/carla/multi_env.py:299-310](), [src/macad_gym/carla/multi_env.py:743-854](), [src/macad_gym/carla/multi_env.py:856-1014](), [src/macad_gym/carla/multi_env.py:629-658]()

---

## CARLA Server Integration Architecture

The environment manages a persistent connection to a CARLA server process with support for multi-GPU configurations:

```mermaid
graph TB
    subgraph "Environment Process"
        MultiCarlaEnv["MultiCarlaEnv"]
        ClientInstance["carla.Client<br/>(multi_env.py:579)"]
    end
    
    subgraph "CARLA Server Process"
        ServerBinary["CarlaUE4.sh<br/>SERVER_BINARY (72-74)"]
        ServerPort["_server_port<br/>(multi_env.py:464)"]
        WorldInstance["carla.World<br/>(multi_env.py:595)"]
        TrafficMgrInstance["TrafficManager<br/>(multi_env.py:606)"]
    end
    
    subgraph "Configuration"
        SyncMode["sync_server<br/>(multi_env.py:328)"]
        FixedDelta["fixed_delta_seconds<br/>(multi_env.py:329)"]
        ServerMap["server_map<br/>(multi_env.py:316)"]
    end
    
    subgraph "Multi-GPU Support"
        GPUCheck{"GPU available?<br/>(multi_env.py:475)"}
        VGLRun["vglrun -d :7.X<br/>(multi_env.py:485)"]
        RenderOffScreen["-RenderOffScreen<br/>(multi_env.py:509)"]
        SingleGPU["Single GPU windowed<br/>(multi_env.py:543)"]
    end
    
    MultiCarlaEnv --> ClientInstance
    ClientInstance -->|"TCP connection"| ServerPort
    ServerPort --> ServerBinary
    
    SyncMode --> WorldInstance
    FixedDelta --> WorldInstance
    ServerMap --> WorldInstance
    
    MultiCarlaEnv --> GPUCheck
    GPUCheck -->|"Yes + vglrun"| VGLRun
    GPUCheck -->|"Yes + no vglrun"| RenderOffScreen
    GPUCheck -->|"No or fallback"| SingleGPU
    
    VGLRun --> ServerBinary
    RenderOffScreen --> ServerBinary
    SingleGPU --> ServerBinary
    
    ClientInstance --> WorldInstance
    ClientInstance --> TrafficMgrInstance
```

**Server Startup Flow:**

1. **Port Selection**: Dynamic TCP port allocation via `_get_tcp_port()` [multi_env.py:442-452]()
2. **GPU Detection**: Uses `GPUtil.getGPUs()` to detect available GPUs [multi_env.py:467]()
3. **Launch Mode Selection**: 
   - Multi-GPU with `vglrun` [multi_env.py:483-501]()
   - Headless with `-RenderOffScreen` [multi_env.py:507-523]()
   - Single GPU windowed fallback [multi_env.py:543-564]()
4. **Client Connection**: Retry loop with timeout handling [multi_env.py:577-591]()
5. **World Configuration**: Load map and set synchronous mode [multi_env.py:594-609]()

**Sources:** [src/macad_gym/carla/multi_env.py:454-627](), [src/macad_gym/carla/multi_env.py:661-682]()

---

## Sensor Architecture

Sensors are attached per-actor and provide the observation data for the environment:

```mermaid
graph LR
    subgraph "Per-Actor Sensors"
        CameraManager["CameraManager<br/>(camera_manager.py)"]
        CollisionSensor["CollisionSensor<br/>(derived_sensors.py)"]
        LaneInvasionSensor["LaneInvasionSensor<br/>(derived_sensors.py)"]
    end
    
    subgraph "CARLA Actor"
        ActorInstance["carla.Actor<br/>(Vehicle/Pedestrian)"]
    end
    
    subgraph "Sensor Data"
        ImageData["image: np.array<br/>RGB/Depth/Semseg"]
        CollisionHistory["collision_history: list<br/>vehicles/pedestrians/other"]
        LaneData["offlane/offroad: bool"]
    end
    
    subgraph "Observation Assembly"
        ReadObservation["_read_observation()<br/>(multi_env.py:1391-1554)"]
        PyMeasurements["py_measurements dict<br/>23 fields"]
        EncodeObs["_encode_obs()<br/>(multi_env.py:1067-1100)"]
    end
    
    ActorInstance --> CameraManager
    ActorInstance --> CollisionSensor
    ActorInstance --> LaneInvasionSensor
    
    CameraManager --> ImageData
    CollisionSensor --> CollisionHistory
    LaneInvasionSensor --> LaneData
    
    ImageData --> EncodeObs
    CollisionHistory --> ReadObservation
    LaneData --> ReadObservation
    ReadObservation --> PyMeasurements
    PyMeasurements --> EncodeObs
```

**Camera Types** (defined in `CAMERA_TYPES` enum):
- `rgb`: Standard RGB camera
- `depth`: Depth camera (grayscale distance)
- `semseg`: Semantic segmentation camera

**Sensor Configuration** (per actor in `_actor_configs`):
- `camera_type`: Type of camera to use [multi_env.py:953]()
- `camera_position`: Camera mounting position index [multi_env.py:954-956]()
- `collision_sensor`: "on"/"off" [multi_env.py:935-937]()
- `lane_sensor`: "on"/"off" [multi_env.py:938-940]()

**Sources:** [src/macad_gym/carla/multi_env.py:935-967](), [src/macad_gym/carla/multi_env.py:1391-1554]()

---

## Observation and Measurement Pipeline

The observation pipeline transforms raw sensor data into structured observations:

```mermaid
graph TB
    subgraph "Raw Sensor Data"
        RawImage["Raw Camera Image<br/>carla.Image"]
        VehicleTransform["Vehicle Transform<br/>position, rotation"]
        VehicleVelocity["Vehicle Velocity<br/>forward_speed"]
        CollisionEvents["Collision Events"]
        LaneEvents["Lane Invasion Events"]
    end
    
    subgraph "Measurement Assembly (_read_observation)"
        ExtractTransform["Extract position (1425-1444)"]
        CalcSpeed["Calculate forward_speed (1445-1450)"]
        GetDistance["PathTracker.get_distance_to_goal() (1514-1516)"]
        GetCommand["PathTracker.get_next_command() (1518-1522)"]
        CollisionCounts["Aggregate collision counts (1491-1510)"]
        LanePercents["Calculate offlane/offroad % (1464-1477)"]
        WeatherData["Get weather conditions (1479-1482)"]
    end
    
    subgraph "py_measurements dict (23 fields)"
        PosFields["x, y, z"]
        OrientFields["pitch, yaw, roll"]
        VelFields["forward_speed"]
        NavFields["distance_to_goal<br/>distance_to_goal_euclidean<br/>next_command"]
        CollFields["collision_vehicles<br/>collision_pedestrians<br/>collision_other"]
        LaneFields["intersection_offroad<br/>intersection_otherlane"]
        WeatherFields["weather: list[4]"]
    end
    
    subgraph "Observation Encoding (_encode_obs)"
        ImagePreprocess["preprocess_image() (1081)<br/>resize, normalize"]
        Framestack["Framestack concat (1087-1089)<br/>current + prev"]
        MeasurementEncode["Encode measurements (1093-1097)<br/>command_ordinal, speed, distance"]
    end
    
    subgraph "Final Observation"
        ImageObs["Processed Image<br/>shape: (y_res, x_res, 3*framestack)"]
        MeasObs["Measurements Tuple<br/>(command, [speed, distance])"]
        ObsDict["obs_dict[actor_id]"]
    end
    
    RawImage --> ImagePreprocess
    VehicleTransform --> ExtractTransform
    VehicleVelocity --> CalcSpeed
    CollisionEvents --> CollisionCounts
    LaneEvents --> LanePercents
    
    ExtractTransform --> PosFields
    ExtractTransform --> OrientFields
    CalcSpeed --> VelFields
    GetDistance --> NavFields
    GetCommand --> NavFields
    CollisionCounts --> CollFields
    LanePercents --> LaneFields
    WeatherData --> WeatherFields
    
    PosFields --> MeasurementEncode
    OrientFields --> MeasurementEncode
    VelFields --> MeasurementEncode
    NavFields --> MeasurementEncode
    CollFields --> MeasurementEncode
    LaneFields --> MeasurementEncode
    WeatherFields --> MeasurementEncode
    
    ImagePreprocess --> Framestack
    Framestack --> ImageObs
    MeasurementEncode --> MeasObs
    
    ImageObs --> ObsDict
    MeasObs --> ObsDict
```

**py_measurements Dictionary Fields:**

| Field Name | Type | Source | Line Reference |
|-----------|------|--------|----------------|
| `x`, `y`, `z` | float | Actor location | [1425-1444]() |
| `pitch`, `yaw`, `roll` | float | Actor rotation | [1425-1444]() |
| `forward_speed` | float | Velocity magnitude | [1445-1450]() |
| `distance_to_goal` | float | Path distance to goal | [1514-1516]() |
| `distance_to_goal_euclidean` | float | Straight-line distance | [1514-1516]() |
| `next_command` | str | Navigation command | [1518-1522]() |
| `collision_vehicles` | int | Vehicle collision count | [1491-1510]() |
| `collision_pedestrians` | int | Pedestrian collision count | [1491-1510]() |
| `collision_other` | int | Other collision count | [1491-1510]() |
| `intersection_offroad` | float | Offroad percentage | [1464-1477]() |
| `intersection_otherlane` | float | Wrong lane percentage | [1464-1477]() |
| `weather` | list[4] | [cloudiness, precipitation, deposits, wind] | [1479-1482]() |

**Sources:** [src/macad_gym/carla/multi_env.py:1391-1554](), [src/macad_gym/carla/multi_env.py:1067-1100]()

---

## Action Processing Flow

Actions are processed differently based on the `discrete_actions` configuration and control mode:

```mermaid
graph TB
    subgraph "Input Action"
        ActionInput["action<br/>(from agent)"]
    end
    
    subgraph "Action Type Check"
        DiscreteCheck{"discrete_actions?<br/>(multi_env.py:1229)"}
        DiscreteMap["Map to DISCRETE_ACTIONS<br/>(multi_env.py:174-193)"]
        ContinuousCheck["Use continuous [throttle, steer]"]
    end
    
    subgraph "Control Mode Selection"
        ControlModeCheck{"control mode?<br/>(multi_env.py:1246-1264)"}
        ManualControl["KeyboardControl<br/>parse_events() (1247-1251)"]
        AutoControl["CARLA Autopilot<br/>set_autopilot(True) (1252-1258)"]
        ModelControl["Apply action (1260-1264)"]
    end
    
    subgraph "Action Squashing"
        SquashCheck{"squash_action_logits?<br/>(multi_env.py:1234)"}
        TanhSquash["action = tanh(action)<br/>(1235-1237)"]
        ClipAction["Clip to [-1, 1] (1238-1244)"]
    end
    
    subgraph "Control Application"
        CreateControl["carla.VehicleControl<br/>(1265)"]
        SetThrottle["Set throttle/brake<br/>from action[0]"]
        SetSteer["Set steer<br/>from action[1]"]
        ApplyControl["actor.apply_control() (1266)"]
    end
    
    ActionInput --> DiscreteCheck
    DiscreteCheck -->|"Yes"| DiscreteMap
    DiscreteCheck -->|"No"| ContinuousCheck
    DiscreteMap --> ControlModeCheck
    ContinuousCheck --> SquashCheck
    SquashCheck -->|"Yes"| TanhSquash
    SquashCheck -->|"No"| ClipAction
    TanhSquash --> ControlModeCheck
    ClipAction --> ControlModeCheck
    
    ControlModeCheck -->|"manual_control"| ManualControl
    ControlModeCheck -->|"auto_control"| AutoControl
    ControlModeCheck -->|"model-driven"| ModelControl
    
    ManualControl --> CreateControl
    AutoControl --> ApplyControl
    ModelControl --> CreateControl
    
    CreateControl --> SetThrottle
    SetThrottle --> SetSteer
    SetSteer --> ApplyControl
```

**DISCRETE_ACTIONS Mapping** [multi_env.py:174-193]():
- `0`: Coast [0.0, 0.0]
- `1`: Turn left [0.0, -0.5]
- `2`: Turn right [0.0, 0.5]
- `3`: Forward [1.0, 0.0]
- `4`: Brake [-0.5, 0.0]
- `5`: Forward left [0.5, -0.05]
- `6`: Forward right [0.5, 0.05]
- `7`: Brake left [-0.5, -0.5]
- `8`: Brake right [-0.5, 0.5]

**Sources:** [src/macad_gym/carla/multi_env.py:1216-1268](), [src/macad_gym/carla/multi_env.py:174-193]()

---

## Key Constants and Enumerations

The following constants define important environment behaviors:

| Constant | Value | Purpose | Location |
|----------|-------|---------|----------|
| `RETRIES_ON_ERROR` | 2 | Number of retry attempts for spawn/reset failures | [multi_env.py:169]() |
| `DISTANCE_TO_GOAL_THRESHOLD` | 0.5 | Distance threshold for goal reached (meters) | [multi_env.py:163]() |
| `ORIENTATION_TO_GOAL_THRESHOLD` | π/4 | Orientation threshold for goal reached (radians) | [multi_env.py:166]() |
| `GROUND_Z` | 22 | Default Z coordinate for 2D positions | [multi_env.py:172]() |
| `CARLA_OUT_PATH` | ~/carla_out | Default path for image/measurement logging | [multi_env.py:67-69]() |
| `SERVER_BINARY` | ~/software/CARLA_0.9.13/CarlaUE4.sh | Path to CARLA server executable | [multi_env.py:72-74]() |

**COMMANDS_ENUM** [multi_env.py:137-143](): Maps numeric command codes to string representations used in navigation.

**WEATHERS** [multi_env.py:195-210](): Maps numeric indices to `carla.WeatherParameters` presets.

**Sources:** [src/macad_gym/carla/multi_env.py:67-210]()

---

## Summary

The MACAD-Gym core architecture centers around the `MultiCarlaEnv` class, which orchestrates:

1. **Multi-agent support** through the `MultiActorEnv` interface with per-actor dictionaries for state management
2. **Flexible configuration** with hierarchical merging of defaults, scenarios, and user-provided configs
3. **CARLA integration** with robust server lifecycle management and multi-GPU support
4. **Sensor management** with per-actor cameras, collision sensors, and lane invasion sensors
5. **Navigation and rewards** through `PathTracker` integration and pluggable reward policies
6. **Observation encoding** that assembles 23+ measurement fields with preprocessed images
7. **Action processing** supporting discrete/continuous actions and multiple control modes

This architecture enables researchers to define diverse multi-agent scenarios through configuration without modifying code, while maintaining compatibility with the OpenAI Gym interface and popular RL frameworks.

---

