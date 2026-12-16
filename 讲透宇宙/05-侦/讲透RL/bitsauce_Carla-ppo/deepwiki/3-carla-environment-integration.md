<!-- source: DeepWiki mcp.deepwiki.com · repo bitsauce/Carla-ppo · page 3 CARLA Environment Integration · fetched 2026-12-07 -->

# CARLA Environment Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CarlaEnv/carla_lap_env.py](CarlaEnv/carla_lap_env.py)
- [CarlaEnv/carla_route_env.py](CarlaEnv/carla_route_env.py)
- [CarlaEnv/wrappers.py](CarlaEnv/wrappers.py)

</details>



This document covers the CARLA simulator integration layer, which provides OpenAI Gym-compatible environments for autonomous driving research and training. The integration includes two main gym environments (`CarlaLapEnv` and `CarlaRouteEnv`), a comprehensive wrapper system for the CARLA API, and automated data collection capabilities.

For specific details about the gym environment implementations, see [Gym Environments](#3.1). For information about the CARLA API wrapper classes, see [CARLA API Wrappers](#3.2). For data collection functionality, see [Data Collection System](#3.3).

## Architecture Overview

The CARLA environment integration provides a standardized interface between reinforcement learning agents and the CARLA simulator through the OpenAI Gym API. The system consists of three main layers: gym environments, CARLA API wrappers, and the CARLA simulator itself.

```mermaid
graph TB
    subgraph "RL Agent Layer"
        AGENT["RL Agent<br/>(PPO/VAE)"]
    end
    
    subgraph "Gym Environment Layer"
        LAP["CarlaLapEnv<br/>carla_lap_env.py"]
        ROUTE["CarlaRouteEnv<br/>carla_route_env.py"]
    end
    
    subgraph "CARLA Wrapper Layer"
        WORLD["World<br/>wrappers.py"]
        VEHICLE["Vehicle<br/>wrappers.py"]
        CAMERA["Camera<br/>wrappers.py"]
        COLLISION["CollisionSensor<br/>wrappers.py"]
        LANE["LaneInvasionSensor<br/>wrappers.py"]
    end
    
    subgraph "CARLA Simulator"
        CLIENT["carla.Client"]
        SERVER["CARLA Server<br/>Town07"]
    end
    
    subgraph "Visualization"
        HUD["HUD System<br/>hud.py"]
        PYGAME["Pygame Display"]
    end
    
    AGENT --> LAP
    AGENT --> ROUTE
    
    LAP --> WORLD
    ROUTE --> WORLD
    LAP --> VEHICLE
    ROUTE --> VEHICLE
    LAP --> CAMERA
    ROUTE --> CAMERA
    
    WORLD --> CLIENT
    VEHICLE --> CLIENT
    CAMERA --> CLIENT
    COLLISION --> CLIENT
    LANE --> CLIENT
    
    CLIENT --> SERVER
    
    LAP --> HUD
    ROUTE --> HUD
    HUD --> PYGAME
```

Sources: [CarlaEnv/carla_lap_env.py](), [CarlaEnv/carla_route_env.py](), [CarlaEnv/wrappers.py]()

## Gym Environment Types

The system provides two main gym environments that offer different training scenarios for autonomous driving agents.

### CarlaLapEnv

The `CarlaLapEnv` class implements a predetermined lap-based driving environment around the outskirts of Town07. This environment is designed for consistent, repeatable training scenarios.

| Feature | Description |
|---------|-------------|
| Track Type | Fixed lap around Town07 outskirts |
| Reset Behavior | Teleports to last checkpoint during training |
| Episode Termination | After 3 completed laps |
| Checkpoint System | Every 50 meters for training restarts |

### CarlaRouteEnv

The `CarlaRouteEnv` class implements a point-to-point navigation environment with randomly generated routes between spawn points in Town07.

| Feature | Description |
|---------|-------------|
| Route Type | Random point-to-point navigation |
| Reset Behavior | Generates new random route |
| Episode Termination | After 3000 meters traveled |
| Route Generation | Between random spawn points |

```mermaid
graph LR
    subgraph "CarlaLapEnv Features"
        LAP_TRACK["Fixed Track<br/>Predetermined Route"]
        LAP_CHECKPOINT["Checkpoint System<br/>50m intervals"]
        LAP_RESET["Training Reset<br/>Last checkpoint"]
    end
    
    subgraph "CarlaRouteEnv Features"
        ROUTE_RANDOM["Random Routes<br/>Point-to-point"]
        ROUTE_SPAWN["Spawn Points<br/>Town07 locations"]
        ROUTE_RESET["Route Reset<br/>New destination"]
    end
    
    subgraph "Common Features"
        ACTION["Action Space<br/>[steer, throttle]"]
        OBS["Observation Space<br/>RGB camera images"]
        REWARD["Custom Reward<br/>Function support"]
        SMOOTH["Action Smoothing<br/>Configurable"]
    end
    
    LAP_TRACK --> ACTION
    ROUTE_RANDOM --> ACTION
    ACTION --> OBS
    OBS --> REWARD
    REWARD --> SMOOTH
```

Sources: [CarlaEnv/carla_lap_env.py:20-42](), [CarlaEnv/carla_route_env.py:20-42]()

## CARLA Integration Layer

The wrapper layer in `wrappers.py` provides simplified, object-oriented interfaces to CARLA's API. These wrappers handle actor lifecycle management, sensor configuration, and event processing.

### Core Wrapper Classes

| Class | Purpose | Key Features |
|-------|---------|--------------|
| `World` | Simulation management | Actor lifecycle, world ticking, cleanup |
| `Vehicle` | Vehicle control | Physics control, sensor attachment, speed calculation |
| `Camera` | Image capture | RGB sensor, configurable resolution, callback system |
| `CollisionSensor` | Collision detection | Event-based collision notifications |
| `LaneInvasionSensor` | Lane marking detection | Lane crossing event notifications |

```mermaid
graph TB
    subgraph "CarlaActorBase"
        BASE["CarlaActorBase<br/>Base wrapper class"]
    end
    
    subgraph "Vehicle Wrappers"
        VEHICLE_WRAP["Vehicle<br/>lincoln.mkz2017"]
        CONTROL["VehicleControl<br/>steer/throttle/brake"]
    end
    
    subgraph "Sensor Wrappers"
        CAMERA_WRAP["Camera<br/>RGB sensor"]
        COLLISION_WRAP["CollisionSensor<br/>collision detection"]
        LANE_WRAP["LaneInvasionSensor<br/>lane detection"]
    end
    
    subgraph "World Management"
        WORLD_WRAP["World<br/>actor_list management"]
        MAP["Map<br/>waypoint access"]
    end
    
    BASE --> VEHICLE_WRAP
    BASE --> CAMERA_WRAP
    BASE --> COLLISION_WRAP
    BASE --> LANE_WRAP
    
    VEHICLE_WRAP --> CONTROL
    WORLD_WRAP --> MAP
    
    VEHICLE_WRAP -.-> COLLISION_WRAP
    VEHICLE_WRAP -.-> LANE_WRAP
    CAMERA_WRAP -.-> VEHICLE_WRAP
```

Sources: [CarlaEnv/wrappers.py:55-80](), [CarlaEnv/wrappers.py:186-218](), [CarlaEnv/wrappers.py:223-244]()

## Connection and Simulation Management

Both gym environments handle CARLA server connection, simulation mode configuration, and automated server startup when needed.

### Server Management

The environments support both manual and automatic CARLA server startup through the `start_carla` parameter. When enabled, the system automatically launches the CARLA server with appropriate Town07 configuration.

```python
# Automatic server startup configuration
launch_command = [carla_path, "Town07"]
if synchronous: 
    launch_command += ["-benchmark"]
launch_command += ["-fps=%i" % fps]
```

### Synchronization Modes

| Mode | Behavior | Use Case |
|------|----------|----------|
| Synchronous | Fixed timestep, deterministic | Training, reproducible results |
| Asynchronous | Real-time simulation | Interactive testing, human play |

### Camera Configurations

The system provides predefined camera transforms for different viewing perspectives:

| Camera Type | Transform | Purpose |
|-------------|-----------|---------|
| `dashboard` | `carla.Location(x=1.6, z=1.7)` | Agent observation input |
| `spectator` | `carla.Location(x=-5.5, z=2.8), pitch=-15` | Human visualization |

Sources: [CarlaEnv/carla_lap_env.py:94-120](), [CarlaEnv/carla_route_env.py:94-120](), [CarlaEnv/wrappers.py:46-49]()

## Key Features and Capabilities

### Action and Observation Spaces

Both environments implement standardized gym interfaces with:
- **Action Space**: `gym.spaces.Box([-1, 0], [1, 1])` for `[steering, throttle]`
- **Observation Space**: Configurable RGB image resolution (default 1280x720)
- **State Encoding**: Support for custom `encode_state_fn` to transform raw images

### Reward System

The environments support custom reward functions through the `reward_fn` parameter. The default implementation rewards forward speed aligned with waypoint direction:

```python
def reward_fn(env):
    fwd = vector(env.vehicle.get_velocity())
    wp_fwd = vector(env.current_waypoint.transform.rotation.get_forward_vector())
    if np.dot(fwd[:2], wp_fwd[:2]) > 0:
        return env.vehicle.get_speed()
    return 0
```

### Metrics and Monitoring

The environments automatically track comprehensive driving metrics:

| Metric | Description |
|--------|-------------|
| `distance_traveled` | Total distance in meters |
| `distance_from_center` | Current lane center deviation |
| `center_lane_deviation` | Average lane center deviation |
| `speed_accum` | Accumulated speed for averaging |
| `laps_completed` | Progress through laps/routes |

### Rendering Modes

The environments support multiple rendering modes for different use cases:

| Mode | Output | Purpose |
|------|--------|---------|
| `human` | Pygame display with HUD | Interactive visualization |
| `rgb_array` | Display buffer as numpy array | Video recording |
| `rgb_array_no_hud` | Clean spectator view | Clean video output |
| `state_pixels` | Observation camera image | Agent input inspection |

Sources: [CarlaEnv/carla_lap_env.py:134-142](), [CarlaEnv/carla_lap_env.py:467-482](), [CarlaEnv/carla_lap_env.py:265-308]()

---

