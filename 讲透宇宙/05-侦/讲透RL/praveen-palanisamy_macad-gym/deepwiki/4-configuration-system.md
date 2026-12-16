<!-- source: DeepWiki mcp.deepwiki.com · repo praveen-palanisamy/macad-gym · page 4 Configuration System · fetched 2026-12-07 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/macad_gym/carla/config.json](src/macad_gym/carla/config.json)
- [src/macad_gym/carla/multi_env.py](src/macad_gym/carla/multi_env.py)
- [src/macad_gym/carla/scenarios.py](src/macad_gym/carla/scenarios.py)
- [src/macad_gym/carla/spawn_control.py](src/macad_gym/carla/spawn_control.py)
- [src/macad_gym/core/controllers/traffic.py](src/macad_gym/core/controllers/traffic.py)
- [src/macad_gym/core/maps/nodeid_coord_map.py](src/macad_gym/core/maps/nodeid_coord_map.py)
- [src/macad_gym/core/sensors/hud.py](src/macad_gym/core/sensors/hud.py)

</details>



## Purpose and Scope

The Configuration System in MACAD-Gym provides a flexible mechanism for defining multi-agent driving environments without modifying code. It controls all aspects of environment initialization, actor behavior, sensor configuration, reward functions, and scenario selection.

This page provides an overview of the configuration architecture and resolution process. For detailed parameter documentation, see [Environment Configuration](#4.1) and [Actor Configuration](#4.2). For scenario-specific configuration, see [Scenarios and Maps](#5).

## Configuration Structure

MACAD-Gym configurations are structured as nested dictionaries with three primary sections:

```mermaid
graph TB
    Config["Configuration Dictionary"]
    
    Config --> Scenarios["scenarios<br/>(str, dict, or list)"]
    Config --> Env["env<br/>(dict)"]
    Config --> Actors["actors<br/>(dict)"]
    
    Scenarios --> ScenarioName["Scenario name string<br/>'DEFAULT_SCENARIO_TOWN1'"]
    Scenarios --> ScenarioDict["Scenario dict<br/>{map, actors, weather...}"]
    Scenarios --> ScenarioList["List of scenarios<br/>[scenario1, scenario2...]"]
    
    Env --> ServerMap["server_map"]
    Env --> RenderSettings["render, render_x_res, render_y_res"]
    Env --> SimSettings["sync_server, fixed_delta_seconds"]
    Env --> ObsSettings["x_res, y_res, framestack"]
    Env --> ActionSettings["discrete_actions, squash_action_logits"]
    
    Actors --> Actor1["actor_id1: {...}"]
    Actors --> Actor2["actor_id2: {...}"]
    Actors --> ActorN["actor_idN: {...}"]
    
    Actor1 --> ActorType["type: vehicle_4W/2W/pedestrian"]
    Actor1 --> ActorSensors["camera_type, collision_sensor, lane_sensor"]
    Actor1 --> ActorReward["reward_function: corl2017/lane_keep"]
    Actor1 --> ActorControl["manual_control, auto_control, enable_planner"]
    Actor1 --> ActorLogging["log_images, log_measurements"]
```

**Sources:** [src/macad_gym/carla/multi_env.py:88-134](), [src/macad_gym/carla/config.json:1-64]()

## Configuration Sources and Resolution

Configurations can originate from multiple sources and are resolved in a hierarchical manner:

```mermaid
graph LR
    subgraph "Configuration Sources"
        UserDict["User-Provided Dictionary<br/>gym.make(..., configs={...})"]
        JSONFile["JSON Configuration File<br/>config.json"]
        Default["DEFAULT_MULTIENV_CONFIG<br/>(fallback)"]
        PredefinedScenario["Predefined Scenario<br/>Scenarios.SSUI3C_TOWN3"]
    end
    
    subgraph "Resolution Process"
        Resolve["Scenarios.resolve_scenarios_parameter"]
        Merge["Configuration Merger<br/>(in MultiCarlaEnv.__init__)"]
    end
    
    subgraph "Final Configuration"
        FinalScenario["_scenario_config"]
        FinalEnv["_env_config"]
        FinalActors["_actor_configs"]
    end
    
    UserDict --> Merge
    JSONFile --> Merge
    Default --> Merge
    
    UserDict --> Resolve
    PredefinedScenario --> Resolve
    
    Resolve --> FinalScenario
    Merge --> FinalEnv
    Merge --> FinalActors
    
    FinalScenario --> MultiCarlaEnv["MultiCarlaEnv Instance"]
    FinalEnv --> MultiCarlaEnv
    FinalActors --> MultiCarlaEnv
```

**Sources:** [src/macad_gym/carla/multi_env.py:247-280](), [src/macad_gym/carla/scenarios.py:352-369]()

### DEFAULT_MULTIENV_CONFIG

The base configuration template is defined in `DEFAULT_MULTIENV_CONFIG`, which provides sensible defaults for all required parameters:

| Section | Key Parameters | Default Values |
|---------|---------------|----------------|
| `scenarios` | Scenario specification | `"DEFAULT_SCENARIO_TOWN1"` |
| `env` | Map, rendering, synchronization | Town01, 800x600 render, sync mode ON |
| `actors` | Single vehicle configuration | RGB camera, corl2017 reward, sensors ON |

When `MultiCarlaEnv` is instantiated without a configuration, this default is used.

**Sources:** [src/macad_gym/carla/multi_env.py:88-134]()

### Scenario Resolution

The `scenarios` parameter is flexible and accepts three formats:

1. **String**: Name of a predefined scenario (e.g., `"SSUI3C_TOWN3"`)
2. **Dictionary**: Direct scenario specification with `map`, `actors`, `weather_distribution`, etc.
3. **List**: Multiple scenarios for random selection per episode

```mermaid
graph TD
    Input["scenarios parameter"]
    
    Input --> CheckType{Parameter Type?}
    
    CheckType -->|str| LookupStr["Scenarios.get_scenario_parameter<br/>(lookup in Scenarios.local_map)"]
    CheckType -->|dict| DirectDict["Return dict directly"]
    CheckType -->|list| LookupList["Iterate list, resolve each<br/>scenario name"]
    
    LookupStr --> ScenarioDict["Scenario dictionary"]
    DirectDict --> ScenarioDict
    LookupList --> ScenarioList["List of scenario dicts"]
    
    ScenarioDict --> Store["_scenario_config"]
    ScenarioList --> Store
```

The resolution is performed by `Scenarios.resolve_scenarios_parameter()` which is called during `MultiCarlaEnv.__init__()`.

**Sources:** [src/macad_gym/carla/scenarios.py:352-369](), [src/macad_gym/carla/multi_env.py:274-276]()

## Configuration Flow in Environment Initialization

The configuration system integrates tightly with `MultiCarlaEnv` initialization:

```mermaid
sequenceDiagram
    participant User
    participant MultiCarlaEnv
    participant Scenarios
    participant Config as "_env_config<br/>_actor_configs<br/>_scenario_config"
    
    User->>MultiCarlaEnv: __init__(configs)
    
    alt configs is None
        MultiCarlaEnv->>MultiCarlaEnv: Use DEFAULT_MULTIENV_CONFIG
    end
    
    MultiCarlaEnv->>Scenarios: resolve_scenarios_parameter(configs["scenarios"])
    Scenarios-->>MultiCarlaEnv: Resolved scenario config
    
    MultiCarlaEnv->>Config: Store _scenario_config
    MultiCarlaEnv->>Config: Store _env_config = configs["env"]
    MultiCarlaEnv->>Config: Store _actor_configs = configs["actors"]
    
    MultiCarlaEnv->>MultiCarlaEnv: Validate manual_control count <= 1
    MultiCarlaEnv->>MultiCarlaEnv: Extract env settings<br/>(_server_map, _render, _discrete_actions...)
    MultiCarlaEnv->>MultiCarlaEnv: Setup action_space from _actor_configs
    MultiCarlaEnv->>MultiCarlaEnv: Setup observation_space from _actor_configs
    MultiCarlaEnv->>MultiCarlaEnv: Setup pos_coor_map from map
    
    MultiCarlaEnv-->>User: Environment ready
```

**Sources:** [src/macad_gym/carla/multi_env.py:247-440]()

## Configuration Categories

### Environment-Level Configuration

Environment-level settings in the `env` section control global simulation parameters:

- **Map and Server**: `server_map` specifies the CARLA world
- **Rendering**: `render`, `render_x_res`, `render_y_res` control visualization
- **Observation Processing**: `x_res`, `y_res`, `framestack` define observation dimensions
- **Action Space**: `discrete_actions` determines discrete vs continuous actions
- **Synchronization**: `sync_server`, `fixed_delta_seconds` ensure deterministic simulation

See [Environment Configuration](#4.1) for complete details.

**Sources:** [src/macad_gym/carla/multi_env.py:88-108](), [src/macad_gym/carla/multi_env.py:316-329]()

### Actor-Level Configuration

Each actor in the `actors` section has independent configuration:

- **Type**: `type` specifies actor class (vehicle_4W, vehicle_2W, pedestrian, traffic_light)
- **Sensors**: `camera_type`, `collision_sensor`, `lane_sensor` define sensor suite
- **Behavior**: `enable_planner`, `manual_control`, `auto_control` control decision-making
- **Rewards**: `reward_function` selects reward computation policy
- **Logging**: `log_images`, `log_measurements` enable data recording

Actor configurations support heterogeneous multi-agent scenarios where each actor can have different sensors, reward functions, and behaviors.

See [Actor Configuration](#4.2) for complete details.

**Sources:** [src/macad_gym/carla/multi_env.py:109-133](), [src/macad_gym/carla/multi_env.py:280-310]()

### Scenario Configuration

Scenarios define the driving task through start/end positions, map selection, and environmental conditions:

- **Map**: CARLA town (Town01-04)
- **Actor Positions**: Start and end locations per actor (coordinates or node IDs)
- **Traffic**: Number of NPC vehicles and pedestrians
- **Weather**: Weather conditions for variation
- **Episode Length**: `max_steps` for episode termination

Scenarios can be predefined (34+ included in `Scenarios` class) or defined dynamically.

See [Scenarios and Maps](#5) for detailed scenario documentation.

**Sources:** [src/macad_gym/carla/scenarios.py:18-34](), [src/macad_gym/carla/scenarios.py:37-375]()

## Configuration Usage Patterns

### Pattern 1: Using Predefined Scenarios

```python
import gym
env = gym.make("HomoNcomIndePOIntrxMASS3CTWN3-v0")
# Uses built-in scenario configuration
```

This pattern relies on the environment's registered default configuration, which references a predefined scenario.

### Pattern 2: Custom Configuration Dictionary

```python
configs = {
    "scenarios": "SSUI3C_TOWN3",  # Predefined scenario
    "env": {
        "server_map": "/Game/Carla/Maps/Town03",
        "discrete_actions": True,
        "sync_server": True,
        "fixed_delta_seconds": 0.05
    },
    "actors": {
        "car1": {
            "type": "vehicle_4W",
            "camera_type": "rgb",
            "reward_function": "corl2017",
            "collision_sensor": "on"
        }
    }
}
env = MultiCarlaEnv(configs)
```

### Pattern 3: JSON Configuration File

```python
import json
with open("config.json") as f:
    configs = json.load(f)
env = MultiCarlaEnv(configs)
```

The JSON file structure mirrors the dictionary structure shown in Pattern 2.

**Sources:** [src/macad_gym/carla/config.json:1-64]()

## Configuration Validation

During initialization, `MultiCarlaEnv` performs several validation checks:

1. **Manual Control Limit**: At most one actor can have `manual_control=True`, and only vehicles support manual control
2. **Actor Type Validation**: Actor types must be in `_supported_active_actor_types` or `_supported_passive_actor_types`
3. **Map Compatibility**: The specified map must exist in `MAP_TO_COORDS_MAPPING` for coordinate resolution

Validation failures raise `ValueError` or `AssertionError` with descriptive messages.

**Sources:** [src/macad_gym/carla/multi_env.py:283-310]()

## Action and Observation Space Construction

The configuration system directly influences action and observation spaces:

```mermaid
graph TB
    subgraph "Configuration Inputs"
        EnvConfig["env config<br/>(discrete_actions, use_depth_camera,<br/>send_measurements, framestack)"]
        ActorConfigs["actor configs<br/>(per-actor settings)"]
    end
    
    subgraph "Space Construction"
        ActionCheck{discrete_actions?}
        ActionSpace["action_space = Dict"]
        
        ObsCheck{send_measurements?}
        ObsSpace["observation_space = Dict"]
        
        ImageSpace["_image_space<br/>(Box with x_res, y_res, framestack)"]
        MeasurementSpace["Tuple[image, command, measurements]"]
        ImageOnlySpace["Image Box only"]
    end
    
    EnvConfig --> ActionCheck
    ActorConfigs --> ActionCheck
    
    ActionCheck -->|True| DiscreteActions["Discrete(9) per actor"]
    ActionCheck -->|False| ContinuousActions["Box(-1, 1, shape=(2,)) per actor"]
    
    DiscreteActions --> ActionSpace
    ContinuousActions --> ActionSpace
    
    EnvConfig --> ObsCheck
    EnvConfig --> ImageSpace
    
    ObsCheck -->|True| MeasurementSpace
    ObsCheck -->|False| ImageOnlySpace
    
    ImageSpace --> MeasurementSpace
    ImageSpace --> ImageOnlySpace
    
    MeasurementSpace --> ObsSpace
    ImageOnlySpace --> ObsSpace
    
    ActionSpace --> Env["MultiCarlaEnv<br/>.action_space<br/>.observation_space"]
    ObsSpace --> Env
```

**Sources:** [src/macad_gym/carla/multi_env.py:356-401]()

## Configuration Storage and Access

Configuration values are stored as instance attributes in `MultiCarlaEnv`:

| Configuration | Storage Location | Usage |
|---------------|-----------------|--------|
| Full config dicts | `_scenario_config`, `_env_config`, `_actor_configs` | Reference for dynamic access |
| Environment settings | `_server_map`, `_render`, `_discrete_actions`, etc. | Direct attribute access throughout class |
| Actor settings | Accessed via `_actor_configs[actor_id]` | Per-actor operations during spawn and step |
| Coordinate mapping | `pos_coor_map` | Resolved from map name using `MAP_TO_COORDS_MAPPING` |

This dual storage approach (both dict and attributes) optimizes for both flexibility and performance.

**Sources:** [src/macad_gym/carla/multi_env.py:278-440]()

## Integration with Runtime Systems

The configuration system interfaces with multiple runtime components:

```mermaid
graph TB
    Config["Configuration System"]
    
    Config --> ServerInit["Server Initialization<br/>_init_server()"]
    Config --> ActorSpawn["Actor Spawning<br/>_spawn_new_actor()"]
    Config --> SensorSetup["Sensor Setup<br/>CameraManager, CollisionSensor"]
    Config --> RewardComp["Reward Computation<br/>Reward.compute_reward()"]
    Config --> PathPlan["Path Planning<br/>PathTracker, GlobalRoutePlanner"]
    Config --> RenderSys["Rendering System<br/>Render.multi_view_render()"]
    
    ServerInit --> MapLoad["world.load_world(server_map)"]
    ServerInit --> SyncMode["world.apply_settings(sync_server)"]
    
    ActorSpawn --> ActorType["Filter blueprints by actor type"]
    ActorSpawn --> StartPos["Spawn at start position from scenario"]
    
    SensorSetup --> CameraType["Set camera_type from actor config"]
    SensorSetup --> CollisionEnable["Attach if collision_sensor='on'"]
    
    RewardComp --> RewardFunc["Select reward_function"]
    
    PathPlan --> EnablePlanner["Create if enable_planner=True"]
    PathPlan --> EndPos["Use end position from scenario"]
    
    RenderSys --> RenderFlag["Only if render=True"]
    RenderSys --> RenderRes["Use render_x_res, render_y_res"]
```

**Sources:** [src/macad_gym/carla/multi_env.py:454-627](), [src/macad_gym/carla/multi_env.py:743-854](), [src/macad_gym/carla/multi_env.py:934-976]()

## Configuration Hierarchy and Merging

The configuration system supports hierarchical merging where specific configurations override defaults. The merge priority is:

1. **Highest Priority**: User-provided configuration dictionary
2. **Medium Priority**: JSON configuration file (if used)
3. **Lowest Priority**: `DEFAULT_MULTIENV_CONFIG`

However, explicit merging logic is primarily implemented at the scenario level through `resolve_scenarios_parameter()`. For environment and actor configurations, the user-provided values directly replace defaults rather than being merged.

For detailed information on configuration merging behavior, see [Configuration Hierarchy and Merging](#4.3).

**Sources:** [src/macad_gym/carla/multi_env.py:270-280](), [src/macad_gym/carla/scenarios.py:352-369]()

## Example: Multi-Agent Configuration

Here is a complete example showing heterogeneous multi-agent configuration:

```python
configs = {
    "scenarios": {
        "map": "Town03",
        "actors": {
            "car1": {"start": [170.5, 80, 0.4], "end": [144, 59, 0]},
            "car2": {"start": [188, 59, 0.4], "end": [167, 75.7, 0.13]},
            "pedestrian1": {"start": [158, 75, 0.4], "end": [185, 71, 0]}
        },
        "weather_distribution": [0],
        "max_steps": 500
    },
    "env": {
        "server_map": "/Game/Carla/Maps/Town03",
        "render": True,
        "discrete_actions": True,
        "sync_server": True,
        "fixed_delta_seconds": 0.05
    },
    "actors": {
        "car1": {
            "type": "vehicle_4W",
            "camera_type": "rgb",
            "reward_function": "corl2017",
            "enable_planner": True,
            "collision_sensor": "on",
            "lane_sensor": "on"
        },
        "car2": {
            "type": "vehicle_4W",
            "camera_type": "semseg",  # Different sensor
            "reward_function": "lane_keep",  # Different reward
            "enable_planner": True,
            "collision_sensor": "on",
            "lane_sensor": "off"  # Different sensor config
        },
        "pedestrian1": {
            "type": "pedestrian",
            "enable_planner": False,
            "auto_control": True  # Pedestrian uses autopilot
        }
    }
}

env = MultiCarlaEnv(configs)
```

This configuration demonstrates:
- Custom scenario with mixed actor types
- Heterogeneous sensor configurations (RGB vs semantic segmentation)
- Different reward functions per actor
- Varied sensor enablement per actor

**Sources:** [src/macad_gym/carla/scenarios.py:62-84](), [src/macad_gym/carla/config.json:1-64]()

## Summary

The MACAD-Gym Configuration System provides:

1. **Flexibility**: Multiple input formats (string, dict, list, JSON)
2. **Hierarchical Structure**: Clear separation of env, actor, and scenario settings
3. **Extensibility**: Easy to add new scenarios and configuration parameters
4. **Heterogeneity**: Support for diverse multi-agent setups with per-actor configuration
5. **Validation**: Runtime checks ensure configuration consistency
6. **Integration**: Deep integration with all environment subsystems

The system enables researchers to rapidly prototype diverse experimental scenarios without code modification, supporting both homogeneous and heterogeneous multi-agent reinforcement learning research.

---

