<!-- source: DeepWiki mcp.deepwiki.com · repo zihaosheng/VLM-RL · page 3 CARLA Environment System · fetched 2026-12-07 -->

# CARLA Environment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [carla_env/envs/carla_route_env.py](carla_env/envs/carla_route_env.py)

</details>



This document covers the CARLA environment integration system that provides a gym-compatible interface for reinforcement learning agents to interact with the CARLA autonomous driving simulator. The system handles environment lifecycle, observation processing, vehicle control, navigation, and sensor management.

For information about the navigation agents and planners that work within this environment, see [Navigation System](#3.2). For details about the reward functions that evaluate agent performance, see [Reward Functions](#2.2).

## Core Environment Interface

The `CarlaRouteEnv` class serves as the primary interface between reinforcement learning algorithms and the CARLA simulator. It implements the standard OpenAI Gym environment interface while providing autonomous driving-specific features.

```mermaid
graph TB
    subgraph "Gym Interface"
        A["CarlaRouteEnv"] --> B["reset()"]
        A --> C["step(action)"]
        A --> D["render(mode)"]
        A --> E["close()"]
    end
    
    subgraph "CARLA Integration"
        F["carla.Client"] --> G["carla.World"]
        G --> H["Vehicle Actor"]
        G --> I["Sensor Actors"]
        G --> J["Traffic Actors"]
    end
    
    subgraph "Configuration"
        K["CONFIG"] --> L["observation_space"]
        K --> M["reward_fn"]
        K --> N["encode_state_fn"]
    end
    
    A --> F
    B --> O["new_route()"]
    C --> P["_get_observation()"]
    C --> Q["reward_fn(self)"]
    
    K --> A
    
    style A fill:#e1f5fe
    style F fill:#f3e5f5
```

**Environment Initialization Architecture**

Sources: [carla_env/envs/carla_route_env.py:98-264]()

The environment supports both continuous and discrete action spaces, configurable observation spaces, and various rendering modes including human visualization and programmatic access to render arrays.

| Parameter | Type | Purpose |
|-----------|------|---------|
| `host`, `port` | str, int | CARLA server connection |
| `obs_res`, `viewer_res` | tuple | Observation and display resolutions |
| `action_space_type` | str | "continuous" or "discrete" action control |
| `activate_spectator` | bool | Enable third-person camera view |
| `activate_bev` | bool | Enable bird's eye view sensors |
| `start_carla` | bool | Launch CARLA server automatically |

Sources: [carla_env/envs/carla_route_env.py:103-118]()

## Environment Lifecycle Management

The environment follows a standard RL lifecycle with specialized autonomous driving functionality.

```mermaid
sequenceDiagram
    participant Agent
    participant CarlaRouteEnv as "CarlaRouteEnv"
    participant World as "carla.World" 
    participant Vehicle as "Vehicle Actor"
    participant Sensors as "Camera Sensors"
    
    Agent->>CarlaRouteEnv: reset()
    CarlaRouteEnv->>CarlaRouteEnv: new_route()
    CarlaRouteEnv->>World: spawn vehicle at start_wp
    CarlaRouteEnv->>Sensors: attach cameras to vehicle
    CarlaRouteEnv->>Agent: initial observation
    
    loop Episode Steps
        Agent->>CarlaRouteEnv: step(action)
        CarlaRouteEnv->>Vehicle: apply control (steer, throttle)
        CarlaRouteEnv->>World: tick()
        Sensors-->>CarlaRouteEnv: camera data
        CarlaRouteEnv->>CarlaRouteEnv: compute waypoint progress
        CarlaRouteEnv->>CarlaRouteEnv: reward_fn(self)
        CarlaRouteEnv->>Agent: obs, reward, done, info
    end
    
    Agent->>CarlaRouteEnv: close()
    CarlaRouteEnv->>World: destroy actors
```

**Environment Reset Process**

Sources: [carla_env/envs/carla_route_env.py:265-301]()

### Route Generation

The environment supports different route selection strategies for training and evaluation:

- **Training routes**: Mix of predefined intersection routes and random spawn points
- **Evaluation routes**: Fixed set of evaluation routes for consistent testing
- **Route completion**: Automatic new route generation when current route is completed

```python
# Predefined route sets
intersection_routes = [(57, 81), (70, 11), (70, 12), ...]  # Line 21-23
eval_routes = [(48, 21), (0, 72), (28, 83), ...]          # Line 24-25
```

Sources: [carla_env/envs/carla_route_env.py:21-25](), [carla_env/envs/carla_route_env.py:303-351]()

## Observation System

The environment provides multiple observation modalities that can be configured through the observation space parameter.

```mermaid
graph TB
    subgraph "Observation Processing Pipeline"
        A["Vehicle State"] --> B["encode_state_fn()"]
        C["RGB Camera"] --> D["_set_observation_image()"]
        E["Segmentation Camera"] --> F["_get_observation_seg_bev()"]
        G["BEV Sensors"] --> H["_set_bev_data()"]
    end
    
    subgraph "Observation Types"
        I["rgb_camera"] --> D
        J["seg_camera"] --> F
        K["seg_bev"] --> F
        L["vehicle_measurements"] --> B
    end
    
    subgraph "BEV Processing"
        M["_history_queue"] --> N["vehicle_masks"]
        M --> O["walker_masks"] 
        P["_road"] --> Q["road_mask"]
        R["_lane_marking_all"] --> S["lane_mask"]
    end
    
    F --> M
    F --> P
    F --> R
    
    style B fill:#e8f5e8
    style F fill:#fff3e0
```

**Multi-Modal Observation Architecture**

Sources: [carla_env/envs/carla_route_env.py:620-647](), [carla_env/envs/carla_route_env.py:674-740]()

### Bird's Eye View (BEV) Processing

The segmentation BEV system provides top-down semantic understanding of the driving scene:

| Mask Channel | Content | Color Code |
|--------------|---------|------------|
| `road_mask` | Driveable road surface | `COLOR_ALUMINIUM_5` |
| `lane_mask_all` | Lane markings | `COLOR_MAGENTA` |
| `lane_mask_broken` | Broken lane markings | `COLOR_MAGENTA_2` |
| `vehicle_masks` | Surrounding vehicles with history | `COLOR_BLUE` with tinting |
| `walker_masks` | Pedestrians with history | `COLOR_CYAN` with tinting |
| `ev_mask` | Ego vehicle | `COLOR_WHITE` |

The BEV system maintains a history queue to track temporal information about dynamic objects.

Sources: [carla_env/envs/carla_route_env.py:674-740](), [carla_env/envs/carla_route_env.py:27-39]()

## Action System

The environment supports both continuous and discrete action spaces for vehicle control.

```mermaid
graph LR
    subgraph "Action Processing"
        A["Agent Action"] --> B{"action_space_type"}
        B -->|"continuous"| C["[steer, throttle]"]
        B -->|"discrete"| D["discrete_actions[action]"]
    end
    
    subgraph "Vehicle Control"
        C --> E["smooth_action()"]
        D --> E
        E --> F["vehicle.control.steer"]
        E --> G["vehicle.control.throttle"] 
        E --> H["vehicle.control.brake"]
    end
    
    subgraph "Action Smoothing"
        I["action_smoothing"] --> E
        J["previous_steer"] --> E
    end
    
    style E fill:#e1f5fe
```

**Action Space Configuration**

Sources: [carla_env/envs/carla_route_env.py:148-154](), [carla_env/envs/carla_route_env.py:435-447]()

### Discrete Action Space

The system provides 30 predefined discrete actions covering different combinations of throttle and steering:

- **Braking**: `[-1.0, 0.0]` (action 0)
- **High throttle**: `[0.7, steer]` with steering from -0.5 to 0.5 (actions 1-9)
- **Medium throttle**: `[0.3, steer]` with steering from -0.7 to 0.7 (actions 10-20)
- **Low/no throttle**: `[0.0, steer]` with steering from -1.0 to 1.0 (actions 21-29)

Sources: [carla_env/envs/carla_route_env.py:53-84]()

## Navigation and Route Management

The environment handles waypoint-based navigation and route completion tracking.

```mermaid
graph TB
    subgraph "Route Management"
        A["start_wp"] --> B["route_waypoints"]
        B --> C["current_waypoint_index"]
        D["end_wp"] --> B
    end
    
    subgraph "Waypoint Tracking"
        E["vehicle.get_transform()"] --> F["waypoint progress check"]
        F --> G["current_waypoint"]
        F --> H["next_waypoint"]
        G --> I["current_road_maneuver"]
    end
    
    subgraph "Navigation State"
        J["distance_from_center"] --> K["center_lane_deviation"]
        L["routes_completed"] --> M["progress tracking"]
        N["distance_traveled"] --> M
    end
    
    C --> G
    C --> H
    G --> J
    
    style F fill:#f3e5f5
    style M fill:#e8f5e8
```

**Navigation State Computation**

Sources: [carla_env/envs/carla_route_env.py:465-489]()

### Route Completion Logic

The system tracks progress through waypoints using forward vector dot product calculations to determine when waypoints are passed. Route completion triggers either new route generation (training) or episode termination (evaluation).

Sources: [carla_env/envs/carla_route_env.py:467-485]()

## Sensor and Visualization Systems

The environment manages multiple camera sensors for observation and visualization.

| Sensor Type | Purpose | Transform | Resolution |
|-------------|---------|-----------|------------|
| `dashcam` | Primary observation | `sensor_transforms["dashboard"]` | `obs_res` |
| `camera` | Spectator view | `sensor_transforms["spectator"]` | `viewer_res` |
| `bev_spectator` | BEV visualization | `sensor_transforms["birdview0"]` | `height//2 × height//2` |
| `bev` | BEV processing | `sensor_transforms["birdview1"]` | `517 × 517` |

### Collision and Lane Invasion Detection

The environment monitors vehicle behavior through collision and lane invasion sensors:

- **Collision detection**: Triggers terminal state and collision metrics
- **Lane invasion**: Provides feedback for lane discipline monitoring

Sources: [carla_env/envs/carla_route_env.py:648-661]()

## Integration Architecture

The CARLA environment system integrates with multiple components of the VLM-RL framework.

```mermaid
graph TB
    subgraph "External Systems"
        A["CARLA Server"] --> B["carla.Client"]
        C["CONFIG"] --> D["Environment Parameters"]
    end
    
    subgraph "CarlaRouteEnv Core"
        E["__init__()"] --> F["reset()"]
        F --> G["step()"]
        G --> H["render()"]
        G --> I["close()"]
    end
    
    subgraph "Component Integration"
        J["reward_fn"] --> G
        K["encode_state_fn"] --> G
        L["World"] --> M["Vehicle"]
        L --> N["Camera Sensors"]
        L --> O["Traffic Actors"]
    end
    
    subgraph "Data Flow"
        P["Observations"] --> Q["RL Agent"]
        Q --> R["Actions"]
        R --> G
    end
    
    B --> L
    D --> E
    G --> P
    
    style G fill:#e1f5fe
    style L fill:#f3e5f5
```

**System Integration Points**

Sources: [carla_env/envs/carla_route_env.py:11](), [carla_env/envs/carla_route_env.py:15]()

The environment serves as the central integration point between:
- **Configuration system**: Global `CONFIG` object for parameter management
- **Reward functions**: Pluggable reward computation
- **State encoding**: Configurable observation processing
- **Navigation system**: Route planning and waypoint management
- **VLM reward system**: Visual data provision for CLIP-based rewards

Sources: [carla_env/envs/carla_route_env.py:105-107](), [carla_env/envs/carla_route_env.py:161-162](), [carla_env/envs/carla_route_env.py:503-506]()

---

