<!-- source: DeepWiki mcp.deepwiki.com · repo EvolutionGym/evogym · page 1 Overview · fetched 2026-12-07 -->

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

