<!-- source: DeepWiki mcp.deepwiki.com · repo alberto-mate/CARLA-SB3-RL-Training-Environment · page 3 CARLA Environment · fetched 2026-12-07 -->

# CARLA Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [carla_env/envs/carla_route_env.py](carla_env/envs/carla_route_env.py)
- [carla_env/rewards.py](carla_env/rewards.py)
- [carla_env/state_commons.py](carla_env/state_commons.py)

</details>



This document covers the CARLA simulation environment integration that provides the core Gym-compatible interface for reinforcement learning training. The CARLA environment handles vehicle control, sensor management, route planning, and state observation within the CARLA simulation server.

For training pipeline integration, see [Core Training System](#2). For VAE-based visual processing details, see [VAE Visual Processing](#4). For environment wrapper utilities, see [CARLA Wrappers](#5.3).

## Environment Architecture Overview

The CARLA environment system integrates the CARLA simulation server with a Gym-compatible interface through several key components:

```mermaid
graph TB
    subgraph "CARLA Server Process"
        CarlaServer["CarlaUE4.sh Process<br/>Port 2000"]
        CarlaWorld["carla.World<br/>Simulation State"]
        CarlaClient["carla.Client<br/>TCP Connection"]
        
        CarlaServer --> CarlaWorld
        CarlaClient --> CarlaWorld
    end
    
    subgraph "CarlaRouteEnv Core"
        RouteEnv["CarlaRouteEnv<br/>gym.Env Interface"]
        World["World Wrapper<br/>carla_env.wrappers.World"]
        Vehicle["Vehicle Wrapper<br/>carla_env.wrappers.Vehicle"]
        
        RouteEnv --> World
        RouteEnv --> Vehicle
        World --> CarlaClient
    end
    
    subgraph "Sensor Management"
        Camera["Camera<br/>RGB/Segmentation"]
        Lidar["Lidar<br/>Point Cloud"]
        HUD["HUD<br/>Display Interface"]
        
        Camera --> Vehicle
        Lidar --> Vehicle
        RouteEnv --> HUD
    end
    
    subgraph "Route Planning"
        RouteWaypoints["route_waypoints<br/>List[Waypoint, RoadOption]"]
        Planner["compute_route_waypoints<br/>carla_env.navigation.planner"]
        
        Planner --> RouteWaypoints
        RouteEnv --> RouteWaypoints
    end
    
    subgraph "State Processing"
        RewardFn["reward_fn<br/>carla_env.rewards"]
        EncodeStateFn["encode_state_fn<br/>carla_env.state_commons"]
        ObservationSpace["observation_space<br/>gym.spaces.Dict"]
        
        RouteEnv --> RewardFn
        RouteEnv --> EncodeStateFn
        EncodeStateFn --> ObservationSpace
    end
```

Sources: [carla_env/envs/carla_route_env.py:35-177](), [carla_env/envs/carla_route_env.py:122-135]()

## CarlaRouteEnv Interface

The `CarlaRouteEnv` class serves as the primary Gym environment interface, implementing the standard `reset()`, `step()`, `render()`, and `close()` methods:

```mermaid
graph TB
    subgraph "CarlaRouteEnv Constructor Parameters"
        HostPort["host='127.0.0.1'<br/>port=2000"]
        Resolution["viewer_res=(1120,560)<br/>obs_res=(160,80)"]
        Functions["reward_fn=None<br/>encode_state_fn=None<br/>decode_vae_fn=None"]
        Sensors["activate_spectator=True<br/>activate_lidar=False"]
        Control["fps=15<br/>action_smoothing=0.0<br/>action_space_type='continuous'"]
        Mode["start_carla=True<br/>eval=False<br/>activate_render=True"]
    end
    
    subgraph "Action Space Configuration"
        ContinuousAction["action_space_type='continuous'<br/>Box([-1,0], [1,1])<br/>steer, throttle"]
        DiscreteAction["action_space_type='discrete'<br/>Discrete(4)<br/>discrete_actions dict"]
        
        Control --> ContinuousAction
        Control --> DiscreteAction
    end
    
    subgraph "Environment State"
        EpisodeState["episode_idx<br/>step_count<br/>terminal_state<br/>success_state"]
        RouteState["current_waypoint_index<br/>route_waypoints<br/>routes_completed"]
        VehicleState["distance_traveled<br/>distance_from_center<br/>speed_accum"]
        
        Functions --> EpisodeState
        Functions --> RouteState  
        Functions --> VehicleState
    end
    
    subgraph "Route Management"
        IntersectionRoutes["intersection_routes<br/>itertools.cycle"]
        EvalRoutes["eval_routes<br/>itertools.cycle"]
        NewRoute["new_route()<br/>Teleport & Generate Waypoints"]
        
        Mode --> IntersectionRoutes
        Mode --> EvalRoutes
        NewRoute --> IntersectionRoutes
        NewRoute --> EvalRoutes
    end
```

Sources: [carla_env/envs/carla_route_env.py:40-71](), [carla_env/envs/carla_route_env.py:102-108](), [carla_env/envs/carla_route_env.py:26-28]()

### Environment Initialization Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `host` | str | "127.0.0.1" | CARLA server IP address |
| `port` | int | 2000 | CARLA server port |
| `viewer_res` | tuple | (1120, 560) | Spectator camera resolution |
| `obs_res` | tuple | (160, 80) | Observation camera resolution |
| `reward_fn` | function | None | Custom reward function |
| `observation_space` | gym.spaces | None | Custom observation space |
| `encode_state_fn` | function | None | State encoding function |
| `decode_vae_fn` | function | None | VAE decoding function |
| `fps` | int | 15 | Simulation framerate |
| `action_smoothing` | float | 0.0 | Action smoothing coefficient |
| `action_space_type` | str | "continuous" | "continuous" or "discrete" |
| `eval` | bool | False | Evaluation mode flag |

Sources: [carla_env/envs/carla_route_env.py:40-71]()

## Environment Lifecycle

The environment follows a structured lifecycle from initialization through episode execution:

```mermaid
flowchart TD
    Init["__init__()<br/>CarlaRouteEnv Constructor"] --> StartCarla{"start_carla=True?"}
    StartCarla -->|Yes| LaunchServer["Launch CarlaUE4.sh<br/>subprocess.Popen"]
    StartCarla -->|No| ConnectClient
    LaunchServer --> WaitServer["time.sleep(5)<br/>Wait for Server"]
    WaitServer --> ConnectClient["carla.Client(host, port)<br/>self.client.set_timeout(60)"]
    
    ConnectClient --> CreateWorld["World(self.client)<br/>World Wrapper Creation"]
    CreateWorld --> ConfigSettings["settings.synchronous_mode=True<br/>settings.fixed_delta_seconds=1/fps"]
    ConfigSettings --> CreateVehicle["Vehicle(world, spawn_point)<br/>Vehicle Wrapper Creation"]
    CreateVehicle --> CreateSensors["Camera, Lidar, HUD<br/>Sensor Initialization"]
    CreateSensors --> FirstReset["reset()<br/>Initial Episode Reset"]
    
    FirstReset --> NewRoute["new_route()<br/>Generate Route Waypoints"]
    NewRoute --> SpawnVehicle["vehicle.set_transform()<br/>Teleport to Start"]
    SpawnVehicle --> Ready["Environment Ready<br/>Return Observation"]
    
    Ready --> StepLoop{"step(action)"}
    StepLoop --> ProcessAction["Process Action<br/>Update Vehicle Control"]
    ProcessAction --> WorldTick["world.tick()<br/>Advance Simulation"]
    WorldTick --> UpdateState["Update Waypoint Index<br/>Calculate Metrics"]
    UpdateState --> CallReward["reward_fn(self)<br/>Calculate Reward"]
    CallReward --> EncodeState["encode_state_fn(self)<br/>Generate Observation"]
    EncodeState --> CheckTerminal{"Terminal or Success?"}
    CheckTerminal -->|No| StepLoop
    CheckTerminal -->|Yes| EpisodeEnd["Episode Complete<br/>Return Final State"]
    
    EpisodeEnd --> ResetCall["reset() Called"]
    ResetCall --> NewRoute
```

Sources: [carla_env/envs/carla_route_env.py:74-92](), [carla_env/envs/carla_route_env.py:179-208](), [carla_env/envs/carla_route_env.py:314-426]()

## Route and Waypoint Management

The environment uses predefined route sets for training and evaluation scenarios:

### Route Configuration

```python
# Training routes (intersection scenarios)
intersection_routes = itertools.cycle([
    (57, 81), (70, 11), (70, 12), (78, 68), (74, 41), 
    (42, 73), (71, 62), (74, 40), (71, 77), (6, 12), 
    (65, 52), (63, 80)
])

# Evaluation routes  
eval_routes = itertools.cycle([
    (48, 21), (0, 72), (28, 83), (61, 39)
])
```

### Route Generation Process

The `new_route()` method handles route generation and vehicle placement:

1. **Route Selection**: Alternates between intersection routes and random routes during training
2. **Waypoint Computation**: Uses `compute_route_waypoints()` from the navigation planner
3. **Route Validation**: Ensures route length > 1 waypoint
4. **Vehicle Teleportation**: Places vehicle at start waypoint
5. **Physics Reset**: Disables/enables physics simulation for clean spawn

Sources: [carla_env/envs/carla_route_env.py:26-28](), [carla_env/envs/carla_route_env.py:210-240]()

## Action Processing and Vehicle Control

The environment supports both continuous and discrete action spaces:

### Continuous Action Space
- **Dimensions**: 2D Box space `[-1, 0]` to `[1, 1]`
- **Components**: `[steer, throttle]`
- **Steer Range**: -1.0 (full left) to 1.0 (full right)  
- **Throttle Range**: 0.0 (no throttle) to 1.0 (full throttle)

### Discrete Action Space
- **Dimensions**: 4 discrete actions
- **Mapping**: `{0: [-1, 1], 1: [0, 1], 2: [1, 1], 3: [0, 0]}`
- **Actions**: Left+Throttle, Forward+Throttle, Right+Throttle, Stop

### Action Smoothing
Actions can be smoothed using exponential filtering via the `smooth_action()` function with the `action_smoothing` parameter (0.0 = no smoothing, 1.0 = maximum smoothing).

Sources: [carla_env/envs/carla_route_env.py:30-32](), [carla_env/envs/carla_route_env.py:103-107](), [carla_env/envs/carla_route_env.py:327-334]()

## State Observation and Metrics

The environment tracks comprehensive state information for reward calculation and observation encoding:

### Core Metrics Tracked
| Metric | Description | Usage |
|--------|-------------|-------|
| `distance_traveled` | Total distance in meters | Success condition, reward |
| `distance_from_center` | Distance from lane center | Reward calculation |
| `center_lane_deviation` | Accumulated center deviation | Performance metric |
| `speed_accum` | Accumulated speed values | Average speed calculation |
| `current_waypoint_index` | Progress along route | Route completion tracking |
| `routes_completed` | Fractional route completion | Progress metric |

### Terminal Conditions
- **Collision**: Vehicle contacts non-road objects
- **Route Completion**: Reaches final waypoint (evaluation mode)
- **Max Distance**: Travels `max_distance` meters (training mode) 
- **Lane Invasion**: Configurable via reward functions
- **Manual Exit**: ESC key pressed during rendering

### Success Conditions  
- **Route Completion**: Successfully reaches end waypoint
- **Distance Achievement**: Travels maximum configured distance

Sources: [carla_env/envs/carla_route_env.py:194-202](), [carla_env/envs/carla_route_env.py:374-390](), [carla_env/envs/carla_route_env.py:501-511]()

## Integration with Reward and State Systems

The environment integrates with external reward and state processing systems:

### Reward Function Integration
- **Interface**: `reward_fn(env)` -> `float`
- **Timing**: Called every step after state updates
- **Access**: Full environment state via `env` parameter
- **Implementation**: See [Reward Functions](#3.2)

### State Encoding Integration  
- **Interface**: `encode_state_fn(env)` -> `dict`
- **Purpose**: Converts raw environment state to RL observation
- **VAE Support**: Optional visual encoding via `decode_vae_fn`
- **Implementation**: See [State Processing](#3.3)

### Observation Space Configuration
The observation space is dynamically configured based on the state encoding function and can include:
- VAE latent vectors
- Vehicle measurements (steer, throttle, speed, angle)
- Maneuver classifications
- Waypoint sequences
- Camera imagery (RGB/segmentation)
- Goal vectors and distances

Sources: [carla_env/envs/carla_route_env.py:394-401](), [carla_env/envs/carla_route_env.py:108](), [carla_env/state_commons.py:56-77]()

---

