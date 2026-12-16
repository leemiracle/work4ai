# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document covers the complete installation and setup process for the gym-carla environment, including system requirements, dependency management, CARLA simulator configuration, and verification procedures. For information about basic usage patterns and example scripts, see [Quick Start Guide](#1.2). For detailed configuration options, see [Configuration and Parameters](#4).

## System Requirements

The gym-carla environment has specific system dependencies that must be satisfied before installation:

| Component | Requirement | Notes |
|-----------|------------|-------|
| Operating System | Ubuntu 16.04 | Primary supported platform |
| Python Version | 3.6 | Managed through conda environment |
| CARLA Version | 0.9.6 | Specific version required for compatibility |
| Graphics | OpenGL support | Required for CARLA rendering |

**Sources:** [README.md:4-5]()

## Installation Workflow

The installation process follows a sequential dependency chain where each component must be properly configured before proceeding to the next step.

```mermaid
flowchart TD
    START["Start Installation"] --> CONDA["Create conda environment<br/>python=3.6"]
    CONDA --> CLONE["Clone gym-carla repository<br/>git clone"]
    CLONE --> DEPS["Install Python dependencies<br/>requirements.txt"]
    DEPS --> PKG["Install gym-carla package<br/>pip install -e ."]
    PKG --> CARLA_DL["Download CARLA_0.9.6<br/>carla-simulator/carla/releases"]
    CARLA_DL --> EXTRACT["Extract CARLA archive<br/>to target directory"]
    EXTRACT --> PYTHONPATH["Configure PYTHONPATH<br/>carla-0.9.6-py3.5-linux-x86_64.egg"]
    PYTHONPATH --> VERIFY["Verify installation<br/>test.py"]
    VERIFY --> END["Installation Complete"]
    
    CONDA --> ENV_ACTIVATE["conda activate env_name"]
    ENV_ACTIVATE --> CLONE
```

**Sources:** [README.md:8-28]()

## Python Environment Setup

Create an isolated conda environment to manage dependencies and avoid conflicts with system packages:

```bash
$ conda create -n env_name python=3.6
$ conda activate env_name
```

The Python 3.6 requirement is critical for compatibility with the CARLA Python API egg file distribution.

**Sources:** [README.md:9-12]()

## Repository Installation

Clone the repository and install both dependencies and the package itself:

```bash
$ git clone https://github.com/cjy1992/gym-carla.git
$ cd gym-carla
$ pip install -r requirements.txt
$ pip install -e .
```

The `-e` flag installs the package in editable mode, allowing modifications to the source code without reinstallation.

**Sources:** [README.md:14-23]()

## Dependency Architecture

The gym-carla package has a specific dependency structure that must be satisfied for proper operation:

```mermaid
graph TB
    subgraph "System Level"
        UBUNTU["Ubuntu 16.04"]
        PYTHON["Python 3.6"]
        OPENGL["OpenGL drivers"]
    end
    
    subgraph "Python Packages"
        GYM["gym==0.12.5"]
        PYGAME["pygame==1.9.6"]
        SKIMAGE["scikit-image==0.16.2"]
    end
    
    subgraph "CARLA Components"
        CARLA_SERVER["CarlaUE4.sh<br/>Simulation Server"]
        CARLA_EGG["carla-0.9.6-py3.5-linux-x86_64.egg<br/>Python API"]
        CARLA_MAPS["Town Maps<br/>OpenDRIVE format"]
    end
    
    subgraph "gym-carla Package"
        SETUP_PY["setup.py<br/>Package Definition"]
        CARLA_ENV["CarlaEnv<br/>Main Environment Class"]
        TEST_PY["test.py<br/>Verification Script"]
    end
    
    UBUNTU --> PYTHON
    PYTHON --> GYM
    PYTHON --> PYGAME
    PYTHON --> SKIMAGE
    
    GYM --> SETUP_PY
    PYGAME --> SETUP_PY
    SETUP_PY --> CARLA_ENV
    
    CARLA_EGG --> CARLA_ENV
    CARLA_SERVER --> CARLA_ENV
    CARLA_MAPS --> CARLA_SERVER
    
    OPENGL --> CARLA_SERVER
    CARLA_ENV --> TEST_PY
```

**Sources:** [requirements.txt:1-3](), [setup.py:3-6](), [README.md:25-28]()

## CARLA Simulator Setup

Download and configure the CARLA simulator version 0.9.6:

1. **Download CARLA**: Obtain the specific release from the official repository
2. **Extract Archive**: Unpack to a dedicated directory
3. **Configure PYTHONPATH**: Add the Python API egg to the environment

```bash
$ export PYTHONPATH=$PYTHONPATH:$YourFolder$/CARLA_0.9.6/PythonAPI/carla/dist/carla-0.9.6-py3.5-linux-x86_64.egg
```

The `PYTHONPATH` configuration is essential for the gym-carla environment to import CARLA Python modules successfully.

**Sources:** [README.md:25-28]()

## Server Startup and Verification

### CARLA Server Launch

Start the CARLA simulation server using one of two modes:

**Windowed Mode** (for development and debugging):
```bash
$ ./CarlaUE4.sh -windowed -carla-port=2000
```

**Headless Mode** (for training and batch processing):
```bash
$ DISPLAY= ./CarlaUE4.sh -opengl -carla-port=2000
```

The server must be running on port 2000 (default) before launching gym-carla environments.

### Installation Verification

Verify the complete installation by running the provided test script:

```bash
$ python test.py
```

The `test.py` script initializes a `CarlaEnv` instance and demonstrates basic environment interaction patterns, confirming that all components are properly integrated.

**Sources:** [README.md:31-46]()

## Environment Configuration

The gym-carla environment requires specific environment variables and runtime configuration:

| Variable | Purpose | Example Value |
|----------|---------|---------------|
| `PYTHONPATH` | CARLA Python API access | `$PYTHONPATH:/.../carla-0.9.6-py3.5-linux-x86_64.egg` |
| `DISPLAY` | Graphics display control | Empty for headless mode |

