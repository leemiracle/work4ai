<!-- source: DeepWiki mcp.deepwiki.com · repo cjy1992/gym-carla · page 4 Configuration and Parameters · fetched 2026-12-07 -->

# Configuration and Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_carla/envs/carla_env.py](gym_carla/envs/carla_env.py)
- [test.py](test.py)

</details>



This document provides a comprehensive guide to configuring the gym-carla environment through the `params` dictionary. The configuration system controls all aspects of the simulation including CARLA server connection, actor spawning, sensor setup, observation generation, and task behavior.

For basic usage examples, see [Quick Start Guide](#1.2). For environment lifecycle details, see [CarlaEnv Core Environment](#2).

## Parameter Structure Overview

The gym-carla environment is configured through a single `params` dictionary passed to the `CarlaEnv` constructor. This dictionary contains all necessary parameters to customize the simulation environment, from basic connection settings to advanced perception features.

**Parameter Flow Through System Components**

```mermaid
flowchart TD
    subgraph "Configuration Input"
        PARAMS["params dict<br/>Test Configuration"]
        TEST_PY["test.py<br/>Example Parameters"]
    end
    
    subgraph "CarlaEnv Initialization"
        INIT["CarlaEnv.__init__()<br/>Parameter Processing"]
        VALIDATION["Parameter Validation<br/>Default Value Setting"]
    end
    
    subgraph "System Component Configuration"
        SERVER["CARLA Server Connection<br/>port, town"]
        WORLD["World Setup<br/>weather, sync mode"]
        ACTORS["Actor Spawning<br/>vehicle/walker counts"]
        SENSORS["Sensor Configuration<br/>camera, lidar, collision"]
        RENDER["Rendering System<br/>display_size, obs_range"]
        ACTION["Action Space Setup<br/>discrete/continuous"]
        OBS["Observation Space<br/>multi-modal outputs"]
    end
    
    subgraph "Runtime Usage"
        RESET["env.reset()<br/>Apply spawn settings"]
        STEP["env.step()<br/>Apply control settings"]
        REWARD["Reward Calculation<br/>Apply behavior parameters"]
    end
    
    PARAMS --> INIT
    TEST_PY --> PARAMS
    INIT --> VALIDATION
    
    VALIDATION --> SERVER
    VALIDATION --> WORLD  
    VALIDATION --> ACTORS
    VALIDATION --> SENSORS
    VALIDATION --> RENDER
    VALIDATION --> ACTION
    VALIDATION --> OBS
    
    SERVER --> RESET
    ACTORS --> RESET
    ACTION --> STEP
    OBS --> STEP
    RENDER --> REWARD
    
    style PARAMS fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    style INIT fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
```

Sources: [gym_carla/envs/carla_env.py:30-149](), [test.py:14-40]()

## Core Simulation Parameters

These parameters control fundamental simulation behavior and CARLA server interaction.

| Parameter | Type | Default/Example | Description |
|-----------|------|-----------------|-------------|
| `port` | int | `2000` | CARLA server connection port |
| `town` | str | `'Town03'` | CARLA map to load |
| `dt` | float | `0.1` | Fixed simulation timestep (seconds) |
| `max_time_episode` | int | `1000` | Maximum steps per episode |
| `max_ego_spawn_times` | int | `200` | Max attempts to spawn ego vehicle |

**CARLA Server Integration**

```mermaid
graph LR
    subgraph "Configuration"
        PORT["params['port']<br/>2000"]
        TOWN["params['town']<br/>'Town03'"]
        DT["params['dt']<br/>0.1"]
    end
    
    subgraph "CarlaEnv Methods"
        INIT_SERVER["client = carla.Client('localhost', port)<br/>world = client.load_world(town)"]
        SYNC_MODE["settings.fixed_delta_seconds = dt<br/>settings.synchronous_mode = True"]
        WORLD_TICK["world.tick()<br/>Advance simulation"]
    end
    
    PORT --> INIT_SERVER
    TOWN --> INIT_SERVER
    DT --> SYNC_MODE
    SYNC_MODE --> WORLD_TICK
```

Sources: [gym_carla/envs/carla_env.py:88-91](), [gym_carla/envs/carla_env.py:134-136](), [gym_carla/envs/carla_env.py:278]()

## Actor Spawning Configuration

Controls the number and behavior of vehicles and pedestrians in the simulation environment.

| Parameter | Type | Default/Example | Description |
|-----------|------|-----------------|-------------|
| `number_of_vehicles` | int | `100` | Surrounding vehicles to spawn |
| `number_of_walkers` | int | `0` | Pedestrians to spawn |
| `ego_vehicle_filter` | str | `'vehicle.lincoln*'` | Blueprint filter for ego vehicle |

The spawning system uses these parameters during environment reset to populate the world with traffic actors.

Sources: [gym_carla/envs/carla_env.py:34-35](), [gym_carla/envs/carla_env.py:107](), [gym_carla/envs/carla_env.py:162-186]()

## Action Space Configuration

Defines whether the environment uses discrete or continuous control inputs and their respective ranges.

### Discrete Action Space

| Parameter | Type | Example | Description |
|-----------|------|---------|-------------|
| `discrete` | bool | `True` | Enable discrete action space |
| `discrete_acc` | list | `[-3.0, 0.0, 3.0]` | Available acceleration values |
| `discrete_steer` | list | `[-0.2, 0.0, 0.2]` | Available steering values |

### Continuous Action Space

| Parameter | Type | Example | Description |
|-----------|------|---------|-------------|
| `discrete` | bool | `False` | Enable continuous action space |
| `continuous_accel_range` | list | `[-3.0, 3.0]` | Acceleration bounds |
| `continuous_steer_range` | list | `[-0.3, 0.3]` | Steering angle bounds |

**Action Processing Pipeline**

```mermaid
flowchart TD
    subgraph "Configuration"
        DISCRETE_FLAG["params['discrete']<br/>True/False"]
        DISC_ACC["params['discrete_acc']<br/>[-3.0, 0.0, 3.0]"]
        DISC_STEER["params['discrete_steer']<br/>[-0.2, 0.0, 0.2]"]
        CONT_ACC["params['continuous_accel_range']<br/>[-3.0, 3.0]"]
        CONT_STEER["params['continuous_steer_range']<br/>[-0.3, 0.3]"]
    end
    
    subgraph "Action Space Creation"
        CHECK_DISCRETE{"discrete?"}
        DISCRETE_SPACE["spaces.Discrete(n_acc * n_steer)"]
        CONTINUOUS_SPACE["spaces.Box(low, high)"]
    end
    
    subgraph "Action Processing in step()"
        ACTION_INPUT["action from agent"]
        DISCRETE_DECODE["acc = discrete_act[0][action//n_steer]<br/>steer = discrete_act[1][action%n_steer]"]
        CONTINUOUS_DECODE["acc = action[0]<br/>steer = action[1]"]
        THROTTLE_BRAKE["throttle = clip(acc/3, 0, 1)<br/>brake = clip(-acc/8, 0, 1)"]
        VEHICLE_CONTROL["carla.VehicleControl(throttle, steer, brake)"]
    end
    
    DISCRETE_FLAG --> CHECK_DISCRETE
    CHECK_DISCRETE -->|True| DISCRETE_SPACE
    CHECK_DISCRETE -->|False| CONTINUOUS_SPACE
    DISC_ACC --> DISCRETE_SPACE
    DISC_STEER --> DISCRETE_SPACE
    CONT_ACC --> CONTINUOUS_SPACE
    CONT_STEER --> CONTINUOUS_SPACE
    
    ACTION_INPUT --> CHECK_DISCRETE
    CHECK_DISCRETE -->|True| DISCRETE_DECODE
    CHECK_DISCRETE -->|False| CONTINUOUS_DECODE
    DISCRETE_DECODE --> THROTTLE_BRAKE
    CONTINUOUS_DECODE --> THROTTLE_BRAKE
    THROTTLE_BRAKE --> VEHICLE_CONTROL
```

Sources: [gym_carla/envs/carla_env.py:61-70](), [gym_carla/envs/carla_env.py:258-276]()

## Observation Space Configuration

Controls the multi-modal observation system including visual sensors and state information.

### Core Observation Parameters

| Parameter | Type | Default/Example | Description |
|-----------|------|-----------------|-------------|
| `obs_range` | float | `32` | Observation range in meters |
| `lidar_bin` | float | `0.125` | LiDAR discretization resolution |
| `d_behind` | float | `12` | Distance behind ego vehicle |
| `display_size` | int | `256` | Rendering resolution |
| `display_route` | bool | `True` | Show planned waypoints |

### Observation Dictionary Structure

The environment generates a dictionary observation with the following keys:

```python
obs = {
    'camera': np.uint8[obs_size, obs_size, 3],    # RGB camera image
    'lidar': np.uint8[obs_size, obs_size, 3],     # LiDAR birdeye view  
    'birdeye': np.uint8[obs_size, obs_size, 3],   # Semantic birdeye view
    'state': np.float32[4],                       # [lateral_dis, heading_error, speed, vehicle_front]
}
```

Sources: [gym_carla/envs/carla_env.py:40-43](), [gym_carla/envs/carla_env.py:71-84](), [gym_carla/envs/carla_env.py:581-586]()

## PIXOR Configuration

Optional advanced perception features for object detection and scene understanding.

| Parameter | Type | Default/Example | Description |
|-----------|------|-----------------|-------------|
| `pixor` | bool | `False` | Enable PIXOR observations |
| `pixor_size` | int | `64` | PIXOR output resolution |

When enabled, PIXOR adds these observation keys:

```python
pixor_obs = {
    'roadmap': np.uint8[obs_size, obs_size, 3],      # Road network map
    'vh_clas': np.float32[pixor_size, pixor_size, 1], # Vehicle classification
    'vh_regr': np.float32[pixor_size, pixor_size, 6], # Vehicle regression
    'pixor_state': np.float32[5],                     # [x, y, cos_yaw, sin_yaw, speed]
}
```

Sources: [gym_carla/envs/carla_env.py:48-52](), [gym_carla/envs/carla_env.py:77-83](), [gym_carla/envs/carla_env.py:588-594]()

## Task Mode Configuration

Defines different driving scenarios and their specific behaviors.

| Parameter | Type | Options | Description |
|-----------|------|---------|-------------|
| `task_mode` | str | `'random'`, `'roundabout'` | Scenario type |

### Task Mode Behaviors

**Random Mode**: Ego vehicle spawns at random locations with random destinations.

**Roundabout Mode**: Specialized for Town03 roundabout scenarios with predefined destinations.

```mermaid
graph TD
    subgraph "Task Configuration"
        TASK_MODE["params['task_mode']"]
    end
    
    subgraph "Random Mode"
        RANDOM_SPAWN["transform = random.choice(spawn_points)"]
        NO_DEST["self.dests = None"]
    end
    
    subgraph "Roundabout Mode" 
        FIXED_SPAWN["self.start = [52.1+random(-5,5), -4.2, 178.66]"]
        FIXED_DEST["self.dests = [[4.46,-61.46,0], [-49.53,-2.89,0],<br/>[-6.48,55.47,0], [35.96,3.33,0]]"]
    end
    
    TASK_MODE -->|"'random'"| RANDOM_SPAWN
    TASK_MODE -->|"'random'"| NO_DEST
    TASK_MODE -->|"'roundabout'"| FIXED_SPAWN
    TASK_MODE -->|"'roundabout'"| FIXED_DEST
```

Sources: [gym_carla/envs/carla_env.py:37](), [gym_carla/envs/carla_env.py:55-58](), [gym_carla/envs/carla_env.py:202-207]()

## Reward Function Parameters

Control the reward calculation components for reinforcement learning training.

| Parameter | Type | Default/Example | Description |
|-----------|------|-----------------|-------------|
| `desired_speed` | float | `8` | Target speed in m/s |
| `out_lane_thres` | float | `2.0` | Lane departure threshold |

### Reward Components

The reward function combines multiple components:

- **Speed tracking**: `-abs(speed - desired_speed)`
- **Collision penalty**: `-1` if collision detected
- **Steering penalty**: `-steer²`  
- **Lane departure**: `-1` if `|lateral_distance| > out_lane_thres`
- **Speed limit**: `-1` if longitudinal speed exceeds `desired_speed`
- **Lateral acceleration**: `-|steer| × longitudinal_speed²`

Sources: [gym_carla/envs/carla_env.py:45](), [gym_carla/envs/carla_env.py:44](), [gym_carla/envs/carla_env.py:598-634]()

## Route Planning Parameters

Configure waypoint generation and navigation behavior.

| Parameter | Type | Default/Example | Description |
|-----------|------|-----------------|-------------|
| `max_waypt` | int | `12` | Maximum waypoints to generate |
| `max_past_step` | int | `1` | History steps for actor tracking |

Sources: [gym_carla/envs/carla_env.py:39](), [gym_carla/envs/carla_env.py:33](), [gym_carla/envs/carla_env.py:249]()

## Example Configuration

The complete parameter dictionary from the test example:

```python
params = {
    # Core simulation
    'port': 2000,
    'town': 'Town03', 
    'dt': 0.1,
    'max_time_episode': 1000,
    'max_ego_spawn_times': 200,
    
    # Actor spawning
    'number_of_vehicles': 100,
    'number_of_walkers': 0,
    'ego_vehicle_filter': 'vehicle.lincoln*',
    
    # Action space
    'discrete': False,
    'discrete_acc': [-3.0, 0.0, 3.0],
    'discrete_steer': [-0.2, 0.0, 0.2], 
    'continuous_accel_range': [-3.0, 3.0],
    'continuous_steer_range': [-0.3, 0.3],
    
    # Observation space
    'display_size': 256,
    'obs_range': 32,
    'lidar_bin': 0.125,
    'd_behind': 12,
    'display_route': True,
    
    # Route planning
    'max_past_step': 1,
    'max_waypt': 12,
    
    # Task mode
    'task_mode': 'random',
    
    # Reward parameters
    'desired_speed': 8,
    'out_lane_thres': 2.0,
    
    # PIXOR (optional)
    'pixor': False,
    'pixor_size': 64,
}
```

Sources: [test.py:14-40]()

---

