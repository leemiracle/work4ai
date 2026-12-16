<!-- source: DeepWiki mcp.deepwiki.com · repo cjy1992/gym-carla · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an overview of the `gym-carla` repository, which implements an OpenAI Gym-compatible wrapper for the CARLA autonomous driving simulator. The system enables reinforcement learning research for autonomous driving by providing standardized observation spaces, action spaces, and reward functions within the CARLA simulation environment.

For specific installation instructions, see [Installation and Setup](#1.1). For detailed configuration options, see [Configuration and Parameters](#4). For information about the core environment implementation, see [CarlaEnv Core Environment](#2).

## System Architecture

The gym-carla system acts as a bridge between reinforcement learning agents and the CARLA simulator, providing a standardized interface while managing complex simulation state and multi-modal sensor data processing.

### High-Level System Integration

```mermaid
graph TB
    subgraph "RL Agent Environment"
        RL_AGENT["RL Agent"]
        GYM_INTERFACE["OpenAI Gym Interface"]
    end
    
    subgraph "gym-carla Package"  
        CARLA_ENV["CarlaEnv"]
        OBS_PROCESSING["Observation Processing"]
        ACTION_PROCESSING["Action Processing"]
        REWARD_SYSTEM["Reward System"]
    end
    
    subgraph "CARLA Simulator"
        CARLA_SERVER["CARLA Server"]
        WORLD_STATE["World State"]
        VEHICLE_CONTROL["Vehicle Control"]
    end
    
    subgraph "Rendering & Visualization"
        BIRDEYE_RENDER["BirdeyeRender"]
        MAP_IMAGE["MapImage"] 
        PYGAME_DISPLAY["Pygame Display"]
    end
    
    RL_AGENT --> GYM_INTERFACE
    GYM_INTERFACE --> CARLA_ENV
    CARLA_ENV --> OBS_PROCESSING
    CARLA_ENV --> ACTION_PROCESSING  
    CARLA_ENV --> REWARD_SYSTEM
    
    CARLA_ENV --> CARLA_SERVER
    CARLA_SERVER --> WORLD_STATE
    ACTION_PROCESSING --> VEHICLE_CONTROL
    VEHICLE_CONTROL --> CARLA_SERVER
    
    OBS_PROCESSING --> BIRDEYE_RENDER
    BIRDEYE_RENDER --> MAP_IMAGE
    BIRDEYE_RENDER --> PYGAME_DISPLAY
    
    WORLD_STATE --> OBS_PROCESSING
```

**Sources:** [README.md:1-80]()

### Core Component Architecture

```mermaid
graph LR
    subgraph "CarlaEnv Main Class"
        CARLA_ENV_INIT["__init__()"]
        CARLA_ENV_RESET["reset()"]
        CARLA_ENV_STEP["step()"]
        CARLA_ENV_RENDER["render()"]
    end
    
    subgraph "Observation Components"
        CAMERA_OBS["camera observation"]
        LIDAR_OBS["lidar observation"] 
        BIRDEYE_OBS["birdeye observation"]
        STATE_VEC["state vector"]
        PIXOR_OBS["pixor observations"]
    end
    
    subgraph "Supporting Systems"
        ROUTE_PLANNER["RoutePlanner"]
        BIRDEYE_RENDER["BirdeyeRender"]
        MISC_UTILS["misc utilities"]
        COORDINATE_TRANSFORM["coordinate transforms"]
    end
    
    subgraph "CARLA Integration"
        WORLD_CONNECTION["world connection"]
        ACTOR_SPAWNING["actor spawning"]
        SENSOR_ATTACHMENT["sensor attachment"]
        SYNC_MODE["synchronous mode"]
    end
    
    CARLA_ENV_INIT --> ROUTE_PLANNER
    CARLA_ENV_INIT --> BIRDEYE_RENDER
    CARLA_ENV_INIT --> WORLD_CONNECTION
    
    CARLA_ENV_RESET --> ACTOR_SPAWNING
    CARLA_ENV_RESET --> SENSOR_ATTACHMENT
    CARLA_ENV_RESET --> SYNC_MODE
    
    CARLA_ENV_STEP --> CAMERA_OBS
    CARLA_ENV_STEP --> LIDAR_OBS
    CARLA_ENV_STEP --> BIRDEYE_OBS
    CARLA_ENV_STEP --> STATE_VEC
    CARLA_ENV_STEP --> PIXOR_OBS
    
    CARLA_ENV_RENDER --> BIRDEYE_RENDER
    BIRDEYE_RENDER --> MISC_UTILS
    MISC_UTILS --> COORDINATE_TRANSFORM
```

**Sources:** [README.md:48-58]()

## Multi-Modal Observation System

The gym-carla environment provides a comprehensive observation dictionary containing multiple sensor modalities and state representations designed for autonomous driving tasks.

### Observation Space Structure

| Observation Key | Type | Description | Dimensions |
|----------------|------|-------------|------------|
| `camera` | RGB Image | Front-view camera feed | Configurable resolution |
| `lidar` | Point Cloud | Birdeye view LiDAR data | 2D projection |
| `birdeye` | Semantic Map | Birdeye semantic representation | 2D grid |
| `state` | Vector | Lateral distance, heading error, speed, front vehicle indicator | 4-element vector |
| `pixor_*` | Multiple | Optional PIXOR perception outputs | Various dimensions |

The state vector specifically contains:
- Lateral distance to target lane center (meters)
- Heading error to target lane center (radians) 
- Ego vehicle speed (meters per second)
- Front vehicle safety indicator (binary)

**Sources:** [README.md:49-54]()

## Reward and Termination System

### Reward Function Components

The reward system uses a weighted combination of driving performance metrics:

```mermaid
graph TB
    subgraph "Reward Components"
        SPEED_REWARD["Longitudinal Speed Reward"]
        COLLISION_PENALTY["Collision Penalty"]
        SPEED_LIMIT_PENALTY["Max Speed Penalty"]
        LANE_PENALTY["Out of Lane Penalty"] 
        STEERING_PENALTY["Large Steering Penalty"]
        LATERAL_ACCEL_PENALTY["Lateral Acceleration Penalty"]
    end
    
    subgraph "Reward Calculation"
        WEIGHTED_SUM["Weighted Sum"]
        FINAL_REWARD["Final Reward"]
    end
    
    SPEED_REWARD --> WEIGHTED_SUM
    COLLISION_PENALTY --> WEIGHTED_SUM
    SPEED_LIMIT_PENALTY --> WEIGHTED_SUM
    LANE_PENALTY --> WEIGHTED_SUM
    STEERING_PENALTY --> WEIGHTED_SUM
    LATERAL_ACCEL_PENALTY --> WEIGHTED_SUM
    
    WEIGHTED_SUM --> FINAL_REWARD
```

### Termination Conditions

Episodes terminate when any of the following conditions occur:
- Ego vehicle collision with other actors or environment
- Ego vehicle drives out of designated lane boundaries
- Ego vehicle reaches the destination waypoint
- Maximum episode timesteps reached

The termination logic can be customized by modifying the `_terminal` function, and reward computation can be customized via the `_get_reward` function.

**Sources:** [README.md:55-58]()

## Integration with Research Applications

The gym-carla environment has been designed to support various autonomous driving research applications:

### Deep Reinforcement Learning
- End-to-end autonomous driving policy learning
- Urban scenario navigation with enhanced safety
- Interpretable latent representation learning

### Deep Imitation Learning  
- Generic urban scenario driving
- Complex intersection and roundabout navigation
- Behavior cloning from expert demonstrations

### Perception and Representation Learning
- Sequential latent representation learning
- Multi-modal sensor fusion
- Object detection and localization mapping

**Sources:** [README.md:59-80]()

## Dependencies and Requirements

The system requires:
- Ubuntu 16.04 operating system
- CARLA 0.9.6 simulator
- Python 3.6 with conda environment management
- OpenAI Gym framework compatibility
- Pygame for rendering and visualization

For complete setup instructions including CARLA server configuration and environment variable setup, see [Installation and Setup](#1.1).

**Sources:** [README.md:4-28]()

---

