<!-- source: DeepWiki mcp.deepwiki.com · repo Farama-Foundation/Gymnasium-Robotics · page 3 Environment Categories · fetched 2026-12-07 -->

# Environment Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gymnasium_robotics/__init__.py](gymnasium_robotics/__init__.py)

</details>



This document provides an overview of the different robot platforms and task categories available in Gymnasium-Robotics. It covers the major environment families, their registration patterns, and key characteristics that distinguish each category. For detailed information about specific environment implementations, see the individual environment category pages ([3.1](#3.1) through [3.5](#3.5)). For information about the multi-agent framework that can convert these environments, see [Multi-Agent Systems (MaMuJoCo)](#4).

## Environment Category Overview

Gymnasium-Robotics organizes environments into distinct categories based on robot platform and task type. Each category serves specific research applications in reinforcement learning and robotics.

```mermaid
graph TB
    subgraph "Manipulation Platforms"
        A["Fetch Robot<br/>7-DOF Arm"]
        B["Shadow Dexterous Hand<br/>24-DOF Hand"] 
        C["Adroit Hand<br/>Complex Dexterity"]
        D["Franka Kitchen<br/>Multi-task"]
    end
    
    subgraph "Navigation Platforms"
        E["Maze Environments<br/>Ant/Point Agents"]
    end
    
    subgraph "Multi-Agent Framework"
        F["MaMuJoCo<br/>Any single-agent → multi-agent"]
    end
    
    subgraph "Core Registration System"
        G["register_robotics_envs()"]
    end
    
    G --> A
    G --> B  
    G --> C
    G --> D
    G --> E
    
    A --> F
    B --> F
    C --> F
    D --> F
    E --> F
```

**Sources:** [gymnasium_robotics/__init__.py:11-1246](), [README.md:25-41]()

## Environment Registration Architecture

The registration system in `register_robotics_envs()` follows consistent patterns across environment categories, supporting both sparse and dense reward variants.

```mermaid
graph LR
    subgraph "Registration Pattern"
        A["register_robotics_envs()"]
        B["reward_type loop<br/>sparse/dense"]
        C["Environment Family<br/>Fetch/Hand/Maze/etc"]
        D["register() calls<br/>with entry_point"]
        E["Environment Class<br/>MujocoFetchReachEnv"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    
    subgraph "Naming Convention"
        F["Base Name<br/>FetchReach"]
        G["Reward Suffix<br/>'' or 'Dense'"]
        H["Version<br/>-v1, -v3, -v4"]
        I["Final ID<br/>FetchReach-v4<br/>FetchReachDense-v4"]
    end
    
    F --> I
    G --> I
    H --> I
```

**Sources:** [gymnasium_robotics/__init__.py:11-80](), [gymnasium_robotics/__init__.py:18-23]()

## Environment Categories Summary

| Category | Robot Platform | DOF | Task Types | Version Range | Max Episode Steps |
|----------|---------------|-----|------------|---------------|-------------------|
| **Fetch** | 7-DOF Robot Arm | 7 | Reach, Push, Slide, Pick&Place | v1, v4 | 50 |
| **Shadow Hand** | 24-DOF Dexterous Hand | 24 | Block/Egg/Pen Manipulation | v0, v1, v3 | 50-100 |
| **Maze** | Ant (8-DOF) / Point (2-DOF) | 8/2 | Navigation | v3, v4, v5 | 300-1000 |
| **Adroit** | Hand + Arm | Variable | Door, Hammer, Pen, Relocate | v1 | 200 |
| **Franka Kitchen** | 9-DOF Franka Robot | 9 | Multi-task Household | v1 | 280 |

**Sources:** [gymnasium_robotics/__init__.py:24-1120]()

## Fetch Robot Environments

Fetch environments use a 7-DOF robot arm for manipulation tasks. All environments support both sparse and dense reward variants.

```mermaid
graph TD
    subgraph "Fetch Environment Structure"
        A["FetchReach"]
        B["FetchPush"] 
        C["FetchSlide"]
        D["FetchPickAndPlace"]
    end
    
    subgraph "Implementation Classes"
        E["MujocoFetchReachEnv"]
        F["MujocoFetchPushEnv"]
        G["MujocoFetchSlideEnv"] 
        H["MujocoFetchPickAndPlaceEnv"]
    end
    
    subgraph "Entry Points"
        I["gymnasium_robotics.envs.fetch.reach"]
        J["gymnasium_robotics.envs.fetch.push"]
        K["gymnasium_robotics.envs.fetch.slide"]
        L["gymnasium_robotics.envs.fetch.pick_and_place"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> H
    
    E --> I
    F --> J
    G --> K
    H --> L
```

**Sources:** [gymnasium_robotics/__init__.py:24-79](), [README.md:29]()

## Shadow Dexterous Hand Environments

Shadow Hand environments feature a 24-DOF anthropomorphic hand with optional touch sensor variants.

| Environment Pattern | Object | Target Position | Target Rotation | Touch Sensors |
|---------------------|--------|-----------------|-----------------|---------------|
| `HandReach` | None | N/A | N/A | No |
| `HandManipulateBlock*` | Cube | ignore/random | z/parallel/xyz | Optional |
| `HandManipulateEgg*` | Egg | ignore/random | xyz | Optional |
| `HandManipulatePen*` | Pen | ignore/random | xyz | Optional |

Touch sensor variants include:
- `*_BooleanTouchSensors*` - Boolean touch data
- `*_ContinuousTouchSensors*` - Continuous sensor data

**Sources:** [gymnasium_robotics/__init__.py:81-830](), [README.md:30]()

## Maze Navigation Environments

Maze environments support navigation tasks with two agent types and various maze configurations.

```mermaid
graph TB
    subgraph "Agent Types"
        A["AntMaze<br/>8-DOF Quadruped"]
        B["PointMaze<br/>2-DOF Point Mass"]
    end
    
    subgraph "Maze Configurations"
        C["U_MAZE"]
        D["OPEN / OPEN_DIVERSE_G / OPEN_DIVERSE_GR"]
        E["MEDIUM_MAZE / MEDIUM_MAZE_DIVERSE_G / MEDIUM_MAZE_DIVERSE_GR"] 
        F["LARGE_MAZE / LARGE_MAZE_DIVERSE_G / LARGE_MAZE_DIVERSE_GR"]
    end
    
    subgraph "Episode Length by Size"
        G["UMaze: 300-700 steps"]
        H["Open: 300-700 steps"]
        I["Medium: 600-1000 steps"]
        J["Large: 800-1000 steps"]
    end
    
    A --> C
    A --> D
    A --> E
    A --> F
    
    B --> C
    B --> D
    B --> E
    B --> F
    
    C --> G
    D --> H
    E --> I
    F --> J
```

**Sources:** [gymnasium_robotics/__init__.py:836-1079](), [gymnasium_robotics/envs/maze:5](), [README.md:35]()

## Adroit Hand Environments

Adroit environments combine dexterous hand manipulation with arm movement for complex tasks.

| Environment | Task Description | Object | Complexity |
|-------------|------------------|---------|------------|
| `AdroitHandDoor` | Open door handle | Door | High |
| `AdroitHandHammer` | Hammer nail | Hammer + Nail | High |
| `AdroitHandPen` | Pen manipulation | Pen | Medium |
| `AdroitHandRelocate` | Object relocation | Ball | Medium |

All Adroit environments support sparse and dense rewards with 200 max episode steps.

**Sources:** [gymnasium_robotics/__init__.py:1081-1114](), [README.md:36-37]()

## Franka Kitchen Environment

The Kitchen environment provides a multi-task setting with household manipulation challenges.

```mermaid
graph LR
    subgraph "Franka Kitchen"
        A["FrankaKitchen-v1"]
        B["KitchenEnv"]
        C["gymnasium_robotics.envs.franka_kitchen"]
        D["9-DOF Franka Robot"]
        E["280 max steps"]
        F["Multi-task goals"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

**Sources:** [gymnasium_robotics/__init__.py:1116-1120](), [README.md:38]()

## Legacy MuJoCo Environments

The codebase also includes classic MuJoCo environments for backward compatibility, including locomotion (HalfCheetah, Hopper, Walker2d, Ant, Humanoid) and manipulation (Reacher, Pusher) tasks.

**Sources:** [gymnasium_robotics/__init__.py:1127-1243]()

---

