<!-- source: DeepWiki mcp.deepwiki.com · repo cjy1992/gym-carla · page 2 CarlaEnv Core Environment · fetched 2026-12-07 -->

# CarlaEnv Core Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_carla/__init__.py](gym_carla/__init__.py)
- [gym_carla/envs/__init__.py](gym_carla/envs/__init__.py)
- [gym_carla/envs/carla_env.py](gym_carla/envs/carla_env.py)

</details>



The `CarlaEnv` class serves as the primary OpenAI Gym wrapper for the CARLA autonomous driving simulator. This environment provides a standardized reinforcement learning interface for training autonomous driving agents with multi-modal observations including camera images, LiDAR point clouds, bird's-eye view representations, and vehicle state vectors.

This document covers the core `CarlaEnv` implementation, its initialization process, episode lifecycle, and integration with CARLA server components. For information about observation space details, see [Observation Space](#2.1). For action processing and vehicle control, see [Action Space and Control](#2.2). For reward computation and episode termination logic, see [Rewards and Termination](#2.3).

## Class Structure and Initialization

The `CarlaEnv` class inherits from `gym.Env` and manages the complete simulation environment lifecycle. The initialization process establishes the CARLA server connection, configures sensors and actors, and sets up rendering systems.

### CarlaEnv Architecture

```mermaid
classDiagram
    class CarlaEnv {
        +__init__(params)
        +reset() 
        +step(action)
        +seed(seed)
        +render(mode)
        -_init_renderer()
        -_set_synchronous_mode(sync)
        -_get_obs()
        -_get_reward()
        -_terminal()
        -_clear_all_actors(filters)
        -_try_spawn_ego_vehicle_at(transform)
        -_try_spawn_random_vehicle_at(transform)
        -_try_spawn_random_walker_at(transform)
        -_get_actor_polygons(filt)
        -_create_vehicle_bluepprint(filter)
    }
    
    class BirdeyeRender {
        +render(display, types)
        +set_hero(ego, ego_id)
    }
    
    class RoutePlanner {
        +run_step()
    }
    
    CarlaEnv --> BirdeyeRender : "birdeye_render"
    CarlaEnv --> RoutePlanner : "routeplanner"
    CarlaEnv --> carla_World : "world"
    CarlaEnv --> carla_Client : "client"
```

**Sources:** [gym_carla/envs/carla_env.py:27-670]()

### Initialization Components

The `__init__` method configures the environment through a comprehensive parameter dictionary and establishes connections to external systems:

| Component | Purpose | Key Parameters |
|-----------|---------|----------------|
| CARLA Connection | Establishes TCP connection to simulator | `port`, `town` |
| Sensor Configuration | Sets up camera, LiDAR, collision sensors | `obs_size`, `obs_range`, `lidar_bin` |
| Actor Management | Configures vehicle and pedestrian spawning | `number_of_vehicles`, `number_of_walkers` |
| Action/Observation Spaces | Defines RL interface | `discrete`, `pixor`, action ranges |
| Rendering System | Initializes pygame display and birdeye renderer | `display_size`, `display_route` |

**Sources:** [gym_carla/envs/carla_env.py:30-149]()

## Core Environment Lifecycle

The environment follows the standard OpenAI Gym pattern with CARLA-specific initialization and cleanup phases. The lifecycle maintains synchronous simulation control for deterministic training.

### Episode Lifecycle State Machine

```mermaid
stateDiagram-v2
    [*] --> Initialized : "__init__(params)"
    
    Initialized --> Resetting : "reset()"
    
    state Resetting {
        [*] --> clear_sensors : "_clear_all_actors()"
        clear_sensors --> disable_sync : "_set_synchronous_mode(False)"
        disable_sync --> spawn_vehicles : "_try_spawn_random_vehicle_at()"
        spawn_vehicles --> spawn_walkers : "_try_spawn_random_walker_at()"
        spawn_walkers --> get_polygons : "_get_actor_polygons()"
        get_polygons --> spawn_ego : "_try_spawn_ego_vehicle_at()"
        spawn_ego --> attach_sensors : "spawn collision/lidar/camera sensors"
        attach_sensors --> enable_sync : "_set_synchronous_mode(True)"
        enable_sync --> init_planner : "RoutePlanner(ego, max_waypt)"
        init_planner --> [*]
    }
    
    Resetting --> Ready : "return _get_obs()"
    
    Ready --> Stepping : "step(action)"
    
    state Stepping {
        [*] --> process_action : "convert action to throttle/brake/steer"
        process_action --> apply_control : "ego.apply_control(VehicleControl)"
        apply_control --> world_tick : "world.tick()"
        world_tick --> update_polygons : "_get_actor_polygons()"
        update_polygons --> run_planner : "routeplanner.run_step()"
        run_planner --> get_obs : "_get_obs()"
        get_obs --> calc_reward : "_get_reward()"
        calc_reward --> check_terminal : "_terminal()"
        check_terminal --> [*]
    }
    
    Stepping --> Ready : "done=False"
    Stepping --> Resetting : "done=True"
    
    Ready --> [*] : "environment destroyed"
```

**Sources:** [gym_carla/envs/carla_env.py:150-255](), [gym_carla/envs/carla_env.py:257-303]()

## Sensor and Actor Management

The environment manages multiple sensor types and actor spawning with collision detection and automatic cleanup mechanisms.

### Sensor Attachment Pipeline

```mermaid
flowchart TD
    subgraph "Sensor Blueprints"
        collision_bp["collision_bp<br/>sensor.other.collision"]
        lidar_bp["lidar_bp<br/>sensor.lidar.ray_cast"]
        camera_bp["camera_bp<br/>sensor.camera.rgb"]
    end
    
    subgraph "Sensor Configuration"
        collision_config["collision_hist = []<br/>collision_hist_l = 1"]
        lidar_config["channels = 32<br/>range = 5000<br/>lidar_trans = (0,0,2.1)"]
        camera_config["image_size = obs_size<br/>fov = 110<br/>camera_trans = (0.8,0,1.7)"]
    end
    
    subgraph "Sensor Spawning"
        spawn_collision["world.spawn_actor(collision_bp, Transform(), ego)"]
        spawn_lidar["world.spawn_actor(lidar_bp, lidar_trans, ego)"]
        spawn_camera["world.spawn_actor(camera_bp, camera_trans, ego)"]
    end
    
    subgraph "Data Callbacks"
        collision_callback["get_collision_hist(event)"]
        lidar_callback["get_lidar_data(data)"]
        camera_callback["get_camera_img(data)"]
    end
    
    collision_bp --> collision_config
    lidar_bp --> lidar_config
    camera_bp --> camera_config
    
    collision_config --> spawn_collision
    lidar_config --> spawn_lidar
    camera_config --> spawn_camera
    
    spawn_collision --> collision_callback
    spawn_lidar --> lidar_callback
    spawn_camera --> camera_callback
    
    collision_callback --> collision_hist
    lidar_callback --> lidar_data
    camera_callback --> camera_img
```

**Sources:** [gym_carla/envs/carla_env.py:109-240]()

### Actor Spawning and Management

The environment spawns surrounding vehicles and pedestrians with automatic collision avoidance:

| Actor Type | Spawning Method | Configuration |
|------------|-----------------|---------------|
| Surrounding Vehicles | `_try_spawn_random_vehicle_at()` | `number_of_vehicles`, autopilot enabled |
| Pedestrians | `_try_spawn_random_walker_at()` | `number_of_walkers`, AI controller |
| Ego Vehicle | `_try_spawn_ego_vehicle_at()` | Collision checking with `vehicle_polygons` |

The `_get_actor_polygons()` method generates bounding box polygons for collision detection and visualization:

**Sources:** [gym_carla/envs/carla_env.py:355-427](), [gym_carla/envs/carla_env.py:428-455]()

## Synchronous Mode Control

The environment operates in synchronous mode to ensure deterministic simulation for reproducible RL training. The synchronization is managed through the `_set_synchronous_mode()` method and `world.tick()` calls.

### Synchronization Flow

```mermaid
sequenceDiagram
    participant Agent
    participant CarlaEnv
    participant CARLA_World
    participant Sensors
    
    Agent->>CarlaEnv: step(action)
    CarlaEnv->>CarlaEnv: process action to VehicleControl
    CarlaEnv->>CARLA_World: ego.apply_control(control)
    CarlaEnv->>CARLA_World: world.tick()
    CARLA_World->>Sensors: trigger sensor callbacks
    Sensors->>CarlaEnv: collision_hist, lidar_data, camera_img
    CarlaEnv->>CarlaEnv: _get_actor_polygons()
    CarlaEnv->>CarlaEnv: routeplanner.run_step()
    CarlaEnv->>CarlaEnv: _get_obs()
    CarlaEnv->>CarlaEnv: _get_reward()
    CarlaEnv->>CarlaEnv: _terminal()
    CarlaEnv->>Agent: (obs, reward, done, info)
```

**Sources:** [gym_carla/envs/carla_env.py:274-302](), [gym_carla/envs/carla_env.py:349-353]()

## Integration with CARLA Server

The environment establishes and maintains connection with the CARLA server through the `carla.Client` interface:

### CARLA Integration Components

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Client Connection | TCP connection to CARLA server | `carla.Client('localhost', port)` |
| World Loading | Load specific town/map | `client.load_world(params['town'])` |
| Weather Control | Set simulation weather | `world.set_weather(WeatherParameters.ClearNoon)` |
| Spawn Point Management | Get available spawn locations | `world.get_map().get_spawn_points()` |
| Blueprint Access | Access actor blueprints | `world.get_blueprint_library()` |

**Sources:** [gym_carla/envs/carla_env.py:86-104]()

## Task Mode Configuration

The environment supports different task modes with specific destination and spawning configurations:

- **Random Mode**: Random spawn points and destinations
- **Roundabout Mode**: Fixed roundabout scenario with predefined destinations at `[[4.46, -61.46, 0], [-49.53, -2.89, 0], [-6.48, 55.47, 0], [35.96, 3.33, 0]]`

**Sources:** [gym_carla/envs/carla_env.py:54-58](), [gym_carla/envs/carla_env.py:202-207]()

---