For detailed parameter configuration options, see [Configuration and Parameters](#4).

**Sources:** [README.md:27-28](), [README.md:39]()

## Troubleshooting Common Issues

### Python API Import Errors
- Verify `PYTHONPATH` includes the correct egg file path
- Confirm Python 3.6 is active in the conda environment
- Check that CARLA 0.9.6 matches the egg file version

### Server Connection Failures
- Ensure CARLA server is running before launching gym-carla
- Verify port 2000 is available and not blocked by firewall
- Check that server startup completed without errors

### Dependency Conflicts
- Use isolated conda environment to avoid package conflicts
- Install exact versions specified in `requirements.txt`
- Verify OpenGL drivers are properly installed for rendering

**Sources:** [README.md:25-46]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [test.py](test.py)

</details>



This guide demonstrates how to quickly start using the gym-carla environment with the provided test example. It covers the basic usage pattern, key configuration parameters, and observation structure to get you running your first autonomous driving simulation.

For detailed installation instructions, see [Installation and Setup](#1.1). For comprehensive environment configuration options, see [Configuration and Parameters](#4).

## Running the Test Example

The quickest way to get started is by running the provided test script after completing installation and starting the CARLA server.

### Basic Execution Flow

```mermaid
flowchart TD
    START["Start CARLA Server"] --> SCRIPT["python test.py"]
    SCRIPT --> MAKE["gym.make('carla-v0', params=params)"]
    MAKE --> RESET["env.reset()"]
    RESET --> LOOP["Main Loop"]
    
    subgraph LOOP["Main Simulation Loop"]
        ACTION["action = [2.0, 0.0]"]
        STEP["obs, r, done, info = env.step(action)"]
        CHECK["if done:"]
        RESET_EPISODE["env.reset()"]
        
        ACTION --> STEP
        STEP --> CHECK
        CHECK -->|True| RESET_EPISODE
        CHECK -->|False| ACTION
        RESET_EPISODE --> ACTION
    end
```

**Test Script Execution Flow**  
Sources: [test.py:42-52]()

### Environment Initialization

The `CarlaEnv` is created through the OpenAI Gym interface using a comprehensive parameters dictionary:

```mermaid
graph LR
    subgraph "params Dictionary"
        VEHICLES["'number_of_vehicles': 100"]
        WALKERS["'number_of_walkers': 0"]
        DISPLAY["'display_size': 256"]
        DISCRETE["'discrete': False"]
        PORT["'port': 2000"]
        TOWN["'town': 'Town03'"]
        TASK["'task_mode': 'random'"]
        MAX_TIME["'max_time_episode': 1000"]
    end
    
    subgraph "gym.make() Call"
        MAKE["gym.make('carla-v0', params=params)"]
    end
    
    subgraph "CarlaEnv Instance"
        ENV["env: CarlaEnv"]
        METHODS["Methods: reset(), step(), close()"]
    end
    
    VEHICLES --> MAKE
    WALKERS --> MAKE
    DISPLAY --> MAKE
    DISCRETE --> MAKE
    PORT --> MAKE
    TOWN --> MAKE
    TASK --> MAKE
    MAX_TIME --> MAKE
    
    MAKE --> ENV
    ENV --> METHODS
```

**Parameter Configuration and Environment Creation**  
Sources: [test.py:14-43]()

## Key Configuration Parameters

The test script demonstrates essential configuration options through the `params` dictionary:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `number_of_vehicles` | 100 | Background traffic density |
| `display_size` | 256 | Bird's eye view render resolution |
| `discrete` | False | Use continuous action space |
| `port` | 2000 | CARLA server connection port |
| `town` | 'Town03' | Simulation map selection |
| `task_mode` | 'random' | Episode initialization mode |
| `max_time_episode` | 1000 | Maximum timesteps per episode |
| `continuous_accel_range` | [-3.0, 3.0] | Acceleration limits (m/s²) |
| `continuous_steer_range` | [-0.3, 0.3] | Steering angle limits (rad) |

Sources: [test.py:14-40]()

## Action Format

The test script uses a simple continuous action format:

```python
action = [2.0, 0.0]  # [acceleration, steering_angle]
```

- First element: acceleration in m/s² (within `continuous_accel_range`)
- Second element: steering angle in radians (within `continuous_steer_range`)

Sources: [test.py:47]()

## Observation Structure

The environment returns a multi-modal observation dictionary containing:

| Observation Key | Description | Source |
|----------------|-------------|---------|
| `camera` | Front-view RGB camera image | Vehicle-mounted camera sensor |
| `lidar` | Bird's eye view LiDAR point cloud | Vehicle-mounted LiDAR sensor |
| `birdeye` | Bird's eye view semantic segmentation | Rendered semantic view |
| `state` | State vector (4 elements) | Computed vehicle state |

### State Vector Components

The `obs['state']` vector contains four elements:
1. **Lateral distance**: Distance to target lane center (meters)
2. **Heading error**: Angular deviation from target direction (radians)
3. **Speed**: Current vehicle velocity (m/s)
4. **Front vehicle indicator**: Boolean for nearby vehicle detection

Sources: [README.md:53]()

## Episode Termination

Episodes terminate when any of these conditions occur:
- Vehicle collision
- Out of lane boundary (threshold: `out_lane_thres`)
- Destination reached
- Maximum timesteps exceeded (`max_time_episode`)

The termination logic can be customized by modifying the `_terminal` function in the `CarlaEnv` class.

Sources: [README.md:55]()

## Reward Structure

The reward function combines multiple components:
- **Longitudinal speed**: Encourages forward progress
- **Collision penalty**: Negative reward for crashes
- **Speed limit penalty**: Penalty for exceeding maximum speed
- **Lane departure penalty**: Penalty for leaving lane boundaries
- **Steering penalty**: Penalty for excessive steering
- **Lateral acceleration penalty**: Penalty for harsh lateral movements

The reward function can be customized by modifying the `_get_reward` function in the `CarlaEnv` class.

Sources: [README.md:57]()

## Running the Test

1. Ensure CARLA server is running:
   ```bash
   ./CarlaUE4.sh -windowed -carla-port=2000
   ```

2. Execute the test script:
   ```bash
   python test.py
   ```

3. The simulation will start with the ego vehicle applying constant acceleration (2.0 m/s²) and zero steering, running until collision or other termination condition.

Sources: [README.md:31-45](), [test.py:54]()

## Next Steps

- **Customize parameters**: Modify the `params` dictionary in [test.py:14-40]() to experiment with different scenarios
- **Implement RL agent**: Replace the fixed action `[2.0, 0.0]` with an RL algorithm
- **Explore observations**: Print and visualize the observation dictionary components
- **Custom rewards**: Modify reward and termination conditions for specific tasks

For detailed environment configuration, see [Configuration and Parameters](#4). For observation space details, see [Observation Space](#2.1). For custom reward functions, see [Rewards and Termination](#2.3).

Sources: [test.py:1-55](), [README.md:1-80]()

---

# Page: CarlaEnv Core Environment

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

# Page: Observation Space

# Observation Space

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gym_carla/envs/carla_env.py](gym_carla/envs/carla_env.py)

</details>



This document explains the multi-modal observation space provided by the `CarlaEnv` class in gym-carla. The observation space combines visual sensors (camera, lidar, birdeye view) with state information to provide comprehensive environmental awareness for reinforcement learning agents. 

For information about action processing and vehicle control, see [Action Space and Control](#2.2). For details on environment configuration parameters, see [Configuration and Parameters](#4).

## Overview

The `CarlaEnv` observation space is implemented as a `gym.spaces.Dict` containing multiple observation modalities. The core observations include camera images, lidar point clouds, birdeye semantic views, and state vectors. When PIXOR mode is enabled, additional perception-focused observations are included for advanced vehicle detection and localization tasks.

### Observation Space Structure

```mermaid
graph TB
    subgraph "CarlaEnv Observation Dictionary"
        OBS_DICT["observation_space<br/>gym.spaces.Dict"]
        
        subgraph "Core Observations"
            CAM["'camera'<br/>RGB Camera View<br/>Box(0-255, (obs_size, obs_size, 3))"]
            LID["'lidar'<br/>Birdeye Lidar View<br/>Box(0-255, (obs_size, obs_size, 3))"] 
            BIRD["'birdeye'<br/>Semantic Scene View<br/>Box(0-255, (obs_size, obs_size, 3))"]
            STATE["'state'<br/>Vehicle State Vector<br/>Box([-2,-1,-5,0], [2,1,30,1])"]
        end
        
        subgraph "Optional PIXOR Observations"
            ROAD["'roadmap'<br/>Road Network View<br/>Box(0-255, (obs_size, obs_size, 3))"]
            VH_CLAS["'vh_clas'<br/>Vehicle Classification<br/>Box(0-1, (pixor_size, pixor_size, 1))"]
            VH_REGR["'vh_regr'<br/>Vehicle Regression<br/>Box(-5-5, (pixor_size, pixor_size, 6))"]
            PIX_STATE["'pixor_state'<br/>Ego State for PIXOR<br/>Box([-1000,-1000,-1,-1,-5], [1000,1000,1,1,20])"]
        end
    end
    
    OBS_DICT --> CAM
    OBS_DICT --> LID  
    OBS_DICT --> BIRD
    OBS_DICT --> STATE
    OBS_DICT -.->|if pixor=True| ROAD
    OBS_DICT -.->|if pixor=True| VH_CLAS
    OBS_DICT -.->|if pixor=True| VH_REGR
    OBS_DICT -.->|if pixor=True| PIX_STATE
```

**Sources:** [gym_carla/envs/carla_env.py:71-84]()

## Observation Generation Pipeline

The observation generation process occurs in the `_get_obs()` method and involves multiple rendering systems and sensor data processing steps.

```mermaid
flowchart TD
    subgraph "CARLA Sensors"
        CAM_SENSOR["camera_sensor<br/>sensor.camera.rgb"]
        LID_SENSOR["lidar_sensor<br/>sensor.lidar.ray_cast"] 
        COL_SENSOR["collision_sensor<br/>sensor.other.collision"]
    end
    
    subgraph "Rendering System"
        BIRD_RENDER["birdeye_render<br/>BirdeyeRender instance"]
        PYGAME_DISP["display<br/>pygame.display"]
    end
    
    subgraph "_get_obs() Processing"
        BIRD_GEN["Birdeye View Generation<br/>roadmap + actors + waypoints"]
        LID_PROC["Lidar Processing<br/>point cloud → histogram → image"]
        CAM_PROC["Camera Processing<br/>resize to obs_size"]
        STATE_CALC["State Calculation<br/>lateral_dis, delta_yaw, speed, vehicle_front"]
        PIX_PROC["PIXOR Processing<br/>vh_clas, vh_regr maps"]
    end
    
    subgraph "Output Observations"
        OBS_DICT_OUT["obs dictionary<br/>returned to agent"]
    end
    
    CAM_SENSOR -->|camera_img| CAM_PROC
    LID_SENSOR -->|lidar_data| LID_PROC
    
    BIRD_RENDER --> BIRD_GEN
    PYGAME_DISP --> BIRD_GEN
    PYGAME_DISP --> LID_PROC
    
    BIRD_GEN --> OBS_DICT_OUT
    LID_PROC --> OBS_DICT_OUT
    CAM_PROC --> OBS_DICT_OUT
    STATE_CALC --> OBS_DICT_OUT
    PIX_PROC -.->|if pixor=True| OBS_DICT_OUT
    
    subgraph "External Data"
        EGO_TRANS["ego.get_transform()"]
        EGO_VEL["ego.get_velocity()"]
        WAYPTS["waypoints from routeplanner"]
        WORLD_ACTORS["world.get_actors()"]
    end
    
    EGO_TRANS --> STATE_CALC
    EGO_VEL --> STATE_CALC
    WAYPTS --> STATE_CALC
    WORLD_ACTORS --> PIX_PROC
```

**Sources:** [gym_carla/envs/carla_env.py:457-596]()

## Core Observation Components

### Camera Observation

The `'camera'` observation provides a front-facing RGB view from the ego vehicle's perspective.

| Property | Value |
|----------|--------|
| **Key** | `'camera'` |
| **Space** | `spaces.Box(low=0, high=255, shape=(obs_size, obs_size, 3), dtype=np.uint8)` |
| **Sensor** | `sensor.camera.rgb` |
| **Processing** | Resized from raw camera data to `obs_size` × `obs_size` |
| **Configuration** | FOV: 110°, Position: (0.8, 0, 1.7) relative to ego vehicle |

The camera sensor is configured in the constructor and attached to the ego vehicle during `reset()`. The raw camera data is processed in the callback function `get_camera_img()` and resized in `_get_obs()`.

**Sources:** [gym_carla/envs/carla_env.py:122-132](), [gym_carla/envs/carla_env.py:232-239](), [gym_carla/envs/carla_env.py:525-528]()

### Lidar Observation  

The `'lidar'` observation creates a birdeye view representation of the lidar point cloud data.

| Property | Value |
|----------|--------|
| **Key** | `'lidar'` |  
| **Space** | `spaces.Box(low=0, high=255, shape=(obs_size, obs_size, 3), dtype=np.uint8)` |
| **Sensor** | `sensor.lidar.ray_cast` with 32 channels, 5000m range |
| **Processing** | 3D point cloud → 2D histogram → RGB image |
| **Content** | Ground points (R), Above-ground points (G), Waypoints (B) |

The lidar processing involves binning the 3D point cloud into spatial bins and creating a three-channel image representation where different height levels are encoded in different color channels.

**Sources:** [gym_carla/envs/carla_env.py:114-121](), [gym_carla/envs/carla_env.py:225-229](), [gym_carla/envs/carla_env.py:492-523]()

### Birdeye Observation

The `'birdeye'` observation provides a semantic top-down view of the environment around the ego vehicle.

| Property | Value |
|----------|--------|
| **Key** | `'birdeye'` |
| **Space** | `spaces.Box(low=0, high=255, shape=(obs_size, obs_size, 3), dtype=np.uint8)` |
| **Renderer** | `BirdeyeRender` class |
| **Content** | Roadmap, vehicles, walkers, waypoints (optional) |
| **View Range** | `obs_range` meters around ego vehicle |

The birdeye view is generated by the `BirdeyeRender` system, which composites multiple layers including the road network, vehicle polygons, walker positions, and planned waypoints.

**Sources:** [gym_carla/envs/carla_env.py:459-471](), [gym_carla/envs/carla_env.py:332-347]()

### State Vector Observation

The `'state'` observation provides a compact numerical representation of the ego vehicle's state relative to the planned path.

| Property | Value |
|----------|--------|
| **Key** | `'state'` |
| **Space** | `spaces.Box(np.array([-2, -1, -5, 0]), np.array([2, 1, 30, 1]), dtype=np.float32)` |
| **Components** | [lateral_distance, heading_error, speed, vehicle_front] |
| **Units** | [meters, radians, m/s, boolean] |

The state vector components are calculated as:
- **lateral_distance**: Lateral offset from lane center line
- **heading_error**: Angular difference between ego heading and lane direction  
- **speed**: Ego vehicle speed magnitude
- **vehicle_front**: Binary indicator of vehicle presence ahead

**Sources:** [gym_carla/envs/carla_env.py:533-543]()

## PIXOR Observations

When `pixor=True` in the configuration, additional observations are generated for advanced perception tasks based on the PIXOR detection framework.

### Roadmap Observation

| Property | Value |
|----------|--------|
| **Key** | `'roadmap'` |
| **Space** | `spaces.Box(low=0, high=255, shape=(obs_size, obs_size, 3), dtype=np.uint8)` |
| **Content** | Road network and lane markings with ego vehicle overlay |

### Vehicle Classification Map

| Property | Value |
|----------|--------|
| **Key** | `'vh_clas'` |
| **Space** | `spaces.Box(low=0, high=1, shape=(pixor_size, pixor_size, 1), dtype=np.float32)` |
| **Content** | Binary classification map indicating vehicle presence |

### Vehicle Regression Map

| Property | Value |
|----------|--------|
| **Key** | `'vh_regr'` |
| **Space** | `spaces.Box(low=-5, high=5, shape=(pixor_size, pixor_size, 6), dtype=np.float32)` |
| **Content** | 6-dimensional regression parameters [cos_θ, sin_θ, dx, dy, log_w, log_l] |

### PIXOR State Vector

| Property | Value |
|----------|--------|
| **Key** | `'pixor_state'` |
| **Space** | `spaces.Box(np.array([-1000, -1000, -1, -1, -5]), np.array([1000, 1000, 1, 1, 20]), dtype=np.float32)` |
| **Content** | [ego_x, ego_y, cos(ego_yaw), sin(ego_yaw), speed] |

The PIXOR observations are generated by iterating through all vehicles in the world and encoding their geometric properties into pixel-wise classification and regression maps.

**Sources:** [gym_carla/envs/carla_env.py:545-594]()

## Configuration Parameters

The observation space behavior is controlled by several parameters in the `params` dictionary:

| Parameter | Purpose | Default Range |
|-----------|---------|---------------|
| `obs_range` | Observation range in meters | Typical: 32-64m |
| `obs_size` | Output image resolution | Derived: `obs_range/lidar_bin` |
| `lidar_bin` | Lidar spatial bin size | Typical: 0.5-1.0m |
| `display_route` | Include waypoints in visualizations | Boolean |
| `pixor` | Enable PIXOR observations | Boolean |
| `pixor_size` | PIXOR map resolution | Typical: 64×64 |

**Sources:** [gym_carla/envs/carla_env.py:32-52]()

---

# Page: Action Space and Control

# Action Space and Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_carla/envs/carla_env.py](gym_carla/envs/carla_env.py)
- [test.py](test.py)

</details>



This document covers the action space definition and control mechanisms in the gym-carla environment, including how agent actions are processed and converted into CARLA vehicle controls. The action space supports both discrete and continuous control modes, with configurable parameters for acceleration and steering ranges.

For information about observation spaces and sensor data, see [Observation Space](#2.1). For reward calculation and episode termination, see [Rewards and Termination](#2.3).

## Action Space Types

The `CarlaEnv` class supports two action space modes: discrete and continuous. The mode is determined by the `discrete` parameter in the environment configuration.

### Discrete Action Space

In discrete mode, the action space is defined as a `Discrete` space with `n_acc * n_steer` possible actions, where actions are combinations of discrete acceleration and steering values.

| Parameter | Description | Default Values |
|-----------|-------------|----------------|
| `discrete_acc` | Available acceleration values (m/s²) | `[-3.0, 0.0, 3.0]` |
| `discrete_steer` | Available steering angles (radians) | `[-0.2, 0.0, 0.2]` |

The total action space size is the Cartesian product of acceleration and steering options. For default values, this creates 9 possible actions (3 × 3).

### Continuous Action Space

In continuous mode, the action space is a `Box` space with two dimensions: acceleration and steering angle.

| Parameter | Description | Default Range |
|-----------|-------------|---------------|
| `continuous_accel_range` | Acceleration range (m/s²) | `[-3.0, 3.0]` |
| `continuous_steer_range` | Steering angle range (radians) | `[-0.3, 0.3]` |

**Action Space Definition Diagram**
```mermaid
graph TB
    CONFIG["params dict"] --> DISCRETE_FLAG["discrete: bool"]
    CONFIG --> DISC_ACC["discrete_acc: list"]
    CONFIG --> DISC_STEER["discrete_steer: list"]
    CONFIG --> CONT_ACC["continuous_accel_range: [min, max]"]
    CONFIG --> CONT_STEER["continuous_steer_range: [min, max]"]
    
    DISCRETE_FLAG --> DISC_BRANCH{"discrete == True?"}
    DISC_BRANCH -->|Yes| DISC_SPACE["spaces.Discrete(n_acc * n_steer)"]
    DISC_BRANCH -->|No| CONT_SPACE["spaces.Box([acc_min, steer_min], [acc_max, steer_max])"]
    
    DISC_ACC --> N_ACC["n_acc = len(discrete_acc)"]
    DISC_STEER --> N_STEER["n_steer = len(discrete_steer)"]
    N_ACC --> DISC_SPACE
    N_STEER --> DISC_SPACE
    
    CONT_ACC --> CONT_SPACE
    CONT_STEER --> CONT_SPACE
    
    DISC_SPACE --> ACTION_SPACE["self.action_space"]
    CONT_SPACE --> ACTION_SPACE
```

Sources: [gym_carla/envs/carla_env.py:60-70](), [test.py:20-24]()

## Action Processing Pipeline

The action processing occurs in the `step()` method, converting agent actions into CARLA vehicle controls through a multi-stage pipeline.

**Action Processing Flow Diagram**
```mermaid
flowchart TB
    AGENT_ACTION["Agent Action"] --> ACTION_TYPE{"Action Type"}
    
    ACTION_TYPE -->|Discrete| DECODE_DISCRETE["Decode Discrete Action"]
    ACTION_TYPE -->|Continuous| EXTRACT_CONTINUOUS["Extract Continuous Values"]
    
    DECODE_DISCRETE --> ACC_DECODE["acc = discrete_act[0][action//n_steer]"]
    DECODE_DISCRETE --> STEER_DECODE["steer = discrete_act[1][action%n_steer]"]
    
    EXTRACT_CONTINUOUS --> ACC_EXTRACT["acc = action[0]"]
    EXTRACT_CONTINUOUS --> STEER_EXTRACT["steer = action[1]"]
    
    ACC_DECODE --> ACC_VALUE["Acceleration Value"]
    STEER_DECODE --> STEER_VALUE["Steering Value"]
    ACC_EXTRACT --> ACC_VALUE
    STEER_EXTRACT --> STEER_VALUE
    
    ACC_VALUE --> THROTTLE_BRAKE_CONV["Throttle/Brake Conversion"]
    THROTTLE_BRAKE_CONV --> THROTTLE_CALC["throttle = clip(acc/3, 0, 1) if acc > 0"]
    THROTTLE_BRAKE_CONV --> BRAKE_CALC["brake = clip(-acc/8, 0, 1) if acc <= 0"]
    
    THROTTLE_CALC --> VEHICLE_CONTROL["carla.VehicleControl()"]
    BRAKE_CALC --> VEHICLE_CONTROL
    STEER_VALUE --> STEER_CONV["steer = -steer (sign flip)"]
    STEER_CONV --> VEHICLE_CONTROL
    
    VEHICLE_CONTROL --> APPLY_CONTROL["ego.apply_control(act)"]
    APPLY_CONTROL --> WORLD_TICK["world.tick()"]
```

Sources: [gym_carla/envs/carla_env.py:257-278]()

## Control Conversion

The environment converts abstract acceleration and steering actions into CARLA's low-level vehicle control parameters.

### Acceleration to Throttle/Brake Conversion

The acceleration value is converted to separate throttle and brake controls:

- **Positive acceleration**: Converted to throttle with scaling factor of 3.0
  - `throttle = np.clip(acc/3, 0, 1)`
  - `brake = 0`

- **Negative acceleration**: Converted to brake with scaling factor of 8.0
  - `throttle = 0`
  - `brake = np.clip(-acc/8, 0, 1)`

### Steering Conversion

The steering angle undergoes a sign flip to match CARLA's coordinate system:
- `carla_steer = -agent_steer`

This accounts for the difference between the agent's steering convention and CARLA's internal representation.

**Control Conversion Implementation**
```mermaid
graph TB
    subgraph "Acceleration Processing"
        ACC_INPUT["acc: float"] --> ACC_SIGN{"acc > 0?"}
        ACC_SIGN -->|Yes| THROTTLE_CALC["throttle = clip(acc/3, 0, 1)<br/>brake = 0"]
        ACC_SIGN -->|No| BRAKE_CALC["throttle = 0<br/>brake = clip(-acc/8, 0, 1)"]
    end
    
    subgraph "Steering Processing"
        STEER_INPUT["steer: float"] --> STEER_FLIP["carla_steer = -steer"]
    end
    
    subgraph "CARLA Vehicle Control"
        THROTTLE_CALC --> VEHICLE_CTRL["carla.VehicleControl()"]
        BRAKE_CALC --> VEHICLE_CTRL
        STEER_FLIP --> VEHICLE_CTRL
        VEHICLE_CTRL --> APPLY["ego.apply_control(act)"]
    end
```

Sources: [gym_carla/envs/carla_env.py:266-276]()

## Configuration Parameters

The action space behavior is controlled through several parameters in the environment configuration dictionary:

| Parameter | Type | Purpose | Example |
|-----------|------|---------|---------|
| `discrete` | bool | Enable discrete action space | `False` |
| `discrete_acc` | list[float] | Discrete acceleration options (m/s²) | `[-3.0, 0.0, 3.0]` |
| `discrete_steer` | list[float] | Discrete steering options (rad) | `[-0.2, 0.0, 0.2]` |
| `continuous_accel_range` | list[float] | Continuous acceleration bounds | `[-3.0, 3.0]` |
| `continuous_steer_range` | list[float] | Continuous steering bounds | `[-0.3, 0.3]` |

### Action Space Initialization

The action space is configured during `CarlaEnv.__init__()`:

1. **Discrete mode**: Creates `spaces.Discrete(n_acc * n_steer)` where actions are encoded as single integers
2. **Continuous mode**: Creates `spaces.Box` with specified acceleration and steering ranges

The discrete action encoding uses integer division and modulo operations to map single action integers to acceleration/steering pairs:
- `acc_index = action // n_steer`
- `steer_index = action % n_steer`

Sources: [gym_carla/envs/carla_env.py:61-70](), [test.py:20-24]()

## Integration with CARLA Simulation

The processed vehicle controls are applied through CARLA's synchronous simulation mode:

1. **Control Application**: `ego.apply_control(carla.VehicleControl(...))`
2. **Simulation Step**: `world.tick()` advances the simulation by one timestep
3. **State Update**: Vehicle polygons and route planner are updated for the next observation

This synchronous approach ensures deterministic behavior for reinforcement learning training, where each action produces consistent simulation results.

Sources: [gym_carla/envs/carla_env.py:275-291]()

---

# Page: Rewards and Termination

# Rewards and Termination

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gym_carla/envs/carla_env.py](gym_carla/envs/carla_env.py)

</details>



This document explains how rewards are calculated and episodes are terminated in the CarlaEnv environment. The reward system encourages safe, smooth driving behavior while the termination conditions define when episodes end due to collisions, goal completion, or safety violations.

For information about observation generation and action processing, see [Observation Space](#2.1) and [Action Space and Control](#2.2). For environment configuration options that affect rewards and termination, see [Configuration and Parameters](#4).

## Reward Function Components

The CarlaEnv implements a multi-component reward function in the `_get_reward()` method that balances speed tracking, safety, and driving smoothness. The reward is calculated at each step and returned along with observations.

### Reward Calculation Flow

```mermaid
flowchart TD
    subgraph "Vehicle State Extraction"
        GET_VEL["ego.get_velocity()"]
        GET_POS["get_pos(ego)"]
        GET_CTRL["ego.get_control()"]
        GET_WP["self.waypoints"]
    end
    
    subgraph "Component Calculations"
        R_SPEED["r_speed = -abs(speed - desired_speed)"]
        R_COLLISION["r_collision = -1 if collision else 0"]
        R_STEER["r_steer = -steer²"]
        R_OUT["r_out = -1 if abs(dis) > out_lane_thres else 0"]
        R_FAST["r_fast = -1 if lspeed_lon > desired_speed else 0"]
        R_LAT["r_lat = -abs(steer) * lspeed_lon²"]
    end
    
    subgraph "Helper Functions"
        GET_LANE_DIS["get_lane_dis(waypoints, ego_x, ego_y)"]
        COLLISION_CHECK["len(collision_hist) > 0"]
    end
    
    FINAL_REWARD["r = 200*r_collision + 1*lspeed_lon + 10*r_fast + 1*r_out + r_steer*5 + 0.2*r_lat - 0.1"]
    
    GET_VEL --> R_SPEED
    GET_VEL --> R_FAST
    GET_VEL --> R_LAT
    GET_POS --> GET_LANE_DIS
    GET_CTRL --> R_STEER
    GET_CTRL --> R_LAT
    GET_LANE_DIS --> R_OUT
    COLLISION_CHECK --> R_COLLISION
    
    R_SPEED --> FINAL_REWARD
    R_COLLISION --> FINAL_REWARD
    R_STEER --> FINAL_REWARD
    R_OUT --> FINAL_REWARD
    R_FAST --> FINAL_REWARD
    R_LAT --> FINAL_REWARD
```

Sources: [gym_carla/envs/carla_env.py:598-634]()

### Individual Reward Components

| Component | Purpose | Calculation | Weight |
|-----------|---------|-------------|---------|
| **Speed Tracking** | Maintain desired speed | `-abs(speed - desired_speed)` | 1.0 |
| **Collision Penalty** | Avoid crashes | `-1` if collision detected | 200.0 |
| **Steering Smoothness** | Minimize sharp turns | `-steer²` | 5.0 |
| **Lane Keeping** | Stay in lane | `-1` if `abs(lateral_distance) > out_lane_thres` | 1.0 |
| **Speed Limit** | Avoid excessive speed | `-1` if longitudinal speed > desired speed | 10.0 |
| **Lateral Acceleration** | Smooth cornering | `-abs(steer) * longitudinal_speed²` | 0.2 |
| **Base Cost** | Time penalty | `-0.1` per step | 1.0 |

The final reward combines these components with different weights to prioritize collision avoidance (weight 200) while encouraging forward progress and smooth driving.

Sources: [gym_carla/envs/carla_env.py:600-632]()

## Termination Conditions

Episodes terminate when safety conditions are violated, goals are reached, or time limits are exceeded. The `_terminal()` method evaluates these conditions in sequence.

### Termination Decision Tree

```mermaid
flowchart TD
    START["_terminal() called"]
    
    GET_EGO_POS["ego_x, ego_y = get_pos(ego)"]
    
    CHECK_COLLISION{"len(collision_hist) > 0?"}
    CHECK_TIME{"time_step > max_time_episode?"}
    CHECK_DEST{"dests is not None?"}
    CHECK_DEST_REACH{"distance to any dest < 4m?"}
    CHECK_LANE{"abs(lateral_distance) > out_lane_thres?"}
    
    TERM_COLLISION["return True<br/>(Collision)"]
    TERM_TIME["return True<br/>(Timeout)"]
    TERM_DEST["return True<br/>(Destination)"]
    TERM_LANE["return True<br/>(Out of Lane)"]
    CONTINUE["return False<br/>(Continue)"]
    
    START --> GET_EGO_POS
    GET_EGO_POS --> CHECK_COLLISION
    CHECK_COLLISION -->|Yes| TERM_COLLISION
    CHECK_COLLISION -->|No| CHECK_TIME
    CHECK_TIME -->|Yes| TERM_TIME
    CHECK_TIME -->|No| CHECK_DEST
    CHECK_DEST -->|Yes| CHECK_DEST_REACH
    CHECK_DEST -->|No| CHECK_LANE
    CHECK_DEST_REACH -->|Yes| TERM_DEST
    CHECK_DEST_REACH -->|No| CHECK_LANE
    CHECK_LANE -->|Yes| TERM_LANE
    CHECK_LANE -->|No| CONTINUE
```

Sources: [gym_carla/envs/carla_env.py:636-660]()

### Termination Conditions Detail

1. **Collision Detection**: Checked via `collision_hist` populated by collision sensor callback
   - Collision sensor attached at [gym_carla/envs/carla_env.py:215-223]()
   - Any collision intensity recorded triggers termination

2. **Time Limit**: Controlled by `max_time_episode` parameter
   - Prevents infinite episodes
   - Default configured in environment parameters

3. **Destination Reached**: Only active when `dests` is defined (e.g., roundabout mode)
   - Uses Euclidean distance threshold of 4 meters
   - Multiple destinations supported for complex scenarios

4. **Lane Departure**: Uses lateral distance from lane center
   - Threshold controlled by `out_lane_thres` parameter
   - Calculated via `get_lane_dis()` utility function

Sources: [gym_carla/envs/carla_env.py:641-658]()

## Code Integration

### Sensor Integration for Rewards and Termination

```mermaid
graph TB
    subgraph "CARLA Sensors"
        COLLISION_SENSOR["collision_sensor"]
        EGO_VEHICLE["ego vehicle"]
        ROUTE_PLANNER["routeplanner"]
    end
    
    subgraph "State Tracking"
        COLLISION_HIST["collision_hist[]"]
        TIME_STEP["time_step"]
        WAYPOINTS["waypoints"]
        VEHICLE_FRONT["vehicle_front"]
    end
    
    subgraph "Reward/Termination Methods"
        GET_REWARD["_get_reward()"]
        TERMINAL["_terminal()"]
        GET_POS["get_pos()"]
        GET_LANE_DIS["get_lane_dis()"]
    end
    
    COLLISION_SENSOR -->|"collision events"| COLLISION_HIST
    EGO_VEHICLE -->|"transform, velocity, control"| GET_REWARD
    EGO_VEHICLE -->|"position"| GET_POS
    ROUTE_PLANNER -->|"waypoints"| WAYPOINTS
    
    COLLISION_HIST --> GET_REWARD
    COLLISION_HIST --> TERMINAL
    TIME_STEP --> TERMINAL
    WAYPOINTS --> GET_LANE_DIS
    
    GET_POS --> GET_LANE_DIS
    GET_LANE_DIS --> GET_REWARD
    GET_LANE_DIS --> TERMINAL
```

Sources: [gym_carla/envs/carla_env.py:110-111](), [gym_carla/envs/carla_env.py:215-223](), [gym_carla/envs/carla_env.py:249-251]()

### Step Method Integration

The reward and termination functions are called during each environment step:

```python
# In step() method at line 303
return (self._get_obs(), self._get_reward(), self._terminal(), copy.deepcopy(info))
```

This ensures rewards are calculated and termination conditions are checked after each action is applied to the environment.

Sources: [gym_carla/envs/carla_env.py:303]()

## Customization Guidelines

### Modifying Reward Weights

The reward function can be customized by modifying the weights in the final calculation:

```python
# Current weights at line 632
r = 200*r_collision + 1*lspeed_lon + 10*r_fast + 1*r_out + r_steer*5 + 0.2*r_lat - 0.1
```

Higher weights increase the importance of specific behaviors:
- Increase collision weight for safety-critical applications
- Increase steering weight for smoother trajectories
- Adjust speed tracking weight for different driving styles

### Adding Custom Termination Conditions

Additional termination conditions can be added to the `_terminal()` method before the final `return False` statement. Common extensions include:
- Maximum steering angle limits
- Proximity to other vehicles
- Custom goal regions beyond simple destinations
- Time-based objectives (e.g., minimum episode duration)

Sources: [gym_carla/envs/carla_env.py:636-660]()

---

# Page: Rendering System

# Rendering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_carla/envs/render.py](gym_carla/envs/render.py)

</details>



This document covers the visual rendering and display system used in gym-carla for creating birdeye view observations and providing visual feedback during training. The rendering system consists of two main components: static map rendering (`MapImage`) and dynamic scene rendering (`BirdeyeRender`), which work together to create composite views of the CARLA simulation environment.

For information about the observation space that uses rendered images, see [Observation Space](#2.1). For route planning visualization, see [Route Planning](#3.1).

## Architecture Overview

The rendering system follows a layered architecture where static map elements are pre-rendered once, and dynamic elements (vehicles, pedestrians, waypoints) are rendered on each frame and composited together.

```mermaid
graph TB
    subgraph "CARLA World Data"
        CW["carla.World"]
        CM["carla.Map"] 
        CA["carla.Actors"]
        CT["carla.Transform"]
    end
    
    subgraph "Static Rendering"
        MI["MapImage"]
        DRAW_ROAD["draw_road_map()"]
        WTP["world_to_pixel()"]
        BIG_SURF["big_map_surface"]
    end
    
    subgraph "Dynamic Rendering" 
        BR["BirdeyeRender"]
        SPLIT["_split_actors()"]
        RENDER_ACTORS["render_actors()"]
        RENDER_WAYPOINTS["render_waypoints()"]
    end
    
    subgraph "Surface Management"
        ACTORS_SURF["actors_surface"]
        WAYPOINTS_SURF["waypoints_surface"] 
        RESULT_SURF["result_surface"]
        HERO_SURF["hero_surface"]
    end
    
    subgraph "Output"
        PYGAME_DISPLAY["pygame.display"]
        CLIPPING["clip_surfaces()"]
        ROTATION["rotozoom()"]
    end

    CW --> MI
    CM --> MI
    CW --> BR
    CA --> BR
    CT --> BR
    
    MI --> DRAW_ROAD
    DRAW_ROAD --> WTP
    WTP --> BIG_SURF
    
    BR --> SPLIT
    SPLIT --> RENDER_ACTORS
    BR --> RENDER_WAYPOINTS
    
    RENDER_ACTORS --> ACTORS_SURF
    RENDER_WAYPOINTS --> WAYPOINTS_SURF
    BIG_SURF --> RESULT_SURF
    ACTORS_SURF --> RESULT_SURF
    WAYPOINTS_SURF --> RESULT_SURF
    
    RESULT_SURF --> CLIPPING
    CLIPPING --> HERO_SURF
    HERO_SURF --> ROTATION
    ROTATION --> PYGAME_DISPLAY
```

**Sources**: [gym_carla/envs/render.py:84-607]()

## MapImage - Static Map Rendering

The `MapImage` class handles pre-rendering of static map elements including roads, lanes, lane markings, and traffic signs. This class creates a large surface that contains the entire map and is initialized once per town.

### Key Components

| Component | Function | Description |
|-----------|----------|-------------|
| `__init__()` | Map initialization | Creates map bounds and initializes pygame surface |
| `draw_road_map()` | Road rendering | Renders all static map elements |
| `world_to_pixel()` | Coordinate transform | Converts CARLA world coordinates to pixel coordinates |
| `big_map_surface` | Surface storage | Pygame surface containing the rendered map |

The class automatically calculates map boundaries by analyzing waypoints and applies a margin for complete coverage:

```python
max_x = max(waypoints, key=lambda x: x.transform.location.x).transform.location.x + margin
```

### Rendering Pipeline

The static rendering process follows these steps:

1. **Topology Analysis**: Extract road topology from `carla_map.get_topology()` [gym_carla/envs/render.py:348]()
2. **Lane Rendering**: Draw driving lanes, shoulders, parking, and sidewalks [gym_carla/envs/render.py:269-349]()  
3. **Lane Markings**: Render solid, broken, and complex lane markings [gym_carla/envs/render.py:146-241]()
4. **Traffic Signs**: Add stop signs and yield signs with proper orientation [gym_carla/envs/render.py:243-372]()

**Sources**: [gym_carla/envs/render.py:84-381]()

## BirdeyeRender - Dynamic Scene Rendering

The `BirdeyeRender` class orchestrates real-time rendering of dynamic scene elements and manages the overall rendering pipeline. It maintains multiple pygame surfaces for different scene layers and supports both global and ego-centric viewing modes.

### Core Functionality

```mermaid
flowchart TD
    subgraph "Initialization"
        BR_INIT["BirdeyeRender.__init__()"]
        SET_HERO["set_hero()"]
        WORLD_TICK["world.on_tick()"]
    end
    
    subgraph "Per-Frame Processing"
        TICK["tick()"]
        GET_ACTORS["world.get_actors()"]
        SPLIT_ACTORS["_split_actors()"]
        ACTOR_TRANSFORMS["actors_with_transforms"]
    end
    
    subgraph "Rendering Layers"
        RENDER_ACTORS_FUNC["render_actors()"]
        RENDER_WAYPOINTS_FUNC["render_waypoints()"] 
        RENDER_HIST["_render_hist_actors()"]
    end
    
    subgraph "Surface Composition"
        CLIP_SURFACES["clip_surfaces()"]
        BLIT_SURFACES["Util.blits()"]
        ROTOZOOM["pygame.transform.rotozoom()"]
    end
    
    BR_INIT --> SET_HERO
    SET_HERO --> WORLD_TICK
    WORLD_TICK --> TICK
    
    TICK --> GET_ACTORS
    GET_ACTORS --> SPLIT_ACTORS
    SPLIT_ACTORS --> ACTOR_TRANSFORMS
    
    ACTOR_TRANSFORMS --> RENDER_ACTORS_FUNC
    ACTOR_TRANSFORMS --> RENDER_HIST
    RENDER_ACTORS_FUNC --> RENDER_HIST
    
    RENDER_HIST --> CLIP_SURFACES
    RENDER_WAYPOINTS_FUNC --> CLIP_SURFACES
    CLIP_SURFACES --> BLIT_SURFACES
    BLIT_SURFACES --> ROTOZOOM
```

**Sources**: [gym_carla/envs/render.py:383-607]()

### Actor Rendering System

The system maintains separate polygon histories for vehicles and walkers, rendering them with temporal fade effects:

| Actor Type | Color System | History Length |
|------------|--------------|----------------|
| Hero Vehicle | Red with fade | 10 frames |
| Other Vehicles | Green with fade | 10 frames |  
| Pedestrians | Yellow with fade | 10 frames |

The `_render_hist_actors()` method applies transparency based on frame age: [gym_carla/envs/render.py:473-496]()

```python
color_value = max(0.8 - 0.8/lp*(i+1), 0)
```

**Sources**: [gym_carla/envs/render.py:451-496]()

## Coordinate Transformation System

The rendering system uses a consistent coordinate transformation pipeline to convert between CARLA's world coordinates and pygame pixel coordinates.

### Core Transform Functions

| Function | Purpose | Usage |
|----------|---------|-------|
| `world_to_pixel()` | 3D world → 2D pixel | Actor positioning, waypoint display |
| `world_to_pixel_width()` | World distance → pixel width | Line thickness, font sizing |
| `lateral_shift()` | Lane-relative positioning | Lane marking placement |

The transformation accounts for world offset and scaling: [gym_carla/envs/render.py:374-380]()

```python
x = self.scale * self._pixels_per_meter * (location.x - self._world_offset[0])
y = self.scale * self._pixels_per_meter * (location.y - self._world_offset[1])
```

**Sources**: [gym_carla/envs/render.py:374-380](), [gym_carla/envs/render.py:265-267]()

## Rendering Pipeline and Surface Management

The rendering system uses a multi-surface approach for efficient compositing and supports selective rendering based on requirements.

```mermaid
graph LR
    subgraph "Surface Layers"
        MAP_SURF["map_image.surface<br/>(Static Map)"]
        ACTORS_SURF["actors_surface<br/>(Dynamic Actors)"]
        WAYPOINTS_SURF["waypoints_surface<br/>(Planned Route)"]
    end
    
    subgraph "Composition"
        RESULT_SURF["result_surface<br/>(Composite)"]
        HERO_SURF["hero_surface<br/>(Ego View)"]
    end
    
    subgraph "View Modes"
        GLOBAL_VIEW["Global View<br/>(Fixed Camera)"]
        EGO_VIEW["Ego-Centric View<br/>(Following Hero)"]
    end
    
    subgraph "Output Processing"
        CLIPPING_RECT["clipping_rect<br/>(View Bounds)"]
        ROTATION_ANGLE["rotation_angle<br/>(Hero Yaw + 90°)"]
        PYGAME_DISPLAY["pygame.display<br/>(Final Output)"]
    end
    
    MAP_SURF --> RESULT_SURF
    ACTORS_SURF --> RESULT_SURF
    WAYPOINTS_SURF --> RESULT_SURF
    
    RESULT_SURF --> GLOBAL_VIEW
    RESULT_SURF --> HERO_SURF
    HERO_SURF --> EGO_VIEW
    
    GLOBAL_VIEW --> CLIPPING_RECT
    EGO_VIEW --> ROTATION_ANGLE
    CLIPPING_RECT --> PYGAME_DISPLAY
    ROTATION_ANGLE --> PYGAME_DISPLAY
```

### Selective Rendering

The `render()` method supports selective rendering through the `render_types` parameter: [gym_carla/envs/render.py:543-554]()

| Render Type | Surface Included | Use Case |
|-------------|------------------|----------|
| `'roadmap'` | Static map only | Map visualization |
| `'actors'` | Vehicle/pedestrian polygons | Actor tracking |
| `'waypoints'` | Planned route | Path visualization |
| `None` | All surfaces | Complete scene |

**Sources**: [gym_carla/envs/render.py:519-607]()

## Configuration and Integration

The rendering system is configured through the `params` dictionary passed to `BirdeyeRender.__init__()`. Key parameters include:

| Parameter | Type | Purpose | Default Usage |
|-----------|------|---------|---------------|
| `pixels_per_meter` | float | Rendering resolution | Map scaling |
| `screen_size` | tuple | Display dimensions | Surface sizing |
| `pixels_ahead_vehicle` | int | Ego view offset | Camera positioning |

The system integrates with CarlaEnv through actor polygon updates and waypoint information managed by the environment's state tracking.

**Sources**: [gym_carla/envs/render.py:384-430]()

---

# Page: Route Planning

# Route Planning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_carla/envs/route_planner.py](gym_carla/envs/route_planner.py)

</details>



This document covers the `RoutePlanner` class and associated functionality that provides autonomous navigation capabilities for the gym-carla environment. The route planner generates waypoint trajectories and detects hazards to guide vehicle navigation through CARLA simulation environments.

For information about how the route planner integrates with the main environment, see [CarlaEnv Core Environment](#2). For details about the rendering system that visualizes waypoints, see [Rendering System](#3).

## Architecture Overview

The route planning system is implemented in the `RoutePlanner` class, which manages waypoint generation, trajectory buffering, and hazard detection. The system operates in coordination with CARLA's map and world APIs to provide navigation guidance.

```mermaid
graph TB
    subgraph "CARLA World"
        CW["carla.World"]
        CM["carla.Map"] 
        CV["carla.Vehicle (ego)"]
        CA["carla.Actors (vehicles, lights)"]
    end
    
    subgraph "RoutePlanner System"
        RP["RoutePlanner"]
        WQ["_waypoints_queue<br/>(deque maxlen=600)"]
        WB["_waypoint_buffer<br/>(deque maxlen=buffer_size)"]
        RO["RoadOption enum"]
    end
    
    subgraph "Core Methods"
        RS["run_step()"]
        GW["_get_waypoints()"]
        GH["_get_hazard()"]
        CNW["_compute_next_waypoints()"]
    end
    
    subgraph "Output"
        WP["waypoints<br/>[[x,y,yaw],...]"]
        RL["red_light<br/>(boolean)"]
        VF["vehicle_front<br/>(boolean)"]
    end
    
    CV --> RP
    CW --> RP
    CM --> RP
    
    RP --> WQ
    RP --> WB
    RP --> RO
    
    RP --> RS
    RS --> GW
    RS --> GH
    
    GW --> CNW
    GW --> WP
    GH --> RL
    GH --> VF
    
    CA --> GH
    CM --> GW
```

**RoutePlanner System Architecture**

The `RoutePlanner` maintains two key data structures: a large waypoint queue for trajectory planning and a smaller buffer for immediate navigation. The system continuously generates waypoints ahead of the vehicle while detecting potential hazards.

Sources: [gym_carla/envs/route_planner.py:30-52]()

## Waypoint Generation Process

The waypoint generation system uses CARLA's map topology to create navigation trajectories. The process involves sampling waypoints at regular intervals and determining appropriate road options for navigation decisions.

```mermaid
flowchart TD
    START["Vehicle Location"] --> CW["_current_waypoint<br/>map.get_waypoint()"]
    CW --> INIT["Initialize _waypoints_queue<br/>with first waypoint"]
    
    INIT --> CNW["_compute_next_waypoints(k=200)"]
    CNW --> LW["last_waypoint = queue[-1][0]"]
    LW --> NW["next_waypoints = last_waypoint.next(sampling_radius)"]
    
    NW --> CHECK{"len(next_waypoints) == 1?"}
    CHECK -->|Yes| LF["road_option = LANEFOLLOW"]
    CHECK -->|No| RO["retrieve_options()<br/>determine connection types"]
    
    RO --> SELECT["Select road_option<br/>(currently uses index 1)"]
    SELECT --> APPEND["Append (waypoint, road_option)<br/>to _waypoints_queue"]
    
    LF --> APPEND
    APPEND --> MORE{"More waypoints needed?"}
    MORE -->|Yes| CNW
    MORE -->|No| BUFFER["Transfer to _waypoint_buffer"]
    
    BUFFER --> PURGE["Purge obsolete waypoints<br/>within _min_distance"]
    PURGE --> OUTPUT["Return waypoints list<br/>[[x,y,yaw],...]"]
```

**Waypoint Generation Flow**

The system maintains a sampling radius of 5 meters and minimum distance threshold of 4 meters for waypoint management. When multiple navigation options are available, the system uses topological analysis to determine the appropriate road option.

Sources: [gym_carla/envs/route_planner.py:53-84](), [gym_carla/envs/route_planner.py:91-134]()

## Road Option Classification

The `RoadOption` enum defines the topological relationships between waypoints, enabling the route planner to make navigation decisions at intersections and lane changes.

| Road Option | Value | Description |
|-------------|-------|-------------|
| `VOID` | -1 | Invalid or undefined connection |
| `LEFT` | 1 | Left turn maneuver |
| `RIGHT` | 2 | Right turn maneuver |
| `STRAIGHT` | 3 | Straight through intersection |
| `LANEFOLLOW` | 4 | Continue in current lane |

The `compute_connection()` function determines road options by analyzing the yaw angle difference between current and next waypoints:

```mermaid
graph LR
    INPUT["current_waypoint, next_waypoint"] --> CALC["Calculate yaw angle difference<br/>diff_angle = (n - c) % 180.0"]
    CALC --> CHECK1{"diff_angle < 1.0?"}
    CHECK1 -->|Yes| STRAIGHT["RoadOption.STRAIGHT"]
    CHECK1 -->|No| CHECK2{"diff_angle > 90.0?"}
    CHECK2 -->|Yes| LEFT["RoadOption.LEFT"]
    CHECK2 -->|No| RIGHT["RoadOption.RIGHT"]
```

**Road Option Decision Logic**

Sources: [gym_carla/envs/route_planner.py:20-28](), [gym_carla/envs/route_planner.py:258-282]()

## Hazard Detection System

The hazard detection system identifies obstacles and traffic conditions that may affect navigation. The `_get_hazard()` method returns boolean flags for vehicle obstacles and traffic light states.

```mermaid
graph TB
    subgraph "Actor Lists"
        AL["actor_list = world.get_actors()"]
        VL["vehicle_list = actors.filter('*vehicle*')"]
        LL["lights_list = actors.filter('*traffic_light*')"]
    end
    
    subgraph "Vehicle Hazard Detection"
        VH["_is_vehicle_hazard(vehicle_list)"]
        EGO["ego_vehicle_location"]
        EW["ego_vehicle_waypoint"]
        
        VH --> LOOP["For each target_vehicle"]
        LOOP --> SKIP{"target_vehicle.id == ego.id?"}
        SKIP -->|Yes| NEXT["Continue to next vehicle"]
        SKIP -->|No| LANE["Check same road_id and lane_id"]
        
        LANE --> DIST["is_within_distance_ahead()<br/>proximity_threshold=15.0"]
        DIST -->|True| HAZARD["Return True"]
        DIST -->|False| NEXT
        NEXT --> LOOP
    end
    
    subgraph "Traffic Light Detection"
        TL["_is_light_red_us_style(lights_list)"]
        INT{"ego_waypoint.is_intersection?"}
        INT -->|Yes| PASS["Return False (keep going)"]
        INT -->|No| TARGET{"target_waypoint.is_intersection?"}
        
        TARGET -->|Yes| SEARCH["Find closest traffic light<br/>magnitude < 80.0, angle < 25.0"]
        SEARCH --> STATE{"light.state == Red?"}
        STATE -->|Yes| RED["Return True"]
        STATE -->|No| GREEN["Return False"]
        TARGET -->|No| GREEN
    end
    
    AL --> VL
    AL --> LL
    VL --> VH
    LL --> TL
```

**Hazard Detection Architecture**

The vehicle hazard detection uses geometric analysis to determine if vehicles in the same lane are within the proximity threshold ahead of the ego vehicle. Traffic light detection implements US-style logic, considering intersection states and light proximity.

Sources: [gym_carla/envs/route_planner.py:136-149](), [gym_carla/envs/route_planner.py:151-189](), [gym_carla/envs/route_planner.py:191-234]()

## Integration with CarlaEnv

The `RoutePlanner` is instantiated within the `CarlaEnv` during initialization and provides navigation data through its `run_step()` method. The main interface returns three key outputs:

```mermaid
sequenceDiagram
    participant CE as "CarlaEnv"
    participant RP as "RoutePlanner"
    participant CW as "CARLA World"
    
    CE->>RP: __init__(vehicle, buffer_size)
    RP->>CW: Get map and world references
    RP->>RP: Initialize waypoint queues
    
    loop "Each simulation step"
        CE->>RP: run_step()
        RP->>RP: _get_waypoints()
        RP->>RP: _get_hazard()
        RP-->>CE: waypoints, red_light, vehicle_front
        CE->>CE: Use in reward/observation calculation
    end
```

**RoutePlanner Integration Sequence**

The waypoints are used for:
- Computing lateral distance and heading error in the state vector
- Rendering waypoint trajectories in birdeye view visualizations  
- Determining navigation rewards and penalties

The hazard detection results influence:
- Reward calculations for safe driving behavior
- Episode termination conditions for collisions
- Traffic light compliance monitoring

Sources: [gym_carla/envs/route_planner.py:85-89]()

## Configuration Parameters

The `RoutePlanner` uses several key parameters that control its behavior:

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `_sampling_radius` | 5.0 | Distance between waypoints (meters) |
| `_min_distance` | 4.0 | Minimum distance to purge waypoints (meters) |
| `_buffer_size` | Varies | Size of immediate waypoint buffer |
| `_proximity_threshold` | 15.0 | Vehicle hazard detection distance (meters) |
| `_waypoints_queue.maxlen` | 600 | Maximum trajectory queue size |

The system automatically refills the waypoint queue when it drops below 50% capacity, ensuring continuous trajectory availability. The buffer size is typically set to a small value (e.g., 5-10) to provide immediate navigation waypoints while the larger queue maintains the extended trajectory.

Sources: [gym_carla/envs/route_planner.py:36-49](), [gym_carla/envs/route_planner.py:101-102]()

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_carla/envs/misc.py](gym_carla/envs/misc.py)

</details>



This document covers the utility functions provided in the `misc.py` module that support coordinate transformations, vehicle state extraction, spatial analysis, and visualization operations throughout the gym-carla environment. These functions serve as the foundational building blocks for observation generation, rendering, and geometric computations.

For information about the main environment wrapper that uses these utilities, see [CarlaEnv Core Environment](#2). For details about the rendering system that relies on these coordinate transformations, see [Rendering System](#3).

## Purpose and Scope

The utility functions in [gym_carla/envs/misc.py]() provide low-level operations that bridge between CARLA's coordinate system and the environment's observation space. These functions handle:

- Vehicle state extraction and transformation
- Coordinate system conversions (global → ego-centric → pixel)
- Geometric analysis and spatial relationships
- Display format conversions for visualization

## Function Categories

### Vehicle State Extraction

The environment relies on several functions to extract vehicle state information from CARLA objects:

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `get_speed()` | Calculate vehicle speed in km/h | `float` |
| `get_pos()` | Extract vehicle position | `tuple(x, y)` |
| `get_info()` | Get complete vehicle info | `tuple(x, y, yaw, length, width)` |

The `get_info()` function [gym_carla/envs/misc.py:42-56]() is particularly important as it provides the complete geometric representation of vehicles used throughout the observation pipeline.

### Coordinate System Transformations

#### Coordinate Transformation Pipeline

```mermaid
flowchart TD
    GlobalCoord["Global CARLA Coordinates<br/>(x, y, yaw)"]
    EgoCoord["Ego-Centric Coordinates<br/>(local_x, local_y, local_yaw)"]
    PixelCoord["Pixel Coordinates<br/>(pixel_x, pixel_y, pixel_yaw)"]
    
    VehicleInfo["Vehicle Info<br/>(x, y, yaw, l, w)"]
    LocalInfo["Local Vehicle Info<br/>(local_x, local_y, local_yaw, l, w)"]
    PixelInfo["Pixel Vehicle Info<br/>(pixel_x, pixel_y, pixel_yaw, l_px, w_px)"]
    
    GlobalCoord -->|"get_local_pose()"| EgoCoord
    EgoCoord -->|"get_pixel_info()"| PixelCoord
    
    VehicleInfo -->|"get_local_pose()"| LocalInfo
    LocalInfo -->|"get_pixel_info()"| PixelInfo
    
    PixelInfo -->|"get_poly_from_info()"| VehiclePolygon["Vehicle Polygon<br/>(4x2 corner points)"]
    VehiclePolygon -->|"get_pixels_inside_vehicle()"| PixelMask["Pixel Mask<br/>(occupied pixels)"]
```

Sources: [gym_carla/envs/misc.py:59-94]()

#### Coordinate System Details

The transformation pipeline follows this sequence:

1. **Global to Ego-Centric**: The `get_local_pose()` function [gym_carla/envs/misc.py:59-73]() transforms global coordinates to ego-centric coordinates using rotation matrices.

2. **Ego-Centric to Pixel**: The `get_pixel_info()` function [gym_carla/envs/misc.py:76-94]() converts local coordinates to pixel coordinates for birdeye view rendering.

The coordinate systems used are:
- **Global**: CARLA world coordinates (right-handed, Z-up)
- **Ego-Centric**: Left-handed coordinate system centered on ego vehicle
- **Pixel**: Left-handed coordinate system with origin at bottom-left of image

### Geometric Analysis Functions

#### Spatial Relationship Analysis

```mermaid
graph TB
    VehicleTransform["Vehicle Transform<br/>(CARLA)"]
    WaypointList["Waypoint List<br/>[[x, y, yaw], ...]"]
    TargetLocation["Target Location<br/>(CARLA)"]
    
    VehicleTransform -->|"get_info()"| VehicleInfo["Vehicle Info<br/>(x, y, yaw, l, w)"]
    VehicleInfo -->|"get_poly_from_info()"| VehiclePoly["Vehicle Polygon<br/>(4x2 corners)"]
    
    WaypointList -->|"get_lane_dis()"| LaneDistance["Lane Distance<br/>(signed distance)"]
    WaypointList -->|"get_preview_lane_dis()"| PreviewDistance["Preview Distance<br/>(to specific waypoint)"]
    
    TargetLocation -->|"is_within_distance_ahead()"| WithinDistance["Boolean<br/>(ahead check)"]
    TargetLocation -->|"compute_magnitude_angle()"| MagAngle["Magnitude & Angle<br/>(distance, angle)"]
    
    VehiclePoly -->|"get_pixels_inside_vehicle()"| PixelMask["Pixel Mask<br/>(interior pixels)"]
```

Sources: [gym_carla/envs/misc.py:97-212]()

Key geometric functions include:

- **Lane Distance Calculation**: `get_lane_dis()` [gym_carla/envs/misc.py:125-145]() computes the signed lateral distance from vehicle to lane waypoints
- **Polygon Generation**: `get_poly_from_info()` [gym_carla/envs/misc.py:97-107]() creates vehicle bounding polygons for collision detection
- **Spatial Queries**: `is_within_distance_ahead()` [gym_carla/envs/misc.py:166-185]() checks if objects are within sensor range

### Display and Visualization Functions

The visualization pipeline handles format conversions between pygame displays and RGB matrices:

#### Display Format Conversion

```mermaid
flowchart LR
    PygameDisplay["Pygame Display<br/>(surface)"]
    RGBMatrix["RGB Matrix<br/>(uint8 array)"]
    PygameSurface["Pygame Surface<br/>(converted)"]
    
    PygameDisplay -->|"display_to_rgb()"| RGBMatrix
    RGBMatrix -->|"rgb_to_display_surface()"| PygameSurface
    
    RGBMatrix -->|"skimage.transform.resize()"| ResizedRGB["Resized RGB<br/>(obs_size x obs_size)"]
    PygameSurface -->|"pygame.surfarray.blit_array()"| DisplaySurface["Display Surface<br/>(display_size x display_size)"]
```

Sources: [gym_carla/envs/misc.py:226-251]()

These functions handle the image transformations required for:
- Converting pygame displays to observation space format
- Resizing images to match environment specifications
- Handling coordinate system flips and rotations

## Integration with Environment Components

### Usage in CarlaEnv

The utility functions are extensively used throughout the CarlaEnv system:

```mermaid
graph TB
    CarlaEnv["CarlaEnv<br/>(main environment)"]
    BirdeyeRender["BirdeyeRender<br/>(visualization)"]
    RoutePlanner["RoutePlanner<br/>(navigation)"]
    
    CarlaEnv -->|"get_info(), get_speed()"| VehicleState["Vehicle State<br/>Extraction"]
    CarlaEnv -->|"get_local_pose()"| CoordinateTransform["Coordinate<br/>Transformation"]
    
    BirdeyeRender -->|"get_pixel_info()"| PixelMapping["Pixel<br/>Mapping"]
    BirdeyeRender -->|"get_poly_from_info()"| VehiclePolygons["Vehicle<br/>Polygons"]
    BirdeyeRender -->|"display_to_rgb()"| ImageConversion["Image<br/>Conversion"]
    
    RoutePlanner -->|"get_lane_dis()"| LaneTracking["Lane<br/>Tracking"]
    RoutePlanner -->|"is_within_distance_ahead()"| ProximityCheck["Proximity<br/>Checking"]
    
    VehicleState --> ObservationSpace["Observation Space<br/>(state vector)"]
    CoordinateTransform --> ObservationSpace
    PixelMapping --> ObservationSpace
    VehiclePolygons --> ObservationSpace
    ImageConversion --> ObservationSpace
```

Sources: [gym_carla/envs/misc.py:1-252]()

### Performance Considerations

The utility functions are designed for efficiency since they are called frequently during environment stepping:

- Vector operations use NumPy for performance
- Coordinate transformations use pre-computed rotation matrices
- Polygon operations leverage matplotlib.path for efficient point-in-polygon tests
- Image transformations use scikit-image for optimized resizing

## Common Usage Patterns

### Vehicle State Processing

```python
# Extract complete vehicle information
vehicle_info = get_info(vehicle)  # Returns (x, y, yaw, l, w)
vehicle_speed = get_speed(vehicle)  # Returns speed in km/h

# Transform to ego-centric coordinates
ego_info = get_info(ego_vehicle)
local_info = get_local_pose(vehicle_info[:3], ego_info[:3])
```

### Coordinate Transformation Chain

```python
# Full transformation pipeline
global_pose = (x, y, yaw)
ego_pose = (ego_x, ego_y, ego_yaw)

# Global to local
local_pose = get_local_pose(global_pose, ego_pose)

# Local to pixel (for birdeye view)
local_info = (*local_pose, length, width)
pixel_info = get_pixel_info(local_info, d_behind, obs_range, image_size)

# Generate polygon for rendering
polygon = get_poly_from_info(pixel_info)
```

Sources: [gym_carla/envs/misc.py:59-107]()

---

# Page: Configuration and Parameters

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

# Page: Examples and Demonstrations

# Examples and Demonstrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [figures/DRL.gif](figures/DRL.gif)
- [figures/obs.png](figures/obs.png)
- [figures/perception.gif](figures/perception.gif)
- [figures/roundabout.gif](figures/roundabout.gif)
- [figures/town.gif](figures/town.gif)

</details>



This page provides visual examples and demonstrations of the gym-carla environment in action, showcasing key functionality including multi-modal perception, route planning, and autonomous driving scenarios. The examples illustrate how the `CarlaEnv` wrapper integrates with CARLA simulation to provide rich observation data for reinforcement learning applications.

For configuration details and parameter customization, see [Configuration and Parameters](#4). For detailed explanation of observation types, see [Observation Space](#2.1).

## Environment Setup and Basic Operation

The gym-carla environment demonstrates standard OpenAI Gym interface compatibility while providing CARLA-specific autonomous driving functionality. The basic operation follows the standard reinforcement learning loop with environment reset, step execution, and observation collection.

```mermaid
graph TB
    subgraph "Basic Operation Flow"
        A["`gym.make('carla-v0')`"] --> B["`env.reset()`"]
        B --> C["`CarlaEnv._reset()`"]
        C --> D["`world.tick()`"]
        D --> E["`get_observation()`"]
        E --> F["Multi-modal Observation Dict"]
        F --> G["`env.step(action)`"]
        G --> H["`apply_control()`"]
        H --> D
    end
    
    subgraph "Core Components"
        I["RoutePlanner"] --> E
        J["BirdeyeRender"] --> E
        K["MapImage"] --> J
        L["Misc utilities"] --> E
    end
```

The environment initialization creates connections to the CARLA server and spawns the ego vehicle along with background traffic and pedestrians according to the configured parameters.

**Sources:** [gym_carla/envs/carla_env.py:1-50](), [test.py:1-30]()

## Town Navigation Demonstration

The system supports multiple CARLA towns with different road layouts and complexity levels. The town demonstration shows the ego vehicle navigating through urban environments with proper lane following and traffic interaction.

```mermaid
graph LR
    subgraph "Town Scenario Components"
        A["CARLA World"] --> B["`CarlaEnv.get_observation()`"]
        B --> C["`BirdeyeRender.render()`"]
        B --> D["`RoutePlanner.run_step()`"]
        C --> E["Birdeye View Image"]
        D --> F["Waypoint Navigation"]
        
        G["`params['town']`"] --> A
        H["`params['number_of_vehicles']`"] --> A
        I["`params['number_of_walkers']`"] --> A
    end
```

The town navigation demonstrates:
- Dynamic traffic scenarios with multiple vehicles
- Pedestrian interactions
- Lane keeping and route following
- Real-time birdeye view rendering

**Sources:** [figures/town.gif](), [gym_carla/envs/carla_env.py:150-200](), [gym_carla/envs/route_planner.py:1-50]()

## Roundabout Scenario Example

The roundabout scenario represents a complex driving situation requiring sophisticated decision-making and vehicle coordination. This demonstration showcases the environment's ability to handle multi-agent interactions in challenging traffic scenarios.

```mermaid
graph TB
    subgraph "Roundabout Navigation"
        A["Ego Vehicle Entry"] --> B["`RoutePlanner.get_waypoint()`"]
        B --> C["Yield to Traffic"]
        C --> D["Enter Roundabout"]
        D --> E["Navigate to Exit"]
        E --> F["Exit Roundabout"]
        
        G["`collision_sensor`"] --> H["Collision Detection"]
        I["`lane_invasion_sensor`"] --> J["Lane Violation Check"]
        K["Background Vehicles"] --> C
    end
    
    subgraph "Observation Generation"
        L["`get_camera_img()`"] --> M["RGB Camera View"]
        N["`get_lidar_img()`"] --> O["LiDAR Point Cloud"]
        P["`BirdeyeRender.render()`"] --> Q["Semantic Birdeye View"]
        R["`get_state_info()`"] --> S["State Vector"]
    end
```

Key features demonstrated:
- Complex multi-vehicle coordination
- Sensor fusion from camera, LiDAR, and semantic views
- Real-time decision making under uncertainty
- Collision avoidance and traffic rule compliance

**Sources:** [figures/roundabout.gif](), [gym_carla/envs/carla_env.py:250-300](), [gym_carla/envs/misc.py:1-100]()

## Multi-Modal Observation Examples

The environment provides rich multi-modal observations combining visual, spatial, and state information. Each observation type captures different aspects of the driving environment.

| Observation Type | Source Function | Description |
|------------------|----------------|-------------|
| Camera Image | `get_camera_img()` | RGB front-facing camera view |
| LiDAR Birdeye | `get_lidar_img()` | Top-down LiDAR point cloud visualization |
| Birdeye Render | `BirdeyeRender.render()` | Semantic segmentation with route overlay |
| State Vector | `get_state_info()` | Vehicle dynamics and navigation metrics |
| PIXOR (optional) | Various PIXOR functions | Object detection and tracking data |

```mermaid
graph TB
    subgraph "Observation Pipeline"
        A["CARLA Sensors"] --> B["`CarlaEnv.get_observation()`"]
        B --> C["`get_camera_img()`"]
        B --> D["`get_lidar_img()`"]
        B --> E["`BirdeyeRender.render()`"]
        B --> F["`get_state_info()`"]
        
        C --> G["RGB Image Array"]
        D --> H["LiDAR Intensity Map"]
        E --> I["Semantic Birdeye View"]
        F --> J["State Feature Vector"]
        
        K["`params['pixor']`"] --> L["`get_pixor_observation()`"]
        L --> M["Object Detection Data"]
    end
    
    subgraph "State Information"
        N["Lateral Distance"] --> J
        O["Heading Error"] --> J
        P["Vehicle Speed"] --> J
        Q["Distance to Vehicle"] --> J
    end
```

The state vector includes normalized metrics for:
- **Lateral Distance**: Deviation from lane center
- **Heading Error**: Angular difference from desired direction  
- **Speed**: Current velocity magnitude
- **Vehicle Front**: Distance to leading vehicle

**Sources:** [gym_carla/envs/carla_env.py:400-500](), [gym_carla/envs/misc.py:150-250]()

## Rendering System Visualization

The `BirdeyeRender` system provides real-time top-down visualization combining static map elements with dynamic scene information. This rendering system supports both human observation and algorithmic processing.

```mermaid
graph LR
    subgraph "Rendering Components"
        A["`MapImage.generate()`"] --> B["Static Map Layer"]
        C["`BirdeyeRender.render()`"] --> D["Dynamic Scene Layer"]
        
        E["CARLA Map"] --> A
        F["Vehicle Positions"] --> C
        G["Waypoint Route"] --> C
        H["Pedestrians"] --> C
        
        B --> I["`pygame.Surface`"]
        D --> I
        I --> J["Composite Birdeye View"]
    end
    
    subgraph "Coordinate Systems"
        K["`world_to_pixel()`"] --> L["Pixel Coordinates"]
        M["CARLA World Coords"] --> K
        N["Camera Transform"] --> O["Ego-Centric View"]
    end
```

The rendering pipeline:
1. **Static Layer**: Pre-rendered road network from `MapImage`
2. **Dynamic Layer**: Real-time vehicle and pedestrian positions
3. **Route Overlay**: Planned waypoint sequence visualization
4. **Coordinate Transformation**: World coordinates to pixel space mapping

**Sources:** [gym_carla/envs/render.py:1-100](), [gym_carla/envs/render.py:200-300](), [gym_carla/envs/misc.py:200-250]()

## Deep Reinforcement Learning Training Example

The environment integrates seamlessly with deep reinforcement learning frameworks, supporting both discrete and continuous action spaces for autonomous driving policy training.

```mermaid
graph TB
    subgraph "DRL Training Loop"
        A["RL Agent"] --> B["`env.step(action)`"]
        B --> C["`CarlaEnv._step()`"]
        C --> D["`apply_control()`"]
        D --> E["CARLA Vehicle Control"]
        E --> F["`world.tick()`"]
        F --> G["`get_observation()`"]
        G --> H["Multi-Modal Obs"]
        H --> I["`compute_reward()`"]
        I --> J["Reward Signal"]
        J --> A
    end
    
    subgraph "Action Processing"
        K["Discrete Actions"] --> L["`DISCRETE_ACTIONS`"]
        L --> M["Throttle/Brake/Steer"]
        N["Continuous Actions"] --> O["Direct Control Values"]
        O --> M
        M --> D
    end
    
    subgraph "Reward Components"
        P["Speed Reward"] --> I
        Q["Distance Traveled"] --> I
        R["Collision Penalty"] --> I
        S["Lane Departure Penalty"] --> I
    end
```

Training features:
- **Action Spaces**: Support for both discrete and continuous control
- **Multi-Modal Input**: Camera, LiDAR, and state vector observations
- **Reward Shaping**: Configurable reward components for different behaviors
- **Episode Management**: Automatic reset on collision or completion

**Sources:** [figures/DRL.gif](), [gym_carla/envs/carla_env.py:300-400](), [test.py:50-100]()

## Example Output Data Structure

The environment returns observations in a structured dictionary format compatible with modern RL frameworks:

```python
observation = {
    'camera': np.array,      # RGB image (height, width, 3)
    'lidar': np.array,       # LiDAR birdeye view (height, width, 3) 
    'birdeye': np.array,     # Semantic birdeye view (height, width, 3)
    'state': np.array,       # State vector [lateral_dist, heading_error, speed, vehicle_front]
}

# Optional PIXOR observations when enabled
if params['pixor']:
    observation.update({
        'vh_clas': np.array,     # Vehicle classification
        'vh_regr': np.array,     # Vehicle regression  
        'roadmap': np.array,     # Road network map
        'pixor_state': np.array  # Ego vehicle state
    })
```

This standardized observation format enables seamless integration with popular RL libraries like Stable-Baselines3, Ray RLlib, and custom training frameworks.

**Sources:** [gym_carla/envs/carla_env.py:500-550](), [gym_carla/envs/carla_env.py:600-650]()

---

# Page: Package Structure and Dependencies

# Package Structure and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document covers the Python package structure, dependency management, and development environment setup for the gym-carla repository. It provides technical details on how the package is organized, what external dependencies are required, and how to set up a development environment.

For information about configuring environment parameters, see [Configuration and Parameters](#4). For installation and setup instructions, see [Installation and Setup](#1.1).

## Package Organization

The gym-carla package follows a standard Python package structure with the main environment wrapper and supporting components organized as modules.

### Directory Structure

```mermaid
graph TD
    ROOT["gym-carla/"]
    ROOT --> SETUP["setup.py"]
    ROOT --> REQ["requirements.txt"]
    ROOT --> GIT[".gitignore"]
    ROOT --> TEST["test.py"]
    ROOT --> README["README.md"]
    
    ROOT --> GYM_PKG["gym_carla/"]
    GYM_PKG --> INIT["__init__.py"]
    GYM_PKG --> ENV_MOD["carla_env.py"]
    GYM_PKG --> ROUTE_MOD["route_planner.py"]
    GYM_PKG --> RENDER_MOD["birdeye_render.py"]
    GYM_PKG --> MAP_MOD["map_image.py"]
    GYM_PKG --> MISC_MOD["misc.py"]
    
    subgraph "Core Modules"
        ENV_MOD
        ROUTE_MOD  
        RENDER_MOD
        MAP_MOD
        MISC_MOD
    end
    
    subgraph "Package Configuration"
        SETUP
        REQ
        INIT
    end
```

**Package Structure Overview**
The main `gym_carla` package contains five core modules that implement the environment functionality, along with standard Python package configuration files.

Sources: [setup.py:1-7](), [requirements.txt:1-4](), [.gitignore:1-105]()

### Core Module Responsibilities

| Module | Primary Classes | Purpose |
|--------|----------------|---------|
| `carla_env.py` | `CarlaEnv` | Main OpenAI Gym environment wrapper |
| `route_planner.py` | `RoutePlanner` | Waypoint generation and path planning |
| `birdeye_render.py` | `BirdeyeRender` | Dynamic scene rendering and visualization |
| `map_image.py` | `MapImage` | Static map pre-rendering and caching |
| `misc.py` | Utility functions | Coordinate transformations and helpers |

## Dependency Management

### Python Package Dependencies

The package relies on several external Python libraries with specific version constraints to ensure compatibility.

```mermaid
graph LR
    GYM_CARLA["gym_carla"]
    
    subgraph "Core Dependencies"
        GYM["gym==0.12.5"]
        PYGAME["pygame==1.9.6"] 
        SKIMAGE["scikit-image==0.16.2"]
    end
    
    subgraph "External System"
        CARLA_EGG["carla-0.9.6-py3.5-linux-x86_64.egg"]
    end
    
    subgraph "Standard Library"
        MATH["math"]
        RANDOM["random"]
        NUMPY["numpy"]
        WEAKREF["weakref"]
        COLLECTIONS["collections"]
    end
    
    GYM_CARLA --> GYM
    GYM_CARLA --> PYGAME
    GYM_CARLA --> SKIMAGE
    GYM_CARLA --> CARLA_EGG
    GYM_CARLA --> MATH
    GYM_CARLA --> RANDOM
    GYM_CARLA --> NUMPY
    GYM_CARLA --> WEAKREF
    GYM_CARLA --> COLLECTIONS
```

**Dependency Categories**
- **Core Dependencies**: Required packages listed in `requirements.txt`
- **External System**: CARLA simulator package (not in PyPI)
- **Standard Library**: Built-in Python modules used throughout

Sources: [setup.py:5](), [requirements.txt:1-3]()

### Dependency Specifications

#### Declared Dependencies

The `setup.py` file declares minimal dependencies:

```python
install_requires=['gym', 'pygame']
```

However, the `requirements.txt` file provides more specific version constraints:

| Package | Version | Purpose |
|---------|---------|---------|
| `gym` | 0.12.5 | OpenAI Gym interface framework |
| `pygame` | 1.9.6 | Graphics rendering and display |
| `scikit-image` | 0.16.2 | Image processing for observations |

Sources: [setup.py:5](), [requirements.txt:1-3]()

#### External Dependencies

The package requires the CARLA simulator Python API, which must be manually installed:

- **CARLA Python API**: `carla-0.9.6-py3.5-linux-x86_64.egg`
- **CARLA Server**: Must be running on port 2000 (default)

### Version Compatibility Matrix

| Component | Required Version | Python Version | OS Support |
|-----------|------------------|----------------|------------|
| gym-carla | 0.0.1 | Python 3.5+ | Linux |
| CARLA | 0.9.6 | Python 3.5+ | Linux |
| OpenAI Gym | 0.12.5 | Python 3.5+ | Cross-platform |
| pygame | 1.9.6 | Python 3.5+ | Cross-platform |

Sources: [setup.py:3-4]()

## Installation and Development Setup

### Package Installation Methods

```mermaid
flowchart TD
    START["Development Setup"]
    
    subgraph "Method 1: pip install"
        PIP_CLONE["git clone repo"]
        PIP_INSTALL["pip install -e ."]
        PIP_CLONE --> PIP_INSTALL
    end
    
    subgraph "Method 2: Manual setup"  
        MAN_CLONE["git clone repo"]
        MAN_REQ["pip install -r requirements.txt"]
        MAN_CARLA["Install CARLA egg"]
        MAN_CLONE --> MAN_REQ
        MAN_REQ --> MAN_CARLA
    end
    
    subgraph "Verification"
        TEST_IMPORT["import gym_carla"]
        TEST_MAKE["gym.make('carla-v0')"]
        TEST_IMPORT --> TEST_MAKE
    end
    
    START --> PIP_CLONE
    START --> MAN_CLONE
    PIP_INSTALL --> TEST_IMPORT
    MAN_CARLA --> TEST_IMPORT
```

**Installation Process Flow**
Two main installation approaches are supported: using setuptools directly or manual dependency installation.

Sources: [setup.py:1-6](), [requirements.txt:1-4]()

### Package Registration

The `setup.py` configuration registers the gym environment:

```python
setup(name='gym_carla',
      version='0.0.1',
      install_requires=['gym', 'pygame'])
```

This enables the environment to be created using:
```python
import gym
import gym_carla
env = gym.make('carla-v0')
```

The registration mechanism connects the package name to the OpenAI Gym environment registry.

Sources: [setup.py:3-5]()

### Development Environment

#### Git Configuration

The repository includes a comprehensive `.gitignore` file that excludes:

- Python bytecode files (`__pycache__/`, `*.pyc`)
- Package build artifacts (`build/`, `dist/`, `*.egg-info/`)
- IDE configuration files (`.spyderproject`, `.ropeproject`)
- Virtual environments (`venv/`, `.env`)
- Documentation builds (`docs/_build/`)

Sources: [.gitignore:1-105]()

#### Environment Variables

No specific environment variables are required for basic operation. The package connects to CARLA server using default settings:

- **Host**: `localhost` (127.0.0.1)
- **Port**: `2000`
- **Timeout**: Connection timeout handled internally

### Build and Distribution

The minimal `setup.py` configuration supports:

- **Development installation**: `pip install -e .`
- **Package building**: `python setup.py sdist bdist_wheel`
- **Dependency resolution**: Automatic installation of `gym` and `pygame`

The package version is currently set to `0.0.1`, indicating early development status.

Sources: [setup.py:1-6]()