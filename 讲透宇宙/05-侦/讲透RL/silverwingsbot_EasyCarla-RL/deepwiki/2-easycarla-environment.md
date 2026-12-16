<!-- source: DeepWiki mcp.deepwiki.com · repo silverwingsbot/EasyCarla-RL · page 2 EasyCarla Environment · fetched 2026-12-07 -->

# EasyCarla Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [easycarla/envs/__init__.py](easycarla/envs/__init__.py)
- [easycarla/envs/carla_env.py](easycarla/envs/carla_env.py)

</details>



This page provides a comprehensive overview of the EasyCarla environment architecture and components. EasyCarla is a lightweight OpenAI Gym-compatible environment built on top of the CARLA simulator, specifically designed for reinforcement learning (RL) research in autonomous driving. For installation instructions, see [Installation and Requirements](#1.1), and for usage examples, see [Quick Start](#1.2).

## Environment Architecture

EasyCarla creates a bridge between the CARLA simulator and reinforcement learning algorithms by implementing the OpenAI Gym interface. This allows researchers to apply standard RL algorithms to autonomous driving tasks with minimal adaptation.

```mermaid
flowchart TB
    subgraph "CARLA Simulator"
        world["World"]
        actors["Actors (Vehicles & Walkers)"]
        sensors["Sensors (LiDAR, Collision)"]
        phys["Physics Engine"]
    end

    subgraph "EasyCarla Environment"
        direction LR
        carlaEnv["CarlaEnv Class"]
        init["Initialization"]
        reset["reset()"]
        step["step()"]
        obs["_get_obs()"]
        reward["_get_reward()"]
        cost["_get_cost()"]
        term["_terminal()"]

        init --> carlaEnv
        carlaEnv --> reset
        carlaEnv --> step
        step --> obs
        step --> reward
        step --> cost
        step --> term
    end

    subgraph "RL Algorithm Interface"
        agent["RL Agent"]
        obsSpace["Observation Space"]
        actSpace["Action Space"]
        gym["OpenAI Gym API"]
    end

    world <--> carlaEnv
    actors <--> carlaEnv
    sensors <--> carlaEnv
    phys <--> carlaEnv

    carlaEnv <--> gym
    obsSpace <--> gym
    actSpace <--> gym
    gym <--> agent
```

Sources: [easycarla/envs/carla_env.py:16-46](). [README.md:7-21]().

## Core Components

The EasyCarla environment is structured around the `CarlaEnv` class which implements the standard Gym interface while providing access to CARLA's rich simulation capabilities.

### CarlaEnv Class

The `CarlaEnv` class is the main interface that manages the connection to CARLA, handles the simulation, and implements the RL environment interface.

```mermaid
classDiagram
    class "CarlaEnv" {
        +__init__(params)
        +reset()
        +step(action)
        -_get_obs()
        -_get_reward(obs, done)
        -_get_cost(obs)
        -_terminal()
        -_clear_all_actors(actor_filters)
        -_create_vehicle_bluepprint(actor_filter, color, number_of_wheels)
        -_set_synchronous_mode(synchronous)
        -_try_spawn_random_vehicle_at(transform, number_of_wheels)
        -_try_spawn_random_walker_at(transform)
        -_try_spawn_ego_vehicle_at(transform)
        -_get_actor_polygons(filt)
    }
```

Sources: [easycarla/envs/carla_env.py:16-17](), [easycarla/envs/carla_env.py:99-294]().

### Initialization Parameters

The environment is highly configurable through a parameters dictionary passed during initialization. Key parameters include:

| Parameter | Description |
|-----------|-------------|
| `number_of_vehicles` | Number of surrounding vehicles to spawn |
| `number_of_walkers` | Number of pedestrians to spawn |
| `dt` | Physics time step in seconds |
| `max_time_episode` | Maximum number of steps per episode |
| `max_waypoints` | Number of future waypoints to include in observation |
| `visualize_waypoints` | Toggle for waypoint visualization |
| `desired_speed` | Target speed for ego vehicle (used in rewards) |
| `max_ego_spawn_times` | Maximum attempts to spawn ego vehicle |
| `view_mode` | Camera view mode ('top' or 'follow') |
| `traffic` | Traffic light mode ('on' or 'off') |
| `lidar_max_range` | Maximum range of LiDAR sensor in meters |
| `max_nearby_vehicles` | Maximum number of nearby vehicles to track |
| `surrounding_vehicle_spawned_randomly` | Toggle for randomly selecting vehicle types |

Sources: [easycarla/envs/carla_env.py:17-46]().

## Environment Lifecycle

The environment follows the standard Gym interface lifecycle. Here's how it manages the simulation process:

```mermaid
sequenceDiagram
    participant RL as "RL Agent"
    participant Env as "CarlaEnv"
    participant CARLA as "CARLA Simulator"
    
    RL->>Env: Create environment with params
    Env->>CARLA: Connect to server
    CARLA-->>Env: Connection established
    
    loop Episode
        RL->>Env: reset()
        Env->>CARLA: Clear actors
        Env->>CARLA: Spawn vehicles & pedestrians
        Env->>CARLA: Spawn ego vehicle
        Env->>CARLA: Attach sensors
        Env->>CARLA: Set synchronous mode
        CARLA-->>Env: Initial observation
        Env-->>RL: Initial observation
        
        loop Until done
            RL->>Env: step(action)
            Env->>CARLA: Apply vehicle control
            Env->>CARLA: Advance simulation (tick)
            CARLA-->>Env: New state
            Env->>Env: _get_obs()
            Env->>Env: _terminal()
            Env->>Env: _get_reward(obs, done)
            Env->>Env: _get_cost(obs)
            Env-->>RL: obs, reward, cost, done, info
        end
    end
```

Sources: [easycarla/envs/carla_env.py:99-294]().

### Reset Method

The `reset()` method prepares the environment for a new episode:

1. Clears existing actors (vehicles, sensors, pedestrians)
2. Spawns surrounding vehicles and pedestrians
3. Spawns the ego vehicle
4. Attaches sensors (LiDAR, collision detector)
5. Sets up traffic lights
6. Enables synchronous mode
7. Returns initial observation

Sources: [easycarla/envs/carla_env.py:99-249]().

### Step Method

The `step(action)` method:

1. Applies throttle, steering, and braking controls to the ego vehicle
2. Advances the simulation by one tick
3. Updates the spectator camera position
4. Gathers observations
5. Calculates termination conditions
6. Computes reward and cost
7. Returns the observation, reward, cost, done flag, and additional info

Sources: [easycarla/envs/carla_env.py:251-293]().

## Observation Space

The observation space is structured as a dictionary containing multiple components:

```mermaid
flowchart TB
    subgraph "Observation Space"
        direction LR
        obs["Observation Dictionary"]
        
        subgraph "LiDAR"
            lidar["240-dimensional array (360° scan)"]
        end
        
        subgraph "Ego State"
            ego["Position, velocity, acceleration, etc."]
        end
        
        subgraph "Nearby Vehicles"
            nearby["Position and state of up to N nearby vehicles"]
        end
        
        subgraph "Waypoints"
            way["Future path reference points"]
        end
        
        subgraph "Lane Info"
            lane["Lane width and lateral offset"]
        end
        
        obs --- lidar
        obs --- ego
        obs --- nearby
        obs --- way
        obs --- lane
    end
```

Sources: [easycarla/envs/carla_env.py:36-42](), [easycarla/envs/carla_env.py:513-683]().

Each component provides specific information:

1. **LiDAR**: A 240-dimensional array representing a 360° horizontal scan around the vehicle, with each bin covering 1.5°. Values are normalized distances from 0 to 1.

2. **Ego State**: A 6-dimensional array containing:
   - Position (x, y)
   - Heading (yaw)
   - Speed
   - Angular velocity (z-axis)
   - Acceleration (x, y)

3. **Nearby Vehicles**: Information about surrounding vehicles (up to `max_nearby_vehicles`):
   - Relative position (x, y) in ego-centric coordinates
   - Relative heading
   - Speed

4. **Waypoints**: Future path reference points (up to `max_waypoints`):
   - Relative position (x, y) in ego-centric coordinates
   - Relative heading

5. **Lane Info**: A 2-dimensional array containing:
   - Lane width
   - Lateral offset from lane center

Sources: [easycarla/envs/carla_env.py:513-683]().

## Action Space

The action space is a 3-dimensional continuous space representing:

1. **Throttle**: Range [0.0, 1.0]
2. **Steering**: Range [-1.0, 1.0]
3. **Brake**: Range [0.0, 1.0]

These control inputs are directly applied to the ego vehicle in CARLA through the `carla.VehicleControl` interface.

Sources: [easycarla/envs/carla_env.py:43-46](), [easycarla/envs/carla_env.py:252-258]().

## Reward and Cost Structure

EasyCarla implements separate reward and cost functions, making it suitable for both standard RL and safety-constrained RL research.

### Reward Function

The reward function balances several components:

1. **Forward Progress**: Rewards driving at the desired speed
2. **Lane Keeping**: Penalizes deviation from lane center
3. **Smooth Driving**: Penalizes lateral acceleration
4. **Efficiency**: Penalizes stationary behavior when no obstacles ahead
5. **Safety**: Heavy penalties for collisions and off-road events

Sources: [easycarla/envs/carla_env.py:702-738]().

### Cost Function

The cost function specifically targets safety aspects:

1. **Collision Cost**: Penalizes vehicle collisions
2. **Off-Road Cost**: Penalizes driving outside the designated lane
3. **Speed Limit Cost**: Penalizes exceeding the desired speed

This cost signal can be used in safe RL algorithms that aim to maintain constraints while optimizing reward.

Sources: [easycarla/envs/carla_env.py:740-768]().

## Termination Conditions

Episodes terminate when any of the following conditions are met:

1. Collision with any object
2. Maximum episode length reached
3. Vehicle leaves drivable area
4. Vehicle heading deviates too much from lane direction (wrong-way driving)
5. Vehicle deviates too far from lane center

Sources: [easycarla/envs/carla_env.py:770-822]().

## Environment Customization

EasyCarla offers several customization options:

1. **View Mode**: Choose between top-down view ('top') or follow view ('follow')
2. **Traffic Settings**: Enable or disable traffic lights
3. **Vehicle Density**: Configure the number of surrounding vehicles and pedestrians
4. **Sensor Configuration**: Adjust LiDAR range and other parameters
5. **Visual Debugging**: Toggle waypoint visualization

Sources: [easycarla/envs/carla_env.py:17-46](), [easycarla/envs/carla_env.py:684-698]().

## Usage Example

For detailed usage examples, see the [Quick Start](#1.2) page. The environment follows the standard Gym interface pattern:

```python
import gym
import easycarla

# Create environment
env = gym.make('CarlaEnv-v0', params={...})

# Reset environment
obs = env.reset()

# Interaction loop
done = False
while not done:
    # Select action (example: random action)
    action = env.action_space.sample()
    
    # Step environment
    obs, reward, cost, done, info = env.step(action)
```

For more detailed exploration of the observation and action spaces, see [Observations and Actions](#2.2).

---

