<!-- source: DeepWiki mcp.deepwiki.com · repo openai/gym · page 3 Environment Types · fetched 2026-11-19 -->

# Environment Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym/envs/__init__.py](gym/envs/__init__.py)
- [gym/wrappers/atari_preprocessing.py](gym/wrappers/atari_preprocessing.py)

</details>



## Purpose and Scope

This document provides an overview of the different categories of environments available in OpenAI Gym. It covers the core environment types included in the Gym library: Classic Control, Box2D, Toy Text, and MuJoCo. For each type, we explain its purpose, key characteristics, and the specific environments included in each category.

For detailed information about the base `Env` class that all environments inherit from, see [Env Class](#2.1). For information about how to create custom environments, see [Creating Custom Environments](#5.1).

## Environment Categories Overview

Gym provides several categories of pre-built environments, each serving different purposes and complexity levels. These environments are registered in the system and can be instantiated using the `gym.make()` function with the appropriate environment ID.

```mermaid
graph TD
    subgraph "Base Environment API"
        Env["gym.Env\n(Base Environment Class)"]
    end

    subgraph "Environment Types"
        ClassicControl["Classic Control\nEnvironments"]
        Box2D["Box2D\nEnvironments"]
        ToyText["Toy Text\nEnvironments"]
        MuJoCo["MuJoCo\nEnvironments"]
    end

    Env --> ClassicControl
    Env --> Box2D
    Env --> ToyText
    Env --> MuJoCo

    subgraph "Classic Control Examples"
        CartPole["CartPole-v1"]
        Pendulum["Pendulum-v1"]
        MountainCar["MountainCar-v0"]
        Acrobot["Acrobot-v1"]
    end

    subgraph "Box2D Examples"
        LunarLander["LunarLander-v2"]
        BipedalWalker["BipedalWalker-v3"]
        CarRacing["CarRacing-v2"]
    end

    subgraph "Toy Text Examples"
        FrozenLake["FrozenLake-v1"]
        Taxi["Taxi-v3"]
        Blackjack["Blackjack-v1"]
    end

    subgraph "MuJoCo Examples"
        Humanoid["Humanoid-v4"]
        HalfCheetah["HalfCheetah-v4"]
        Ant["Ant-v4"]
    end

    ClassicControl --> CartPole & Pendulum & MountainCar & Acrobot
    Box2D --> LunarLander & BipedalWalker & CarRacing
    ToyText --> FrozenLake & Taxi & Blackjack
    MuJoCo --> Humanoid & HalfCheetah & Ant
```

Sources: [gym/envs/__init__.py:1-320]()

## Environment Registration System

All environments in Gym are registered with the registration system, which maps environment IDs to their implementation classes. The registration system allows users to create any registered environment using `gym.make(env_id)`.

```mermaid
flowchart LR
    subgraph "Registration Process"
        register["register(id, entry_point, ...)"]
        registry["registry\n(Dictionary of EnvSpecs)"]
        make["gym.make(env_id)"]
        env["Instantiated Environment"]
    end

    register -->|"Adds EnvSpec"| registry
    make -->|"Looks up EnvSpec by ID"| registry
    registry -->|"Returns EnvSpec"| make
    make -->|"Instantiates environment class"| env
```

Sources: [gym/envs/__init__.py:1-5]()

## Classic Control Environments

Classic Control environments implement fundamental control problems from the control theory literature. These environments are relatively simple with low-dimensional observation spaces, making them ideal for testing and benchmarking reinforcement learning algorithms.

| Environment ID | Description | Max Steps | Reward Threshold |
|---------------|-------------|-----------|------------------|
| CartPole-v1 | Balance a pole on a cart | 500 | 475.0 |
| MountainCar-v0 | Drive a car up a mountain | 200 | -110.0 |
| MountainCarContinuous-v0 | Continuous version of MountainCar | 999 | 90.0 |
| Pendulum-v1 | Swing a pendulum upright | 200 | N/A |
| Acrobot-v1 | Swing the end of a two-link robot | 500 | -100.0 |

### CartPole Environment

The CartPole environment is one of the most iconic control problems in reinforcement learning. It features a pole balanced on a cart that moves left or right.

```mermaid
graph TD
    subgraph "CartPole-v1"
        cart["Cart"]
        pole["Pole"]
        obs["Observation Space\n(Position, Velocity, Angle, Angular Velocity)"]
        act["Action Space\n(Left, Right)"]
    end

    cart --- pole
    cart --- obs
    cart --- act
```

Sources: [gym/envs/__init__.py:11-23]()

## Box2D Environments

Box2D environments use the Box2D physics engine to simulate more complex physical interactions. These environments feature continuous control problems with 2D physics simulation.

| Environment ID | Description | Max Steps | Reward Threshold |
|---------------|-------------|-----------|------------------|
| LunarLander-v2 | Land a lunar module on a landing pad | 1000 | 200 |
| LunarLanderContinuous-v2 | Continuous version of LunarLander | 1000 | 200 |
| BipedalWalker-v3 | Make a 2D biped robot walk | 1600 | 300 |
| BipedalWalkerHardcore-v3 | Hardcore version with obstacles | 2000 | 300 |
| CarRacing-v2 | Race a car around a track | 1000 | 900 |

### LunarLander Environment

The LunarLander environment challenges an agent to land a lunar module on a landing pad without crashing.

```mermaid
graph TD
    subgraph "LunarLander-v2"
        lander["Lander"]
        terrain["Terrain with Landing Pad"]
        legs["Two Legs"]
        obs["Observation Space\n(Position, Velocity, Angle, Contact Points)"]
        act["Action Space\n(Discrete: Main Engine, Left/Right Engines)"]
    end

    lander --- legs
    lander --- obs
    lander --- act
    terrain --- obs
```

Sources: [gym/envs/__init__.py:55-68]()

## Toy Text Environments

Toy Text environments are simple environments with discrete state and action spaces, often represented as text-based or grid-based problems. These are useful for testing tabular reinforcement learning algorithms.

| Environment ID | Description | Max Steps | Reward Threshold |
|---------------|-------------|-----------|------------------|
| Blackjack-v1 | Play blackjack against a dealer | N/A | N/A |
| FrozenLake-v1 | Navigate a frozen lake without falling | 100 | 0.70 |
| FrozenLake8x8-v1 | Larger version of FrozenLake | 200 | 0.85 |
| CliffWalking-v0 | Navigate from start to goal avoiding a cliff | N/A | N/A |
| Taxi-v3 | Pick up and drop off passengers | 200 | 8 |

### FrozenLake Environment

The FrozenLake environment requires navigating an agent on a grid to reach a goal while avoiding holes.

```mermaid
graph TD
    subgraph "FrozenLake-v1"
        grid["Grid World\n(4x4 or 8x8)"]
        agent["Agent"]
        goal["Goal"]
        holes["Holes"]
        obs["Observation Space\n(Current Position)"]
        act["Action Space\n(Left, Down, Right, Up)"]
    end

    grid --- agent
    grid --- goal
    grid --- holes
    grid --- obs
    grid --- act
```

Sources: [gym/envs/__init__.py:101-115]()

## MuJoCo Environments

MuJoCo (Multi-Joint dynamics with Contact) environments use the MuJoCo physics engine to simulate complex robotic control tasks. These environments feature continuous control with realistic physics.

| Environment Category | Examples | Typical Features |
|---------------------|----------|------------------|
| 2D Robots | Reacher, Pusher, InvertedPendulum | Simpler physics, lower-dimensional |
| Locomotion | HalfCheetah, Hopper, Walker2d, Ant | Learning to move efficiently |
| Humanoid | Humanoid, HumanoidStandup | Complex, high-dimensional control |

### MuJoCo Version Variations

MuJoCo environments have different versions (v2, v3, v4) that reflect improvements to the environments over time:

```mermaid
graph LR
    subgraph "MuJoCo Environment Versions"
        v2["v2\n(Original versions)"]
        v3["v3\n(Updated reward functions)"]
        v4["v4\n(Latest versions)"]
    end

    v2 -->|"Evolved to"| v3
    v3 -->|"Evolved to"| v4
```

Sources: [gym/envs/__init__.py:129-320]()

### HalfCheetah Environment

The HalfCheetah environment features a 2D cheetah-like robot that must learn to run forward as fast as possible.

```mermaid
graph TD
    subgraph "HalfCheetah-v4"
        body["Body Segments"]
        joints["Motors at Joints"]
        obs["Observation Space\n(Positions, Velocities)"]
        act["Action Space\n(Joint Torques)"]
    end

    body --- joints
    body --- obs
    joints --- act
```

Sources: [gym/envs/__init__.py:190-209]()

## Special Environment Types

In addition to the core environment types, Gym supports special environments like Atari games which require additional preprocessing.

### Atari Environments

Atari environments are based on the Arcade Learning Environment (ALE) and typically use the `AtariPreprocessing` wrapper for standardized preprocessing.

```mermaid
graph TD
    subgraph "Atari Environment System"
        atari["Atari Environment"]
        ale["Arcade Learning Environment (ALE)"]
        wrapper["AtariPreprocessing Wrapper"]
        processed["Processed Environment"]
    end

    atari --- ale
    atari -->|"Wrapped by"| wrapper
    wrapper --> processed

    subgraph "Preprocessing Features"
        noop["Noop Reset"]
        skip["Frame Skipping"]
        pool["Max-pooling"]
        resize["Resize (84x84)"]
        gray["Grayscale Conversion"]
        scale["Optional Scaling"]
    end

    wrapper --- noop
    wrapper --- skip
    wrapper --- pool
    wrapper --- resize
    wrapper --- gray
    wrapper --- scale
```

Sources: [gym/wrappers/atari_preprocessing.py:1-191]()

## Environment Selection Guide

When choosing an environment for your reinforcement learning tasks, consider these guidelines:

| Environment Type | Recommended For | Observation Space | Action Space | Physics Engine |
|-----------------|-----------------|-------------------|--------------|---------------|
| Classic Control | Beginners, Quick testing | Low-dimensional | Discrete/Continuous | Simple custom physics |
| Box2D | 2D physical control problems | Moderate-dimensional | Discrete/Continuous | Box2D |
| Toy Text | Tabular methods, Discrete problems | Discrete | Discrete | N/A |
| MuJoCo | Complex continuous control | High-dimensional | Continuous | MuJoCo |
| Atari | Deep RL, Visual learning | Image-based | Discrete | ALE |

Sources: [gym/envs/__init__.py:1-320]()

---

