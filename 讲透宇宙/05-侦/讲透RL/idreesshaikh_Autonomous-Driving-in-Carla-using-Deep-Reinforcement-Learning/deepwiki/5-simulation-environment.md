<!-- source: DeepWiki mcp.deepwiki.com · repo idreesshaikh/Autonomous-Driving-in-Carla-using-Deep-Reinforcement-Learning · page 5 Simulation Environment · fetched 2026-12-07 -->

# Simulation Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [simulation/connection.py](simulation/connection.py)
- [simulation/environment.py](simulation/environment.py)
- [simulation/sensors.py](simulation/sensors.py)

</details>



The Simulation Environment serves as the interface between the autonomous driving agents and the CARLA simulator. This page documents how the simulation environment is structured, configured, and interacts with both the CARLA simulator and the reinforcement learning agents. For information about specific RL algorithms used with this environment, see [Reinforcement Learning Agents](#6).

## Overview of the Simulation Environment

The simulation environment provides a standardized interface for reinforcement learning agents to interact with the CARLA simulator. It handles vehicle spawning, sensor data processing, navigation through waypoints, and reward calculation, while exposing an OpenAI Gym-like interface (observation, reward, done, info).

```mermaid
graph TD
    subgraph "Core Components"
        CarlaEnv["CarlaEnvironment Class"]
        ClientConn["ClientConnection Class"]
    end
    
    subgraph "CARLA Simulator"
        World["CARLA World"]
        Vehicle["Agent Vehicle"]
        OtherActors["Pedestrians & Vehicles"]
    end
    
    subgraph "Sensor Systems"
        Camera["CameraSensor"]
        EnvCamera["CameraSensorEnv"]
        Collision["CollisionSensor"]
    end
    
    CarlaEnv --> World
    ClientConn --> World
    CarlaEnv --> Vehicle
    CarlaEnv --> OtherActors
    
    Camera --> Vehicle
    EnvCamera --> Vehicle
    Collision --> Vehicle
    
    Camera --> CarlaEnv
    EnvCamera --> CarlaEnv
    Collision --> CarlaEnv
```

Sources: [simulation/environment.py:10-485](), [simulation/sensors.py:13-126](), [simulation/connection.py:16-46]()

## Components

### CarlaEnvironment Class

The `CarlaEnvironment` class is the central component that facilitates interaction with the CARLA simulator. It implements the main reinforcement learning environment interface with methods for resetting the environment and stepping through it with actions.

Key responsibilities:
- Managing the connection to CARLA
- Creating and controlling the agent vehicle
- Setting up and processing sensor data
- Calculating rewards based on driving performance
- Determining episode termination conditions
- Handling navigation through waypoints

```mermaid
classDiagram
    class CarlaEnvironment {
        +__init__(client, world, town, checkpoint_frequency, continuous_action)
        +reset()
        +step(action_idx)
        +create_pedestrians()
        +set_other_vehicles()
        +change_town(new_town)
        +get_world()
        +get_blueprint_library()
        +get_discrete_action_space()
        +get_vehicle(vehicle_name)
        +set_vehicle(vehicle_bp, spawn_points)
        +remove_sensors()
    }
```

Sources: [simulation/environment.py:10-12](), [simulation/environment.py:46-157](), [simulation/environment.py:165-316]()

### Connection Management

The `ClientConnection` class handles connecting to the CARLA server and setting up the simulation world:

```mermaid
classDiagram
    class ClientConnection {
        +__init__(town)
        +setup()
        +error()
    }
```

The connection process:
1. Create a client connection to the CARLA server
2. Set the connection timeout
3. Load the specified town
4. Configure the weather conditions

Sources: [simulation/connection.py:16-46]()

### Sensor Configuration

The simulation environment uses three main sensor types:

1. **CameraSensor**: Provides front-view camera images (160x80 pixels) that serve as visual input for the RL agent
2. **CameraSensorEnv**: Provides a third-person view for visualization purposes (when display is enabled)
3. **CollisionSensor**: Detects collisions with other objects in the environment

```mermaid
classDiagram
    class CameraSensor {
        +__init__(vehicle)
        -_set_camera_sensor(world)
        -_get_front_camera_data(weak_self, image)
        +front_camera
    }
    
    class CameraSensorEnv {
        +__init__(vehicle)
        -_set_camera_sensor(world)
        -_get_third_person_camera(weak_self, image)
        +display
        +surface
    }
    
    class CollisionSensor {
        +__init__(vehicle)
        -_set_collision_sensor(world)
        -_on_collision(weak_self, event)
        +collision_data
    }
```

Sources: [simulation/sensors.py:13-45](), [simulation/sensors.py:51-87](), [simulation/sensors.py:97-126]()

## Environment-Agent Interaction Cycle

The interaction between the reinforcement learning agent and the simulation environment follows this cycle:

```mermaid
sequenceDiagram
    participant Agent as "RL Agent"
    participant Env as "CarlaEnvironment"
    participant CARLA as "CARLA Simulator"
    
    Env->>CARLA: Initialize (reset())
    CARLA-->>Env: Initial State
    
    loop Training/Inference
        Env->>Agent: [Image, Navigation] Observations
        Agent->>Agent: Process Observations
        Agent->>Env: Action (step(action))
        Env->>CARLA: Apply Vehicle Control
        CARLA-->>Env: New State
        Env->>Env: Calculate Reward
        Env->>Agent: [New Observations, Reward, Done, Info]
        
        alt Episode Done
            Env->>CARLA: Cleanup actors and sensors
            Env->>Env: Reset environment
        end
    end
```

Sources: [simulation/environment.py:46-157](), [simulation/environment.py:165-316]()

## Observation and Action Space

### Observation Space

The environment provides a multi-modal observation space:

1. **Image Observation**: Front camera view (160x80x3 pixels)
2. **Navigation Observation**: 5-element vector containing:
   - Current throttle value
   - Raw velocity (km/h)
   - Normalized velocity (relative to target speed)
   - Normalized distance from lane center
   - Normalized angle with road

```mermaid
graph TD
    subgraph "Observation Space"
        Image["Image Observation (160x80x3)"]
        NavData["Navigation Observation Vector"]
    end
    
    subgraph "Navigation Features"
        Throttle["self.throttle"]
        Velocity["self.velocity"]
        NormVelocity["normalized_velocity"]
        DistFromCenter["normalized_distance_from_center"]
        Angle["normalized_angle"]
    end
    
    NavData --> Throttle
    NavData --> Velocity
    NavData --> NormVelocity
    NavData --> DistFromCenter
    NavData --> Angle
```

Sources: [simulation/environment.py:287-291]()

### Action Space

The environment supports both continuous and discrete action spaces, controlled by the `continuous_action` parameter:

```mermaid
graph TD
    subgraph "Action Space"
        Continuous["Continuous Actions:\n[steer (-1 to 1), throttle (0 to 1)]"]
        Discrete["Discrete Actions:\nSteer from [-0.5, -0.3, -0.1, 0, 0.1, 0.3, 0.5]"]
    end
    
    ActionChoice{"self.continous_action_space"}
    ActionChoice -->|True| Continuous
    ActionChoice -->|False| Discrete
    
    Continuous --> Control1["Apply steer and throttle directly"]
    Discrete --> Control2["Apply steer with automatic throttle\nthrottle=1.0 if velocity < 20.0"]
```

Sources: [simulation/environment.py:176-191](), [simulation/environment.py:445-456]()

## Navigation and Waypoint System

The environment uses a waypoint system for vehicle navigation and reward calculation:

```mermaid
graph TD
    subgraph "Waypoint System"
        Init["Initialize route_waypoints list\nduring environment reset"]
        Follow["Track current_waypoint_index\nduring environment steps"]
        Checkpoint["Maintain checkpoint_waypoint_index\nfor recovery"]
    end
    
    subgraph "Route Creation"
        Start["Get initial waypoint at vehicle location"]
        Build["Build route by following waypoints\nfor total_distance steps"]
        Store["Store waypoints in route_waypoints list"]
    end
    
    subgraph "During Step"
        Track["Track closest waypoint on route"]
        Measure["Measure distance_from_center"]
        Angle["Calculate angle with road"]
    end
    
    Init --> Start
    Start --> Build
    Build --> Store
    Follow --> Track
    Track --> Measure
    Track --> Angle
    Follow --> Checkpoint
```

Sources: [simulation/environment.py:110-132](), [simulation/environment.py:208-231]()

## Reward System

The reward function is designed to encourage:
1. Staying centered in the lane
2. Maintaining proper alignment with the road
3. Driving at the target speed

```mermaid
graph TD
    subgraph "Reward Calculation"
        Center["centering_factor = max(1.0 - distance_from_center / max_distance_from_center, 0.0)"]
        Align["angle_factor = max(1.0 - |angle| / 20°, 0.0)"]
        Speed["Speed-based factor:\n- Below min_speed: velocity / min_speed\n- Above target_speed: decreases linearly\n- Otherwise: 1.0"]
        
        Center --> Multiply["Multiply factors"]
        Align --> Multiply
        Speed --> Multiply
        Multiply --> Reward["Final Reward"]
    end
    
    subgraph "Penalties"
        Collision["Collision: reward = -10"]
        OffRoad["Off Road: reward = -10"]
        Stuck["Stuck (low velocity): reward = -10"]
        TooFast["Too Fast: reward = -10"]
    end
    
    Collision --> Penalty["Apply Penalty"]
    OffRoad --> Penalty
    Stuck --> Penalty
    TooFast --> Penalty
```

Sources: [simulation/environment.py:240-270]()

## Episode Termination Conditions

An episode can terminate under several conditions:

| Condition | Implementation |
|-----------|----------------|
| Collision | `len(self.collision_history) != 0` |
| Off Road | `self.distance_from_center > self.max_distance_from_center` |
| Stuck | `self.episode_start_time + 10 < time.time() and self.velocity < 1.0` |
| Too Fast | `self.velocity > self.max_speed` |
| Max Steps | `self.timesteps >= 7500` |
| Route Complete | `self.current_waypoint_index >= len(self.route_waypoints) - 2` |

Sources: [simulation/environment.py:243-282]()

## Configuration Parameters

The environment can be configured with various parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `town` | CARLA town to use | Configurable ("Town02", "Town07", etc.) |
| `checkpoint_frequency` | Frequency of saving checkpoints | 100 |
| `continuous_action` | Use continuous or discrete actions | True |
| `CAR_NAME` | Vehicle model to use | From settings |
| `target_speed` | Target speed in km/h | 22 |
| `max_speed` | Maximum allowed speed | 25.0 |
| `min_speed` | Minimum desired speed | 15.0 |
| `max_distance_from_center` | Max allowed lane deviation | 3 |
| `NUMBER_OF_PEDESTRIAN` | Number of pedestrians to spawn | From settings |
| `NUMBER_OF_VEHICLES` | Number of vehicles to spawn | From settings |

Sources: [simulation/environment.py:12-41](), [simulation/environment.py:98-101]()

## Additional Features

### Pedestrian Creation

The environment can populate the world with pedestrians using the `create_pedestrians()` method:
1. Generate random spawn locations
2. Create walker actors and AI controllers
3. Start walker movement to random destinations

Sources: [simulation/environment.py:325-376]()

### Other Vehicles

The environment can add other vehicles to the simulation using the `set_other_vehicles()` method:
1. Select random spawn points
2. Create vehicle actors
3. Set vehicles to autopilot mode

Sources: [simulation/environment.py:384-399]()

## Conclusion

The Simulation Environment acts as a bridge between the CARLA simulator and the reinforcement learning agents. It provides a standardized interface for training and testing autonomous driving agents, handling all the complexities of communicating with CARLA, managing sensors, calculating rewards, and determining episode termination.

For details on how to use this environment with specific RL algorithms, see [VAE + PPO Pipeline](#2.1) or [DDQN Pipeline](#2.2).

---

