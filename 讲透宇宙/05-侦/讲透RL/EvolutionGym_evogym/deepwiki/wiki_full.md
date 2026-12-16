# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/teaser-low-res.gif](images/teaser-low-res.gif)

</details>



Evolution Gym (EvoGym) is a large-scale benchmark framework for co-optimizing the design and control of soft robots. It provides a lightweight soft-body simulator wrapped with a gym-like interface designed for developing machine learning algorithms. This wiki page introduces Evolution Gym's core concepts, architecture, and capabilities.

For installation instructions, see [Installation](#1.1). For a quick introduction to get started with EvoGym, see [Quick Start](#1.2).

## Purpose and Features

Evolution Gym enables researchers and developers to:

- Design and test soft robots with different morphologies and materials
- Simulate soft robot physics accurately with a fast C++ physics engine
- Evaluate soft robot performance across diverse locomotion and manipulation tasks
- Implement various optimization algorithms to co-optimize robot design and control
- Visualize and analyze robot performance and behavior

The framework includes a suite of 32 distinct locomotion and manipulation benchmark tasks that range from basic walking to complex manipulation challenges.

Sources: [README.md:6-6]()

## System Architecture

Evolution Gym's architecture consists of several interrelated components that work together to provide a complete framework for soft robot simulation and optimization.

```mermaid
graph TD
    User["User Code"] --> |imports| EvoGym["Evolution Gym API"]
    
    subgraph "Core Components"
        EvoGym --> EvoWorld["EvoWorld"]
        EvoGym --> EvoSim["EvoSim"]
        EvoGym --> EvoViewer["EvoViewer"]
        EvoGym --> Environments["Environments"]
        
        EvoWorld --> |creates| SimWorld["Simulation World"]
        EvoSim --> |steps| SimWorld
        EvoViewer --> |renders| SimWorld
    end
    
    subgraph "Optimization Algorithms"
        OptAlgos["Optimization Algorithms"]
        PPO["PPO"] --> OptAlgos
        GA["Genetic Algorithms"] --> OptAlgos
        BO["Bayesian Optimization"] --> OptAlgos
        CPPN["CPPN-NEAT"] --> OptAlgos
    end
    
    User --> OptAlgos
    OptAlgos --> |uses| EvoGym
    
    subgraph "C++ Backend"
        CPPSim["C++ Simulator"]
        Physics["Physics Engine"]
        Rendering["Rendering Engine"]
        CPPSim --> Physics
        CPPSim --> Rendering
    end
    
    EvoSim --> |calls| CPPSim
    EvoViewer --> |calls| Rendering
```

**Core Components Diagram**

Sources: [README.md:6-12]()

The architecture consists of three main layers:
1. **Python API Layer**: Provides user-friendly interfaces through `EvoWorld`, `EvoSim`, and `EvoViewer` classes
2. **Optimization Layer**: Implements algorithms for co-optimizing robot design and control
3. **C++ Simulation Layer**: Powers the physics simulation and rendering with high performance

For more detailed information about the architecture, see [Architecture](#2).

## Core Components

Evolution Gym's functionality is built around three primary components:

### EvoWorld

`EvoWorld` is responsible for defining the simulation environment, including:
- Creating and managing the world geometry
- Defining material properties
- Placing obstacles and terrain features
- Loading robot designs into the simulation

### EvoSim

`EvoSim` handles the physics simulation:
- Running step-by-step physics simulation
- Managing robot control inputs
- Tracking object states and interactions
- Calculating physical responses to actions

### EvoViewer

`EvoViewer` provides visualization capabilities:
- Rendering the simulation in real-time
- Creating images or videos of simulations
- Supporting different rendering modes (human, rgb_array, etc.)
- Visualizing robot designs and environments

Sources: [README.md:147-159]()

For more details on these components, see [Core Components](#2.1).

## Environment System

Evolution Gym provides a gym-compatible environment system that allows robots to be evaluated on various tasks.

```mermaid
graph TD
    subgraph "Environment Hierarchy"
        GymEnv["gym.Env"]
        EvoGymBase["EvoGymBase"]
        BenchmarkBase["BenchmarkBase"]
        
        GymEnv --> EvoGymBase
        EvoGymBase --> BenchmarkBase
        
        BenchmarkBase --> WalkingEnvs["Walking Environments"]
        BenchmarkBase --> JumpingEnvs["Jumping Environments"]
        BenchmarkBase --> ClimbingEnvs["Climbing Environments"]
        BenchmarkBase --> BalancingEnvs["Balancing Environments"]
        BenchmarkBase --> ManipulationEnvs["Manipulation Environments"]
        BenchmarkBase --> ShapeEnvs["Shape-Changing Environments"]
    end
    
    subgraph "Environment Components"
        EvoWorld["EvoWorld"]
        Robot["Robot"]
        RewardFunc["Reward Function"]
        ObsSpace["Observation Space"]
        ActionSpace["Action Space"]
    end
    
    WalkingEnvs --> |uses| EvoWorld
    WalkingEnvs --> |contains| Robot
    WalkingEnvs --> |defines| RewardFunc
    WalkingEnvs --> |specifies| ObsSpace
    WalkingEnvs --> |specifies| ActionSpace
```

**Environment System Diagram**

Sources: [README.md:74-93]()

The environment system follows the Gymnasium (formerly Gym) interface standard, providing:
- Standard `reset()`, `step()`, and `render()` methods
- Custom observation and action spaces
- Task-specific reward functions
- Support for rendering in various modes

For more information about environments, see [Environments](#3).

## Optimization Capabilities

Evolution Gym supports several optimization algorithms for co-designing robot morphology and control:

| Algorithm | Primary Use | Description |
|-----------|-------------|-------------|
| PPO | Controller optimization | Proximal Policy Optimization for learning control policies |
| Genetic Algorithms | Design & control co-optimization | Evolutionary approach for optimizing robot designs and controllers |
| Bayesian Optimization | Design & control co-optimization | Sample-efficient optimization using probabilistic models |
| CPPN-NEAT | Design & control co-optimization | Neural network evolution for generating complex robot designs |

Sources: [README.md:117-125]()

The optimization process typically involves:
1. Creating initial robot designs
2. Evaluating designs in simulation
3. Optimizing controllers for specific designs
4. Iteratively improving designs based on performance
5. Co-evolving both design and control for optimal performance

For more details on optimization algorithms, see [Optimization Algorithms](#4).

## Tools and Utilities

Evolution Gym provides several tools to support robot design and experimentation:

### Design Tool

The Design Tool offers a graphical interface for creating custom robot designs and environments:
- Visual editing of robot morphologies
- Material property assignment
- Environment creation and configuration
- Export functionality for use in simulations

Sources: [README.md:137-142]()

### Visualization Tools

Evolution Gym includes utilities for visualizing robots and experiments:
- Real-time rendering during simulation
- Image and GIF generation for recording experiments
- Visualization of optimization progress
- Analysis tools for comparing robot performance

Sources: [README.md:111-114]()

For more information about these tools, see [Tutorials and Examples](#5).

## Example Usage

Here's a basic example of using Evolution Gym to create and simulate a robot:

```python
import gymnasium as gym
import evogym.envs
from evogym import sample_robot

# Create a random 5x5 robot
body, connections = sample_robot((5,5))

# Initialize environment with the robot
env = gym.make('Walker-v0', body=body, render_mode='human')
env.reset()

# Simulation loop
while True:
    action = env.action_space.sample()
    ob, reward, terminated, truncated, info = env.step(action)
    
    if terminated or truncated:
        env.reset()
```

Sources: [README.md:73-93]()

This example demonstrates:
1. Creating a random robot design
2. Loading it into a walking environment
3. Running a simulation with random control actions
4. Handling episode termination and resetting

## Conclusion

Evolution Gym provides a comprehensive framework for researching and developing soft robots through co-optimization of design and control. Its modular architecture, powerful simulation capabilities, and diverse task environments make it a valuable tool for advancing soft robotics research.

For further exploration, see the following wiki sections:
- [Architecture](#2) for detailed system design
- [Environments](#3) for available tasks and creating custom environments
- [Optimization Algorithms](#4) for implementing co-design algorithms
- [Tutorials and Examples](#5) for practical guidance and examples

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/teaser-low-res.gif](images/teaser-low-res.gif)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



This page provides detailed instructions for installing Evolution Gym (evogym), a benchmark for co-optimizing the design and control of soft robots. For an introduction to Evolution Gym and its capabilities, see [Overview](#1). For getting started with using Evolution Gym after installation, see [Quick Start](#1.2).

## Prerequisites

Before installing Evolution Gym, ensure your system meets the following requirements:

- Python 3.7 to 3.10 (Evolution Gym is not compatible with Python 3.11+ or 2.x)
- Operating system: Linux, macOS, or Windows
- For building from source: [CMake](https://cmake.org/download/)
- For Windows: [Visual Studio 2017](https://visualstudio.microsoft.com/vs/older-downloads/) build tools

Sources: [pyproject.toml:40-41](), [README.md:16-17](), [README.md:39-43]()

## Installation Methods

Evolution Gym can be installed either via pip or from source. The following diagram outlines the installation options:

```mermaid
flowchart TD
    start["Installation Options"]
    pip["Install via pip"]
    source["Install from source"]
    start --> pip
    start --> source
    
    pip --> prereq_pip["Ensure Python 3.7-3.10 is installed"]
    prereq_pip --> pip_install["pip install evogym --upgrade"]
    
    source --> prereq_source["Install Python 3.7-3.10, CMake, and platform-specific requirements"]
    prereq_source --> clone["git clone --recurse-submodules https://github.com/EvolutionGym/evogym.git"]
    clone --> pip_e["pip install -e ."]
    
    pip_install --> verify["Verify installation"]
    pip_e --> verify
    
    verify --> test["Run test script"]
```

### Pip Installation (Recommended)

The simplest way to install Evolution Gym is via pip:

```bash
pip install evogym --upgrade
```

This will install the core Evolution Gym package and its required dependencies (gymnasium and numpy).

Sources: [README.md:18-20](), [pyproject.toml:46-49]()

### Installation from Source

If your platform is not supported by the pre-built wheels or you need to modify the source code, you can install from source:

1. Clone the repository with submodules:
   ```bash
   git clone --recurse-submodules https://github.com/EvolutionGym/evogym.git
   ```

2. Navigate to the evogym directory and install:
   ```bash
   pip install -e .
   ```

Sources: [README.md:35-61]()

## Platform-Specific Requirements

### Linux

On Linux systems, you need to install additional packages for the rendering capabilities:

```bash
sudo apt-get install xorg-dev libglu1-mesa-dev
```

### Linux with Conda

If you encounter the error message: `libGL error: MESA-LOADER: failed to open iris: /usr/lib/dri/iris_dri.so`, run:

```bash
conda install -c conda-forge libstdcxx-ng
```

### macOS

No additional packages are required for macOS.

### Windows

On Windows, make sure you have Visual Studio 2017 build tools installed.

Sources: [README.md:29-33](), [README.md:51-55](), [README.md:99-103]()

## Structure of Evolution Gym Package

The following diagram shows the main components of the Evolution Gym package and their relationships:

```mermaid
flowchart TD
    evogym["evogym package"]
    core["Core Components"]
    envs["evogym.envs package"]
    simulator["evogym.simulator_cpp package"]
    
    evogym --> core
    evogym --> envs
    evogym --> simulator
    
    core --> evoworld["EvoWorld class"]
    core --> evosim["EvoSim class"]
    core --> evoviewer["EvoViewer class"]
    core --> utils["Utility functions"]
    
    envs --> environments["Environment definitions"]
    envs --> tasks["Benchmark tasks"]
    
    simulator --> physics["Physics engine (C++)"]
    simulator --> rendering["Rendering engine (C++)"]
    
    dependencies["Dependencies"]
    dependencies --> numpy["numpy<2.0.0"]
    dependencies --> gymnasium["gymnasium"]
    
    evogym --> dependencies
```

Sources: [pyproject.toml:6-9](), [pyproject.toml:46-49]()

## Verifying the Installation

After installation, you should verify that Evolution Gym works correctly on your system. There are two methods to do this:

### Method 1: Using the Example Script

If you installed from source or cloned the repository:

```bash
cd examples
python gym_test.py
```

### Method 2: Running a Python Snippet

You can also verify the installation by running the following Python code:

```python
import gymnasium as gym
import evogym.envs
from evogym import sample_robot

body, connections = sample_robot((5,5))
env = gym.make('Walker-v0', body=body, render_mode='human')
env.reset()

while True:
    action = env.action_space.sample()
    ob, reward, terminated, truncated, info = env.step(action)
    
    if terminated or truncated:
        env.reset()

env.close()
```

A window should open with a visualization of a random 5x5 robot in the Walking environment. The robot will take random actions. To close the window, terminate the process from your terminal.

Sources: [README.md:63-95]()

## Installing Additional Dependencies for Examples

To run the example scripts provided with Evolution Gym (such as optimization algorithms), you need to install additional dependencies:

```bash
pip install -r requirements.txt
```

This will install:
- neat-python (for CPPN-NEAT)
- GPyOpt (for Bayesian Optimization)
- stable-baselines3 (for PPO)
- imageio and pygifsicle (for saving results as GIFs)

Sources: [README.md:133-135](), [requirements.txt:1-5]()

## Headless Mode

Evolution Gym runs in headless mode by default, which is useful for servers without rendering capabilities. To ensure headless operation:

1. Create environments with `render_mode=None` (this is the default):
   ```python
   env = gym.make('Walker-v0', body=body, render_mode=None)
   ```

2. If using the low-level API, avoid calling the `EvoViewer.render()` method.

Sources: [README.md:145-159]()

## Troubleshooting

If you encounter issues during installation or running Evolution Gym, consider the following:

1. Ensure you have the correct Python version (3.7-3.10)
2. Check that all required system dependencies are installed
3. For Linux with Conda environments, install the `libstdcxx-ng` package from conda-forge
4. If building from source, ensure CMake is properly installed and in your PATH
5. For specific rendering issues, check that the appropriate graphics libraries are installed

If problems persist, check the [GitHub Issues page](https://github.com/EvolutionGym/evogym/issues) for known problems or to report a new issue.

Sources: [README.md:99-103]()

---

# Page: Quick Start

# Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/teaser-low-res.gif](images/teaser-low-res.gif)

</details>



This page provides a quick introduction to get you running your first Evolution Gym simulation. You'll learn how to create a robot, set up an environment, and run a simulation with minimal steps. For detailed installation instructions, refer to [Installation](#1.1).

## System Overview

Evolution Gym provides a lightweight soft-body simulator wrapped with a gym-like interface for developing learning algorithms. The framework allows for co-optimizing both the design and control of soft robots.

```mermaid
graph TD
    User["User Code"] --> |"imports"| EG["evogym"]
    EG --> EGym["gym.make()"]
    EG --> SR["sample_robot()"]
    
    EGym --> |"creates"| Env["Environment"]
    SR --> |"generates"| Robot["Robot Body"]
    Robot --> |"used by"| Env
    
    Env --> |"step()"| Sim["Simulation"]
    Env --> |"render()"| Vis["Visualization"]
    
    Sim --> |"returns"| Obs["Observations"]
    Sim --> |"returns"| Reward["Rewards"]
```

Sources: [README.md:6-12]()

## Basic Usage Flow

The typical workflow for using Evolution Gym involves:

```mermaid
sequenceDiagram
    participant User as "Your Code"
    participant Robot as "Robot Definition"
    participant Env as "Environment"
    participant Sim as "Simulator"
    
    User->>Robot: Create robot design
    User->>Env: Create environment with robot
    User->>Env: Reset environment
    loop Simulation Loop
        User->>Env: Generate action
        User->>Env: Step environment
        Env->>Sim: Process physics
        Sim->>Env: Update state
        Env->>User: Return observation, reward, etc.
        opt If terminated or truncated
            User->>Env: Reset environment
        end
    end
    User->>Env: Close environment
```

Sources: [README.md:73-93]()

## Running Your First Simulation

Here's a simple example to get started:

### 1. Create a Robot

Evolution Gym provides a `sample_robot()` function to generate random robot designs:

```python
from evogym import sample_robot

# Create a random 5x5 robot
body, connections = sample_robot((5,5))
```

### 2. Set Up the Environment

Use the standard Gymnasium interface to create an environment:

```python
import gymnasium as gym
import evogym.envs

# Create environment with our robot
env = gym.make('Walker-v0', body=body, render_mode='human')
```

### 3. Run the Simulation

Implement a simple simulation loop:

```python
# Initialize the environment
observation, info = env.reset()

while True:
    # Generate random actions
    action = env.action_space.sample()
    
    # Step the environment
    observation, reward, terminated, truncated, info = env.step(action)
    
    # Reset if the episode is over
    if terminated or truncated:
        observation, info = env.reset()
        
env.close()
```

Sources: [README.md:73-93]()

## Complete Example

Here's a full example that you can copy and run to test your installation:

```python
import gymnasium as gym
import evogym.envs
from evogym import sample_robot

if __name__ == '__main__':
    # Create a random robot
    body, connections = sample_robot((5,5))
    
    # Create environment with our robot
    env = gym.make('Walker-v0', body=body, render_mode='human')
    env.reset()

    while True:
        # Take random actions
        action = env.action_space.sample()
        ob, reward, terminated, truncated, info = env.step(action)

        if terminated or truncated:
            env.reset()

    env.close()
```

Sources: [README.md:73-93]()

## Environment Components

Evolution Gym environments consist of several key components:

| Component | Description |
|-----------|-------------|
| Robot body | The physical structure of the robot, composed of different materials |
| Action space | Space of possible actuator inputs for the robot |
| Observation space | State information returned by the environment |
| Reward function | Defines the goal for a specific task |
| Termination conditions | Determine when an episode ends |

Sources: [README.md:6](), [README.md:105-107]()

## Rendering Options

You can control how the simulation is visualized:

```python
# Human rendering (opens a window)
env = gym.make('Walker-v0', body=body, render_mode='human')

# RGB array rendering (returns an image)
env = gym.make('Walker-v0', body=body, render_mode='rgb_array')

# No rendering (for headless environments)
env = gym.make('Walker-v0', body=body, render_mode=None)
```

For servers without rendering capabilities, ensure you set `render_mode=None`.

Sources: [README.md:144-159]()

## Available Environments

Evolution Gym includes a variety of pre-built environments for different tasks:

| Category | Examples | Description |
|----------|----------|-------------|
| Locomotion | Walker-v0, BridgeWalker-v0 | Walking on different terrains |
| Manipulation | Carrier-v0, Pusher-v0 | Manipulating objects |
| Climbing | ClimberHorizontal-v0 | Climbing surfaces |
| Jumping | Jumper-v0 | Jumping to reach targets |
| Balancing | Balancer-v0 | Maintaining balance |

For a complete list, see [Available Environments](#3.2).

Sources: [README.md:6]()

## Next Steps

After completing this quick start guide, you might want to explore:

1. **Tutorials** - Follow the [tutorials](#5) for more detailed examples
2. **Creating Custom Environments** - Learn to [create your own environments](#3.3)
3. **Optimization Algorithms** - Use [optimization algorithms](#4) for co-designing robot morphology and control
4. **Design Tool** - Use the [Design Tool](#5.3) to create custom robots and environments visually

```mermaid
graph LR
    QS["Quick Start"] --> T["Tutorials"]
    QS --> CE["Custom Environments"]
    QS --> OA["Optimization Algorithms"]
    QS --> DT["Design Tool"]
    
    T --> API["Basic API Usage"]
    CE --> NE["New Environment Creation"]
    OA --> PPO["PPO Controller"]
    OA --> GA["Genetic Algorithms"]
    OA --> BO["Bayesian Optimization"]
    OA --> CN["CPPN-NEAT"]
```

Sources: [README.md:108-115](), [README.md:118-125](), [README.md:137-142]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evogym/simulator/SimulatorCPP/Environment.cpp](evogym/simulator/SimulatorCPP/Environment.cpp)
- [evogym/simulator/SimulatorCPP/Environment.h](evogym/simulator/SimulatorCPP/Environment.h)
- [evogym/simulator/SimulatorCPP/Interface.h](evogym/simulator/SimulatorCPP/Interface.h)
- [evogym/simulator/SimulatorCPP/Sim.cpp](evogym/simulator/SimulatorCPP/Sim.cpp)
- [evogym/simulator/SimulatorCPP/Sim.h](evogym/simulator/SimulatorCPP/Sim.h)
- [images/teaser-low-res.gif](images/teaser-low-res.gif)

</details>



This page provides an overview of Evolution Gym's architecture, explaining the system's major components and how they interact. The architecture is designed to provide a high-performance soft-body physics simulator (written in C++) with an intuitive Python interface for creating, simulating, and visualizing soft robots.

For details about specific core components, see [Core Components](#2.1). For information about the C++ simulator implementation, see [C++ Simulator](#2.2).

## System Layers

Evolution Gym is organized into a layered architecture that separates concerns between the user interface, the Python API, and the C++ simulation backend:

```mermaid
graph BT
    subgraph "User Layer"
        UserCode["User Code"]
        Examples["Example Scripts"]
        Tutorials["Tutorials"]
        OptScripts["Optimization Scripts"]
    end
    
    subgraph "Python API Layer"
        EvoWorldPy["EvoWorld"]
        EvoSimPy["EvoSim"]
        EvoViewerPy["EvoViewer"]
        EnvClasses["Environment Classes"]
    end
    
    subgraph "Python-C++ Binding Layer"
        PyBindings["simulator_cpp Module"]
    end
    
    subgraph "C++ Simulation Layer"
        SimCPP["Sim Class"]
        EnvironmentCPP["Environment Class"]
        PhysicsEngineCPP["PhysicsEngine Class"]
        ObjectsCPP["Simulation Objects"]
    end
    
    UserCode --> EvoWorldPy & EvoSimPy & EvoViewerPy & EnvClasses
    Examples --> EvoWorldPy & EvoSimPy & EvoViewerPy & EnvClasses
    Tutorials --> EvoWorldPy & EvoSimPy & EvoViewerPy & EnvClasses
    OptScripts --> EvoWorldPy & EvoSimPy & EvoViewerPy & EnvClasses
    
    EvoWorldPy & EvoSimPy & EvoViewerPy --> PyBindings
    
    PyBindings --> SimCPP
    
    SimCPP --> EnvironmentCPP
    EnvironmentCPP --> PhysicsEngineCPP
    EnvironmentCPP --> ObjectsCPP
```

Sources: [README.md:6-12](), [evogym/simulator/SimulatorCPP/Sim.h:1-61]()

## High-Level Component Architecture

The core components of Evolution Gym and their relationships are shown in the following diagram:

```mermaid
graph TD
    subgraph "Python API Components"
        EvoWorld["EvoWorld"]
        EvoSim["EvoSim"]
        EvoViewer["EvoViewer"]
        Environments["Gym Environments"]
    end
    
    subgraph "C++ Simulator Components"
        Sim["Sim Class"]
        Environment["Environment Class"]
        PhysicsEngine["PhysicsEngine Class"]
        Objects["SimObjects"]
        Camera["Camera"]
        Interface["Interface"]
    end
    
    EvoWorld --> |"creates/loads worlds"| Sim
    EvoSim --> |"steps simulation"| Sim
    EvoViewer --> |"renders simulation"| Interface
    Environments --> |"uses"| EvoWorld & EvoSim
    
    Sim --> |"manages"| Environment
    Sim --> |"creates objects"| Objects
    Environment --> |"simulates physics"| PhysicsEngine
    Environment --> |"contains"| Objects
    Interface --> |"references"| Sim
    Interface --> |"uses"| Camera
```

Sources: [evogym/simulator/SimulatorCPP/Sim.h:12-32](), [evogym/simulator/SimulatorCPP/Environment.h:26-116](), [evogym/simulator/SimulatorCPP/Interface.h:23-76]()

## Key Class Relationships

The diagram below shows the key class relationships in the C++ simulator:

```mermaid
classDiagram
    class Sim {
        +Environment environment
        +ObjectCreator creator
        +int sim_time
        +bool is_rendering_enabled
        +init(int x, int y)
        +step()
        +set_action(string robot_name, MatrixXd action)
        +read_robot_from_file()
        +read_object_from_file()
    }
    
    class Environment {
        +PhysicsEngine physics_handler
        +vector~SimObject*~ objects
        +map~string, int~ object_name_to_index
        +Matrix~double, 2, Dynamic~ points_pos
        +vector~Edge~ edges
        +init()
        +step()
        +set_robot_action()
        +create_points()
        +create_edges()
    }
    
    class PhysicsEngine {
        +resolve_collisions()
        +update_actuators()
        +step_rk4(double dt)
        +resolve_edge_constraints()
        +update_true_vel()
    }
    
    class SimObject {
        +bool is_robot
        +int min_point_index
        +int max_point_index
    }
    
    class Robot {
        +init()
        +get_actuator(int index)
        +get_actuator_indicies()
    }
    
    class Interface {
        +render(Camera camera)
        +show_debug_window()
        +hide_debug_window()
    }
    
    Sim *-- Environment : contains
    Sim -- Interface : renders through
    Environment *-- PhysicsEngine : uses
    Environment o-- "many" SimObject : contains
    SimObject <|-- Robot : extends
    Interface -- Camera : uses
```

Sources: [evogym/simulator/SimulatorCPP/Sim.cpp:8-180](), [evogym/simulator/SimulatorCPP/Environment.cpp:7-452]()

## Simulation Data Flow

The following diagram illustrates the data flow during a simulation step:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant EvoEnv as "EvoGym Environment"
    participant EvoSim as "EvoSim"
    participant PyBind as "simulator_cpp Module"
    participant SimCPP as "Sim Class (C++)"
    participant EnvCPP as "Environment Class (C++)"
    participant Physics as "PhysicsEngine"
    
    User->>EvoEnv: step(action)
    EvoEnv->>EvoSim: step(action)
    EvoSim->>PyBind: set_action(robot_name, action)
    PyBind->>SimCPP: set_action(robot_name, action)
    SimCPP->>EnvCPP: set_robot_action(robot_name, action)
    
    EvoSim->>PyBind: step()
    PyBind->>SimCPP: step()
    
    loop physics_updates_per_step times
        SimCPP->>EnvCPP: step()
        EnvCPP->>Physics: resolve_collisions()
        EnvCPP->>Physics: update_actuators()
        EnvCPP->>Physics: step_rk4(dt)
        EnvCPP->>Physics: resolve_edge_constraints()
        EnvCPP->>Physics: update_true_vel(dt)
    end
    
    SimCPP->>EnvCPP: save_snapshot(sim_time)
    SimCPP-->>PyBind: Return result
    PyBind-->>EvoSim: Return result
    EvoSim-->>EvoEnv: Return new state
    EvoEnv-->>User: Return observation, reward, done, truncated, info
```

Sources: [evogym/simulator/SimulatorCPP/Sim.cpp:105-115](), [evogym/simulator/SimulatorCPP/Environment.cpp:166-202]()

## Physical Model

Evolution Gym uses a mass-spring model for soft body simulation. The physical representation consists of:

```mermaid
graph LR
    subgraph "Physical Model"
        Points["Points (mass points)"]
        Edges["Edges (springs)"]
        Objects["SimObjects (collections of points and edges)"]
        Robots["Robots (SimObjects with actuators)"]
    end
    
    Points --> Edges
    Points & Edges --> Objects
    Objects --> Robots
```

Each point has:
- Position (2D vector)
- Velocity (2D vector)
- Mass
- Fixed status (boolean)

Each edge has:
- Two endpoints (point indices)
- Rest length
- Spring constant
- Actuation parameters (for robot actuators)

Sources: [evogym/simulator/SimulatorCPP/Environment.h:30-50]()

## Simulation Storage and History

Evolution Gym maintains simulation history through snapshots:

```mermaid
graph TD
    subgraph "Simulation History"
        Snapshots["Snapshots (indexed by sim_time)"]
        PointsPos["Points Positions"]
        PointsVel["Points Velocities"]
    end
    
    Environment["Environment"] --> |"save_snapshot()"| Snapshots
    Snapshots --> PointsPos
    Snapshots --> PointsVel
    
    Environment --> |"revert_to_snapshot()"| Snapshots
```

This allows the simulation to revert to previous states, which is useful for optimization algorithms that need to evaluate different designs or control policies from the same starting point.

Sources: [evogym/simulator/SimulatorCPP/Environment.h:63-64](), [evogym/simulator/SimulatorCPP/Environment.cpp:239-263]()

## Summary

Evolution Gym's architecture is designed to provide:

1. **Efficiency**: The physics simulation is implemented in C++ for performance.
2. **Usability**: A Python API provides a user-friendly interface.
3. **Compatibility**: The system follows the OpenAI Gym interface for reinforcement learning.
4. **Flexibility**: The architecture supports different optimization algorithms and rendering options.
5. **Modularity**: Clear separation between world definition, simulation, and visualization.

This architecture enables Evolution Gym to serve as a platform for co-optimizing the design and control of soft robots, supporting a variety of research and development approaches.

Sources: [README.md:6-12]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evogym/simulator/SimulatorCPP/Environment.cpp](evogym/simulator/SimulatorCPP/Environment.cpp)
- [evogym/simulator/SimulatorCPP/Environment.h](evogym/simulator/SimulatorCPP/Environment.h)
- [evogym/simulator/SimulatorCPP/Sim.cpp](evogym/simulator/SimulatorCPP/Sim.cpp)
- [evogym/simulator/SimulatorCPP/Sim.h](evogym/simulator/SimulatorCPP/Sim.h)
- [tutorials/basic_api.py](tutorials/basic_api.py)
- [tutorials/rendering_options.py](tutorials/rendering_options.py)

</details>



This document details the three fundamental components of the Evolution Gym framework: EvoWorld, EvoSim, and EvoViewer. These components form the backbone of the simulation pipeline and are essential for creating, simulating, and visualizing soft robots. For information about the C++ simulator implementation details, see [C++ Simulator](#2.2).

## Overview of Core Components

Evolution Gym provides a modular architecture with three primary Python classes that interface with the underlying C++ simulation engine:

```mermaid
graph TD
    subgraph "Python API Layer"
        EW["EvoWorld"]
        ES["EvoSim"]
        EV["EvoViewer"]
    end
    
    subgraph "C++ Simulator Layer"
        SIM["Simulator (C++)"]
        ENV["Environment"]
        PHYS["Physics Engine"]
        CAM["Camera/Rendering"]
    end
    
    EW --> |"Creates simulation world"| ENV
    ES --> |"Controls simulation"| SIM
    ES --> |"Steps physics"| PHYS
    EV --> |"Renders simulation"| CAM
    
    USER["User Code"] --> EW
    USER --> ES
    USER --> EV
```

Sources: [tutorials/basic_api.py:1-10](), [tutorials/rendering_options.py:1-26]()

## EvoWorld

`EvoWorld` is responsible for creating and configuring the simulated world, including:
- Creating the terrain and environmental objects
- Adding robots and other simulated objects
- Managing the physical structure of the world

### Creating a World

A world can be created from a JSON file or built programmatically:

```python
# Creating from JSON
world = EvoWorld.from_json("path/to/world.json")

# Adding a robot
world.add_from_array(
    name='robot', 
    structure=robot_structure, 
    x=3, 
    y=1, 
    connections=robot_connections)
```

Under the hood, `EvoWorld` uses the C++ `ObjectCreator` and `Environment` classes to initialize the simulation space and populate it with objects.

```mermaid
classDiagram
    class EvoWorld {
        +from_json(file_path)
        +add_from_array(name, structure, x, y, connections)
        +pretty_print()
    }
    
    class Environment {
        -points_pos
        -points_vel
        -edges
        -objects
        +create_points()
        +create_edges()
        +add_object_name()
    }
    
    class ObjectCreator {
        +read_object_from_file()
        +read_object_from_array()
        +init_grid()
    }
    
    EvoWorld --> Environment: creates
    EvoWorld --> ObjectCreator: uses
```

Sources: [tutorials/basic_api.py:6-20](), [evogym/simulator/SimulatorCPP/Environment.h:26-115]()

## EvoSim

`EvoSim` handles the simulation dynamics, including:
- Advancing the physics simulation
- Managing robot actions and control signals
- Tracking simulation state over time

### Basic Usage

A simulation is created using an `EvoWorld` instance and then stepped forward in time:

```python
# Create simulation
sim = EvoSim(world)
sim.reset()

# Apply actions and step simulation
sim.set_action('robot', action_values)
sim.step()
```

Internally, `EvoSim` interfaces with the C++ `Sim` class which manages the physics update loop and object interactions.

```mermaid
classDiagram
    class EvoSim {
        +__init__(world)
        +reset()
        +step()
        +set_action(robot_name, actions)
        +get_dim_action_space(robot_name)
    }
    
    class Sim {
        -environment: Environment
        -sim_time: int
        -physics_updates_per_step: int
        +step()
        +set_action(robot_name, action)
        +revert(sim_time)
    }
    
    class Environment {
        +step()
        +set_robot_action(robot_name, action)
        +save_snapshot(sim_time)
    }
    
    EvoSim --> Sim: controls
    Sim --> Environment: updates
```

Sources: [tutorials/basic_api.py:22-44](), [evogym/simulator/SimulatorCPP/Sim.h:12-58](), [evogym/simulator/SimulatorCPP/Sim.cpp:105-115]()

## EvoViewer

`EvoViewer` provides visualization capabilities for the simulation:
- Rendering the simulated world to screen or to a buffer
- Tracking specific objects in the simulation
- Configuring rendering options (speed, visual elements, etc.)

### Basic Usage

```python
# Create a viewer
viewer = EvoViewer(sim)
viewer.track_objects('robot', 'box')  # Track specific objects

# Render options
viewer.render('screen')  # Render to screen
img = viewer.render('img')  # Render to numpy array
```

The viewer provides various rendering options documented in the tutorial:

| Render Mode | Description |
|-------------|-------------|
| `'screen'`  | Renders to a debug window |
| `'img'`     | Returns a numpy array of the rendered frame |

Additional parameters can control visual elements and rendering speed:

```python
viewer.render(
    'screen', 
    verbose=True,
    hide_background=False,
    hide_grid=True,
    hide_edges=False,
    hide_voxels=False)
    
# Control rendering speed
viewer.set_target_rps(30)  # 30 renders per second
viewer.set_target_rps(None)  # Unlimited speed
```

```mermaid
classDiagram
    class EvoViewer {
        +__init__(sim)
        +track_objects(object_names)
        +render(mode, **kwargs)
        +set_target_rps(rps)
        +close()
    }
    
    class Camera {
        +render()
    }
    
    EvoViewer --> Camera: uses
    EvoViewer --> "Sim" : visualizes
```

Sources: [tutorials/rendering_options.py:25-83]()

## Component Interaction Flow

The following diagram illustrates the typical flow of operations when using Evolution Gym's core components:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant World as "EvoWorld"
    participant Sim as "EvoSim"
    participant Viewer as "EvoViewer"
    participant CPP as "C++ Backend"
    
    User->>World: Create world from JSON/array
    World->>CPP: Initialize environment
    User->>World: Add robot to world
    World->>CPP: Create robot structure
    
    User->>Sim: Create simulation
    Sim->>CPP: Initialize simulator
    User->>Sim: Reset simulation
    
    User->>Viewer: Create viewer
    Viewer->>CPP: Initialize rendering
    User->>Viewer: Track objects
    
    loop Simulation Loop
        User->>Sim: Set robot actions
        Sim->>CPP: Apply actions to actuators
        User->>Sim: Step simulation
        Sim->>CPP: Update physics
        User->>Viewer: Render simulation
        Viewer->>User: Return visualization
    end
```

Sources: [tutorials/basic_api.py:1-44](), [evogym/simulator/SimulatorCPP/Sim.cpp:101-115](), [evogym/simulator/SimulatorCPP/Environment.cpp:166-202]()

## Implementation Details

The three core components are Python classes that provide an interface to the underlying C++ simulation engine. The C++ backend is responsible for the computationally intensive physics simulation and rendering, while the Python interface provides a convenient API for users.

### C++ Backend Integration

```mermaid
graph TD
    subgraph "Python API"
        EW["EvoWorld"]
        ES["EvoSim"]
        EV["EvoViewer"]
    end
    
    subgraph "C++ Objects"
        ENV["Environment Class"]
        SIM["Sim Class"]
        OBJ["ObjectCreator Class"]
        PHY["PhysicsEngine Class"]
        CAM["Camera Class"]
    end
    
    EW --> OBJ
    EW --> ENV
    ES --> SIM
    SIM --> ENV
    ENV --> PHY
    EV --> CAM
    CAM --> SIM
```

Sources: [evogym/simulator/SimulatorCPP/Sim.h:12-58](), [evogym/simulator/SimulatorCPP/Environment.h:26-115]()

### World and Object Structure

The underlying environment stores several key data structures:

| Component | Description |
|-----------|-------------|
| Points | Position, velocity, and mass of all simulation points |
| Edges | Connections between points with spring properties |
| Objects | Collections of points and edges forming coherent objects |
| Robots | Special objects with actuators that can be controlled |

The simulation takes place in a 2D space, with objects composed of interconnected points that follow physics rules defined by the simulation engine.

Sources: [evogym/simulator/SimulatorCPP/Environment.h:30-45](), [evogym/simulator/SimulatorCPP/Environment.cpp:394-445]()

---

# Page: C++ Simulator

# C++ Simulator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evogym/simulator/SimulatorCPP/Environment.cpp](evogym/simulator/SimulatorCPP/Environment.cpp)
- [evogym/simulator/SimulatorCPP/Environment.h](evogym/simulator/SimulatorCPP/Environment.h)
- [evogym/simulator/SimulatorCPP/Interface.cpp](evogym/simulator/SimulatorCPP/Interface.cpp)
- [evogym/simulator/SimulatorCPP/PythonBindings.cpp](evogym/simulator/SimulatorCPP/PythonBindings.cpp)
- [evogym/simulator/SimulatorCPP/Sim.cpp](evogym/simulator/SimulatorCPP/Sim.cpp)
- [evogym/simulator/SimulatorCPP/Sim.h](evogym/simulator/SimulatorCPP/Sim.h)

</details>



The C++ Simulator is the core physics and rendering engine that powers Evolution Gym's soft robot simulations. It provides a high-performance backend for simulating the physics of soft robots and environments, with Python bindings that allow seamless integration with the rest of the Evolution Gym framework. For information about the Python interface to this simulator, see [Core Components](#2.1).

## Overview

The C++ Simulator is responsible for:
- Physics simulation of soft robots and environments
- Management of simulation objects, including creation and manipulation
- Storing and retrieving simulation state across time steps
- Rendering visualization of the simulation
- Providing a Python-accessible interface via bindings

The simulator implements a custom 2D physics engine optimized for the simulation of deformable soft bodies connected by springs, which is the foundation of Evolution Gym's soft robotics simulations.

## Architecture

The C++ Simulator is composed of several key components that work together to provide the simulation capabilities.

### Component Architecture

```mermaid
graph TD
    subgraph "C++ Simulator"
        Sim["Sim Class"]
        Env["Environment Class"]
        ObjCreator["ObjectCreator"]
        PhysicsEngine["PhysicsEngine"]
        Camera["Camera"]
        Interface["Interface/Viewer"]
        
        Sim --> Env
        Sim --> ObjCreator
        ObjCreator --> Env
        Env --> PhysicsEngine
        Interface --> Sim
        Interface --> Camera
    end
    
    subgraph "Python Bindings"
        PyBindings["Python Bindings"]
        SimCPP["simulator_cpp module"]
        
        PyBindings --> SimCPP
        SimCPP --> Sim
        SimCPP --> Interface
        SimCPP --> Camera
    end
    
    subgraph "Python API"
        EvoSim["EvoSim"]
        EvoWorld["EvoWorld"]
        EvoViewer["EvoViewer"]
        
        EvoSim --> SimCPP
        EvoWorld --> SimCPP
        EvoViewer --> SimCPP
    end
```

Sources: [evogym/simulator/SimulatorCPP/Sim.h:11-25](), [evogym/simulator/SimulatorCPP/Environment.h:26-38](), [evogym/simulator/SimulatorCPP/PythonBindings.cpp:14-60]()

### Data Flow

```mermaid
flowchart LR
    subgraph "Python Side"
        PyAction["Action Input"]
        PyWorld["World Definition"]
        PyRenderer["Rendering Request"]
        PyState["Simulation State"]
    end
    
    subgraph "C++ Simulator"
        Sim["Sim Class"]
        Env["Environment"]
        Robot["Robot Objects"]
        Point["Points"]
        Edge["Edges"]
        History["Snapshots"]
        Render["Interface/Viewer"]
    end
    
    PyWorld --> Sim
    Sim --> Env
    Env --> Point
    Env --> Edge
    Env --> Robot
    PyAction --> Sim --> Robot
    Env --> History
    History --> PyState
    Sim --> Render
    PyRenderer --> Render
```

Sources: [evogym/simulator/SimulatorCPP/Sim.cpp:8-46](), [evogym/simulator/SimulatorCPP/Environment.cpp:166-202]()

## Core Components

### Sim Class

The `Sim` class is the main entry point to the C++ simulator. It manages the simulation environment, objects, and provides methods for stepping the simulation forward in time.

Key responsibilities:
- Initializing the simulation grid
- Creating objects and robots from files or arrays
- Stepping the simulation forward
- Setting actions for robots
- Managing simulation time and history
- Providing access to object positions and velocities

```mermaid
classDiagram
    class Sim {
        +ObjectCreator creator
        +Environment environment
        +int sim_time
        +bool is_rendering_enabled
        +int physics_updates_per_step
        +init(int x, int y)
        +read_object_from_file(string file_name, string object_name, double x, double y)
        +read_robot_from_file(string file_name, string robot_name, double x, double y)
        +read_object_from_array(Matrix grid, Matrix connections, string object_name, double x, double y)
        +read_robot_from_array(Matrix grid, Matrix connections, string robot_name, double x, double y)
        +set_action(string robot_name, MatrixXd action)
        +step()
        +revert(long int sim_time)
        +get_time()
    }
```

Sources: [evogym/simulator/SimulatorCPP/Sim.h:12-58](), [evogym/simulator/SimulatorCPP/Sim.cpp:8-46]()

### Environment Class

The `Environment` class manages the actual physics simulation. It handles points, edges, objects, and physics calculations.

Key responsibilities:
- Maintaining the positions, velocities, and masses of all points
- Managing the connections (edges) between points
- Handling collisions and constraints
- Updating the simulation state based on physics
- Managing robot actuation
- Storing and retrieving snapshots of the simulation state

```mermaid
classDiagram
    class Environment {
        -PhysicsEngine physics_handler
        -Matrix points_pos
        -Matrix points_vel
        -Matrix points_mass
        -Matrix points_fixed
        -vector~Edge~ edges
        -vector~SimObject*~ objects
        -map~string, int~ object_name_to_index
        -map~long int, Snapshot~ history
        +init()
        +create_points(vector~Vector2d~* pos, vector~Vector2d~* vel, vector~double~* mass, vector~bool~* fixed)
        +create_edges(vector~Edge~* new_edges)
        +init_robot(string robot_name)
        +step()
        +set_robot_action(string robot_name, Matrix action)
        +save_snapshot(long int sim_time)
        +revert_to_snapshot(long int sim_time)
    }
```

Sources: [evogym/simulator/SimulatorCPP/Environment.h:26-115](), [evogym/simulator/SimulatorCPP/Environment.cpp:7-449]()

### Physics System

The physics system is implemented in the `PhysicsEngine` class (referenced in the Environment class). It handles:

- Force calculation and application
- Collision detection and resolution
- Constraint satisfaction for edges
- Integration of equations of motion (RK4 method)
- Actuator updates

The physics system uses an impulse-based method for handling collisions and a constraint-based approach for maintaining edge lengths.

### Object System

The simulator manages different types of objects:

1. **SimObject** - Base class for all simulation objects
2. **Robot** - A specialized object that can be controlled through actuation
3. **Boxel** - Fundamental building block of objects with different cell types:
   - CELL_FIXED - Fixed/immovable cells
   - CELL_RIGID - Rigid cells
   - CELL_SOFT - Deformable cells
   - CELL_ACT_H - Horizontally actuated cells
   - CELL_ACT_V - Vertically actuated cells

Objects are defined by a grid representation and connections between cells.

## Simulation Workflow

The typical workflow for using the C++ simulator involves:

1. Creating a `Sim` instance
2. Initializing the simulation with a grid size
3. Creating objects and robots from files or arrays
4. For each simulation step:
   - Setting actions for robots
   - Stepping the simulation forward
   - Retrieving the simulation state
5. Optionally rendering the simulation state

### Initialization Process

```mermaid
sequenceDiagram
    participant Python as "Python Code"
    participant Sim as "Sim"
    participant Environment as "Environment"
    participant Creator as "ObjectCreator"
    
    Python->>Sim: Create Sim instance
    Sim->>Environment: Initialize Environment
    Environment->>Environment: Create PhysicsEngine
    Python->>Sim: init(grid_x, grid_y)
    Sim->>Creator: init_grid()
    Python->>Sim: read_robot_from_file/array()
    Sim->>Creator: read_object_from_file/array()
    Creator->>Environment: create_points()
    Creator->>Environment: create_edges()
    Sim->>Environment: init_robot()
    Sim->>Environment: save_snapshot(0)
```

Sources: [evogym/simulator/SimulatorCPP/Sim.cpp:8-46](), [evogym/simulator/SimulatorCPP/Environment.cpp:7-24]()

### Simulation Step Process

```mermaid
sequenceDiagram
    participant Python as "Python Code"
    participant Sim as "Sim"
    participant Environment as "Environment"
    participant Physics as "PhysicsEngine"
    
    Python->>Sim: set_action(robot_name, action)
    Sim->>Environment: set_robot_action(robot_name, action)
    Environment->>Physics: update_actuator_goals()
    Python->>Sim: step()
    
    loop For physics_updates_per_step iterations
        Sim->>Environment: step()
        Environment->>Physics: resolve_collisions()
        Environment->>Physics: update_actuators()
        Environment->>Physics: step_rk4()
        Environment->>Physics: resolve_edge_constraints()
        Environment->>Physics: update_true_vel()
    end
    
    Sim->>Sim: sim_time++
    Sim->>Environment: save_snapshot(sim_time)
    Python->>Sim: get_time()
    Python->>Sim: pos_at_time(sim_time)
    Sim->>Environment: get_pos_at_time(sim_time)
    Environment-->>Python: Return position matrix
```

Sources: [evogym/simulator/SimulatorCPP/Sim.cpp:101-115](), [evogym/simulator/SimulatorCPP/Environment.cpp:166-202]()

## State Management and History

The simulator maintains a history of simulation states using the `Snapshot` system. Each snapshot contains:
- The positions of all points at a specific time
- The velocities of all points at that time
- The simulation time

This allows for:
- Retrieving the state at any previous time point
- Reverting the simulation to a previous state
- Analyzing the movement of objects over time

Key methods:
- `save_snapshot(sim_time)` - Saves the current state at the given time
- `revert_to_snapshot(sim_time)` - Reverts the simulation to the state at the given time
- `get_pos_at_time(sim_time)` - Gets the positions at the given time
- `get_vel_at_time(sim_time)` - Gets the velocities at the given time

Sources: [evogym/simulator/SimulatorCPP/Environment.cpp:239-286]()

## Rendering System

The rendering system is implemented in the `Interface` class (also called `Viewer` in the Python bindings). It provides visualization of the simulation state.

Key features:
- Grid rendering
- Edge rendering
- Boxel rendering with color coding for different cell types
- Camera control for view position and scale
- Image capture for headless rendering

The rendering system uses OpenGL to draw the simulation elements.

## Python Interface

The C++ simulator is exposed to Python through the `simulator_cpp` module using pybind11.

```mermaid
classDiagram
    class simulator_cpp {
        +Sim
        +Viewer
        +Camera
    }
    
    class Sim {
        +init(int x, int y)
        +read_object_from_file(string file_name, string object_name, double x, double y)
        +read_robot_from_file(string file_name, string robot_name, double x, double y)
        +step()
        +set_action(string robot_name, action)
    }
    
    class Viewer {
        +init()
        +render(camera, hide_background, hide_grid, hide_edges, hide_boxels, dont_clear)
        +show_debug_window()
        +hide_debug_window()
    }
    
    class Camera {
        +set_pos(double x, double y)
        +set_size(double x, double y)
        +set_resolution(double x, double y)
        +get_image()
    }
    
    simulator_cpp --> Sim
    simulator_cpp --> Viewer
    simulator_cpp --> Camera
```

Sources: [evogym/simulator/SimulatorCPP/PythonBindings.cpp:14-60]()

### Key Bindings

The Python bindings expose the following key classes:

1. **Sim** - The main simulation class
   - Methods for initialization, object creation, stepping, etc.

2. **Viewer** - For rendering the simulation
   - Methods for initializing rendering, showing/hiding windows, etc.

3. **Camera** - For controlling the view
   - Methods for setting position, size, resolution, etc.

These bindings allow the Python code to control the simulation, create objects, step the simulation, and visualize the results.

## Conclusion

The C++ Simulator is a critical component of Evolution Gym, providing the underlying physics engine and rendering capabilities necessary for simulating soft robots. It is designed to be efficient, flexible, and accessible from Python, allowing users to focus on robot design and control algorithms while the C++ backend handles the complex physics calculations.

To learn about the Python interfaces that use this simulator, see [Core Components](#2.1) and [Rendering System](#2.3).

---

# Page: Rendering System

# Rendering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evogym/simulator/SimulatorCPP/Interface.cpp](evogym/simulator/SimulatorCPP/Interface.cpp)
- [evogym/viewer.py](evogym/viewer.py)
- [tutorials/basic_api.py](tutorials/basic_api.py)
- [tutorials/rendering_options.py](tutorials/rendering_options.py)

</details>



The Evolution Gym rendering system enables visualization of simulations for debugging, analysis, and creating videos. This document covers the components, architecture, and usage of the rendering system that displays the simulated robots and environments.

## Overview

The rendering system consists of a Python interface (`EvoViewer`) that communicates with a C++ backend to provide efficient OpenGL-based rendering. It supports various rendering modes, visual customization options, camera controls, and automatic object tracking.

```mermaid
graph TD
    subgraph "Python Layer"
        EvoViewer["EvoViewer Class"]
        Timer["Timer Class"]
    end
    
    subgraph "Python/C++ Binding Layer"
        CPPViewer["Viewer (C++ Binding)"]
        CPPCamera["Camera (C++ Binding)"]
    end
    
    subgraph "C++ Layer"
        Interface["Interface Class"]
        OpenGL["OpenGL Rendering"]
        GLFW["GLFW Window Management"]
    end
    
    EvoViewer --> CPPViewer
    EvoViewer --> CPPCamera
    CPPViewer --> Interface
    CPPCamera --> Interface
    Interface --> OpenGL
    Interface --> GLFW
    
    EvoViewer --> Timer
```

Sources: [evogym/viewer.py:10-420](), [evogym/simulator/SimulatorCPP/Interface.cpp:1-602]()

## Architecture Components

### EvoViewer Class

The `EvoViewer` class is the primary Python interface for rendering simulations. It wraps the C++ rendering components and provides a user-friendly API.

```mermaid
classDiagram
    class EvoViewer {
        -EvoSim _sim
        -boolean _has_init_viewer
        -boolean _has_init_screen_camera
        -boolean _has_init_img_camera
        -boolean _is_showing_debug_window
        -list _tracking_objects
        -Timer _timer
        -Camera screen_camera
        -Camera img_camera
        -Viewer _viewer
        +__init__(sim_to_view, target_rps, pos, view_size, resolution)
        +set_pos(pos)
        +set_view_size(view_size)
        +set_resolution(resolution)
        +set_target_rps(target_rps)
        +show_debug_window()
        +hide_debug_window()
        +close()
        +track_objects(*objects)
        +set_tracking_settings(**settings)
        +render(mode, verbose, hide_background, hide_grid, hide_edges, hide_voxels)
        -_update_tracking()
        -_init_screen_camera()
        -_init_img_camera()
        -_init_viewer()
    }
```

Sources: [evogym/viewer.py:10-419]()

### Main Rendering Pipeline

The rendering process follows these steps:

```mermaid
sequenceDiagram
    participant User
    participant EvoViewer
    participant Viewer
    participant Camera
    participant Interface
    participant OpenGL
    
    User->>EvoViewer: render(mode='screen')
    EvoViewer->>EvoViewer: _init_viewer() if needed
    EvoViewer->>EvoViewer: _update_tracking()
    
    alt mode is 'screen' or 'human'
        EvoViewer->>EvoViewer: _init_screen_camera() if needed
        EvoViewer->>Viewer: render(screen_camera, render_settings)
        Viewer->>Interface: render(camera, render_settings)
    else mode is 'img' or 'rgb_array'
        EvoViewer->>EvoViewer: _init_img_camera() if needed
        EvoViewer->>Viewer: render(img_camera, render_settings)
        Viewer->>Interface: render(camera, render_settings)
        Interface->>Camera: get_image()
        Camera->>EvoViewer: return numpy array
    end
    
    Interface->>OpenGL: render grid, boxels, edges
    EvoViewer->>User: return image if mode is 'img' or 'rgb_array'
```

Sources: [evogym/viewer.py:197-265](), [evogym/simulator/SimulatorCPP/Interface.cpp:55-135]()

## Key Features

### Rendering Modes

The rendering system supports two primary modes:

1. **Debug Window Mode** (`'screen'` or `'human'`)
   - Renders to an interactive window
   - Useful for real-time debugging and visualization

2. **Image Array Mode** (`'img'` or `'rgb_array'`)
   - Returns a NumPy array representing the rendered image
   - Useful for recording videos or further image processing

```python
# Render to debug window
viewer.render('screen')

# Render to numpy array
img = viewer.render('img')
```

Sources: [evogym/viewer.py:197-265](), [tutorials/rendering_options.py:57-66]()

### Visual Customization Options

The rendering system allows customization of visual elements through parameters to the `render()` method:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `hide_background` | bool | False | Hide the cream-colored background |
| `hide_grid` | bool | False | Hide the background grid |
| `hide_edges` | bool | False | Hide edges around objects |
| `hide_voxels` | bool | False | Hide voxels (boxels) |

```python
# Render with custom options
viewer.render(
    'screen',
    hide_background=False,
    hide_grid=True,
    hide_edges=False,
    hide_voxels=False
)
```

Sources: [evogym/viewer.py:197-265](), [tutorials/rendering_options.py:69-76]()

### Camera Control

The camera system controls what's visible in the rendered output:

```mermaid
graph LR
    subgraph "Camera Parameters"
        Position["Position (x,y)"]
        ViewSize["View Size (width,height)"]
        Resolution["Resolution (pixels)"]
    end
    
    subgraph "Methods"
        SetPos["set_pos()"]
        SetViewSize["set_view_size()"]
        SetResolution["set_resolution()"]
    end
    
    Position --> SetPos
    ViewSize --> SetViewSize
    Resolution --> SetResolution
    
    SetPos --> Camera
    SetViewSize --> Camera
    SetResolution --> Camera
    
    Camera["Camera Object"]
```

Sources: [evogym/viewer.py:53-108](), [evogym/simulator/SimulatorCPP/Interface.cpp:390-411]()

#### Parameter Details:

- **Position (`pos`)**: The (x,y) coordinates of the camera in the simulation world (measured in voxels)
- **View Size (`view_size`)**: The width and height of the viewbox (how much of the world is visible, measured in voxels)
- **Resolution (`resolution`)**: The pixel dimensions of the rendered output

```python
# Create viewer with custom camera settings
viewer = EvoViewer(
    sim,
    pos=(10, 5),        # Position: (x=10, y=5)
    view_size=(30, 15), # View size: 30x15 voxels
    resolution=(800, 400) # Resolution: 800x400 pixels
)

# Adjust camera settings after creation
viewer.set_pos((12, 6))
viewer.set_view_size((40, 20))
viewer.set_resolution((1200, 600))
```

Sources: [evogym/viewer.py:21-50]()

### Object Tracking

The rendering system can automatically track objects by adjusting the camera position and view size:

```python
# Track specific objects
viewer.track_objects('robot', 'box')

# Customize tracking behavior
viewer.set_tracking_settings(
    padding=(5, 3),     # Padding around tracked objects
    scale=(0.2, 0.2),   # Additional scaling of view size
    lock_x=False,       # Don't lock X position
    lock_y=5.0,         # Lock Y position to 5.0
    lock_width=False,   # Don't lock view width
    lock_height=10.0    # Lock view height to 10.0
)
```

When tracking is enabled, the camera automatically follows the specified objects in the simulation, maintaining them within the view.

Sources: [evogym/viewer.py:144-196](), [evogym/viewer.py:267-388]()

### Rendering Speed Control

The system allows controlling the rendering speed:

```python
# Set target rendering speed (frames per second)
viewer.set_target_rps(30)  # 30 frames per second

# Render as fast as possible
viewer.set_target_rps(None)
```

Sources: [evogym/viewer.py:110-121](), [tutorials/rendering_options.py:42-43]()

## Rendering Implementation Details

The actual rendering is performed by the C++ `Interface` class, which uses OpenGL to draw:

1. **Grid**: A grid representing the simulation world space
2. **Boxels (Voxels)**: The boxes that make up the objects in the simulation
3. **Edges**: The edges connecting the boxes together

Different voxel types (fixed, rigid, soft, actuated) are rendered with appropriate colors to visually distinguish them.

```mermaid
graph TB
    subgraph "Render Process"
        setupCamera["Set Up Camera"]
        setBackground["Set Background Color"]
        renderGrid["Render Grid Lines"]
        renderBoxels["Render Boxels"]
        renderEdges["Render Edges"]
        finishRender["Flush/Finish Rendering"]
    end
    
    setupCamera --> setBackground
    setBackground --> renderGrid
    renderGrid --> renderBoxels
    renderBoxels --> renderEdges
    renderEdges --> finishRender
```

Sources: [evogym/simulator/SimulatorCPP/Interface.cpp:55-135]()

## Usage Examples

### Basic Rendering

```python
from evogym import EvoWorld, EvoSim, EvoViewer

# Create world and simulation
world = EvoWorld.from_json('world_data/simple_environment.json')
sim = EvoSim(world)
sim.reset()

# Create viewer
viewer = EvoViewer(sim)

# Main simulation loop
for i in range(500):
    sim.step()
    viewer.render('screen')  # Render to debug window
    
# Close viewer when done
viewer.close()
```

Sources: [tutorials/basic_api.py:1-45]()

### Advanced Rendering Options

```python
# Render to a numpy array and display with OpenCV
img = viewer.render('img')
img = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)
cv2.imshow("Open CV Window", img)

# Render with custom visual options
img = viewer.render(
    'screen', 
    verbose=True,              # Print rendering speed
    hide_background=False,     # Show background
    hide_grid=True,            # Hide grid
    hide_edges=False,          # Show edges
    hide_voxels=False          # Show voxels
)

# Render as fast as possible
viewer.set_target_rps(None)
viewer.render('screen', verbose=True)
```

Sources: [tutorials/rendering_options.py:56-80]()

## Conclusion

The Evolution Gym rendering system provides a flexible and efficient way to visualize simulations. The system is designed with a Python interface that communicates with a C++ backend for optimal performance. It supports different rendering modes, visual customization options, camera control, and automatic object tracking.

For more information about visualizing experiments and using other visualization tools, see [Visualization Tools](#5.2).

---

# Page: Environments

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

# Page: Environment Base Classes

# Environment Base Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evogym/envs/base.py](evogym/envs/base.py)

</details>



This page documents the base classes that all environments in Evolution Gym inherit from: `EvoGymBase` and `BenchmarkBase`. These classes provide the foundation for creating simulation environments for soft robots, with standardized interfaces for simulation control, rendering, and observation generation. For information about specific available environments, see [Available Environments](#3.2).

## Class Hierarchy

The environment base classes in Evolution Gym follow a clear inheritance pattern that builds upon the OpenAI Gym (now Gymnasium) API.

```mermaid
classDiagram
    "gym.Env" <|-- "EvoGymBase"
    "EvoGymBase" <|-- "BenchmarkBase"
    "BenchmarkBase" <|-- "TaskSpecificEnvironments"
    
    class "gym.Env" {
        +step()
        +reset()
        +render()
        +close()
    }
    
    class "EvoGymBase" {
        -EvoSim _sim
        -EvoViewer _default_viewer
        -str _render_mode
        -Dict _render_options
        +step(action)
        +reset(seed, options)
        +render()
        +close()
        +get_time()
        +observation_helper_methods()
    }
    
    class "BenchmarkBase" {
        +DATA_PATH
        +VOXEL_SIZE = 0.1
        +scaled_observation_methods()
    }
    
    class "TaskSpecificEnvironments" {
        +observation_space
        +action_space
        +task_specific_methods()
    }
```

Sources: [evogym/envs/base.py:16-381](), [evogym/envs/base.py:381-424]()

## EvoGymBase Class

`EvoGymBase` is the primary base class for all environments in Evolution Gym. It inherits from `gym.Env` and implements the standard Gym interface while adding Evolution Gym-specific functionality.

### Initialization and Core Properties

`EvoGymBase` initializes with an `EvoWorld` object that defines the voxel layout of the environment. It creates an `EvoSim` instance for simulation and an `EvoViewer` for rendering.

```mermaid
flowchart LR
    "EvoGymBase" --> "EvoSim" --> "Physics"
    "EvoGymBase" --> "EvoViewer" --> "Rendering"
    "EvoWorld" --> "EvoSim"
```

Sources: [evogym/envs/base.py:28-42]()

Key properties:
- `_sim`: An instance of `EvoSim` that handles the physics simulation
- `_default_viewer`: An instance of `EvoViewer` for rendering the simulation
- `_render_mode`: Rendering mode (screen, human, img, rgb_array)
- `_render_options`: Dictionary of rendering options

### Core Methods

The `EvoGymBase` class implements several core methods required by the Gym API:

| Method | Description |
|--------|-------------|
| `step(action)` | Applies actions to robots and steps the simulation forward |
| `reset(seed, options)` | Resets the simulation to its initial state |
| `render()` | Renders the simulation according to render options |
| `close()` | Closes the simulation and viewer |

Sources: [evogym/envs/base.py:43-124]()

### Environment State Access Methods

`EvoGymBase` provides methods to access the current state of the simulation:

| Method | Returns |
|--------|---------|
| `get_time()` | Current simulation time |
| `pos_at_time(time)` | Positions of all point-masses at given time |
| `vel_at_time(time)` | Velocities of all point-masses at given time |
| `object_pos_at_time(time, object_name)` | Positions of point-masses in a specific object |
| `object_vel_at_time(time, object_name)` | Velocities of point-masses in a specific object |
| `object_orientation_at_time(time, object_name)` | Orientation of a specific object |

Sources: [evogym/envs/base.py:150-220]()

### Observation Helper Methods

`EvoGymBase` includes several helper methods for constructing observations:

```mermaid
flowchart TD
    "Observation_Helpers" --> "get_pos_com_obs"["get_pos_com_obs(object_name)"]
    "Observation_Helpers" --> "get_vel_com_obs"["get_vel_com_obs(object_name)"]
    "Observation_Helpers" --> "get_relative_pos_obs"["get_relative_pos_obs(object_name)"]
    "Observation_Helpers" --> "get_ort_obs"["get_ort_obs(object_name)"]
    "Observation_Helpers" --> "get_floor_obs"["get_floor_obs(object_name, terrain_list, sight_dist, sight_range)"]
    "Observation_Helpers" --> "get_ceil_obs"["get_ceil_obs(object_name, terrain_list, sight_dist, sight_range)"]
    
    "get_pos_com_obs" --> "Center_of_Mass_Position"
    "get_vel_com_obs" --> "Center_of_Mass_Velocity"
    "get_relative_pos_obs" --> "Positions_Relative_to_COM"
    "get_ort_obs" --> "Object_Orientation"
    "get_floor_obs" --> "Terrain_Below_Object"
    "get_ceil_obs" --> "Terrain_Above_Object"
```

Sources: [evogym/envs/base.py:222-379]()

These helper methods make it easier for environment subclasses to construct observation spaces that include various aspects of the simulation state:

- `get_pos_com_obs`: Returns the position of an object's center of mass
- `get_vel_com_obs`: Returns the velocity of an object's center of mass
- `get_relative_pos_obs`: Returns positions of an object's point masses relative to its center of mass
- `get_ort_obs`: Returns the orientation of an object
- `get_floor_obs`: Returns observations about terrain below an object
- `get_ceil_obs`: Returns observations about terrain above an object

## BenchmarkBase Class

`BenchmarkBase` extends `EvoGymBase` to provide additional functionality for benchmark environments in Evolution Gym.

### Key Features

1. **Automatic Robot Tracking**: Automatically tracks objects named 'robot' in the viewer
2. **Measurement Scaling**: Scales all position and velocity measurements by `VOXEL_SIZE` (0.1)
3. **Data Path Configuration**: Defines a standard path for simulation files

Sources: [evogym/envs/base.py:381-395]()

### Overridden Methods

`BenchmarkBase` overrides several methods from `EvoGymBase` to apply scaling:

| Method | Description |
|--------|-------------|
| `pos_at_time` | Scales positions by `VOXEL_SIZE` |
| `vel_at_time` | Scales velocities by `VOXEL_SIZE` |
| `object_pos_at_time` | Scales object positions by `VOXEL_SIZE` |
| `object_vel_at_time` | Scales object velocities by `VOXEL_SIZE` |
| `get_pos_com_obs` | Scales center of mass position by `VOXEL_SIZE` |
| `get_vel_com_obs` | Scales center of mass velocity by `VOXEL_SIZE` |
| `get_relative_pos_obs` | Scales relative positions by `VOXEL_SIZE` |
| `get_floor_obs` | Scales floor observations by `VOXEL_SIZE` |
| `get_ceil_obs` | Scales ceiling observations by `VOXEL_SIZE` |

Sources: [evogym/envs/base.py:396-424]()

## Environment Base Classes in the Broader System

The environment base classes are a crucial part of Evolution Gym's architecture, connecting the user-facing environment API with the underlying simulation system.

```mermaid
flowchart TD
    subgraph "Task-Specific Environments"
        "WalkingEnvs"
        "JumpingEnvs"
        "ClimbingEnvs"
        "Other Tasks"
    end
    
    subgraph "Environment Base Classes"
        "BenchmarkBase"
        "EvoGymBase"
    end
    
    subgraph "Core Components"
        "EvoWorld"
        "EvoSim"
        "EvoViewer"
    end
    
    subgraph "C++ Backend"
        "simulator_cpp"
        "Physics Engine"
        "Rendering Engine"
    end
    
    "WalkingEnvs" --> "BenchmarkBase"
    "JumpingEnvs" --> "BenchmarkBase"
    "ClimbingEnvs" --> "BenchmarkBase"
    "Other Tasks" --> "BenchmarkBase"
    
    "BenchmarkBase" --> "EvoGymBase"
    "EvoGymBase" --> "EvoWorld"
    "EvoGymBase" --> "EvoSim"
    "EvoGymBase" --> "EvoViewer"
    
    "EvoSim" --> "simulator_cpp"
    "EvoViewer" --> "simulator_cpp"
    "simulator_cpp" --> "Physics Engine"
    "simulator_cpp" --> "Rendering Engine"
```

Sources: [evogym/envs/base.py:16-424]()

## Key Workflows

### Environment Stepping

The typical workflow for stepping an environment involves:

1. Creating actions for each robot in the environment
2. Passing these actions to the `step()` method of the environment
3. The environment applies the actions through `EvoSim`
4. The simulation advances by one timestep
5. The environment computes observations and rewards based on the new state

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Env as "Environment"
    participant Base as "EvoGymBase"
    participant Sim as "EvoSim"
    
    User->>Env: step(actions)
    Env->>Base: step(actions)
    loop For each robot
        Base->>Sim: set_action(robot_name, action)
    end
    Base->>Sim: step()
    Sim-->>Base: done (stability flag)
    Base->>Env: done
    Env->>Env: compute observations & reward
    Env-->>User: observations, reward, terminated, truncated, info
```

Sources: [evogym/envs/base.py:43-63]()

### Creating Custom Environments

To create a custom environment, users typically:

1. Inherit from `BenchmarkBase` (or `EvoGymBase` if scaling is not needed)
2. Define `__init__`, `reset`, and `step` methods
3. Define observation and action spaces
4. Implement reward function
5. Use helper methods from the base classes to construct observations

For more details on creating custom environments, see [Creating Custom Environments](#3.3).

---

# Page: Available Environments

# Available Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evogym/envs/__init__.py](evogym/envs/__init__.py)
- [evogym/envs/balance.py](evogym/envs/balance.py)
- [evogym/envs/change_shape.py](evogym/envs/change_shape.py)
- [evogym/envs/climb.py](evogym/envs/climb.py)
- [evogym/envs/flip.py](evogym/envs/flip.py)
- [evogym/envs/jump.py](evogym/envs/jump.py)

</details>



## Purpose and Scope

This page documents all the built-in environments available in Evolution Gym, their categories, and key characteristics. Each environment defines a specific task that a soft robot can attempt to solve. For information about the base classes that these environments inherit from, see [Environment Base Classes](#3.1), and for creating your own custom environments, see [Creating Custom Environments](#3.3).

## Environment Categories Overview

Evolution Gym provides a diverse range of environments that test different robotic capabilities. These environments are organized into categories based on the type of task they represent.

```mermaid
graph TD
    subgraph "Environment Categories"
        Locomotion["Locomotion Environments"]
        Jumping["Jumping Environments"]
        Climbing["Climbing Environments"]
        Balancing["Balancing Environments"]
        Flipping["Flipping Environment"]
        Manipulation["Manipulation Environments"]
        ShapeChanging["Shape-Changing Environments"]
        MultiGoal["Multi-Goal Environments"]
    end
    
    Locomotion --- WalkingEnvs["Walker-v0<br>BridgeWalker-v0<br>CaveCrawler-v0"]
    Locomotion --- TraverseEnvs["ObstacleTraverser-v0/v1<br>UpStepper-v0<br>DownStepper-v0<br>Hurdler-v0<br>GapJumper-v0<br>PlatformJumper-v0<br>Traverser-v0"]
    
    Jumping --- JumpEnvs["Jumper-v0"]
    
    Climbing --- ClimbEnvs["Climber-v0<br>Climber-v1<br>Climber-v2"]
    
    Balancing --- BalanceEnvs["Balancer-v0<br>Balancer-v1"]
    
    Flipping --- FlipEnvs["Flipper-v0"]
    
    Manipulation --- CarryEnvs["Lifter-v0<br>Carrier-v0<br>Carrier-v1"]
    Manipulation --- MoveEnvs["Pusher-v0<br>Pusher-v1<br>BeamToppler-v0<br>BeamSlider-v0"]
    Manipulation --- ThrowEnvs["Thrower-v0<br>Catcher-v0"]
    
    ShapeChanging --- AreaEnvs["AreaMaximizer-v0<br>AreaMinimizer-v0"]
    ShapeChanging --- DimensionEnvs["WingspanMazimizer-v0<br>HeightMaximizer-v0"]
    
    MultiGoal --- BiEnvs["BidirectionalWalker-v0"]
```

Sources: [evogym/envs/__init__.py:2-11]()

## Environment Registration System

All environments in Evolution Gym are registered with the gymnasium registry, which allows them to be instantiated using the standard `gym.make()` interface. The registration includes the environment ID, entry point (module path and class), and maximum episode steps.

```mermaid
graph LR
    subgraph "Registration Components"
        Register["register()"]
        ID["id (Environment ID)"]
        EntryPoint["entry_point (Module:Class)"]
        MaxSteps["max_episode_steps"]
    end
    
    Register --> ID
    Register --> EntryPoint
    Register --> MaxSteps
    
    ID --> Examples["Examples:<br>Walker-v0<br>Jumper-v0<br>Climber-v0"]
    EntryPoint --> Implementations["Examples:<br>evogym.envs.walk:WalkingFlat<br>evogym.envs.jump:StationaryJump<br>evogym.envs.climb:Climb0"]
    MaxSteps --> Limits["Examples:<br>500<br>600<br>1000"]
```

Sources: [evogym/envs/__init__.py:13-210]()

## Locomotion Environments

Locomotion environments focus on a robot's ability to move across various terrains and obstacles.

| Environment ID | Entry Point | Max Steps | Description |
|----------------|-------------|-----------|-------------|
| Walker-v0 | evogym.envs.walk:WalkingFlat | 500 | Walking on flat terrain |
| BridgeWalker-v0 | evogym.envs.walk:SoftBridge | 500 | Walking across a deformable bridge |
| CaveCrawler-v0 | evogym.envs.walk:Duck | 1000 | Navigating through confined spaces |
| ObstacleTraverser-v0 | evogym.envs.traverse:WalkingBumpy | 1000 | Traversing bumpy terrain |
| ObstacleTraverser-v1 | evogym.envs.traverse:WalkingBumpy2 | 1000 | Traversing more challenging bumpy terrain |
| UpStepper-v0 | evogym.envs.traverse:StepsUp | 600 | Climbing up steps |
| DownStepper-v0 | evogym.envs.traverse:StepsDown | 500 | Descending steps |
| Hurdler-v0 | evogym.envs.traverse:VerticalBarrier | 1000 | Overcoming vertical barriers |
| GapJumper-v0 | evogym.envs.traverse:Gaps | 1000 | Jumping across gaps |
| PlatformJumper-v0 | evogym.envs.traverse:FloatingPlatform | 1000 | Jumping between platforms |
| Traverser-v0 | evogym.envs.traverse:BlockSoup | 600 | Navigating through randomly positioned blocks |

These environments generally reward forward progress while penalizing instability or deviation from the intended path.

Sources: [evogym/envs/__init__.py:16-104]()

## Jumping Environment

The jumping environment tests a robot's ability to jump vertically.

| Environment ID | Entry Point | Max Steps | Description |
|----------------|-------------|-----------|-------------|
| Jumper-v0 | evogym.envs.jump:StationaryJump | 500 | Perform stationary jumps as high as possible |

In this environment, the reward is based on vertical height gained, with penalties for horizontal movement. The environment includes floor observations to help the robot determine its position relative to the ground.

Sources: [evogym/envs/__init__.py:34-38](), [evogym/envs/jump.py:15-83]()

## Climbing Environments

Climbing environments test a robot's ability to ascend vertical or near-vertical surfaces.

| Environment ID | Entry Point | Max Steps | Description |
|----------------|-------------|-----------|-------------|
| Climber-v0 | evogym.envs.climb:Climb0 | 400 | Basic climbing challenge |
| Climber-v1 | evogym.envs.climb:Climb1 | 600 | Intermediate climbing with more complex terrain |
| Climber-v2 | evogym.envs.climb:Climb2 | 1000 | Advanced climbing with complex terrain and obstacles |

Rewards in climbing environments are primarily based on vertical progress. In more advanced versions, the robot may need to navigate around obstacles or adapt to changing surface conditions. The observation space includes the robot's position, velocity, and in more complex environments, information about nearby obstacles.

Sources: [evogym/envs/__init__.py:187-203](), [evogym/envs/climb.py:15-224]()

## Balancing Environments

Balancing environments test a robot's ability to maintain stability and balance.

| Environment ID | Entry Point | Max Steps | Description |
|----------------|-------------|-----------|-------------|
| Balancer-v0 | evogym.envs.balance:Balance | 600 | Maintain balance on a platform |
| Balancer-v1 | evogym.envs.balance:BalanceJump | 600 | Maintain balance while performing jumps |

These environments reward the robot for staying balanced at a specific position on the platform. The reward function calculates the distance between the robot's center of mass and the target position, with better rewards for minimizing this distance.

Sources: [evogym/envs/__init__.py:46-56](), [evogym/envs/balance.py:15-177]()

## Flipping Environment

The flipping environment challenges a robot to perform continuous rotations.

| Environment ID | Entry Point | Max Steps | Description |
|----------------|-------------|-----------|-------------|
| Flipper-v0 | evogym.envs.flip:Flipping | 600 | Perform continuous flipping rotations |

This unique environment tracks the robot's orientation and rewards angular rotation. It maintains a count of complete flips and uses a continuous orientation tracking system to reward progress in rotation regardless of crossing the 0/2π boundary.

Sources: [evogym/envs/__init__.py:40-44](), [evogym/envs/flip.py:16-103]()

## Manipulation Environments

Manipulation environments test a robot's ability to interact with objects in the environment.

| Environment ID | Entry Point | Max Steps | Description |
|----------------|-------------|-----------|-------------|
| Lifter-v0 | evogym.envs.manipulate:LiftSmallRect | 300 | Lift a small rectangle |
| Carrier-v0 | evogym.envs.manipulate:CarrySmallRect | 500 | Carry a small rectangle horizontally |
| Carrier-v1 | evogym.envs.manipulate:CarrySmallRectToTable | 1000 | Carry a small rectangle to a specific location |
| Pusher-v0 | evogym.envs.manipulate:PushSmallRect | 500 | Push a small rectangle |
| Pusher-v1 | evogym.envs.manipulate:PushSmallRectOnOppositeSide | 600 | Push a small rectangle from the opposite side |
| BeamToppler-v0 | evogym.envs.manipulate:ToppleBeam | 1000 | Topple a vertically placed beam |
| BeamSlider-v0 | evogym.envs.manipulate:SlideBeam | 1000 | Slide a beam horizontally |
| Thrower-v0 | evogym.envs.manipulate:ThrowSmallRect | 300 | Throw a small rectangle |
| Catcher-v0 | evogym.envs.manipulate:CatchSmallRect | 400 | Catch a falling small rectangle |

These environments reward the robot based on its success in manipulating the target object according to the task objectives, such as lifting height, carrying distance, or throwing distance.

Sources: [evogym/envs/__init__.py:107-159]()

## Shape-Changing Environments

Shape-changing environments test a robot's ability to deliberately alter its own morphology.

| Environment ID | Entry Point | Max Steps | Description |
|----------------|-------------|-----------|-------------|
| AreaMaximizer-v0 | evogym.envs.change_shape:MaximizeShape | 600 | Maximize the area of the robot's convex hull |
| AreaMinimizer-v0 | evogym.envs.change_shape:MinimizeShape | 600 | Minimize the area of the robot's convex hull |
| WingspanMazimizer-v0 | evogym.envs.change_shape:MaximizeXShape | 600 | Maximize the robot's width (x-dimension) |
| HeightMaximizer-v0 | evogym.envs.change_shape:MaximizeYShape | 500 | Maximize the robot's height (y-dimension) |

These unique environments use specialized reward functions that calculate the robot's area or dimensions. For area calculations, they use a convex hull algorithm to determine the area enclosed by the robot's outer points.

Sources: [evogym/envs/__init__.py:162-184](), [evogym/envs/change_shape.py:15-347]()

## Multi-Goal Environment

This category contains environments where the robot must achieve multiple goals or adapt to changing objectives.

| Environment ID | Entry Point | Max Steps | Description |
|----------------|-------------|-----------|-------------|
| BidirectionalWalker-v0 | evogym.envs.multi_goal:BiWalk | 1000 | Walk in both forward and backward directions |

This environment tests the robot's ability to move in multiple directions, requiring adaptable control strategies.

Sources: [evogym/envs/__init__.py:206-210]()

## Environment Implementation Details

Each environment in Evolution Gym follows a common structure:

```mermaid
classDiagram
    class BenchmarkBase {
        +world: EvoWorld
        +action_space: spaces.Box
        +observation_space: spaces.Box
        +__init__(world, render_mode, render_options)
        +step(action): obs, reward, done, truncated, info
        +reset(seed, options): obs, info
        +get_relative_pos_obs(name): numpy.ndarray
        +get_vel_com_obs(name): numpy.ndarray
        +get_ort_obs(name): numpy.ndarray
    }
    
    class EnvironmentClass {
        +world: EvoWorld
        +action_space: spaces.Box
        +observation_space: spaces.Box
        +__init__(body, connections, render_mode, render_options)
        +step(action): obs, reward, done, truncated, info
        +reset(seed, options): obs, info
        +get_reward(pos_initial, pos_final): float
    }
    
    BenchmarkBase <|-- EnvironmentClass
    
    note for EnvironmentClass "Examples:\nBalance\nStationaryJump\nFlipping\nMaximizeShape\nClimb0"
```

Key implementation patterns across environments:

1. Each environment initializes a world from a JSON file
2. The robot is added to the world at a specific position
3. Action and observation spaces are defined based on the robot's actuators and structure
4. The step method collects pre and post step information, calculates rewards, and handles termination conditions
5. Reward functions are specific to each environment's objectives
6. Observations typically include the robot's position, velocity, and environment-specific information

Sources: [evogym/envs/balance.py:15-94](), [evogym/envs/jump.py:15-83](), [evogym/envs/change_shape.py:85-148]()

## Using Environments

To use an environment in Evolution Gym, you typically follow these steps:

1. Import the necessary modules
2. Create a robot design (as a numpy array)
3. Make the environment using the gym interface
4. Interact with the environment using the standard step/reset methods

Example usage pattern (conceptual):

```python
import gymnasium as gym
import evogym
import numpy as np

# Create a robot design
robot_body = ...  # numpy array representing robot design
robot_connections = ...  # optional connections matrix

# Create the environment
env = gym.make('Walker-v0', body=robot_body, connections=robot_connections)

# Reset the environment
observation, info = env.reset()

# Simulation loop
for _ in range(1000):
    action = ...  # Your control algorithm goes here
    observation, reward, terminated, truncated, info = env.step(action)
    
    if terminated or truncated:
        observation, info = env.reset()
```

Each environment exposes standard gymnasium interfaces while providing specialized robot-specific functionality.

---

# Page: Creating Custom Environments

# Creating Custom Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evogym/envs/base.py](evogym/envs/base.py)
- [tutorials/README.md](tutorials/README.md)
- [tutorials/envs/__init__.py](tutorials/envs/__init__.py)
- [tutorials/envs/simple_env.py](tutorials/envs/simple_env.py)
- [tutorials/visualize_simple_env.py](tutorials/visualize_simple_env.py)

</details>



This guide walks through the process of creating custom environments in Evolution Gym. Custom environments allow you to define specific tasks and challenges for soft robots beyond the built-in benchmark environments. By following this guide, you'll learn how to create, register, and use your own environments with custom terrains, reward functions, and observations.

For information about the existing built-in environments, see [Available Environments](#3.2). For details about the base environment classes, see [Environment Base Classes](#3.1).

## Environment Structure Overview

Custom environments in Evolution Gym follow the Gymnasium interface and inherit from the base classes provided by the framework. At a high level, creating a custom environment involves:

```mermaid
flowchart TD
    A["Create Environment Class"] --> B["Initialize World"]
    B --> C["Add Robot to World"]
    C --> D["Define Action/Observation Spaces"]
    D --> E["Implement Step Method"]
    E --> F["Implement Reset Method"]
    F --> G["Register Environment"]
```

A custom environment integrates with the Evolution Gym architecture as follows:

```mermaid
flowchart TD
    subgraph "Custom Environment"
        A["YourCustomEnv"] --> B["EvoGymBase"]
        A --> C["Define reset()"]
        A --> D["Define step()"]
        A --> E["Calculate rewards"]
        A --> F["Build observations"]
    end
    
    subgraph "Evolution Gym Core"
        B --> G["EvoSim"]
        B --> H["EvoWorld"]
        B --> I["EvoViewer"]
    end
    
    subgraph "User Code"
        J["gym.make('YourEnv-v0')"] --> A
        K["env.reset()"] --> C
        L["env.step(action)"] --> D
    end
    
    G <--> M["C++ Simulator"]
    I <--> N["Rendering"]
```

Sources: [evogym/envs/base.py:16-125](), [tutorials/envs/simple_env.py:9-35]()

## Step 1: Creating the Environment Class

To create a custom environment, first define a new class that inherits from `EvoGymBase`:

```mermaid
classDiagram
    class gym.Env {
        +step(action)
        +reset()
        +render()
        +close()
    }
    
    class EvoGymBase {
        +_sim: EvoSim
        +_default_viewer: EvoViewer
        +step(action)
        +reset()
        +render()
        +close()
        +get_actuator_indices(robot_name)
        +get_pos_com_obs(object_name)
        +get_vel_com_obs(object_name)
        +get_relative_pos_obs(object_name)
    }
    
    class YourCustomEnv {
        +world: EvoWorld
        +action_space: spaces.Box
        +observation_space: spaces.Box
        +step(action)
        +reset()
    }
    
    gym.Env <|-- EvoGymBase
    EvoGymBase <|-- YourCustomEnv
```

Key components to include in your environment class:

1. **Constructor (`__init__`)**: Initialize world, robot, action space, and observation space
2. **Step method (`step`)**: Process actions, update simulation, calculate rewards
3. **Reset method (`reset`)**: Reset simulation to initial state, return initial observation

Here's an example based on the `SimpleWalkerEnvClass`:

```python
class YourCustomEnv(EvoGymBase):
    def __init__(
        self,
        body: np.ndarray,
        connections: Optional[np.ndarray] = None,
        render_mode: Optional[str] = None,
        render_options: Optional[Dict[str, Any]] = None,
    ):
        # 1. Create world
        # 2. Add robot
        # 3. Initialize base class
        # 4. Define spaces
        # 5. Configure viewer
```

Sources: [tutorials/envs/simple_env.py:9-35]()

### 1.1 Creating the World

The world defines the environment's terrain and structures. There are two main approaches:

1. **Loading from a JSON file**:
   ```python
   self.world = EvoWorld.from_json(os.path.join('world_data', 'your_world.json'))
   ```

2. **Creating programmatically**:
   ```python
   self.world = EvoWorld.from_array(terrain_array)
   ```

The world JSON files define the terrain structure, materials, and properties.

Sources: [tutorials/envs/simple_env.py:20]()

### 1.2 Adding the Robot

Add the robot to the world using the `add_from_array` method:

```python
self.world.add_from_array('robot', body, x_pos, y_pos, connections=connections)
```

Where:
- `'robot'` is the name of the robot object
- `body` is the 2D array defining the robot's voxel structure
- `x_pos`, `y_pos` are the coordinates to place the robot
- `connections` is an optional array defining custom connections between voxels

Sources: [tutorials/envs/simple_env.py:21]()

### 1.3 Initializing the Base Class

Initialize the base class with your world:

```python
EvoGymBase.__init__(self, world=self.world, render_mode=render_mode, render_options=render_options)
```

Sources: [tutorials/envs/simple_env.py:24]()

### 1.4 Defining Action and Observation Spaces

Define the action and observation spaces according to the Gymnasium specification:

```python
num_actuators = self.get_actuator_indices('robot').size
obs_size = self.reset()[0].size

self.action_space = spaces.Box(low=0.6, high=1.6, shape=(num_actuators,), dtype=float)
self.observation_space = spaces.Box(low=-100.0, high=100.0, shape=(obs_size,), dtype=float)
```

- **Action Space**: Defines the range and dimensions of valid actions
- **Observation Space**: Defines the range and dimensions of observations

Sources: [tutorials/envs/simple_env.py:27-31]()

### 1.5 Configuring the Viewer

Configure the default viewer to track the robot:

```python
self.default_viewer.track_objects('robot')
```

Sources: [tutorials/envs/simple_env.py:34]()

## Step 2: Implementing Core Methods

### 2.1 The Reset Method

The `reset` method initializes or resets the environment to its starting state:

```python
def reset(self, seed: Optional[int] = None, options: Optional[Dict[str, Any]] = None) -> Tuple[np.ndarray, Dict[str, Any]]:
    # 1. Reset the simulation
    super().reset(seed=seed, options=options)
    
    # 2. Create initial observation
    obs = np.concatenate((
        self.get_vel_com_obs("robot"),
        self.get_relative_pos_obs("robot"),
    ))
    
    # 3. Return observation and info
    return obs, {}
```

Key tasks in the reset method:
1. Reset the simulation using `super().reset()`
2. Construct the initial observation
3. Return the observation and an info dictionary

Sources: [tutorials/envs/simple_env.py:71-81]()

### 2.2 The Step Method

The `step` method advances the simulation by one timestep, processes the action, and returns the new state:

```python
def step(self, action):
    # 1. Collect pre-step information
    
    # 2. Step the simulation
    done = super().step({'robot': action})
    
    # 3. Collect post-step information
    
    # 4. Calculate reward
    
    # 5. Build observation
    
    # 6. Return (observation, reward, terminated, truncated, info)
    return obs, reward, done, False, {}
```

Sources: [tutorials/envs/simple_env.py:36-69]()

### 2.3 Calculating Rewards

Design your reward function based on the task objectives. Common approaches include:

1. **Progress-based rewards**: Reward the robot for moving in a desired direction
   ```python
   com_1 = np.mean(pos_1, 1)  # Center of mass before step
   com_2 = np.mean(pos_2, 1)  # Center of mass after step
   reward = (com_2[0] - com_1[0])  # Reward horizontal progress
   ```

2. **Goal-based rewards**: Extra reward for reaching a goal
   ```python
   if com_2[0] > goal_x:
       done = True
       reward += bonus_reward
   ```

3. **Penalty for simulation failure**:
   ```python
   if done:  # Simulation became unstable
       reward -= penalty
   ```

Sources: [tutorials/envs/simple_env.py:47-60]()

### 2.4 Building Observations

`EvoGymBase` provides several helper methods for constructing observations:

- `get_pos_com_obs(object_name)`: Get center of mass position
- `get_vel_com_obs(object_name)`: Get center of mass velocity
- `get_relative_pos_obs(object_name)`: Get voxel positions relative to center of mass
- `get_ort_obs(object_name)`: Get object orientation
- `get_floor_obs(object_name, terrain_list, sight_dist)`: Get floor terrain observations
- `get_ceil_obs(object_name, terrain_list, sight_dist)`: Get ceiling terrain observations

Example of constructing an observation vector:

```python
obs = np.concatenate((
    self.get_vel_com_obs("robot"),
    self.get_relative_pos_obs("robot"),
))
```

Sources: [evogym/envs/base.py:222-379](), [tutorials/envs/simple_env.py:63-66]()

## Step 3: Registering the Environment

To make your environment usable with the Gymnasium interface, register it using:

```python
from gymnasium.envs.registration import register

register(
    id='YourCustomEnv-v0',
    entry_point='your_package.your_module:YourCustomEnvClass',
    max_episode_steps=500
)
```

This should be included in your package's `__init__.py` file.

Parameters:
- `id`: Unique identifier for your environment
- `entry_point`: Path to your environment class
- `max_episode_steps`: Maximum steps per episode

Sources: [tutorials/envs/__init__.py:3-11]()

## Step 4: Using the Custom Environment

After registration, use your environment with the standard Gymnasium interface:

```python
import gymnasium as gym
import your_environment_package

# Create environment instance
env = gym.make(
    'YourCustomEnv-v0',
    body=robot_body,              # Robot voxel array
    connections=robot_connections, # Optional connections
    render_mode='human',          # Optional rendering mode
    render_options={'verbose': True} # Optional rendering options
)

# Use the environment
observation, info = env.reset()
for _ in range(1000):
    action = env.action_space.sample()  # Your agent's policy would go here
    observation, reward, terminated, truncated, info = env.step(action)
    
    if terminated or truncated:
        observation, info = env.reset()

env.close()
```

Sources: [tutorials/visualize_simple_env.py:7-30]()

## Complete Example

Let's look at a complete example of a custom environment, the `SimpleWalkerEnvClass`:

```mermaid
flowchart TD
    subgraph "SimpleWalkerEnvClass Implementation"
        A["__init__"] --> A1["Create world from JSON"]
        A --> A2["Add robot to world"]
        A --> A3["Initialize EvoGymBase"]
        A --> A4["Define action/observation spaces"]
        A --> A5["Configure viewer"]
        
        B["step"] --> B1["Collect pre-step robot position"]
        B1 --> B2["Call super().step() with action"]
        B2 --> B3["Collect post-step robot position"]
        B3 --> B4["Calculate reward based on horizontal progress"]
        B4 --> B5["Check for simulation instability"]
        B5 --> B6["Check for goal reached"]
        B6 --> B7["Build observation vector"]
        B7 --> B8["Return step results"]
        
        C["reset"] --> C1["Call super().reset()"]
        C1 --> C2["Build initial observation"]
        C2 --> C3["Return observation and info"]
    end
```

The SimpleWalkerEnvClass implements a simple task where the robot must walk from left to right as far as possible. The reward is based on the horizontal distance traveled in each step, with a bonus for reaching the goal and a penalty for simulation instability.

Sources: [tutorials/envs/simple_env.py:9-81]()

## Best Practices

1. **Keep environments modular**: Design your environment to allow for easy parameter customization (robot body, terrain types, etc.)

2. **Use descriptive naming**: Choose clear names for your environment and its components

3. **Handle edge cases**: Always check for simulation instability and handle it gracefully

4. **Test thoroughly**: Test your environment with different robots and parameters

5. **Document observation and action spaces**: Clearly document what each dimension represents

6. **Provide visualization**: Implement proper rendering for debugging and demonstration

Sources: [tutorials/envs/simple_env.py:9-81](), [evogym/envs/base.py:16-125]()

---

# Page: Optimization Algorithms

# Optimization Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/run_bo.py](examples/run_bo.py)
- [examples/run_cppn_neat.py](examples/run_cppn_neat.py)
- [examples/run_group_ppo.py](examples/run_group_ppo.py)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document provides an overview of the optimization algorithms available in Evolution Gym for co-designing soft robots. These algorithms enable the joint optimization of both robot morphology (physical structure) and control policies (behavior). For detailed implementation information about specific algorithms, see the child pages: [PPO for Controller Optimization](#4.1), [Genetic Algorithms for Co-Design](#4.2), [Bayesian Optimization for Co-Design](#4.3), and [CPPN-NEAT for Co-Design](#4.4).

## Introduction to Co-Design

Co-design in Evolution Gym refers to the simultaneous optimization of a robot's physical structure (morphology) and its control policy. This approach often leads to better-performing robots than optimizing either aspect independently.

```mermaid
flowchart LR
    subgraph "Co-Design Process"
        direction LR
        A["Morphology Design"] <--> B["Control Policy"]
        B --> C["Performance Evaluation"]
        C --> A
    end
```

Sources: [examples/README.md:18-42]()

The co-design workflow in Evolution Gym typically involves:

1. Creating a population of robot designs (morphologies)
2. Training control policies for these designs using reinforcement learning
3. Evaluating the performance of each design+policy combination
4. Using the evaluation results to inform the next generation of designs
5. Repeating until convergence or a maximum number of iterations

## Optimization Algorithms Overview

Evolution Gym supports four main optimization algorithms, each with different strengths and applications:

| Algorithm | Primary Use | Implementation | Dependencies |
|-----------|-------------|----------------|-------------|
| PPO (Proximal Policy Optimization) | Control policy optimization | Stable-Baselines3 | stable-baselines3 |
| Genetic Algorithm (GA) | Co-design of morphology and control | Custom implementation | - |
| Bayesian Optimization (BO) | Co-design with sample efficiency | GPyOpt | GPyOpt |
| CPPN-NEAT | Co-design with complex morphologies | NEAT-Python | neat-python |

Sources: [requirements.txt:1-5]()

The following diagram illustrates how these algorithms fit into the broader optimization framework:

```mermaid
graph TB
    subgraph "Optimization Framework"
        direction TB
        
        subgraph "Robot Design"
            morph["Robot Morphology"]
        end
        
        subgraph "Robot Control"
            ctrl["Control Policy"]
        end
        
        subgraph "Algorithms"
            ppo["PPO"]
            ga["Genetic Algorithm"]
            bo["Bayesian Optimization"]
            cppn["CPPN-NEAT"]
        end
        
        subgraph "Evaluation"
            env["Environment"]
            sim["Simulation"]
            reward["Reward/Fitness"]
        end
        
        ppo --> ctrl
        ga --> morph
        ga --> ctrl
        bo --> morph
        bo --> ctrl
        cppn --> morph
        cppn --> ctrl
        
        morph --> env
        ctrl --> env
        env --> sim
        sim --> reward
        reward --> |"Feedback"| morph
        reward --> |"Feedback"| ctrl
    end
```

Sources: [examples/README.md:18-42]()

## PPO for Controller Optimization

Proximal Policy Optimization (PPO) is used primarily for optimizing robot control policies. It is a reinforcement learning algorithm that efficiently learns control policies for fixed robot designs.

### Key Features

- Implemented using the Stable-Baselines3 library
- Well-suited for continuous control tasks
- Sample efficient compared to many other RL algorithms
- Used for training controller policies once a robot design is fixed

### Usage Pattern

```mermaid
sequenceDiagram
    participant User
    participant PPO as "PPO Algorithm"
    participant Env as "Evolution Gym Environment"
    participant Robot as "Robot with Fixed Design"
    
    User->>PPO: Initialize(policy_params)
    User->>Env: Create(robot_design)
    loop Training
        PPO->>Env: Step(action)
        Env->>Robot: Apply Action
        Robot->>Env: New State
        Env->>PPO: Reward, Next State
        PPO->>PPO: Update Policy
    end
    User->>PPO: Get Trained Policy
```

Sources: [examples/run_group_ppo.py:1-19]()

## Genetic Algorithms for Co-Design

Genetic Algorithms (GA) are evolutionary algorithms that mimic natural selection to optimize robot designs and their control policies.

### Key Features

- Population-based approach with selection, crossover, and mutation operations
- Well-suited for exploring a diverse range of robot morphologies
- Can simultaneously evolve both robot structure and control

### Process Flow

```mermaid
graph TD
    A["Initialize Population"] --> B["Evaluate Fitness"]
    B --> C["Selection"]
    C --> D["Crossover"]
    D --> E["Mutation"]
    E --> F["New Population"]
    F --> G{"Termination Criteria?"}
    G -->|"No"| B
    G -->|"Yes"| H["Best Solution"]
```

Sources: [examples/README.md:37]()

## Bayesian Optimization for Co-Design

Bayesian Optimization (BO) is a sample-efficient optimization approach that builds a probabilistic model of the objective function.

### Key Features

- Sample-efficient optimization suitable for computationally expensive evaluations
- Uses GPyOpt library for implementation
- Effective for searching continuous design spaces
- Balances exploration and exploitation through acquisition functions

Sources: [requirements.txt:2](), [examples/run_bo.py:1-27]()

## CPPN-NEAT for Co-Design

Compositional Pattern-Producing Networks with NeuroEvolution of Augmenting Topologies (CPPN-NEAT) is used for generating complex, regularized robot morphologies.

### Key Features

- Uses neural networks to generate robot designs with spatial regularities
- Can produce complex, functional structures through indirect encoding
- Implemented using the NEAT-Python library
- Well-suited for evolving modular and symmetric robot designs

Sources: [requirements.txt:1](), [examples/run_cppn_neat.py:1-27]()

## Implementation Architecture

The following diagram shows how the optimization algorithms are implemented in the Evolution Gym codebase:

```mermaid
graph TD
    subgraph "User Interface"
        run_ppo["run_ppo.py"]
        run_ga["run_ga.py"]
        run_bo["run_bo.py"]
        run_cppn_neat["run_cppn_neat.py"]
    end
    
    subgraph "Algorithm Implementations"
        ppo_impl["ppo/"]
        ga_impl["ga/"]
        bo_impl["bo/"]
        cppn_neat_impl["cppn_neat/"]
    end
    
    subgraph "Core Evolution Gym"
        evogym_api["Evolution Gym API"]
        environments["Environments"]
        simulator["Simulator"]
    end
    
    run_ppo --> ppo_impl
    run_ga --> ga_impl
    run_bo --> bo_impl
    run_cppn_neat --> cppn_neat_impl
    
    ppo_impl --> evogym_api
    ga_impl --> evogym_api
    bo_impl --> evogym_api
    cppn_neat_impl --> evogym_api
    
    evogym_api --> environments
    environments --> simulator
```

Sources: [examples/run_bo.py:5-6](), [examples/run_cppn_neat.py:5-6](), [examples/run_group_ppo.py:1]()

## Common Parameters for Co-Design Algorithms

All co-design algorithms in Evolution Gym share several common parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `exp-name` | Experiment name for saving results | algorithm-specific |
| `env-name` | Environment name for evaluation | "Walker-v0" |
| `pop-size` | Population size | 3 (testing) |
| `structure-shape` | Shape of robot design matrix | (5,5) |
| `max-evaluations` | Maximum number of unique robots to evaluate | 6 (testing) |
| `num-cores` | Number of robots to evaluate in parallel | 3 |

Sources: [examples/README.md:20-27](), [examples/run_bo.py:14-19](), [examples/run_cppn_neat.py:14-19]()

## Using Optimization Algorithms

To use the optimization algorithms in Evolution Gym, you can run the provided scripts in the `examples` directory. Here are basic examples:

### Running PPO

```bash
python run_ppo.py --n-envs 4 --n-eval-envs 4 --n-evals 4 --eval-interval 10000 --total-timesteps 100000
```

### Running Co-Design Algorithms

```bash
python run_ga.py --eval-interval 10000 --total-timesteps 100000
python run_bo.py --eval-interval 10000 --total-timesteps 100000
python run_cppn_neat.py --eval-interval 10000 --total-timesteps 100000
```

Sources: [examples/README.md:13-40]()

## Result Visualization

After running optimization experiments, you can visualize the results using the provided visualization tools:

```bash
python visualize.py --env-name "Walker-v0"
```

This command allows you to interactively explore the optimized robots and their performance.

You can also generate GIFs of the optimized robots using the `make_gifs.py` script, which organizes the output by experiment and generation.

Sources: [examples/README.md:44-82]()

## Conclusion

The optimization algorithms in Evolution Gym provide a powerful framework for co-designing soft robots. By leveraging these different approaches, users can explore the complex relationship between robot morphology and control to develop high-performing robots for various tasks.

For more detailed information about each algorithm and its implementation, please refer to the respective child pages.

---

# Page: PPO for Controller Optimization

# PPO for Controller Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [requirements.txt](requirements.txt)

</details>



This document details how to use Proximal Policy Optimization (PPO) for training robot controllers within the Evolution Gym framework. The focus is specifically on optimizing the control policy for robots with fixed morphologies.

For algorithms that optimize both robot design and control simultaneously, see [Genetic Algorithms for Co-Design](#4.2), [Bayesian Optimization for Co-Design](#4.3), or [CPPN-NEAT for Co-Design](#4.4).

## Overview

Evolution Gym uses Stable Baselines 3's implementation of PPO to train neural network controllers for robots across various environments. PPO is well-suited for this task due to its effectiveness with continuous control problems and sample efficiency.

### PPO Algorithm Essentials

PPO is a policy gradient reinforcement learning algorithm that uses a clipped surrogate objective function to prevent destructively large policy updates, leading to more stable training.

```mermaid
graph TD
    A["Policy Network Initialization"] --> B["Experience Collection"]
    B --> C["Advantage Estimation"]
    C --> D["Policy Update with\nClipped Surrogate Objective"]
    D --> E["Policy Evaluation"]
    E -- "Continue Training" --> B
    E -- "Complete" --> F["Optimized Controller"]
```

Sources: `requirements.txt`

## System Architecture

The PPO implementation in Evolution Gym integrates Stable Baselines 3 with the environment framework to optimize robot controllers.

```mermaid
graph TD
    A["run_ppo.py"] --> |"configures"| B["StableBaselines3 PPO"]
    B --> |"interacts with"| C["Evolution Gym Environment"]
    C --> |"simulates through"| D["EvoSim"]
    D --> |"uses"| E["C++ Physics Engine"]
    C --> |"provides"| F["Observation Space"]
    C --> |"defines"| G["Action Space"]
    F --> |"inputs to"| B
    G --> |"constrains"| B
    B --> |"outputs"| H["Trained Policy"]
    H --> |"saved as"| I["Model Files"]
```

Sources: `examples/README.md`, `requirements.txt`

## Training Workflow

The training process using PPO follows these steps:

```mermaid
sequenceDiagram
    participant U as "User"
    participant S as "run_ppo.py"
    participant P as "PPO Trainer"
    participant E as "EvoGym Environment"
    participant M as "Model Storage"
    
    U->>S: Execute with parameters
    S->>E: Initialize environments
    S->>P: Configure PPO algorithm
    
    loop Training Process
        P->>E: Take action based on current policy
        E->>P: Return observation and reward
        P->>P: Update policy parameters
        
        alt Evaluation Interval Reached
            P->>E: Evaluate current policy
            E->>P: Return evaluation metrics
            P->>M: Save checkpoint if improved
        end
    end
    
    P->>M: Save final trained model
    S->>U: Report training results
```

Sources: `examples/README.md`

## Using PPO in Evolution Gym

### Basic Usage

To train a robot controller using PPO, run the following command from the `examples` directory:

```
python run_ppo.py --n-envs 4 --n-eval-envs 4 --n-evals 4 --eval-interval 10000 --total-timesteps 100000
```

This command:
1. Creates 4 parallel training environments
2. Sets up 4 evaluation environments
3. Performs evaluations 4 times during training
4. Evaluates every 10,000 timesteps
5. Trains for a total of 100,000 timesteps

By default, this trains a controller for the `Walker-v0` environment, with results saved to `saved_data/test_ppo`.

Sources: `examples/README.md`

### Key Parameters

The main parameters for the PPO training script include:

| Parameter | Description | Recommendation |
|-----------|-------------|----------------|
| `--n-envs` | Number of parallel environments for training | Higher values speed up training |
| `--n-eval-envs` | Number of environments for evaluation | Typically match with `n-envs` |
| `--n-evals` | Number of evaluations during training | More evaluations give better performance estimates |
| `--eval-interval` | Steps between evaluations | Balance between training speed and monitoring |
| `--total-timesteps` | Total number of training timesteps | 1,000,000+ recommended for serious training |

For a complete list of available options:
```
python run_ppo.py --help
```

Sources: `examples/README.md`

## Visualizing Results

After training, you can visualize the trained controllers using:

```
python visualize.py --env-name "Walker-v0"
```

Follow the on-screen instructions to select and visualize your trained models.

Sources: `examples/README.md`

## PPO Integration with Evolution Gym Environments

The PPO algorithm interfaces with Evolution Gym environments through the standard OpenAI Gym API. This allows training controllers for any environment that follows this interface.

```mermaid
graph LR
    A["PPO Algorithm"] --> |"action"| B["Gym Interface"]
    B --> |"step(action)"| C["EvoGym Environment"]
    C --> |"observation,\nreward,\ndone,\ninfo"| B
    B --> |"state, reward"| A
```

The controller receives observations from the environment (such as robot state and sensor data) and outputs actions (forces to apply to actuators). Through many training iterations, the policy learns to maximize cumulative rewards defined by the environment.

Sources: `examples/README.md`

## Best Practices

1. **Training Duration**: For robust performance, train for at least 1 million timesteps. The default 100,000 is only suitable for testing.
2. **Parallelization**: Utilize multiple environments (`--n-envs`) to collect experiences more efficiently.
3. **Regular Evaluation**: Set appropriate evaluation intervals to track training progress.
4. **Hardware Requirements**: PPO training can be compute-intensive. Consider using machines with multiple CPU cores for faster training.
5. **Task Complexity**: Start with simpler environments (like Walker-v0) before tackling more complex ones.

Sources: `examples/README.md`

## Additional Resources

For more advanced usage and details about the underlying PPO implementation, refer to:
- [Evolution Gym Examples](#5.4) for more complex training scenarios
- [Stable Baselines 3 Documentation](https://stable-baselines3.readthedocs.io/en/master/modules/ppo.html) for details on the PPO implementation

---

# Page: Genetic Algorithms for Co-Design

# Genetic Algorithms for Co-Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document explains how to use genetic algorithms (GA) in Evolution Gym to simultaneously optimize both robot morphology (physical structure) and control policies. This co-design approach enables the evolution of robots with physical designs and controllers that work together optimally for specific tasks.

For other co-design optimization approaches in Evolution Gym, see:
- [Bayesian Optimization for Co-Design](#4.3)
- [CPPN-NEAT for Co-Design](#4.4)

For optimizing controllers for fixed robot designs, see:
- [PPO for Controller Optimization](#4.1)

## Genetic Algorithm Framework in Evolution Gym

Genetic algorithms in Evolution Gym follow an evolutionary computation approach that mimics natural selection to optimize robot designs. The framework maintains a population of candidate robot designs, evaluates their fitness through simulation, and evolves them over multiple generations.

```mermaid
graph TD
    A["Initialize Robot Population"] --> B["Evaluate Fitness via Simulation"]
    B --> C["Select Parent Robots"]
    C --> D["Create Offspring via Crossover"]
    D --> E["Apply Mutation to Offspring"]
    E --> F["Evaluate New Robot Designs"]
    F --> G["Select Next Generation"]
    G --> H{"Termination Condition Met?"}
    H -->|"No"| C
    H -->|"Yes"| I["Return Best Robot Design"]
```

### GA Workflow Title: GA Co-Design Process in Evolution Gym

Sources: examples/README.md

## Robot Representation for Genetic Algorithms

In Evolution Gym, robots undergoing genetic optimization are represented through two key components:

```mermaid
graph TD
    A["Robot Representation"] --> B["Morphology/Structure"]
    A --> C["Controller"]
    B --> D["Voxel Matrix (m×n)"]
    D --> E["Empty Voxels"]
    D --> F["Material Voxels (Soft/Rigid)"]
    C --> G["Neural Network Policy"]
    G --> H["Trained with PPO"]
```

### Robot Representation Title: Robot Encoding for Genetic Algorithms

Each robot's morphology is defined by a matrix of voxels with dimensions specified by the `structure-shape` parameter. Voxels can be empty or filled with different materials (soft/rigid), creating the physical structure of the robot. The controller is typically a neural network policy trained using PPO for each unique morphology.

Sources: examples/README.md

## Genetic Algorithm and Evolution Gym Integration

The genetic algorithm in Evolution Gym is tightly integrated with the simulation and evaluation components:

```mermaid
graph TD
    A["Genetic Algorithm"] --> B["Robot Design Generation"]
    B --> C["EvoWorld Creation"]
    C --> D["Robot Instantiation"]
    D --> E["EvoSim Simulation"]
    E --> F["Controller Training (PPO)"]
    F --> G["Performance Evaluation"]
    G --> H["Fitness Calculation"]
    H --> I["Selection & Reproduction"]
    I --> B
```

### Integration Title: GA Integration with Evolution Gym Components

For each robot design in the population:
1. The morphology is encoded as a voxel matrix
2. The design is instantiated in an EvoWorld environment
3. A controller is trained for this specific morphology using PPO
4. The robot's performance is evaluated according to the environment's reward function
5. The resulting fitness guides the next generation of designs

Sources: examples/README.md

## Running GA Co-Design Experiments

To run a genetic algorithm co-design experiment, use the `run_ga.py` script:

```shell
python run_ga.py --eval-interval 10000 --total-timesteps 100000
```

For a more serious training run with better results:

```shell
python run_ga.py --pop-size 100 --max-evaluations 1000 --total-timesteps 1000000
```

### Configuration Parameters

The following parameters control the GA co-design process:

| Parameter | Description | Default/Example |
|-----------|-------------|-----------------|
| `exp-name` | Name of the experiment | `'test_ga'` |
| `env-name` | Environment to test in | `'Walker-v0'` |
| `pop-size` | Size of the population | Varies |
| `structure-shape` | Dimensions of the robot structure | `(5,5)` |
| `max-evaluations` | Maximum number of unique robots to evaluate | Varies |
| `num-cores` | Number of robots to train in parallel | `4` |
| `eval-interval` | Timesteps between evaluations | `10000` |
| `total-timesteps` | Total timesteps for controller training | `100000` |

For a complete list of parameters:
```shell
python run_ga.py --help
```

Sources: examples/README.md

## Evaluation Process and Parallelization

The GA evaluation process leverages Evolution Gym's simulation capabilities to assess each robot design:

```mermaid
graph TD
    A["Robot Design Population"] --> B["Parallel Evaluation"]
    B --> C["Core 1: Robot Design 1"]
    B --> D["Core 2: Robot Design 2"]
    B --> E["Core 3: Robot Design 3"]
    B --> F["Core n: Robot Design n"]
    
    C --> G["EvoWorld Instantiation"]
    D --> G
    E --> G
    F --> G
    
    G --> H["Controller Training (PPO)"]
    H --> I["Performance Assessment"]
    I --> J["Fitness Ranking"]
    J --> K["Selection for Next Generation"]
```

### Evaluation Title: Parallel Evaluation of Robot Designs

The evaluation process is computationally intensive, as each design requires:
1. Instantiation in the simulation environment
2. Training a controller (typically with PPO)
3. Performance assessment in the target task

Evolution Gym allows parallel evaluation using the `num-cores` parameter, which significantly speeds up the co-design process. The actual number of processes created will be `num-cores * n-envs`.

Sources: examples/README.md

## Visualizing and Analyzing Results

After running a GA experiment, you can visualize the evolved robots:

```shell
python visualize.py --env-name "Walker-v0"
```

### Creating GIFs of Evolved Robots

To create GIFs of your evolved robots, configure the `make_gifs.py` script:

```python
my_job = Job(
    name = 'ga_walking_experiment_gifs',
    experiment_names= ['ga_walking_experiment'],
    env_names = ['Walker-v0'],
    load_dir = exp_root,
    ranks = [i for i in range(5)],
    organize_by_generation=True,
)
```

This will create GIFs for the top 5 robots in each generation, organized by generation.

Sources: examples/README.md

## Performance Considerations and Best Practices

For effective GA co-design experiments:

1. **Population size**: Larger populations provide more diversity but require more computation
2. **Evaluation budget**: Set `max-evaluations` based on your computational resources
3. **Controller training**: Increase `total-timesteps` to at least 1e6 for better controller optimization
4. **Parallelization**: Use `num-cores` to speed up evaluation
5. **Environment selection**: Start with simpler environments like `Walker-v0` before tackling more complex tasks

Note that the default parameters in the examples are set for testing purposes and will not produce task-performant robots. For serious experiments, refer to the evaluation parameters from [Appendix D of the Evolution Gym paper](https://arxiv.org/pdf/2201.09863).

Sources: examples/README.md

## Dependencies

The genetic algorithm implementation in Evolution Gym relies on several dependencies:

```
neat-python @ git+https://github.com/yunshengtian/neat-python@2762ab630838520ca6c03a866e8a158f592b0370
stable-baselines3
```

The modified `neat-python` package provides evolutionary algorithm functionality, while `stable-baselines3` is used for the PPO implementation that trains controllers for each robot design.

Sources: requirements.txt

## Summary

Genetic algorithms in Evolution Gym provide a powerful approach for co-designing soft robots, simultaneously optimizing both morphology and control. The process involves:

1. Representing robots as voxel matrices with neural network controllers
2. Evaluating designs through physics simulation and controller training
3. Evolving designs over multiple generations through selection, crossover, and mutation
4. Visualizing and analyzing the results

This approach enables the discovery of robot designs that are well-adapted to their target tasks, with physical structures and controllers that complement each other.

---

# Page: Bayesian Optimization for Co-Design

# Bayesian Optimization for Co-Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document details the Bayesian Optimization (BO) implementation within Evolution Gym for co-designing robot morphology and control policies. It covers how to use BO for optimizing robot designs, the underlying implementation, and best practices. For information about other optimization algorithms, see [Genetic Algorithms for Co-Design](#4.2) and [CPPN-NEAT for Co-Design](#4.4). For controller-only optimization, see [PPO for Controller Optimization](#4.1).

## Bayesian Optimization Overview

Bayesian Optimization is a sample-efficient global optimization approach particularly well-suited for expensive black-box functions. In Evolution Gym, it provides an efficient method for co-designing robot morphology and control by:

1. Building a probabilistic surrogate model (Gaussian Process) of the design-performance relationship
2. Using an acquisition function to balance exploration and exploitation
3. Sequentially selecting the most promising designs for evaluation

This approach is especially valuable for co-design since evaluating each morphology requires training a controller and simulating the robot, which is computationally expensive.

### Bayesian Optimization in Evolution Gym Architecture

```mermaid
graph TD
    subgraph "Bayesian Optimization Components"
        RunBO["run_bo.py"] --> |initializes| GPyOptBO["GPyOpt Interface"]
        GPyOptBO --> |builds| GPModel["Gaussian Process Model"]
        GPyOptBO --> |defines| AcqFunc["Acquisition Function"]
        GPModel --> |informs| AcqFunc
        AcqFunc --> |selects| NextDesign["Next Design Parameters"]
    end
    
    subgraph "Design Evaluation Pipeline"
        NextDesign --> |creates| Robot["Robot Design"]
        Robot --> |instantiated in| EvoWorld["EvoWorld"]
        EvoWorld --> |simulated by| EvoSim["EvoSim"]
        PPO["PPO Controller"] --> |controls| Robot
        EvoSim --> |produces| Reward["Task Reward"]
    end
    
    Reward --> |updates| GPModel
    
    subgraph "Results Management"
        GPyOptBO --> |stores| Results["saved_data/exp_name"]
        Results --> |visualized by| Visualizer["visualize.py"]
    end
```

Sources: [requirements.txt:2](). This diagram shows that Evolution Gym uses a customized version of GPyOpt for the Bayesian optimization implementation.

## Implementation Details

Evolution Gym's Bayesian Optimization implementation leverages a modified version of the GPyOpt library, which provides:

- Gaussian Process regression models
- Various acquisition functions (Expected Improvement, Upper Confidence Bound, etc.)
- Optimization of acquisition functions
- Handling of design constraints

### Bayesian Optimization Workflow

```mermaid
sequenceDiagram
    participant User
    participant RunBO as "run_bo.py"
    participant GPyOpt as "GPyOpt Interface"
    participant EvoGym as "Evolution Gym"
    participant PPO as "PPO Controller"
    
    User->>RunBO: Execute with parameters
    RunBO->>GPyOpt: Initialize optimization
    
    loop For max-evaluations
        GPyOpt->>GPyOpt: Update GP model
        GPyOpt->>GPyOpt: Optimize acquisition function
        GPyOpt->>GPyOpt: Select next design
        GPyOpt->>EvoGym: Create robot with design
        EvoGym->>PPO: Train controller for total-timesteps
        PPO->>EvoGym: Apply control policy
        EvoGym->>GPyOpt: Return performance metric
    end
    
    GPyOpt->>RunBO: Return optimized design
    RunBO->>User: Save results to saved_data/exp_name
```

Sources: [examples/README.md:20-32, 38]()

## Running Bayesian Optimization Experiments

To run a Bayesian Optimization experiment for co-designing robots, use the `run_bo.py` script from the examples directory:

```bash
python run_bo.py --eval-interval 10000 --total-timesteps 100000
```

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `exp-name` | Experiment name (saved to `saved_data/exp_name`) | "test_bo" |
| `env-name` | Environment for co-design (e.g., "Walker-v0") | "Walker-v0" |
| `pop-size` | Population size for the algorithm | 5 |
| `structure-shape` | Dimensions of robot's voxel matrix (m,n) | (3,3) |
| `max-evaluations` | Maximum number of unique robots to evaluate | 50 |
| `num-cores` | Number of robots to train in parallel | 1 |
| `eval-interval` | Evaluation interval for controller optimization | 10000 |
| `total-timesteps` | Total timesteps for training controllers | 100000 |

Sources: [examples/README.md:20-27, 38]()

### Important Notes

- The defaults are set for testing purposes and will not produce task-performant robots. For serious experiments, increase parameters based on your compute availability.
- The total number of processes created will be `num-cores * n-envs`.
- For replicating the results from the original paper, reference evaluation parameters from Appendix D of the Evolution Gym paper.

## Visualizing and Analyzing Results

After running a Bayesian Optimization experiment, you can visualize the results using:

```bash
python visualize.py --env-name "Walker-v0"
```

This command will let you interactively explore the evolved robots and their performance. Follow the on-screen instructions to navigate through the results.

### Generating Media

You can also generate GIFs of the evolved robots using the `make_gifs.py` script. The script allows you to:

1. Set the resolution of produced GIFs
2. Select which robots to include based on their performance rank
3. Organize outputs by experiment or generation
4. Customize file paths and naming

Sources: [examples/README.md:44-82]()

## Comparison with Other Co-Design Methods

Evolution Gym supports multiple approaches for co-designing robots:

| Method | Strengths | Best For |
|--------|-----------|----------|
| Bayesian Optimization | Sample-efficient, builds model of design space | Expensive evaluations, moderate parameter spaces |
| Genetic Algorithms | Explores diverse solutions, handles constraints | Large parameter spaces, multi-objective problems |
| CPPN-NEAT | Generates complex, regular structures | Evolving regular patterns, producing diverse designs |

Bayesian Optimization is particularly well-suited when:
- Each robot evaluation is computationally expensive
- The parameter space is of moderate dimensionality (typically < 20 parameters)
- Sample efficiency is crucial

Sources: [examples/README.md:18-40]()

## Best Practices

For effective use of Bayesian Optimization in Evolution Gym:

1. **Parameter Space Definition**: 
   - Keep the parameter space compact but expressive
   - Consider domain knowledge when defining bounds
   
2. **Computational Resources**:
   - Allocate adequate resources for controller training
   - Use `num-cores` to parallelize evaluations

3. **Hyperparameter Tuning**:
   - Experiment with different acquisition functions
   - Balance exploration and exploitation based on your needs

4. **Experiment Management**:
   - Run multiple experiments with different random seeds
   - Use higher `total-timesteps` for thorough controller optimization
   - Start with small experiments and gradually scale up

5. **Visualization**:
   - Regularly visualize intermediate results to check progress
   - Create GIFs of best designs for analysis and presentation

Sources: [examples/README.md:35-42]()

## Dependencies and Installation

Bayesian Optimization in Evolution Gym relies on a custom fork of GPyOpt that has been modified for compatibility. This dependency is specified in the requirements.txt file:

```
GPyOpt @ git+https://github.com/yunshengtian/GPyOpt@5fc1188ffdefea9a3bc7964a9414d4922603e904
```

To ensure the correct version is installed, use the provided requirements.txt file when setting up Evolution Gym.

Sources: [requirements.txt:2]()

## Conclusion

Bayesian Optimization offers a powerful, sample-efficient approach for co-designing robot morphology and control in Evolution Gym. By intelligently modeling the relationship between design parameters and performance, it can find high-performing designs with fewer evaluations than other methods, making it valuable for computationally intensive co-design tasks.

The integration with Evolution Gym allows researchers to easily experiment with different robot designs and control policies, leveraging the power of Bayesian Optimization to efficiently explore the design space while managing computational resources effectively.

---

# Page: CPPN-NEAT for Co-Design

# CPPN-NEAT for Co-Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/run_bo.py](examples/run_bo.py)
- [examples/run_cppn_neat.py](examples/run_cppn_neat.py)
- [examples/run_group_ppo.py](examples/run_group_ppo.py)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document explains the CPPN-NEAT algorithm implementation in Evolution Gym for co-designing robot morphology and control policies. CPPN-NEAT combines Compositional Pattern Producing Networks (CPPNs) with NeuroEvolution of Augmenting Topologies (NEAT) to generate and evolve robot designs alongside their controllers. For information about other co-design algorithms like Genetic Algorithms or Bayesian Optimization, see [Genetic Algorithms for Co-Design](#4.2) and [Bayesian Optimization for Co-Design](#4.3).

Sources: [examples/README.md:18-32](), [examples/run_cppn_neat.py:1-27]()

## CPPN-NEAT Overview

CPPN-NEAT combines two powerful techniques:

1. **CPPNs (Compositional Pattern Producing Networks)**: Neural networks that generate patterns or structures based on geometric coordinates.
2. **NEAT (NeuroEvolution of Augmenting Topologies)**: An evolutionary algorithm that evolves both the weights and structure of neural networks.

In Evolution Gym, CPPN-NEAT is implemented as a co-design algorithm that simultaneously optimizes robot morphology (the physical structure) and control policies (how the robot moves).

```mermaid
graph TD
    subgraph "CPPN-NEAT Algorithm"
        NEAT["NEAT Algorithm"] --> CPPN["Compositional Pattern Producing Networks"]
        CPPN --> |"Generates"| RobotDesigns["Robot Morphologies"]
        NEAT --> |"Optimizes"| ControlPolicy["Control Policies"]
    end
    
    subgraph "Evaluation Process"
        RobotDesigns --> |"Create"| Robot["Robot Instance"]
        ControlPolicy --> |"Control"| Robot
        Robot --> |"Evaluated in"| Environment["EvoGym Environment"]
        Environment --> |"Produces"| Fitness["Fitness Score"]
        Fitness --> |"Feedback to"| NEAT
    end
```

Sources: [examples/run_cppn_neat.py:1-27](), [requirements.txt:1]()

## Implementation in Evolution Gym

The CPPN-NEAT implementation in Evolution Gym relies on the `neat-python` library with custom modifications. The algorithm is structured to work within the Evolution Gym's co-design framework.

```mermaid
flowchart TD
    subgraph "CPPN-NEAT Process Flow"
        runCPPN["run_cppn_neat()"] --> Initialize["Initialize Population"]
        Initialize --> EvaluateGen["Evaluate Generation"]
        EvaluateGen --> |"For each robot"| Train["Train Control Policy (PPO)"]
        Train --> Evaluate["Evaluate Performance"]
        Evaluate --> |"Fitness"| Reproduce["Reproduce & Mutate"]
        Reproduce --> |"Next Generation"| EvaluateGen
        Evaluate --> |"Termination Condition"| BestRobot["Return Best Robot & Fitness"]
    end
```

Sources: [examples/run_cppn_neat.py:5-23](), [requirements.txt:1]()

## Core Components

### 1. CPPN Architecture

The CPPN takes coordinates as input and produces a pattern that defines the robot's morphology. In Evolution Gym, this translates to a voxel-based representation of the robot structure.

```mermaid
graph LR
    subgraph "CPPN Neural Network"
        Input["Input Layer (x,y coordinates)"] --> Hidden["Hidden Layers (various activation functions)"]
        Hidden --> Output["Output Layer (material type)"]
    end
    
    Output --> |"Maps to"| VoxelGrid["Voxel Grid Representation"]
    VoxelGrid --> |"Creates"| RobotStructure["Robot Structure"]
```

### 2. NEAT Evolution Process

```mermaid
graph TD
    subgraph "NEAT Process"
        initialize["Initialize Population"] --> evaluate["Evaluate Fitness"]
        evaluate --> selection["Selection"]
        selection --> crossover["Crossover"]
        crossover --> mutation["Mutation"]
        mutation --> |"Next Generation"| evaluate
    end
    
    subgraph "Speciation"
        species["Group Similar Networks"] --> protect["Protect Innovation"]
    end
    
    selection --> species
```

### 3. Robot Evaluation

Each generated robot design is evaluated by:
1. Training a control policy using PPO
2. Testing the robot's performance in the specified environment
3. Computing fitness based on task completion metrics

Sources: [examples/run_cppn_neat.py:23](), [examples/README.md:18-40]()

## Usage in Evolution Gym

To run CPPN-NEAT co-design in Evolution Gym, use the `run_cppn_neat.py` script with appropriate parameters:

```
python run_cppn_neat.py --exp-name [experiment_name] --env-name [environment_name] --pop-size [population_size] --structure-shape [shape] --max-evaluations [max_evals] --num-cores [cores] [PPO parameters]
```

Key parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `exp-name` | Name of the experiment | 'test_cppn' |
| `env-name` | Environment to evaluate robots in | 'Walker-v0' |
| `pop-size` | Population size for each generation | 3 |
| `structure-shape` | Shape of the robot structure as (m,n) | (5,5) |
| `max-evaluations` | Maximum number of robots to evaluate | 6 |
| `num-cores` | Number of robots to evaluate simultaneously | 3 |

Additional PPO parameters control how each robot's controller is trained.

Sources: [examples/run_cppn_neat.py:13-20](), [examples/README.md:20-32]()

## Integration with Evolution Gym

```mermaid
graph TD
    runCPPNNEAT["run_cppn_neat()"] --> evoGym["Evolution Gym Environment"]
    
    subgraph "CPPN-NEAT Generation"
        CPPNGenerator["CPPN Structure Generator"] --> RobotStructure["Robot Structure Matrix"]
    end
    
    subgraph "PPO Training"
        PPOTrainer["PPO Trainer"] --> Controller["Robot Controller"]
    end
    
    RobotStructure --> |"Define Morphology"| evoGym
    Controller --> |"Define Control"| evoGym
    evoGym --> |"Fitness"| runCPPNNEAT
    runCPPNNEAT --> CPPNGenerator
    runCPPNNEAT --> PPOTrainer
```

The CPPN-NEAT algorithm interfaces with Evolution Gym's environment system to:
1. Generate robot designs through CPPNs
2. Create robot instances in the simulation environment
3. Train controllers using PPO
4. Evaluate performance and provide fitness feedback
5. Evolve the population of CPPNs to create better designs

Sources: [examples/run_cppn_neat.py:5-23](), [examples/README.md:18-40]()

## Results Visualization

After running CPPN-NEAT experiments, results can be visualized using the visualization tools provided by Evolution Gym:

```
python visualize.py --env-name [environment_name]
```

This allows you to inspect the evolved robot designs and observe their behavior in the specified environment.

For creating animated gifs of the evolved robots, use:

```
python make_gifs.py
```

Sources: [examples/README.md:44-82]()

## Experimental Workflow

```mermaid
graph LR
    setup["Setup Experiment Parameters"] --> run["Run CPPN-NEAT Algorithm"]
    run --> results["Save Results"]
    results --> visualize["Visualize Best Robots"]
    visualize --> analyze["Analyze Performance"]
    analyze --> |"Refine Parameters"| setup
```

A typical workflow involves:
1. Setting up experiment parameters
2. Running the CPPN-NEAT algorithm
3. Saving results to `saved_data/exp_name`
4. Visualizing the best robots
5. Analyzing performance and refining parameters for future experiments

Sources: [examples/README.md:18-82](), [examples/run_cppn_neat.py:5-27]()

## Conclusion

The CPPN-NEAT implementation in Evolution Gym provides a powerful method for co-designing robot morphology and control policies. By leveraging the pattern-generating capabilities of CPPNs and the evolutionary approach of NEAT, this method can discover novel robot designs that are well-suited to specific tasks. The integration with Evolution Gym's simulation environment allows for efficient evaluation and optimization of these designs.

---

# Page: Tutorials and Examples

# Tutorials and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [tutorials/README.md](tutorials/README.md)

</details>



This page provides a comprehensive guide to the tutorials and examples available in Evolution Gym. These resources help users understand the framework's capabilities and learn how to use it effectively for robot design and control co-optimization. 

For installation instructions, please refer to [Installation](#1.1). For details about the core architecture and components, see [Architecture](#2).

## Overview

Evolution Gym includes tutorials that demonstrate basic functionality and examples that showcase more complex applications like control optimization and co-design experiments. This documentation will help you navigate these resources and choose the appropriate starting point based on your needs.

```mermaid
graph TD
    subgraph "Learning Path"
        Start["Start Here"] --> BasicAPI["Basic API Tutorial"]
        BasicAPI --> RenderOptions["Rendering Options Tutorial"]
        RenderOptions --> CustomEnv["Custom Environment Tutorial"]
        CustomEnv --> SimpleExamples["Simple Examples"]
        SimpleExamples --> CoDesign["Co-Design Examples"]
    end

    subgraph "Documentation Resources"
        Tutorials["Tutorials Directory"]
        Examples["Examples Directory"]
        VisTools["Visualization Tools"]
    end

    Tutorials --> BasicAPI
    Tutorials --> RenderOptions
    Tutorials --> CustomEnv
    Examples --> SimpleExamples
    Examples --> CoDesign
    Examples --> VisTools
```

Sources: [tutorials/README.md:1-25](), [examples/README.md:1-7]()

## Tutorials

### Basic API Usage

The basic API tutorial demonstrates how to create, step, and render an EvoGym simulator with objects of your choice. This tutorial provides the foundation for understanding how the Evolution Gym simulator works.

Key concepts covered:
- Creating an EvoGym simulator
- Adding objects to the simulation
- Stepping through simulation
- Basic rendering

```mermaid
graph LR
    subgraph "Basic API Tutorial Flow"
        Create["Create Simulator"] --> AddObjects["Add Objects"]
        AddObjects --> StepSim["Step Simulation"]
        StepSim --> RenderSim["Render Simulation"]
    end

    subgraph "Code Components"
        EvoWorld["EvoWorld"]
        EvoSim["EvoSim"]
        EvoViewer["EvoViewer"]
    end

    Create -.-> EvoWorld
    AddObjects -.-> EvoWorld
    StepSim -.-> EvoSim
    RenderSim -.-> EvoViewer
```

You can find this tutorial in the file `basic_api.py` within the tutorials directory.

Sources: [tutorials/README.md:9-11]()

### Rendering Options

Evolution Gym provides various rendering options that you can explore in the rendering options tutorial. This tutorial helps you understand the different visualization capabilities of the framework.

| Rendering Option | Description |
|------------------|-------------|
| to-debug-screen  | Render to EvoGym's default viewer |
| to-numpy-array   | Render to a numpy array (visualized with OpenCV) |
| special-options  | Render with special flags (for pretty visualization) |
| very-fast        | Render without FPS limit |

You can run the tutorial with different options using:
```
python rendering_options.py --render-option [option]
```

Sources: [tutorials/README.md:13-25]()

### Custom Environment Creation

Evolution Gym allows you to create custom environments for specific tasks. The tutorial demonstrates how to:
- Define a custom environment
- Register it with EvoGym
- Visualize the environment

There is an example of custom environment creation in `envs/simple_env.py`, which is registered in `envs/__init__.py`. You can visualize this environment by running `visualize_simple_env.py`.

```mermaid
graph TD
    subgraph "Custom Environment Creation"
        Define["Define Environment Class"] --> Register["Register Environment"]
        Register --> Use["Use Environment in Simulation"]
    end

    subgraph "Environment Components"
        Objects["Define Objects"]
        Robot["Define Robot"]
        Reward["Define Reward Function"]
        ObsSpace["Define Observation Space"]
        ActionSpace["Define Action Space"]
    end

    Define --> Objects
    Define --> Robot
    Define --> Reward
    Define --> ObsSpace
    Define --> ActionSpace
```

Sources: [tutorials/README.md:5-7]()

## Examples

The examples directory contains more advanced applications that showcase Evolution Gym's capabilities for robot control optimization and co-design. These examples help users understand how to set up and run experiments for evolving robot controllers and morphologies.

### PPO (Control Optimization)

The PPO example demonstrates how to train a robot's policy using Proximal Policy Optimization in a specific environment.

To run the PPO example:
```
python run_ppo.py --n-envs 4 --n-eval-envs 4 --n-evals 4 --eval-interval 10000 --total-timesteps 100000
```

Key parameters:
- `n-envs`: Number of environments to run in parallel
- `n-eval-envs`: Number of evaluation environments
- `n-evals`: Number of evaluations
- `eval-interval`: Frequency of evaluations
- `total-timesteps`: Total number of simulation steps

Results are saved to `saved_data/test_ppo`. For serious training runs, setting `total-timesteps > 1e6` is recommended.

Sources: [examples/README.md:8-16]()

### Co-Design Algorithms

Evolution Gym provides three co-design algorithms for simultaneously optimizing robot morphology and control:

1. **Genetic Algorithm (GA)**
2. **Bayesian Optimization (BO)**
3. **CPPN-NEAT**

All three algorithms share common core parameters:

| Parameter | Description |
|-----------|-------------|
| `exp-name` | Experiment name (files saved to `saved_data/exp_name`) |
| `env-name` | Environment name for co-design |
| `pop-size` | Population size for evolution |
| `structure-shape` | Robot voxel matrix dimensions `(m,n)` |
| `max-evaluations` | Maximum number of unique robots to evaluate |
| `num-cores` | Number of robots to train in parallel |

You can run these algorithms with:

```
python run_ga.py --eval-interval 10000 --total-timesteps 100000
python run_bo.py --eval-interval 10000 --total-timesteps 100000
python run_cppn_neat.py --eval-interval 10000 --total-timesteps 100000
```

Note: The default parameters are set for testing purposes and may not produce task-performant robots. Consider increasing parameters based on your computational resources.

```mermaid
graph TD
    subgraph "Co-Design Process"
        Initialize["Initialize Population"] --> Evaluate["Evaluate Fitness"]
        Evaluate --> Selection["Selection"]
        Selection --> Reproduce["Reproduction/Mutation"]
        Reproduce --> Evaluate
    end

    subgraph "Algorithm Variations"
        GA["Genetic Algorithm"]
        BO["Bayesian Optimization"]
        CPPN["CPPN-NEAT"]
    end

    GA --> Initialize
    BO --> Initialize
    CPPN --> Initialize
```

Sources: [examples/README.md:18-42]()

### Visualization Tools

Evolution Gym provides tools to visualize the results of co-design experiments. You can visualize results using:

```
python visualize.py --env-name "Walker-v0"
```

Replace "Walker-v0" with the appropriate environment name for your experiment. Follow the on-screen instructions to complete the visualization process.

Sources: [examples/README.md:44-52]()

### Making GIFs

The framework also includes a script to generate GIFs from co-design experiments. The script (`make_gifs.py`) allows you to configure various parameters:

| Parameter | Description |
|-----------|-------------|
| `GIF_RESOLUTION` | Resolution of produced GIFs |
| `name` | Output directory (`saved_data/all_media/name`) |
| `experiment_names` | Array of experiments to generate GIFs for |
| `env_names` | Corresponding environments |
| `load_dir` | Directory where experiments are stored |
| `generations` | Generation numbers to use (default: all) |
| `ranks` | Which robots to use based on reward ranking (default: all) |
| `organize_by_experiment` | Whether to organize GIFs by experiment |
| `organize_by_generation` | Whether to organize GIFs by generation |

Example configuration:

```python
my_job = Job(
    name = 'ga_walking_experiment_gifs',
    experiment_names= ['ga_walking_experiment'],
    env_names = ['Walker-v0'],
    load_dir = exp_root,
    ranks = [i for i in range(5)],
    organize_by_generation=True,
)
```

This example generates GIFs for the top 5 robots in each generation of the `ga_walking_experiment` in the `Walker-v0` environment.

Sources: [examples/README.md:54-82]()

## Relation to Evolution Gym Components

The tutorials and examples demonstrate different aspects of the Evolution Gym framework, connecting to its various components and capabilities.

```mermaid
graph LR
    subgraph "Tutorials and Examples"
        BasicAPI["Basic API Tutorial"]
        RenderOptions["Rendering Options Tutorial"]
        CustomEnv["Custom Environment Tutorial"]
        PPO["PPO Example"]
        CoDesign["Co-Design Examples"]
        Visualization["Visualization Tools"]
    end

    subgraph "Evolution Gym Components"
        EvoWorld["EvoWorld"]
        EvoSim["EvoSim"]
        EvoViewer["EvoViewer"]
        Environments["Environments"]
        OptAlgos["Optimization Algorithms"]
    end

    BasicAPI --> EvoWorld
    BasicAPI --> EvoSim
    RenderOptions --> EvoViewer
    CustomEnv --> Environments
    PPO --> OptAlgos
    PPO --> EvoSim
    CoDesign --> OptAlgos
    CoDesign --> EvoWorld
    CoDesign --> EvoSim
    Visualization --> EvoViewer
```

This diagram shows how the tutorials and examples relate to the core components of Evolution Gym. The Basic API Tutorial introduces the EvoWorld and EvoSim components. The Rendering Options Tutorial focuses on the EvoViewer component. The Custom Environment Tutorial teaches users how to create custom Environments. The PPO Example demonstrates control optimization using the Optimization Algorithms and EvoSim components. The Co-Design Examples showcase design and control co-optimization using various components. Finally, the Visualization Tools help users visualize their results using the EvoViewer component.

Sources: [tutorials/README.md:1-25](), [examples/README.md:1-82]()

## Learning Pathway Recommendation

Depending on your goals and experience level, here's a recommended path through the tutorials and examples:

```mermaid
graph TD
    Start["Start Here"] --> Goal{"What's your goal?"}
    
    Goal -->|"Learn the basics"| BasicAPI["Basic API Tutorial"]
    Goal -->|"Understand visualization"| RenderOptions["Rendering Options"]
    Goal -->|"Create custom task"| CustomEnv["Custom Environment"]
    Goal -->|"Optimize controller"| PPO["PPO Example"]
    Goal -->|"Co-optimize design & control"| CoDesign["Co-Design Examples"]
    
    BasicAPI --> RenderOptions
    RenderOptions --> CustomEnv
    CustomEnv --> PPO
    PPO --> CoDesign
    
    subgraph "Beginner"
        BasicAPI
        RenderOptions
    end
    
    subgraph "Intermediate"
        CustomEnv
        PPO
    end
    
    subgraph "Advanced"
        CoDesign
    end
```

This diagram provides a suggested learning path based on your goals. For beginners, starting with the Basic API and Rendering Options tutorials builds a strong foundation. Intermediate users can move on to creating Custom Environments and experimenting with PPO for controller optimization. Advanced users can explore Co-Design algorithms for simultaneous optimization of robot morphology and control.

Sources: [tutorials/README.md:1-25](), [examples/README.md:1-82]()

---

# Page: Basic API Usage

# Basic API Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tutorials/README.md](tutorials/README.md)
- [tutorials/basic_api.py](tutorials/basic_api.py)
- [tutorials/rendering_options.py](tutorials/rendering_options.py)

</details>



This document provides a comprehensive guide to the basic API usage in Evolution Gym (EvoGym). It covers how to create simulated worlds, add robots, run simulations, and visualize the results using the core EvoGym components. For information about visualization tools specifically, see [Visualization Tools](#5.2). For advanced examples, refer to [Advanced Examples](#5.4).

## Core API Components

Evolution Gym provides three main API components that form the foundation for all simulations:

1. **EvoWorld** - Creates and manages the simulated environment and objects
2. **EvoSim** - Runs the physics simulation on the world
3. **EvoViewer** - Provides visualization of the simulation

These components work together in a sequential workflow:

```mermaid
graph LR
    A["EvoWorld"] --> B["EvoSim"]
    B --> C["EvoViewer"]
    
    subgraph "Functionality"
        A -.- D["Create and configure world"]
        B -.- E["Run physics simulation"]
        C -.- F["Visualize simulation"]
    end
```

Sources: [tutorials/basic_api.py:1-31]()

## Creating a World

The `EvoWorld` class is the starting point for any EvoGym simulation. It allows you to create environments either from JSON files or programmatically.

### Creating a World from JSON

```mermaid
graph TD
    A["JSON File"] --> B["EvoWorld.from_json()"]
    B --> C["EvoWorld Object"]
    C --> D["world.pretty_print()"]
```

To create a world from a JSON file:

```python
world = EvoWorld.from_json('path/to/environment.json')
world.pretty_print()  # Optional: prints a text representation of the world
```

The JSON file contains the definition of the environment, including terrain, obstacles, and other fixed objects.

Sources: [tutorials/basic_api.py:6-8]()

## Adding Robots and Objects

After creating a world, you can add robots and other objects to it. Evolution Gym provides utilities to generate sample robots or you can define custom structures.

### Adding a Sample Robot

```mermaid
graph TD
    A["sample_robot(size)"] --> B["robot_structure, robot_connections"]
    B --> C["world.add_from_array()"]
    C --> D["Updated EvoWorld"]
```

To add a randomly generated robot:

```python
robot_structure, robot_connections = sample_robot((5, 5))  # Create a 5x5 robot
world.add_from_array(
    name='robot', 
    structure=robot_structure, 
    x=3,  # x position
    y=1,  # y position
    connections=robot_connections
)
```

The `sample_robot()` function generates a random robot structure and its connections. The `add_from_array()` method adds this robot to the world at the specified position.

Sources: [tutorials/basic_api.py:10-20]()

## Setting Up a Simulation

Once your world is populated with objects and robots, you can create a simulation using `EvoSim`:

```mermaid
graph TD
    A["EvoWorld Object"] --> B["EvoSim(world)"]
    B --> C["sim.reset()"]
    C --> D["Ready for simulation"]
```

```python
sim = EvoSim(world)
sim.reset()  # Initialize the simulation state
```

The `EvoSim` object handles the physics simulation and time stepping. The `reset()` method initializes the simulation to its starting state.

Sources: [tutorials/basic_api.py:22-25]()

## Setting Up Visualization

To visualize your simulation, use the `EvoViewer` class:

```mermaid
graph TD
    A["EvoSim Object"] --> B["EvoViewer(sim)"]
    B --> C["viewer.track_objects(...)"]
    C --> D["Ready for rendering"]
```

```python
viewer = EvoViewer(sim)
viewer.track_objects('robot', 'box')  # Specify objects to track with the camera
```

The `track_objects()` method tells the viewer which objects to follow with the camera during simulation.

Sources: [tutorials/basic_api.py:27-30](), [tutorials/rendering_options.py:25-27]()

## Rendering Options

EvoGym provides several rendering options to visualize your simulation:

| Option | Method | Description |
|--------|--------|-------------|
| Debug Screen | `viewer.render('screen')` | Render to EvoGym's default viewer |
| Numpy Array | `viewer.render('img')` | Render to a numpy array (can be processed or displayed using OpenCV) |
| Special Options | `viewer.render('screen', hide_grid=True, ...)` | Customize rendering with various parameters |
| Unlimited FPS | `viewer.set_target_rps(None)` | Remove FPS limit for faster simulation |

### Rendering Parameters

When using the `render()` method, you can pass several parameters to customize the visualization:

```python
viewer.render(
    'screen',            # Output mode
    verbose=True,        # Show FPS and other info
    hide_background=False,
    hide_grid=True,
    hide_edges=False,
    hide_voxels=False
)
```

Sources: [tutorials/rendering_options.py:41-80](), [tutorials/README.md:14-25]()

## Running the Simulation Loop

The core of your EvoGym simulation is the main loop where you:
1. Set actions for your robots
2. Step the simulation forward
3. Render the current state

```mermaid
sequenceDiagram
    participant User
    participant Action
    participant Simulation
    participant Renderer
    
    loop For each timestep
        User->>Action: Create action vector
        Action->>Simulation: sim.set_action('robot', action)
        Simulation->>Simulation: sim.step()
        Simulation->>Renderer: viewer.render('screen')
    end
```

A basic simulation loop looks like this:

```python
for i in range(500):  # Run for 500 timesteps
    # Create and set an action for the robot
    action = np.random.uniform(
        low=0.6, 
        high=1.6, 
        size=(sim.get_dim_action_space('robot'),)
    )
    sim.set_action('robot', action)
    
    # Step the simulation forward
    sim.step()
    
    # Render the current state
    viewer.render('screen')
```

The `set_action()` method takes the name of the object and an action vector. The action vector's size must match the object's action space, which you can get with `get_dim_action_space()`.

Sources: [tutorials/basic_api.py:32-45](), [tutorials/rendering_options.py:45-80]()

## Complete API Workflow

Here's a diagram showing the complete workflow for using the EvoGym API:

```mermaid
graph TD
    A["Import required modules"] --> B["Create world (EvoWorld)"]
    B --> C["Add objects and robots"]
    C --> D["Create simulation (EvoSim)"]
    D --> E["Initialize simulation (sim.reset())"]
    E --> F["Create viewer (EvoViewer)"]
    F --> G["Setup camera tracking"]
    
    G --> H["Enter simulation loop"]
    
    subgraph "Simulation Loop"
        H --> I["Create action"]
        I --> J["Set action (sim.set_action())"]
        J --> K["Step simulation (sim.step())"]
        K --> L["Render (viewer.render())"]
        L --> I
    end
    
    subgraph "Cleanup"
        L --> M["Exit loop"]
        M --> N["Close viewer (viewer.close())"]
    end
```

This workflow represents the fundamental pattern for using the EvoGym API to create and run simulations. The core components (EvoWorld, EvoSim, EvoViewer) work together to create a complete simulation environment where you can experiment with different robot designs and control policies.

Sources: [tutorials/basic_api.py:1-45](), [tutorials/rendering_options.py:1-84]()

## Getting the Robot's Action Space

To properly control a robot, you need to understand its action space. The dimension of the action space depends on the robot's structure and connections:

```python
action_dimension = sim.get_dim_action_space('robot')
```

Each actuator in the robot contributes to the action space dimension. Actions typically represent the target lengths of each actuator (values between 0.6 and 1.6).

Sources: [tutorials/basic_api.py:36-42](), [tutorials/rendering_options.py:47-53]()

## Summary

The basic API usage of Evolution Gym involves:

1. Creating a world with `EvoWorld`
2. Adding robots and objects to the world
3. Setting up a simulation with `EvoSim`
4. Visualizing the simulation with `EvoViewer`
5. Running a loop to set actions, step the simulation, and render

This workflow forms the foundation for all experiments in Evolution Gym, from simple simulations to complex co-optimization tasks. For more advanced examples, refer to [Advanced Examples](#5.4).

---

# Page: Visualization Tools

# Visualization Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/gym_test.py](examples/gym_test.py)
- [examples/make_gifs.py](examples/make_gifs.py)
- [examples/visualize.py](examples/visualize.py)
- [tutorials/basic_api.py](tutorials/basic_api.py)
- [tutorials/rendering_options.py](tutorials/rendering_options.py)

</details>



This page covers the visualization capabilities provided by the Evolution Gym framework, allowing users to render simulations, create visualizations, and generate media outputs for their robot experiments. For information about the design tool for creating custom environments, see [Design Tool](#5.3).

## Overview

Evolution Gym provides a versatile visualization system through the `EvoViewer` class, which interfaces with the C++ backend to render simulations. This page documents how to use these visualization tools for:

1. Real-time rendering of simulations
2. Creating images and videos
3. Customizing visualization parameters
4. Generating GIFs for experiment documentation

```mermaid
graph TD
    subgraph "Visualization System"
        EV["EvoViewer Class"]
        RO["Rendering Options"]
        TO["Tracking Objects"]
        MC["Media Creation"]
    end
    
    ES["EvoSim"] --> EV
    EV --> RO
    EV --> TO
    EV --> MC
    
    RO --> R1["Screen Rendering"]
    RO --> R2["Image Rendering"]
    RO --> R3["Advanced Options"]
    
    MC --> G["GIF Creation"]
    MC --> V["Video Export"]
```

Sources: [tutorials/rendering_options.py:25-80](), [examples/make_gifs.py:34-66]()

## EvoViewer Class

The `EvoViewer` class is the main interface for visualization in Evolution Gym. It connects to an `EvoSim` instance and provides methods to render the simulation state.

### Initialization and Basic Usage

To create a viewer:

1. First create a simulation using `EvoSim`
2. Initialize the viewer with the simulation object
3. Specify which objects to track in the viewer
4. Call the render method in your simulation loop

```mermaid
sequenceDiagram
    participant W as "EvoWorld"
    participant S as "EvoSim"
    participant V as "EvoViewer"
    participant R as "Rendering System"
    
    W->>S: "Creates simulation (EvoSim)"
    S->>V: "Initializes viewer (EvoViewer)"
    V->>V: "track_objects()"
    loop Simulation steps
        S->>S: "step()"
        S->>V: "State updated"
        V->>R: "render(mode)"
        R-->>V: "Visual output"
    end
```

Basic usage example:

```python
# Create world and simulation
world = EvoWorld.from_json('world_data/simple_environment.json')
sim = EvoSim(world)
sim.reset()

# Create and configure the viewer
viewer = EvoViewer(sim)
viewer.track_objects('robot', 'box')  # Objects to focus on

# Simulation loop
for i in range(500):
    sim.set_action('robot', action)
    sim.step()
    viewer.render('screen')  # Render to screen
```

Sources: [tutorials/basic_api.py:26-44](), [tutorials/rendering_options.py:25-28]()

## Rendering Options

`EvoViewer` provides several rendering modes and options to customize how simulations are visualized.

### Rendering Modes

Two primary rendering modes are available:

| Mode | Description | Return Value |
|------|-------------|--------------|
| `'screen'` | Renders to a debug window | None |
| `'img'` | Renders to a numpy array | RGB numpy array |

### Advanced Rendering Options

When calling the `render()` method, several optional parameters can be specified:

| Parameter | Type | Description |
|-----------|------|-------------|
| `verbose` | bool | Display additional information including render rate |
| `hide_background` | bool | Hide the background elements |
| `hide_grid` | bool | Hide the grid lines |
| `hide_edges` | bool | Hide the edges of objects |
| `hide_voxels` | bool | Hide the voxels |

Example with customized rendering options:

```python
viewer.render(
    'screen',
    verbose=True,
    hide_background=False,
    hide_grid=True,
    hide_edges=False,
    hide_voxels=False
)
```

### Render Speed Control

The `set_target_rps()` method allows controlling the target render rate (renders per second):

```python
# Set to 60 renders per second
viewer.set_target_rps(60)

# Set to unlimited rendering speed
viewer.set_target_rps(None)
```

Sources: [tutorials/rendering_options.py:31-80]()

## Rendering to Images

Instead of rendering to a screen, you can render to numpy arrays which can be processed, saved, or displayed using other libraries like OpenCV.

Example of rendering to a numpy array and displaying with OpenCV:

```python
# Render to numpy array
img = viewer.render('img')
  
# Convert RGB to BGR (OpenCV format) and display
img = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)
cv2.imshow("Open CV Window", img)
cv2.waitKey(1)
```

This approach is useful for:
- Creating custom visualizations
- Recording videos
- Processing the rendered images
- Headless rendering on servers

Sources: [tutorials/rendering_options.py:60-66]()

## Creating GIFs

Evolution Gym provides utilities to create GIFs from simulations, which is useful for documenting experiments and sharing results.

### GIF Creation Process

```mermaid
graph LR
    subgraph "GIF Creation Pipeline"
        S["Simulation Steps"] --> F["Frame Collection"]
        F --> G["GIF Assembly"]
        G --> O["Optimization"]
    end
    
    subgraph "Components Used"
        V["EvoViewer.render('img')"]
        I["imageio.mimsave()"]
        P["pygifsicle.optimize()"]
    end
    
    V --> F
    I --> G
    P --> O
```

The basic steps for creating a GIF are:

1. Configure an environment with `render_mode="img"`
2. Collect frames while stepping through the simulation
3. Save the frames as a GIF using `imageio`
4. Optionally optimize the GIF using `pygifsicle`

Example implementation from `save_robot_gif` function:

```python
# Create vectorized environment with image rendering
vec_env = make_vec_env(env_name, n_envs=1, env_kwargs={
    'body': structure[0],
    'connections': structure[1],
    "render_mode": "img",
})

# Collect frames
obs = vec_env.reset()
imgs = [vec_env.env_method('render')[0]]
while not done:
    action, _states = model.predict(obs, deterministic=True)
    obs, reward, done, info = vec_env.step(action)
    imgs.append(vec_env.env_method('render')[0])

# Save frames as GIF
imageio.mimsave('output.gif', imgs, duration=(1/50.0))

# Optimize GIF
optimize('output.gif')
```

Sources: [examples/make_gifs.py:34-66]()

## Visualizing Experiments

Evolution Gym includes utilities for visualizing completed experiments, allowing you to:

- View different generations of robots
- Visualize robots from co-design experiments
- Test robots from PPO training
- Compare designs from different experiments

The visualization tools support three types of experiments:
1. Co-design experiments (genetic algorithms, CPPN-NEAT)
2. Group PPO experiments
3. Standard PPO experiments

```mermaid
graph TD
    subgraph "Experiment Visualization Flow"
        E["Experiment Selection"]
        T["Experiment Type Detection"]
        R["Robot Selection"]
        S["Simulation Visualization"]
    end
    
    E --> T
    T --> CD["Co-Design"]
    T --> GP["Group PPO"]
    T --> P["PPO"]
    
    CD --> G["Generation Selection"]
    G --> R
    GP --> J["Job Selection"]
    J --> R
    P --> R
    
    R --> S
    
    subgraph "Visualization Parameters"
        I["Iteration Count"]
        RO["Rendering Options"]
    end
    
    I --> S
    RO --> S
```

The visualization workflow typically involves:

1. Selecting an experiment
2. Determining the experiment type (co-design, group PPO, or PPO)
3. Choosing a specific robot, generation, or job
4. Setting visualization parameters (iterations, rendering options)
5. Watching the simulation

Sources: [examples/visualize.py:41-224]()

## Gymnasium Compatibility

Evolution Gym environments also support standard Gymnasium rendering through the `render_mode` parameter when creating environments with `gym.make()`. This allows for integration with standard reinforcement learning visualization tools.

Example using the Gymnasium API:

```python
import gymnasium as gym
import evogym.envs
from evogym import sample_robot

body, connections = sample_robot((5,5))
env = gym.make('Walker-v0', body=body, render_mode='human')
env.reset()

while True:
    action = env.action_space.sample()
    ob, reward, terminated, truncated, info = env.step(action)
    # Rendering happens automatically with render_mode='human'
```

Sources: [examples/gym_test.py:1-19]()

## Best Practices

When using the visualization tools, consider the following:

1. **Performance**: Rendering can slow down simulations. Use `set_target_rps(None)` during training or when visualization isn't needed.

2. **Object Tracking**: Use `track_objects()` to focus the camera on specific objects in the simulation.

3. **Media Creation**: Generate GIFs for important experiments to document results.

4. **Custom Visualization**: Use the `'img'` render mode with external libraries for custom visualizations or post-processing.

5. **Headless Operation**: For servers without displays, use the `'img'` mode rather than `'screen'`.

Sources: [tutorials/rendering_options.py:41-80](), [examples/make_gifs.py:34-66]()

---

# Page: Design Tool

# Design Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/teaser-low-res.gif](images/teaser-low-res.gif)

</details>



The Design Tool is a graphical user interface for creating and configuring custom environments and robots in Evolution Gym. This document explains how to use the Design Tool, its primary components, and how to integrate its outputs with the Evolution Gym simulation system. For information about basic API usage, see [Basic API Usage](#5.1), and for visualization of created robots, see [Visualization Tools](#5.2).

## Overview

The Evolution Gym Design Tool is maintained in a separate repository from the main Evolution Gym codebase. It serves as a critical bridge between conceptual robot/environment design and the executable simulation code.

```mermaid
graph TB
    User["User"] --> DesignTool["Design Tool"]
    DesignTool --> EnvJSON["Environment JSON Files"]
    DesignTool --> RobotJSON["Robot JSON Files"]
    EnvJSON --> EvoWorldLoad["EvoWorld.from_json()"]
    RobotJSON --> BodyLoad["Robot body definition"]
    EvoWorldLoad --> SimWorld["Simulation World"]
    BodyLoad --> Environment["Environment Creation"]
    SimWorld --> Simulation["EvoSim/EvoGym Simulation"]
    Environment --> Simulation
```

Sources: [README.md:136-142]()

## Accessing the Design Tool

The Design Tool is maintained in a separate repository:

```
https://github.com/EvolutionGym/evogym-design-tool
```

As mentioned in the README, this tool provides a GUI for creating Evolution Gym environments. To use it, you'll need to:

1. Visit the repository link
2. Follow the installation instructions provided there
3. Launch the tool to start creating custom environments and robots

Sources: [README.md:137-138]()

## Design Tool Interface Components

Based on the demonstration GIF in the Evolution Gym README, the Design Tool interface includes several key components that allow for visual construction of environments and robots:

```mermaid
graph TD
    Interface["Design Tool Interface"] --> Canvas["Grid Canvas"]
    Interface --> Palette["Material Palette"]
    Interface --> Tools["Editing Tools"]
    Interface --> FileOperations["Save/Load Operations"]
    
    Canvas --> VoxelGrid["Voxel-based Grid System"]
    
    Palette --> MatVoxelSoft["Soft Robot Voxels"]
    Palette --> MatVoxelRigid["Rigid Voxels"]
    Palette --> MatVoxelFixed["Fixed/Terrain Voxels"]
    
    Tools --> DrawTool["Draw Tool"]
    Tools --> SelectTool["Selection Tool"]
    Tools --> ConfigureTool["Configure Properties Tool"]
    
    FileOperations --> SaveJSON["Save to JSON"]
    FileOperations --> LoadJSON["Load from JSON"]
```

Sources: [README.md:141-142]()

## Design Workflow

The typical workflow for creating environments and robots with the Design Tool involves:

1. Creating the terrain and environment elements using different voxel materials
2. Designing robot bodies by placing appropriate voxels in the grid
3. Configuring properties of environmental and robot elements
4. Saving the design as a JSON file to be used with Evolution Gym

```mermaid
sequenceDiagram
    participant User
    participant DesignTool as "Design Tool"
    participant EvoGym as "Evolution Gym"
    
    User->>DesignTool: Launch Design Tool
    User->>DesignTool: Create environment layout
    User->>DesignTool: Add robot body structure
    User->>DesignTool: Configure material properties
    DesignTool->>User: Preview design
    User->>DesignTool: Save as JSON file
    User->>EvoGym: Load JSON into EvoWorld
    EvoGym->>User: Run simulation with design
```

Sources: [README.md:136-142]()

## Material Types

The Design Tool allows placing different types of materials in the grid, each corresponding to different physical properties in the Evolution Gym simulation:

| Material Type | Description | Physical Properties |
|---------------|-------------|---------------------|
| Soft Robot Voxels | Voxels that make up deformable robot bodies | Can change shape, actuate |
| Rigid Voxels | Non-deformable robot or object components | Maintain shape under forces |
| Fixed Voxels | Immovable environment elements like terrain | Fixed position, used for obstacles and terrain |
| Empty Space | Areas with no material | Allow movement through the space |

Sources: [README.md:141-142]()

## Using Design Tool Output in Evolution Gym

The Design Tool generates JSON files that can be used directly with Evolution Gym. Here's how to use these files in your Evolution Gym experiments:

### Loading a Custom Environment

To load an environment created with the Design Tool:

```python
import os
from evogym import EvoWorld, EvoSim, EvoViewer

# Load environment from JSON file created with Design Tool
world = EvoWorld.from_json(os.path.join('path_to_file', 'your_environment.json'))

# Create simulation and viewer
sim = EvoSim(world)
viewer = EvoViewer(sim)

# Now you can step the simulation, etc.
```

### Using a Custom Robot

To use a robot created with the Design Tool in a standard environment:

```python
import gymnasium as gym
import evogym.envs
import os
import json

# Load custom robot body from JSON file created with Design Tool
with open(os.path.join('path_to_file', 'your_robot.json'), 'r') as f:
    robot_data = json.load(f)
    
body = robot_data['body']  # Extract the body definition

# Use custom robot in a gym environment
env = gym.make('Walker-v0', body=body, render_mode='human')
```

Sources: [README.md:136-142]()

## Integration with Other Evolution Gym Components

The Design Tool is part of the larger Evolution Gym ecosystem, serving as the entry point for creating custom environments and robots:

```mermaid
graph LR
    subgraph "Design Phase"
        DesignTool["Design Tool"]
        JSONFiles["JSON Definitions"]
    end
    
    subgraph "Core Components"
        EvoWorld["EvoWorld"]
        EvoSim["EvoSim"]
        EvoViewer["EvoViewer"]
    end
    
    subgraph "Optimization"
        PPO["PPO Controller"]
        GA["Genetic Algorithm"]
        CPPN["CPPN-NEAT"]
        BO["Bayesian Optimization"]
    end
    
    DesignTool --> JSONFiles
    JSONFiles --> EvoWorld
    EvoWorld --> EvoSim
    EvoWorld --> EvoViewer
    EvoSim --> Optimization
    Optimization --> PPO
    Optimization --> GA
    Optimization --> CPPN
    Optimization --> BO
```

The environments and robots created with the Design Tool form the basis for experiments with the various optimization algorithms provided by Evolution Gym.

Sources: [README.md:136-142]()

## Example Use Cases

The Design Tool is particularly useful for:

1. Creating custom terrain and obstacle courses for locomotion tasks
2. Designing unique robot morphologies to test in various environments
3. Setting up manipulation tasks with specific object arrangements
4. Prototyping new benchmark environments
5. Creating demonstration environments for educational purposes

By providing a visual interface for environment creation, the Design Tool makes Evolution Gym more accessible to researchers without extensive programming experience, while still allowing for complex environment and robot designs.

Sources: [README.md:136-142]()

---

# Page: Advanced Examples

# Advanced Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/run_bo.py](examples/run_bo.py)
- [examples/run_cppn_neat.py](examples/run_cppn_neat.py)
- [examples/run_group_ppo.py](examples/run_group_ppo.py)

</details>



## Purpose and Scope

This document provides in-depth walkthroughs of advanced usage examples in Evolution Gym, focusing on co-optimization experiments, multi-robot training, and visualization tools. These examples expand beyond the basic functionality covered in [Basic API Usage](#5.1) and demonstrate how to conduct complex experiments that simultaneously optimize robot design and control policies. We'll explore the co-design algorithms, Group PPO training, and visualization techniques available in the framework.

Sources: [examples/README.md:1-7]()

## Co-Design Experiments Overview

Co-design experiments in Evolution Gym involve simultaneously optimizing both the robot's morphology (design) and its control policy. The framework provides three main co-design algorithms, each with its own strengths:

1. **Genetic Algorithm (GA)** - Evolutionary approach that uses selection, crossover, and mutation
2. **Bayesian Optimization (BO)** - Sample-efficient optimization using surrogate models
3. **CPPN-NEAT** - Neuroevolution algorithm that can produce complex, regular patterns for robot designs

All three algorithms share common parameters that can be customized for specific experimental needs:

| Parameter | Description |
|-----------|-------------|
| `exp-name` | Experiment name (saved to `saved_data/exp_name`) |
| `env-name` | Environment for co-design (e.g., `Walker-v0`) |
| `pop-size` | Population size for the evolutionary process |
| `structure-shape` | Robot representation as (m,n) matrix of voxels |
| `max-evaluations` | Maximum number of unique robots to evaluate |
| `num-cores` | Number of robots to train in parallel |

Sources: [examples/README.md:18-27](), [examples/run_bo.py:12-21](), [examples/run_cppn_neat.py:12-21]()

### Co-Design Algorithm Integration

```mermaid
graph TD
    subgraph "Co-Design System Structure"
        MainScript["Main Script (run_ga.py/run_bo.py/run_cppn_neat.py)"]
        ArgParser["ArgumentParser"]
        AddArgs["add_ppo_args(parser)"]
        RunFunction["run_ga(args)/run_bo(args)/run_cppn_neat(args)"]
        Results["best_robot, best_fitness"]
        
        MainScript --> ArgParser
        ArgParser --> AddArgs
        AddArgs --> RunFunction
        RunFunction --> Results
    end
```

The co-design algorithms follow a consistent pattern of execution, making them interchangeable for experimentation. Each algorithm script:

1. Parses command-line arguments for algorithm-specific and PPO parameters
2. Calls the respective algorithm function (e.g., `run_cppn_neat`, `run_bo`)
3. Obtains and displays the best robot design and fitness score

Sources: [examples/run_cppn_neat.py:1-27](), [examples/run_bo.py:1-27]()

### Running Co-Design Experiments

To run a co-design experiment with default parameters (suitable for testing):

```bash
python run_ga.py --eval-interval 10000 --total-timesteps 100000
python run_bo.py --eval-interval 10000 --total-timesteps 100000
python run_cppn_neat.py --eval-interval 10000 --total-timesteps 100000
```

For more comprehensive experiments with larger populations and more training steps:

```bash
python run_cppn_neat.py --exp-name cppn_experiment --env-name Walker-v0 --pop-size 10 \
  --structure-shape "(10,10)" --max-evaluations 100 --num-cores 8 \
  --eval-interval 50000 --total-timesteps 1000000
```

Note: The default parameters are intentionally low for testing purposes. For actual research, you should increase these values based on your available compute resources.

Sources: [examples/README.md:34-42]()

## Group PPO Training

Group PPO allows training multiple robots across different environments simultaneously, which is particularly useful for comparative studies or training a diverse set of robots.

```mermaid
graph LR
    subgraph "Group PPO Architecture"
        RunGroupPPO["run_group_ppo()"]
        SimJob1["SimJob(name='big', ...)"]
        SimJob2["SimJob(name='small', ...)"]
        Robots1["robots=['speed_bot', 'carry_bot']"]
        Envs1["envs=['Walker-v0', 'Carrier-v0']"]
        Robots2["robots=['speed_bot']"]
        Envs2["envs=['Walker-v0']"]
        
        RunGroupPPO --> SimJob1
        RunGroupPPO --> SimJob2
        SimJob1 --> Robots1
        SimJob1 --> Envs1
        SimJob2 --> Robots2
        SimJob2 --> Envs2
    end
```

The example script in `run_group_ppo.py` demonstrates how to set up Group PPO training with multiple simulation jobs. Each simulation job (`SimJob`) specifies:

- A name for the job
- A list of robots to be trained
- Environments in which to train them

This allows for complex experimental designs like training the same robot in multiple environments or comparing different robots on the same task.

Sources: [examples/run_group_ppo.py:1-19]()

## Visualization and Analysis

Evolution Gym provides tools for visualizing and analyzing the results of co-design experiments.

### Interactive Visualization

```mermaid
graph TD
    subgraph "Visualization Flow"
        VisScript["visualize.py"]
        EnvArg["--env-name argument"]
        LoadExp["Load experiment data"]
        RobotRender["Render robot behavior"]
        Metrics["Display performance metrics"]
        
        VisScript --> EnvArg
        EnvArg --> LoadExp
        LoadExp --> RobotRender
        RobotRender --> Metrics
    end
```

To visualize the results of any co-design experiment:

```bash
python visualize.py --env-name "Walker-v0"
```

This command launches an interactive visualization tool that allows you to:
- Select from available experiments for the specified environment
- View the evolved robot designs
- Watch their behavior in simulation
- Analyze performance metrics

Sources: [examples/README.md:44-52]()

### Creating Animated GIFs

```mermaid
graph TD
    subgraph "GIF Generation System"
        GifJob["Job class in make_gifs.py"]
        ExpNames["experiment_names"]
        EnvNames["env_names"]
        RankFilter["ranks (robot performance ranking)"]
        GenFilter["generations (specific generations)"]
        Organization["organize_by_experiment, organize_by_generation"]
        GifOutput["GIFs saved to saved_data/all_media/name/"]
        
        GifJob --> ExpNames
        GifJob --> EnvNames
        GifJob --> RankFilter
        GifJob --> GenFilter
        GifJob --> Organization
        GifJob --> GifOutput
    end
```

The `make_gifs.py` script generates GIFs from co-design experiments for documentation or sharing. Key configuration parameters include:

- `GIF_RESOLUTION`: Resolution of produced GIFs
- `name`: Output directory name (`saved_data/all_media/name`)
- `experiment_names`, `env_names`: Experiments and environments to process
- `generations`: Which generations to include (default: all)
- `ranks`: Which robots to include, ranked by performance (default: all)
- `organize_by_experiment`, `organize_by_generation`: Directory organization options

Example Job configuration:

```python
my_job = Job(
    name = 'ga_walking_experiment_gifs',
    experiment_names= ['ga_walking_experiment'],
    env_names = ['Walker-v0'],
    load_dir = exp_root,
    ranks = [i for i in range(5)],
    organize_by_generation=True,
)
```

This configuration creates GIFs for the top 5 robots from each generation in the `ga_walking_experiment`, organizing them into generation-specific folders.

Sources: [examples/README.md:54-82]()

## Best Practices for Advanced Experiments

When conducting advanced experiments with Evolution Gym, consider these best practices:

1. **Start with small-scale tests**: Verify your experimental setup with small populations and short training runs before scaling up.

2. **Resource planning**: Co-design experiments are computationally intensive. For serious experiments:
   - Increase `pop-size` to 10-50
   - Set `max-evaluations` to 100-1000
   - Use `total-timesteps` of 1M or more for PPO training
   - Leverage `num-cores` and `n-envs` for parallelization

3. **Hyperparameter tuning**: The performance of co-design algorithms depends on their hyperparameters. Consider tuning them for your specific task.

4. **Result analysis**: Use the visualization tools regularly to monitor progress and identify successful designs or patterns.

5. **Reference the paper**: For parameter settings used in the original research, refer to Appendix D of the Evolution Gym paper.

Sources: [examples/README.md:40-42]()

## Example Experiment Workflow

```mermaid
graph TD
    subgraph "Complete Co-Design Experiment Workflow"
        Config["1. Configure experiment parameters"]
        Run["2. Run co-design algorithm (GA/BO/CPPN-NEAT)"]
        Monitor["3. Monitor progress"]
        Visualize["4. Visualize results"]
        GIFs["5. Generate GIFs of best designs"]
        Analysis["6. Analyze performance"]
        
        Config --> Run
        Run --> Monitor
        Monitor --> Visualize
        Visualize --> GIFs
        GIFs --> Analysis
    end
```

A typical advanced experiment workflow in Evolution Gym involves:

1. Configuring experiment parameters based on research goals
2. Running the selected co-design algorithm
3. Monitoring the experiment progress
4. Visualizing interim and final results
5. Generating GIFs for documentation or presentation
6. Analyzing performance across designs and environments

This iterative process allows researchers to efficiently explore the co-design space of soft robots, testing hypotheses about morphology and control relationships.

Sources: [examples/README.md:1-82]()

## Conclusion

The advanced examples in Evolution Gym demonstrate the framework's capabilities for co-optimization research. By leveraging these examples and customizing them to your specific needs, you can explore the relationship between robot design and control in complex environments. The modular architecture allows for extending the provided algorithms or implementing new approaches within the same experimental framework.

For further details on specific optimization algorithms, refer to:
- [PPO for Controller Optimization](#4.1)
- [Genetic Algorithms for Co-Design](#4.2)
- [Bayesian Optimization for Co-Design](#4.3)
- [CPPN-NEAT for Co-Design](#4.4)

Sources: [examples/README.md:1-82]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [images/teaser-low-res.gif](images/teaser-low-res.gif)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This guide provides information for developers who want to contribute to, extend, or modify Evolution Gym. It covers development environment setup, building from source, testing frameworks, and ways to extend the system's functionality. For information about using Evolution Gym as an end-user, refer to [Quick Start](#1.2) and [Tutorials and Examples](#5).

## Development Environment Setup

### Requirements

Before developing for Evolution Gym, you need the following installed:

- Python 3.7 to 3.10
- CMake (for building C++ extensions)
- C++ compiler:
  - Linux/macOS: GCC or Clang
  - Windows: Visual Studio 2017 build tools

Platform-specific dependencies:
- Linux: `xorg-dev libglu1-mesa-dev`
- macOS: No additional requirements
- Windows: Visual Studio 2017

Sources: [pyproject.toml:40-43](), [README.md:39-44]()

### Getting the Source Code

Clone the repository with submodules (important because the simulator uses external libraries):

```bash
git clone --recurse-submodules https://github.com/EvolutionGym/evogym.git
```

### Installing Dependencies

Install the required Python packages:

```bash
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

### Installing in Development Mode

Install Evolution Gym in development mode:

```bash
pip install -e .
```

This command builds the C++ simulator and installs the package in development mode.

Sources: [README.md:45-61](), [README.md:169-173]()

## Build System Architecture

### Overview

Evolution Gym integrates C++ and Python code using CMake and pybind11. The system compiles the C++ simulator code into a Python extension named `evogym.simulator_cpp`.

#### Build System Flow

```mermaid
graph TD
    subgraph "Python Package"
        PythonCode["Python Code"]
        Init["__init__.py"]
        Envs["envs/"]
    end
    
    subgraph "C++ Source"
        CPP["C++ Source Files"]
        CMakeLists["CMakeLists.txt"]
        Pybind["pybind11 Bindings"]
    end
    
    subgraph "Build Process"
        Setup["setup.py"]
        CMakeExt["CMakeExtension Class"]
        CMakeBuild["CMakeBuild Class"]
        Compile["Compilation"]
    end
    
    subgraph "Result"
        Extension["simulator_cpp Extension"]
        PyAPI["Python API Classes"]
        EvoWorld["EvoWorld"]
        EvoSim["EvoSim"]
        EvoViewer["EvoViewer"]
    end
    
    PythonCode --> Init
    Init --> Envs
    CPP --> Pybind
    Pybind --> CMakeLists
    Setup --> CMakeExt
    CMakeExt --> CMakeBuild
    CMakeBuild --> Compile
    Compile --> Extension
    Extension --> PyAPI
    PyAPI --> EvoWorld
    PyAPI --> EvoSim
    PyAPI --> EvoViewer
    EvoWorld --> Envs
    EvoSim --> Envs
    EvoViewer --> Envs
```

Sources: [setup.py:12-65](), [pyproject.toml:1-15](), [MANIFEST.in:1-2]()

### Project Structure

Evolution Gym maintains a clear separation between Python and C++ code:

```
evogym/
├── evogym/              # Main package
│   ├── __init__.py      # Package initialization
│   ├── envs/            # Environment implementations
│   │   ├── __init__.py  # Environment registration
│   │   ├── sim_files/   # JSON files for environments
│   ├── simulator/       # C++ simulator code
│   │   ├── CMakeLists.txt  # CMake build configuration
├── examples/            # Example scripts
├── tutorials/           # Tutorial scripts
├── tests/               # Test files
├── setup.py             # Build script
├── pyproject.toml       # Project metadata
└── requirements.txt     # Package dependencies
```

Sources: [pyproject.toml:6-13]()

### CMake Build Process

The C++ simulator is built using a custom CMake process defined in `setup.py`:

1. The `CMakeExtension` class represents the C++ extension to be built
2. The `CMakeBuild` class handles the build process:
   - Checks for CMake installation
   - Configures CMake with appropriate arguments
   - Builds the extension and places it in the correct location

Sources: [setup.py:12-59]()

### Python-C++ Interface

#### Component Interaction

```mermaid
graph TD
    subgraph "C++ Simulator Backend"
        SimCore["Simulator Core"]
        PhysicsEngine["Physics Engine"]
        RenderingEngine["Rendering Engine"]
    end
    
    subgraph "Python Bindings"
        CPPModule["simulator_cpp Module"]
    end
    
    subgraph "Python API"
        EvoWorld["EvoWorld"]
        EvoSim["EvoSim"]
        EvoViewer["EvoViewer"]
        Environments["Gym Environments"]
    end
    
    SimCore --> CPPModule
    PhysicsEngine --> CPPModule
    RenderingEngine --> CPPModule
    
    CPPModule --> EvoWorld
    CPPModule --> EvoSim
    CPPModule --> EvoViewer
    
    EvoWorld --> Environments
    EvoSim --> Environments
    EvoViewer --> Environments
```

The interface between Python and C++ is implemented using three main classes:
- `EvoWorld`: Creates and manages the simulation world
- `EvoSim`: Handles physics simulation steps
- `EvoViewer`: Provides rendering capabilities

Sources: [README.md:138-159]()

## Testing Framework

### Test Organization

Evolution Gym uses pytest for testing. The test suite verifies both Python code and C++ simulator functionality.

#### Testing Architecture

```mermaid
graph TD
    subgraph "Test Suite"
        PyTest["pytest"]
        UnitTests["Unit Tests"]
        IntegrationTests["Integration Tests"]
        EnvTests["Environment Tests"]
    end
    
    subgraph "Test Execution"
        TestRunner["Test Runner"]
        ParallelExec["Parallel Execution (-n)"]
        Markers["Test Markers (lite)"]
    end
    
    subgraph "CI/CD Integration"
        GitHub["GitHub Actions"]
        Workflow["Workflow YAML"]
        BuildTests["Build Tests"]
        RunTests["Run Tests"]
    end
    
    PyTest --> UnitTests
    PyTest --> IntegrationTests
    PyTest --> EnvTests
    
    UnitTests --> TestRunner
    IntegrationTests --> TestRunner
    EnvTests --> TestRunner
    
    TestRunner --> ParallelExec
    TestRunner --> Markers
    
    GitHub --> Workflow
    Workflow --> BuildTests
    Workflow --> RunTests
    RunTests --> PyTest
```

Sources: [README.md:175-189](), [README.md:2-4]()

### Running Tests

To run the full test suite:

```bash
cd tests
pytest -s -v -n auto
```

For a faster test run with a subset of tests:

```bash
cd tests
pytest -s -v -n auto -m lite
```

Sources: [README.md:175-189]()

### Headless Testing

For testing in environments without display capabilities (like CI pipelines):

1. Create environments with `render_mode=None`:
   ```python
   env = gym.make('Walker-v0', body=body, render_mode=None)
   ```

2. When using the low-level API, avoid calling the render method:
   ```python
   world = EvoWorld.from_json(os.path.join('world_data', 'simple_environment.json'))
   sim = EvoSim(world)
   viewer = EvoViewer(sim)
   # Don't call viewer.render() in headless environments
   ```

Sources: [README.md:146-159]()

## Extending Evolution Gym

### Adding New Environments

#### Environment Extension System

```mermaid
graph TD
    subgraph "Base Classes"
        GymEnv["gym.Env"]
        EvoGymBase["EvoGymBase"]
        BenchmarkBase["BenchmarkBase"]
    end
    
    subgraph "Custom Environment"
        CustomEnv["CustomEnvironment"]
        Init["__init__()"]
        Reset["reset()"]
        Step["step()"]
        Reward["calculate_reward()"]
    end
    
    subgraph "Registration"
        Register["register()"]
        EntryPoint["entry_point"]
        EnvID["environment_id"]
    end
    
    GymEnv --> EvoGymBase
    EvoGymBase --> BenchmarkBase
    EvoGymBase --> CustomEnv
    BenchmarkBase --> CustomEnv
    
    CustomEnv --> Init
    CustomEnv --> Reset
    CustomEnv --> Step
    CustomEnv --> Reward
    
    CustomEnv --> Register
    Register --> EntryPoint
    Register --> EnvID
```

To create a new environment:

1. Subclass `EvoGymBase` or `BenchmarkBase`:
   ```python
   from evogym.envs import EvoGymBase
   
   class MyNewEnvironment(EvoGymBase):
       def __init__(self, body, **kwargs):
           super().__init__(body=body, **kwargs)
           # Initialize environment-specific attributes
   
       def reset(self, **kwargs):
           # Reset environment state
           return observation, info
   
       def step(self, action):
           # Implement environment dynamics
           return observation, reward, terminated, truncated, info
   ```

2. Register your environment:
   ```python
   register(
       id='MyEnv-v0',
       entry_point='evogym.envs.my_module:MyNewEnvironment',
   )
   ```

For more details on creating custom environments, see [Creating Custom Environments](#3.3).

Sources: [README.md:93-95]()

### Creating Custom Robot Utilities

You can create utilities for generating robot designs:

1. Use the existing robot creation functions as examples (like `sample_robot` in `README.md`)
2. Create functions that return valid body and connection arrays:
   ```python
   def create_custom_robot(width, height):
       # Create body and connections arrays
       body = np.zeros((height, width), dtype=np.int)
       connections = []
       
       # Fill in the robot design
       # ...
       
       return body, connections
   ```

3. Test your designs in simple environments

For more details on robot utilities, see [Creating Robot Utilities](#6.3).

Sources: [README.md:74-95]()

### Modifying the Simulator

To modify the C++ simulator:

1. Make changes to files in the `evogym/simulator/` directory
2. Rebuild the extension with `pip install -e .`
3. Ensure comprehensive testing of your changes

## Contributing Guidelines

### Code Style

Follow these guidelines for code style:

- Python code should follow PEP 8
- C++ code should follow the existing style in the codebase
- Use meaningful variable and function names
- Include docstrings for public functions and classes

### Documentation

Update documentation when making changes:

- Update docstrings for modified functions
- Add examples for new features
- Update README.md or website documentation if necessary

### Pull Request Process

1. Fork the repository and create a feature branch
2. Make your changes and ensure tests pass
3. Submit a pull request with a clear description of the changes
4. Address review feedback and ensure CI tests pass

Sources: [README.md:161-173]()

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [evogym/simulator/CMakeLists.txt](evogym/simulator/CMakeLists.txt)
- [evogym/simulator/FindGLEW.cmake](evogym/simulator/FindGLEW.cmake)
- [images/teaser-low-res.gif](images/teaser-low-res.gif)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This document provides comprehensive instructions for building Evolution Gym from source code. This is useful when you need to customize the codebase, if pre-built packages aren't available for your platform, or if you're contributing to Evolution Gym development.

For standard installation instructions using pre-built packages, see [Installation](#1.1).

## Prerequisites

Before building Evolution Gym from source, ensure you have the following installed:

### Software Requirements

- **Python**: Version 3.7 to 3.10
- **Git**: For cloning the repository
- **CMake**: Version 3.1.0 or higher for building the C++ code
- **C++ Compiler**:
  - Linux: GCC or Clang
  - macOS: Clang (via Xcode Command Line Tools)
  - Windows: Visual Studio 2017 build tools

### Platform-Specific Dependencies

**Linux**:
```bash
sudo apt-get install xorg-dev libglu1-mesa-dev
```

**macOS**:
No additional dependencies required.

**Windows**:
Ensure you have Visual Studio 2017 build tools installed.

Sources: [README.md:35-42]()

## Getting the Source Code

Clone the repository with submodules:

```bash
git clone --recurse-submodules https://github.com/EvolutionGym/evogym.git
cd evogym
```

If you already cloned the repository without submodules, initialize them with:

```bash
git submodule update --init --recursive
```

Sources: [README.md:45-49]()

## Build Process

### Build Steps

1. Clone the repository with submodules (as described above)
2. Install platform-specific dependencies (if needed)
3. Install the package:

```bash
pip install -e .
```

This command:
- Runs `setup.py` which configures the build
- Invokes CMake to build the C++ simulator
- Links the C++ library as a Python extension
- Installs the Python package in development mode

### Build Process Diagram

```mermaid
graph TD
    subgraph "Prerequisites"
        PyReq["Python 3.7-3.10"] --> START
        CMakeReq["CMake"] --> START
        CompilerReq["C++ Compiler"] --> START
        PlatformReq["Platform Dependencies"] --> START
    end
    
    START["Start Build Process"] --> CloneRepo["Clone Repository with Submodules"]
    CloneRepo --> InstallDeps["Install Platform-Specific Dependencies"]
    InstallDeps --> PipInstall["Run pip install -e ."]
    
    PipInstall --> SetupPy["setuptools runs setup.py"]
    SetupPy --> CMakeBuild["CMakeBuild class processes C++ extension"]
    CMakeBuild --> CMakeConfig["CMake configures build"]
    CMakeConfig --> CMakeBuild2["CMake builds simulator_cpp"]
    CMakeBuild2 --> LinkLib["C++ library linked to Python module"]
    LinkLib --> InstallPkg["Python package installed"]
    
    InstallPkg --> END["Build Complete"]
```

Sources: [README.md:57-61](), [setup.py:18-58]()

### Platform-Specific Build Instructions

#### Linux

```bash
sudo apt-get install xorg-dev libglu1-mesa-dev
pip install -e .
```

#### macOS

```bash
pip install -e .
```

#### Windows

Ensure you have Visual Studio 2017 build tools installed, then:

```bash
pip install -e .
```

Sources: [README.md:51-55]()

## Understanding the Build System

### System Architecture

The following diagram shows how the built components fit into the Evolution Gym architecture:

```mermaid
graph TB
    subgraph "Python API Layer"
        PyAPI["evogym Package"]
        EvoWorld["EvoWorld Class"]
        EvoSim["EvoSim Class"]
        EvoViewer["EvoViewer Class"]
        Environments["Environment Classes"]
    end
    
    subgraph "C++ Simulator Layer"
        SimCPP["simulator_cpp Python Module"]
        SimClass["Sim C++ Class"]
        EnvClass["Environment C++ Class"]
        Physics["Physics Engine"]
        Rendering["Rendering Engine"]
    end
    
    PyAPI --> EvoWorld
    PyAPI --> EvoSim
    PyAPI --> EvoViewer
    PyAPI --> Environments
    
    EvoWorld --> SimCPP
    EvoSim --> SimCPP
    EvoViewer --> SimCPP
    
    SimCPP --> SimClass
    SimCPP --> EnvClass
    SimClass --> Physics
    SimClass --> Rendering
    EnvClass --> Physics
```

Sources: [pyproject.toml:6-9](), [setup.py:62]()

### Key Components

1. **Python API Layer**: The front-end interface that users interact with
   - The main `evogym` package provides the Python API
   - Classes like `EvoWorld`, `EvoSim`, and `EvoViewer` offer high-level functionality

2. **C++ Simulator Layer**: The high-performance back-end
   - `simulator_cpp` is the Python extension module built from C++ code
   - C++ classes handle physics simulation and rendering for performance

### Build Dependencies

This diagram illustrates the key dependencies required for building:

```mermaid
graph LR
    PyPkg["evogym (Python Package)"] --> CppExt["simulator_cpp (C++ Extension)"]
    CppExt --> ExtLibs["External Libraries"]
    
    ExtLibs --> OpenGL["OpenGL"]
    ExtLibs --> GLEW["GLEW"]
    ExtLibs --> Pybind["pybind11"]
    
    subgraph "Platform Dependencies"
        LinuxDeps["Linux: xorg-dev, libglu1-mesa-dev"]
        MacOSDeps["macOS: None (built-in)"]
        WinDeps["Windows: Visual Studio 2017"]
    end
    
    OpenGL --> LinuxDeps
    OpenGL --> MacOSDeps
    OpenGL --> WinDeps
    
    GLEW --> LinuxDeps
    GLEW --> MacOSDeps
    GLEW --> WinDeps
```

Sources: [evogym/simulator/CMakeLists.txt:20-26](), [README.md:29-32]()

## CMake Build Details

Evolution Gym uses a custom build process managed by CMake. The main flow is:

```mermaid
graph TD
    SetupPy["setup.py runs CMakeBuild"] --> CheckCMake["CMakeBuild checks for CMake"]
    CheckCMake --> ConfigCMake["CMakeBuild configures CMake"]
    ConfigCMake --> GenFiles["CMake generates build files"]
    GenFiles --> BuildSim["CMake builds simulator_cpp"]
    BuildSim --> InstallLib["CMake installs library"]
    InstallLib --> CreateModule["Python extension module created"]
    
    subgraph "CMake Configuration"
        SetCpp11["Set C++11 standard"]
        FindOpenGL["Find OpenGL"]
        FindGLEW["Find GLEW"]
        ConfigExt["Configure external libraries"]
        SetOptions["Set build options"]
    end
    
    ConfigCMake --> SetCpp11
    ConfigCMake --> FindOpenGL
    ConfigCMake --> FindGLEW
    ConfigCMake --> ConfigExt
    ConfigCMake --> SetOptions
```

Sources: [setup.py:18-58](), [evogym/simulator/CMakeLists.txt:1-52]()

### CMake Extension Setup

The `setup.py` file defines two key classes for handling the C++ extension:

1. `CMakeExtension` class [setup.py:12-15]() - Extends `Extension` to support CMake builds
2. `CMakeBuild` class [setup.py:18-58]() - Extends `build_ext` to run CMake during the build process

The actual extension registration happens at [setup.py:62]() with:
```python
ext_modules=[CMakeExtension('evogym.simulator_cpp', 'evogym/simulator')]
```

### CMake Configuration

The main CMake configuration in `evogym/simulator/CMakeLists.txt` does the following:

- Sets C++11 as the standard [evogym/simulator/CMakeLists.txt:8-9]()
- Finds required libraries (OpenGL, GLEW) [evogym/simulator/CMakeLists.txt:20-26]()
- Configures external libraries [evogym/simulator/CMakeLists.txt:28-32]()
- Sets build definitions [evogym/simulator/CMakeLists.txt:40-46]()
- Adds the main simulator C++ code [evogym/simulator/CMakeLists.txt:48]()

A custom `FindGLEW.cmake` module [evogym/simulator/FindGLEW.cmake:1-24]() is used to locate the GLEW library.

## Testing Your Build

After building, verify your installation by running:

```bash
python examples/gym_test.py
```

This creates a random robot in the `Walker-v0` environment and should open a visualization window.

Alternatively, you can run this simple test:

```python
import gymnasium as gym
import evogym.envs
from evogym import sample_robot

body, connections = sample_robot((5,5))
env = gym.make('Walker-v0', body=body, render_mode='human')
env.reset()

while True:
    action = env.action_space.sample()
    ob, reward, terminated, truncated, info = env.step(action)
    
    if terminated or truncated:
        env.reset()
```

Sources: [README.md:63-93]()

## Troubleshooting

### Common Issues

#### CMake Not Found

Error: `RuntimeError: CMake must be installed to build the following extensions`

Solution: Install CMake from [cmake.org](https://cmake.org/download/) or using your package manager.

#### Missing Dependencies on Linux

Error: `error while loading shared libraries`

Solution: Install the required dependencies:

```bash
sudo apt-get install xorg-dev libglu1-mesa-dev
```

#### Conda Environment Issues on Linux

Error: `libGL error: MESA-LOADER: failed to open iris: /usr/lib/dri/iris_dri.so`

Solution:

```bash
conda install -c conda-forge libstdcxx-ng
```

Sources: [README.md:98-104]()

## Advanced Build Options

### Custom Build Configurations

To build with different configurations, you can modify the `setup.py` file:

- For debug mode, change `cfg = 'Release'` to `cfg = 'Debug'` at [setup.py:39-41]()
- To use different compiler flags, modify the `CXXFLAGS` environment variable at [setup.py:52-54]()

### Building for Development

When developing Evolution Gym, the `-e` flag with pip installs in development mode:

```bash
pip install -e .
```

This allows changes to the Python code to take effect without reinstalling.

## Source Code Structure

The main files involved in the build process:

| File | Purpose |
|------|---------|
| `setup.py` | Configures the build process and defines CMake integration |
| `pyproject.toml` | Defines project metadata and build requirements |
| `evogym/simulator/CMakeLists.txt` | CMake configuration for the C++ simulator |
| `evogym/simulator/FindGLEW.cmake` | Custom module for finding GLEW library |
| `MANIFEST.in` | Ensures simulator files are included in the package |

Sources: [setup.py](), [pyproject.toml:1-54](), [evogym/simulator/CMakeLists.txt](), [evogym/simulator/FindGLEW.cmake](), [MANIFEST.in:1]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/wheels.yml](.github/workflows/wheels.yml)
- [tests/pytest.ini](tests/pytest.ini)
- [tests/requires_screen/test_screen_render_modes.py](tests/requires_screen/test_screen_render_modes.py)
- [tests/screen_free/test_baseline_envs.py](tests/screen_free/test_baseline_envs.py)

</details>



This page documents the testing framework used in Evolution Gym, including how tests are organized, how to run them, and how to contribute new tests. The testing framework ensures the reliability and correctness of Evolution Gym's core functionality, environments, and rendering capabilities.

For information about building Evolution Gym from source, see [Building from Source](#6.1).

## Overview

Evolution Gym uses pytest as its testing framework. Tests are organized into categories based on their requirements (e.g., whether they need a display) and importance (with a "lite" test suite for quicker testing). The testing framework is integrated with GitHub Actions for continuous integration.

```mermaid
graph TD
    subgraph "Testing Framework"
        Pytest["Pytest Framework"]
        TestSuites["Test Suites"]
        TestCategories["Test Categories"]
        CIIntegration["CI Integration"]
        
        Pytest --> TestSuites
        Pytest --> TestCategories
        TestSuites --> LiteSuite["Lite Test Suite"]
        TestSuites --> FullSuite["Full Test Suite"]
        TestCategories --> ScreenFree["Screen-Free Tests"]
        TestCategories --> RequiresScreen["Screen-Required Tests"]
        Pytest --> CIIntegration
        CIIntegration --> GithubActions["GitHub Actions"]
    end
```

Sources: [tests/pytest.ini](), [tests/requires_screen/test_screen_render_modes.py](), [tests/screen_free/test_baseline_envs.py](), [.github/workflows/wheels.yml]()

## Test Organization

Tests in Evolution Gym are organized into directories based on their requirements and focus areas:

```mermaid
graph TD
    subgraph "Test Organization"
        TestsRoot["tests/"]
        PytestIni["pytest.ini"]
        ScreenFree["screen_free/"]
        RequiresScreen["requires_screen/"]
        
        TestsRoot --> PytestIni
        TestsRoot --> ScreenFree
        TestsRoot --> RequiresScreen
        
        ScreenFree --> BaselineEnvs["test_baseline_envs.py"]
        RequiresScreen --> RenderModes["test_screen_render_modes.py"]
    end
```

### Screen-Free Tests

The `screen_free` directory contains tests that don't require a display. These tests focus on validating the core functionality of Evolution Gym, such as environment creation, action execution, and API conformance.

#### Baseline Environment Tests

The baseline environment tests ensure that all environments included in Evolution Gym can be created, follow the correct Gymnasium API, and can be stepped through for the expected number of steps. These tests validate:

- Environment creation with a sample robot
- Proper API implementation (reset, step, action_space, observation_space)
- Correct episode termination after the specified number of steps
- Proper behavior after reset

Sources: [tests/screen_free/test_baseline_envs.py]()

### Screen-Required Tests

The `requires_screen` directory contains tests that require a display for validation. These tests focus on the rendering capabilities of Evolution Gym.

#### Render Mode Tests

These tests validate that environments can render to the screen using different render modes ("human" and "screen") and with various rendering options. They ensure that:

- Environments can render using specified render modes
- Rendering options (like hiding grid, background, etc.) work correctly
- All baseline environments can render properly

Sources: [tests/requires_screen/test_screen_render_modes.py]()

## Test Suites

Evolution Gym defines different test suites to allow for varying levels of test coverage:

### Lite Test Suite

The "lite" test suite consists of a subset of tests marked with the `@pytest.mark.lite` decorator. This suite includes tests for a small selection of representative environments, allowing for quicker testing during development.

The lite test suite includes tests for the following environments:
- Pusher-v0
- Walker-v0
- Traverser-v0

```python
# Example of lite test marking
@pytest.mark.lite
@pytest.mark.parametrize("env_name", get_params())
def test_env_creatable_and_has_correct_api(env_name):
    # Test implementation
```

### Full Test Suite

The full test suite includes all tests and validates all environments in Evolution Gym. This comprehensive suite is used for ensuring complete functionality before releases.

Sources: [tests/pytest.ini](), [tests/screen_free/test_baseline_envs.py:8-12](), [tests/requires_screen/test_screen_render_modes.py:10-14]()

## Running Tests

To run tests in Evolution Gym, you can use the standard pytest commands. Here are some common testing scenarios:

### Running All Tests

```bash
# From the project root directory
pytest
```

### Running the Lite Test Suite

```bash
# From the project root directory
pytest -m lite
```

### Running Screen-Free Tests Only

```bash
# From the project root directory
pytest tests/screen_free
```

### Running Screen-Required Tests Only

```bash
# From the project root directory
pytest tests/requires_screen
```

### Running Tests for a Specific Environment

```bash
# From the project root directory
pytest -k "Walker-v0"
```

Sources: [tests/pytest.ini]()

## Test Environment Setup

When running tests, Evolution Gym creates test environments with sample robots to validate functionality. The testing utilities include:

```mermaid
graph LR
    subgraph "Test Environment Setup"
        Test["Test Function"]
        SampleRobot["sample_robot()"]
        EnvCreation["gym.make()"]
        EnvInteraction["env.step()"]
        EnvReset["env.reset()"]
        
        Test --> SampleRobot
        SampleRobot --> EnvCreation
        EnvCreation --> EnvReset
        EnvReset --> EnvInteraction
    end
```

The typical flow for environment testing is:
1. Generate a sample robot using `sample_robot((5, 5))`
2. Create the environment with `gym.make(env_name, body=body)`
3. Reset the environment with `env.reset()`
4. Step through the environment with random actions
5. Validate environment behavior and API conformance
6. Close the environment with `env.close()`

Sources: [tests/screen_free/test_baseline_envs.py:21-61](), [tests/requires_screen/test_screen_render_modes.py:16-50]()

## Continuous Integration

Evolution Gym uses GitHub Actions for continuous integration. The CI pipeline builds wheels for different platforms (Windows, Linux, macOS on both x86_64 and arm64) and ensures that the package can be installed and used across various operating systems.

```mermaid
graph TD
    subgraph "Continuous Integration"
        Push["Push to Repository"]
        Workflow["GitHub Workflow"]
        BuildWheels["Build Wheels"]
        Platforms["Platforms"]
        
        Push --> Workflow
        Workflow --> BuildWheels
        BuildWheels --> Platforms
        
        Platforms --> Windows["Windows (win_amd64)"]
        Platforms --> Linux["Linux (manylinux_x86_64)"]
        Platforms --> MacOSIntel["macOS (x86_64)"]
        Platforms --> MacOSArm["macOS (arm64)"]
    end
```

The CI pipeline:
1. Is triggered on push events
2. Sets up the environment for building wheels
3. Uses `cibuildwheel` to build wheels for each platform
4. Uploads the built wheels as artifacts

Sources: [.github/workflows/wheels.yml]()

## Writing New Tests

When adding new features or environments to Evolution Gym, developers should add corresponding tests to ensure their functionality works correctly. New tests should follow these guidelines:

1. Place screen-free tests in `tests/screen_free/`
2. Place tests requiring screen rendering in `tests/requires_screen/`
3. Use pytest's parametrization for testing multiple environments or configurations
4. Consider adding a "lite" marker for core functionality tests
5. Validate both API conformance and functionality

Example of adding a new test:

```python
import gymnasium as gym
import pytest
import numpy as np

import evogym.envs
from evogym import sample_robot

@pytest.mark.lite  # Optional: add to lite test suite
def test_new_feature():
    # Test implementation
    body, _ = sample_robot((5, 5))
    env = gym.make("Walker-v0", body=body)
    
    # Test functionality
    
    env.close()
```

## Troubleshooting Tests

Common issues when running tests include:

1. Display issues for screen-required tests
   - Screen-required tests need a display to run properly
   - On headless servers, consider using a virtual framebuffer like Xvfb

2. Installation dependencies
   - Ensure all development dependencies are installed
   - Some tests may require additional packages not needed for normal use

3. Test timeouts
   - Some environments may take longer to test than others
   - Consider using pytest's timeout feature for problematic tests

---

# Page: Creating Robot Utilities

# Creating Robot Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evogym/utils.py](evogym/utils.py)

</details>



This page documents the robot creation utilities provided by Evolution Gym. These utilities help you create, manipulate, validate, and analyze robot structures programmatically. The robot utilities are primarily used for creating robot morphologies that can be simulated and optimized.

## Robot Representation

In Evolution Gym, robots are represented as 2D grid arrays (matrices) where each cell contains a voxel of a specific type. The robot representation is the foundation for both simulation and optimization.

### Voxel Types

Evolution Gym supports several types of voxels, each with different physical properties:

| Voxel Type | Value | Description |
|------------|-------|-------------|
| EMPTY      | 0     | No voxel present |
| RIGID      | 1     | Rigid body voxel that doesn't deform |
| SOFT       | 2     | Soft body voxel that can deform |
| H_ACT      | 3     | Horizontal actuator voxel |
| V_ACT      | 4     | Vertical actuator voxel |
| FIXED      | 5     | Fixed voxel that cannot move |

```mermaid
graph TD
    subgraph "Robot Representation"
        VoxelGrid["2D Numpy Array"] --> Connectivity["Connectivity Matrix"]
        
        subgraph "Voxel Types"
            Empty["EMPTY (0)"]
            Rigid["RIGID (1)"]
            Soft["SOFT (2)"]
            HAct["H_ACT (3)"]
            VAct["V_ACT (4)"]
            Fixed["FIXED (5)"]
        end
    end
```

Sources: [evogym/utils.py:8-15]()

## Creating Robots

### Random Robot Generation

Evolution Gym provides utilities to randomly generate valid robot structures:

```mermaid
flowchart TD
    Start["Start"] --> ShapeDefine["Define robot shape (h, w)"]
    ShapeDefine --> ProbDefine["Define probability distribution\nfor voxel types (optional)"]
    ProbDefine --> SampleRobot["Call sample_robot()"]
    SampleRobot --> Connected{"Is robot\nconnected?"}
    Connected -->|"No"| SampleRobot
    Connected -->|"Yes"| HasActuator{"Does robot have\nat least one actuator?"}
    HasActuator -->|"No"| SampleRobot
    HasActuator -->|"Yes"| ReturnRobot["Return robot and\nconnectivity matrices"]
```

The `sample_robot()` function generates a random robot by:
1. Creating a random distribution of voxel types in a grid
2. Validating that the robot is connected (all non-empty cells can be reached)
3. Ensuring the robot has at least one actuator
4. Returning both the robot and connectivity matrices

Example usage:
```python
# Create a 5x5 robot with default probability distribution
robot, connectivity = sample_robot((5, 5))

# Create a 4x6 robot with custom probability distribution
# [EMPTY, RIGID, SOFT, H_ACT, V_ACT]
custom_pd = np.array([0.5, 0.2, 0.1, 0.1, 0.1])
robot, connectivity = sample_robot((4, 6), pd=custom_pd)
```

Sources: [evogym/utils.py:95-138](), [evogym/utils.py:53-94]()

## Validating Robot Structures

Evolution Gym provides functions to validate robot properties:

### Connectivity Checking

The `is_connected()` function checks if a robot structure is connected, meaning all non-empty voxels can be reached from any other non-empty voxel:

```mermaid
flowchart TD
    Start["Start"] --> FindStart["Find first non-empty voxel"]
    FindStart --> FloodFill["Perform flood fill from starting voxel"]
    FloodFill --> CheckAll["Check if all non-empty voxels were reached"]
    CheckAll --> ReturnResult["Return result (True if connected)"]
```

The connectivity check uses a recursive flood fill algorithm to identify all connected components from a starting point.

Sources: [evogym/utils.py:190-222](), [evogym/utils.py:165-188](), [evogym/utils.py:145-163]()

### Actuator Checking

The `has_actuator()` function verifies that a robot has at least one actuator (either horizontal or vertical):

```python
# Check if robot has at least one actuator
has_actuator = has_actuator(robot)
```

This is essential because robots without actuators cannot move.

Sources: [evogym/utils.py:224-238]()

### Connectivity Matrix Generation

The `get_full_connectivity()` function generates a connectivity matrix specifying which voxels are connected:

```python
# Get connectivity matrix for a robot
connectivity = get_full_connectivity(robot)
```

The connectivity matrix is a 2×k array where each column represents a pair of connected voxels (by their indices in the flattened robot array).

Sources: [evogym/utils.py:240-275]()

## Helper Utilities

### Robot Hashing

The `hashable()` function converts a robot structure into a string representation that can be used as a hash key:

```python
# Convert robot to a hashable string
robot_hash = hashable(robot)
```

This is useful for caching or comparing robot structures.

Sources: [evogym/utils.py:279-293]()

### Timing Utilities

The `Timer` class helps manage timing for visualization and simulation:

```mermaid
classDiagram
    class Timer {
        -_target_rps: float
        -_total_steps: int
        -total_count: int
        -_steps: int
        -_old_time: int
        +__init__(target_step_frequency)
        +_current_time(): int
        +should_step(): bool
        +step(verbose): void
    }
```

This utility is particularly useful for maintaining consistent simulation rates or visualizations.

Sources: [evogym/utils.py:295-344]()

### 2D Coordinate Utilities

The `Pair` class provides a utility for handling 2D coordinates with various operations:

```mermaid
classDiagram
    class Pair {
        +x: int
        +y: int
        +__init__(x, y)
        +__getitem__(key): int
        +__add__(b): Pair
        +__sub__(b): Pair
        +__mul__(b): Pair
        +__truediv__(b): Pair
        +__floordiv__(b): Pair
        +__mod__(b): Pair
        +__eq__(b): bool
        +abs(): Pair
        +each_max(b): Pair
        +each_min(b): Pair
        +copy(): Pair
        +__str__(): str
        +__repr__(): str
        +__hash__(): int
    }
```

The `Pair` class supports various operations:
- Arithmetic operations (add, subtract, multiply, divide)
- Element-wise operations (min, max, abs)
- Comparison and hashing

Sources: [evogym/utils.py:345-442]()

## Integration with Other Components

Robot utilities integrate with other components of the Evolution Gym system:

```mermaid
graph TD
    subgraph "Robot Utilities"
        Creation["Robot Creation"]
        Validation["Robot Validation"]
        Helper["Helper Utilities"]
    end
    
    subgraph "Core Components"
        EvoWorld["EvoWorld"]
        EvoSim["EvoSim"]
    end
    
    subgraph "Optimization"
        GA["Genetic Algorithms"]
        CPPN["CPPN-NEAT"]
    end
    
    Creation --> EvoWorld
    Validation --> EvoWorld
    Creation --> GA
    Creation --> CPPN
    EvoWorld --> EvoSim
```

The robot utilities provide essential functionality for:
- Creating robot designs that can be simulated in environments
- Generating populations of robots for evolutionary algorithms
- Validating robot designs before simulation

For more information on using robots in environments, see [Environments](#3). For optimization algorithms that can be used with these robots, see [Optimization Algorithms](#4).

Sources: [evogym/utils.py:8-442]()

## Advanced Usage: Probability Distributions

When creating robots, you can customize the probability distribution of voxel types:

```mermaid
flowchart LR
    subgraph "Probability Distribution Functions"
        Uniform["get_uniform()"] --> Draw["draw()"]
        Custom["Custom Distribution"] --> Draw
    end
    
    Draw --> SampleRobot["sample_robot()"]
```

Example of creating a custom probability distribution for robots with more soft voxels:

```python
import numpy as np
from evogym.utils import sample_robot, VOXEL_TYPES

# Create a distribution with high probability of soft voxels
# [EMPTY, RIGID, SOFT, H_ACT, V_ACT]
soft_bias = np.array([0.3, 0.1, 0.4, 0.1, 0.1])

# Create a 6x6 robot with this distribution
robot, connectivity = sample_robot((6, 6), pd=soft_bias)
```

Note: The probability distribution for `sample_robot()` must have a non-zero probability for actuators, and it must have a non-zero probability for at least one non-empty voxel type.

Sources: [evogym/utils.py:55-94](), [evogym/utils.py:95-138]()