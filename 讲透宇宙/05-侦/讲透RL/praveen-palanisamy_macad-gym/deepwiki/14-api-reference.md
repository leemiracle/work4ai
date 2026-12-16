<!-- source: DeepWiki mcp.deepwiki.com · repo praveen-palanisamy/macad-gym · page 14 API Reference · fetched 2026-12-07 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [setup.py](setup.py)
- [src/macad_gym/__init__.py](src/macad_gym/__init__.py)
- [src/macad_gym/carla/multi_env.py](src/macad_gym/carla/multi_env.py)
- [src/macad_gym/core/sensors/hud.py](src/macad_gym/core/sensors/hud.py)
- [src/macad_gym/envs/__init__.py](src/macad_gym/envs/__init__.py)
- [src/macad_gym/envs/intersection/__init__.py](src/macad_gym/envs/intersection/__init__.py)

</details>



This page provides comprehensive API documentation for the MACAD-Gym package. It serves as the primary reference for developers integrating MACAD-Gym into their multi-agent reinforcement learning workflows.

**Scope**: This page documents the public API surface of MACAD-Gym, including core classes, methods, data structures, and utility functions. For environment-specific details, see [Predefined Environments](#10). For creating custom environments, see [Creating Custom Environments](#11).

## API Architecture Overview

The MACAD-Gym API is organized into several layers, each providing specific functionality:

```mermaid
graph TB
    subgraph "Top-Level API"
        Registration["gym.envs.registration.register<br/>_AVAILABLE_ENVS dict"]
        ListEnvs["list_available_envs()"]
        GymMake["gym.make(env_id)"]
    end
    
    subgraph "Environment Interface"
        MultiActorEnv["MultiActorEnv<br/>Base Interface"]
        MultiCarlaEnv["MultiCarlaEnv<br/>Core Implementation"]
        ConcreteEnvs["Concrete Environment Classes<br/>HomoNcomIndePOIntrxMASS3CTWN3<br/>HeteNcomIndePOIntrxMATLS1B2C1PTWN3"]
    end
    
    subgraph "Configuration API"
        Scenarios["Scenarios.resolve_scenarios_parameter()"]
        BuildScenario["Scenarios.build_scenario()"]
        BuildMAScenario["Scenarios.build_ma_scenario()"]
        ConfigDict["DEFAULT_MULTIENV_CONFIG"]
    end
    
    subgraph "Sensor API"
        CameraManager["CameraManager<br/>__init__, set_sensor, toggle_camera"]
        CollisionSensor["CollisionSensor<br/>get_collision_history()"]
        LaneInvasionSensor["LaneInvasionSensor<br/>get_invasion_history()"]
    end
    
    subgraph "Utility API"
        PathTracker["PathTracker<br/>get_distance_to_goal()"]
        Reward["Reward.compute_reward()"]
        PreprocessImage["preprocess_image()"]
        ApplyTraffic["apply_traffic()"]
    end
    
    subgraph "Visualization API"
        Render["Render.multi_view_render()"]
        HUD["HUD.tick(), HUD.render()"]
        KeyboardControl["KeyboardControl.parse_events()"]
    end
    
    Registration --> GymMake
    ListEnvs -.lists.-> Registration
    GymMake --> ConcreteEnvs
    ConcreteEnvs --> MultiCarlaEnv
    MultiCarlaEnv --> MultiActorEnv
    
    MultiCarlaEnv --> Scenarios
    MultiCarlaEnv --> ConfigDict
    MultiCarlaEnv --> CameraManager
    MultiCarlaEnv --> CollisionSensor
    MultiCarlaEnv --> LaneInvasionSensor
    MultiCarlaEnv --> PathTracker
    MultiCarlaEnv --> Reward
    MultiCarlaEnv --> Render
    MultiCarlaEnv --> HUD
    
    Scenarios --> BuildScenario
    Scenarios --> BuildMAScenario
    
    style MultiCarlaEnv fill:#f9f9f9,stroke:#333,stroke-width:3px
    style MultiActorEnv fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Scenarios fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources**: [src/macad_gym/__init__.py:1-52](), [src/macad_gym/carla/multi_env.py:246-441](), [src/macad_gym/envs/__init__.py:1-20]()

## Core API Components

### Environment Registration and Discovery

MACAD-Gym registers environments with OpenAI Gym during package import. The registration system provides discovery and instantiation capabilities.

```mermaid
graph LR
    Import["import macad_gym"] --> InitPy["__init__.py"]
    InitPy --> AvailEnvs["_AVAILABLE_ENVS<br/>Dict[str, Dict]"]
    AvailEnvs --> RegLoop["for env_id, val in _AVAILABLE_ENVS"]
    RegLoop --> GymReg["gym.envs.registration.register<br/>id=env_id<br/>entry_point=val['entry_point']"]
    
    User["User Code"] --> ListFunc["list_available_envs()"]
    ListFunc --> AvailEnvs
    User --> GymMake["gym.make(env_id)"]
    GymMake --> GymReg
    GymMake --> EnvInstance["Environment Instance"]
    
    style AvailEnvs fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Key Functions**:

| Function | Location | Description |
|----------|----------|-------------|
| `list_available_envs()` | [src/macad_gym/__init__.py:45-51]() | Prints all registered environment IDs with descriptions |
| `gym.make(env_id)` | OpenAI Gym | Creates environment instance using registered entry point |

**Data Structures**:

- `_AVAILABLE_ENVS`: Dict mapping environment IDs to configuration dicts containing `entry_point` and `description` keys [src/macad_gym/__init__.py:21-39]()

**See Also**: [Environment Discovery and Registration](#2.3) for usage examples.

**Sources**: [src/macad_gym/__init__.py:20-51]()

### Multi-Agent Environment Interface

The `MultiActorEnv` and `MultiCarlaEnv` classes form the core environment interface, implementing the OpenAI Gym API with multi-agent extensions.

```mermaid
graph TB
    GymEnv["gym.Env<br/>Standard Gym Interface"]
    MultiActorEnv["MultiActorEnv<br/>macad_gym.multi_actor_env"]
    RLlibMA["ray.rllib.env.MultiAgentEnv<br/>Optional RLlib Support"]
    
    MultiCarlaEnv["MultiCarlaEnv<br/>src/macad_gym/carla/multi_env.py:246"]
    
    GymEnv --> MultiActorEnv
    RLlibMA -.optional.-> MultiCarlaEnv
    MultiActorEnv --> MultiCarlaEnv
    
    MultiCarlaEnv --> Methods
    
    subgraph Methods["Core Methods"]
        Init["__init__(configs=None)<br/>Initialize environment"]
        Reset["reset() -> obs_dict"]
        Step["step(action_dict) -> obs_dict, reward_dict, done_dict, info_dict"]
        Render["render(mode='human')"]
        Close["close()"]
    end
    
    subgraph Spaces["Space Definitions"]
        ActionSpace["action_space: Dict[actor_id, Space]"]
        ObsSpace["observation_space: Dict[actor_id, Space]"]
    end
    
    MultiCarlaEnv --> Spaces
    
    style MultiCarlaEnv fill:#f9f9f9,stroke:#333,stroke-width:3px
```

**Method Signatures**:

| Method | Signature | Description |
|--------|-----------|-------------|
| `__init__` | `__init__(self, configs=None)` | Initialize environment with configuration dict |
| `reset` | `reset(self) -> Dict[str, Any]` | Reset environment, returns initial observations |
| `step` | `step(self, action_dict) -> Tuple[Dict, Dict, Dict, Dict]` | Execute actions, returns obs, rewards, dones, info |
| `render` | `render(self, mode='human')` | Render current state to display |
| `close` | `close(self)` | Clean up resources and shut down |

**See Also**: [MultiCarlaEnv API](#14.1), [MultiActorEnv API](#14.2) for detailed method documentation.

**Sources**: [src/macad_gym/carla/multi_env.py:246-269](), [src/macad_gym/carla/multi_env.py:683-730](), [src/macad_gym/carla/multi_env.py:1433-1604]()

### Configuration System API

The configuration system provides flexible environment and actor configuration through nested dictionaries and scenario builders.

```mermaid
graph LR
    subgraph "Configuration Sources"
        UserConfig["User configs dict"]
        DefaultConfig["DEFAULT_MULTIENV_CONFIG"]
        ScenarioParam["scenarios parameter<br/>str | dict | list"]
    end
    
    subgraph "Resolution Process"
        ResolveScenarios["Scenarios.resolve_scenarios_parameter()"]
        BuildScenario["Scenarios.build_scenario()"]
        BuildMA["Scenarios.build_ma_scenario()"]
    end
    
    subgraph "Configuration Structure"
        EnvConfig["configs['env']<br/>server_map, render, sync_server..."]
        ActorConfigs["configs['actors']<br/>Dict[actor_id, actor_config]"]
        ScenarioConfig["configs['scenarios']<br/>map, weather, actors..."]
    end
    
    UserConfig --> ResolveScenarios
    ScenarioParam --> ResolveScenarios
    ResolveScenarios --> ScenarioConfig
    DefaultConfig --> EnvConfig
    UserConfig --> EnvConfig
    UserConfig --> ActorConfigs
    
    EnvConfig --> MultiCarlaEnvInit["MultiCarlaEnv.__init__()"]
    ActorConfigs --> MultiCarlaEnvInit
    ScenarioConfig --> MultiCarlaEnvInit
    
    style ResolveScenarios fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Key Configuration Objects**:

| Object | Type | Description |
|--------|------|-------------|
| `DEFAULT_MULTIENV_CONFIG` | `Dict` | Default configuration template [src/macad_gym/carla/multi_env.py:88-134]() |
| `configs["env"]` | `Dict` | Environment-level settings (map, render, sync mode) |
| `configs["actors"]` | `Dict[str, Dict]` | Per-actor configurations keyed by actor ID |
| `configs["scenarios"]` | `str | Dict` | Scenario specification (resolved from string or dict) |

**See Also**: [Environment Configuration](#4.1), [Actor Configuration](#4.2), [Scenarios API](#14.3).

**Sources**: [src/macad_gym/carla/multi_env.py:88-134](), [src/macad_gym/carla/multi_env.py:270-280]()

### Observation and Action Spaces

MACAD-Gym uses `gym.spaces.Dict` to represent multi-agent observation and action spaces, with each actor having its own sub-space.

```mermaid
graph TB
    subgraph "Action Space Structure"
        ActionDict["action_space: Dict"]
        DiscreteCase["discrete_actions=True"]
        ContinuousCase["discrete_actions=False"]
        
        ActionDict --> DiscreteCase
        ActionDict --> ContinuousCase
        
        DiscreteCase --> DiscreteSpace["Dict[actor_id, Discrete(9)]"]
        ContinuousCase --> BoxSpace["Dict[actor_id, Box(-1.0, 1.0, shape=(2,))]"]
    end
    
    subgraph "Observation Space Structure"
        ObsDict["observation_space: Dict"]
        SendMeas["send_measurements=True"]
        ImageOnly["send_measurements=False"]
        
        ObsDict --> SendMeas
        ObsDict --> ImageOnly
        
        SendMeas --> TupleSpace["Dict[actor_id, Tuple[<br/>  Box(image_space),<br/>  Discrete(5) (command),<br/>  Box(shape=(2,)) (speed, distance)<br/>]]"]
        ImageOnly --> ImageSpace["Dict[actor_id, Box(image_space)]"]
    end
    
    subgraph "Image Space Details"
        ImageSpaceDef["image_space"]
        UseDepth["use_depth_camera=True"]
        UseRGB["use_depth_camera=False"]
        
        ImageSpaceDef --> UseDepth
        ImageSpaceDef --> UseRGB
        
        UseDepth --> DepthBox["Box(0.0, 255.0,<br/>shape=(y_res, x_res, 1*framestack))"]
        UseRGB --> RGBBox["Box(-1.0, 1.0,<br/>shape=(y_res, x_res, 3*framestack))"]
    end
    
    style ActionDict fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ObsDict fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Discrete Actions Mapping**:

The `DISCRETE_ACTIONS` dict maps integer actions to `[throttle, steer]` pairs:

| Action ID | Throttle | Steer | Description |
|-----------|----------|-------|-------------|
| 0 | 0.0 | 0.0 | Coast |
| 1 | 0.0 | -0.5 | Turn left |
| 2 | 0.0 | 0.5 | Turn right |
| 3 | 1.0 | 0.0 | Forward |
| 4 | -0.5 | 0.0 | Brake |
| 5 | 0.5 | -0.05 | Forward left |
| 6 | 0.5 | 0.05 | Forward right |
| 7 | -0.5 | -0.5 | Brake left |
| 8 | -0.5 | 0.5 | Brake right |

**Sources**: [src/macad_gym/carla/multi_env.py:356-401](), [src/macad_gym/carla/multi_env.py:174-193]()

### Sensor API

MACAD-Gym provides sensor classes for perception and event detection.

```mermaid
graph TB
    subgraph "Camera Sensor"
        CM["CameraManager"]
        CMInit["__init__(vehicle, hud, sensor_type=0)"]
        CMSetSensor["set_sensor(sensor_idx, notify=True)"]
        CMToggle["toggle_camera()"]
        CMRender["render(display)"]
        
        CM --> CMInit
        CM --> CMSetSensor
        CM --> CMToggle
        CM --> CMRender
        
        CMCallback["Callback: _parse_image(weak_self, image)"]
        CMSetSensor -.attaches.-> CMCallback
    end
    
    subgraph "Collision Sensor"
        CS["CollisionSensor"]
        CSInit["__init__(actor, reading_frequency=0)"]
        CSHistory["get_collision_history()"]
        CSCallback["Callback: _on_collision(weak_self, event)"]
        
        CS --> CSInit
        CS --> CSHistory
        CSInit -.attaches.-> CSCallback
    end
    
    subgraph "Lane Invasion Sensor"
        LIS["LaneInvasionSensor"]
        LISInit["__init__(actor, reading_frequency=0)"]
        LISHistory["get_invasion_history()"]
        LISCallback["Callback: _on_invasion(weak_self, event)"]
        
        LIS --> LISInit
        LIS --> LISHistory
        LISInit -.attaches.-> LISCallback
    end
    
    subgraph "Camera Types"
        RGB["CAMERA_TYPES['sensor.camera.rgb']"]
        Depth["CAMERA_TYPES['sensor.camera.depth']"]
        Semseg["CAMERA_TYPES['sensor.camera.semantic_segmentation']"]
    end
    
    CMSetSensor -.selects.-> RGB
    CMSetSensor -.selects.-> Depth
    CMSetSensor -.selects.-> Semseg
    
    style CM fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CS fill:#f9f9f9,stroke:#333,stroke-width:2px
    style LIS fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Camera Manager Methods**:

| Method | Parameters | Returns | Description |
|--------|------------|---------|-------------|
| `__init__` | `vehicle, hud, sensor_type=0` | - | Initialize camera manager for vehicle |
| `set_sensor` | `sensor_idx, notify=True` | - | Switch to specified camera type |
| `toggle_camera` | - | - | Cycle through available camera types |
| `render` | `display` | - | Render camera view to pygame surface |

**Collision Sensor Methods**:

| Method | Parameters | Returns | Description |
|--------|------------|---------|-------------|
| `get_collision_history` | - | `defaultdict(int)` | Get collision intensity over time |

**Lane Invasion Sensor Methods**:

| Method | Parameters | Returns | Description |
|--------|------------|---------|-------------|
| `get_invasion_history` | - | `defaultdict(int)` | Get lane invasion events over time |

**See Also**: [Sensors API](#14.4), [Camera Manager and Sensors](#6.2).

**Sources**: [src/macad_gym/carla/multi_env.py:45-48]()

## Data Flow and Method Interactions

The following diagram shows how API methods interact during a typical training loop:

```mermaid
sequenceDiagram
    participant Agent as RL Agent
    participant Env as MultiCarlaEnv
    participant Sensors as CameraManager + CollisionSensor
    participant Planner as PathTracker
    participant RewardPolicy as Reward.compute_reward()
    participant CARLA as CARLA Server
    
    Agent->>Env: env = gym.make(env_id)
    Env->>Env: __init__(configs)
    Env->>CARLA: _init_server()
    
    Agent->>Env: obs_dict = reset()
    Env->>Env: _reset(clean_world=True)
    Env->>Env: _spawn_new_actor(actor_id)
    Env->>Sensors: attach sensors
    Env->>Planner: PathTracker.__init__(start, end)
    Env->>Env: _read_observation(actor_id)
    Env->>Agent: return obs_dict
    
    loop Training Episode
        Agent->>Env: step(action_dict)
        Env->>Env: Apply actions to actors
        Env->>CARLA: world.tick()
        CARLA->>Sensors: Trigger sensor callbacks
        Sensors->>Env: Update sensor data
        Env->>Env: _read_observation(actor_id)
        Env->>Planner: get_distance_to_goal()
        Planner-->>Env: distance
        Env->>RewardPolicy: compute_reward(prev_meas, curr_meas)
        RewardPolicy-->>Env: reward
        Env->>Env: Check done conditions
        Env->>Agent: return obs_dict, reward_dict, done_dict, info_dict
    end
    
    Agent->>Env: close()
    Env->>Env: _clean_world()
    Env->>CARLA: _clear_server_state()
```

**Key Interaction Points**:

1. **Initialization**: `gym.make()` → `__init__()` → `_init_server()` [src/macad_gym/carla/multi_env.py:454-627]()
2. **Reset**: `reset()` → `_reset()` → `_spawn_new_actor()` → sensor attachment [src/macad_gym/carla/multi_env.py:683-730](), [src/macad_gym/carla/multi_env.py:856-877]()
3. **Step**: `step()` → action application → `world.tick()` → `_read_observation()` → reward computation [src/macad_gym/carla/multi_env.py:1433-1604]()
4. **Cleanup**: `close()` → `_clean_world()` → `_clear_server_state()` [src/macad_gym/carla/multi_env.py:1650-1678]()

**Sources**: [src/macad_gym/carla/multi_env.py:246-1678]()

## Return Value Structures

### Observation Dictionary

The observation dictionary returned by `reset()` and `step()` has the following structure:

```python
obs_dict = {
    "actor_id1": observation,  # Type depends on observation_space
    "actor_id2": observation,
    ...
}
```

**When `send_measurements=False`**:
```python
observation = np.ndarray  # Shape: (y_res, x_res, channels * framestack)
```

**When `send_measurements=True`**:
```python
observation = (
    image,           # np.ndarray: (y_res, x_res, channels * framestack)
    next_command,    # int: 0-4 (COMMAND_ORDINAL)
    measurements     # np.ndarray: [forward_speed, distance_to_goal]
)
```

### Reward, Done, and Info Dictionaries

```python
reward_dict = {
    "actor_id1": float,  # Reward value
    "actor_id2": float,
    ...
}

done_dict = {
    "actor_id1": bool,   # Whether actor is done
    "actor_id2": bool,
    "__all__": bool      # True if all actors done
}

info_dict = {
    "actor_id1": {
        "py_measurements": dict,  # 23 measurement fields
        "distance_to_goal": float,
        "next_command": str,
        # ... additional diagnostics
    },
    ...
}
```

**py_measurements Dictionary Fields**:

The `py_measurements` dict in `info_dict` contains 23 fields including:

| Field | Type | Description |
|-------|------|-------------|
| `x`, `y`, `z` | float | Actor position coordinates |
| `pitch`, `yaw`, `roll` | float | Actor rotation |
| `forward_speed` | float | Forward velocity in m/s |
| `distance_to_goal` | float | Euclidean distance to goal |
| `next_command` | str | Navigation command (e.g., "GO_STRAIGHT") |
| `collision_vehicles` | float | Collision intensity with vehicles |
| `collision_pedestrians` | float | Collision intensity with pedestrians |
| `collision_other` | float | Collision intensity with other objects |
| `intersection_offroad` | float | Percentage of time offroad |
| `intersection_otherlane` | float | Percentage in wrong lane |

**Sources**: [src/macad_gym/carla/multi_env.py:1070-1189](), [src/macad_gym/carla/multi_env.py:1433-1604]()

## Constants and Enumerations

### Command Enumerations

```python
COMMANDS_ENUM = {
    0.0: "REACH_GOAL",
    5.0: "GO_STRAIGHT",
    4.0: "TURN_RIGHT",
    3.0: "TURN_LEFT",
    2.0: "LANE_FOLLOW",
}

COMMAND_ORDINAL = {
    "REACH_GOAL": 0,
    "GO_STRAIGHT": 1,
    "TURN_RIGHT": 2,
    "TURN_LEFT": 3,
    "LANE_FOLLOW": 4,
}
```

### Configuration Constants

| Constant | Value | Description |
|----------|-------|-------------|
| `DISTANCE_TO_GOAL_THRESHOLD` | 0.5 | Distance threshold for goal reached (meters) |
| `ORIENTATION_TO_GOAL_THRESHOLD` | π/4 | Orientation threshold for goal reached (radians) |
| `RETRIES_ON_ERROR` | 2 | Number of retries on spawn/reset failures |
| `GROUND_Z` | 22 | Default Z coordinate for 2D positions |

**Sources**: [src/macad_gym/carla/multi_env.py:136-172]()

## Error Handling

MACAD-Gym implements retry logic for common failure scenarios:

```mermaid
graph TD
    Start["Operation Start"]
    Try["Try Operation"]
    Success{"Success?"}
    CheckRetry{"Retries < RETRIES_ON_ERROR?"}
    Increment["Increment Retry Count"]
    CleanState["Clean Server State"]
    RaiseError["Raise RuntimeError"]
    Return["Return Success"]
    
    Start --> Try
    Try --> Success
    Success -->|Yes| Return
    Success -->|No| CheckRetry
    CheckRetry -->|Yes| Increment
    CheckRetry -->|No| RaiseError
    Increment --> CleanState
    CleanState --> Try
    
    style RaiseError fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Common Failure Points**:

1. **Actor Spawning**: If spawn location is blocked, retries up to `RETRIES_ON_ERROR` times [src/macad_gym/carla/multi_env.py:834-854]()
2. **Environment Reset**: On reset failure, performs hard reset by restarting server [src/macad_gym/carla/multi_env.py:692-704]()
3. **Server Connection**: Retries client connection with timeout [src/macad_gym/carla/multi_env.py:576-591]()

**Sources**: [src/macad_gym/carla/multi_env.py:169](), [src/macad_gym/carla/multi_env.py:692-704]()

## Environment Lifecycle

The complete lifecycle of a MACAD-Gym environment:

```mermaid
stateDiagram-v2
    [*] --> Uninitialized
    Uninitialized --> Initialized: gym.make(env_id)
    Initialized --> ServerStarting: reset()
    ServerStarting --> ActorsSpawning: _init_server()
    ActorsSpawning --> Ready: _spawn_new_actor() for all actors
    Ready --> Stepping: step(action_dict)
    Stepping --> Ready: return obs, rewards, dones, info
    Stepping --> EpisodeDone: done_dict["__all__"] == True
    EpisodeDone --> ActorsSpawning: reset() (soft reset)
    Ready --> Cleanup: close()
    EpisodeDone --> Cleanup: close()
    Cleanup --> Terminated: _clean_world() + _clear_server_state()
    Terminated --> [*]
    
    note right of ServerStarting
        Launches CARLA server process
        Connects client
        Loads world map
    end note
    
    note right of ActorsSpawning
        Spawns vehicles/pedestrians
        Attaches sensors
        Initializes path trackers
    end note
    
    note right of Stepping
        Applies actions
        Ticks simulation
        Reads sensors
        Computes rewards
    end note
```

**Sources**: [src/macad_gym/carla/multi_env.py:683-730](), [src/macad_gym/carla/multi_env.py:1433-1604](), [src/macad_gym/carla/multi_env.py:1650-1678]()

## Detailed API References

For comprehensive documentation of specific API components, refer to the following pages:

| Component | Page | Description |
|-----------|------|-------------|
| MultiCarlaEnv | [MultiCarlaEnv API](#14.1) | Complete method reference for core environment class |
| MultiActorEnv | [MultiActorEnv API](#14.2) | Base interface specification |
| Scenarios | [Scenarios API](#14.3) | Scenario configuration and building functions |
| Sensors | [Sensors API](#14.4) | Camera, collision, and lane invasion sensor APIs |
| Utilities | [Utility Functions](#14.5) | Helper functions and utilities |

## Usage Example

Basic usage pattern demonstrating the API:

```python
import gym
import macad_gym

# List available environments
macad_gym.list_available_envs()

# Create environment
env = gym.make("HomoNcomIndePOIntrxMASS3CTWN3-v0")

# Environment has multi-agent action/observation spaces
print(env.action_space)  # Dict of action spaces per actor
print(env.observation_space)  # Dict of observation spaces per actor

# Reset to get initial observations
obs_dict = env.reset()

# Training loop
done = {"__all__": False}
while not done["__all__"]:
    # Create actions for each actor
    action_dict = {
        actor_id: env.action_space[actor_id].sample()
        for actor_id in obs_dict.keys()
    }
    
    # Step environment
    obs_dict, reward_dict, done_dict, info_dict = env.step(action_dict)
    
    done = done_dict

# Clean up
env.close()
```

**Sources**: [src/macad_gym/__init__.py:45-51](), [src/macad_gym/carla/multi_env.py:683-730](), [src/macad_gym/carla/multi_env.py:1433-1604]()

---

