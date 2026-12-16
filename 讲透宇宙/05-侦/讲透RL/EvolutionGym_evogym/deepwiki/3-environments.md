<!-- source: DeepWiki mcp.deepwiki.com · repo EvolutionGym/evogym · page 3 Environments · fetched 2026-12-07 -->

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evogym/envs/__init__.py](evogym/envs/__init__.py)
- [evogym/envs/base.py](evogym/envs/base.py)

</details>



## Purpose and Scope

This document details the environment system in Evolution Gym, which provides the simulated tasks and challenges for soft robots. Environments define the interface between agents (robot controllers) and the simulated physical world, specifying observation spaces, action spaces, and reward functions. For information about the underlying simulation system, see [Core Components](#2.1) and [C++ Simulator](#2.2).

```mermaid
graph TD
    subgraph "Environment System Position"
        User["User Code"] --> |uses| Envs["Environments"]
        Envs --> |built on| EvoGymBase["EvoGymBase"]
        EvoGymBase --> |uses| Core["Core Components"]
        Core --> |EvoWorld| World["World Definition"]
        Core --> |EvoSim| Sim["Physics Simulation"]
        Core --> |EvoViewer| Viewer["Visualization"]
        Envs --> |defines| Tasks["Robot Tasks"]
        Envs --> |provides| Rewards["Reward Functions"]
        Envs --> |specifies| ObsSpace["Observation Spaces"]
        Envs --> |specifies| ActSpace["Action Spaces"]
    end
```

Sources: [evogym/envs/base.py:16-136](), [evogym/envs/__init__.py]()

## Environment Hierarchy

Environments in Evolution Gym follow a class hierarchy that builds on OpenAI Gym's standard interface. This architecture allows seamless integration with popular reinforcement learning libraries while providing specialized functionality for soft robot simulation.

```mermaid
classDiagram
    class "gym.Env" {
        +step(action)
        +reset()
        +render()
        +close()
    }
    
    class "EvoGymBase" {
        +__init__(world, render_mode, render_options)
        +step(action)
        +reset(seed, options)
        +render()
        +close()
        +sim
        +default_viewer
        +get_actuator_indices(robot_name)
        +get_dim_action_space(robot_name)
        +get_time()
        +pos_at_time(time)
        +vel_at_time(time)
        +object_pos_at_time(time, object_name)
        +object_vel_at_time(time, object_name)
        +object_orientation_at_time(time, object_name)
        +get_pos_com_obs(object_name)
        +get_vel_com_obs(object_name)
        +get_relative_pos_obs(object_name)
        +get_ort_obs(object_name)
        +get_floor_obs(object_name, terrain_list, sight_dist, sight_range)
        +get_ceil_obs(object_name, terrain_list, sight_dist, sight_range)
    }
    
    class "BenchmarkBase" {
        +DATA_PATH
        +VOXEL_SIZE
        +__init__(world, render_mode, render_options)
        +pos_at_time(time)
        +vel_at_time(time)
        +object_pos_at_time(time, object_name)
        +object_vel_at_time(time, object_name)
        +get_pos_com_obs(object_name)
        +get_vel_com_obs(object_name)
        +get_relative_pos_obs(object_name)
        +get_floor_obs(object_name, terrain_list, sight_dist, sight_range)
        +get_ceil_obs(object_name, terrain_list, sight_dist, sight_range)
    }
    
    class "TaskEnvironments" {
        +__init__()
        +step(action)
        +reset()
        +get_obs()
        +get_reward()
        +is_done()
    }
    
    "gym.Env" <|-- "EvoGymBase"
    "EvoGymBase" <|-- "BenchmarkBase"
    "BenchmarkBase" <|-- "TaskEnvironments"
```

Sources: [evogym/envs/base.py:16-136](), [evogym/envs/base.py:381-424]()

### EvoGymBase

The `EvoGymBase` class serves as the foundation for all environments in Evolution Gym. It inherits from OpenAI Gym's `gym.Env` class and adds functionality specific to the Evolution Gym framework.

Key responsibilities:
- Initializing and maintaining the simulation (`EvoSim`)
- Providing rendering capabilities (`EvoViewer`)
- Defining the interface for stepping through the simulation
- Providing utility methods for accessing object positions, velocities, and orientations
- Offering helper functions for building observations

Sources: [evogym/envs/base.py:16-136]()

### BenchmarkBase

The `BenchmarkBase` class inherits from `EvoGymBase` and adds functionality specific to the benchmark environments included with Evolution Gym. Its main features include:
- Scaling observations and measurements by the voxel size
- Setting up the default viewer to track the robot
- Providing a common data path for simulation files

Sources: [evogym/envs/base.py:381-424]()

## Environment Categories

Evolution Gym provides a diverse set of environments organized into several categories, each focusing on different skills and challenges for soft robots.

```mermaid
graph TD
    subgraph "Environment Categories"
        Envs["Environments"]
        
        Envs --> Walking["Walking Environments<br>- Walker-v0<br>- BridgeWalker-v0<br>- CaveCrawler-v0"]
        Envs --> Jumping["Jumping Environments<br>- Jumper-v0"]
        Envs --> Flipping["Flipping Environments<br>- Flipper-v0"]
        Envs --> Balancing["Balancing Environments<br>- Balancer-v0<br>- Balancer-v1"]
        Envs --> Traversal["Traversal Environments<br>- UpStepper-v0<br>- DownStepper-v0<br>- ObstacleTraverser-v0/v1<br>- Hurdler-v0<br>- GapJumper-v0<br>- PlatformJumper-v0<br>- Traverser-v0"]
        Envs --> Manipulation["Manipulation Environments<br>- Lifter-v0<br>- Carrier-v0/v1<br>- Pusher-v0/v1<br>- BeamToppler-v0<br>- BeamSlider-v0<br>- Thrower-v0<br>- Catcher-v0"]
        Envs --> ShapeChanging["Shape-Changing Environments<br>- AreaMaximizer-v0<br>- AreaMinimizer-v0<br>- WingspanMazimizer-v0<br>- HeightMaximizer-v0"]
        Envs --> Climbing["Climbing Environments<br>- Climber-v0/v1/v2"]
        Envs --> MultiGoal["Multi-Goal Environments<br>- BidirectionalWalker-v0"]
    end
```

Sources: [evogym/envs/__init__.py:15-210]()

### Walking Environments

Environments focusing on basic locomotion across various terrains:
- `Walker-v0`: Walking on flat ground
- `BridgeWalker-v0`: Crossing a soft, deformable bridge
- `CaveCrawler-v0`: Navigating through cave-like passages

Sources: [evogym/envs/__init__.py:16-32]()

### Jumping Environments

Environments that require robots to perform jumping movements:
- `Jumper-v0`: Stationary jumping to reach maximum height

Sources: [evogym/envs/__init__.py:34-38]()

### Flipping Environments

Environments that require robots to perform flipping maneuvers:
- `Flipper-v0`: Performing continuous flips

Sources: [evogym/envs/__init__.py:40-44]()

### Balancing Environments

Environments focusing on maintaining stability:
- `Balancer-v0`: Balancing in place
- `Balancer-v1`: Balancing while jumping

Sources: [evogym/envs/__init__.py:46-56]()

### Traversal Environments

Environments requiring robots to navigate through complex terrain:
- `UpStepper-v0`: Climbing up steps
- `DownStepper-v0`: Descending steps
- `ObstacleTraverser-v0/v1`: Navigating bumpy terrain
- `Hurdler-v0`: Overcoming vertical barriers
- `GapJumper-v0`: Jumping across gaps
- `PlatformJumper-v0`: Jumping between floating platforms
- `Traverser-v0`: Navigating through a soup of blocks

Sources: [evogym/envs/__init__.py:58-104]()

### Manipulation Environments

Environments focusing on object manipulation:
- `Lifter-v0`: Lifting a small rectangle
- `Carrier-v0/v1`: Carrying objects to specific locations
- `Pusher-v0/v1`: Pushing objects
- `BeamToppler-v0`: Toppling a beam
- `BeamSlider-v0`: Sliding a beam
- `Thrower-v0`: Throwing a small rectangle
- `Catcher-v0`: Catching a falling object

Sources: [evogym/envs/__init__.py:107-159]()

### Shape-Changing Environments

Environments requiring robots to dynamically alter their morphology:
- `AreaMaximizer-v0`: Maximizing covered area
- `AreaMinimizer-v0`: Minimizing covered area
- `WingspanMazimizer-v0`: Maximizing horizontal span
- `HeightMaximizer-v0`: Maximizing vertical height

Sources: [evogym/envs/__init__.py:162-184]()

### Climbing Environments

Environments focusing on vertical climbing:
- `Climber-v0/v1/v2`: Climbing walls of varying difficulty

Sources: [evogym/envs/__init__.py:187-203]()

### Multi-Goal Environments

Environments with multiple objectives:
- `BidirectionalWalker-v0`: Walking in both directions

Sources: [evogym/envs/__init__.py:206-210]()

## Environment Interface

All environments in Evolution Gym share a common interface derived from the OpenAI Gym standard. This interface includes methods for interacting with the simulation and retrieving information about the environment state.

### Core Methods

| Method | Description | Return Type |
|--------|-------------|-------------|
| `step(action)` | Advances the simulation by one timestep using the provided action | `bool` indicating simulation stability |
| `reset(seed=None, options=None)` | Resets the simulation to its initial state | `None` |
| `render()` | Renders the current state of the simulation | Depends on render mode |
| `close()` | Cleans up resources | `None` |

Sources: [evogym/envs/base.py:43-63](), [evogym/envs/base.py:65-69](), [evogym/envs/base.py:91-116](), [evogym/envs/base.py:118-124]()

### Simulation Access Methods

| Method | Description | Return Type |
|--------|-------------|-------------|
| `sim` | Gets the environment's simulation object | `EvoSim` |
| `default_viewer` | Gets the environment's default viewer | `EvoViewer` |
| `get_time()` | Gets the current simulation time | `int` |
| `pos_at_time(time)` | Gets positions of all point-masses at a given time | `np.ndarray` |
| `vel_at_time(time)` | Gets velocities of all point-masses at a given time | `np.ndarray` |
| `object_pos_at_time(time, object_name)` | Gets positions of a specific object's point-masses | `np.ndarray` |
| `object_vel_at_time(time, object_name)` | Gets velocities of a specific object's point-masses | `np.ndarray` |
| `object_orientation_at_time(time, object_name)` | Gets orientation of a specific object | `float` |

Sources: [evogym/envs/base.py:71-89](), [evogym/envs/base.py:150-220]()

### Observation Helper Methods

Evolution Gym provides several helper methods to facilitate the construction of observations for reinforcement learning agents:

| Method | Description | Return Type |
|--------|-------------|-------------|
| `get_actuator_indices(robot_name)` | Gets indices of a robot's actuators | `np.ndarray` |
| `get_dim_action_space(robot_name)` | Gets dimension of a robot's action space | `int` |
| `get_pos_com_obs(object_name)` | Gets position of an object's center of mass | `np.ndarray` |
| `get_vel_com_obs(object_name)` | Gets velocity of an object's center of mass | `np.ndarray` |
| `get_relative_pos_obs(object_name)` | Gets positions of an object's points relative to its center of mass | `np.ndarray` |
| `get_ort_obs(object_name)` | Gets orientation of an object | `np.ndarray` |
| `get_floor_obs(object_name, terrain_list, sight_dist, sight_range)` | Gets observations about the terrain below an object | `np.ndarray` |
| `get_ceil_obs(object_name, terrain_list, sight_dist, sight_range)` | Gets observations about the terrain above an object | `np.ndarray` |

Sources: [evogym/envs/base.py:126-148](), [evogym/envs/base.py:222-379]()

## Using Environments

Environments in Evolution Gym follow the OpenAI Gym pattern, allowing them to be easily integrated with reinforcement learning frameworks.

### Creating an Environment

```python
import gymnasium as gym
import evogym

# Create an environment using the gym.make function
env = gym.make('Walker-v0')

# Reset the environment to get the initial observation
observation = env.reset()
```

### Interacting with an Environment

```python
# Run a simple loop to interact with the environment
for _ in range(1000):
    # Sample a random action
    action = env.action_space.sample()
    
    # Step the environment
    unstable = env.step(action)
    
    # Check if the simulation became unstable
    if unstable:
        observation = env.reset()
        
    # Render the environment
    env.render()
```

### Accessing Simulation Data

```python
# Get the current time in the simulation
time = env.get_time()

# Get the positions of the robot
robot_positions = env.object_pos_at_time(time, 'robot')

# Get the center of mass position of the robot
robot_com = env.get_pos_com_obs('robot')
```

## Environment Extensions

For information about creating custom environments, see [Creating Custom Environments](#3.3).

---

