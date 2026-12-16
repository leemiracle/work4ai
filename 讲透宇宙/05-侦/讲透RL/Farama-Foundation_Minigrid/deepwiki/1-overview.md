<!-- source: DeepWiki mcp.deepwiki.com · repo Farama-Foundation/Minigrid · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides an introduction to Minigrid, a library containing a collection of discrete grid-world environments designed for research in Reinforcement Learning (RL). For detailed information about specific components of the system, see [System Architecture](#2).

## Purpose and Scope

Minigrid offers lightweight, fast, and customizable grid-world environments that follow the [Gymnasium](https://github.com/Farama-Foundation/Gymnasium) standard API. The library is specifically designed for researchers and practitioners to conduct experiments in reinforcement learning, with a focus on:

- Goal-oriented tasks
- Discrete action and observation spaces
- Partially observable environments
- Hierarchical reinforcement learning
- Curriculum learning
- Grounded language learning (via BabyAI environments)

Sources: [README.md:12-16]()

## Key Components and Concepts

```mermaid
graph TD
    subgraph "Minigrid System Overview"
        A["MiniGridEnv"] --> B["Grid"]
        A --> C["WorldObjects"]
        A --> D["Actions"]
        A --> E["MissionSpace"]
        
        F["RoomGrid"] --> A
        G["Environment Variants"] --> A
        G --> F
        
        H["Wrappers"] --- A
        
        I["Agent"] --- A
    end
```

Sources: [README.md:12-16](), [README.md:27-34]()

Minigrid consists of several key components:

1. **MiniGridEnv**: The base environment class that implements the Gymnasium interface
2. **Grid**: 2D grid representation that contains world objects
3. **WorldObjects**: Entities like walls, doors, keys, and goals that populate the grid
4. **Agent**: A triangle-shaped entity controlled by the RL algorithm
5. **Actions**: Discrete actions including movement, turning, and interactions
6. **MissionSpace**: Defines the task objectives represented as text strings
7. **RoomGrid**: Extended environments with connected rooms and more complex layouts
8. **Wrappers**: Modifiers that transform observations or environment behaviors

## Environment Types

Minigrid includes two main categories of environments:

### 1. Original Minigrid Environments

These environments feature a triangle-shaped agent navigating 2D grid maps with various obstacles and goals. Each environment provides a "mission" string that describes the task to be accomplished, such as:
- Navigating to a goal position
- Picking up objects
- Opening doors using keys
- Avoiding obstacles like lava
- Dealing with dynamic obstacles

```mermaid
graph LR
    subgraph "Minigrid Environment Hierarchy"
        A["MiniGridEnv"] --> B["SimpleEnvs"]
        A --> C["MazeEnvs"]
        A --> D["RoomGrid"]
        
        B --> B1["EmptyEnv"]
        B --> B2["DynamicObstaclesEnv"]
        B --> B3["GoToDoorEnv"]
        
        C --> C1["DoorKeyEnv"]
        C --> C2["LavaGapEnv"]
        C --> C3["CrossingEnv"]
        C --> C4["FetchEnv"]
        
        D --> D1["FourRoomsEnv"]
        D --> D2["MultiRoomEnv"]
        D --> D3["ObstructedMazeEnv"]
    end
```

Sources: [README.md:29-30]()

### 2. BabyAI Environments

These environments extend the Minigrid foundation to focus on grounded language learning. They feature:
- Synthetic natural-looking instructions (e.g., "put the red ball next to the box on your left")
- Language-guided navigation and object manipulation
- More complex multi-step tasks requiring instruction following

Sources: [README.md:32-34]()

## Observation and Action Space

```mermaid
graph TD
    subgraph "Observation Space"
        A1["Agent View"] --> A2["Partial Grid Observation"]
        A1 --> A3["Direction"]
        A4["Mission String"] --> A5["Task Description"]
        A6["Optional Components"] --> A7["Full Grid Observation"]
        A6 --> A8["RGB Image"]
        A6 --> A9["Flattened Observation"]
    end
    
    subgraph "Action Space"
        B1["Movement"] --> B2["Forward"]
        B1 --> B3["Turn Left/Right"]
        B4["Interaction"] --> B5["Pick Up"]
        B4 --> B6["Drop"]
        B4 --> B7["Toggle"]
        B4 --> B8["Done"]
    end
```

Sources: [README.md:29-30]()

### Observation Space
- By default, the agent receives a partial view of the grid (what's in front of it)
- The agent's direction is part of the observation
- A mission string describes the task to be completed
- Various wrappers can modify the observation format (RGB images, full observability, etc.)

### Action Space
- Discrete action space with movement actions (forward, turn left/right)
- Interaction actions (pick up, drop, toggle, done)
- The action space is consistent across all environments

## Installation and Basic Usage

Minigrid can be installed via pip:

```
pip install minigrid
```

Basic usage follows the standard Gymnasium interface:

```python
import gymnasium as gym
import minigrid

# Create an environment
env = gym.make("MiniGrid-Empty-5x5-v0")

# Reset the environment
obs, info = env.reset()

# Take actions
action = 0  # forward
next_obs, reward, terminated, truncated, info = env.step(action)
```

Sources: [README.md:20-22]()

## Environment Registration System

All Minigrid environments are registered with Gymnasium, making them easily accessible through the `gym.make()` function. Environments are registered with names following the pattern:

- `MiniGrid-{EnvName}-{Size}-v0` for original Minigrid environments
- `BabyAI-{EnvName}-v0` for BabyAI environments

Each environment can be configured with different parameters to adjust difficulty levels, which is useful for curriculum learning.

Sources: [README.md:27-30]()

## Origin and Development

Minigrid was originally known as "gym-minigrid" and was developed at Mila. The library has been extended with additional environments created at other institutions:

- Dynamic obstacles environments were developed at IAS in TU Darmstadt and the University of Genoa
- BabyAI environments were introduced to study grounded language learning

The project is actively maintained by the Farama Foundation and has been used in numerous research publications.

Sources: [README.md:16-16](), [README.md:41-43]()

## Further Information

For more detailed explanations of the system components and how they interact, see the [System Architecture](#2) page. For information about specific environment types, refer to the [Environment Types](#3) section.

---

