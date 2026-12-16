<!-- source: DeepWiki mcp.deepwiki.com · repo praveen-palanisamy/macad-gym · page 11 Creating Custom Environments · fetched 2026-12-07 -->

# Creating Custom Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/macad_gym/carla/multi_env.py](src/macad_gym/carla/multi_env.py)
- [src/macad_gym/core/sensors/hud.py](src/macad_gym/core/sensors/hud.py)
- [src/macad_gym/envs/hete/ncom/inde/po/intrx/ma/traffic_light_signal_1b2c1p_town03.py](src/macad_gym/envs/hete/ncom/inde/po/intrx/ma/traffic_light_signal_1b2c1p_town03.py)
- [src/macad_gym/envs/homo/ncom/inde/po/intrx/ma/stop_sign_3c_town03.py](src/macad_gym/envs/homo/ncom/inde/po/intrx/ma/stop_sign_3c_town03.py)
- [src/macad_gym/envs/intersection/urban_2_car_1_ped.json](src/macad_gym/envs/intersection/urban_2_car_1_ped.json)
- [src/macad_gym/envs/intersection/urban_2_car_1_ped.py](src/macad_gym/envs/intersection/urban_2_car_1_ped.py)
- [src/macad_gym/envs/intersection/urban_signal_intersection_3c.json](src/macad_gym/envs/intersection/urban_signal_intersection_3c.json)
- [src/macad_gym/envs/intersection/urban_signal_intersection_3c.py](src/macad_gym/envs/intersection/urban_signal_intersection_3c.py)
- [src/macad_gym/envs/urban_2car.py](src/macad_gym/envs/urban_2car.py)

</details>



This page guides developers through creating custom multi-agent autonomous driving environments in MACAD-Gym. Custom environments enable researchers to define new scenarios, actor configurations, and experimental conditions tailored to specific research objectives.

