# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

EasyCarla-RL is a lightweight OpenAI Gym environment built on top of the CARLA simulator, specifically designed for reinforcement learning (RL) tasks in autonomous driving. The project provides a simplified interface that abstracts away much of the complexity of the CARLA simulator while exposing essential features needed for RL research and development.

This document provides a high-level overview of the EasyCarla-RL project, its architecture, and its key components. For detailed installation instructions, see [Installation and Requirements](#1.1), and for a quick guide to get started, see [Quick Start](#1.2).

Sources: [README.md:3-11]()

## System Architecture

The core architecture of EasyCarla-RL connects the CARLA simulator with reinforcement learning agents through the OpenAI Gym API. This design enables researchers and developers to use familiar RL frameworks and algorithms with CARLA.

```mermaid
flowchart TD
    subgraph "External Systems"
        CARLA["CARLA Simulator"]
        RL["RL Frameworks/Agents"]
    end
    
    subgraph "EasyCarla-RL"
        CarlaEnv["CarlaEnv Class"]
        GymReg["Gym Registration"]
    end
    
    CARLA <--> CarlaEnv
    CarlaEnv <--> GymReg
    GymReg <--> RL
    
    classDef main stroke-width:2px
    class CarlaEnv main
```

**Diagram: EasyCarla-RL System Architecture**

Sources: [README.md:9-11](), [README.md:15-21]()

## Key Components

### CarlaEnv Class

The `CarlaEnv` class is the central component of EasyCarla-RL, implementing the OpenAI Gym interface for interaction with the CARLA simulator. It handles:

1. Communication with CARLA server
2. Observation processing (LiDAR, vehicle state, waypoints)
3. Action execution
4. Reward and cost calculations
5. Termination conditions

```mermaid
classDiagram
    class CarlaEnv {
        +reset() Observation
        +step(action) Tuple[Observation, Reward, Done, Info]
        -_get_obs() Observation
        -_get_reward() float
        -_get_cost() float
        -_terminal() bool
    }
    
    class GymEnv {
        +reset()
        +step(action)
    }
    
    GymEnv <|-- CarlaEnv
```

**Diagram: CarlaEnv Class Structure**

Sources: [README.md:10-11](), [README.md:15-19]()

### Observation Components

EasyCarla-RL provides a rich observation space that includes:

| Component | Description |
|-----------|-------------|
| LiDAR scans | 3D point cloud data representing the environment |
| Ego vehicle state | Speed, acceleration, position, orientation |
| Nearby vehicles | Position, velocity, and other attributes of nearby vehicles |
| Waypoints | Future path points for navigation |

Sources: [README.md:9-11](), [README.md:17]()

## Repository Structure

The repository is organized into the following structure:

```mermaid
graph TD
    subgraph "EasyCarla-RL Repository"
        Root["Root Directory"]
        Easycarla["easycarla/"]
        Example["example/"]
        Demo["easycarla_demo.py"]
        
        subgraph "Environment Implementation"
            Envs["easycarla/envs/"]
            CarlaEnvFile["carla_env.py"]
            InitFile["__init__.py"]
        end
        
        subgraph "Example Implementations"
            Agents["agents/"]
            DQLParams["params_dql/"]
            Utils["utils/"]
            RunDQL["run_dql_in_carla.py"]
        end
    end
    
    Root --> Easycarla
    Root --> Example
    Root --> Demo
    
    Easycarla --> Envs
    Envs --> CarlaEnvFile
    Envs --> InitFile
    
    Example --> Agents
    Example --> DQLParams
    Example --> Utils
    Example --> RunDQL
    
    classDef main stroke-width:2px
    class CarlaEnvFile,Demo,RunDQL main
```

**Diagram: EasyCarla-RL Repository Structure**

Sources: [README.md:82-97]()

## Data Flow

The following diagram illustrates the data flow within the EasyCarla-RL environment:

```mermaid
sequenceDiagram
    participant Agent as "RL Agent"
    participant CarlaEnv as "CarlaEnv"
    participant CARLA as "CARLA Simulator"
    
    Agent->>CarlaEnv: reset()
    CarlaEnv->>CARLA: Reset world
    CARLA-->>CarlaEnv: World state
    CarlaEnv-->>Agent: Initial observation
    
    loop Environment steps
        Agent->>CarlaEnv: action
        CarlaEnv->>CARLA: Apply action
        CARLA-->>CarlaEnv: Updated world state
        CarlaEnv->>CarlaEnv: _get_obs()
        CarlaEnv->>CarlaEnv: _get_reward()
        CarlaEnv->>CarlaEnv: _get_cost()
        CarlaEnv->>CarlaEnv: _terminal()
        CarlaEnv-->>Agent: observation, reward, cost, done, info
    end
```

**Diagram: EasyCarla-RL Data Flow**

Sources: [README.md:9-11](), [README.md:17-19]()

## Key Features

EasyCarla-RL offers several key features that make it particularly suitable for reinforcement learning research in autonomous driving:

1. **Lightweight Integration**: Simplified interface to the CARLA simulator with minimal dependencies.

2. **Rich Observation Space**: Provides comprehensive environment information through LiDAR, vehicle state, nearby vehicles, and waypoints.

3. **Safety-Aware RL Support**: Built-in reward and cost signals for training safe autonomous driving policies.

4. **Configurable Settings**: Customizable environment parameters including traffic lights, number of vehicles, LiDAR range, and more.

5. **Visualization Support**: Tools for visualizing waypoints and vehicle surroundings to aid in debugging and understanding agent behavior.

6. **OpenAI Gym Compatibility**: Fully compatible with the OpenAI Gym API, allowing easy integration with popular RL libraries.

Sources: [README.md:13-21]()

## Example Implementations

The repository includes example implementations of advanced RL algorithms:

1. **Diffusion Q-Learning (DQL)**: A state-of-the-art RL approach using diffusion models for policy representation.

2. **Behavior Cloning (BC)**: An imitation learning approach that uses diffusion models to clone expert behavior.

These examples demonstrate how to use EasyCarla-RL for autonomous driving tasks and serve as a starting point for custom implementations.

Sources: [README.md:63-77]()

## License

EasyCarla-RL is licensed under the Apache License 2.0.

Sources: [README.md:99-101](), [LICENSE]()

---

# Page: Installation and Requirements

# Installation and Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page provides a comprehensive guide to installing EasyCarla-RL and details its system requirements. For information on how to use the installed environment, see [Quick Start](#1.2).

## System Requirements

Before installing EasyCarla-RL, ensure your system meets the following requirements:

### Hardware and Software Requirements

```mermaid
flowchart TD
    subgraph "Hardware"
        CPU["CPU: Multi-core processor"]
        GPU["GPU: NVIDIA GPU with CUDA support"]
        RAM["RAM: 8GB+ recommended"]
        DISK["Storage: 20GB+ free space"]
    end
    
    subgraph "Software"
        OS["Operating System: Windows/Linux"]
        PYTHON["Python: 3.7+"]
        CARLA["CARLA Simulator: 0.9.x"]
        GYM["OpenAI Gym"]
    end
    
    EasyCarla["EasyCarla-RL"] --> Hardware
    EasyCarla --> Software
    Hardware --> CPU
    Hardware --> GPU
    Hardware --> RAM
    Hardware --> DISK
    Software --> OS
    Software --> PYTHON
    Software --> CARLA
    Software --> GYM
```

Sources: README.md

### Dependency Structure

```mermaid
flowchart TD
    EasyCarla["EasyCarla-RL Package"]
    CARLA["CARLA Simulator"]
    GYM["OpenAI Gym"]
    PY_DEPS["Python Dependencies"]
    
    EasyCarla --> CARLA["CARLA Simulator"]
    EasyCarla --> GYM["OpenAI Gym API"]
    EasyCarla --> PY_DEPS["Python Dependencies"]
    
    PY_DEPS --> NumPy["NumPy"]
    PY_DEPS --> PyTorch["PyTorch"]
    PY_DEPS --> Others["Other libraries"]
```

Sources: README.md

## Installation Process

The installation consists of several sequential steps, as illustrated below:

```mermaid
flowchart LR
    step1["1. Install CARLA Simulator"]
    step2["2. Clone EasyCarla-RL Repository"]
    step3["3. Install Python Dependencies"]
    step4["4. Install as Local Package"]
    step5["5. Verify Installation"]
    
    step1 --> step2 --> step3 --> step4 --> step5
```

Sources: README.md

### Step 1: Install CARLA Simulator

EasyCarla-RL requires a running CARLA simulator. Follow these steps to install CARLA:

1. Download CARLA from the [official website](https://carla.org/)
2. For detailed installation instructions, see the [CARLA documentation](https://carla.readthedocs.io/en/0.9.13/start_quickstart/)

> **Note**: EasyCarla-RL is designed to work with CARLA simulator version 0.9.x.

Sources: README.md (line 44-46)

### Step 2: Clone the Repository

Clone the EasyCarla-RL repository to your local machine:

```bash
git clone https://github.com/silverwingsbot/EasyCarla-RL.git
cd EasyCarla-RL
```

Sources: README.md (lines 27-30)

### Step 3: Install Python Dependencies

Install the required Python packages:

```bash
pip install -r requirements.txt
```

This command installs all necessary dependencies specified in the `requirements.txt` file.

Sources: README.md (lines 34-36)

### Step 4: Install as a Local Package

Install EasyCarla-RL as a local Python package:

```bash
pip install -e .
```

This installs the package in development mode, allowing you to modify the source code without reinstalling.

Sources: README.md (lines 40-42)

### Step 5: Verify Installation

Run the provided demo script to verify your installation:

```bash
python easycarla_demo.py
```

> **Important**: Make sure your CARLA server is running before executing the demo.

Sources: README.md (lines 50-54, 61)

## Project Structure

Understanding the project structure is essential for working with EasyCarla-RL:

```mermaid
graph TD
    root["EasyCarla-RL/"]
    
    easycarla["easycarla/"]
    envs["envs/"]
    env_init["__init__.py"]
    carla_env["carla_env.py"]
    
    example["example/"]
    agents["agents/"]
    params["params_dql/"]
    utils["utils/"]
    run_dql["run_dql_in_carla.py"]
    
    demo["easycarla_demo.py"]
    requirements["requirements.txt"]
    setup["setup.py"]
    readme["README.md"]
    
    root --> easycarla
    root --> example
    root --> demo
    root --> requirements
    root --> setup
    root --> readme
    
    easycarla --> envs
    envs --> env_init
    envs --> carla_env
    
    example --> agents
    example --> params
    example --> utils
    example --> run_dql
```

Sources: README.md (lines 80-97)

### Key Components

| Component | Description | Purpose |
|-----------|-------------|---------|
| `easycarla/envs/carla_env.py` | Core environment class | Provides the Gym-compatible CARLA environment |
| `easycarla_demo.py` | Demo script | Demonstrates basic usage of the environment |
| `example/run_dql_in_carla.py` | Example implementation | Shows how to run a Diffusion Q-Learning agent |
| `example/params_dql/` | Model parameters | Contains trained model checkpoints |
| `requirements.txt` | Dependencies list | Specifies required Python packages |
| `setup.py` | Package configuration | Enables installation as a Python package |

Sources: README.md (lines 80-97)

## System Integration

The following diagram illustrates how EasyCarla-RL integrates with CARLA and the OpenAI Gym API:

```mermaid
flowchart TD
    subgraph "User Code"
        agent["RL Agent"]
    end
    
    subgraph "EasyCarla-RL"
        env_class["CarlaEnv Class"]
        gym_reg["Gym Registration"]
    end
    
    subgraph "External Systems"
        carla["CARLA Simulator"]
        gym_api["OpenAI Gym API"]
    end
    
    agent --> gym_api
    gym_api --> gym_reg
    gym_reg --> env_class
    env_class --> carla
    carla --> env_class
```

Sources: README.md (lines 9-11, 15-21)

## Troubleshooting Common Issues

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| CARLA server connection error | CARLA simulator not running | Start the CARLA server before running EasyCarla-RL scripts |
| Import errors | Dependencies not installed correctly | Verify all packages are installed with `pip install -r requirements.txt` |
| Environment not registered | Package not installed properly | Ensure you've run `pip install -e .` in the repository root |
| Demo script fails | CARLA version incompatibility | Check that your CARLA version is compatible (0.9.x recommended) |

Sources: README.md (lines 44-46, 61)

## Next Steps

After successfully installing EasyCarla-RL, proceed to the [Quick Start](#1.2) guide to learn how to use the environment for your reinforcement learning tasks.

Sources: README.md (lines 48-62)

---

# Page: Quick Start

# Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [easycarla/__init__.py](easycarla/__init__.py)

</details>



This guide provides a simple introduction to using EasyCarla-RL, helping you get started with the environment quickly. It covers basic environment setup, initialization, and interaction with the CARLA simulator through the OpenAI Gym interface. For detailed information about the environment structure and components, see [EasyCarla Environment](#2), and for information about installing the required dependencies, see [Installation and Requirements](#1.1).

## Prerequisites

Before you begin, ensure you have:

1. EasyCarla-RL installed as per the installation instructions
2. A running CARLA simulator server (compatible with version 0.9.13)

Sources: [README.md:23-46]()

## Basic Environment Usage

The following diagram illustrates the basic interaction flow between your code, EasyCarla, and the CARLA simulator:

```mermaid
flowchart LR
    subgraph "Your Code"
        create["Create Environment"]
        reset["Reset Environment"]
        action["Select Action"]
        step["Step Environment"]
        process["Process Results"]
    end
    
    subgraph "EasyCarla-RL"
        env["gym.make('carla-v0')"]
        obs["Observations"]
        reward["Rewards"]
        cost["Costs"]
        done["Terminal State"]
    end
    
    subgraph "CARLA Simulator"
        world["World State"]
        vehicle["Vehicle Control"]
        sensors["Sensors"]
    end
    
    create --> env
    reset --> env
    env --> obs
    action --> step
    step --> env
    env --> reward
    env --> cost
    env --> done
    process --> action
    
    env <--> world
    env --> vehicle
    sensors --> env
```

Sources: [README.md:9-21](), [easycarla/__init__.py:1-6]()

### Creating the Environment

To create the EasyCarla environment, use the standard OpenAI Gym interface:

```python
import gym
import easycarla  # This registers the environment

# Create the environment
env = gym.make('carla-v0')
```

Sources: [easycarla/__init__.py:1-6]()

### Environment Loop

The basic interaction loop with the environment follows the standard reinforcement learning pattern:

```mermaid
flowchart TB
    start["Start"]
    reset["Reset Environment\nobs = env.reset()"]
    get_action["Get Action\naction = select_action(obs)"]
    step["Step Environment\nobs, reward, cost, done, info = env.step(action)"]
    check["Episode Done?"]
    end_["End"]
    
    start --> reset
    reset --> get_action
    get_action --> step
    step --> check
    check -->|"No"| get_action
    check -->|"Yes"| reset
    check -->|"Training Complete"| end_
```

Sources: [README.md:48-61]()

## Running the Demo Script

EasyCarla-RL provides a simple demo script that demonstrates basic interaction with the environment:

1. Ensure your CARLA server is running
2. Run the demo script:

```bash
python easycarla_demo.py
```

The demo script demonstrates:
- Creating and resetting the environment
- Selecting random or autopilot actions
- Stepping through the environment
- Receiving observations, rewards, costs, and done signals

Sources: [README.md:48-61]()

## Observation and Action Spaces

### Observation Space

The CarlaEnv provides rich observations that include:

| Component | Description | Shape |
|-----------|-------------|-------|
| LiDAR | Point cloud data from LiDAR sensor | Variable |
| Ego Vehicle State | Vehicle's speed, position, etc. | Vector |
| Nearby Vehicles | Information about surrounding vehicles | Variable |
| Waypoints | Navigation points for the vehicle to follow | Variable |

### Action Space

The action space consists of:

| Action | Description | Range |
|--------|-------------|-------|
| Throttle | Control of vehicle acceleration | [0, 1] |
| Brake | Control of vehicle deceleration | [0, 1] |
| Steering | Control of vehicle steering angle | [-1, 1] |

Sources: [README.md:9-21]()

## Basic Code Example

Here's a simple example of how to use the EasyCarla environment:

```python
import gym
import easycarla
import numpy as np

# Create the environment
env = gym.make('carla-v0')

# Reset the environment
obs = env.reset()

# Run for a few episodes
for episode in range(3):
    done = False
    episode_reward = 0
    
    # Reset the environment at the start of each episode
    obs = env.reset()
    
    while not done:
        # Select random action (in a real application, you would use a policy)
        action = env.action_space.sample()
        
        # Take a step in the environment
        obs, reward, cost, done, info = env.step(action)
        
        episode_reward += reward
        
        # You can process observations, visualize, etc. here
        
    print(f"Episode {episode+1} finished with reward: {episode_reward}")

# Close the environment
env.close()
```

Sources: [README.md:48-61]()

## Advanced Usage

For more advanced usage of EasyCarla-RL, including running pre-trained reinforcement learning agents, you can explore the example directory:

```bash
cd example
python run_dql_in_carla.py
```

This demonstrates how to run a pre-trained Diffusion Q-Learning (DQL) agent in the EasyCarla environment. Note that you need to have downloaded or prepared a trained model checkpoint under the `example/params_dql/` directory.

For more information about example agents and how to train them, see [Example Agents](#3).

Sources: [README.md:63-77]()

## Next Steps

After getting familiar with the basic usage of EasyCarla-RL, you might want to explore:

1. [Core Environment (CarlaEnv)](#2.1) - Detailed explanation of the environment implementation
2. [Observations and Actions](#2.2) - In-depth information about the observation and action spaces
3. [Rewards and Costs](#2.3) - How rewards and costs are calculated
4. [Training Agents with EasyCarla](#5.1) - Step-by-step guide to training RL agents
5. [Evaluating Agents](#5.2) - Guide to evaluating trained agents

Sources: [README.md:80-96]()

---

# Page: EasyCarla Environment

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

# Page: Core Environment (CarlaEnv)

# Core Environment (CarlaEnv)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easycarla/__init__.py](easycarla/__init__.py)
- [easycarla/envs/__init__.py](easycarla/envs/__init__.py)
- [easycarla/envs/carla_env.py](easycarla/envs/carla_env.py)

</details>



The CarlaEnv class is the central component of the EasyCarla-RL framework, implementing a standard OpenAI Gym environment that interfaces with the CARLA simulator. This class provides a standardized API for reinforcement learning agents to interact with the CARLA autonomous driving simulation environment.

For information about the observation and action spaces specifically, see [Observations and Actions](#2.2). For reward functions and cost calculations, see [Rewards and Costs](#2.3).

## Overview

The CarlaEnv class bridges the CARLA simulator with the OpenAI Gym interface, enabling reinforcement learning algorithms to be applied to autonomous driving tasks. It handles simulation setup, vehicle spawning, sensor data processing, and provides a comprehensive observation space for decision-making.

```mermaid
flowchart TD
    subgraph "CarlaEnv Environment"
        init["__init__(params)"]
        reset["reset()"]
        step["step(action)"]
        terminal["_terminal()"]
        reward["_get_reward()"]
        cost["_get_cost()"]
        obs["_get_obs()"]
    end

    subgraph "CARLA Simulator"
        world["CARLA World"]
        vehicle["Ego Vehicle"]
        surrounding["Surrounding Actors"]
        sensor["Sensors (LiDAR, Collision)"]
    end

    subgraph "RL Agent"
        policy["Policy"]
        learning["Learning Algorithm"]
    end

    init --> world
    reset --> world
    reset --> vehicle
    reset --> surrounding
    reset --> sensor
    reset --> obs

    world --> sensor
    sensor --> obs
    vehicle --> obs
    surrounding --> obs
    
    obs --> policy
    policy --> step
    step --> vehicle
    step --> terminal
    step --> reward
    step --> cost

    reward --> learning
    cost --> learning
    terminal --> learning
```

Sources: [easycarla/envs/carla_env.py:16-47](), [easycarla/envs/carla_env.py:99-249](), [easycarla/envs/carla_env.py:251-293]()

## Key Components

The CarlaEnv class consists of several key components that work together to create a complete reinforcement learning environment:

```mermaid
classDiagram
    class "CarlaEnv" {
        +init(params)
        +reset()
        +step(action)
        -_get_obs()
        -_get_reward()
        -_get_cost()
        -_terminal()
        -_clear_all_actors()
        -_set_synchronous_mode()
    }

    class "Observation Space" {
        +lidar
        +ego_state
        +nearby_vehicles
        +waypoints
        +lane_info
    }

    class "Action Space" {
        +throttle [0.0, 1.0]
        +steer [-1.0, 1.0]
        +brake [0.0, 1.0]
    }

    class "CARLA Interface" {
        +ego vehicle
        +surrounding vehicles
        +pedestrians
        +sensors
        +world
    }

    "CarlaEnv" -- "Observation Space"
    "CarlaEnv" -- "Action Space"
    "CarlaEnv" -- "CARLA Interface"
```

Sources: [easycarla/envs/carla_env.py:36-46](), [easycarla/envs/carla_env.py:513-700]()

## Initialization and Configuration

The CarlaEnv class is initialized with a parameters dictionary that configures various aspects of the simulation environment.

### Key Parameters

| Parameter | Description |
|-----------|-------------|
| `number_of_vehicles` | Number of surrounding vehicles to spawn |
| `number_of_walkers` | Number of pedestrians to spawn |
| `dt` | Time step for simulation |
| `max_time_episode` | Maximum number of steps per episode |
| `max_waypoints` | Number of future waypoints to include in observation |
| `visualize_waypoints` | Whether to visualize waypoints (debugging) |
| `desired_speed` | Target speed for the ego vehicle (m/s) |
| `view_mode` | Camera view mode ('top' or 'follow') |
| `traffic` | Traffic light control ('on' or 'off') |
| `lidar_max_range` | Maximum range for LiDAR sensor (m) |
| `max_nearby_vehicles` | Maximum number of nearby vehicles to track |

Sources: [easycarla/envs/carla_env.py:17-35](), [easycarla/envs/carla_env.py:48-68]()

### Connection and World Setup

During initialization, CarlaEnv establishes a connection to the CARLA server, loads the specified town, and prepares spawn points for vehicles and pedestrians.

```python
client = carla.Client('localhost', params['port'])
client.set_timeout(10.0)
self.world = client.load_world(params['town'])
self.world.set_weather(carla.WeatherParameters.ClearNoon)
```

Sources: [easycarla/envs/carla_env.py:48-53]()

## Observation and Action Spaces

### Observation Space

The observation space is a dictionary containing multiple components:

```mermaid
flowchart TD
    subgraph "Observation Space"
        lidar["lidar (240)"]
        ego["ego_state (6)"]
        nearby["nearby_vehicles (max_nearby_vehicles * 6)"]
        waypoints["waypoints (max_waypoints * 4)"]
        lane["lane_info (2)"]
    end

    subgraph "Observation Collection"
        lidar_sensor["LiDAR Sensor"]
        vehicle_state["Vehicle State"]
        surroundings["Surrounding Actors"]
        map["Map/Waypoints"]
    end

    lidar_sensor --> lidar
    vehicle_state --> ego
    surroundings --> nearby
    map --> waypoints
    map --> lane
```

Sources: [easycarla/envs/carla_env.py:36-42](), [easycarla/envs/carla_env.py:513-683]()

### Action Space

The action space is a Box space with three continuous values:

1. **Throttle** (0.0 to 1.0): Controls acceleration
2. **Steering** (-1.0 to 1.0): Controls turning (negative for left, positive for right)
3. **Brake** (0.0 to 1.0): Controls deceleration

Sources: [easycarla/envs/carla_env.py:43-46](), [easycarla/envs/carla_env.py:251-258]()

## Core Environment Methods

### Reset Method

The `reset()` method prepares the environment for a new episode:

1. Destroys existing sensors and actors
2. Spawns new surrounding vehicles and pedestrians
3. Places the ego vehicle at a random valid spawn point
4. Sets up collision and LiDAR sensors
5. Returns the initial observation

```mermaid
flowchart LR
    start["reset()"] --> destroy["Destroy sensors & actors"]
    destroy --> spawnVehicles["Spawn surrounding vehicles"]
    spawnVehicles --> spawnWalkers["Spawn pedestrians"]
    spawnWalkers --> spawnEgo["Spawn ego vehicle"]
    spawnEgo --> setupSensors["Setup sensors"]
    setupSensors --> syncMode["Enable synchronous mode"]
    syncMode --> obs["Return initial observation"]
```

Sources: [easycarla/envs/carla_env.py:99-249]()

### Step Method

The `step(action)` method advances the simulation by one step:

1. Applies the provided action to the ego vehicle
2. Advances the simulation by one tick
3. Collects the new observation
4. Calculates reward and cost
5. Checks for terminal conditions
6. Returns (observation, reward, cost, done, info)

Sources: [easycarla/envs/carla_env.py:251-293]()

### Observation Collection

The `_get_obs()` method assembles a comprehensive observation dictionary:

1. **LiDAR Features** (240 dimensions): Processes LiDAR data to create a 360° distance map
2. **Ego Vehicle State** (6 dimensions): Position, orientation, speed, angular velocity, and acceleration
3. **Nearby Vehicles** (max_nearby_vehicles * 6 dimensions): Relative position, orientation, and speed of nearby vehicles
4. **Waypoints** (max_waypoints * 4 dimensions): Future waypoints for navigation
5. **Lane Information** (2 dimensions): Lane width and lateral offset from lane center

Sources: [easycarla/envs/carla_env.py:513-700]()

### Terminal Conditions

The `_terminal()` method checks for conditions that should end an episode:

1. Collision detection
2. Exceeding maximum episode length
3. Off-road detection
4. Wrong-way driving detection
5. Excessive lane deviation

Sources: [easycarla/envs/carla_env.py:770-822]()

## Helper Methods

### Actor Management

CarlaEnv includes several methods for managing actors in the simulation:

1. `_clear_all_actors()`: Removes all actors of specified types
2. `_try_spawn_random_vehicle_at()`: Attempts to spawn a vehicle at a specified location
3. `_try_spawn_random_walker_at()`: Attempts to spawn a pedestrian at a specified location
4. `_try_spawn_ego_vehicle_at()`: Attempts to spawn the ego vehicle at a specified location

Sources: [easycarla/envs/carla_env.py:824-839](), [easycarla/envs/carla_env.py:338-437]()

### Sensor Setup

The environment sets up two main sensors attached to the ego vehicle:

1. **Collision Sensor**: Detects and records collisions with other objects
2. **LiDAR Sensor**: Provides 360° distance measurements in a horizontal plane

```mermaid
flowchart TD
    subgraph "Ego Vehicle"
        vehicle["Ego Vehicle Actor"]
    end

    subgraph "Sensors"
        collision["Collision Sensor"]
        lidar["LiDAR Sensor"]
    end

    subgraph "Sensor Data Processing"
        collision_callback["get_collision_hist()"]
        lidar_callback["get_lidar_data()"]
    end

    vehicle --> collision
    vehicle --> lidar
    collision --> collision_callback
    lidar --> lidar_callback
    collision_callback --> obsCollection["Observation Collection"]
    lidar_callback --> obsCollection
```

Sources: [easycarla/envs/carla_env.py:208-237](), [easycarla/envs/carla_env.py:516-547]()

## Integration with OpenAI Gym

The CarlaEnv class is registered as a Gym environment through the standard registration mechanism, making it easily accessible for reinforcement learning experiments:

```python
register(
    id='carla-v0',
    entry_point='easycarla.envs:CarlaEnv',
)
```

This allows users to create instances of the environment using the standard Gym interface:

```python
import gym
import easycarla

env = gym.make('carla-v0', params=config_params)
```

Sources: [easycarla/__init__.py:1-6](), [easycarla/envs/__init__.py:1-2]()

## Synchronous Mode Management

CarlaEnv manages the CARLA simulator's synchronous mode to ensure consistent timing between environment steps:

```python
def _set_synchronous_mode(self, synchronous=True):
    self.settings.synchronous_mode = synchronous
    self.world.apply_settings(self.settings)
```

In synchronous mode, the simulator waits for a tick command before advancing simulation time, ensuring that sensor data and physics updates happen in a controlled manner.

Sources: [easycarla/envs/carla_env.py:327-336]()

## Actor Polygons and Collision Detection

The environment calculates bounding polygons for vehicles and pedestrians to support collision detection and avoidance:

```python
def _get_actor_polygons(self, filt):
    actor_poly_dict = {}
    for actor in self.world.get_actors().filter(filt):
        # Calculate bounding polygon for the actor
        # ...
        actor_poly_dict[actor.id] = poly
    return actor_poly_dict
```

These polygons are used to check for potential collisions when spawning the ego vehicle and for visualizing the scene during debugging.

Sources: [easycarla/envs/carla_env.py:439-511]()

---

# Page: Observations and Actions

# Observations and Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [easycarla/envs/carla_env.py](easycarla/envs/carla_env.py)

</details>



This page documents the observation and action spaces in the EasyCarla environment, detailing what information is available to agents and how agents can control vehicles within the simulation. For information about rewards and costs used in reinforcement learning tasks, see [Rewards and Costs](#2.3).

## Overview

EasyCarla implements a standardized interface following the OpenAI Gym API, providing well-defined observation and action spaces that enable reinforcement learning agents to interact with the CARLA simulator. The observation space is structured as a dictionary containing multiple components representing the agent's perception of the environment, while the action space allows the agent to control the vehicle's throttle, steering, and braking.

```mermaid
flowchart LR
    subgraph "CARLA"
        world["World State"]
    end

    subgraph "EasyCarla"
        obsProcess["Observation Processing"]
        actProcess["Action Processing"]
    end

    subgraph "Agent"
        policy["Agent Policy"]
    end

    world --> obsProcess
    obsProcess --> policy
    policy --> actProcess
    actProcess --> world
```

Sources: [easycarla/envs/carla_env.py:36-46](), [easycarla/envs/carla_env.py:251-293](), [easycarla/envs/carla_env.py:513-700]()

## Observation Space

The observation space in EasyCarla is implemented as a `gym.spaces.Dict` containing multiple components that provide comprehensive information about the vehicle's state and its surroundings.

### Observation Space Structure

```mermaid
classDiagram
    class ObservationSpace {
        Dict Space
    }
    
    class Lidar {
        Box(240,)
        Range: [0.0, 1.0]
        Type: float32
    }
    
    class EgoState {
        Box(6,)
        Range: [-inf, inf]
        Type: float32
    }
    
    class NearbyVehicles {
        Box(max_nearby_vehicles, 6)
        Range: [-inf, inf]
        Type: float32
    }
    
    class Waypoints {
        Box(max_waypoints, 4)
        Range: [-inf, inf]
        Type: float32
    }
    
    class LaneInfo {
        Box(2,)
        Range: [0.0, 1.0]
        Type: float32
    }
    
    ObservationSpace --> Lidar
    ObservationSpace --> EgoState
    ObservationSpace --> NearbyVehicles
    ObservationSpace --> Waypoints
    ObservationSpace --> LaneInfo
```

Sources: [easycarla/envs/carla_env.py:36-42]()

### Observation Components

The observation dictionary contains the following key components:

1. **LiDAR Data** (`'lidar'`): A 240-dimensional array representing a 360° horizontal LiDAR scan around the ego vehicle, with each element corresponding to the normalized distance to the nearest obstacle in a 1.5° angular sector.

2. **Ego Vehicle State** (`'ego_state'`): A 6-dimensional array containing:
   - Global position (x, y)
   - Heading angle (yaw)
   - Speed
   - Angular velocity (z component)
   - Linear acceleration (x, y components)

3. **Nearby Vehicles** (`'nearby_vehicles'`): Information about surrounding vehicles within perception range, up to a configurable maximum number. For each vehicle, it includes:
   - Relative position in ego-centric coordinates (x, y)
   - Relative heading
   - Speed

4. **Waypoints** (`'waypoints'`): Information about future waypoints that define the reference path for the ego vehicle to follow. Each waypoint includes:
   - Position in ego-centric coordinates (x, y)
   - Relative heading
   - Additional waypoint attributes

5. **Lane Information** (`'lane_info'`): Contains:
   - Lane width
   - Lateral offset from lane center

Sources: [easycarla/envs/carla_env.py:513-682]()

### Observation Processing

```mermaid
flowchart TD
    world["CARLA World State"] --> sensors["Sensor Data\n(LiDAR, Vehicle States)"]
    sensors --> process["Observation Processing"]
    process --> lidar["LiDAR Feature Extraction\n(240 features)"]
    process --> ego["Ego Vehicle State\n(Position, Speed, etc.)"]
    process --> nearby["Nearby Vehicles Detection\n(Positions, Speeds)"]
    process --> waypoints["Future Waypoints\n(Reference Path)"]
    process --> lane["Lane Information\n(Width, Offset)"]
    
    lidar --> obs["Observation Dictionary"]
    ego --> obs
    nearby --> obs
    waypoints --> obs
    lane --> obs
```

Sources: [easycarla/envs/carla_env.py:513-700]()

#### LiDAR Data Processing

The LiDAR sensor provides point cloud data that is processed to create a compact 240-element representation of the environment around the vehicle:

1. The 360° around the vehicle is divided into 240 angular bins (1.5° per bin)
2. For each bin, the distance to the nearest detected object is normalized by the maximum range
3. The result is a vector of 240 values between 0.0 (object at the sensor) and 1.0 (no object detected within range)

```
lidar_features = np.full((240,), max_range, dtype=np.float32)  # Initialize all values to the maximum distance
```

Sources: [easycarla/envs/carla_env.py:516-547]()

#### Ego Vehicle State

The ego vehicle state contains critical information about the vehicle's current state:

```
ego_state = np.array([
    ego_x,                # Global X position
    ego_y,                # Global Y position
    ego_yaw,              # Heading angle in radians
    speed,                # Speed in m/s
    angular_velocity.z,   # Angular velocity around Z axis
    acceleration.x,       # Longitudinal acceleration
    acceleration.y,       # Lateral acceleration
    front_vehicle_distance, # Distance to front vehicle (if any)
    relative_speed       # Relative speed to front vehicle
], dtype=np.float32)
```

Sources: [easycarla/envs/carla_env.py:549-592]()

#### Nearby Vehicles Detection

Information about nearby vehicles is collected and processed:

1. All vehicles within the perception range are identified
2. Their positions are transformed into ego-centric coordinates
3. Vehicles are sorted by distance to the ego vehicle
4. The closest `max_nearby_vehicles` are included in the observation

Sources: [easycarla/envs/carla_env.py:594-633]()

#### Waypoints Extraction

Reference waypoints define the desired path for the vehicle to follow:

1. Starting from the vehicle's current position, a series of waypoints is generated
2. Each waypoint's position is transformed into ego-centric coordinates
3. Up to `max_waypoints` are included in the observation

Sources: [easycarla/envs/carla_env.py:635-659]()

#### Lane Information

Lane information provides context about the vehicle's position relative to the road:

1. The lane width is determined from the map
2. The lateral offset between the ego vehicle and the lane center is calculated

Sources: [easycarla/envs/carla_env.py:661-682]()

## Action Space

The action space in EasyCarla is implemented as a `gym.spaces.Box` with three continuous values controlling the vehicle's movement.

### Action Space Structure

```mermaid
classDiagram
    class ActionSpace {
        Box(3,)
        Type: float32
    }
    
    class Throttle {
        Range: [0.0, 1.0]
    }
    
    class Steering {
        Range: [-1.0, 1.0]
    }
    
    class Brake {
        Range: [0.0, 1.0]
    }
    
    ActionSpace --> Throttle
    ActionSpace --> Steering
    ActionSpace --> Brake
```

Sources: [easycarla/envs/carla_env.py:43-46]()

### Action Components

The 3-dimensional action vector consists of:

1. **Throttle** (index 0): Controls the vehicle's acceleration. 
   - Range: [0.0, 1.0]
   - 0.0 = No throttle
   - 1.0 = Maximum throttle

2. **Steering** (index 1): Controls the vehicle's steering angle.
   - Range: [-1.0, 1.0]
   - -1.0 = Maximum left turn
   - 0.0 = Straight ahead
   - 1.0 = Maximum right turn

3. **Brake** (index 2): Controls the vehicle's braking force.
   - Range: [0.0, 1.0]
   - 0.0 = No braking
   - 1.0 = Maximum braking

The action space is defined in the `CarlaEnv` class initialization:

```python
self.action_space = spaces.Box(
    low=np.array([0.0, -1.0, 0.0], dtype=np.float32),
    high=np.array([1.0, 1.0, 1.0], dtype=np.float32)
)
```

Sources: [easycarla/envs/carla_env.py:43-46]()

### Action Processing

When an agent selects an action, it is processed in the `step` method:

```mermaid
flowchart LR
    action["Agent Action\n[throttle, steering, brake]"] --> clip["Action Clipping\n(Ensure Valid Ranges)"]
    clip --> control["Create Vehicle Control"]
    control --> apply["Apply Control to Vehicle"]
    apply --> tick["Advance Simulation"]
```

The action processing steps are:

1. **Clipping**: Ensure all action values are within valid ranges
   ```python
   throttle = float(np.clip(action[0], 0.0, 1.0))
   steer    = float(np.clip(action[1], -1.0, 1.0))
   brake    = float(np.clip(action[2], 0.0, 1.0))
   ```

2. **Control Creation**: Create a CARLA vehicle control object
   ```python
   control = carla.VehicleControl(throttle=throttle, steer=steer, brake=brake)
   ```

3. **Control Application**: Apply the control to the ego vehicle
   ```python
   self.ego.apply_control(control)
   ```

4. **Simulation Advancement**: Advance the simulation by one tick
   ```python
   self.world.tick()
   ```

Sources: [easycarla/envs/carla_env.py:251-260]()

## Integration with Reinforcement Learning

The observation and action spaces are designed to work with standard reinforcement learning algorithms through the OpenAI Gym interface:

1. The environment provides observations that describe the current state
2. The agent receives these observations and selects an action
3. The action is applied to the environment, resulting in a new state
4. The environment provides a new observation, along with reward and cost signals

This loop continues until the episode terminates. The CarlaEnv class follows the Gym API, providing `reset()` and `step(action)` methods that handle the environment initialization and stepping, respectively.

```mermaid
sequenceDiagram
    participant Agent
    participant CarlaEnv
    participant CARLA
    
    Agent->>CarlaEnv: reset()
    CarlaEnv->>CARLA: Initialize simulation
    CARLA-->>CarlaEnv: Initial state
    CarlaEnv->>CarlaEnv: _get_obs()
    CarlaEnv-->>Agent: Initial observation
    
    loop Until episode ends
        Agent->>Agent: Select action based on observation
        Agent->>CarlaEnv: step(action)
        CarlaEnv->>CARLA: Apply action
        CARLA-->>CarlaEnv: New state
        CarlaEnv->>CarlaEnv: _get_obs()
        CarlaEnv->>CarlaEnv: _get_reward(), _get_cost(), _terminal()
        CarlaEnv-->>Agent: New observation, reward, cost, done, info
    end
```

Sources: [easycarla/envs/carla_env.py:99-249](), [easycarla/envs/carla_env.py:251-293]()

## Configuration Parameters

The observation and action spaces can be customized through parameters passed to the `CarlaEnv` constructor:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `max_waypoints` | Maximum number of future waypoints in observation | - |
| `max_nearby_vehicles` | Maximum number of nearby vehicles to include | - |
| `lidar_max_range` | Maximum range of LiDAR sensor (meters) | 50 |
| `visualize_waypoints` | Whether to visualize waypoints in the simulation | False |

These parameters allow for customization of the environment to suit different research needs and computational constraints.

Sources: [easycarla/envs/carla_env.py:17-46]()

## Summary

EasyCarla provides a structured and comprehensive observation space that captures the essential information needed for autonomous driving tasks, along with a standard action space for vehicle control. The design follows the OpenAI Gym interface, making it compatible with standard reinforcement learning algorithms and frameworks.

The observation space includes LiDAR data, ego vehicle state, nearby vehicle information, reference waypoints, and lane information, providing a rich representation of the driving environment. The action space allows for continuous control of the vehicle's throttle, steering, and braking.

Together, these components provide the foundation for reinforcement learning research in autonomous driving using the CARLA simulator.

---

# Page: Rewards and Costs

# Rewards and Costs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [easycarla/envs/carla_env.py](easycarla/envs/carla_env.py)

</details>



This page documents the reward and cost functions implemented in the EasyCarla-RL framework. These functions are essential components for training reinforcement learning agents, providing feedback signals that guide the learning process. For information about observations and actions that complement these signals, see [Observations and Actions](#2.2).

## Overview

In EasyCarla-RL, rewards and costs serve distinct purposes:

- **Rewards**: Provide the primary learning signal for the agent, encouraging desired behaviors and discouraging undesired ones.
- **Costs**: Serve as constraint signals for safe reinforcement learning, allowing agents to learn safety constraints separately from performance objectives.

```mermaid
flowchart TD
    subgraph "Agent-Environment Interaction"
        Agent["RL Agent"]
        Env["CarlaEnv"]
        
        Agent -->|"action"| Env
        Env -->|"observation"| Agent
        Env -->|"reward"| Agent
        Env -->|"cost"| Agent
        Env -->|"done"| Agent
    end
    
    subgraph "Internal Processing"
        stepFunction["step() function"]
        getObsFunction["_get_obs()"]
        getRewardFunction["_get_reward()"]
        getCostFunction["_get_cost()"]
        terminalFunction["_terminal()"]
        
        stepFunction --> getObsFunction
        stepFunction --> getRewardFunction
        stepFunction --> getCostFunction
        stepFunction --> terminalFunction
        
        getRewardFunction -->|"uses"| getObsFunction
        getCostFunction -->|"uses"| getObsFunction
        terminalFunction -->|"affects"| getRewardFunction
    end
    
    Env -->|"calls"| stepFunction
```

Sources: [easycarla/envs/carla_env.py:251-293]()

## Reward Function

The reward function in EasyCarla is designed to encourage safe and efficient driving behaviors. It consists of several components that evaluate different aspects of the agent's performance.

### Reward Components

The reward function is implemented in the `_get_reward` method and considers the following factors:

```mermaid
flowchart LR
    subgraph "Reward Components"
        direction TB
        speed["Forward Driving\nReward"]
        lane["Lane Deviation\nPenalty"]
        smooth["Smooth Driving\nPenalty"]
        stationary["Stationary\nPenalty"]
        collision["Collision\nPenalty"]
        offroad["Off-Road\nPenalty"]
    end
    
    speed -->|"contributes to"| totalReward["Total Reward"]
    lane -->|"contributes to"| totalReward
    smooth -->|"contributes to"| totalReward
    stationary -->|"contributes to"| totalReward
    collision -->|"contributes to"| totalReward
    offroad -->|"contributes to"| totalReward
```

Sources: [easycarla/envs/carla_env.py:702-738]()

### Detailed Reward Components

| Component | Description | Calculation | Weight |
|-----------|-------------|-------------|--------|
| Forward Driving Reward | Encourages the agent to drive forward at an appropriate speed | If speed ≤ desired_speed: 1.0 × speed<br>If speed > desired_speed: -1.0 × (speed - desired_speed) | Positive: 1.0<br>Negative: -1.0 |
| Lane Deviation Penalty | Penalizes deviation from the lane center | -1.0 × lateral_offset | -1.0 |
| Smooth Driving Penalty | Penalizes abrupt lateral movements | -0.5 × abs(lateral_acceleration) | -0.5 |
| Stationary Penalty | Penalizes not moving when there's no vehicle ahead | -1.0 if front_distance > 10.0 and speed < 0.1 | -1.0 |
| Collision Penalty | Heavily penalizes collisions with other objects | -100.0 if collision detected | -100.0 |
| Off-Road Penalty | Heavily penalizes going off-road | -100.0 if off-road detected | -100.0 |

Sources: [easycarla/envs/carla_env.py:702-738]()

## Cost Function

The cost function provides a separate signal for safety constraints, which is especially useful in safe reinforcement learning contexts where safety and performance need to be balanced.

### Cost Components

The cost function is implemented in the `_get_cost` method:

```mermaid
flowchart LR
    subgraph "Cost Components"
        direction TB
        collision["Collision\nCost"]
        offroad["Off-Road\nCost"]
        overspeed["Overspeed\nCost"]
    end
    
    collision -->|"contributes to"| totalCost["Total Cost"]
    offroad -->|"contributes to"| totalCost
    overspeed -->|"contributes to"| totalCost
```

Sources: [easycarla/envs/carla_env.py:740-768]()

### Detailed Cost Components

| Component | Description | Calculation | Value |
|-----------|-------------|-------------|-------|
| Collision Cost | Cost for collisions with other objects | 20.0 if collision detected | 20.0 |
| Off-Road Cost | Cost for driving off-road | 20.0 if off-road detected | 20.0 |
| Overspeed Cost | Cost for exceeding the desired speed | (speed - desired_speed) / desired_speed | Proportional to overspeed percentage |

Sources: [easycarla/envs/carla_env.py:740-768]()

## Integration with Environment

The reward and cost functions are integrated into the environment's step function, which is called at each timestep of the simulation.

```mermaid
sequenceDiagram
    participant Agent as "RL Agent"
    participant Step as "step(action)"
    participant Obs as "_get_obs()"
    participant Terminal as "_terminal()"
    participant Reward as "_get_reward(obs, done)"
    participant Cost as "_get_cost(obs)"

    Agent->>Step: action (throttle, steer, brake)
    Step->>Step: Apply control to vehicle
    Step->>Step: Advance simulation (world.tick())
    Step->>Obs: Get current observation
    Obs-->>Step: Return observation
    Step->>Terminal: Check termination conditions
    Terminal-->>Step: Return done flag
    Step->>Reward: Calculate reward
    Reward-->>Step: Return reward value
    Step->>Cost: Calculate cost
    Cost-->>Step: Return cost value
    Step-->>Agent: Return (obs, reward, cost, done, info)
```

Sources: [easycarla/envs/carla_env.py:251-293]()

### Relationship with Termination Conditions

The reward function takes into account the termination conditions (`done` flag) that are determined by the `_terminal` method. Several termination conditions affect the reward:

1. **Collision Detection**: When a collision is detected, the `_is_collision` flag is set to `True`, which triggers a collision penalty in the reward function.

2. **Off-Road Detection**: When the vehicle goes off-road, the `_is_off_road` flag is set to `True`, which triggers an off-road penalty in the reward function.

3. **Maximum Episode Length**: When the maximum number of timesteps is reached, the episode terminates but no specific termination reward is provided.

Sources: [easycarla/envs/carla_env.py:702-738](), [easycarla/envs/carla_env.py:770-822]()

## Customizing Rewards and Costs

The reward and cost functions in EasyCarla-RL can be customized to suit specific research needs or driving scenarios. When customizing these functions, consider the following:

### Reward Function Customization

The reward function balances driving progress, safety, and comfort. When modifying it:

- Adjust weights to prioritize different aspects of driving behavior
- Consider adding or removing components based on the specific driving scenario
- Ensure that the reward scale remains appropriate for learning algorithms

### Cost Function Customization

The cost function focuses specifically on safety constraints. When modifying it:

- Adjust thresholds for safety violations
- Consider additional safety metrics relevant to your scenario
- Ensure costs are properly scaled to work with safe RL algorithms

### Implementation Approach

To customize the rewards and costs, you would typically subclass the `CarlaEnv` class and override the `_get_reward` and `_get_cost` methods:

```python
class CustomCarlaEnv(CarlaEnv):
    def _get_reward(self, obs, done):
        # Custom reward implementation
        reward = 0.0
        # ... your reward calculation ...
        return reward
        
    def _get_cost(self, obs):
        # Custom cost implementation
        cost = 0.0
        # ... your cost calculation ...
        return cost
```

Sources: [easycarla/envs/carla_env.py:702-738](), [easycarla/envs/carla_env.py:740-768]()

## Summary

The reward and cost functions in EasyCarla-RL provide a comprehensive framework for training reinforcement learning agents for autonomous driving:

- The **reward function** encourages efficient driving while penalizing unsafe behaviors
- The **cost function** provides a separate signal for safety constraints
- Both functions are integrated into the environment's step method and use observation data

These functions allow researchers to train agents that not only learn to drive efficiently but also respect safety constraints, which is crucial for real-world autonomous driving applications.

---

# Page: Example Agents

# Example Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [example/agents/__init__.py](example/agents/__init__.py)

</details>



This page provides an overview of the example reinforcement learning (RL) agent implementations included in the EasyCarla-RL repository. These agents demonstrate how to build advanced RL algorithms that interface with the CarlaEnv environment. For details about the environment itself, see [EasyCarla Environment](#2).

## Overview

The EasyCarla-RL repository includes example implementations of state-of-the-art reinforcement learning algorithms designed for autonomous driving tasks. These implementations serve as reference models and practical demonstrations of how to build and train agents using the EasyCarla environment.

The repository focuses primarily on diffusion-based reinforcement learning algorithms, which have shown promising results in continuous control tasks like autonomous driving. The included examples demonstrate how to structure agent code, handle observations and actions, and interface with the CarlaEnv environment.

**Agent Architecture Diagram**

```mermaid
graph TD
    subgraph "CarlaEnv"
        obs["Observations"]
        action["Actions"]
        reward["Rewards"]
        cost["Costs"]
    end

    subgraph "Agent Implementations"
        subgraph "DQL"
            actor["Actor (Diffusion Model)"]
            critic["Critic (Q-Network)"]
            dql_training["Training Loop"]
        end
        
        subgraph "BC"
            diffusion_bc["Diffusion BC Model"]
            bc_training["Training Loop"]
        end
    end

    subgraph "Utilities"
        data_sampler["Data Sampler"]
        logger["Logger"]
        pytorch_util["PyTorch Utilities"]
    end

    obs --> DQL
    obs --> BC
    DQL --> action
    BC --> action
    reward --> DQL
    cost --> DQL
    
    data_sampler --> DQL
    data_sampler --> BC
    logger --> DQL
    logger --> BC
    pytorch_util --> DQL
    pytorch_util --> BC
```

Sources: README.md

## Diffusion-Based Agents

The example implementations focus on diffusion-based RL algorithms, a cutting-edge approach that uses diffusion models for policy representation. Diffusion models have shown excellent capabilities in generating high-quality, diverse actions for complex control tasks.

Two primary diffusion-based approaches are implemented:

1. **Diffusion Q-Learning (DQL)** - An actor-critic method that uses a diffusion model as the actor (policy) and a Q-network as the critic for value estimation. For detailed implementation, see [Diffusion Q-Learning](#3.1.1).

2. **Behavior Cloning (BC)** - A supervised learning approach that uses a diffusion model to learn from demonstration data. For detailed implementation, see [Behavior Cloning](#3.1.2).

**Diffusion Model Process Diagram**

```mermaid
flowchart LR
    subgraph "Diffusion Policy"
        init["Initialize with Noise"] --> denoise["Iterative Denoising"]
        denoise --> action["Final Action"]
    end

    subgraph "Optimization"
        loss["Loss Calculation"] --> backprop["Backpropagation"]
        backprop --> update["Model Update"]
    end

    obs["Observation"] --> init
    action --> env["Environment"]
    env --> next_obs["Next Observation"]
    next_obs --> loss
```

Sources: README.md

## Example Usage

The repository includes a practical example of how to use these agents with the EasyCarla environment. The main example script demonstrates loading and running a pre-trained Diffusion Q-Learning agent.

**Agent Execution Flow Diagram**

```mermaid
sequenceDiagram
    participant Script as "run_dql_in_carla.py"
    participant Agent as "DQL Agent"
    participant Env as "CarlaEnv"
    participant CARLA as "CARLA Simulator"
    
    Script->>Agent: Load model checkpoint
    Script->>Env: Create environment
    Env->>CARLA: Initialize simulator
    
    loop Evaluation
        Env->>CARLA: Get state
        CARLA-->>Env: Return state info
        Env-->>Agent: Provide observation
        Agent->>Agent: Process with diffusion model
        Agent-->>Env: Return action
        Env->>CARLA: Apply action
        CARLA-->>Env: Return new state, reward, etc.
    end
    
    Script->>Script: Log performance metrics
```

Sources: README.md

## Implementation Structure

The example agents are structured in a modular way to facilitate understanding and extension. All agent implementations are located in the `example/` directory of the repository.

```
example/                   # Main example directory
├── agents/                # Agent implementations
│   ├── dql/               # Diffusion Q-Learning implementation
│   └── bc/                # Behavior Cloning implementation
├── params_dql/            # Parameters and model checkpoints
├── utils/                 # Utility functions
│   ├── data/              # Data handling utilities
│   ├── logging/           # Logging utilities
│   └── pytorch/           # PyTorch-specific utilities
└── run_dql_in_carla.py    # Example script for running DQL
```

Sources: README.md

## Running the Example Agent

To run the pre-trained Diffusion Q-Learning agent in the EasyCarla environment:

1. Ensure you have a running CARLA simulator
2. Navigate to the example directory
3. Run the example script:

```bash
cd example
python run_dql_in_carla.py
```

This script demonstrates:
- Loading a pre-trained RL model
- Initializing the EasyCarla environment
- Running the agent to evaluate performance
- Collecting and reporting metrics

For detailed information about the model architecture used in these agents, see [Model Architecture](#3.2).

Sources: README.md

## Relationship with Environment

The example agents interface with the EasyCarla environment through the standard OpenAI Gym API. This allows them to be used as reference implementations for developing your own agents.

**Agent-Environment Interaction Diagram**

```mermaid
graph TD
    subgraph "EasyCarla Environment"
        carla_env["CarlaEnv Class"]
        obs_space["Observation Space"]
        act_space["Action Space"]
        reward_func["Reward Function"]
        cost_func["Cost Function"]
    end
    
    subgraph "Example Agent"
        policy["Policy Network"]
        value["Value Network"]
        optimizer["Optimizer"]
        buffer["Experience Buffer"]
    end
    
    carla_env -- "obs_t" --> policy
    policy -- "action_t" --> carla_env
    carla_env -- "obs_t+1, reward, cost, done" --> buffer
    buffer --> optimizer
    optimizer --> policy
    optimizer --> value
```

Sources: README.md

The example implementations provide a practical demonstration of how to build and train reinforcement learning agents for autonomous driving tasks using the EasyCarla-RL framework. These examples can serve as starting points for developing your own agents or as benchmarks for evaluating new algorithms.

---

# Page: Diffusion-Based Agents

# Diffusion-Based Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/agents/diffusion.py](example/agents/diffusion.py)
- [example/agents/helpers.py](example/agents/helpers.py)

</details>



This page provides an introduction to diffusion-based agents implemented in the EasyCarla-RL repository. Diffusion models represent a class of generative models used for reinforcement learning in autonomous driving contexts. For detailed information about specific implementations, see [Diffusion Q-Learning (DQL)](#3.1.1) and [Behavior Cloning (BC)](#3.1.2).

## Core Concepts

Diffusion models work by gradually adding noise to data and then learning to reverse this process. In reinforcement learning for autonomous driving, diffusion models generate actions based on the observed state, enabling richer representations of action distributions and better handling of multimodal scenarios that occur in driving tasks.

```mermaid
graph TD
    StateInput["State Input"] --> DiffusionModel["Diffusion Model"]
    RandomNoise["Random Noise"] --> DiffusionModel
    Timestep["Timestep t"] --> DiffusionModel
    DiffusionModel --> Action["Action Output"]
```

Sources: [example/agents/diffusion.py:19-28]()

## Diffusion Model Architecture

The core implementation of diffusion models is in the `Diffusion` class, which is a PyTorch module that handles both the forward diffusion process (adding noise) and the reverse diffusion process (removing noise to generate actions).

```mermaid
graph TD
    StateInput["State Input"] --> StateEncoder["State Encoder"]
    ActionInput["Action Input"] --> ForwardProcess["Forward Process (Noise Addition)"]
    ForwardProcess --> NoisyAction["Noisy Action"]
    NoisyAction --> DiffusionModel["Diffusion Model"]
    StateEncoder --> DiffusionModel
    Timestep["Timestep t"] --> PositionalEncoding["Positional Encoding"]
    PositionalEncoding --> DiffusionModel
    DiffusionModel --> ModelOutput["Model Output (Noise or Action)"]
    ModelOutput --> LossCalculation["Loss Calculation"]
    ActionInput --> LossCalculation
```

Sources: [example/agents/diffusion.py:19-69]()

### Noise Schedules

The model supports three noise schedules that determine how noise is added during the diffusion process:

```mermaid
graph LR
    ScheduleSelection["Schedule Selection"] --> |"linear"| LinearSchedule["Linear Schedule"]
    ScheduleSelection --> |"cosine"| CosineSchedule["Cosine Schedule"]
    ScheduleSelection --> |"vp"| VPSchedule["VP Schedule"]
    LinearSchedule --> BetaValues["Beta Values"]
    CosineSchedule --> BetaValues
    VPSchedule --> BetaValues
    BetaValues --> DiffusionProcess["Diffusion Process"]
```

| Schedule Type | Implementation | Description |
|---------------|----------------|-------------|
| Linear | `linear_beta_schedule` | Simple linear increase in noise |
| Cosine | `cosine_beta_schedule` | Smoother transitions based on cosine function |
| VP | `vp_beta_schedule` | Variance-preserving schedule for stable diffusion |

Sources: [example/agents/diffusion.py:30-35](), [example/agents/helpers.py:36-64]()

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `n_timesteps` | Number of diffusion steps | 100 |
| `predict_epsilon` | Whether to predict noise (True) or direct output (False) | True |
| `clip_denoised` | Whether to clip denoised values to valid action range | True |
| `loss_type` | Type of loss function (`'l1'` or `'l2'`) | `'l2'` |
| `beta_schedule` | Type of noise schedule | `'linear'` |

Sources: [example/agents/diffusion.py:20-43]()

## Training Process

The diffusion model is trained through the following process:

1. **Forward Diffusion**: Add noise to clean actions according to the diffusion schedule
2. **Model Prediction**: Use the model to predict either the noise or the original actions
3. **Loss Calculation**: Compute the difference between predictions and targets

```mermaid
sequenceDiagram
    participant Action as "Action (x_start)"
    participant Noise as "Noise"
    participant NoisyAction as "Noisy Action (x_t)"
    participant DiffusionModel as "Diffusion Model"
    participant LossFunction as "Loss Function"
    
    Action ->> NoisyAction: Forward Diffusion (q_sample)
    Noise ->> NoisyAction: Add Noise
    NoisyAction ->> DiffusionModel: Input Noisy Action
    Note over DiffusionModel: Also takes state and timestep
    DiffusionModel ->> LossFunction: Predict Noise or Action
    Action ->> LossFunction: Compare with Original Action
    Note over LossFunction: If predict_epsilon, compare with noise
```

The `loss` method randomly selects a timestep `t` for each sample in the batch and computes the loss for that timestep, implementing the diffusion training process.

Sources: [example/agents/diffusion.py:149-179]()

## Sampling Process

During inference, actions are generated through the reverse diffusion process:

```mermaid
sequenceDiagram
    participant RandomNoise as "Random Noise (x_T)"
    participant DiffusionModel as "Diffusion Model"
    participant DenoisedAction as "Denoised Action (x_t)"
    participant FinalAction as "Final Action (x_0)"
    
    RandomNoise ->> DenoisedAction: Initialize
    loop For t from T to 1
        DenoisedAction ->> DiffusionModel: Input Current State
        DiffusionModel ->> DenoisedAction: Predict Less Noisy Action
    end
    DenoisedAction ->> FinalAction: Clip to Action Range
```

The sampling process involves:

1. Starting with random Gaussian noise
2. Iteratively applying the learned reverse diffusion process, stepping backwards through timesteps
3. Clipping the final denoised value to the valid action range

Sources: [example/agents/diffusion.py:73-145]()

## Key Methods

The `Diffusion` class implements several key methods:

| Method | Purpose |
|--------|---------|
| `q_sample` | Forward diffusion process to add noise |
| `p_sample` | Single step of reverse diffusion to remove noise |
| `p_sample_loop` | Complete reverse diffusion process from noise to action |
| `sample` | Generate actions from states using the diffusion model |
| `loss` | Compute training loss for the diffusion model |

Sources: [example/agents/diffusion.py:73-182]()

## Integration with CARLA Environment

Diffusion-based agents integrate with the EasyCarla environment through the standard gym interface:

```mermaid
graph TD
    EasyCarlaEnv["EasyCarla Environment"] --> |"State Observation"| DiffusionAgent["Diffusion Agent"]
    DiffusionAgent --> |"Sampling Process"| Action["Action"]
    Action --> EasyCarlaEnv
    EasyCarlaEnv --> |"Reward, New State"| DiffusionAgent
```

The environment provides state observations, and the diffusion model samples actions by running the reverse diffusion process. These actions are executed in the CARLA simulator, which returns new states and rewards.

Sources: [example/agents/diffusion.py:181-182]()

## Available Implementations

The EasyCarla-RL repository provides two main implementations of diffusion-based agents:

```mermaid
graph TD
    subgraph DiffusionAgents["Diffusion-Based Agents"]
        DiffusionCore["Diffusion Class (diffusion.py)"]
        DiffusionCore --> DQL["Diffusion Q-Learning"]
        DiffusionCore --> BC["Behavior Cloning"]
    end
    
    subgraph Integration["Integration with CARLA"]
        DQL --> EasyCarlaEnv["CarlaEnv Class"]
        BC --> EasyCarlaEnv
    end
```

1. **Diffusion Q-Learning (DQL)**: Combines Q-learning with diffusion models for action generation. The diffusion model acts as the policy, while a Q-network evaluates the quality of actions. See [Diffusion Q-Learning](#3.1.1) for details.

2. **Behavior Cloning (BC)**: Uses diffusion models to clone expert driving behavior from demonstrations. The model is trained to reproduce the actions taken by experts in similar states. See [Behavior Cloning](#3.1.2) for details.

Sources: [example/agents/diffusion.py:19-182]()

---

# Page: Diffusion Q-Learning (DQL)

# Diffusion Q-Learning (DQL)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/agents/ql_diffusion.py](example/agents/ql_diffusion.py)
- [example/params_dql/actor_200.pth](example/params_dql/actor_200.pth)
- [example/params_dql/critic_200.pth](example/params_dql/critic_200.pth)

</details>



## Purpose and Scope

This document describes the Diffusion Q-Learning (DQL) implementation in the EasyCarla-RL repository. DQL is an advanced reinforcement learning algorithm that combines diffusion models with Q-learning for generating optimal driving actions. This document focuses on the core implementation, architecture, and usage of DQL within the framework. For information about other diffusion-based approaches like Behavior Cloning, see [Behavior Cloning (BC)](#3.1.2).

## Overview

Diffusion Q-Learning represents a novel approach to reinforcement learning by integrating diffusion models with traditional Q-learning. Unlike standard actor-critic methods, DQL uses a diffusion model as the policy (actor) component, enabling more complex and nuanced action distributions.

```mermaid
graph TD
    subgraph "DQL Architecture"
        state["State Input"]
        diffusion["Actor (Diffusion Model)"]
        critic["Critic (Dual Q-Networks)"]
        action["Action Output"]
        
        state --> diffusion
        state --> critic
        diffusion --> action
        action --> critic
    end
```

Sources: [example/agents/ql_diffusion.py:49-101]()

## Core Components

The DQL implementation consists of two primary components:

1. **Critic**: Dual Q-networks that estimate the value of state-action pairs
2. **Actor**: A diffusion model that generates actions conditioned on states

```mermaid
classDiagram
    class Diffusion_QL {
        +MLP model
        +Diffusion actor
        +Critic critic
        +Critic critic_target
        +EMA ema_model
        +train()
        +sample_action()
        +save_model()
        +load_model()
    }
    
    class Critic {
        +q1_model
        +q2_model
        +forward()
        +q1()
        +q_min()
    }
    
    class Diffusion {
        +forward()
        +sample()
        +loss()
    }
    
    Diffusion_QL --> Critic : contains
    Diffusion_QL --> Diffusion : contains as actor
```

Sources: [example/agents/ql_diffusion.py:17-47](), [example/agents/ql_diffusion.py:49-101]()

### Critic Implementation

The critic component implements dual Q-networks for more stable learning:

```mermaid
graph TD
    subgraph "Critic Architecture"
        input["State + Action Input"]
        
        subgraph "Q1 Network"
            q1_l1["Linear Layer"]
            q1_a1["Mish Activation"]
            q1_l2["Linear Layer"]
            q1_a2["Mish Activation"]
            q1_l3["Linear Layer"]
            q1_a3["Mish Activation"]
            q1_out["Output (Q1 Value)"]
            
            q1_l1 --> q1_a1
            q1_a1 --> q1_l2
            q1_l2 --> q1_a2
            q1_a2 --> q1_l3
            q1_l3 --> q1_a3
            q1_a3 --> q1_out
        end
        
        subgraph "Q2 Network"
            q2_l1["Linear Layer"]
            q2_a1["Mish Activation"]
            q2_l2["Linear Layer"]
            q2_a2["Mish Activation"]
            q2_l3["Linear Layer"]
            q2_a3["Mish Activation"]
            q2_out["Output (Q2 Value)"]
            
            q2_l1 --> q2_a1
            q2_a1 --> q2_l2
            q2_l2 --> q2_a2
            q2_a2 --> q2_l3
            q2_l3 --> q2_a3
            q2_a3 --> q2_out
        end
        
        input --> q1_l1
        input --> q2_l1
    end
```

The critic takes concatenated state-action pairs as input and outputs two Q-values. It uses the minimum of these values for a pessimistic estimate, improving stability during training.

Sources: [example/agents/ql_diffusion.py:17-47]()

## Training Process

The DQL training process combines behavior cloning with Q-learning in a unified framework:

```mermaid
flowchart TD
    start["Start Training Loop"]
    sample["Sample Batch from Replay Buffer"]
    
    subgraph "Critic Update"
        get_q["Get Current Q-Values"]
        get_next_action["Generate Next Actions with EMA Model"]
        get_target_q["Compute Target Q-Values"]
        compute_td["Compute TD Error"]
        update_critic["Update Critic"]
    end
    
    subgraph "Actor Update"
        bc_loss["Compute Behavior Cloning Loss"]
        new_action["Generate New Actions"]
        q_loss["Compute Q-Value Loss"]
        combine["Combine Losses"]
        update_actor["Update Actor"]
    end
    
    update_target["Update Target Networks"]
    
    start --> sample
    sample --> get_q
    get_q --> get_next_action
    get_next_action --> get_target_q
    get_target_q --> compute_td
    compute_td --> update_critic
    
    update_critic --> bc_loss
    bc_loss --> new_action
    new_action --> q_loss
    q_loss --> combine
    combine --> update_actor
    
    update_actor --> update_target
    update_target --> sample
```

The training process involves:

1. **Critic Training**: Learning to predict future returns using temporal difference learning
2. **Actor Training**: Combining behavior cloning loss with Q-learning to generate optimal actions
3. **Target Network Updates**: Using exponential moving average (EMA) for stable target values

Sources: [example/agents/ql_diffusion.py:107-185]()

### Key Loss Functions

DQL employs two main loss components:

1. **Critic Loss**: Mean squared error between current Q-values and target Q-values
2. **Actor Loss**: Combination of behavior cloning loss and Q-learning loss

| Loss Component | Formula | Implementation |
|----------------|---------|----------------|
| Critic Loss | MSE(Q₁, target_Q) + MSE(Q₂, target_Q) | [example/agents/ql_diffusion.py:131]() |
| BC Loss | Diffusion model reconstruction loss | [example/agents/ql_diffusion.py:140]() |
| Q Loss | -Q(s,a) / |Q(s,a)| | [example/agents/ql_diffusion.py:143-147]() |
| Actor Loss | BC Loss + η * Q Loss | [example/agents/ql_diffusion.py:148]() |

Sources: [example/agents/ql_diffusion.py:131-148]()

## Action Selection

When selecting actions for environment interaction, DQL uses a sophisticated sampling approach:

```mermaid
flowchart LR
    state["Input State"]
    repeat["Repeat State 50 Times"]
    sample["Sample 50 Actions\nfrom Diffusion Model"]
    q_value["Compute Q-Values\nfor Each Action"]
    select["Select Action via\nSoftmax Sampling"]
    output["Output Selected Action"]
    
    state --> repeat
    repeat --> sample
    sample --> q_value
    q_value --> select
    select --> output
```

This approach:
1. Generates multiple candidate actions from the diffusion model
2. Evaluates each action using the critic (Q-network)
3. Selects among these candidates with a probability proportional to their Q-values

Sources: [example/agents/ql_diffusion.py:187-194]()

## Key Parameters and Configuration

The DQL algorithm can be configured with various hyperparameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `discount` | Discount factor for future rewards | Configurable |
| `tau` | Soft update rate for target networks | Configurable |
| `max_q_backup` | Whether to use maximum Q-value for backup | False |
| `eta` | Weight for Q-learning component | 1.0 |
| `beta_schedule` | Noise schedule for diffusion model | 'linear' |
| `n_timesteps` | Number of diffusion steps | 100 |
| `ema_decay` | Decay rate for EMA model | 0.995 |
| `grad_norm` | Gradient clipping norm | 1.0 |

Sources: [example/agents/ql_diffusion.py:49-101]()

## Usage Example

To use the DQL agent in the EasyCarla environment, follow this typical workflow:

1. **Initialization**:
   ```python
   agent = Diffusion_QL(
       state_dim=obs_dim,
       action_dim=action_dim,
       max_action=max_action,
       device=device,
       discount=0.99,
       tau=0.005,
       # other parameters as needed
   )
   ```

2. **Training**:
   ```python
   for epoch in range(num_epochs):
       # Collect data from environment
       # Store transitions in replay buffer
       
       # Train the agent
       metrics = agent.train(replay_buffer, iterations=1000, batch_size=256)
   ```

3. **Evaluation**:
   ```python
   state = env.reset()
   while not done:
       action = agent.sample_action(state)
       next_state, reward, done, info = env.step(action)
       state = next_state
   ```

4. **Model Saving/Loading**:
   ```python
   # Save model
   agent.save_model(directory_path)
   
   # Load model
   agent.load_model(directory_path)
   ```

Sources: [example/agents/ql_diffusion.py:187-211]()

## Integration with EasyCarla

DQL integrates with the EasyCarla environment through the standard OpenAI Gym interface:

```mermaid
graph TD
    subgraph "Integration Flow"
        env["CarlaEnv\n(Gym Environment)"]
        agent["Diffusion_QL Agent"]
        buffer["Replay Buffer"]
        
        env -->|"states,\nrewards"| agent
        agent -->|"actions"| env
        env -->|"transitions\n(s,a,r,s',done)"| buffer
        buffer -->|"batches"| agent
    end
```

The agent receives observations from the environment, selects actions using its diffusion policy, and learns from the collected experience stored in a replay buffer.

Sources: [example/agents/ql_diffusion.py:107-185](), [example/agents/ql_diffusion.py:187-194]()

## Technical Considerations

When using DQL, consider the following technical aspects:

1. **Computation Requirements**: The diffusion model sampling process is computationally intensive, especially with many diffusion steps.

2. **Stability Techniques**:
   - Dual Q-networks for pessimistic value estimation
   - Target networks updated via EMA for stability
   - Gradient clipping to prevent exploding gradients
   - Learning rate decay scheduling for convergence

3. **Hyperparameter Sensitivity**: The performance can be sensitive to parameters like `eta` (balancing BC and Q-learning), diffusion steps, and EMA decay rate.

Sources: [example/agents/ql_diffusion.py:49-101](), [example/agents/ql_diffusion.py:102-106](), [example/agents/ql_diffusion.py:157-163]()

---

# Page: Behavior Cloning (BC)

# Behavior Cloning (BC)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/agents/bc_diffusion.py](example/agents/bc_diffusion.py)

</details>



## Purpose and Scope

This page documents the Behavior Cloning (BC) implementation within the EasyCarla-RL framework. The implementation uses diffusion models for imitating expert driving behaviors. For information about reinforcement learning approaches with diffusion models, see [Diffusion Q-Learning (DQL)](#3.1.1).

## Introduction to Behavior Cloning

Behavior Cloning is an imitation learning technique where an agent learns to mimic expert demonstrations without requiring a reward function. Unlike DQL, which learns through exploration and exploitation based on rewards, BC directly learns a mapping from states to actions by supervised learning from expert trajectories.

The implementation in EasyCarla-RL uses diffusion models, a class of generative models that gradually add and then remove noise from data, to model the distribution of expert actions conditioned on states.

Sources: [example/agents/bc_diffusion.py:1-78]()

## System Architecture

```mermaid
graph TD
    subgraph "Diffusion_BC"
        init["__init__()"]
        train["train()"]
        sample["sample_action()"]
        save["save_model()"]
        load["load_model()"]
    end
    
    subgraph "Components"
        mlp["MLP Model"]
        diff["Diffusion Model"]
        opt["Adam Optimizer"]
    end
    
    subgraph "External"
        buffer["Replay Buffer"]
        env["CarlaEnv"]
    end
    
    init --> mlp
    init --> diff
    init --> opt
    
    buffer --> train
    train --> diff
    env --> sample
    sample --> diff
    
    style Diffusion_BC stroke-width:2px
```

The Diffusion BC agent is encapsulated in the `Diffusion_BC` class, which initializes an MLP model, a diffusion model for action generation, and an optimizer for training. It interacts with the EasyCarla environment by sampling actions based on observed states and learns from a replay buffer containing expert demonstrations.

Sources: [example/agents/bc_diffusion.py:15-77]()

## Implementation Details

### Class Structure

The `Diffusion_BC` class has the following core components:

```mermaid
classDiagram
    class Diffusion_BC {
        +model: MLP
        +actor: Diffusion
        +actor_optimizer: Adam
        +max_action: float
        +action_dim: int
        +discount: float
        +tau: float
        +device: string
        +__init__(state_dim, action_dim, max_action, device, discount, tau, beta_schedule, n_timesteps, lr)
        +train(replay_buffer, iterations, batch_size, log_writer)
        +sample_action(state)
        +save_model(dir, id)
        +load_model(dir, id)
    }
```

Sources: [example/agents/bc_diffusion.py:15-77]()

### Initialization Parameters

The Diffusion BC model is initialized with several parameters that configure its behavior:

| Parameter | Type | Description |
|-----------|------|-------------|
| `state_dim` | int | Dimension of the state space |
| `action_dim` | int | Dimension of the action space |
| `max_action` | float | Maximum value of actions (for scaling) |
| `device` | str | Device to run computations on (CPU/GPU) |
| `discount` | float | Discount factor for future rewards |
| `tau` | float | Target network update rate |
| `beta_schedule` | str | Schedule for noise addition in diffusion (default: 'linear') |
| `n_timesteps` | int | Number of timesteps in diffusion process (default: 100) |
| `lr` | float | Learning rate for optimizer (default: 2e-4) |

Sources: [example/agents/bc_diffusion.py:16-27]()

### Training Process

The training process follows these steps:

1. Sample batch of state-action pairs from the replay buffer
2. Calculate loss using the diffusion model
3. Perform gradient descent update
4. Track metrics for monitoring

```mermaid
sequenceDiagram
    participant RB as "Replay Buffer"
    participant Agent as "Diffusion_BC"
    participant Actor as "Diffusion Actor"
    participant Opt as "Optimizer"
    
    Agent->>RB: sample(batch_size)
    RB-->>Agent: state, action, next_state, reward, not_done
    Agent->>Actor: loss(action, state)
    Actor-->>Agent: loss
    Agent->>Opt: zero_grad()
    Agent->>Opt: loss.backward()
    Agent->>Opt: step()
    Agent->>Agent: Update metrics
```

The training method returns metrics including the behavior cloning loss for monitoring training progress.

Sources: [example/agents/bc_diffusion.py:40-58]()

### Action Sampling

The action sampling process:

1. Convert state to PyTorch tensor and send to device
2. Use the diffusion model to sample an action conditioned on the state
3. Convert the sampled action back to numpy array for environment interaction

```mermaid
flowchart LR
    state["State from Environment"] --> convert["Convert to Tensor"]
    convert --> diffusion["Diffusion.sample()"]
    diffusion --> numpy["Convert to Numpy"]
    numpy --> action["Action to Environment"]
```

Sources: [example/agents/bc_diffusion.py:60-64]()

### Model Persistence

The class provides methods to save and load the trained model:

- `save_model(dir, id=None)`: Saves the actor model to a specified directory, optionally with an ID
- `load_model(dir, id=None)`: Loads the actor model from a specified directory, optionally with an ID

Sources: [example/agents/bc_diffusion.py:66-76]()

## Diffusion Model for Behavior Cloning

The core of the BC implementation is the diffusion model, which is initialized as follows:

```mermaid
flowchart LR
    subgraph "Diffusion_BC.__init__()"
        create_mlp["Create MLP model"]
        create_diff["Create Diffusion model"]
        create_opt["Create optimizer"]
    end
    
    create_mlp --> model["self.model"]
    model --> create_diff
    create_diff --> actor["self.actor"]
    actor --> create_opt
    create_opt --> optimizer["self.actor_optimizer"]
```

The MLP model serves as the backbone network for the diffusion process, handling the denoising step predictions. The diffusion model itself implements the noise addition and removal process that enables sampling actions from a learned distribution.

Sources: [example/agents/bc_diffusion.py:27-32]()

## Usage Example

Here's how you would typically use the Diffusion BC agent within the EasyCarla environment:

1. Initialize the agent with appropriate parameters
2. Load a dataset of expert demonstrations into a replay buffer
3. Train the agent using the replay buffer
4. Deploy the trained agent for inference

```mermaid
flowchart TD
    init["Initialize Diffusion_BC"] --> load["Load Expert Data to Replay Buffer"]
    load --> train["Train: agent.train(replay_buffer, iterations)"]
    train --> save["Save Model: agent.save_model(directory)"]
    save --> deploy["Deploy for Inference"]
    deploy --> state["Receive State from Environment"]
    state --> action["Sample Action: agent.sample_action(state)"]
    action --> env["Execute Action in Environment"]
    env --> state
```

Sources: [example/agents/bc_diffusion.py:40-58](), [example/agents/bc_diffusion.py:60-64]()

## Integration with EasyCarla Environment

The Diffusion BC agent is designed to work with the EasyCarla environment by:

1. Consuming observations from the environment via the `sample_action` method
2. Producing actions that can be directly fed back to the environment
3. Learning from expert demonstrations collected from the environment

When deployed, the agent performs inference by sampling actions from the learned diffusion model, which approximates the expert's policy.

Sources: [example/agents/bc_diffusion.py:60-64]()

## Comparison with DQL

Unlike the DQL implementation (see [DQL](#3.1.1)), Behavior Cloning:

1. Doesn't require a reward function or a critic network
2. Learns directly from expert demonstrations rather than through environment interaction
3. Doesn't optimize for long-term rewards
4. Is typically simpler to train but may suffer from distribution shift when the agent encounters states not seen in the training data

The implementation in EasyCarla-RL uses the same diffusion model architecture for both approaches, but with different training objectives and procedures.

Sources: [example/agents/bc_diffusion.py:1-78]()

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/agents/diffusion.py](example/agents/diffusion.py)
- [example/agents/model.py](example/agents/model.py)

</details>



This page documents the neural network architecture used in the reinforcement learning agents of EasyCarla-RL. It focuses on the Diffusion model and its underlying MLP (Multi-Layer Perceptron) network, which are core components of the diffusion-based reinforcement learning approaches. For information about specific implementations using these architectures, see [Diffusion Q-Learning (DQL)](#3.1.1) and [Behavior Cloning (BC)](#3.1.2).

## Architecture Overview

The model architecture in EasyCarla-RL centers around diffusion models, which are generative models that learn to gradually denoise data. In reinforcement learning, these models learn policies that map states to actions through a controlled noise addition and removal process.

### High-Level Architecture Diagram

```mermaid
graph TD
    subgraph "DiffusionModel"
        MLPModel["MLP Model"]
        forward["Forward Process (q_sample)"]
        reverse["Reverse Process (p_sample)"]
        loss["Loss Computation"]
    end
    
    stateInput["State Input"] --> MLPModel
    actionInput["Action Input"] --> forward
    noiseInput["Noise"] --> forward
    forward --> noisyAction["Noisy Action"]
    noisyAction --> MLPModel
    timeInput["Timestep"] --> MLPModel
    MLPModel --> predictedValue["Predicted Noise/Action"]
    predictedValue --> loss
    noiseInput --> loss
    actionInput --> loss
    loss --> trainingUpdate["Training Update"]
    
    stateInput2["State Input"] --> reverse
    noiseInput2["Random Noise"] --> reverse
    reverse -- "Uses" --> MLPModel
    MLPModel -- "Prediction" --> reverse
    reverse --> cleanAction["Clean Action"]
```

Sources: [example/agents/diffusion.py:19-182](), [example/agents/model.py:12-48]()

## MLP Model

The MLP model serves as the core neural network component of the diffusion system, mapping states, noisy actions, and timesteps to either clean actions or noise predictions.

### MLP Model Components Table

| Component | Description | Implementation |
|-----------|-------------|----------------|
| Time Embedding Layer | Converts timesteps into sinusoidal position embeddings | [example/agents/model.py:25-30]() |
| Mid Layer | Three linear layers with Mish activation | [example/agents/model.py:33-38]() |
| Final Layer | Linear layer producing action output | [example/agents/model.py:40]() |

### MLP Architecture Diagram

```mermaid
graph TD
    noisyActionInput["Noisy Action Input"] --> concat["Concatenation"]
    timestepInput["Timestep Input"] --> timeEmb["Time Embedding Layer"]
    stateInput["State Input"] --> concat
    
    subgraph "MLPModel"
        timeEmb --> concat
        concat --> midLayer["Mid Layer (3x Linear + Mish)"]
        midLayer --> finalLayer["Final Layer"]
        finalLayer --> output["Action or Noise"]
    end
```

Sources: [example/agents/model.py:12-48]()

### Implementation Details

The MLP model takes three inputs:
- **Noisy action**: The action with added noise at a particular timestep
- **Time**: The diffusion process timestep
- **State**: The current environment state

These inputs are processed through:

1. **Time Embedding Layer**: Uses sinusoidal embeddings to represent the timestep
   ```python
   self.time_mlp = nn.Sequential(
       SinusoidalPosEmb(t_dim),
       nn.Linear(t_dim, t_dim * 2),
       nn.Mish(),
       nn.Linear(t_dim * 2, t_dim),
   )
   ```

2. **Mid Layer**: Neural network backbone with three fully-connected layers
   ```python
   self.mid_layer = nn.Sequential(nn.Linear(input_dim, 256),
                                 nn.Mish(),
                                 nn.Linear(256, 256),
                                 nn.Mish(),
                                 nn.Linear(256, 256),
                                 nn.Mish())
   ```

3. **Final Layer**: Outputs either predicted noise or clean action
   ```python
   self.final_layer = nn.Linear(256, action_dim)
   ```

Sources: [example/agents/model.py:12-48]()

## Diffusion Model

The `Diffusion` class implements the diffusion process used to generate actions in a controlled way by progressively removing noise.

### Diffusion Process Diagram

```mermaid
graph LR
    subgraph "ForwardProcess"
        cleanAction["Clean Action"] -->|"t=0"| addNoise1["Add Noise (t=1)"]
        addNoise1 -->|"t=1"| addNoise2["Add Noise (t=2)"]
        addNoise2 -->|"t=2"| addNoise3["..."]
        addNoise3 -->|"t=N-1"| addNoiseN["Add Noise (t=N)"]
        addNoiseN -->|"t=N"| pureNoise["Pure Noise"]
    end
    
    subgraph "ReverseProcess"
        pureNoise2["Pure Noise"] -->|"t=N"| removeNoise1["Remove Noise (t=N)"]
        removeNoise1 -->|"t=N-1"| removeNoise2["Remove Noise (t=N-1)"]
        removeNoise2 -->|"t=N-2"| removeNoise3["..."]
        removeNoise3 -->|"t=1"| removeNoiseN["Remove Noise (t=1)"]
        removeNoiseN -->|"t=0"| cleanAction2["Clean Action"]
    end
```

Sources: [example/agents/diffusion.py:72-146](), [example/agents/diffusion.py:148-179]()

### Noise Scheduling

The diffusion process uses different beta schedules to control the noise addition process:

```mermaid
graph TD
    subgraph "BetaSchedules"
        linearSchedule["Linear Schedule"] --> betaValues1["Beta Values"]
        cosineSchedule["Cosine Schedule"] --> betaValues2["Beta Values"]
        vpSchedule["VP Schedule"] --> betaValues3["Beta Values"]
    end
    
    betaValues1 --> diffusionProcess1["Diffusion Process"]
    betaValues2 --> diffusionProcess2["Diffusion Process"]
    betaValues3 --> diffusionProcess3["Diffusion Process"]
```

Sources: [example/agents/diffusion.py:30-35]()

### Training and Inference Processes

#### Training

```mermaid
graph TD
    subgraph "DiffusionTraining"
        stateInput["State"] --> mlpModel["MLP Model"]
        cleanAction["Clean Action"] --> forwardProcess["Forward Process (q_sample)"]
        randomNoise["Random Noise"] --> forwardProcess
        forwardProcess --> noisyAction["Noisy Action"]
        noisyAction --> mlpModel
        randomTimestep["Random Timestep"] --> mlpModel
        mlpModel --> predictedValue["Predicted Noise/Action"]
        predictedValue --> lossComputation["Loss Computation"]
        targetValue["Target (Noise or Clean Action)"] --> lossComputation
        lossComputation --> modelUpdate["Model Update"]
    end
```

Sources: [example/agents/diffusion.py:148-179]()

#### Inference

```mermaid
graph TD
    subgraph "DiffusionInference"
        stateInput["State"] --> sampleProcess["p_sample_loop"]
        randomNoise["Random Noise"] --> sampleProcess
        sampleProcess --> cleanAction["Clean Action"]
    end
```

Sources: [example/agents/diffusion.py:72-146]()

## Implementation Details

### Forward Process (q_sample)

The forward process adds noise to clean actions according to a schedule:

```python
def q_sample(self, x_start, t, noise=None):
    if noise is None:
        noise = torch.randn_like(x_start)

    sample = (
            extract(self.sqrt_alphas_cumprod, t, x_start.shape) * x_start +
            extract(self.sqrt_one_minus_alphas_cumprod, t, x_start.shape) * noise
    )

    return sample
```

Sources: [example/agents/diffusion.py:149-158]()

### Reverse Process (p_sample)

The reverse process gradually removes noise from noisy actions:

```python
def p_sample(self, x, t, s):
    b, *_, device = *x.shape, x.device
    model_mean, _, model_log_variance = self.p_mean_variance(x=x, t=t, s=s)
    noise = torch.randn_like(x)
    # no noise when t == 0
    nonzero_mask = (1 - (t == 0).float()).reshape(b, *((1,) * (len(x.shape) - 1)))
    return model_mean + nonzero_mask * (0.5 * model_log_variance).exp() * noise
```

Sources: [example/agents/diffusion.py:107-113]()

### Parameter Initialization

The diffusion model initializes numerous parameters to control the noise addition and removal process:

```python
# calculations for diffusion q(x_t | x_{t-1}) and others
self.register_buffer('sqrt_alphas_cumprod', torch.sqrt(alphas_cumprod))
self.register_buffer('sqrt_one_minus_alphas_cumprod', torch.sqrt(1. - alphas_cumprod))
self.register_buffer('log_one_minus_alphas_cumprod', torch.log(1. - alphas_cumprod))
self.register_buffer('sqrt_recip_alphas_cumprod', torch.sqrt(1. / alphas_cumprod))
self.register_buffer('sqrt_recipm1_alphas_cumprod', torch.sqrt(1. / alphas_cumprod - 1))
```

Sources: [example/agents/diffusion.py:50-54]()

## Integration with Reinforcement Learning

The model architecture integrates with reinforcement learning in two primary ways:

### In Diffusion Q-Learning (DQL)

The diffusion model generates actions that maximize expected Q-values. The model is trained to predict either:
- The noise added to optimal actions (when `predict_epsilon=True`)
- The optimal actions directly (when `predict_epsilon=False`)

Sources: [example/agents/diffusion.py:73-84](), [example/agents/diffusion.py:169-172]()

### In Behavior Cloning (BC)

The diffusion model mimics expert behavior by learning to generate actions similar to those in expert demonstrations.

## Training Configuration

The diffusion model accepts several configuration parameters that affect its behavior:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `beta_schedule` | Noise schedule type (linear, cosine, vp) | 'linear' |
| `n_timesteps` | Number of diffusion steps | 100 |
| `loss_type` | Loss function type | 'l2' |
| `clip_denoised` | Whether to clip denoised values to action range | True |
| `predict_epsilon` | Whether to predict noise (True) or clean action (False) | True |

Sources: [example/agents/diffusion.py:20-22]()

## Model Usage

After training, the diffusion model is used to generate actions by:

1. Starting with random noise
2. Iteratively denoising through the reverse process
3. Generating a final clean action bounded by the action space limits

The primary inference method is `sample()`:

```python
def sample(self, state, *args, **kwargs):
    batch_size = state.shape[0]
    shape = (batch_size, self.action_dim)
    action = self.p_sample_loop(state, shape, *args, **kwargs)
    return action.clamp_(-self.max_action, self.max_action)
```

Sources: [example/agents/diffusion.py:141-145]()

For detailed implementation of specific approaches using this architecture, see [Diffusion Q-Learning (DQL)](#3.1.1) and [Behavior Cloning (BC)](#3.1.2).

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/utils/__init__.py](example/utils/__init__.py)

</details>



## Purpose and Overview

The Utilities module in the EasyCarla-RL repository provides essential support functions and helper classes that facilitate the implementation, training, and evaluation of reinforcement learning agents in CARLA environments. These utilities abstract away common operations, allowing agent implementations to focus on core algorithms rather than boilerplate functionality.

The utilities in this repository are organized into three primary categories:

1. Data Handling - Tools for processing and managing training data
2. Logging and Monitoring - Functions for tracking experiment progress
3. PyTorch Utilities - Helpers for neural network operations

For specific implementation details beyond this overview, refer to the actual utility code files in the `example/utils/` directory.

## System Architecture

The utilities operate as support modules for the agent implementations. They don't directly interface with the CARLA environment but instead provide services to the reinforcement learning agents. This separation of concerns enables more modular and maintainable code.

### Utility Integration

```mermaid
graph TD
    subgraph "Environment"
        carla_env["CarlaEnv"]
    end
    
    subgraph "Agent Implementations"
        dql["Diffusion Q-Learning"]
        bc["Behavior Cloning"]
    end
    
    subgraph "Utilities"
        data_sampler["Data Sampler"]
        logger["Logger"]
        pytorch_util["PyTorch Utilities"]
    end
    
    carla_env <--> dql
    carla_env <--> bc
    
    data_sampler --> dql
    data_sampler --> bc
    logger --> dql
    logger --> bc
    pytorch_util --> dql
    pytorch_util --> bc
```

Sources: Based on the repository architecture diagrams

## Data Handling Utilities

The Data Handling utilities focus on managing the data used for training reinforcement learning agents. This module abstracts the complexities of data collection, processing, and preparation for training.

Key responsibilities include:
- Collecting observation and reward data from environment interactions
- Implementing experience replay mechanisms
- Processing and normalizing data for neural network training
- Managing data batching operations

### Data Flow

```mermaid
flowchart LR
    subgraph "Environment Data"
        observations["Observations"]
        actions["Actions"]
        rewards["Rewards"]
    end
    
    subgraph "Data Utilities"
        collector["Data Collector"]
        buffer["Replay Buffer"]
        processor["Data Processor"]
        batcher["Batch Generator"]
    end
    
    subgraph "Agent"
        trainer["Training Loop"]
        network["Neural Networks"]
    end
    
    observations --> collector
    actions --> collector
    rewards --> collector
    
    collector --> buffer
    buffer --> processor
    processor --> batcher
    batcher --> trainer
    trainer --> network
```

Sources: Inferred from repository architecture diagrams and common RL patterns

## Logging and Monitoring Utilities

The Logging and Monitoring utilities provide mechanisms to track experiment progress, record performance metrics, and save model checkpoints. These tools are essential for understanding how agents are performing during training and evaluation.

Core functionality includes:
- Recording training metrics (rewards, losses, step counts)
- Tracking environment interactions
- Saving model checkpoints
- Generating performance reports

### Logging System

```mermaid
flowchart TD
    subgraph "Agent Training"
        train_step["Training Step"]
        eval_step["Evaluation Step"]
    end
    
    subgraph "Logging Utilities"
        metric_tracker["Metric Tracker"]
        checkpoint["Checkpoint Manager"]
        visualizer["Performance Visualizer"]
    end
    
    train_step -- "losses, gradients" --> metric_tracker
    eval_step -- "rewards, success rate" --> metric_tracker
    
    metric_tracker --> checkpoint
    metric_tracker --> visualizer
    
    checkpoint -- "save model" --> model_storage["Model Storage"]
    visualizer -- "generate charts" --> report["Training Reports"]
```

Sources: Inferred from repository architecture diagrams and common RL monitoring patterns

## PyTorch Utilities

The PyTorch Utilities provide specialized helper functions for working with PyTorch models in the context of reinforcement learning. These utilities simplify common neural network operations and model management tasks.

Key functionalities include:
- Neural network initialization and configuration
- Optimization utilities (gradient clipping, learning rate scheduling)
- Model saving and loading
- Device management (CPU/GPU)
- Common tensor operations

### PyTorch Utility Integration

```mermaid
flowchart LR
    subgraph "Agent Implementation"
        model_def["Model Definition"]
        training["Training Loop"]
        inference["Inference"]
    end
    
    subgraph "PyTorch Utilities"
        init["Initialization Utilities"]
        optim["Optimization Utilities"]
        device["Device Management"]
        io["Model I/O"]
    end
    
    model_def <--> init
    training <--> optim
    inference <--> device
    model_def <--> io
    training <--> io
```

Sources: Inferred from repository architecture diagrams and common PyTorch utility patterns

## Agent-Utility Interaction

The following diagram illustrates how the different utility categories interact with the agent implementations during the reinforcement learning process:

```mermaid
flowchart TB
    subgraph "Environment"
        env["CarlaEnv"]
    end
    
    subgraph "Agent"
        subgraph "Training Process"
            collect["Collect Experience"]
            update["Update Policy"]
            evaluate["Evaluate Performance"]
        end
        
        subgraph "Model Components"
            policy["Policy Network"]
            value["Value Network"]
        end
    end
    
    subgraph "Utilities"
        data_utils["Data Handling"]
        log_utils["Logging & Monitoring"]
        pytorch_utils["PyTorch Utilities"]
    end
    
    env <--> collect
    collect --> data_utils
    data_utils --> update
    update --> policy
    update --> value
    
    policy <--> pytorch_utils
    value <--> pytorch_utils
    
    update --> log_utils
    evaluate --> log_utils
    
    policy --> evaluate
    evaluate --> env
```

Sources: Based on repository architecture diagrams and common RL training workflows

## Summary

The Utilities module provides critical infrastructure that supports the implementation of reinforcement learning agents in the EasyCarla environment. By abstracting common operations related to data management, logging, and neural network operations, these utilities allow researchers and developers to focus on the core learning algorithms and agent designs.

Each utility category plays a specific role in the overall system:
- Data Handling utilities manage the flow of information from the environment to the learning algorithms
- Logging and Monitoring utilities track progress and performance
- PyTorch Utilities simplify neural network operations

Together, these components create a flexible and maintainable framework for reinforcement learning experimentation in autonomous driving environments.

---

# Page: Data Handling

# Data Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/utils/data_sampler.py](example/utils/data_sampler.py)

</details>



This page documents the data handling mechanisms in the EasyCarla-RL repository, focusing on how data is sampled, processed, and utilized during reinforcement learning training. The data handling system primarily provides utilities for efficiently working with trajectory data collected from the CARLA environment.

For information about how this data is used in specific agent implementations, see [Example Agents](#3) and for logging and visualization of data, refer to [Logging and Monitoring](#4.2).

## Overview of Data Handling

The data handling subsystem in EasyCarla-RL provides efficient mechanisms for processing and sampling trajectory data for reinforcement learning algorithms. It serves as a bridge between the raw environment interactions and the learning algorithms.

```mermaid
graph TD
    subgraph "Data Flow in EasyCarla-RL"
        CarlaEnv["CarlaEnv"] --> TrajectoryData["Trajectory Data"]
        TrajectoryData --> DataSampler["Data_Sampler"]
        DataSampler --> BatchData["Batch Data"]
        BatchData --> Agents["RL Agents (DQL/BC)"]
        Agents --> PolicyUpdates["Policy Updates"]
        PolicyUpdates --> CarlaEnv
    end
```

Sources: [example/utils/data_sampler.py]()

## The Data_Sampler Class

The core component of the data handling system is the `Data_Sampler` class, which manages trajectory data and provides batches for training reinforcement learning algorithms.

```mermaid
classDiagram
    class Data_Sampler {
        +state: Tensor
        +action: Tensor
        +next_state: Tensor
        +reward: Tensor
        +not_done: Tensor
        +size: int
        +state_dim: int
        +action_dim: int
        +device: string
        +__init__(data, device, reward_tune)
        +sample(batch_size)
    }
```

### Initialization and Data Structure

The `Data_Sampler` processes raw trajectory data into PyTorch tensors for efficient batch sampling during training. When initialized, it takes the following parameters:

- `data`: A dictionary containing trajectory data with keys:
  - `observations`: State observations
  - `actions`: Agent actions
  - `next_observations`: Resulting states
  - `rewards`: Rewards received
  - `dones`: Terminal state flags
- `device`: Target device (CPU/GPU) for tensor operations
- `reward_tune`: Strategy for reward processing (default: 'no')

Sources: [example/utils/data_sampler.py:7-19]()

### Data Processing

During initialization, `Data_Sampler` performs the following data processing steps:

1. Converts NumPy arrays to PyTorch tensors
2. Reshapes tensors as needed
3. Computes dataset size and dimensions
4. Processes rewards according to the specified tuning strategy

Sources: [example/utils/data_sampler.py:8-32]()

### Reward Tuning Options

The `Data_Sampler` supports various reward tuning strategies to optimize learning for different algorithms and environments:

| Strategy | Description | Implementation |
|----------|-------------|----------------|
| `'normalize'` | Standard normalization (zero mean, unit variance) | [example/utils/data_sampler.py:21-22]() |
| `'iql_antmaze'` | Reward adjustment for IQL in Antmaze environment | [example/utils/data_sampler.py:23-24]() |
| `'iql_locomotion'` | Specialized normalization for IQL in locomotion tasks | [example/utils/data_sampler.py:25-26]() |
| `'cql_antmaze'` | Reward scaling for CQL in Antmaze environment | [example/utils/data_sampler.py:27-28]() |
| `'antmaze'` | General reward scaling for Antmaze environment | [example/utils/data_sampler.py:29-30]() |
| `'no'` (default) | No reward tuning | Not explicitly listed |

Sources: [example/utils/data_sampler.py:20-32]()

### Batch Sampling

The `sample` method randomly selects a batch of transitions from the dataset:

```mermaid
flowchart LR
    subgraph "Batch Sampling Process"
        Start["sample(batch_size)"] --> RandomIndices["Generate random indices"]
        RandomIndices --> GatherData["Gather data using indices"]
        GatherData --> MoveToDevice["Move tensors to target device"]
        MoveToDevice --> Return["Return batch tuple"]
    end
```

The method returns a tuple containing:
- States
- Actions
- Next states
- Rewards
- Not-done flags

All returned tensors are moved to the specified device (CPU or GPU) for efficient processing.

Sources: [example/utils/data_sampler.py:34-42]()

## IQL Reward Normalization

For the Implicit Q-Learning (IQL) algorithm, a specialized normalization function `iql_normalize` is provided:

```mermaid
flowchart TD
    subgraph "IQL Reward Normalization"
        Start["iql_normalize(reward, not_done)"] --> ComputeReturns["Compute episode returns"]
        ComputeReturns --> FindMinMax["Find min/max returns"]
        FindMinMax --> Normalize["Normalize rewards by range"]
        Normalize --> Scale["Scale by 1000"]
        Scale --> Return["Return normalized rewards"]
    end
```

This function:
1. Computes the total return for each trajectory
2. Normalizes rewards based on the range of returns across all trajectories
3. Scales normalized rewards by a factor of 1000

This approach creates a consistent reward scale for IQL training, particularly in locomotion tasks.

Sources: [example/utils/data_sampler.py:44-55]()

## Integration with Training Algorithms

The `Data_Sampler` is used by various RL algorithms in the EasyCarla-RL codebase to efficiently sample training data. The integration follows this typical pattern:

```mermaid
flowchart LR
    subgraph "Training Loop Integration"
        Data["Trajectory Data"] --> CreateSampler["Create Data_Sampler instance"]
        CreateSampler --> TrainingLoop["Training Loop"]
        TrainingLoop --> SampleBatch["Sample batch"]
        SampleBatch --> UpdatePolicy["Update policy"]
        UpdatePolicy --> TrainingLoop
    end
```

During training, algorithms repeatedly call the `sample` method to get random batches of transitions, which are then used to update the policy or value function.

Sources: [example/utils/data_sampler.py:34-42]()

## Summary

The data handling subsystem in EasyCarla-RL, primarily implemented through the `Data_Sampler` class, provides an efficient interface for processing and sampling trajectory data during reinforcement learning training. It supports various reward tuning strategies to optimize learning for different algorithms and environments, and integrates seamlessly with the training loop of RL algorithms.

---

# Page: Logging and Monitoring

# Logging and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/utils/logger.py](example/utils/logger.py)
- [example/utils/utils.py](example/utils/utils.py)

</details>



This page documents the logging and monitoring systems available in the EasyCarla-RL repository. These systems allow users to track experiment progress, save model parameters, record metrics, and visualize real-time information during training and evaluation of reinforcement learning agents.

## Overview

The EasyCarla-RL repository provides two main utilities for logging and monitoring:

1. **Logger** - A comprehensive logging system for tracking experiments, recording metrics, and saving model checkpoints
2. **Progress** - A customizable progress bar for real-time monitoring of training and evaluation

These utilities help organize experiment outputs, track agent performance, and provide insights into the training process.

```mermaid
flowchart TD
    subgraph "Logging and Monitoring System"
        logger["Logger Class"]
        progress["Progress Class"]
        early_stopping["EarlyStopping Class"]
    end
    
    subgraph "Core Components"
        tabular["Tabular Data Recording"]
        text["Text Logging"]
        snapshot["Model Checkpointing"]
        progress_tracking["Progress Tracking"]
        stopping["Early Stopping"]
    end
    
    subgraph "Output"
        csv["CSV Files"]
        log_files["Log Files"]
        model_files["Model Files (.pkl)"]
        console["Console Output"]
    end
    
    logger --> tabular
    logger --> text
    logger --> snapshot
    progress --> progress_tracking
    early_stopping --> stopping
    
    tabular --> csv
    text --> log_files
    snapshot --> model_files
    progress_tracking --> console
    text --> console
```

Sources: [example/utils/logger.py:1-493](), [example/utils/utils.py:1-184]()

## Logger System

The Logger system is the primary utility for tracking experiments. It's based on rllab's logger and provides a comprehensive set of features for recording various types of information during experiments.

### Logger Architecture

```mermaid
classDiagram
    class Logger {
        -_prefixes: list
        -_tabular_prefixes: list
        -_tabular: list
        -_text_outputs: list
        -_tabular_outputs: list
        -_snapshot_dir: str
        -_snapshot_mode: str
        -_snapshot_gap: int
        +log(s, with_prefix, with_timestamp)
        +record_tabular(key, val)
        +dump_tabular()
        +save_itr_params(itr, params)
        +add_text_output(file_name)
        +add_tabular_output(file_name)
        +set_snapshot_dir(dir_name)
        +set_snapshot_mode(mode)
    }
    
    class TerminalTablePrinter {
        -headers: list
        -tabulars: list
        +print_tabular(new_tabular)
        +refresh()
    }
    
    Logger --> TerminalTablePrinter: uses
```

Sources: [example/utils/logger.py:257-492]()

The Logger is implemented as a singleton object, meaning there is only one Logger instance throughout the application. This is accessible via the `logger` variable exported at the end of the `logger.py` file.

### Key Features

1. **Text Logging**: Log textual information with timestamps and prefixes
2. **Tabular Data**: Record metrics in tabular format, which can be output to CSV files
3. **Model Checkpointing**: Save model parameters at different iterations
4. **Experiment Organization**: Create and manage experiment directories with unique names
5. **Statistics Utilities**: Compute and record statistics on data

Sources: [example/utils/logger.py:345-359](), [example/utils/logger.py:361-362](), [example/utils/logger.py:467-489](), [example/utils/logger.py:66-93](), [example/utils/logger.py:163-207]()

## Setting Up Logging

To set up logging for an experiment, you need to configure the logger using the `setup_logger` function:

```mermaid
flowchart TD
    setup_logger["setup_logger()"]
    create_log_dir["create_log_dir()"]
    create_exp_name["create_exp_name()"]
    
    setup_logger --> create_log_dir
    create_log_dir --> create_exp_name
    
    setup_logger --> variant_log["Log Variant Data"]
    setup_logger --> text_output["Add Text Output"]
    setup_logger --> tabular_output["Add Tabular Output"]
    setup_logger --> snapshot_config["Configure Snapshots"]
    
    subgraph "Output Files"
        debug_log["debug.log"]
        variant_json["variant.json"]
        progress_csv["progress.csv"]
        model_files["Model Checkpoints"]
    end
    
    variant_log --> variant_json
    text_output --> debug_log
    tabular_output --> progress_csv
    snapshot_config --> model_files
```

The `setup_logger` function performs the following steps:

1. Creates a unique log directory for the experiment (if one is not provided)
2. Saves experiment variant information (hyperparameters, configuration)
3. Sets up text and tabular outputs
4. Configures model checkpointing

Sources: [example/utils/logger.py:96-160]()

### Example Usage

Using the logger typically follows this pattern:

1. Set up the logger at the start of the experiment
2. Use `log()` for textual information
3. Use `record_tabular()` to record metrics
4. Call `dump_tabular()` at the end of each iteration to write metrics to output files
5. Use `save_itr_params()` to save model parameters at specific iterations

## Progress Tracking

The `Progress` class provides a customizable progress bar for real-time monitoring of training and evaluation. It's designed to provide visual feedback on experiment progress, including iteration speed and custom metrics.

```mermaid
classDiagram
    class Progress {
        -total: int
        -name: str
        -ncol: int
        -max_length: int
        -_step: int
        +update(description, n)
        +resume()
        +pause()
        +set_description(params)
        +stamp()
        +close()
    }
    
    class Silent {
        +__getattr__(attr)
    }
```

Sources: [example/utils/utils.py:16-159](), [example/utils/utils.py:161-167]()

### Progress Bar Features

1. **Real-time Updates**: Display iteration progress and speed
2. **Custom Parameters**: Show arbitrary parameters in a formatted layout
3. **Flexible Layout**: Configure columns and maximum length of parameter displays
4. **Console Management**: Clear and rewrite console output for clean displays

Sources: [example/utils/utils.py:18-39](), [example/utils/utils.py:57-92]()

### Example Usage Pattern

The typical usage pattern for the Progress class is:

1. Initialize with the total number of iterations
2. Call `update()` with parameters to display at each iteration
3. Call `stamp()` to fix the current state in the console
4. Call `close()` when finished

## Early Stopping

The `EarlyStopping` class provides a mechanism to stop training when validation loss stops improving. This helps prevent overfitting and saves computational resources.

```mermaid
classDiagram
    class EarlyStopping {
        -tolerance: int
        -min_delta: float
        -counter: int
        -early_stop: bool
        +__call__(train_loss, validation_loss): bool
    }
```

Sources: [example/utils/utils.py:170-184]()

### Usage

The `EarlyStopping` class checks if the validation loss is significantly higher than the training loss (indicating potential overfitting). If this condition persists for more iterations than the specified tolerance, it signals to stop training.

## Data Flow Between Components

```mermaid
flowchart LR
    subgraph "Training Loop"
        train["Train Step"]
        eval["Evaluation"]
    end
    
    subgraph "Logging System"
        record["record_tabular()"]
        log["log()"]
        dump["dump_tabular()"]
        save["save_itr_params()"]
    end
    
    subgraph "Monitoring"
        progress["Progress Bar"]
        early_stop["Early Stopping"]
    end
    
    subgraph "Output"
        console["Console"]
        csvs["CSV Files"]
        logs["Log Files"]
        models["Model Files"]
    end
    
    train --> record
    train --> progress
    eval --> record
    eval --> early_stop
    
    record --> dump
    log --> logs
    dump --> csvs
    dump --> console
    save --> models
    
    progress --> console
    early_stop --> train
```

This diagram illustrates how data flows between the training loop, logging system, monitoring components, and various outputs. The training loop generates metrics that are recorded using `record_tabular()` and displayed via the Progress bar. These metrics are then dumped to CSV files and the console. Model parameters are saved periodically, and the early stopping mechanism can interrupt the training loop if necessary.

Sources: [example/utils/logger.py:361-362](), [example/utils/logger.py:345-359](), [example/utils/logger.py:441-461](), [example/utils/logger.py:467-489](), [example/utils/utils.py:40-46](), [example/utils/utils.py:170-184]()

## Statistics and Metrics

The logging system provides utilities for computing statistics on collected data:

1. **create_stats_ordered_dict()**: Computes common statistics (mean, std, min, max) from data arrays
2. **record_tabular_misc_stat()**: Records various statistics for a given key and set of values

These utilities are particularly useful for summarizing the performance of reinforcement learning agents across multiple episodes or iterations.

Sources: [example/utils/logger.py:163-207](), [example/utils/logger.py:421-439]()

## Best Practices

For effective logging and monitoring in EasyCarla-RL, consider the following best practices:

1. **Set up logging early**: Initialize the logger at the start of your experiment script
2. **Use hierarchical prefixes**: Organize your metrics with prefixes to create a clear hierarchy
3. **Log frequently**: Record metrics at regular intervals to track changes over time
4. **Use different snapshot modes**: Choose the appropriate snapshot mode based on your needs:
   - "all": Save parameters at every logged iteration
   - "last": Only keep the most recent parameters
   - "gap": Save at fixed intervals
   - "gap_and_last": Save at fixed intervals and keep the most recent
5. **Use progress bars for long-running experiments**: The Progress class is ideal for visualizing long-running training sessions

## Integration with Other Components

The logging and monitoring systems in EasyCarla-RL are designed to work with other components of the codebase:

1. **Agent Training**: Logging metrics from agent training loops
2. **Environment Interaction**: Recording observations, actions, rewards, and costs
3. **Model Evaluation**: Tracking performance during evaluation runs

For more information on integrating with specific agents, refer to [Example Agents](#3) and [Diffusion-Based Agents](#3.1).

---

# Page: PyTorch Utilities

# PyTorch Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/utils/pytorch_util.py](example/utils/pytorch_util.py)

</details>



## Purpose and Scope

This document details the PyTorch utility functions provided by the EasyCarla-RL repository. These utilities facilitate various neural network operations commonly needed when implementing reinforcement learning agents, particularly for model parameter management and weight initialization. They are designed to work with PyTorch models used in the example agent implementations.

For information about data handling utilities, see [Data Handling](#4.1). For logging and monitoring utilities, see [Logging and Monitoring](#4.2).

## Overview of PyTorch Utilities

The PyTorch utilities in EasyCarla-RL provide essential functions for:
- Model parameter updates and synchronization
- Weight initialization techniques
- Neural network parameter management

These utilities simplify the implementation of common operations required when training and maintaining neural network models, especially in reinforcement learning contexts where target networks and weight copying are frequently needed.

```mermaid
flowchart TB
    subgraph "PyTorch Utilities"
        direction TB
        model_update["Model Parameter Updates"]
        weight_init["Weight Initialization"]
    end

    subgraph "Agent Implementation"
        direction TB
        actor["Actor Networks"]
        critic["Critic Networks"]
        target_networks["Target Networks"]
    end

    model_update -->|"Used by"| target_networks
    weight_init -->|"Used by"| actor
    weight_init -->|"Used by"| critic
```

Sources: [example/utils/pytorch_util.py:1-49]()

## Model Parameter Management

### Soft Update Function

The `soft_update_from_to` function performs a soft update between two models, which is a common operation in reinforcement learning algorithms like DQN and TD3 that use target networks.

```mermaid
flowchart LR
    source["Source Model Parameters"]
    target["Target Model Parameters"]
    soft_update["soft_update_from_to()"]
    
    source -->|"param.data"| soft_update
    target -->|"target_param.data"| soft_update
    soft_update -->|"target_param.data = (1-τ)*target_param.data + τ*param.data"| target
```

The function blends the parameters of the source model into the target model based on the interpolation parameter τ (tau):

```
target_param.data = (1-τ) * target_param.data + τ * param.data
```

- When τ = 0: No update occurs
- When τ = 1: Complete replacement of target with source
- Typical values: 0.001 to 0.01 for gradual updates

Sources: [example/utils/pytorch_util.py:8-12]()

### Parameter Copying

The `copy_model_params_from_to` function provides a direct way to copy all parameters from a source model to a target model:

```mermaid
flowchart LR
    source["Source Model"]
    target["Target Model"]
    copy["copy_model_params_from_to()"]
    
    source -->|"param.data"| copy
    copy -->|"target_param.data = param.data"| target
```

This is commonly used to:
- Initialize target networks with the same weights as the online networks
- Create snapshots or checkpoints of model states
- Reset models to a previous state

Sources: [example/utils/pytorch_util.py:15-17]()

## Weight Initialization Techniques

### Fan-in Initialization

The repository provides two functions for fan-in initialization:

1. `fanin_init(tensor, scale=1)`: Initializes a tensor using fan-in initialization
2. `fanin_init_weights_like(tensor)`: Creates a new tensor with the same size as the input and initializes it with fan-in initialization

Fan-in initialization scales the initial weights based on the number of input connections (fan-in) to help maintain activation variance across layers.

```mermaid
flowchart TD
    tensor["Input Tensor"]
    fan_in["Calculate Fan-in"]
    bound["Determine Bound: scale/√(fan_in)"]
    initialize["Initialize: Uniform(-bound, bound)"]
    
    tensor -->|"size()"| fan_in
    fan_in --> bound
    bound --> initialize
    initialize -->|"return"| tensor
```

Sources: [example/utils/pytorch_util.py:20-47]()

### Orthogonal Initialization

The `orthogonal_init(tensor, gain=0.01)` function initializes a tensor using orthogonal initialization, which creates weight matrices with orthogonal columns. This helps with training stability in deep networks.

```mermaid
flowchart LR
    tensor["Input Tensor"]
    orthogonal["torch.nn.init.orthogonal_()"]
    
    tensor -->|"tensor, gain=0.01"| orthogonal
    orthogonal -->|"return"| tensor
```

Sources: [example/utils/pytorch_util.py:32-33]()

## Integration with Agent Implementations

The PyTorch utilities are integral to the reinforcement learning agents implemented in the repository. Here's how they are typically used in the context of agent implementation:

```mermaid
flowchart TB
    subgraph "Agent Training Loop"
        direction TB
        online_model["Online Model"]
        target_model["Target Network"]
        update_step["Training Step"]
        periodic_update["Periodic Update"]
    end
    
    subgraph "PyTorch Utilities"
        direction TB
        soft_update["soft_update_from_to()"]
        copy_params["copy_model_params_from_to()"]
        weight_init["Weight Initialization Functions"]
    end
    
    weight_init -->|"Initialize"| online_model
    weight_init -->|"Initialize"| target_model
    copy_params -->|"Initialize target with online weights"| target_model
    update_step -->|"Update online model"| online_model
    periodic_update -->|"After N steps"| soft_update
    soft_update -->|"Update target network"| target_model
```

Common use cases in EasyCarla-RL:

| Function | Use Case in Agents |
|----------|-------------------|
| `soft_update_from_to` | Gradually updating target networks in DQL implementation |
| `copy_model_params_from_to` | Initializing target networks with online network weights |
| `fanin_init` | Initializing actor and critic network layers |
| `orthogonal_init` | Alternative initialization for policy networks |

Sources: [example/utils/pytorch_util.py:1-49]()

## Usage Examples

### Soft Update Example

```python
# Update target critic network with online critic parameters
soft_update_from_to(
    source=online_critic,
    target=target_critic,
    tau=0.005  # Typical value for slow updates
)
```

### Weight Initialization Example

```python
# In a network's __init__ method
def __init__(self, input_dim, output_dim):
    super().__init__()
    self.linear = nn.Linear(input_dim, output_dim)
    fanin_init(self.linear.weight)
```

Sources: [example/utils/pytorch_util.py:1-49]()

## Conclusion

The PyTorch utilities module provides essential functionality for managing neural network parameters in reinforcement learning implementations. These utilities abstract common operations like weight initialization and target network updates, allowing the agent implementations to focus on algorithm-specific logic rather than PyTorch boilerplate code.

The functions are designed to be simple and reusable, making them valuable components in implementing both existing and new reinforcement learning agents in the EasyCarla-RL ecosystem.

---

# Page: Tutorials

# Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This section provides practical guides for using EasyCarla-RL in different scenarios. These tutorials will walk you through the process of setting up, training, and evaluating reinforcement learning agents within the EasyCarla environment. For a general overview of the EasyCarla-RL framework, see [Overview](#1). For details about the environment structure, see [EasyCarla Environment](#2).

## Prerequisites

Before proceeding with the tutorials, ensure you have:

1. CARLA simulator installed and running (see [Installation and Requirements](#1.1))
2. EasyCarla-RL package installed
3. Required dependencies installed

```bash
# Install EasyCarla-RL
git clone https://github.com/silverwingsbot/EasyCarla-RL.git
cd EasyCarla-RL
pip install -r requirements.txt
pip install -e .
```

Sources: [README.md:23-44]()

## Basic Usage Tutorial

### Creating and Configuring the Environment

The first step in using EasyCarla-RL is creating and configuring the environment. The following example demonstrates the basic setup:

```python
import gym
import easycarla

# Create the environment
env = gym.make('CarlaEnv-v0')

# Reset the environment to get initial observation
obs = env.reset()
```

The environment configuration can be customized by passing parameters during creation:

```python
env = gym.make('CarlaEnv-v0', 
               num_vehicles=20,  # Number of background vehicles
               lidar_range=40,   # LiDAR detection range
               enable_traffic_lights=True)  # Whether to enable traffic lights
```

When you've finished using the environment, make sure to close it properly:

```python
env.close()
```

Sources: [README.md:48-61]()

### Environment Interaction Workflow

The following diagram illustrates the basic workflow for interacting with the EasyCarla environment:

**Environment Interaction Workflow**
```mermaid
flowchart TD
    subgraph "Environment Setup"
        A["Create Environment: gym.make('CarlaEnv-v0')"]
        B["Reset Environment: env.reset()"]
    end
    
    subgraph "Agent-Environment Loop"
        C["Get Action from Agent: action"]
        D["Step Environment: env.step(action)"]
        E["Receive: obs, reward, done, info"]
    end
    
    subgraph "Termination"
        F["Environment Cleanup: env.close()"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E -->|"if done"| F
    E -->|"if not done"| C
```

Sources: [README.md:48-61]()

## Training Agents with EasyCarla

### Training Process Overview

The following diagram shows the general process for training a reinforcement learning agent with EasyCarla-RL:

**Training Process Overview**
```mermaid
flowchart TD
    subgraph "Environment Setup"
        A["Initialize CarlaEnv"]
        B["Create Agent"]
        C["Initialize Training Parameters"]
    end
    
    subgraph "Training Loop"
        D["Reset Environment: env.reset()"]
        E["Sample Action: agent.get_action(obs)"]
        F["Environment Step: env.step(action)"]
        G["Store Experience"]
        H["Update Agent"]
    end
    
    subgraph "Model Management"
        I["Evaluate Performance"]
        J["Save Checkpoint"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H -->|"Episode continues"| E
    H -->|"Episode ends"| I
    I --> J
    J --> D
```

Sources: [README.md:63-77]()

### Implementing a Training Script

Here's a basic structure for a training script using EasyCarla-RL:

```python
import gym
import easycarla
import numpy as np

# Create the environment
env = gym.make('CarlaEnv-v0')

# Initialize your agent
agent = YourAgent()  # Replace with your agent implementation

# Training parameters
n_episodes = 1000
max_steps = 500

for episode in range(n_episodes):
    obs = env.reset()
    episode_reward = 0
    episode_cost = 0
    
    for step in range(max_steps):
        # Select action from agent
        action = agent.get_action(obs)
        
        # Take action in environment
        next_obs, reward, done, info = env.step(action)
        
        # Extract cost from info
        cost = info.get('cost', 0)
        
        # Store experience in agent
        agent.store_experience(obs, action, reward, next_obs, done, cost)
        
        # Update agent
        if step % update_frequency == 0:
            agent.update()
        
        obs = next_obs
        episode_reward += reward
        episode_cost += cost
        
        if done:
            break
    
    # Log progress
    print(f"Episode {episode}: Reward = {episode_reward}, Cost = {episode_cost}")
    
    # Save model periodically
    if episode % save_frequency == 0:
        agent.save_model(f"model_checkpoint_{episode}")

# Clean up
env.close()
```

This template illustrates the core components needed for training an RL agent with EasyCarla-RL. You'll need to implement the `YourAgent` class with methods for action selection, experience storage, and model updates.

### Connection Between RL Concepts and Code Entities

The following diagram maps reinforcement learning concepts to their implementation within the EasyCarla-RL framework:

**RL Concepts to Code Entities**
```mermaid
graph TD
    subgraph "RL Components"
        A["Environment"]
        B["Agent"]
        C["Observation Space"]
        D["Action Space"]
        E["Reward Function"]
        F["Cost Function"]
    end
    
    subgraph "EasyCarla Code Entities"
        G["CarlaEnv"]
        H["Your RL Agent Implementation"]
        I["CarlaEnv._get_obs()"]
        J["CarlaEnv.action_space"]
        K["CarlaEnv._get_reward()"]
        L["CarlaEnv._get_cost()"]
    end
    
    A --- G
    B --- H
    C --- I
    D --- J
    E --- K
    F --- L
```

Sources: [README.md:9-21]()

### Example: Training with Diffusion Q-Learning

For advanced RL implementations, EasyCarla-RL provides an example of using Diffusion Q-Learning (DQL) in the `example` directory. The implementation details are available in the repository under `example/agents/` directory.

To train a DQL agent:

1. Configure the parameters in the `example/params_dql/` directory
2. Run the training script located in the example directory

Sources: [README.md:63-77]()

## Evaluating Agents

### Evaluation Process

The evaluation process involves running your trained agent in the environment and measuring its performance. The following diagram illustrates this process:

**Agent Evaluation Process**
```mermaid
flowchart TD
    subgraph "Setup"
        A["Load Trained Agent"]
        B["Initialize CarlaEnv"]
        C["Initialize Metrics"]
    end
    
    subgraph "Evaluation Loop"
        D["Reset Environment: env.reset()"]
        E["Agent Selects Action"]
        F["Environment Step: env.step(action)"]
        G["Record Metrics"]
    end
    
    subgraph "Analysis"
        H["Calculate Performance Statistics"]
        I["Visualize Results"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G -->|"Episode continues"| E
    G -->|"Episode ends"| H
    H --> I
```

Sources: [README.md:63-77]()

### Implementing an Evaluation Script

Here's a template for evaluating a trained agent:

```python
import gym
import easycarla
import numpy as np

# Create the environment
env = gym.make('CarlaEnv-v0')

# Load your trained agent
agent = YourAgent()
agent.load_model("path_to_model_checkpoint")

# Evaluation parameters
n_eval_episodes = 10
max_steps = 500

# Metrics storage
episode_rewards = []
episode_costs = []
success_rate = 0

for episode in range(n_eval_episodes):
    obs = env.reset()
    episode_reward = 0
    episode_cost = 0
    success = False
    
    for step in range(max_steps):
        # Select action from agent (typically without exploration)
        action = agent.get_action(obs, evaluation=True)
        
        # Take action in environment
        next_obs, reward, done, info = env.step(action)
        
        # Extract cost and additional info
        cost = info.get('cost', 0)
        
        obs = next_obs
        episode_reward += reward
        episode_cost += cost
        
        if done:
            # Check if the episode was successful
            if info.get('success', False):
                success = True
                success_rate += 1
            break
    
    # Store episode metrics
    episode_rewards.append(episode_reward)
    episode_costs.append(episode_cost)
    
    print(f"Episode {episode}: Reward = {episode_reward}, Cost = {episode_cost}, Success = {success}")

# Calculate and report overall metrics
avg_reward = np.mean(episode_rewards)
avg_cost = np.mean(episode_costs)
success_rate = success_rate / n_eval_episodes * 100

print(f"Average Reward: {avg_reward}")
print(f"Average Cost: {avg_cost}")
print(f"Success Rate: {success_rate}%")

# Clean up
env.close()
```

### Example: Evaluating a Pre-trained Diffusion Q-Learning Agent

EasyCarla-RL provides an example script for evaluating a pre-trained Diffusion Q-Learning agent:

```bash
cd example
python run_dql_in_carla.py
```

This script loads a pre-trained model from the `example/params_dql/` directory and evaluates it in the EasyCarla environment. Make sure your CARLA server is running before executing this script.

Sources: [README.md:63-77]()

### Performance Metrics

When evaluating an autonomous driving agent in EasyCarla-RL, consider the following metrics:

| Metric | Description | How to Calculate |
|--------|-------------|-----------------|
| Success Rate | Percentage of episodes where the agent reaches the destination | Count successful episodes / Total episodes |
| Average Reward | Mean reward across evaluation episodes | Sum of episode rewards / Number of episodes |
| Average Cost | Mean cost across evaluation episodes | Sum of episode costs / Number of episodes |
| Collisions | Number of collisions with vehicles, pedestrians, or objects | Count collision events |
| Lane Deviations | Time spent outside the correct lane | Sum time steps where agent is outside lane |
| Traffic Light Violations | Number of traffic light violations | Count red light crossings |
| Average Speed | Mean speed of the vehicle during evaluation | Sum of velocities / Number of time steps |

These metrics provide a comprehensive evaluation of your agent's performance, covering both task completion and safety aspects.

Sources: [README.md:14-20]()

## Advanced Topics

### Customizing the Environment

The CarlaEnv can be customized to suit specific research needs. You can modify observation spaces, reward functions, or add additional sensors by extending the base environment.

### Combining with Other RL Libraries

EasyCarla-RL follows the OpenAI Gym interface, making it compatible with popular RL libraries like Stable Baselines3, Ray RLlib, and others. The environment can be wrapped and used with these libraries with minimal modification.

### Running on Multiple Machines

For distributed training, you can run the CARLA server on one machine and the EasyCarla-RL environment with your agent on another. This requires proper network configuration between the machines.

Sources: [README.md:9-21]()

---

# Page: Training Agents with EasyCarla

# Training Agents with EasyCarla

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [easycarla/envs/carla_env.py](easycarla/envs/carla_env.py)
- [example/agents/ql_diffusion.py](example/agents/ql_diffusion.py)

</details>



This document provides a comprehensive guide on how to train reinforcement learning (RL) agents using the EasyCarla environment. It covers the entire training process from environment setup to agent evaluation, with a focus on practical implementation details. For information about evaluating trained agents, see [Evaluating Agents](#5.2).

## 1. Overview of the Training Process

Training reinforcement learning agents with EasyCarla follows a standard RL workflow, enhanced with specific features for autonomous driving in the CARLA simulator. The process consists of several key stages:

```mermaid
flowchart TD
    A["Environment Setup"] --> B["Agent Configuration"]
    B --> C["Training Loop"]
    C --> D["Model Evaluation"]
    C --> E["Model Saving"]
    
    subgraph "Training Loop"
        F["Reset Environment"] --> G["Agent Selects Action"]
        G --> H["Environment Step"]
        H --> I["Update Agent"]
        I --> J["Check Termination"]
        J -->|"Not Done"| G
        J -->|"Done"| F
    end
```

The EasyCarla environment handles all the complexity of interacting with the CARLA simulator, providing a clean Gym-compatible interface for RL algorithms.

Sources: [README.md:9-11](), [easycarla/envs/carla_env.py:16-46]()

## 2. Environment Configuration

Before training, you need to configure the EasyCarla environment with parameters appropriate for your training scenario.

### 2.1 Key Configuration Parameters

The `CarlaEnv` class accepts a dictionary of parameters that control various aspects of the simulation:

```python
params = {
    'number_of_vehicles': 30,           # Number of surrounding vehicles
    'number_of_walkers': 10,            # Number of pedestrians
    'dt': 0.1,                          # Simulation timestep in seconds
    'max_time_episode': 1000,           # Maximum episode length in timesteps
    'max_waypoints': 12,                # Number of future waypoints in observation
    'desired_speed': 8.0,               # Target speed in m/s
    'max_ego_spawn_times': 10,          # Maximum attempts to spawn ego vehicle
    'visualize_waypoints': True,        # Whether to visualize waypoints
    'view_mode': 'top',                 # Camera view: 'top' or 'follow'
    'traffic': 'on',                    # Traffic light control: 'on' or 'off'
    'lidar_max_range': 50.0,            # Maximum range for LiDAR sensor
    'max_nearby_vehicles': 5,           # Maximum number of nearby vehicles in observation
    'surrounding_vehicle_spawned_randomly': True  # Random vehicle types
}
```

These parameters affect both the simulation complexity and the difficulty of the learning task.

Sources: [easycarla/envs/carla_env.py:17-35]()

### 2.2 Observation and Action Spaces

EasyCarla provides a rich observation space that includes:

```mermaid
graph TD
    subgraph "Observation Space"
        lidar["LiDAR data (240 values)"]
        ego["Ego vehicle state (6 values)"]
        nearby["Nearby vehicles (5x6 values)"]
        waypoints["Future waypoints (12x4 values)"]
        lane["Lane information (2 values)"]
    end
    
    subgraph "Action Space"
        throttle["Throttle [0.0, 1.0]"]
        steer["Steering [-1.0, 1.0]"]
        brake["Brake [0.0, 1.0]"]
    end
```

The observation space is a dictionary with multiple components, giving the agent rich perceptual information about the environment. The action space consists of continuous values for throttle, steering, and brake.

Sources: [easycarla/envs/carla_env.py:36-46](), [easycarla/envs/carla_env.py:513-683]()

## 3. Agent Implementation

To train an agent with EasyCarla, you'll need to implement a reinforcement learning algorithm that interacts with the Gym environment. The repository provides example implementations, including Diffusion Q-Learning (DQL).

### 3.1 Agent-Environment Interaction

The interaction between the agent and environment follows the standard Gym interface:

```mermaid
sequenceDiagram
    participant Agent
    participant CarlaEnv
    participant CARLA

    Agent->>CarlaEnv: reset()
    CarlaEnv->>CARLA: Configure simulation
    CARLA-->>CarlaEnv: Initial state
    CarlaEnv-->>Agent: Initial observation
    
    loop Training Episode
        Agent->>Agent: Select action
        Agent->>CarlaEnv: step(action)
        CarlaEnv->>CARLA: Apply vehicle control
        CARLA-->>CarlaEnv: New state, collision info
        CarlaEnv->>CarlaEnv: Calculate reward and cost
        CarlaEnv-->>Agent: observation, reward, cost, done, info
        Agent->>Agent: Update policy
        
        alt if done
            Agent->>CarlaEnv: reset()
            CarlaEnv->>CARLA: Reset simulation
            CARLA-->>CarlaEnv: Initial state
            CarlaEnv-->>Agent: Initial observation
        end
    end
```

This standard interface makes it easy to integrate EasyCarla with existing RL frameworks.

Sources: [easycarla/envs/carla_env.py:99-249](), [easycarla/envs/carla_env.py:251-293]()

### 3.2 Example: Diffusion Q-Learning Agent

The repository includes an implementation of Diffusion Q-Learning, a state-of-the-art RL algorithm that combines Q-learning with diffusion models:

```mermaid
graph TD
    subgraph "Diffusion_QL Agent"
        actor["Actor (Diffusion Model)"]
        critic["Critic (Q-Network)"]
        target["Target Network"]
    end
    
    subgraph "Training Components"
        rb["Replay Buffer"]
        opt["Optimizer"]
        ema["EMA Model Updates"]
    end
    
    rb -->|"Sample batch"| actor
    rb -->|"Sample batch"| critic
    actor -->|"Actions"| critic
    critic -->|"Q-values"| actor
    critic -.->|"Slow update"| target
    actor -->|"Policy loss"| opt
    critic -->|"Q-function loss"| opt
```

The `Diffusion_QL` class provides methods for training, action sampling, and model management.

Sources: [example/agents/ql_diffusion.py:49-211]()

## 4. Training Loop Implementation

The core of agent training is the training loop, where the agent interacts with the environment and updates its policy.

### 4.1 Basic Training Loop

A basic training loop follows this structure:

```python
# Initialize environment and agent
env = gym.make('EasyCarla-v0', params=env_params)
agent = Diffusion_QL(state_dim, action_dim, max_action, device, **agent_params)

for episode in range(num_episodes):
    obs = env.reset()
    done = False
    episode_reward = 0
    episode_cost = 0
    
    while not done:
        # Select action
        action = agent.sample_action(obs)
        
        # Take step in environment
        next_obs, reward, cost, done, info = env.step(action)
        
        # Store transition in replay buffer
        replay_buffer.add(obs, action, next_obs, reward, done)
        
        # Update agent
        if replay_buffer.size >= batch_size:
            agent.train(replay_buffer, iterations=1, batch_size=batch_size)
        
        obs = next_obs
        episode_reward += reward
        episode_cost += cost
    
    # Log episode statistics
    print(f"Episode {episode}: Reward = {episode_reward}, Cost = {episode_cost}")
    
    # Save model periodically
    if episode % save_interval == 0:
        agent.save_model(f"./models/model_{episode}")
```

This loop can be adapted to different RL algorithms and training strategies.

Sources: [example/agents/ql_diffusion.py:107-185]()

### 4.2 Advanced Training Components

For more effective training, several advanced components can be added:

1. **Exploration strategies**: Methods to encourage exploration of the state space
2. **Evaluation episodes**: Periodic policy evaluation without exploration
3. **Early stopping**: Criteria to stop training when performance plateaus
4. **Checkpointing**: Regular saving of models during training
5. **Logging and visualization**: Tools to track training progress

## 5. Example: Training a Diffusion Q-Learning Agent

Let's walk through the process of training a Diffusion Q-Learning (DQL) agent with EasyCarla.

### 5.1 Agent Configuration

The DQL agent requires configuration of both the diffusion model and the Q-learning components:

```python
agent_params = {
    'max_action': 1.0,             # Maximum action value
    'discount': 0.99,              # Discount factor
    'tau': 0.005,                  # Target network update rate
    'max_q_backup': False,         # Whether to use max Q-value in target
    'eta': 1.0,                    # Q-learning weight
    'beta_schedule': 'linear',     # Diffusion noise schedule
    'n_timesteps': 100,            # Diffusion timesteps
    'ema_decay': 0.995,            # EMA model update rate
    'lr': 3e-4,                    # Learning rate
    'grad_norm': 1.0,              # Gradient clipping norm
}
```

These parameters control both the learning dynamics and the exploration-exploitation tradeoff.

Sources: [example/agents/ql_diffusion.py:50-68]()

### 5.2 Replay Buffer Setup

DQL uses an experience replay buffer to store and sample transitions:

```python
class ReplayBuffer:
    def __init__(self, state_dim, action_dim, max_size=int(1e6)):
        self.max_size = max_size
        self.ptr = 0
        self.size = 0
        
        self.state = np.zeros((max_size, state_dim), dtype=np.float32)
        self.action = np.zeros((max_size, action_dim), dtype=np.float32)
        self.next_state = np.zeros((max_size, state_dim), dtype=np.float32)
        self.reward = np.zeros((max_size, 1), dtype=np.float32)
        self.not_done = np.zeros((max_size, 1), dtype=np.float32)
        
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        
    def add(self, state, action, next_state, reward, done):
        # Add transition to buffer
        
    def sample(self, batch_size):
        # Sample random batch of transitions
```

The buffer stores state transitions and provides random sampling for training batches.

### 5.3 Training Process

The DQL training process involves:

1. **Data collection**: Gather experience by interacting with the environment
2. **Critic update**: Train the Q-function to estimate expected returns
3. **Actor update**: Train the diffusion model to maximize Q-values
4. **Target update**: Slowly update target networks for stable learning

```mermaid
flowchart TD
    A["Initialize Environment and Agent"] --> B["Collect Initial Experience"]
    B --> C["Training Loop"]
    
    subgraph "Training Loop"
        D["Sample Batch from Replay Buffer"] --> E["Update Critic Networks"]
        E --> F["Update Actor (Diffusion Model)"]
        F --> G["Update Target Networks"]
        G --> H["Collect More Experience"]
        H --> D
    end
    
    C --> I["Evaluate and Save Model"]
```

The alternating updates to critic and actor networks form the core of the DQL algorithm.

Sources: [example/agents/ql_diffusion.py:107-185]()

## 6. Tips and Best Practices

### 6.1 Environment Configuration

- **Start simple**: Begin with fewer vehicles and pedestrians
- **Adjust reward function**: Modify rewards based on your specific task
- **Tune observation components**: You may not need all observation types
- **Optimize simulation speed**: Lower rendering quality for faster training

### 6.2 Agent Training

- **Normalize observations**: Scale inputs to a standard range
- **Curriculum learning**: Gradually increase difficulty during training
- **Hyperparameter tuning**: Systematically search for optimal parameters
- **Regularization**: Add entropy bonus or other regularizers to prevent premature convergence

### 6.3 Debugging and Monitoring

- **Visualize behavior**: Regularly watch agent behavior during training
- **Track metrics**: Monitor rewards, costs, and episode lengths
- **Validate gradients**: Check for exploding or vanishing gradients
- **Early termination detection**: Identify and fix cases of premature episode termination

### 6.4 Resource Management

- **Checkpoint models**: Save intermediate models to resume training
- **Profile memory usage**: Monitor GPU memory for large replay buffers
- **Batch processing**: Adjust batch sizes based on available memory
- **Distributed training**: Consider parallel environments for faster data collection

## 7. Conclusion

Training agents with EasyCarla provides a bridge between reinforcement learning algorithms and autonomous driving simulation. The Gym-compatible interface makes it straightforward to apply existing RL algorithms to driving tasks, while the rich observation space and configurable environment enable research on complex driving behaviors.

By following the process outlined in this document, you can train agents ranging from simple controllers to sophisticated diffusion-based policies. Whether you're exploring basic RL concepts or pushing the boundaries of autonomous driving research, EasyCarla offers a flexible platform for agent training and evaluation.

Sources: [README.md:7-21](), [easycarla/envs/carla_env.py:16-46]()

---

# Page: Evaluating Agents

# Evaluating Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [easycarla/envs/carla_env.py](easycarla/envs/carla_env.py)

</details>



This document details the process and methodologies for evaluating reinforcement learning agents in the EasyCarla-RL environment. For information about training agents, see [Training Agents with EasyCarla](#5.1).

## 1. Introduction

Evaluating trained reinforcement learning agents is a critical step to assess their performance, safety, and reliability in autonomous driving tasks. EasyCarla-RL provides tools and metrics to systematically evaluate agents across various scenarios and conditions.

Sources: [README.md:63-77]()

## 2. Evaluation Framework

The evaluation framework in EasyCarla-RL builds upon the core environment to provide consistent testing conditions. The diagram below illustrates the evaluation process flow:

```mermaid
flowchart TD
    subgraph "Evaluation Process"
        A["Initialize CarlaEnv"] --> B["Load Trained Agent"]
        B --> C["Reset Environment"]
        C --> D["Run Evaluation Episodes"]
        D --> E["Collect Metrics"]
        E --> F["Analyze Results"]
    end

    subgraph "Evaluation Metrics"
        M1["Safety Metrics"]
        M2["Performance Metrics"]
        M3["Task Completion Metrics"]
    end

    D --> M1
    D --> M2
    D --> M3
    M1 --> E
    M2 --> E
    M3 --> E
```

Sources: [easycarla/envs/carla_env.py:251-293](), [README.md:63-77]()

### 2.1 Setting Up the Evaluation Environment

To set up the evaluation environment, you need to:

1. Ensure the CARLA server is running
2. Configure the environment parameters
3. Create the environment instance

The evaluation configuration is similar to training but typically uses different parameters such as:
- Deterministic action selection (no exploration)
- Fixed seeds for reproducibility
- Multiple evaluation episodes for statistical significance

### 2.2 Key Parameters for Evaluation

The following table outlines key parameters to configure when setting up an evaluation environment:

| Parameter | Description | Default/Recommended Value |
|-----------|-------------|---------------------------|
| `number_of_vehicles` | Number of surrounding vehicles | 10 |
| `number_of_walkers` | Number of pedestrians | 10 |
| `traffic` | Traffic light control ('on' or 'off') | 'on' |
| `max_time_episode` | Maximum episode length | 1000 |
| `view_mode` | Visualization perspective ('top' or 'follow') | 'follow' |
| `visualize_waypoints` | Whether to render waypoints | True |
| `max_waypoints` | Number of future waypoints to generate | 10 |
| `lidar_max_range` | Maximum LiDAR range in meters | 50 |

Sources: [easycarla/envs/carla_env.py:16-46]()

## 3. Evaluation Metrics

EasyCarla-RL provides several metrics to evaluate agent performance. Understanding these metrics helps in assessing the agent's capabilities and limitations.

```mermaid
classDiagram
    class "EvaluationMetrics" {
        +Safety Metrics
        +Performance Metrics
        +Task Completion Metrics
    }
    
    class "SafetyMetrics" {
        +Collision Count
        +Off-road Events
        +Traffic Rule Violations
    }
    
    class "PerformanceMetrics" {
        +Average Reward
        +Average Cost
        +Average Speed
        +Lane Deviation
        +Jerk/Acceleration Profiles
    }
    
    class "TaskCompletionMetrics" {
        +Success Rate
        +Average Episode Length
        +Goal Reached Rate
        +Time to Completion
    }
    
    "EvaluationMetrics" --> "SafetyMetrics"
    "EvaluationMetrics" --> "PerformanceMetrics"
    "EvaluationMetrics" --> "TaskCompletionMetrics"
```

Sources: [easycarla/envs/carla_env.py:702-738](), [easycarla/envs/carla_env.py:740-768](), [easycarla/envs/carla_env.py:770-822]()

### 3.1 Safety Metrics

Safety is paramount for autonomous driving. The environment tracks several safety metrics:

- **Collision detection**: Tracked via the collision sensor and stored in `collision_hist`
- **Off-road events**: Detected when the vehicle deviates too far from the lane center
- **Wrong-way driving**: Identified when the vehicle's heading deviates significantly from the lane direction

The `_terminal()` method in `CarlaEnv` defines when episodes are terminated due to safety violations.

Sources: [easycarla/envs/carla_env.py:770-822]()

### 3.2 Performance Metrics

Performance metrics evaluate how efficiently the agent completes the driving task:

- **Reward**: Calculated in `_get_reward()` based on:
  - Forward driving speed (within desired limits)
  - Lane deviation penalties
  - Smooth driving rewards
  - Collision penalties
  - Off-road penalties

- **Cost**: Calculated in `_get_cost()` for safe RL applications, including:
  - Collision cost
  - Off-road cost
  - Overspeed cost

These metrics can be aggregated across multiple evaluation episodes to provide statistical measures of performance.

Sources: [easycarla/envs/carla_env.py:702-738](), [easycarla/envs/carla_env.py:740-768]()

### 3.3 Task Completion Metrics

Task completion metrics assess whether the agent successfully completes driving tasks:

- **Success rate**: Percentage of episodes completed without safety violations
- **Average episode length**: How many timesteps the agent survives on average
- **Distance traveled**: Total distance covered during episodes

You can calculate these metrics by tracking the environment's `info` dictionary returned by the `step()` method, which contains flags like `is_collision` and `is_off_road`.

Sources: [easycarla/envs/carla_env.py:289-292]()

## 4. Evaluation Process

The evaluation process involves running multiple episodes with a trained agent and collecting performance data.

### 4.1 Loading a Trained Agent

To evaluate a trained agent, you must first load its model. The specific loading process depends on the agent implementation. Here's the general approach:

```mermaid
sequenceDiagram
    participant User
    participant "Model Loader"
    participant "Agent"
    participant "CarlaEnv"
    
    User->>+"Model Loader": Load checkpoint
    "Model Loader"->>+"Agent": Initialize with parameters
    "Agent"-->>-"Model Loader": Agent ready
    "Model Loader"-->>-User: Return initialized agent
    User->>+"CarlaEnv": Create environment
    "CarlaEnv"-->>-User: Environment ready
    User->>+"CarlaEnv": Reset environment
    "CarlaEnv"-->>-User: Initial observation
    
    loop For each step in episode
        User->>+"Agent": Get action(observation)
        "Agent"-->>-User: action
        User->>+"CarlaEnv": step(action)
        "CarlaEnv"-->>-User: observation, reward, cost, done, info
    end
```

Sources: [README.md:63-77]()

### 4.2 Running Evaluation Episodes

To ensure statistical significance, run multiple evaluation episodes with different initial conditions. A typical evaluation involves:

1. Setting a fixed seed for reproducibility
2. Running 10-100 episodes
3. Recording metrics for each episode
4. Computing aggregate statistics (mean, standard deviation, etc.)

### 4.3 Example: Evaluating a Diffusion Q-Learning Agent

EasyCarla-RL includes an example of evaluating a pre-trained Diffusion Q-Learning agent:

```
cd example
python run_dql_in_carla.py
```

This script demonstrates:
- Loading a pre-trained model
- Running evaluation episodes
- Collecting performance metrics

Sources: [README.md:63-77]()

## 5. Visualization and Analysis

### 5.1 Real-time Visualization

EasyCarla-RL supports real-time visualization during evaluation:

- **View mode**: Set to 'top' for a bird's eye view or 'follow' for a third-person perspective
- **Waypoint visualization**: Enable to see the planned path
- **Vehicle surroundings**: Visualize other vehicles and pedestrians

These visualizations help in understanding the agent's behavior and identifying issues.

Sources: [easycarla/envs/carla_env.py:262-277](), [easycarla/envs/carla_env.py:684-698]()

### 5.2 Post-evaluation Analysis

After collecting evaluation data, perform analysis to assess agent performance:

1. Calculate aggregate metrics (mean, median, etc.)
2. Identify failure cases and their causes
3. Compare performance across different scenarios
4. Compare against baseline agents (e.g., rule-based controllers)

## 6. Best Practices for Agent Evaluation

To ensure reliable and meaningful evaluations, follow these best practices:

### 6.1 Environment Configuration

- **Consistent parameters**: Use the same environment parameters across evaluations
- **Varied scenarios**: Test with different traffic densities, weather conditions, etc.
- **Long episodes**: Use sufficiently long episodes to assess sustained performance

### 6.2 Metrics Collection

- **Comprehensive metrics**: Track both safety and performance metrics
- **Statistical significance**: Run multiple episodes and report statistical measures
- **Failure analysis**: Record and analyze failure cases

### 6.3 Comparative Evaluation

When comparing multiple agents:

- **Same conditions**: Evaluate all agents under identical conditions
- **Baseline comparison**: Include rule-based or simple agents as baselines
- **Ablation studies**: Test variants of the same agent to understand feature importance

## 7. Troubleshooting Common Evaluation Issues

### 7.1 Environment Connection Issues

If the evaluation fails to connect to the CARLA server:
- Ensure the CARLA server is running
- Check that the port matches (default: 2000)
- Verify that the correct CARLA version is installed

### 7.2 Agent Loading Issues

If you encounter problems loading a trained agent:
- Confirm the checkpoint file path is correct
- Ensure the model architecture matches the saved weights
- Check compatibility between the training and evaluation environments

### 7.3 Performance Debugging

If an agent performs poorly during evaluation:
- Enable visualization to observe behavior
- Check if the observation space matches what was used during training
- Verify that the action space and normalization are consistent

Sources: [easycarla/envs/carla_env.py:48-56]()

## 8. Conclusion

Proper evaluation is essential to understand an agent's capabilities and limitations in autonomous driving tasks. EasyCarla-RL provides the necessary tools and metrics to conduct thorough evaluations, enabling researchers and developers to assess and improve their reinforcement learning agents.

For information on training agents, refer to [Training Agents with EasyCarla](#5.1).