For information about using existing predefined scenarios, see [Predefined Scenarios](#5.2). For details on the scenario configuration system itself, see [Scenario System Overview](#5.1). For custom reward functions specifically, see [Custom Reward Functions](#11.3).

## Overview

MACAD-Gym provides two primary approaches for creating custom environments:

1. **Direct Instantiation**: Pass a custom configuration dictionary to `MultiCarlaEnv`
2. **Environment Subclassing**: Create a subclass of `MultiCarlaEnv` with predefined configurations

Both approaches utilize the same underlying configuration system defined in [src/macad_gym/carla/multi_env.py:88-134]().

### When to Create Custom Environments

Create custom environments when you need to:
- Define new intersection layouts or driving scenarios
- Configure heterogeneous actor types (e.g., mixing vehicles, pedestrians, bicycles)
- Customize sensor suites per actor
- Implement domain-specific reward functions
- Control spawn positions and goal locations precisely
- Adjust simulation parameters (time step, rendering, synchronization)

**Sources**: [src/macad_gym/carla/multi_env.py:246-268]()

## Configuration Structure

All MACAD-Gym environments are defined through a configuration dictionary with three top-level keys: `scenarios`, `env`, and `actors`.

```mermaid
graph TB
    ConfigDict["Configuration Dictionary"]
    
    ConfigDict --> Scenarios["scenarios<br/>(string or dict)"]
    ConfigDict --> Env["env<br/>(dict)"]
    ConfigDict --> Actors["actors<br/>(dict)"]
    
    Scenarios --> ScenarioRef["Predefined scenario name<br/>e.g., 'SSUI3C_TOWN3'"]
    Scenarios --> ScenarioDict["Custom scenario dict<br/>with map, actors, start/end"]
    
    Env --> ServerMap["server_map: '/Game/Carla/Maps/TownXX'"]
    Env --> Render["render: bool"]
    Env --> Resolution["x_res, y_res, render_x_res, render_y_res"]
    Env --> Actions["discrete_actions: bool"]
    Env --> Sync["sync_server: bool<br/>fixed_delta_seconds: float"]
    Env --> Planner["enable_planner: bool"]
    
    Actors --> ActorId1["actor_id (e.g., 'car1')"]
    Actors --> ActorId2["actor_id (e.g., 'pedestrian1')"]
    
    ActorId1 --> ActorType["type: 'vehicle_4W'/'vehicle_2W'/<br/>'pedestrian'/'traffic_light'"]
    ActorId1 --> ActorSensors["camera_type: 'rgb'/'depth'/'semseg'<br/>collision_sensor: 'on'/'off'<br/>lane_sensor: 'on'/'off'"]
    ActorId1 --> ActorBehavior["enable_planner: bool<br/>auto_control: bool<br/>manual_control: bool"]
    ActorId1 --> ActorReward["reward_function: 'corl2017'/<br/>'lane_keep'/'custom'"]
    ActorId1 --> ActorScenario["scenarios: scenario name<br/>(optional override)"]
```

**Sources**: [src/macad_gym/carla/multi_env.py:88-134](), [src/macad_gym/carla/multi_env.py:270-280]()

### Configuration Hierarchy

The configuration system supports hierarchical overrides:

1. **DEFAULT_MULTIENV_CONFIG** provides base defaults
2. **Environment-level config** (`env` key) applies to all actors
3. **Actor-level config** (`actors[actor_id]` key) overrides environment settings for specific actors
4. **Scenario references** can be specified at environment or actor level

**Sources**: [src/macad_gym/carla/multi_env.py:88-134](), [src/macad_gym/carla/multi_env.py:274-280]()

## Environment Subclassing Pattern

The standard pattern for creating custom environments involves subclassing `MultiCarlaEnv` and defining a configuration dictionary in the `__init__` method.

### Basic Template

```python
from macad_gym.carla.multi_env import MultiCarlaEnv

class CustomEnvironment(MultiCarlaEnv):
    def __init__(self):
        self.configs = {
            "scenarios": "SCENARIO_NAME",  # or custom dict
            "env": {
                "server_map": "/Game/Carla/Maps/Town03",
                "render": True,
                "discrete_actions": True,
                "enable_planner": True,
                "sync_server": True,
                "fixed_delta_seconds": 0.05,
                # ... additional env settings
            },
            "actors": {
                "actor1": {
                    "type": "vehicle_4W",
                    "camera_type": "rgb",
                    "collision_sensor": "on",
                    "reward_function": "corl2017",
                    # ... additional actor settings
                },
                # ... additional actors
            }
        }
        super(CustomEnvironment, self).__init__(self.configs)
```

**Sources**: [src/macad_gym/envs/homo/ncom/inde/po/intrx/ma/stop_sign_3c_town03.py:7-93]()

### Complete Example: StopSign3CarTown03

The following diagram shows the configuration structure for the `StopSign3CarTown03` environment:

```mermaid
graph TB
    Class["StopSign3CarTown03<br/>MultiCarlaEnv"]
    
    Class --> Init["__init__()"]
    Init --> ConfigDict["self.configs dict"]
    Init --> SuperInit["super().__init__(self.configs)"]
    
    ConfigDict --> Scenario["scenarios: 'SSUI3C_TOWN3'"]
    ConfigDict --> EnvConfig["env config"]
    ConfigDict --> ActorConfigs["actors config"]
    
    EnvConfig --> Map["server_map: Town03"]
    EnvConfig --> Display["render: True<br/>render_x_res: 800<br/>render_y_res: 600"]
    EnvConfig --> Obs["x_res: 168<br/>y_res: 168<br/>framestack: 1"]
    EnvConfig --> Action["discrete_actions: True"]
    EnvConfig --> Sim["sync_server: True<br/>fixed_delta_seconds: 0.05"]
    EnvConfig --> Nav["enable_planner: True"]
    EnvConfig --> View["spectator_loc: [140, 68, 9]"]
    
    ActorConfigs --> Car1["car1"]
    ActorConfigs --> Car2["car2"]
    ActorConfigs --> Car3["car3"]
    
    Car1 --> C1Type["type: 'vehicle_4W'"]
    Car1 --> C1Sensors["camera_type: 'rgb'<br/>collision_sensor: 'on'<br/>lane_sensor: 'on'"]
    Car1 --> C1Behavior["enable_planner: True<br/>auto_control: False<br/>manual_control: False"]
    Car1 --> C1Reward["reward_function: 'corl2017'"]
    Car1 --> C1Scenario["scenarios: 'SSUI3C_TOWN3_CAR1'"]
    Car1 --> C1Term["early_terminate_on_collision: True"]
    
    Car2 --> C2Config["Similar configuration<br/>scenarios: 'SSUI3C_TOWN3_CAR2'"]
    Car3 --> C3Config["Similar configuration<br/>scenarios: 'SSUI3C_TOWN3_CAR3'"]
```

**Sources**: [src/macad_gym/envs/homo/ncom/inde/po/intrx/ma/stop_sign_3c_town03.py:7-93]()

## Heterogeneous Actor Configurations

MACAD-Gym supports heterogeneous environments with different actor types. The `TrafficLightSignal1B2C1PTown03` environment demonstrates mixing vehicles, bicycles, and pedestrians.

### Actor Types

| Actor Type | Configuration Value | Supported Features |
|------------|-------------------|-------------------|
| 4-Wheel Vehicle | `"vehicle_4W"` | Full sensor suite, autopilot, planner |
| 2-Wheel Vehicle | `"vehicle_2W"` | Full sensor suite, autopilot, planner |
| Pedestrian | `"pedestrian"` | Cameras, collision sensors (no autopilot) |
| Traffic Light | `"traffic_light"` | Read-only state access, no spawning |

**Sources**: [src/macad_gym/carla/multi_env.py:299-309](), [src/macad_gym/carla/multi_env.py:755-783]()

### Heterogeneous Environment Example

```mermaid
graph TB
    TrafficLight["TrafficLightSignal1B2C1PTown03"]
    
    TrafficLight --> Scenario["scenarios: 'SUI1B2C1P_TOWN3'"]
    TrafficLight --> EnvCfg["env: Town03, render enabled"]
    TrafficLight --> Actors["actors: 4 heterogeneous actors"]
    
    Actors --> Car1["car1<br/>type: 'vehicle_4W'<br/>auto_control: True"]
    Actors --> Car2["car2<br/>type: 'vehicle_4W'<br/>auto_control: True"]
    Actors --> Ped1["pedestrian1<br/>type: 'pedestrian'<br/>auto_control: False"]
    Actors --> Bike1["bike1<br/>type: 'vehicle_2W'<br/>auto_control: True"]
    
    Car1 --> C1Sensors["RGB camera<br/>Collision sensor<br/>Lane sensor"]
    Car2 --> C2Sensors["RGB camera<br/>Collision sensor<br/>Lane sensor"]
    Ped1 --> P1Sensors["RGB camera<br/>Collision sensor<br/>Lane sensor"]
    Bike1 --> B1Sensors["RGB camera<br/>Collision sensor<br/>Lane sensor"]
```

**Sources**: [src/macad_gym/envs/hete/ncom/inde/po/intrx/ma/traffic_light_signal_1b2c1p_town03.py:7-118]()

## Key Configuration Parameters

### Environment-Level Parameters

The following table lists critical environment-level configuration parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `server_map` | string | `"/Game/Carla/Maps/Town01"` | CARLA map to load (Town01-04) |
| `render` | bool | `True` | Enable pygame visualization |
| `x_res`, `y_res` | int | `84` | Observation image dimensions |
| `render_x_res`, `render_y_res` | int | `800`, `600` | Pygame window dimensions |
| `framestack` | int | `1` | Number of frames to stack in observations |
| `discrete_actions` | bool | `True` | Use discrete (9 actions) vs continuous control |
| `use_depth_camera` | bool | `False` | Use depth camera instead of RGB |
| `send_measurements` | bool | `False` | Include measurements in observation space |
| `enable_planner` | bool | `True` | Enable global route planner |
| `sync_server` | bool | `True` | Run CARLA in synchronous mode |
| `fixed_delta_seconds` | float | `0.05` | Simulation time step (seconds) |
| `spectator_loc` | list[float] | None | Fixed spectator camera position [x, y, z] |

**Sources**: [src/macad_gym/carla/multi_env.py:88-108](), [src/macad_gym/carla/multi_env.py:316-329]()

### Actor-Level Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `type` | string | `"vehicle_4W"` | Actor type (see Actor Types table) |
| `enable_planner` | bool | `True` | Enable PathTracker for this actor |
| `camera_type` | string | `"rgb"` | Camera sensor type: `"rgb"`, `"depth"`, `"semseg"`, `"lidar"` |
| `camera_position` | int | `0` | Camera mount position index |
| `collision_sensor` | string | `"on"` | Enable collision sensor: `"on"` or `"off"` |
| `lane_sensor` | string | `"on"` | Enable lane invasion sensor: `"on"` or `"off"` |
| `manual_control` | bool | `False` | Enable keyboard control (max 1 actor) |
| `auto_control` | bool | `False` | Enable CARLA autopilot |
| `reward_function` | string | `"corl2017"` | Reward function: `"corl2017"`, `"lane_keep"`, or custom |
| `early_terminate_on_collision` | bool | `True` | Terminate episode on collision |
| `log_images` | bool | `False` | Save images to disk |
| `log_measurements` | bool | `False` | Log measurements to file |
| `scenarios` | string | None | Override scenario for this actor |

**Sources**: [src/macad_gym/carla/multi_env.py:109-133](), [src/macad_gym/carla/multi_env.py:284-294]()

## Step-by-Step Environment Creation

### 1. Define Configuration Dictionary

Start by defining the configuration structure. You can reference existing scenarios or define custom spawn/goal positions:

```python
custom_configs = {
    "scenarios": "SSUI3C_TOWN3",  # Use predefined scenario
    # OR define custom scenario inline:
    # "scenarios": {
    #     "map": "/Game/Carla/Maps/Town03",
    #     "actors": {
    #         "car1": {"start": [x1, y1, z1], "end": [x2, y2, z2]},
    #         # ...
    #     }
    # },
    "env": {
        "server_map": "/Game/Carla/Maps/Town03",
        "render": True,
        "discrete_actions": True,
        "sync_server": True,
        "fixed_delta_seconds": 0.05,
    },
    "actors": {
        "car1": {
            "type": "vehicle_4W",
            "camera_type": "rgb",
            "collision_sensor": "on",
            "reward_function": "corl2017",
        }
    }
}
```

**Sources**: [src/macad_gym/carla/multi_env.py:270-280](), [src/macad_gym/carla/scenarios.py]()

### 2. Create Environment Class

Subclass `MultiCarlaEnv` and initialize with your configuration:

```python
class MyCustomEnv(MultiCarlaEnv):
    def __init__(self):
        self.configs = custom_configs
        super(MyCustomEnv, self).__init__(self.configs)
```

The `super().__init__()` call triggers the following initialization sequence:

```mermaid
sequenceDiagram
    participant User
    participant CustomEnv as "MyCustomEnv"
    participant MultiCarlaEnv
    participant Scenarios
    participant Registry as "Action/Obs Spaces"
    
    User->>CustomEnv: __init__()
    CustomEnv->>CustomEnv: Define self.configs
    CustomEnv->>MultiCarlaEnv: super().__init__(self.configs)
    
    MultiCarlaEnv->>Scenarios: resolve_scenarios_parameter()
    Scenarios-->>MultiCarlaEnv: Resolved scenario config
    
    MultiCarlaEnv->>MultiCarlaEnv: Parse env config<br/>(_env_config)
    MultiCarlaEnv->>MultiCarlaEnv: Parse actor configs<br/>(_actor_configs)
    
    MultiCarlaEnv->>MultiCarlaEnv: Validate manual_control count
    
    MultiCarlaEnv->>Registry: Define action_space<br/>(Dict of Discrete or Box)
    MultiCarlaEnv->>Registry: Define observation_space<br/>(Dict of Box or Tuple)
    
    MultiCarlaEnv->>MultiCarlaEnv: Initialize HUD, Render
    MultiCarlaEnv->>MultiCarlaEnv: Set internal state dicts
    
    MultiCarlaEnv-->>CustomEnv: Initialized instance
    CustomEnv-->>User: env instance
```

**Sources**: [src/macad_gym/carla/multi_env.py:246-439](), [src/macad_gym/carla/multi_env.py:356-401]()

### 3. Optional: Register with OpenAI Gym

To make your environment discoverable via `gym.make()`, register it in your package's `__init__.py`:

```python
from gym.envs.registration import register

register(
    id='MyCustomEnv-v0',
    entry_point='my_package.envs:MyCustomEnv',
    kwargs={}
)
```

**Sources**: [src/macad_gym/__init__.py]()

### 4. Usage Example

Once created, use your custom environment like any other MACAD-Gym environment:

```python
env = MyCustomEnv()
# OR if registered:
# env = gym.make('MyCustomEnv-v0')

obs = env.reset()

action_dict = {actor_id: action for actor_id in env._actor_configs.keys()}
obs, rewards, dones, info = env.step(action_dict)
```

**Sources**: [src/macad_gym/envs/homo/ncom/inde/po/intrx/ma/stop_sign_3c_town03.py:96-130]()

## Configuration from JSON Files

MACAD-Gym supports loading configurations from JSON files, enabling environment definition without code changes.

### JSON Configuration Structure

```json
{
    "scenarios": "SUIC3_TOWN3",
    "env": {
        "server_map": "/Game/Carla/Maps/Town03",
        "render": true,
        "discrete_actions": true,
        "sync_server": true,
        "fixed_delta_seconds": 0.05
    },
    "actors": {
        "car1": {
            "type": "vehicle_4W",
            "camera_type": "rgb",
            "collision_sensor": "on",
            "reward_function": "corl2017"
        }
    }
}
```

**Sources**: [src/macad_gym/envs/intersection/urban_signal_intersection_3c.json:1-90]()

### Loading JSON Configuration

```python
import json

with open("my_custom_env.json") as f:
    configs = json.load(f)

env = MultiCarlaEnv(configs)
```

**Sources**: [src/macad_gym/envs/intersection/urban_2_car_1_ped.json]()

## Actor Spawning and Scenario Integration

When creating custom environments, understanding the actor spawning process is critical for debugging spawn failures and collision issues.

```mermaid
graph TB
    Config["Actor Configuration"]
    
    Config --> ScenarioRef["scenarios parameter"]
    ScenarioRef --> LoadScenario["_load_scenario()"]
    LoadScenario --> ResolvePos["Extract start/end positions"]
    
    ResolvePos --> StartPos["self._start_pos[actor_id]"]
    ResolvePos --> EndPos["self._end_pos[actor_id]"]
    
    StartPos --> SpawnActor["_spawn_new_actor(actor_id)"]
    
    SpawnActor --> CheckType{"Actor Type"}
    CheckType -->|vehicle_4W| Filter4W["Filter 4-wheel blueprints"]
    CheckType -->|vehicle_2W| Filter2W["Filter 2-wheel blueprints"]
    CheckType -->|pedestrian| FilterPed["Filter pedestrian blueprints"]
    CheckType -->|traffic_light| FindTL["Find nearest traffic light"]
    
    Filter4W --> RandomBP["Random blueprint selection"]
    Filter2W --> RandomBP
    FilterPed --> RandomBP
    
    RandomBP --> CreateTransform["Create carla.Transform<br/>from start position"]
    CreateTransform --> TrySpawn["world.try_spawn_actor()"]
    
    TrySpawn --> Retry{"Spawn Success?"}
    Retry -->|No| WaitRetry["Wait and retry<br/>(RETRIES_ON_ERROR)"]
    WaitRetry --> TrySpawn
    Retry -->|Yes| RegisterActor["Register with traffic manager"]
    
    FindTL --> RegisterActor
    
    RegisterActor --> AttachSensors["Attach sensors<br/>(cameras, collision, lane)"]
    AttachSensors --> InitTracker["Initialize PathTracker"]
    InitTracker --> Done["Actor ready"]
```

**Sources**: [src/macad_gym/carla/multi_env.py:743-854](), [src/macad_gym/carla/multi_env.py:856-932]()

### Position Specification Formats

Actor positions can be specified in two formats:

1. **Coordinate Format**: `[x, y, z]` or `[x, y, z, yaw]` in meters
2. **Node ID Format**: Integer node ID mapped via `MAP_TO_COORDS_MAPPING`

The scenario resolution system handles both formats transparently.

**Sources**: [src/macad_gym/carla/multi_env.py:404](), [src/macad_gym/core/maps/nodeid_coord_map.py]()

## Common Customization Patterns

### Pattern 1: Per-Actor Scenario Override

Different actors can reference different scenario configurations, useful for heterogeneous spawning:

```python
"actors": {
    "car1": {
        "scenarios": "SSUI3C_TOWN3_CAR1",  # Custom spawn for car1
        # ... other config
    },
    "car2": {
        "scenarios": "SSUI3C_TOWN3_CAR2",  # Custom spawn for car2
        # ... other config
    }
}
```

**Sources**: [src/macad_gym/envs/homo/ncom/inde/po/intrx/ma/stop_sign_3c_town03.py:37]()

### Pattern 2: Mixed Control Modes

Combine model-driven, autopilot, and manual control in one environment:

```python
"actors": {
    "car1": {
        "manual_control": False,  # Model-driven
        "auto_control": False
    },
    "car2": {
        "manual_control": False,  # Autopilot NPC
        "auto_control": True
    },
    "car3": {
        "manual_control": True,   # Keyboard control (max 1)
        "auto_control": False
    }
}
```

**Sources**: [src/macad_gym/carla/multi_env.py:282-294](), [src/macad_gym/envs/hete/ncom/inde/po/intrx/ma/traffic_light_signal_1b2c1p_town03.py:38-39]()

### Pattern 3: Sensor Suite Customization

Configure different sensor modalities per actor:

```python
"actors": {
    "car1": {
        "camera_type": "rgb",
        "use_depth_camera": False,
        "collision_sensor": "on",
        "lane_sensor": "on"
    },
    "car2": {
        "camera_type": "semseg",  # Semantic segmentation
        "use_depth_camera": False,
        "collision_sensor": "on",
        "lane_sensor": "off"
    }
}
```

**Sources**: [src/macad_gym/carla/multi_env.py:953](), [src/macad_gym/core/sensors/camera_manager.py]()

### Pattern 4: Observation Space Customization

Control observation structure via `send_measurements` and `framestack`:

```python
"env": {
    "send_measurements": True,   # Include measurements in obs
    "framestack": 2              # Stack 2 frames
}
```

This produces observation space: `Tuple([Box(image), Discrete(command), Box(speed, distance)])`

**Sources**: [src/macad_gym/carla/multi_env.py:383-401]()

## Testing Custom Environments

The standard test pattern for custom environments:

```python
if __name__ == "__main__":
    env = MyCustomEnv()
    configs = env.configs
    
    for ep in range(2):
        obs = env.reset()
        
        # Initialize action dict
        action_dict = {}
        for actor_id in configs["actors"].keys():
            if env._discrete_actions:
                action_dict[actor_id] = 3  # Forward action
            else:
                action_dict[actor_id] = [1.0, 0.0]  # throttle, steer
        
        # Run episode
        done = {"__all__": False}
        while not done["__all__"]:
            obs, reward, done, info = env.step(action_dict)
            # Update action_dict based on obs/info if needed
    
    env.close()
```

**Sources**: [src/macad_gym/envs/homo/ncom/inde/po/intrx/ma/stop_sign_3c_town03.py:96-130](), [src/macad_gym/envs/hete/ncom/inde/po/intrx/ma/traffic_light_signal_1b2c1p_town03.py:121-157]()

## Error Handling and Debugging

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| Spawn failure | Collision with existing actor | Adjust spawn positions, increase retry count |
| Manual control validation error | Multiple actors with `manual_control: True` | Only one actor can have manual control |
| Unsupported actor type | Invalid `type` field value | Use supported types: `vehicle_4W`, `vehicle_2W`, `pedestrian`, `traffic_light` |
| Scenario not found | Invalid scenario name | Check `Scenarios.local_map` or define custom scenario dict |
| Map not loaded | Invalid `server_map` path | Use valid CARLA map path: `/Game/Carla/Maps/Town01` through `Town04` |

**Sources**: [src/macad_gym/carla/multi_env.py:282-294](), [src/macad_gym/carla/multi_env.py:755-758](), [src/macad_gym/carla/multi_env.py:834-854]()

### Retry Mechanism

MACAD-Gym implements automatic retry logic with `RETRIES_ON_ERROR = 2` for:
- Actor spawning failures
- Server initialization failures
- Reset operation failures

**Sources**: [src/macad_gym/carla/multi_env.py:169](), [src/macad_gym/carla/multi_env.py:692-704](), [src/macad_gym/carla/multi_env.py:834-850]()

## Related Pages

For more detailed information on specific aspects of custom environment creation:

- **Defining New Scenarios**: [Defining New Scenarios](#11.1) - Creating custom scenario configurations with spawn/goal positions
- **Custom Reward Functions**: [Custom Reward Functions](#11.3) - Implementing domain-specific reward functions
- **Configuration Hierarchy**: [Configuration Hierarchy and Merging](#4.3) - Understanding config resolution order
- **Actor Types and Management**: [Actor Lifecycle and Management](#3.3) - Details on actor spawning and lifecycle
- **Scenario System**: [Scenario System Overview](#5.1) - Complete scenario system documentation

**Sources**: [src/macad_gym/carla/multi_env.py:246-439](), [src/macad_gym/carla/scenarios.py](), [src/macad_gym/carla/reward.py]()

---

