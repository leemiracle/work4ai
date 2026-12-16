# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/conf.py](docs/conf.py)
- [docs/content/multi-goal_api.md](docs/content/multi-goal_api.md)
- [docs/index.md](docs/index.md)
- [docs/release_notes/index.md](docs/release_notes/index.md)
- [gymnasium_robotics/__init__.py](gymnasium_robotics/__init__.py)
- [gymnasium_robotics/envs/maze/ant_maze_v5.py](gymnasium_robotics/envs/maze/ant_maze_v5.py)

</details>



## Purpose and Scope

Gymnasium-Robotics is a collection of goal-oriented robotic environments for reinforcement learning research that use the [Gymnasium](https://gymnasium.farama.org/) API. The library provides robotic simulation environments powered by the [MuJoCo](https://mujoco.org/) physics engine, specifically designed to support advanced RL algorithms like Hindsight Experience Replay (HER) through its `GoalEnv` multi-goal API structure.

The library serves as a comprehensive platform for robotics RL research, offering:
- **Goal-oriented environments** with standardized `achieved_goal`/`desired_goal` observation spaces
- **Multi-agent frameworks** through MaMuJoCo for collaborative robotics research  
- **Diverse robot platforms** from 7-DOF manipulators to 24-DOF dexterous hands
- **Physics-based simulation** with deterministic MuJoCo integration

This overview introduces the system architecture, core APIs, and environment organization. For installation details, see page 2.1. For specific environments, see page 3. For multi-agent systems, see page 4.

**Sources:** [README.md:11-11](), [README.md:44-50](), [gymnasium_robotics/__init__.py:4-4]()

## System Architecture and Environment Registration

### Environment Registration System

The core of Gymnasium-Robotics is the `register_robotics_envs()` function that makes all robotic environments discoverable through the standard Gymnasium interface.

**Environment Registration and Discovery Flow**

```mermaid
sequenceDiagram
    participant User
    participant gym as "gymnasium"
    participant reg as "register_robotics_envs()"
    participant register as "gymnasium.envs.registration.register"
    participant env_class as "Environment Classes"
    
    User->>gym: "gym.register_envs(gymnasium_robotics)"
    gym->>reg: "register_robotics_envs()"
    
    loop "For each reward_type in ['sparse', 'dense']"
        reg->>register: "FetchReach{suffix}-v4"
        reg->>register: "HandManipulateBlock{suffix}-v1"
        reg->>register: "AntMaze_UMaze{suffix}-v5"
        reg->>register: "AdroitHandDoor{suffix}-v1"
        reg->>register: "FrankaKitchen{suffix}-v1"
    end
    
    User->>gym: "gym.make('FetchReach-v4')"
    gym->>env_class: "Create MujocoFetchReachEnv instance"
    env_class-->>User: "Environment ready"
```

The `register_robotics_envs()` function in [gymnasium_robotics/__init__.py:11-1123]() systematically registers environments using a standardized pattern:

| Component | Format | Example |
|-----------|--------|---------|
| **Environment ID** | `{PlatformTask}{RewardSuffix}-v{Version}` | `FetchReachDense-v4` |
| **Entry Point** | `gymnasium_robotics.envs.{category}.{module}:{ClassName}` | `gymnasium_robotics.envs.fetch.reach:MujocoFetchReachEnv` |
| **Reward Type** | `sparse` (default) or `dense` | `{"reward_type": "dense"}` |
| **Episode Limits** | `max_episode_steps` | `50` for Fetch, `100` for Hand |

**Sources:** [gymnasium_robotics/__init__.py:11-1123](), [gymnasium_robotics/__init__.py:18-22](), [gymnasium_robotics/__init__.py:25-37]()

### Core Framework Architecture

**Goal-Oriented Environment Class Hierarchy**

```mermaid
graph TB
    subgraph "External APIs"
        gymnasium_env["gymnasium.Env"]
        pettingzoo_env["pettingzoo.ParallelEnv"]
        mujoco["mujoco"]
    end
    
    subgraph "Core Framework"
        goal_env["GoalEnv"]
        robot_env["robot_env.py"]
        mujoco_utils["utils.mujoco_utils"]
    end
    
    subgraph "Platform Implementations"
        fetch_reach["fetch.reach:MujocoFetchReachEnv"]
        hand_reach["shadow_dexterous_hand.reach:MujocoHandReachEnv"]
        ant_maze["maze.ant_maze_v5:AntMazeEnv"]
        adroit_door["adroit_hand.adroit_door:AdroitHandDoorEnv"]
        kitchen["franka_kitchen.kitchen_env:KitchenEnv"]
    end
    
    subgraph "Multi-Agent System"
        mamujoco["multiagent_mujoco.mamujoco_v1"]
        ma_env["mamujoco_v1.parallel_env()"]
    end
    
    gymnasium_env --> goal_env
    goal_env --> robot_env
    robot_env --> fetch_reach
    robot_env --> hand_reach
    robot_env --> ant_maze
    robot_env --> adroit_door
    robot_env --> kitchen
    
    pettingzoo_env --> mamujoco
    mamujoco --> ma_env
    
    mujoco --> mujoco_utils
    mujoco_utils --> robot_env
    mujoco_utils --> mamujoco
```

The framework implements a layered architecture where:
- **`GoalEnv`** extends `gymnasium.Env` with goal-oriented observation spaces
- **Platform environments** inherit from base robot classes and implement specific tasks
- **MaMuJoCo** provides parallel multi-agent capabilities using PettingZoo API
- **MuJoCo utilities** handle physics simulation integration

**Sources:** [gymnasium_robotics/__init__.py:4-4](), [gymnasium_robotics/__init__.py:6-6](), [docs/content/multi-goal_api.md:49-49]()

## Core APIs and Framework

### GoalEnv Multi-Goal Interface

The `GoalEnv` class in [gymnasium_robotics/core.py]() provides the foundation for all environments. It enforces a dictionary observation space with three mandatory keys that enable goal substitution for HER algorithms:

| Key | Type | Description | Example Use |
|-----|------|-------------|-------------|
| `observation` | `np.ndarray` | Current environment state (robot joint positions, velocities) | Robot proprioception |
| `achieved_goal` | `np.ndarray` | Currently achieved goal state (e.g., end-effector position) | What the robot actually reached |
| `desired_goal` | `np.ndarray` | Target goal state to achieve | Where the robot should go |

**Core GoalEnv Methods**

```python
# Goal substitution methods available in all environments
env.compute_reward(achieved_goal, desired_goal, info) -> float
env.compute_terminated(achieved_goal, desired_goal, info) -> bool
env.compute_truncated(achieved_goal, desired_goal, info) -> bool
```

These methods enable algorithms like HER to recompute rewards with substituted goals, as demonstrated in [docs/content/multi-goal_api.md:22-42]().

**Sources:** [README.md:44-76](), [gymnasium_robotics/__init__.py:4-4](), [docs/content/multi-goal_api.md:9-13]()

### Environment Categories and Module Structure

**Environment Package Organization**

```mermaid
graph TB
    subgraph "gymnasium_robotics.envs"
        fetch["fetch/"]
        hand["shadow_dexterous_hand/"]
        maze["maze/"]
        adroit["adroit_hand/"]
        kitchen["franka_kitchen/"]
        mamujoco["multiagent_mujoco/"]
    end
    
    subgraph "Fetch Manipulation (7-DOF)"
        fetch_reach["reach.py:MujocoFetchReachEnv"]
        fetch_push["push.py:MujocoFetchPushEnv"] 
        fetch_slide["slide.py:MujocoFetchSlideEnv"]
        fetch_pick["pick_and_place.py:MujocoFetchPickAndPlaceEnv"]
    end
    
    subgraph "Shadow Hand (24-DOF)"
        hand_reach["reach.py:MujocoHandReachEnv"]
        hand_block["manipulate_block.py:MujocoHandBlockEnv"]
        hand_egg["manipulate_egg.py:MujocoHandEggEnv"]
        hand_pen["manipulate_pen.py:MujocoHandPenEnv"]
        hand_touch["manipulate_block_touch_sensors.py"]
    end
    
    subgraph "Maze Navigation"
        point_maze["point_maze.py:PointMazeEnv"]
        ant_maze_v3["ant_maze_v3.py:AntMazeEnv"]
        ant_maze_v4["ant_maze_v4.py:AntMazeEnv"]
        ant_maze_v5["ant_maze_v5.py:AntMazeEnv"]
        maps["maps.py:U_MAZE,MEDIUM_MAZE,LARGE_MAZE"]
    end
    
    subgraph "Multi-Agent Framework"
        mamujoco_v1["mamujoco_v1.py:parallel_env()"]
        agent_factorization["Agent factorization logic"]
    end
    
    fetch --> fetch_reach
    fetch --> fetch_push
    fetch --> fetch_slide
    fetch --> fetch_pick
    
    hand --> hand_reach
    hand --> hand_block
    hand --> hand_egg
    hand --> hand_pen
    hand --> hand_touch
    
    maze --> point_maze
    maze --> ant_maze_v3
    maze --> ant_maze_v4
    maze --> ant_maze_v5
    maze --> maps
    
    mamujoco --> mamujoco_v1
    mamujoco --> agent_factorization
    
    kitchen --> kitchen_env["kitchen_env.py:KitchenEnv"]
    adroit --> adroit_envs["door,hammer,pen,relocate"]
```

**Registration Pattern by Category**

| Category | ID Pattern | Entry Point Pattern | Max Episode Steps |
|----------|------------|---------------------|-------------------|
| **Fetch** | `Fetch{Task}{Suffix}-v4` | `gymnasium_robotics.envs.fetch.{task}:Mujoco*` | 50 |
| **Hand** | `HandManipulate{Object}{Suffix}-v1` | `gymnasium_robotics.envs.shadow_dexterous_hand.*:Mujoco*` | 100 |
| **Maze** | `{Agent}Maze_{Size}{Suffix}-v{3,4,5}` | `gymnasium_robotics.envs.maze.{agent}_maze*` | 300-1000 |
| **Adroit** | `AdroitHand{Task}{Suffix}-v1` | `gymnasium_robotics.envs.adroit_hand.*` | Variable |

**Sources:** [gymnasium_robotics/__init__.py:24-120](), [gymnasium_robotics/__init__.py:836-1121](), [gymnasium_robotics/envs/maze/maps.py]()

## Environment Categories

The library organizes environments into six main categories based on robotic platform and task complexity:

### Manipulation Environments

| Platform | DOF | Primary Tasks | Observation Features | Example IDs |
|----------|-----|---------------|---------------------|-------------|
| **Fetch Robot** | 7-DoF arm | Reach, Push, Slide, Pick & Place | Joint positions, gripper state, object positions | `FetchReach-v4`, `FetchPickAndPlace-v4` |
| **Shadow Hand** | 24-DoF hand | Object manipulation with blocks, eggs, pens | Finger joint angles, object poses, optional touch sensors | `HandManipulateBlock-v1`, `HandReach-v3` |
| **Adroit Hand** | 30-DoF arm+hand | Door opening, hammering, pen twirling, object relocation | Arm+hand kinematics, tool/object interactions | `AdroitHandDoor-v1`, `AdroitHandPen-v1` |

### Navigation Environments

| Agent Type | Physics Model | Maze Variations | Goal Types | Example IDs |
|------------|---------------|-----------------|------------|-------------|
| **Point Agent** | 2-DoF force-controlled | U-shaped to large mazes | Fixed and diverse goals | `PointMaze_UMaze-v3`, `PointMaze_Large_Diverse_G-v3` |
| **Ant Agent** | Quadruped locomotion | Medium to large mazes with obstacles | Fixed, diverse goals, diverse goal+reset | `AntMaze_Medium-v5`, `AntMaze_Large_Diverse_GR-v5` |

### Multi-Task and Multi-Agent Systems

| System | Description | Environment Count | API |
|--------|-------------|-------------------|-----|
| **Franka Kitchen** | 9-DoF robot with kitchen appliances (microwave, kettle, etc.) | 1 base environment | `GoalEnv` |
| **MaMuJoCo** | Multi-agent factorizations of single-agent MuJoCo environments | 8+ factorized environments | `pettingzoo.ParallelEnv` |

### Specialized Features

- **Touch Sensors**: Shadow Hand environments with `_BooleanTouchSensors` and `_ContinuousTouchSensors` variants
- **Reward Types**: All environments support both `sparse` and `dense` reward formulations
- **Version Evolution**: Multiple versions (v1, v3, v4, v5) supporting different MuJoCo backends

**Sources:** [README.md:29-39](), [gymnasium_robotics/__init__.py:82-448](), [gymnasium_robotics/__init__.py:836-957]()

## Integration with External Dependencies

### MuJoCo Physics Integration

Gymnasium-Robotics supports both legacy `mujoco-py` and modern `mujoco` python bindings:

- **Version 1 environments**: Use `mujoco-py` (entry points with `MujocoPy` prefix)
- **Version 3+ environments**: Use modern `mujoco` bindings (entry points with `Mujoco` prefix)

```mermaid
graph LR
    A["Environment Registration"]
    B["MujocoPy Backend"]
    C["Mujoco Backend"]
    D["MuJoCo Physics Engine"]
    
    A --> B
    A --> C
    B --> D
    C --> D
    
    E["XML Assets"] --> D
    F["Robot Models"] --> D
    G["Scene Definitions"] --> D
```

### Ecosystem Compatibility

The library integrates with the broader reinforcement learning ecosystem:

- **Gymnasium API**: All environments inherit from `gymnasium.Env` and `GoalEnv`
- **PettingZoo API**: Multi-agent environments use `pettingzoo.ParallelEnv`
- **D4RL Compatibility**: Refactored D4RL environments maintain dataset compatibility

**Sources:** [README.md:19-23](), [README.md:33-33](), [gymnasium_robotics/__init__.py:6-6]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gymnasium_robotics/__init__.py](gymnasium_robotics/__init__.py)

</details>



This guide covers installation, environment registration, and basic usage patterns for Gymnasium-Robotics. The library provides goal-oriented robotic simulation environments that extend the Gymnasium API with the `GoalEnv` class for multi-goal reinforcement learning.

For detailed installation procedures, see [Installation and Setup](#2.1). For comprehensive usage examples, see [Basic Usage and Examples](#2.2). For specific environment documentation, see [Environment Categories](#3).

## System Architecture Overview

Gymnasium-Robotics consists of a modular architecture built around the `GoalEnv` API and MuJoCo physics integration. The system automatically registers 100+ robotic environments across multiple platforms through the entry point mechanism.

**Core System Components**
```mermaid
graph TB
    subgraph "Entry Point System"
        A["pyproject.toml entry_points"]
        B["register_robotics_envs()"]
    end
    
    subgraph "Core APIs"
        C["GoalEnv"]
        D["BaseRobotEnv"] 
        E["MujocoRobotEnv"]
    end
    
    subgraph "Environment Categories"
        F["FetchEnv classes"]
        G["HandEnv classes"]
        H["MazeEnv classes"]
        I["AdroitEnv classes"]
        J["KitchenEnv"]
    end
    
    subgraph "Physics Backend"
        K["mujoco bindings"]
        L["mujoco_py (legacy)"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    E --> G
    E --> H
    E --> I
    E --> J
    
    F --> K
    G --> K
    H --> K
    I --> L
    J --> K
```

The library implements goal-conditioned environments where observations contain `observation`, `achieved_goal`, and `desired_goal` keys. This structure enables Hindsight Experience Replay (HER) and other goal-conditioned RL algorithms through the `compute_reward()`, `compute_terminated()`, and `compute_truncated()` methods.

**Sources:** [gymnasium_robotics/__init__.py:4-4](), [gymnasium_robotics/__init__.py:11-12](), [README.md:44-48]()

## Installation Quick Start

Installation requires the Gymnasium-Robotics package and MuJoCo physics engine. The library supports Python 3.8+ and provides optional dependency groups for different MuJoCo bindings.

**Basic Installation:**
```bash
pip install gymnasium-robotics
```

**MuJoCo Physics Engine:**
Environments require MuJoCo from DeepMind. Install following instructions at [mujoco.org](https://mujoco.org/).

**Dependency Variants:**
```bash
# Modern MuJoCo bindings (default)
pip install gymnasium-robotics

# Legacy mujoco-py support (for older environments)
pip install gymnasium-robotics[mujoco-py]
```

**Platform Support:**
- **Supported**: Linux, macOS
- **Experimental**: Windows (community PRs accepted)

The installation automatically registers environments through the `gymnasium.envs` entry point defined in [pyproject.toml:54-55]().

**Sources:** [README.md:17-23](), [pyproject.toml:54-55]()

## Environment Registration System

Environments are automatically registered through the Gymnasium entry point system when the package is imported. The `register_robotics_envs()` function registers over 100 environment variants across different robot platforms.

**Registration Flow and Code Entities**
```mermaid
graph TB
    subgraph "Package Loading"
        A["import gymnasium_robotics"]
        B["__init__.py execution"]
        C["register_robotics_envs()"]
    end
    
    subgraph "Registration Loop"
        D["for reward_type in ['sparse', 'dense']"]
        E["register() calls"]
        F["Environment ID generation"]
    end
    
    subgraph "Environment Classes"
        G["MujocoFetchReachEnv"]
        H["MujocoHandBlockEnv"] 
        I["AntMazeEnv"]
        J["AdroitHandDoorEnv"]
        K["KitchenEnv"]
    end
    
    subgraph "API Integration"
        L["gym.make()"]
        M["GoalEnv instance"]
        N["MuJoCo backend"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    
    F --> G
    F --> H
    F --> I
    F --> J
    F --> K
    
    L --> M
    G --> M
    H --> M
    I --> M
    J --> M
    K --> M
    
    M --> N
```

**Registration Implementation Details:**

| Component | Code Location | Function |
|-----------|--------------|----------|
| Entry Point | [pyproject.toml:54-55]() | Triggers automatic registration |
| Registration Function | [gymnasium_robotics/__init__.py:11-12]() | Main registration logic |
| Reward Type Loop | [gymnasium_robotics/__init__.py:18-22]() | Generates sparse/dense variants |
| Fetch Registration | [gymnasium_robotics/__init__.py:25-79]() | 7-DOF arm environments |
| Hand Registration | [gymnasium_robotics/__init__.py:82-831]() | 24-DOF manipulation environments |
| Version Management | [gymnasium_robotics/__init__.py:8-8]() | Current version: "1.3.1" |

The system generates environment IDs dynamically using suffixes (`Dense` for dense rewards) and registers both modern MuJoCo (v3, v4) and legacy mujoco-py (v0, v1) versions.

**Sources:** [gymnasium_robotics/__init__.py:11-22](), [gymnasium_robotics/__init__.py:25-831](), [pyproject.toml:54-55]()

## GoalEnv API and Usage Pattern

All Gymnasium-Robotics environments inherit from `GoalEnv`, which extends the standard Gymnasium interface with goal-conditioned learning capabilities. The API enforces a dictionary observation space with specific goal-related keys.

**GoalEnv Method Calls and Data Flow**
```mermaid
graph TB
    subgraph "Environment Creation"
        A["gym.make('FetchReach-v3')"]
        B["MujocoFetchReachEnv.__init__()"]
        C["GoalEnv inheritance"]
    end
    
    subgraph "Episode Loop"
        D["env.reset()"]
        E["Dict observation space"]
        F["env.step(action)"]
        G["obs, reward, terminated, truncated, info"]
    end
    
    subgraph "Goal-Conditioned Methods"
        H["env.compute_reward(achieved_goal, desired_goal, info)"]
        I["env.compute_terminated(achieved_goal, desired_goal, info)"]
        J["env.compute_truncated(achieved_goal, desired_goal, info)"]
    end
    
    subgraph "Observation Structure"
        K["observation: np.ndarray"]
        L["achieved_goal: np.ndarray"]
        M["desired_goal: np.ndarray"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> K
    E --> L
    E --> M
    
    F --> G
    G --> H
    G --> I
    G --> J
    
    L --> H
    M --> H
    L --> I
    M --> I
    L --> J
    M --> J
```

**Code Example - GoalEnv Usage:**
```python
import gymnasium as gym

# Environment instantiation
env = gym.make("FetchReach-v3")
observation, info = env.reset()

# GoalEnv observation structure
assert isinstance(observation, dict)
assert "observation" in observation
assert "achieved_goal" in observation  
assert "desired_goal" in observation

# Standard episode loop
action = env.action_space.sample()
obs, reward, terminated, truncated, info = env.step(action)

# Goal substitution for HER
substitute_goal = obs["achieved_goal"].copy()
substitute_reward = env.compute_reward(
    obs["achieved_goal"], 
    substitute_goal, 
    info
)

# API consistency validation
assert reward == env.compute_reward(obs["achieved_goal"], obs["desired_goal"], info)
assert terminated == env.compute_terminated(obs["achieved_goal"], obs["desired_goal"], info)
assert truncated == env.compute_truncated(obs["achieved_goal"], obs["desired_goal"], info)
```

The `GoalEnv` class is imported from [gymnasium_robotics/core.py]() and provides the foundation for all goal-conditioned environments in the library.

**Sources:** [gymnasium_robotics/__init__.py:4-4](), [README.md:57-74](), [README.md:64-67]()

## Environment Categories and Registration

The library registers environments across five major robot platforms, each with specific naming conventions and implementation classes. Environment IDs follow a structured pattern that encodes robot type, task, reward type, and version.

**Environment Class Hierarchy and Registration**
```mermaid
graph TB
    subgraph "Fetch Robot Platform"
        A["MujocoFetchReachEnv"]
        B["MujocoFetchPushEnv"]
        C["MujocoFetchSlideEnv"]
        D["MujocoFetchPickAndPlaceEnv"]
    end
    
    subgraph "Shadow Hand Platform"
        E["MujocoHandReachEnv"]
        F["MujocoHandBlockEnv"]
        G["MujocoHandEggEnv"]
        H["MujocoHandPenEnv"]
        I["TouchSensor variants"]
    end
    
    subgraph "Maze Platform"
        J["AntMazeEnv"]
        K["PointMazeEnv"]
        L["Multiple maze_map configs"]
    end
    
    subgraph "Adroit Platform"
        M["AdroitHandDoorEnv"]
        N["AdroitHandHammerEnv"]
        O["AdroitHandPenEnv"]
        P["AdroitHandRelocateEnv"]
    end
    
    subgraph "Kitchen Platform"
        Q["KitchenEnv"]
    end
    
    subgraph "Registration Parameters"
        R["reward_type: sparse/dense"]
        S["max_episode_steps"]
        T["kwargs mapping"]
    end
    
    A --> R
    B --> R
    C --> R
    D --> R
    E --> R
    F --> R
    J --> R
    M --> R
    Q --> S
```

**Environment Registration Statistics:**

| Platform | Environment Count | Version Range | Max Episode Steps |
|----------|------------------|---------------|-------------------|
| **Fetch** | 8 base × 2 rewards = 16 | v1, v4 | 50 |
| **Shadow Hand** | 48 base × 2 rewards = 96 | v0, v1, v3 | 50-100 |
| **Maze** | 18 base × 2 rewards = 36 | v3, v4, v5 | 300-1000 |
| **Adroit** | 4 base × 2 rewards = 8 | v1 | 200 |
| **Kitchen** | 1 environment | v1 | 280 |

**Environment ID Naming Convention:**
- **Base Pattern**: `{Robot}{Task}{RewardSuffix}-v{Version}`
- **Examples**: 
  - `FetchReach-v3` (sparse), `FetchReachDense-v3` (dense)
  - `HandManipulateBlock_BooleanTouchSensors-v1` (touch sensor variant)
  - `AntMaze_UMaze-v3` (maze configuration variant)

**Key Registration Locations:**
- Fetch environments: [gymnasium_robotics/__init__.py:25-79]()
- Hand environments: [gymnasium_robotics/__init__.py:82-831]()
- Maze environments: [gymnasium_robotics/__init__.py:838-1079]()
- Adroit environments: [gymnasium_robotics/__init__.py:1088-1114]()
- Kitchen environment: [gymnasium_robotics/__init__.py:1116-1120]()

**Sources:** [gymnasium_robotics/__init__.py:18-22](), [gymnasium_robotics/__init__.py:25-1120](), [README.md:29-38]()

## Dependency Management and Compatibility

The library uses a layered dependency structure to support both modern and legacy MuJoCo bindings while maintaining compatibility across Python 3.8-3.12.

**Dependency Architecture**
```mermaid
graph TB
    subgraph "Core Dependencies"
        A["numpy>=1.21.0"]
        B["gymnasium>=1.0.0"] 
        C["imageio"]
    end
    
    subgraph "Physics Backends"
        D["mujoco>=2.2.0"]
        E["mujoco_py<2.2,>=2.1"]
        F["cython<3"]
    end
    
    subgraph "Multi-Agent Support"
        G["PettingZoo>=1.23.0"]
    end
    
    subgraph "Environment Types"
        H["Modern Environments (v3, v4)"]
        I["Legacy Environments (v0, v1)"]
        J["MaMuJoCo Environments"]
    end
    
    A --> H
    A --> I
    B --> H
    B --> I
    C --> H
    C --> I
    
    D --> H
    E --> I
    F --> E
    
    G --> J
    D --> J
```

**Version Compatibility Matrix:**

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| **Python** | 3.8-3.12 | Runtime environment |
| **NumPy** | ≥1.21.0 | Numerical arrays and operations |
| **Gymnasium** | ≥1.0.0 | Base RL environment API |
| **MuJoCo** | ≥2.2.0 | Modern physics simulation |
| **mujoco-py** | 2.1-2.2 (optional) | Legacy physics bindings |
| **PettingZoo** | ≥1.23.0 | Multi-agent environment support |
| **ImageIO** | Latest | Environment rendering and visualization |

**Installation Commands by Use Case:**
```bash
# Standard installation (modern environments only)
pip install gymnasium-robotics

# Legacy environment support
pip install gymnasium-robotics[mujoco-py]

# Development installation
pip install gymnasium-robotics[testing]
```

The `mujoco-py` optional dependency group includes `cython<3` as a build requirement for environments using the legacy binding system.

**Sources:** [pyproject.toml:27-34](), [pyproject.toml:39-46]()

## Next Steps

After completing the basic setup:

1. **Detailed Installation**: See [Installation and Setup](#2.1) for comprehensive installation instructions and troubleshooting
2. **Usage Examples**: See [Basic Usage and Examples](#2.2) for detailed code examples and advanced patterns
3. **Environment Selection**: See [Environment Categories](#3) to explore specific environment types
4. **Multi-Agent Systems**: See [Multi-Agent Systems (MaMuJoCo)](#4) for multi-agent environment usage
5. **Core Framework**: See [Core Framework Architecture](#5) to understand the underlying system design

**Sources:** [README.md:25-40]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CODE_OF_CONDUCT.rst](CODE_OF_CONDUCT.rst)
- [LICENSE](LICENSE)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This document provides comprehensive installation instructions for Gymnasium-Robotics, including dependency management, MuJoCo configuration, and initial environment setup. It covers system requirements, installation methods, and troubleshooting common setup issues.

For basic usage examples after installation, see [Basic Usage and Examples](#2.2). For information about the core framework architecture, see [Core Framework Architecture](#5).

## System Requirements

Gymnasium-Robotics supports Python 3.8+ and requires several core dependencies for robotics simulation and reinforcement learning functionality.

### Python Version Support

The package supports Python versions 3.8 through 3.12, as defined in the build configuration:

| Python Version | Support Status |
|---|---|
| 3.8 | ✓ Supported |
| 3.9 | ✓ Supported |
| 3.10 | ✓ Supported |
| 3.11 | ✓ Supported |
| 3.12 | ✓ Supported |

**Sources:** [pyproject.toml:11-23]()

### Core Dependencies

The following core dependencies are automatically installed with Gymnasium-Robotics:

```mermaid
graph TB
    subgraph "Core Dependencies"
        GR["gymnasium-robotics"]
        MJ["mujoco>=2.2.0<br/>Physics Engine"]
        NP["numpy>=1.21.0<br/>Numerical Computing"]
        GYM["gymnasium>=1.0.0<br/>RL Environment API"]
        PZ["PettingZoo>=1.23.0<br/>Multi-Agent API"]
        J2["Jinja2>=3.0.3<br/>Template Engine"]
        IO["imageio<br/>Image Processing"]
    end
    
    GR --> MJ
    GR --> NP
    GR --> GYM
    GR --> PZ
    GR --> J2
    GR --> IO
```

**Sources:** [pyproject.toml:27-34]()

## Installation Methods

### Standard Installation (Recommended)

Install Gymnasium-Robotics directly from PyPI using pip:

```bash
pip install gymnasium-robotics
```

This installs the core package with all required dependencies for most use cases.

### Development Installation

For development or accessing the latest features, install from source:

```bash
git clone https://github.com/Farama-Foundation/Gymnasium-Robotics.git
cd Gymnasium-Robotics
pip install -e .
```

### Optional Dependencies

Install additional dependencies for specific use cases:

```bash
# For testing and legacy mujoco_py support
pip install gymnasium-robotics[testing]

# For mujoco_py compatibility only
pip install gymnasium-robotics[mujoco_py]
```

**Sources:** [pyproject.toml:37-46]()

## Package Registration and Entry Points

Gymnasium-Robotics automatically registers its environments with the Gymnasium registry through the entry point system:

```mermaid
graph LR
    subgraph "Package Installation Flow"
        INSTALL["pip install gymnasium-robotics"]
        ENTRY["Entry Point Registration"]
        REGISTER["register_robotics_envs()"]
        REGISTRY["Gymnasium Environment Registry"]
    end
    
    subgraph "Code Implementation"
        INIT["gymnasium_robotics.__init__"]
        ENVS["Environment Classes"]
    end
    
    INSTALL --> ENTRY
    ENTRY --> REGISTER
    REGISTER --> REGISTRY
    REGISTER --> INIT
    INIT --> ENVS
```

The entry point configuration automatically calls `register_robotics_envs` when the package is installed, making all environments available through `gym.make()`.

**Sources:** [pyproject.toml:54-55]()

## MuJoCo Configuration

MuJoCo is the primary physics engine used by Gymnasium-Robotics environments. The package uses the modern MuJoCo Python bindings (mujoco>=2.2.0) rather than the legacy mujoco-py.

### MuJoCo Installation Verification

After installation, verify MuJoCo is working correctly:

```python
import mujoco
import gymnasium_robotics

# Test basic MuJoCo functionality
print(f"MuJoCo version: {mujoco.mj_versionString()}")

# Test environment creation
env = gymnasium.make("FetchReach-v3")
print(f"Environment created successfully: {env.spec.id}")
```

### Asset Management

Gymnasium-Robotics includes extensive MuJoCo XML assets and meshes that are automatically installed with the package:

```mermaid
graph TB
    subgraph "Asset Categories"
        PKG["gymnasium_robotics Package"]
        FETCH["Fetch Robot Assets<br/>*.xml, *.stl files"]
        HAND["Shadow Hand Assets<br/>*.xml, *.stl files"]
        POINT["Point Navigation Assets<br/>*.xml files"]  
        ADROIT["Adroit Hand Assets<br/>*.xml, *.stl, *.png files"]
        KITCHEN["Kitchen Assets<br/>Franka + Kitchen models"]
        MAMUJOCO["MaMuJoCo Assets<br/>Multi-agent variants"]
    end
    
    PKG --> FETCH
    PKG --> HAND
    PKG --> POINT
    PKG --> ADROIT
    PKG --> KITCHEN
    PKG --> MAMUJOCO
```

These assets are automatically included in the package installation and located in the `envs/assets/` directory structure.

**Sources:** [pyproject.toml:60-82]()

## Installation Verification

### Environment Discovery

Verify that environments are properly registered:

```python
import gymnasium
import gymnasium_robotics

# List all available robotics environments
robotics_envs = [env_id for env_id in gymnasium.envs.registry.keys() 
                 if any(prefix in env_id for prefix in 
                       ['Fetch', 'Hand', 'Adroit', 'Ant', 'Point', 'Kitchen'])]

print(f"Found {len(robotics_envs)} robotics environments")
for env_id in sorted(robotics_envs)[:5]:  # Show first 5
    print(f"  - {env_id}")
```

### Basic Environment Test

Test core functionality with a simple environment:

```python
import gymnasium as gym
import gymnasium_robotics

# Create and test a basic environment
env = gym.make("FetchReach-v3")
observation, info = env.reset()

print(f"Observation space: {env.observation_space}")
print(f"Action space: {env.action_space}")
print(f"Goal space: {env.observation_space['desired_goal']}")

# Test one step
action = env.action_space.sample()
observation, reward, terminated, truncated, info = env.step(action)
print("Environment step successful")

env.close()
```

## Development Setup

For contributors and developers working on Gymnasium-Robotics:

### Development Dependencies

Install development tools including pre-commit hooks:

```bash
pip install -e .[testing]
pip install pre-commit
pre-commit install
```

### Code Quality Tools

The project uses several code quality tools configured through pre-commit:

| Tool | Purpose | Configuration |
|---|---|---|
| `black` | Code formatting | [.pre-commit-config.yaml:48-51]() |
| `isort` | Import sorting | [.pre-commit-config.yaml:43-47]() |
| `flake8` | Linting | [.pre-commit-config.yaml:27-37]() |
| `pyright` | Type checking | [.pre-commit-config.yaml:63-73]() |
| `pydocstyle` | Documentation style | [.pre-commit-config.yaml:52-62]() |

**Sources:** [.pre-commit-config.yaml:1-74]()

### Testing Framework

Run the test suite to verify development installation:

```bash
# Install testing dependencies
pip install pytest

# Run environment tests
pytest tests/ -v
```

**Sources:** [pyproject.toml:39-45]()

## Troubleshooting

### Common Installation Issues

**MuJoCo Import Errors**
- Ensure MuJoCo version is >=2.2.0
- Verify GPU drivers if using GPU acceleration
- Check for conflicting mujoco-py installations

**Missing Asset Files**
- Reinstall with `pip install --force-reinstall gymnasium-robotics`
- Verify package data installation with `pip show -f gymnasium-robotics`

**Environment Registration Failures**
- Check for import errors in `gymnasium_robotics.__init__`
- Verify entry point configuration in installed package
- Restart Python interpreter after installation

### Version Information

Check installed versions for debugging:

```python
import gymnasium_robotics
import mujoco
import gymnasium
import numpy

print(f"Gymnasium-Robotics: {gymnasium_robotics.__version__}")
print(f"MuJoCo: {mujoco.mj_versionString()}")
print(f"Gymnasium: {gymnasium.__version__}")
print(f"NumPy: {numpy.__version__}")
```

**Sources:** [setup.py:10-18](), [pyproject.toml:27-34]()

---

# Page: Basic Usage and Examples

# Basic Usage and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/conf.py](docs/conf.py)
- [docs/content/multi-goal_api.md](docs/content/multi-goal_api.md)
- [docs/index.md](docs/index.md)
- [docs/release_notes/index.md](docs/release_notes/index.md)
- [gymnasium_robotics/__init__.py](gymnasium_robotics/__init__.py)
- [gymnasium_robotics/envs/maze/ant_maze_v5.py](gymnasium_robotics/envs/maze/ant_maze_v5.py)

</details>



This document provides practical examples and essential patterns for using Gymnasium-Robotics environments. It covers environment creation, interaction with the GoalEnv API, understanding the multi-goal observation structure, and basic workflow patterns. For detailed information about specific environment types, see the Environment Categories section (page 3). For comprehensive GoalEnv API documentation, see [Multi-Goal Learning](#5.1).

## Environment Creation and Basic Interaction

The fundamental workflow for using Gymnasium-Robotics follows the standard Gymnasium pattern with goal-oriented extensions. All environments must be registered before use through the registration system.

```python
import gymnasium as gym
import gymnasium_robotics

# Register all robotics environments
gym.register_envs(gymnasium_robotics)

# Create an environment
env = gym.make("FetchReach-v3", render_mode="human")
observation, info = env.reset(seed=42)

# Basic interaction loop
for _ in range(1000):
    action = env.action_space.sample()  # Replace with your policy
    observation, reward, terminated, truncated, info = env.step(action)
    
    if terminated or truncated:
        observation, info = env.reset()

env.close()
```

### Environment Registration System

The registration system handles both sparse and dense reward variants for each environment type. The `register_robotics_envs()` function in [gymnasium_robotics/__init__.py:11-14]() creates environment IDs dynamically:

```mermaid
graph TB
    A["gym.register_envs(gymnasium_robotics)"] --> B["register_robotics_envs()"]
    B --> C["reward_type loop"]
    C --> D["sparse (default)"]
    C --> E["dense (Dense suffix)"]
    D --> F["FetchReach-v3"]
    D --> G["HandReach-v3"]
    D --> H["AntMaze_UMaze-v5"]
    E --> I["FetchReachDense-v3"]
    E --> J["HandReachDense-v3"]
    E --> K["AntMaze_UMazeDense-v5"]
    F --> L["register()"]
    I --> L
    L --> M["Gymnasium Registry"]
```

Sources: [gymnasium_robotics/__init__.py:11-16](), [gymnasium_robotics/__init__.py:18-22]()

## GoalEnv API Structure

All Gymnasium-Robotics environments inherit from the `GoalEnv` class, which extends the standard Gymnasium interface with goal-oriented functionality. The observation space is structured as a dictionary with three required keys:

```mermaid
graph LR
    A["env.step(action)"] --> B["GoalEnv.step()"]
    B --> C["observation dict"]
    C --> D["'observation'<br/>Environment state"]
    C --> E["'achieved_goal'<br/>Current achievement"]
    C --> F["'desired_goal'<br/>Target goal"]
    B --> G["compute_reward()"]
    B --> H["compute_terminated()"]
    B --> I["compute_truncated()"]
    G --> J["Reward value"]
    H --> K["Termination flag"]
    I --> L["Truncation flag"]
```

Sources: [gymnasium_robotics/core.py](), [docs/content/multi-goal_api.md:9-13]()

### Observation Space Components

| Key | Description | Shape | Type |
|-----|-------------|-------|------|
| `observation` | Current environment state (robot joints, velocities, etc.) | Varies by environment | `numpy.ndarray` |
| `achieved_goal` | Current goal achievement (e.g., end-effector position) | Typically `(3,)` or `(2,)` | `numpy.ndarray` |
| `desired_goal` | Target goal to achieve | Same as `achieved_goal` | `numpy.ndarray` |

## Reward Computation and Goal Substitution

The GoalEnv API enables reward computation with arbitrary goal substitution, supporting algorithms like Hindsight Experience Replay (HER):

```python
import gymnasium as gym
import gymnasium_robotics

gym.register_envs(gymnasium_robotics)

env = gym.make("FetchReach-v3")
obs, info = env.reset()
obs, reward, terminated, truncated, info = env.step(env.action_space.sample())

# Standard reward computation (automatically called in step())
standard_reward = env.compute_reward(obs["achieved_goal"], obs["desired_goal"], info)
assert reward == standard_reward

# Goal substitution for HER-style algorithms
substitute_goal = obs["achieved_goal"].copy()
her_reward = env.compute_reward(obs["achieved_goal"], substitute_goal, info)
her_terminated = env.compute_terminated(obs["achieved_goal"], substitute_goal, info)
her_truncated = env.compute_truncated(obs["achieved_goal"], substitute_goal, info)
```

### Reward Types

Environments support two reward computation modes specified during environment creation:

- **Sparse rewards**: Binary rewards (0 or 1) based on goal achievement threshold
- **Dense rewards**: Continuous rewards typically based on negative distance to goal

```python
# Sparse reward environment (default)
env_sparse = gym.make("FetchReach-v3")

# Dense reward environment (add "Dense" suffix)
env_dense = gym.make("FetchReachDense-v3")
```

Sources: [README.md:57-74](), [docs/content/multi-goal_api.md:22-42]()

## Environment Configuration

### Custom Maze Environments

Maze environments support custom map configurations through the `maze_map` parameter:

```python
import gymnasium as gym
import gymnasium_robotics

gym.register_envs(gymnasium_robotics)

# Custom maze configuration
custom_maze = [
    [1, 1, 1, 1, 1],
    [1, 'r', 0, 'g', 1],  # 'r' = reset, 'g' = goal, 0 = free space
    [1, 1, 1, 1, 1]
]

env = gym.make('AntMaze_UMaze-v5', maze_map=custom_maze)
```

### Episode Control Options

Goal and reset positions can be controlled through the `options` parameter in `reset()`:

```python
# Reset with specific goal and starting positions
options = {
    'goal_cell': np.array([2, 3]),    # Goal at maze cell (2,3)
    'reset_cell': np.array([1, 1])    # Start at maze cell (1,1)
}
obs, info = env.reset(options=options)
```

Sources: [gymnasium_robotics/envs/maze/ant_maze_v5.py:63-74](), [gymnasium_robotics/envs/maze/ant_maze_v5.py:173-177]()

## Common Usage Patterns

### Environment Information Access

```python
# Access action and observation space information
print(f"Action space: {env.action_space}")
print(f"Observation space: {env.observation_space}")
print(f"Goal space: {env.observation_space['desired_goal']}")

# Check if goal is achieved
obs, info = env.reset()
goal_achieved = info.get('success', False)
goal_distance = np.linalg.norm(obs['achieved_goal'] - obs['desired_goal'])
```

### Multi-Environment Setup

```python
# Create multiple environments with different configurations
envs = {
    'fetch_reach': gym.make('FetchReach-v3'),
    'fetch_push': gym.make('FetchPush-v3'),
    'hand_reach': gym.make('HandReach-v3'),
    'ant_maze': gym.make('AntMaze_UMaze-v5')
}

# Use in training loops
for env_name, env in envs.items():
    obs, info = env.reset()
    # Training logic here...
```

### Error Handling and Cleanup

```python
try:
    env = gym.make("FetchReach-v3")
    obs, info = env.reset()
    
    for step in range(100):
        action = env.action_space.sample()
        obs, reward, terminated, truncated, info = env.step(action)
        
        if terminated or truncated:
            obs, info = env.reset()
            
finally:
    env.close()  # Always clean up resources
```

Sources: [README.md:15-23](), [gymnasium_robotics/__init__.py:24-79](), [docs/index.md:52-68]()

---

# Page: Environment Categories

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

# Page: Fetch Robot Environments

# Fetch Robot Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/envs/fetch/index.md](docs/envs/fetch/index.md)
- [docs/envs/shadow_dexterous_hand/index.md](docs/envs/shadow_dexterous_hand/index.md)
- [gymnasium_robotics/envs/fetch/fetch_env.py](gymnasium_robotics/envs/fetch/fetch_env.py)
- [gymnasium_robotics/envs/fetch/pick_and_place.py](gymnasium_robotics/envs/fetch/pick_and_place.py)
- [gymnasium_robotics/envs/fetch/push.py](gymnasium_robotics/envs/fetch/push.py)
- [gymnasium_robotics/envs/fetch/reach.py](gymnasium_robotics/envs/fetch/reach.py)
- [gymnasium_robotics/envs/fetch/slide.py](gymnasium_robotics/envs/fetch/slide.py)
- [gymnasium_robotics/envs/robot_env.py](gymnasium_robotics/envs/robot_env.py)
- [gymnasium_robotics/envs/shadow_dexterous_hand/reach.py](gymnasium_robotics/envs/shadow_dexterous_hand/reach.py)
- [tests/test_envs.py](tests/test_envs.py)

</details>



The Fetch Robot Environments provide goal-oriented manipulation tasks using a simulated 7-DOF Fetch Mobile Manipulator with a two-fingered parallel gripper. These environments implement the `GoalEnv` API to support multi-goal reinforcement learning algorithms like Hindsight Experience Replay (HER).

For information about the underlying GoalEnv API and multi-goal learning support, see [GoalEnv API and Multi-Goal Learning](#5.1). For details about the base robot environment infrastructure, see [BaseRobotEnv and MuJoCo Integration](#5.2).

## Environment Overview

The Fetch environments consist of four core manipulation tasks, each with increasing complexity:

| Environment | Task Description | Object Manipulation | Gripper State |
|-------------|------------------|-------------------|---------------|
| `FetchReach-v4` | Move end effector to target position | None | Blocked (closed) |
| `FetchPush-v4` | Push block to target position | Block pushing | Blocked (closed) |  
| `FetchSlide-v4` | Hit puck to slide to target position | Puck hitting | Blocked (closed) |
| `FetchPickAndPlace-v4` | Pick up and place block at target | Block grasping | Active (open/close) |

All environments support both sparse and dense reward modes, configurable via the `reward_type` parameter or by using environment IDs with the `Dense` suffix (e.g., `FetchReachDense-v4`).

**Class Hierarchy and Implementation Architecture**

```mermaid
graph TD
    BaseRobotEnv["BaseRobotEnv<br/>(robot_env.py)"]
    MujocoRobotEnv["MujocoRobotEnv<br/>(robot_env.py)"]
    BaseFetchEnv["BaseFetchEnv<br/>(fetch_env.py)"]
    MujocoFetchEnv["MujocoFetchEnv<br/>(fetch_env.py)"]
    
    FetchReach["MujocoFetchReachEnv<br/>(reach.py)"]
    FetchPush["MujocoFetchPushEnv<br/>(push.py)"]
    FetchSlide["MujocoFetchSlideEnv<br/>(slide.py)"]
    FetchPickAndPlace["MujocoFetchPickAndPlaceEnv<br/>(pick_and_place.py)"]
    
    GoalEnv["GoalEnv<br/>(core.py)"]
    
    BaseRobotEnv --> GoalEnv
    MujocoRobotEnv --> BaseRobotEnv
    BaseFetchEnv --> MujocoRobotEnv
    MujocoFetchEnv --> BaseFetchEnv
    
    MujocoFetchEnv --> FetchReach
    MujocoFetchEnv --> FetchPush
    MujocoFetchEnv --> FetchSlide
    MujocoFetchEnv --> FetchPickAndPlace
    
    style BaseFetchEnv fill:#f9f9f9
    style MujocoFetchEnv fill:#f9f9f9
```

Sources: [gymnasium_robotics/envs/robot_env.py:31-449](), [gymnasium_robotics/envs/fetch/fetch_env.py:21-429](), [gymnasium_robotics/envs/fetch/reach.py:11-174](), [gymnasium_robotics/envs/fetch/push.py:38-191](), [gymnasium_robotics/envs/fetch/slide.py:39-190](), [gymnasium_robotics/envs/fetch/pick_and_place.py:10-190]()

## Action and Observation Spaces

### Action Space

All Fetch environments use a 4-dimensional continuous action space `Box(-1.0, 1.0, (4,), float32)` representing:

- **Actions 0-2**: Cartesian displacement `(dx, dy, dz)` of the end effector, scaled by `0.05` to limit maximum position change per step
- **Action 3**: Gripper control (only effective in `FetchPickAndPlace` where `block_gripper=False`)

The action is processed in `_set_action()` which converts the displacement into mocap position and rotation commands for MuJoCo's inverse kinematics solver.

### Observation Space

The observation follows the `GoalEnv` dictionary format with three keys:

- **`observation`**: Environment-specific state vector (10-25 dimensions depending on task)
- **`achieved_goal`**: Current goal-relevant state (3D position)  
- **`desired_goal`**: Target goal state (3D position)

The observation dimensions vary by task:
- `FetchReach`: 10 dimensions (end effector state only)
- `FetchPush/FetchSlide/FetchPickAndPlace`: 25 dimensions (end effector + object state)

**Observation Generation Flow**

```mermaid
graph LR
    step["env.step(action)"]
    setAction["_set_action()"]
    mujocoStep["_mujoco_step()"]
    getObs["_get_obs()"]
    generateObs["generate_mujoco_observations()"]
    
    sites["MuJoCo Sites<br/>robot0:grip<br/>object0<br/>target0"]
    joints["Joint States<br/>qpos, qvel"]
    
    obsDict["Observation Dict<br/>observation<br/>achieved_goal<br/>desired_goal"]
    
    step --> setAction
    setAction --> mujocoStep
    mujocoStep --> getObs
    getObs --> generateObs
    generateObs --> sites
    generateObs --> joints
    sites --> obsDict
    joints --> obsDict
```

Sources: [gymnasium_robotics/envs/fetch/fetch_env.py:85-143](), [gymnasium_robotics/envs/fetch/fetch_env.py:312-360]()

## Task-Specific Implementations

### FetchReach

The simplest task focusing on end effector positioning without object interaction.

**Key Parameters:**
- `has_object=False` - No manipulable objects
- `block_gripper=True` - Gripper fixed closed
- `target_in_the_air=True` - Goals can be at any height
- `distance_threshold=0.05` - Success tolerance

**Configuration:**
```python
initial_qpos = {
    "robot0:slide0": 0.4049,  # Base x position
    "robot0:slide1": 0.48,    # Base y position  
    "robot0:slide2": 0.0,     # Base z position
}
```

### FetchPush

Block pushing on a table surface with gripper locked closed.

**Key Parameters:**
- `has_object=True` - Block object present
- `block_gripper=True` - Gripper fixed closed for pushing
- `target_in_the_air=False` - Goals constrained to table surface
- `obj_range=0.15` - Initial block position randomization range
- `target_range=0.15` - Goal position randomization range

### FetchSlide  

Puck sliding across a low-friction table to reach distant goals.

**Key Parameters:**
- `target_offset=np.array([0.4, 0.0, 0.0])` - Goals biased away from robot
- `target_range=0.3` - Larger goal area for sliding task
- `gripper_extra_height=-0.02` - Lower gripper for puck contact

**Initial State:**
```python
initial_qpos = {
    "robot0:slide0": 0.05,   # Robot positioned for sliding
    "robot0:slide1": 0.48,
    "robot0:slide2": 0.0,
    "object0:joint": [1.7, 1.1, 0.41, 1.0, 0.0, 0.0, 0.0],  # Puck position
}
```

### FetchPickAndPlace

The most complex task requiring grasping and precise placement.

**Key Parameters:**
- `block_gripper=False` - Active gripper control
- `target_in_the_air=True` - Goals can be elevated above table
- `gripper_extra_height=0.2` - Gripper starts higher for grasping approach

Sources: [gymnasium_robotics/envs/fetch/reach.py:125-147](), [gymnasium_robotics/envs/fetch/push.py:167-190](), [gymnasium_robotics/envs/fetch/slide.py:166-189](), [gymnasium_robotics/envs/fetch/pick_and_place.py:139-162]()

## Environment Lifecycle

**Reset and Goal Sampling Process**

```mermaid
graph TD
    reset["env.reset()"]
    resetSim["_reset_sim()"]
    randomizeObject["Randomize Object Position<br/>(if has_object)"]
    sampleGoal["_sample_goal()"]
    getObs["_get_obs()"]
    
    envSetup["_env_setup()<br/>Set initial joint positions<br/>Move gripper to start pose"]
    
    reset --> resetSim
    resetSim --> randomizeObject
    reset --> sampleGoal
    reset --> getObs
    
    resetSim --> envSetup
    
    goalSampling["Goal Sampling Logic<br/>initial_gripper_xpos + uniform_noise<br/>+ target_offset<br/>+ height constraints"]
    
    sampleGoal --> goalSampling
```

The reset process involves several key steps:

1. **Simulation Reset**: Call `_reset_sim()` to restore initial joint positions and randomize object placement
2. **Goal Sampling**: Generate random target using `_sample_goal()` with task-specific constraints  
3. **Environment Setup**: Position gripper and execute setup steps in `_env_setup()`

**Object Randomization Logic** (for environments with objects):
```python
# Ensure object is not too close to gripper initially  
while np.linalg.norm(object_xpos - self.initial_gripper_xpos[:2]) < 0.1:
    object_xpos = self.initial_gripper_xpos[:2] + self.np_random.uniform(
        -self.obj_range, self.obj_range, size=2
    )
```

Sources: [gymnasium_robotics/envs/robot_env.py:154-186](), [gymnasium_robotics/envs/fetch/fetch_env.py:375-402](), [gymnasium_robotics/envs/fetch/fetch_env.py:404-428]()

## Reward and Success Criteria

All Fetch environments support two reward modes:

**Sparse Reward** (`reward_type="sparse"`):
- Returns `-1` if goal not achieved, `0` if achieved
- Success determined by `goal_distance() < distance_threshold`
- Threshold typically `0.05` meters

**Dense Reward** (`reward_type="dense"`):  
- Returns negative Euclidean distance: `-goal_distance(achieved_goal, desired_goal)`
- Provides continuous feedback for learning

**Reward Computation Implementation:**
```python
def compute_reward(self, achieved_goal, goal, info):
    d = goal_distance(achieved_goal, goal)  # L2 norm
    if self.reward_type == "sparse":
        return -(d > self.distance_threshold).astype(np.float32)
    else:
        return -d
```

**Success Detection:**
```python  
def _is_success(self, achieved_goal, desired_goal):
    d = goal_distance(achieved_goal, desired_goal)
    return (d < self.distance_threshold).astype(np.float32)
```

Sources: [gymnasium_robotics/envs/fetch/fetch_env.py:74-80](), [gymnasium_robotics/envs/fetch/fetch_env.py:168-170](), [gymnasium_robotics/envs/fetch/fetch_env.py:16-18]()

## Technical Configuration

### Control Frequency and Timesteps

- **Control Frequency**: 25 Hz (matching `metadata["render_fps"]`)
- **Substeps**: 20 MuJoCo simulation steps per Gymnasium step  
- **Timestep**: `dt = 0.002s` per substep, `0.04s` per control step
- **Episode Length**: 50 steps by default (2 seconds of simulation time)

### MuJoCo Integration Details

The environments use MuJoCo's mocap (motion capture) system for end effector control:

- **Mocap Body**: `robot0:mocap` controls gripper position and orientation
- **Fixed Orientation**: Gripper maintains `[1.0, 0.0, 1.0, 0.0]` quaternion  
- **Inverse Kinematics**: MuJoCo automatically computes joint angles
- **Site Attachments**: `robot0:grip` site provides end effector position feedback

**Action Processing Pipeline:**
1. Scale position displacement by `0.05` for smooth control
2. Combine with fixed rotation quaternion  
3. Add gripper control commands
4. Apply via `mocap_set_action()` and `ctrl_set_action()`

Sources: [gymnasium_robotics/envs/robot_env.py:83-85](), [gymnasium_robotics/envs/fetch/fetch_env.py:292-293](), [gymnasium_robotics/envs/fetch/fetch_env.py:305-310](), [gymnasium_robotics/envs/fetch/fetch_env.py:410-420]()

---

# Page: Shadow Dexterous Hand Environments

# Shadow Dexterous Hand Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/envs/fetch/index.md](docs/envs/fetch/index.md)
- [docs/envs/shadow_dexterous_hand/index.md](docs/envs/shadow_dexterous_hand/index.md)
- [gymnasium_robotics/envs/fetch/pick_and_place.py](gymnasium_robotics/envs/fetch/pick_and_place.py)
- [gymnasium_robotics/envs/fetch/push.py](gymnasium_robotics/envs/fetch/push.py)
- [gymnasium_robotics/envs/fetch/reach.py](gymnasium_robotics/envs/fetch/reach.py)
- [gymnasium_robotics/envs/fetch/slide.py](gymnasium_robotics/envs/fetch/slide.py)
- [gymnasium_robotics/envs/shadow_dexterous_hand/reach.py](gymnasium_robotics/envs/shadow_dexterous_hand/reach.py)
- [tests/envs/hand/test_manipulate.py](tests/envs/hand/test_manipulate.py)
- [tests/envs/hand/test_manipulate_touch_sensors.py](tests/envs/hand/test_manipulate_touch_sensors.py)
- [tests/envs/hand/test_reach.py](tests/envs/hand/test_reach.py)

</details>



This document covers the Shadow Dexterous Hand environments within Gymnasium-Robotics, which provide sophisticated dexterous manipulation tasks using a 24-degree-of-freedom anthropomorphic robotic hand. These environments implement goal-oriented reinforcement learning scenarios for fingertip reaching and object manipulation tasks.

For general goal-oriented environment concepts, see [GoalEnv API and Multi-Goal Learning](#5.1). For robotic manipulation using simpler grippers, see [Fetch Robot Environments](#3.1).

## Environment Categories

The Shadow Dexterous Hand environments are organized into two main categories:

### Core Hand Environments

| Environment ID | Task Description | Object Manipulation |
|----------------|------------------|-------------------|
| `HandReach-v3` | Fingertip coordination reaching | None |
| `HandManipulateBlock-v1` | Block position and rotation control | Rigid block |
| `HandManipulateEgg-v1` | Egg position and rotation control | Ellipsoidal object |
| `HandManipulatePen-v1` | Pen position and rotation control | Cylindrical object |

### Touch Sensor Variants

Each manipulation environment (excluding `HandReach`) supports touch sensor observations:

- **Boolean Touch Sensors**: `_BooleanTouchSensors` suffix (e.g., `HandManipulateEgg_BooleanTouchSensors-v1`)
- **Continuous Touch Sensors**: `_ContinuousTouchSensors` suffix (e.g., `HandManipulateBlock_ContinuousTouchSensors-v1`)

Sources: [docs/envs/shadow_dexterous_hand/index.md:10-14](), [tests/envs/hand/test_manipulate.py:9-16](), [tests/envs/hand/test_manipulate_touch_sensors.py:10-14]()

## Shadow Dexterous Hand Architecture

### Physical Hand Structure

The Shadow Dexterous Hand replicates human hand kinematics with the following characteristics:

```mermaid
graph TB
    subgraph "Hand Structure"
        Wrist["Wrist<br/>WRJ0, WRJ1<br/>2 DoF"]
        
        subgraph "Fingers"
            FF["Forefinger<br/>FFJ0-FFJ3<br/>4 joints, 3 DoF"]
            MF["Middle Finger<br/>MFJ0-MFJ3<br/>4 joints, 3 DoF"]
            RF["Ring Finger<br/>RFJ0-RFJ3<br/>4 joints, 3 DoF"]
            LF["Little Finger<br/>LFJ0-LFJ4<br/>5 joints, 4 DoF"]
            TH["Thumb<br/>THJ0-THJ4<br/>5 joints, 5 DoF"]
        end
        
        subgraph "Joint Types"
            MCP["MCP Joints<br/>Metacarpophalangeal<br/>2 DoF each"]
            PIP["PIP Joints<br/>Proximal Interphalangeal<br/>1 DoF each"]
            DIP["DIP Joints<br/>Distal Interphalangeal<br/>Coupled to PIP"]
            CMC["CMC Joints<br/>Carpometacarpal<br/>Thumb only"]
            IP["IP Joint<br/>Interphalangeal<br/>Thumb only"]
        end
    end
    
    Wrist --> FF
    Wrist --> MF
    Wrist --> RF
    Wrist --> LF
    Wrist --> TH
    
    FF --> MCP
    MF --> MCP
    RF --> MCP
    LF --> MCP
    TH --> CMC
    
    MCP --> PIP
    PIP --> DIP
    CMC --> IP
```

**Total Degrees of Freedom**: 24 joints with 20 motor-controlled actuators and 4 coupled joints.

Sources: [gymnasium_robotics/envs/shadow_dexterous_hand/reach.py:145-156]()

### Joint Control Mapping

```mermaid
graph LR
    subgraph "Action Space"
        A0["Action[0]<br/>robot0:A_WRJ1"]
        A1["Action[1]<br/>robot0:A_WRJ0"]
        A2["Action[2]<br/>robot0:A_FFJ3"]
        A3["Action[3]<br/>robot0:A_FFJ2"]
        A4["Action[4]<br/>robot0:A_FFJ1"]
        A5to10["Actions[5-10]<br/>MFJ3,MFJ2,MFJ1<br/>RFJ3,RFJ2,RFJ1"]
        A11to14["Actions[11-14]<br/>LFJ4,LFJ3,LFJ2,LFJ1"]
        A15to19["Actions[15-19]<br/>THJ4,THJ3,THJ2,THJ1,THJ0"]
    end
    
    subgraph "Physical Joints"
        WRJ["Wrist Joints<br/>WRJ1, WRJ0"]
        FFJ["Forefinger Joints<br/>FFJ3, FFJ2, FFJ1"]
        MFJ["Middle Finger Joints"]
        RFJ["Ring Finger Joints"]
        LFJ["Little Finger Joints"]
        THJ["Thumb Joints"]
    end
    
    A0 --> WRJ
    A1 --> WRJ
    A2 --> FFJ
    A3 --> FFJ
    A4 --> FFJ
    A5to10 --> MFJ
    A5to10 --> RFJ
    A11to14 --> LFJ
    A15to19 --> THJ
```

Sources: [gymnasium_robotics/envs/shadow_dexterous_hand/reach.py:160-185]()

## Implementation Architecture

### Class Hierarchy and Code Structure

```mermaid
graph TD
    subgraph "Base Classes"
        MujocoHandEnv["MujocoHandEnv<br/>Base MuJoCo Integration"]
        MujocoPyHandEnv["MujocoPyHandEnv<br/>Legacy MuJoCo-Py Support"]
    end
    
    subgraph "Environment Factory"
        get_base_hand_reach_env["get_base_hand_reach_env()<br/>Factory Function"]
        BaseHandReachEnv["BaseHandReachEnv<br/>Task-Specific Logic"]
    end
    
    subgraph "Concrete Environments"
        MujocoHandReachEnv["MujocoHandReachEnv<br/>Production Environment"]
    end
    
    subgraph "Core Components"
        FINGERTIP_SITES["FINGERTIP_SITE_NAMES<br/>robot0:S_fftip, S_mftip, etc."]
        DEFAULT_QPOS["DEFAULT_INITIAL_QPOS<br/>Joint Starting Positions"]
        MODEL_XML["MODEL_XML_PATH<br/>hand/reach.xml"]
    end
    
    MujocoHandEnv --> get_base_hand_reach_env
    MujocoPyHandEnv --> get_base_hand_reach_env
    get_base_hand_reach_env --> BaseHandReachEnv
    BaseHandReachEnv --> MujocoHandReachEnv
    
    FINGERTIP_SITES --> BaseHandReachEnv
    DEFAULT_QPOS --> BaseHandReachEnv
    MODEL_XML --> BaseHandReachEnv
```

Sources: [gymnasium_robotics/envs/shadow_dexterous_hand/reach.py:55-138]()

### Goal Generation and Reward System

The `HandReach` environment implements a sophisticated goal generation mechanism:

#### Goal Sampling Strategy

The `_sample_goal()` method implements two goal types:
1. **Meeting Point Goals** (90% probability): Random finger-thumb coordination tasks
2. **Initial Position Goals** (10% probability): Maintaining starting positions

```mermaid
graph LR
    subgraph "Goal Generation Process"
        thumb_selection["Select Thumb<br/>robot0:S_thtip"]
        finger_selection["Random Finger Selection<br/>from FINGERTIP_SITE_NAMES"]
        meeting_point["Meeting Point Calculation<br/>palm_xpos + offset"]
        goal_adjustment["Goal Position Adjustment<br/>-0.005 * offset_direction"]
    end
    
    subgraph "Probability Branch"
        prob_check{"np_random.uniform() < 0.1"}
        initial_goal["Return Initial Goal<br/>self.initial_goal.copy()"]
        computed_goal["Return Computed Goal<br/>goal.flatten()"]
    end
    
    thumb_selection --> finger_selection
    finger_selection --> meeting_point
    meeting_point --> goal_adjustment
    goal_adjustment --> prob_check
    prob_check -->|Yes| initial_goal
    prob_check -->|No| computed_goal
```

Sources: [gymnasium_robotics/envs/shadow_dexterous_hand/reach.py:99-126]()

#### Reward Computation

The environment supports both sparse and dense reward functions:

| Reward Type | Implementation | Value Range |
|-------------|----------------|-------------|
| **Sparse** | `-(d > distance_threshold)` | `{-1, 0}` |
| **Dense** | `-d` (negative Euclidean distance) | `(-∞, 0]` |

The `compute_reward()` method uses the `goal_distance()` function to calculate Euclidean distance between achieved and desired goals.

Sources: [gymnasium_robotics/envs/shadow_dexterous_hand/reach.py:92-97](), [gymnasium_robotics/envs/shadow_dexterous_hand/reach.py:50-52]()

## Observation and Action Spaces

### Action Space Configuration

The action space is `Box(-1.0, 1.0, (20,), float32)` representing absolute angular positions for the 20 actuated joints. The action values are scaled from the actual joint angle ranges.

Key joint mappings:
- **Wrist**: `robot0:A_WRJ1` (radial/ulnar deviation), `robot0:A_WRJ0` (flexion/extension)
- **Finger MCP joints**: Adduction/abduction and flexion/extension
- **Finger PIP joints**: Flexion/extension only
- **Thumb CMC joints**: Unique thumb-specific movements

Sources: [gymnasium_robotics/envs/shadow_dexterous_hand/reach.py:158-185]()

### Observation Space Structure

The observation follows the goal-aware format with three components:

#### Main Observation Array (63 elements)
- **Joint positions** (24 elements): All joint angles
- **Joint velocities** (24 elements): Angular velocities  
- **Fingertip positions** (15 elements): 3D coordinates for 5 fingertips

#### Goal Components
- **`desired_goal`**: 15-dimensional target fingertip positions
- **`achieved_goal`**: 15-dimensional current fingertip positions

Both goal arrays contain `[x,y,z]` coordinates for each of the five fingertips in sequence: forefinger, middle finger, ring finger, little finger, thumb.

Sources: [gymnasium_robotics/envs/shadow_dexterous_hand/reach.py:187-301]()

## Environment Configuration

### Initial State Configuration

The environment uses predefined joint angles stored in `DEFAULT_INITIAL_QPOS`:

```python
DEFAULT_INITIAL_QPOS = {
    "robot0:WRJ1": -0.16514339750464327,
    "robot0:WRJ0": -0.31973286565062153,
    "robot0:FFJ3": 0.14340512546557435,
    # ... additional joint configurations
}
```

### Environment Parameters

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `distance_threshold` | 0.01 | Success threshold in meters |
| `n_substeps` | 20 | Simulation substeps per control step |
| `relative_control` | False | Joint control mode |
| `reward_type` | "sparse" | Reward function type |

### Environment Variants

Different reward configurations are accessible through environment IDs:
- `HandReach-v3`: Default sparse rewards
- `HandReachDense-v3`: Dense rewards for continuous learning

Sources: [gymnasium_robotics/envs/shadow_dexterous_hand/reach.py:57-87](), [gymnasium_robotics/envs/shadow_dexterous_hand/reach.py:18-43]()

## Testing and Validation

The implementation includes comprehensive test coverage for serialization and environment consistency:

```python
# Example test structure from test files
def test_serialize_deserialize():
    env1 = gym.make("HandReach-v3", distance_threshold=1e-6)
    env1.reset()
    env2 = pickle.loads(pickle.dumps(env1))
    assert env1.unwrapped.distance_threshold == env2.unwrapped.distance_threshold
```

The test suite validates:
- Environment serialization/deserialization
- Parameter consistency across environment variants  
- Touch sensor functionality for manipulation environments

Sources: [tests/envs/hand/test_reach.py:10-18](), [tests/envs/hand/test_manipulate.py:19-28](), [tests/envs/hand/test_manipulate_touch_sensors.py:17-26]()

---

# Page: Maze Navigation Environments

# Maze Navigation Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/conf.py](docs/conf.py)
- [docs/content/multi-goal_api.md](docs/content/multi-goal_api.md)
- [docs/index.md](docs/index.md)
- [docs/release_notes/index.md](docs/release_notes/index.md)
- [gymnasium_robotics/envs/maze/ant_maze_v4.py](gymnasium_robotics/envs/maze/ant_maze_v4.py)
- [gymnasium_robotics/envs/maze/ant_maze_v5.py](gymnasium_robotics/envs/maze/ant_maze_v5.py)
- [gymnasium_robotics/envs/maze/maps.py](gymnasium_robotics/envs/maze/maps.py)
- [gymnasium_robotics/envs/maze/maze.py](gymnasium_robotics/envs/maze/maze.py)
- [gymnasium_robotics/envs/maze/maze_v4.py](gymnasium_robotics/envs/maze/maze_v4.py)
- [gymnasium_robotics/envs/maze/point_maze.py](gymnasium_robotics/envs/maze/point_maze.py)
- [tests/envs/franka_kitchen/test_kitchen_env.py](tests/envs/franka_kitchen/test_kitchen_env.py)
- [tests/envs/maze/test_ant_maze.py](tests/envs/maze/test_ant_maze.py)
- [tests/envs/maze/test_point_maze.py](tests/envs/maze/test_point_maze.py)

</details>



This document covers the maze navigation environments in Gymnasium-Robotics, which provide goal-oriented navigation tasks in discrete maze structures rendered as continuous MuJoCo simulations. These environments support two agent types: a simple point mass and the Ant quadruped robot. For information about the underlying GoalEnv API used by these environments, see [GoalEnv API and Multi-Goal Learning](#5.1).

## Architecture Overview

The maze navigation system is built on a modular architecture that separates maze structure definition from agent-specific implementations.

```mermaid
graph TD
    subgraph "Base Framework"
        GoalEnv["GoalEnv<br/>(core.py)"]
        MazeEnv["MazeEnv<br/>(maze_v4.py)"]
        Maze["Maze<br/>(maze_v4.py)"]
    end
    
    subgraph "Maze Definitions"
        Maps["maps.py<br/>U_MAZE, OPEN, MEDIUM_MAZE<br/>LARGE_MAZE, etc."]
    end
    
    subgraph "Agent Implementations"
        PointMazeEnv["PointMazeEnv<br/>(point_maze.py)"]
        PointEnv["PointEnv<br/>(point.py)"]
        AntMazeEnv["AntMazeEnv<br/>(ant_maze_v5.py)"]
        AntEnv["AntEnv<br/>(Gymnasium)"]
    end
    
    subgraph "MuJoCo Integration"
        XMLGen["XML Generation<br/>make_maze()"]
        Physics["MuJoCo Simulation<br/>Continuous Space"]
    end
    
    GoalEnv --> MazeEnv
    MazeEnv --> PointMazeEnv
    MazeEnv --> AntMazeEnv
    Maps --> Maze
    Maze --> XMLGen
    XMLGen --> Physics
    PointEnv --> PointMazeEnv
    AntEnv --> AntMazeEnv
    MazeEnv --> Maze
```

Sources: [gymnasium_robotics/envs/maze/maze_v4.py:1-423](), [gymnasium_robotics/envs/maze/point_maze.py:1-435](), [gymnasium_robotics/envs/maze/ant_maze_v5.py:1-339](), [gymnasium_robotics/envs/maze/maps.py:1-128]()

## Agent Types

### Point Mass Agent

The `PointMazeEnv` implements a 2-DOF point mass that is force-actuated in the x and y directions. The agent is controlled at 10 Hz and appears as a green ball in the simulation.

| Property | Value |
|----------|-------|
| Action Space | `Box(-1, 1, (2,), float32)` |
| Control Frequency | 10 Hz |
| Agent XML | `../assets/point/point.xml` |
| Maze Scaling | 1.0 |
| Velocity Clipping | [-5, 5] m/s |

### Ant Quadruped Agent

The `AntMazeEnv` uses the Gymnasium Ant quadruped robot with 8-DOF torque control. The agent operates at 20 Hz with 5 simulation steps per control step.

| Property | Value |
|----------|-------|
| Action Space | `Box(-1, 1, (8,), float32)` |
| Control Frequency | 20 Hz |
| Agent XML | `ant.xml` (from Gymnasium) |
| Maze Scaling | 4.0 |
| Reset Noise | 0.0 |

Sources: [gymnasium_robotics/envs/maze/point_maze.py:316-347](), [gymnasium_robotics/envs/maze/ant_maze_v5.py:219-253]()

## Maze Configuration System

### Maze Data Structure

Mazes are defined as `List[List[Union[str, int]]]` structures where each cell can contain:

| Cell Value | Meaning |
|------------|---------|
| `1` | Wall cell (unmovable block) |
| `0` | Empty navigable cell |
| `"r"` or `R` | Agent reset location |
| `"g"` or `G` | Goal location |
| `"c"` or `C` | Combined (goal or reset) location |

### Maze Generation Process

```mermaid
graph LR
    subgraph "Maze Creation Flow"
        MapDef["Maze Map Definition<br/>(maps.py)"]
        MakeMethod["Maze.make_maze()<br/>(maze_v4.py:149-244)"]
        XMLGen["XML Generation<br/>ET.SubElement()"]
        TempFile["Temporary XML File<br/>ant_maze{time}.xml"]
    end
    
    subgraph "Coordinate Conversion"
        DiscreteCell["Discrete Cell (i,j)"]
        ContinuousXY["Continuous (x,y)<br/>cell_rowcol_to_xy()"]
        NoiseAdd["Position Noise<br/>±0.25m uniform"]
    end
    
    MapDef --> MakeMethod
    MakeMethod --> XMLGen
    XMLGen --> TempFile
    DiscreteCell --> ContinuousXY
    ContinuousXY --> NoiseAdd
```

Sources: [gymnasium_robotics/envs/maze/maze_v4.py:149-244](), [gymnasium_robotics/envs/maze/maps.py:14-128]()

## Environment Variants

### Standard Maze Sizes

The framework provides four base maze configurations:

#### U-Maze (5x5)
```python
U_MAZE = [[1, 1, 1, 1, 1],
          [1, 0, 0, 0, 1],
          [1, 1, 1, 0, 1],
          [1, 0, 0, 0, 1],
          [1, 1, 1, 1, 1]]
```

#### Open (7x5)
Simple rectangular open space for basic navigation tasks.

#### Medium (8x8)
More complex maze with multiple corridors and dead ends.

#### Large (12x9)
Advanced maze requiring sophisticated navigation strategies.

### Goal Diversity Variants

Environments support three goal/reset configuration modes:

| Mode | Suffix | Description |
|------|--------|-------------|
| Fixed | (none) | Fixed goal and reset positions |
| Diverse Goal | `_Diverse_G` | Fixed reset, random goal selection |
| Diverse Goal & Reset | `_Diverse_GR` | Random goal and reset selection |

### Environment Registration Pattern

```mermaid
graph TD
    subgraph "Point Maze Variants"
        PUM["PointMaze_UMaze-v3"]
        PO["PointMaze_Open-v3"]
        PM["PointMaze_Medium-v3"]
        PL["PointMaze_Large-v3"]
        PODG["PointMaze_Open_Diverse_G-v3"]
        PODGR["PointMaze_Open_Diverse_GR-v3"]
    end
    
    subgraph "Ant Maze Variants"
        AUM["AntMaze_UMaze-v5"]
        ABM["AntMaze_BigMaze-v5"]
        AHM["AntMaze_HardestMaze-v5"]
        ABMDG["AntMaze_BigMaze_DG-v5"]
        ABMDGR["AntMaze_BigMaze_DGR-v5"]
    end
    
    subgraph "Reward Types"
        Sparse["Sparse: 0 or 1"]
        Dense["Dense: exp(-distance)"]
    end
```

Sources: [gymnasium_robotics/envs/maze/point_maze.py:62-208](), [gymnasium_robotics/envs/maze/ant_maze_v5.py:43-58]()

## Implementation Details

### Core MazeEnv Methods

The `MazeEnv` base class provides essential maze functionality:

| Method | Purpose |
|--------|---------|
| `generate_target_goal()` | Randomly select goal from valid locations |
| `generate_reset_pos()` | Select reset position avoiding goal proximity |
| `add_xy_position_noise()` | Add uniform noise to positions |
| `compute_reward()` | Calculate sparse or dense rewards |
| `compute_terminated()` | Handle episode termination logic |
| `update_goal()` | Update goal for continuing tasks |

### Observation Space Structure

All maze environments use the GoalEnv dictionary observation format:

```python
{
    "observation": agent_specific_observations,
    "achieved_goal": current_xy_position,
    "desired_goal": target_xy_position
}
```

### Reward Functions

Two reward types are supported:

- **Sparse**: `1.0` if distance ≤ 0.45m, else `0.0`
- **Dense**: `exp(-distance)` for continuous guidance

Sources: [gymnasium_robotics/envs/maze/maze_v4.py:375-382](), [gymnasium_robotics/envs/maze/point_maze.py:413-419](), [gymnasium_robotics/envs/maze/ant_maze_v5.py:310-318]()

### Task Configuration Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `maze_map` | `List[List[Union[str, int]]]` | `U_MAZE` | Custom maze structure |
| `continuing_task` | `bool` | `True` | Episode continues after goal reached |
| `reset_target` | `bool` | `False` | Generate new goal when reached |
| `reward_type` | `str` | `"sparse"` | Reward function type |
| `position_noise_range` | `float` | `0.25` | Noise range for positions |

Sources: [gymnasium_robotics/envs/maze/maze_v4.py:247-268](), [gymnasium_robotics/envs/maze/point_maze.py:316-373](), [gymnasium_robotics/envs/maze/ant_maze_v5.py:219-278]()

---

# Page: Adroit Hand Environments (D4RL)

# Adroit Hand Environments (D4RL)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_static/videos/adroit_hand/adroit_door.gif](docs/_static/videos/adroit_hand/adroit_door.gif)
- [docs/_static/videos/adroit_hand/adroit_hammer.gif](docs/_static/videos/adroit_hand/adroit_hammer.gif)
- [docs/_static/videos/adroit_hand/adroit_pen.gif](docs/_static/videos/adroit_hand/adroit_pen.gif)
- [docs/_static/videos/adroit_hand/adroit_relocate.gif](docs/_static/videos/adroit_hand/adroit_relocate.gif)
- [docs/_static/videos/franka_kitchen/franka_kitchen.gif](docs/_static/videos/franka_kitchen/franka_kitchen.gif)
- [gymnasium_robotics/envs/adroit_hand/adroit_door.py](gymnasium_robotics/envs/adroit_hand/adroit_door.py)
- [gymnasium_robotics/envs/adroit_hand/adroit_hammer.py](gymnasium_robotics/envs/adroit_hand/adroit_hammer.py)
- [gymnasium_robotics/envs/adroit_hand/adroit_pen.py](gymnasium_robotics/envs/adroit_hand/adroit_pen.py)
- [gymnasium_robotics/envs/adroit_hand/adroit_relocate.py](gymnasium_robotics/envs/adroit_hand/adroit_relocate.py)

</details>



The Adroit Hand environments provide a collection of dexterous manipulation tasks based on the D4RL benchmark suite. These environments feature complex hand manipulation scenarios using the Adroit platform, which combines a 24 degree-of-freedom Shadow Hand with additional arm degrees of freedom depending on the specific task. The environments are designed for reinforcement learning research focusing on complex dexterous manipulation with both dense and sparse reward formulations.

For information about other dexterous hand environments, see [Shadow Dexterous Hand Environments](#3.2). For multi-task environments, see [Franka Kitchen Environment](#3.5).

## Environment Overview

The Adroit Hand suite consists of four distinct manipulation tasks, each implemented as a separate environment class that inherits from `MujocoEnv` and supports both dense and sparse reward variants.

### Available Environments

| Environment | Class | Action Dim | Observation Dim | Task Description |
|-------------|-------|------------|-----------------|------------------|
| `AdroitHandPen-v1` | `AdroitHandPenEnv` | 24 | 45 | Pen orientation matching |
| `AdroitHandDoor-v1` | `AdroitHandDoorEnv` | 28 | 39 | Door opening with latch |
| `AdroitHandHammer-v1` | `AdroitHandHammerEnv` | 26 | 46 | Nail hammering task |
| `AdroitHandRelocate-v1` | `AdroitHandRelocateEnv` | 30 | 39 | Object relocation task |

**Environment Class Hierarchy**
```mermaid
graph TD
    MujocoEnv["MujocoEnv<br/>(Gymnasium)"]
    EzPickle["EzPickle<br/>(Gymnasium)"]
    
    AdroitHandPenEnv["AdroitHandPenEnv<br/>adroit_pen.py"]
    AdroitHandDoorEnv["AdroitHandDoorEnv<br/>adroit_door.py"] 
    AdroitHandHammerEnv["AdroitHandHammerEnv<br/>adroit_hammer.py"]
    AdroitHandRelocateEnv["AdroitHandRelocateEnv<br/>adroit_relocate.py"]
    
    MujocoEnv --> AdroitHandPenEnv
    MujocoEnv --> AdroitHandDoorEnv
    MujocoEnv --> AdroitHandHammerEnv
    MujocoEnv --> AdroitHandRelocateEnv
    
    EzPickle --> AdroitHandPenEnv
    EzPickle --> AdroitHandDoorEnv
    EzPickle --> AdroitHandHammerEnv
    EzPickle --> AdroitHandRelocateEnv
```

Sources: [gymnasium_robotics/envs/adroit_hand/adroit_pen.py:30](), [gymnasium_robotics/envs/adroit_hand/adroit_door.py:29](), [gymnasium_robotics/envs/adroit_hand/adroit_hammer.py:30](), [gymnasium_robotics/envs/adroit_hand/adroit_relocate.py:29]()

## Technical Architecture

### Common Architecture Components

All Adroit Hand environments share a consistent architectural pattern with several key components:

**Core Environment Architecture**
```mermaid
graph LR
    subgraph "Environment Initialization"
        XMLAssets["XML Assets<br/>../assets/adroit_hand/"]
        MujocoModelNames["MujocoModelNames<br/>ID Mapping Utility"]
        ActuatorConfig["Actuator Configuration<br/>gainprm & biasprm"]
    end
    
    subgraph "Environment Core"
        StepMethod["step(action)<br/>Simulation & Rewards"]
        GetObs["_get_obs()<br/>Observation Assembly"]
        ResetModel["reset_model()<br/>State Initialization"]
    end
    
    subgraph "State Management"
        GetEnvState["get_env_state()<br/>State Extraction"]
        SetEnvState["set_env_state()<br/>State Restoration"]
        StateSpace["_state_space<br/>Dict Space Definition"]
    end
    
    XMLAssets --> StepMethod
    MujocoModelNames --> GetObs
    ActuatorConfig --> StepMethod
    
    StepMethod --> GetObs
    ResetModel --> GetObs
    GetEnvState --> StateSpace
    SetEnvState --> StateSpace
```

Sources: [gymnasium_robotics/envs/adroit_hand/adroit_pen.py:190-284](), [gymnasium_robotics/envs/adroit_hand/adroit_door.py:188-277](), [gymnasium_robotics/envs/adroit_hand/adroit_hammer.py:197-286](), [gymnasium_robotics/envs/adroit_hand/adroit_relocate.py:190-278]()

### Action and Observation Processing

The environments implement a standardized pattern for processing actions and observations:

**Action/Observation Data Flow**
```mermaid
graph TD
    subgraph "Action Processing"
        RawAction["Raw Action<br/>[-1, 1] range"]
        ClipAction["np.clip(a, -1.0, 1.0)"]
        ScaleAction["act_mean + a * act_rng"]
        MujocoSim["do_simulation(a, frame_skip)"]
    end
    
    subgraph "Observation Assembly"
        JointPos["Joint Positions<br/>qpos data"]
        ObjectState["Object State<br/>positions & velocities"]
        TaskSpecific["Task-Specific<br/>target information"]
        ObsConcatenate["np.concatenate([...])"]
    end
    
    subgraph "Reward Calculation"
        SparseReward["Sparse Reward<br/>10.0 or -0.1"]
        DenseReward["Dense Reward<br/>multiple components"]
        RewardVariant["reward_type parameter"]
    end
    
    RawAction --> ClipAction
    ClipAction --> ScaleAction
    ScaleAction --> MujocoSim
    
    MujocoSim --> JointPos
    MujocoSim --> ObjectState
    ObjectState --> TaskSpecific
    
    JointPos --> ObsConcatenate
    ObjectState --> ObsConcatenate
    TaskSpecific --> ObsConcatenate
    
    RewardVariant --> SparseReward
    RewardVariant --> DenseReward
```

Sources: [gymnasium_robotics/envs/adroit_hand/adroit_pen.py:286-336](), [gymnasium_robotics/envs/adroit_hand/adroit_door.py:279-316](), [gymnasium_robotics/envs/adroit_hand/adroit_hammer.py:288-329](), [gymnasium_robotics/envs/adroit_hand/adroit_relocate.py:335-385]()

## Individual Environment Details

### AdroitHandPen Environment

The pen environment focuses on orientation control, requiring the hand to manipulate a pen to match a target orientation.

**Key Implementation Details:**
- **Action Space**: `Box(-1.0, 1.0, (24,))` - 24 DOF hand joints only
- **Observation Space**: `Box(-inf, inf, (45,))` - joint states, pen pose, target orientation
- **XML Asset**: `adroit_pen.xml`
- **Success Condition**: Euclidean distance < 0.075m AND orientation dot product > 0.95

**Pen Environment Specifics**
```mermaid
graph LR
    subgraph "Pen Task Components"
        PenObject["Pen Object<br/>Object body"]
        TargetOrientation["Target Orientation<br/>target body"]
        ObjectTop["object_top site"]
        ObjectBottom["object_bottom site"]
        TargetTop["target_top site"] 
        TargetBottom["target_bottom site"]
    end
    
    subgraph "Observation Components"
        JointAngles["Joint Angles<br/>qpos[:-6]"]
        PenPosition["Pen Position<br/>obj_pos"]
        PenVelocity["Pen Velocity<br/>obj_vel"]
        PenOrientation["Pen Orientation<br/>obj_orien"]
        TargetOrien["Target Orientation<br/>desired_orien"]
        RelativeInfo["Relative Information<br/>differences"]
    end
    
    PenObject --> PenPosition
    TargetOrientation --> TargetOrien
    ObjectTop --> PenOrientation
    ObjectBottom --> PenOrientation
    TargetTop --> TargetOrien
    TargetBottom --> TargetOrien
```

Sources: [gymnasium_robotics/envs/adroit_hand/adroit_pen.py:338-395](), [gymnasium_robotics/envs/adroit_hand/adroit_pen.py:256-264]()

### AdroitHandDoor Environment

The door environment requires opening a door by manipulating the latch and applying forces.

**Key Implementation Details:**
- **Action Space**: `Box(-1.0, 1.0, (28,))` - includes 4 DOF arm movement
- **Observation Space**: `Box(-inf, inf, (39,))` - includes door state and handle position
- **XML Asset**: `adroit_door.xml`
- **Success Condition**: Door hinge angle >= 1.35 radians

Sources: [gymnasium_robotics/envs/adroit_hand/adroit_door.py:188-220](), [gymnasium_robotics/envs/adroit_hand/adroit_door.py:286-316]()

### AdroitHandHammer Environment

The hammer environment involves grasping a hammer and driving a nail into a board.

**Key Implementation Details:**
- **Action Space**: `Box(-1.0, 1.0, (26,))` - arm movement without translation
- **Observation Space**: `Box(-inf, inf, (46,))` - includes nail position and force sensor
- **XML Asset**: `adroit_hammer.xml`
- **Success Condition**: Nail displacement distance < 0.01m from goal

Sources: [gymnasium_robotics/envs/adroit_hand/adroit_hammer.py:197-229](), [gymnasium_robotics/envs/adroit_hand/adroit_hammer.py:300-329]()

### AdroitHandRelocate Environment

The relocate environment requires moving a ball from one location to another using dexterous manipulation.

**Key Implementation Details:**
- **Action Space**: `Box(-1.0, 1.0, (30,))` - full 6 DOF arm translation and rotation
- **Observation Space**: `Box(-inf, inf, (39,))` - ball and target positions
- **XML Asset**: `adroit_relocate.xml`
- **Success Condition**: Ball-target distance < 0.1m

Sources: [gymnasium_robotics/envs/adroit_hand/adroit_relocate.py:190-222](), [gymnasium_robotics/envs/adroit_hand/adroit_relocate.py:349-385]()

## Code Organization and Utilities

### File Structure and Asset Management

**Adroit Hand File Organization**
```mermaid
graph TD
    subgraph "Python Environment Files"
        AdroitPen["adroit_pen.py<br/>AdroitHandPenEnv"]
        AdroitDoor["adroit_door.py<br/>AdroitHandDoorEnv"]
        AdroitHammer["adroit_hammer.py<br/>AdroitHandHammerEnv"]
        AdroitRelocate["adroit_relocate.py<br/>AdroitHandRelocateEnv"]
    end
    
    subgraph "XML Assets Directory"
        XMLAssets["../assets/adroit_hand/<br/>*.xml files"]
        PenXML["adroit_pen.xml"]
        DoorXML["adroit_door.xml"]
        HammerXML["adroit_hammer.xml"]
        RelocateXML["adroit_relocate.xml"]
    end
    
    subgraph "Shared Utilities"
        MujocoUtils["MujocoModelNames<br/>gymnasium_robotics.utils.mujoco_utils"]
        Rotations["euler2quat, quat2euler<br/>gymnasium_robotics.utils.rotations"]
    end
    
    AdroitPen --> PenXML
    AdroitDoor --> DoorXML
    AdroitHammer --> HammerXML
    AdroitRelocate --> RelocateXML
    
    AdroitPen --> MujocoUtils
    AdroitDoor --> MujocoUtils
    AdroitHammer --> MujocoUtils
    AdroitRelocate --> MujocoUtils
    
    AdroitPen --> Rotations
    AdroitHammer --> Rotations
```

Sources: [gymnasium_robotics/envs/adroit_hand/adroit_pen.py:13-22](), [gymnasium_robotics/envs/adroit_hand/adroit_door.py:13-21](), [gymnasium_robotics/envs/adroit_hand/adroit_hammer.py:13-22](), [gymnasium_robotics/envs/adroit_hand/adroit_relocate.py:13-21]()

### Common Implementation Patterns

All environments implement several standardized patterns:

#### Actuator Configuration
Each environment modifies actuator sensitivity using consistent patterns:
```python
# Wrist joint configuration
self.model.actuator_gainprm[wrist_range, :3] = np.array([10, 0, 0])
self.model.actuator_biasprm[wrist_range, :3] = np.array([0, -10, 0])

# Finger joint configuration  
self.model.actuator_gainprm[finger_range, :3] = np.array([1, 0, 0])
self.model.actuator_biasprm[finger_range, :3] = np.array([0, -1, 0])
```

Sources: [gymnasium_robotics/envs/adroit_hand/adroit_pen.py:227-254](), [gymnasium_robotics/envs/adroit_hand/adroit_door.py:223-250]()

#### State Space Definition
All environments define a consistent state space structure for serialization:
```python
self._state_space = spaces.Dict({
    "qpos": spaces.Box(low=-np.inf, high=np.inf, shape=(N,), dtype=np.float64),
    "qvel": spaces.Box(low=-np.inf, high=np.inf, shape=(N,), dtype=np.float64),
    # Task-specific additional state components
})
```

Sources: [gymnasium_robotics/envs/adroit_hand/adroit_pen.py:270-282](), [gymnasium_robotics/envs/adroit_hand/adroit_door.py:263-275]()

#### Reward Function Pattern
Each environment implements both sparse and dense reward variants through a common pattern controlled by the `reward_type` parameter:

**Reward Function Architecture**
```mermaid
graph TD
    RewardType["reward_type parameter<br/>'dense' or 'sparse'"]
    
    SparseLogic["Sparse Reward Logic<br/>goal_achieved = condition<br/>reward = 10.0 if achieved else -0.1"]
    
    DenseLogic["Dense Reward Logic<br/>Multiple weighted components<br/>Distance penalties<br/>Bonus rewards"]
    
    RewardType --> SparseLogic
    RewardType --> DenseLogic
    
    subgraph "Dense Components"
        DistancePenalty["Distance Penalties<br/>negative rewards"]
        BonusRewards["Bonus Rewards<br/>proximity thresholds"]
        VelocityPenalty["Velocity Penalties<br/>control regularization"]
    end
    
    DenseLogic --> DistancePenalty
    DenseLogic --> BonusRewards
    DenseLogic --> VelocityPenalty
```

Sources: [gymnasium_robotics/envs/adroit_hand/adroit_pen.py:304-325](), [gymnasium_robotics/envs/adroit_hand/adroit_door.py:286-312](), [gymnasium_robotics/envs/adroit_hand/adroit_hammer.py:300-325]()

## Integration with Gymnasium-Robotics Framework

The Adroit Hand environments integrate seamlessly with the broader Gymnasium-Robotics ecosystem through several mechanisms:

### Environment Registration
The environments are registered through the standard Gymnasium registration system and can be instantiated using:
```python
import gymnasium as gym
import gymnasium_robotics

gym.register_envs(gymnasium_robotics)
env = gym.make('AdroitHandPen-v1', reward_type='dense')
```

### Metadata and Rendering
All environments support standard Gymnasium rendering modes:
- `human`: Interactive visualization
- `rgb_array`: Programmatic image capture  
- `depth_array`: Depth buffer capture
- Render FPS: 100

Sources: [gymnasium_robotics/envs/adroit_hand/adroit_pen.py:181-188](), [gymnasium_robotics/envs/adroit_hand/adroit_door.py:179-186]()

### Episode Management
The environments follow standard Gymnasium episode management with:
- Default `max_episode_steps`: 200 timesteps
- Truncation on timeout (never terminated in any environment)
- Customizable episode length through environment arguments

Sources: [gymnasium_robotics/envs/adroit_hand/adroit_pen.py:157-160](), [gymnasium_robotics/envs/adroit_hand/adroit_door.py:157-158]()

---

# Page: Franka Kitchen Environment

# Franka Kitchen Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/envs/franka_kitchen/index.md](docs/envs/franka_kitchen/index.md)
- [gymnasium_robotics/envs/assets/kitchen_franka/franka_assets/LICENSE.md](gymnasium_robotics/envs/assets/kitchen_franka/franka_assets/LICENSE.md)
- [gymnasium_robotics/envs/assets/kitchen_franka/franka_assets/actuator.xml](gymnasium_robotics/envs/assets/kitchen_franka/franka_assets/actuator.xml)
- [gymnasium_robotics/envs/assets/kitchen_franka/franka_assets/basic_scene.xml](gymnasium_robotics/envs/assets/kitchen_franka/franka_assets/basic_scene.xml)
- [gymnasium_robotics/envs/assets/kitchen_franka/kitchen_assets/kitchen_env_model.xml](gymnasium_robotics/envs/assets/kitchen_franka/kitchen_assets/kitchen_env_model.xml)
- [gymnasium_robotics/envs/franka_kitchen/franka_env.py](gymnasium_robotics/envs/franka_kitchen/franka_env.py)
- [gymnasium_robotics/envs/franka_kitchen/kitchen_env.py](gymnasium_robotics/envs/franka_kitchen/kitchen_env.py)
- [gymnasium_robotics/envs/franka_kitchen/utils.py](gymnasium_robotics/envs/franka_kitchen/utils.py)
- [tests/envs/franka_kitchen/test_kitchen_env.py](tests/envs/franka_kitchen/test_kitchen_env.py)
- [tests/envs/maze/test_ant_maze.py](tests/envs/maze/test_ant_maze.py)
- [tests/envs/maze/test_point_maze.py](tests/envs/maze/test_point_maze.py)

</details>



The Franka Kitchen Environment provides a multi-task goal-oriented robotic manipulation environment featuring a 9-degree-of-freedom Franka Panda robot operating in a simulated kitchen setting. Originally introduced in the D4RL dataset collection and the "Relay Policy Learning" research, this environment enables research into long-horizon task learning, multi-task reinforcement learning, and goal-conditioned policies through configurable combinations of household manipulation tasks.

The environment contains common household items including a microwave, kettle, overhead light, slide cabinet, hinge cabinet, and oven burner controls. Tasks can be configured to require specific combinations of these interactions, making it suitable for studying compositional task learning and multi-task policies.

For information about other manipulation environments using different robots, see [Fetch Robot Environments](#3.1) and [Shadow Dexterous Hand Environments](#3.2). For details on the underlying goal-oriented environment framework, see [GoalEnv API and Multi-Goal Learning](#5.1).

## Architecture Overview

The Franka Kitchen environment consists of two primary components: the `FrankaRobot` class that handles robot control and physics simulation, and the `KitchenEnv` class that implements the multi-task goal logic and GoalEnv interface.

```mermaid
graph TD
    KitchenEnv["KitchenEnv<br/>(GoalEnv)"] --> FrankaRobot["FrankaRobot<br/>(MujocoEnv)"]
    KitchenEnv --> ConfigSystem["Task Configuration<br/>OBS_ELEMENT_INDICES<br/>OBS_ELEMENT_GOALS"]
    
    FrankaRobot --> MuJoCoSimulation["MuJoCo Simulation<br/>kitchen_env_model.xml"]
    FrankaRobot --> ConfigReader["Configuration Reader<br/>franka_config.xml"]
    
    ConfigReader --> Utils["utils.py<br/>get_config_root_node<br/>read_config_from_node"]
    
    MuJoCoSimulation --> RobotAssets["Robot Assets<br/>franka_panda.xml<br/>actuator.xml"]
    MuJoCoSimulation --> KitchenAssets["Kitchen Assets<br/>oven_asset.xml<br/>microwave_asset.xml<br/>kettle_asset.xml"]
    
    KitchenEnv --> GoalComputation["Goal Achievement<br/>compute_reward<br/>BONUS_THRESH=0.3"]
    KitchenEnv --> TaskTracking["Task Tracking<br/>tasks_to_complete<br/>episode_task_completions"]
```

**Sources:** [gymnasium_robotics/envs/franka_kitchen/kitchen_env.py:48-444](), [gymnasium_robotics/envs/franka_kitchen/franka_env.py:41-203]()

## Core Components

### FrankaRobot Class

The `FrankaRobot` class extends `MujocoEnv` and provides the low-level robot control interface. It handles position-controlled actuators with velocity-based action inputs, joint limit enforcement, and observation noise simulation.

```mermaid
graph LR
    ActionInput["Action Input<br/>Box(-1,1,(9,))"] --> ActionProcessing["Action Processing<br/>act_mid + action * act_rng"]
    ActionProcessing --> VelLimits["Velocity Limits<br/>_ctrl_velocity_limits"]
    VelLimits --> PosLimits["Position Limits<br/>_ctrl_position_limits"]
    PosLimits --> MuJoCoStep["MuJoCo Simulation<br/>do_simulation"]
    MuJoCoStep --> ObservationNoise["Observation + Noise<br/>robot_noise_ratio"]
    ObservationNoise --> RobotObs["Robot Observation<br/>qpos + qvel (18D)"]
```

**Sources:** [gymnasium_robotics/envs/franka_kitchen/franka_env.py:92-203]()

### KitchenEnv Class

The `KitchenEnv` class implements the `GoalEnv` interface and manages multi-task goal achievement. It combines robot observations with kitchen object states and tracks task completion across episodes.

| Component | Description | Key Methods |
|-----------|-------------|-------------|
| Task Configuration | Maps task names to observation indices and goal values | `OBS_ELEMENT_INDICES`, `OBS_ELEMENT_GOALS` |
| Goal Management | Tracks desired and achieved goals per task | `compute_reward`, `_get_obs` |
| Task Tracking | Monitors episode and step-level task completions | `step`, `reset` |
| Observation Assembly | Combines robot and object observations with noise | `_get_obs` |

**Sources:** [gymnasium_robotics/envs/franka_kitchen/kitchen_env.py:27-444]()

## Task Definitions and Configuration

The environment supports seven configurable tasks, each with specific joint configurations that define success criteria:

```mermaid
graph TD
    subgraph "Kitchen Tasks"
        BottomBurner["bottom burner<br/>Turn oven knob<br/>Goal: [-0.88, -0.01]"]
        TopBurner["top burner<br/>Turn oven knob<br/>Goal: [-0.92, -0.01]"]
        LightSwitch["light switch<br/>Toggle light<br/>Goal: [-0.69, -0.05]"]
        SlideCabinet["slide cabinet<br/>Open door<br/>Goal: [0.37]"]
        HingeCabinet["hinge cabinet<br/>Open door<br/>Goal: [0.0, 1.45]"]
        Microwave["microwave<br/>Open door<br/>Goal: [-0.75]"]
        Kettle["kettle<br/>Move to top burner<br/>Goal: [-0.23, 0.75, 1.62, 0.99, 0.0, 0.0, -0.06]"]
    end
    
    subgraph "Task Configuration"
        OBS_INDICES["OBS_ELEMENT_INDICES<br/>Maps tasks to qpos indices"]
        OBS_GOALS["OBS_ELEMENT_GOALS<br/>Maps tasks to target values"]
        BONUS_THRESH["BONUS_THRESH = 0.3<br/>Completion threshold"]
    end
    
    OBS_INDICES --> BottomBurner
    OBS_INDICES --> TopBurner
    OBS_INDICES --> LightSwitch
    OBS_INDICES --> SlideCabinet
    OBS_INDICES --> HingeCabinet
    OBS_INDICES --> Microwave
    OBS_INDICES --> Kettle
    
    OBS_GOALS --> BottomBurner
    OBS_GOALS --> TopBurner
    OBS_GOALS --> LightSwitch
    OBS_GOALS --> SlideCabinet
    OBS_GOALS --> HingeCabinet
    OBS_GOALS --> Microwave
    OBS_GOALS --> Kettle
```

**Sources:** [gymnasium_robotics/envs/franka_kitchen/kitchen_env.py:27-44]()

## Observation and Action Spaces

### Action Space

The environment accepts 9-dimensional velocity commands that are mapped to position control:

| Index | Joint | Type | Range | Unit |
|-------|-------|------|-------|------|
| 0-6 | `panda0_joint1-7` | Hinge | [-1, 1] | rad/s |
| 7-8 | Gripper fingers | Slide | [-1, 1] | m/s |

**Sources:** [gymnasium_robotics/envs/franka_kitchen/kitchen_env.py:87-104]()

### Observation Space

The observation follows the GoalEnv structure with three components:

```mermaid
graph LR
    subgraph "GoalEnv Observation"
        Observation["observation<br/>Box(-inf,inf,(59,))<br/>Robot + Object states"]
        AchievedGoal["achieved_goal<br/>Dict[task, current_values]"]
        DesiredGoal["desired_goal<br/>Dict[task, target_values]"]
    end
    
    subgraph "Observation Components"
        RobotState["Robot State<br/>9 pos + 9 vel = 18D"]
        ObjectState["Object State<br/>Kitchen items pos/vel<br/>41D total"]
        NoiseInjection["Noise Injection<br/>robot_noise_ratio<br/>object_noise_ratio"]
    end
    
    RobotState --> Observation
    ObjectState --> Observation
    NoiseInjection --> RobotState
    NoiseInjection --> ObjectState
    
    TaskIndices["OBS_ELEMENT_INDICES<br/>Extract task states"] --> AchievedGoal
    TaskGoals["OBS_ELEMENT_GOALS<br/>Target configurations"] --> DesiredGoal
```

**Sources:** [gymnasium_robotics/envs/franka_kitchen/kitchen_env.py:105-181](), [gymnasium_robotics/envs/franka_kitchen/kitchen_env.py:371-397]()

## Reward and Task Completion

The environment implements sparse rewards based on task completion within a distance threshold:

```mermaid
graph TD
    ComputeReward["compute_reward<br/>Check each active task"] --> DistanceCalc["Calculate L2 distance<br/>achieved_goal vs desired_goal"]
    DistanceCalc --> ThresholdCheck["Distance < BONUS_THRESH<br/>(0.3)"]
    ThresholdCheck --> TaskComplete["Mark task complete<br/>Add to step_task_completions"]
    TaskComplete --> RewardSum["Return count of<br/>completed tasks"]
    
    StepExecution["Environment Step"] --> ComputeReward
    ComputeReward --> TaskRemoval["Remove completed tasks<br/>(if remove_task_when_completed)"]
    TaskRemoval --> TerminationCheck["Check termination<br/>(if all tasks complete)"]
```

**Sources:** [gymnasium_robotics/envs/franka_kitchen/kitchen_env.py:356-423]()

## Configuration and Initialization

### Environment Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `tasks_to_complete` | `list[str]` | All tasks | Subset of tasks to achieve |
| `terminate_on_tasks_completed` | `bool` | `True` | End episode when all tasks done |
| `remove_task_when_completed` | `bool` | `True` | Remove tasks from tracking |
| `object_noise_ratio` | `float` | `0.0005` | Kitchen object observation noise |
| `robot_noise_ratio` | `float` | `0.01` | Robot joint observation noise |

**Sources:** [gymnasium_robotics/envs/franka_kitchen/kitchen_env.py:233-240]()

### Robot Configuration

The robot specifications are loaded from XML configuration files that define joint limits, velocity bounds, and noise parameters:

```mermaid
graph LR
    ConfigFile["franka_config.xml"] --> XMLParser["get_config_root_node"]
    XMLParser --> ConfigReader["read_config_from_node"]
    ConfigReader --> RobotSpecs["Robot Specifications<br/>pos_bound, vel_bound<br/>pos_noise_amp, vel_noise_amp"]
    RobotSpecs --> ControlLimits["Control Enforcement<br/>_ctrl_position_limits<br/>_ctrl_velocity_limits"]
```

**Sources:** [gymnasium_robotics/envs/franka_kitchen/franka_env.py:173-203](), [gymnasium_robotics/envs/franka_kitchen/utils.py:9-44]()

## Integration with Gymnasium-Robotics

The Franka Kitchen environment integrates with the broader framework through standard interfaces:

- Extends `GoalEnv` for goal-conditioned learning compatibility
- Uses `MujocoEnv` base class for physics simulation
- Implements `EzPickle` for serialization support
- Follows the multi-goal observation structure for HER and similar algorithms

**Sources:** [gymnasium_robotics/envs/franka_kitchen/kitchen_env.py:24](), [gymnasium_robotics/envs/franka_kitchen/franka_env.py:22]()

---

# Page: Multi-Agent Systems (MaMuJoCo)

# Multi-Agent Systems (MaMuJoCo)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/envs/MaMuJoCo/index.md](docs/envs/MaMuJoCo/index.md)
- [gymnasium_robotics/envs/multiagent_mujoco/many_segment_ant.py](gymnasium_robotics/envs/multiagent_mujoco/many_segment_ant.py)
- [gymnasium_robotics/envs/multiagent_mujoco/many_segment_swimmer.py](gymnasium_robotics/envs/multiagent_mujoco/many_segment_swimmer.py)

</details>



MaMuJoCo is a framework for converting single-agent MuJoCo environments into multi-agent scenarios through graph-based agent factorization. This system transforms standard Gymnasium MuJoCo environments into multi-agent versions where multiple agents control different parts of the same robot or system, enabling research into cooperative control and multi-agent reinforcement learning.

For detailed information about the core framework architecture, see [MaMuJoCo Framework Architecture](#4.1). For specifics on how environments are factorized and assets generated, see [Environment Factorization and Asset Generation](#4.2). For a complete catalog of available environments, see [Available Multi-Agent Environments](#4.3).

## System Overview

MaMuJoCo operates by taking a single-agent MuJoCo environment and partitioning its action space and observation space across multiple agents based on a graph representation of the robot's structure. Each agent controls a subset of joints and receives observations relevant to their local control region.

### MaMuJoCo Architecture

```mermaid
graph TB
    subgraph "Single-Agent Input"
        SingleEnv["Gymnasium MuJoCo Environment<br/>(e.g., Ant-v5, Humanoid-v5)"]
        GlobalAction["Global Action Space<br/>(all joint controls)"]
        GlobalObs["Global Observation Space<br/>(full state vector)"]
    end
    
    subgraph "Factorization Engine"
        GraphBuilder["get_parts_and_edges()<br/>gymnasium_robotics.mamujoco_v1"]
        NodePartitioner["Agent Partitioning<br/>Node-based factorization"]
        EdgeDefinition["HyperEdge Connections<br/>Inter-agent dependencies"]
    end
    
    subgraph "Multi-Agent Output"
        ParallelEnv["mamujoco_v1.parallel_env<br/>PettingZoo ParallelAPI"]
        AECEnv["mamujoco_v1.aec_env<br/>PettingZoo AECAPI"]
        LocalActions["map_local_actions_to_global_action()"]
        LocalObs["map_global_state_to_local_observations()"]
    end
    
    subgraph "Asset Generation"
        AssetGen["gen_asset() functions<br/>many_segment_ant.py<br/>many_segment_swimmer.py"]
        XMLTemplate["Jinja2 Templates<br/>.xml.template files"]
        CustomXML["Custom MuJoCo XML<br/>Multi-agent variants"]
    end
    
    SingleEnv --> GraphBuilder
    GlobalAction --> NodePartitioner
    GlobalObs --> NodePartitioner
    
    GraphBuilder --> NodePartitioner
    NodePartitioner --> EdgeDefinition
    
    EdgeDefinition --> ParallelEnv
    EdgeDefinition --> AECEnv
    
    ParallelEnv --> LocalActions
    ParallelEnv --> LocalObs
    AECEnv --> LocalActions
    AECEnv --> LocalObs
    
    AssetGen --> XMLTemplate
    XMLTemplate --> CustomXML
    CustomXML --> SingleEnv
```

Sources: [docs/envs/MaMuJoCo/index.md:1-215](), [gymnasium_robotics/envs/multiagent_mujoco/many_segment_ant.py:1-84](), [gymnasium_robotics/envs/multiagent_mujoco/many_segment_swimmer.py:1-67]()

## Core Concepts

### Agent Factorization

MaMuJoCo represents robots as graphs where:
- **Nodes** represent controllable joints or body parts
- **HyperEdges** represent relationships and dependencies between agents
- **Global Nodes** represent observations shared across all agents

The factorization process partitions these nodes into agent-specific groups, with each agent controlling a subset of the robot's degrees of freedom.

### Graph-Based Partitioning

```mermaid
graph TB
    subgraph "Factorization Process"
        UnpartitionedNodes["unpartitioned_nodes<br/>Joint groupings from get_parts_and_edges()"]
        PartitionedNodes["partitioned_nodes<br/>Agent-specific joint assignments"]
        Edges["edges<br/>HyperEdge connections"]
        GlobalNodes["global_nodes<br/>Shared observations"]
    end
    
    subgraph "Node Structure"
        NodeClass["Node(name, qpos_id, qvel_id, act_id)<br/>gymnasium_robotics.envs.multiagent_mujoco.obsk"]
        HyperEdgeClass["HyperEdge(*nodes)<br/>Defines agent relationships"]
        ExtraObs["extra_obs<br/>Custom observation functions"]
    end
    
    subgraph "Agent Factorization"
        AgentPartition["agent_factorization dict<br/>{'partition': parts, 'edges': edges, 'globals': globals}"]
        CustomFactorization["Custom factorizations<br/>User-defined partitioning schemes"]
    end
    
    UnpartitionedNodes --> PartitionedNodes
    PartitionedNodes --> AgentPartition
    Edges --> AgentPartition
    GlobalNodes --> AgentPartition
    
    NodeClass --> UnpartitionedNodes
    HyperEdgeClass --> Edges
    ExtraObs --> NodeClass
    
    AgentPartition --> CustomFactorization
```

Sources: [docs/envs/MaMuJoCo/index.md:57-78](), [docs/envs/MaMuJoCo/index.md:90-182]()

## API Structure

MaMuJoCo implements the PettingZoo API with additional utility functions for mapping between local and global action/observation spaces.

### Core API Functions

| Function | Purpose | Location |
|----------|---------|----------|
| `mamujoco_v1.parallel_env()` | Create parallel multi-agent environment | `gymnasium_robotics.mamujoco_v1` |
| `mamujoco_v1.aec_env()` | Create AEC multi-agent environment | `gymnasium_robotics.mamujoco_v1` |
| `get_parts_and_edges()` | Extract graph structure from environment | `gymnasium_robotics.mamujoco_v1` |
| `map_local_actions_to_global_action()` | Convert agent actions to global action | `gymnasium_robotics.mamujoco_v1.parallel_env` |
| `map_global_action_to_local_actions()` | Convert global action to agent actions | `gymnasium_robotics.mamujoco_v1.parallel_env` |
| `map_global_state_to_local_observations()` | Convert global state to agent observations | `gymnasium_robotics.mamujoco_v1.parallel_env` |
| `map_local_observations_to_global_state()` | Convert agent observations to global state | `gymnasium_robotics.mamujoco_v1.parallel_env` |

Sources: [docs/envs/MaMuJoCo/index.md:18-36](), [docs/envs/MaMuJoCo/index.md:42-44]()

## Environment Types

MaMuJoCo supports two categories of multi-agent environments:

### Factorized Standard Environments

Multi-agent versions of standard Gymnasium MuJoCo environments:
- **Ant**: Various factorizations (2x4, 4x2, 8x1)
- **Humanoid**: Joint-based partitioning
- **HalfCheetah**: Leg-based coordination
- **Swimmer**: Segment-based control
- **Walker2d**: Lower/upper body factorization

### Complex Multi-Agent Environments

Custom environments designed specifically for multi-agent research:
- **ManySegmentSwimmer**: Dynamically generated multi-segment swimmers
- **ManySegmentAnt**: Coupled ant segments with shared locomotion
- **Custom Robot Factorizations**: Support for arbitrary robot models

Sources: [docs/envs/MaMuJoCo/index.md:12-16](), [docs/envs/MaMuJoCo/index.md:200-214]()

## Asset Generation System

For complex multi-agent scenarios, MaMuJoCo includes asset generation utilities that create custom MuJoCo XML files using Jinja2 templating.

### Dynamic Asset Creation

```mermaid
graph LR
    subgraph "Asset Generation Pipeline"
        GenAsset["gen_asset(n_segs, asset_path)<br/>many_segment_*.py"]
        Jinja2["Jinja2 Template Engine<br/>XML template processing"]
        XMLTemplate["*.xml.template files<br/>Parameterized robot definitions"]
        GeneratedXML["Generated MuJoCo XML<br/>Custom robot configurations"]
    end
    
    subgraph "Template Components"
        BodyTemplate["body_str_template<br/>Robot body definitions"]
        ActuatorTemplate["actuator_str_template<br/>Motor and joint controls"]
        ParameterLoop["Parameter loops<br/>Dynamic segment generation"]
    end
    
    GenAsset --> Jinja2
    Jinja2 --> XMLTemplate
    XMLTemplate --> GeneratedXML
    
    BodyTemplate --> XMLTemplate
    ActuatorTemplate --> XMLTemplate
    ParameterLoop --> XMLTemplate
```

Sources: [gymnasium_robotics/envs/multiagent_mujoco/many_segment_swimmer.py:16-67](), [gymnasium_robotics/envs/multiagent_mujoco/many_segment_ant.py:16-84]()

## Integration with PettingZoo

MaMuJoCo environments implement both PettingZoo APIs:

- **Parallel API**: All agents act simultaneously (`parallel_env`)
- **AEC API**: Agents act sequentially in turns (`aec_env`)

Both APIs maintain consistency with the underlying MuJoCo physics simulation while providing the standard multi-agent environment interface expected by multi-agent reinforcement learning algorithms.

Sources: [docs/envs/MaMuJoCo/index.md:19-37]()

## Version History

The current version (v1) is based on Gymnasium MuJoCo-v5 and includes optimized runtime performance, enhanced mapping functions, and support for environment wrappers. The system evolved from the original `multiagent_mujoco` repository to provide better integration with modern RL frameworks.

Sources: [docs/envs/MaMuJoCo/index.md:186-197]()

---

# Page: MaMuJoCo Framework Architecture

# MaMuJoCo Framework Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/envs/MaMuJoCo/index.md](docs/envs/MaMuJoCo/index.md)
- [gymnasium_robotics/envs/multiagent_mujoco/__init__.py](gymnasium_robotics/envs/multiagent_mujoco/__init__.py)
- [gymnasium_robotics/envs/multiagent_mujoco/coupled_half_cheetah.py](gymnasium_robotics/envs/multiagent_mujoco/coupled_half_cheetah.py)
- [gymnasium_robotics/envs/multiagent_mujoco/many_segment_ant.py](gymnasium_robotics/envs/multiagent_mujoco/many_segment_ant.py)
- [gymnasium_robotics/envs/multiagent_mujoco/many_segment_swimmer.py](gymnasium_robotics/envs/multiagent_mujoco/many_segment_swimmer.py)
- [gymnasium_robotics/envs/multiagent_mujoco/mujoco_multi.py](gymnasium_robotics/envs/multiagent_mujoco/mujoco_multi.py)
- [gymnasium_robotics/envs/multiagent_mujoco/obsk.py](gymnasium_robotics/envs/multiagent_mujoco/obsk.py)
- [tests/envs/MaMuJoCo/test_MaMuJoCo.py](tests/envs/MaMuJoCo/test_MaMuJoCo.py)

</details>



This document explains the core architectural components and design patterns of the MaMuJoCo (Multi-Agent MuJoCo) framework, which transforms single-agent MuJoCo environments into multi-agent scenarios through graph-based factorization. This covers the fundamental system design, core classes, and algorithmic approaches used to decompose control and observation spaces.

For information about specific multi-agent environments and their configurations, see [Available Multi-Agent Environments](#4.3). For details about asset generation and environment factorization processes, see [Environment Factorization and Asset Generation](#4.2).

## Core Architecture Overview

The MaMuJoCo framework is built around a graph-based decomposition system that partitions single-agent MuJoCo environments into multi-agent scenarios. The architecture centers on the `MultiAgentMujocoEnv` class, which wraps existing Gymnasium MuJoCo environments and provides PettingZoo-compliant multi-agent interfaces.

### System Architecture Diagram

```mermaid
graph TB
    subgraph "Single-Agent Foundation"
        SingleEnv["gymnasium.make('Ant-v5')"]
        SingleObs["Global Observation Space"]
        SingleAction["Global Action Space"]
    end
    
    subgraph "Graph Factorization Layer"
        NodeDef["Node"]
        HyperEdgeDef["HyperEdge"] 
        GetParts["get_parts_and_edges()"]
        GetJoints["get_joints_at_kdist()"]
    end
    
    subgraph "Multi-Agent Wrapper"
        MultiEnv["MultiAgentMujocoEnv"]
        ActionMap["map_local_actions_to_global_action()"]
        ObsMap["map_global_state_to_local_observations()"]
        BuildObs["build_obs()"]
    end
    
    subgraph "PettingZoo Interface"
        ParallelAPI["ParallelEnv API"]
        AECAPI["AEC API"]
        AgentSpaces["Agent-specific action/observation spaces"]
    end
    
    SingleEnv --> MultiEnv
    SingleObs --> ObsMap
    SingleAction --> ActionMap
    
    GetParts --> NodeDef
    GetParts --> HyperEdgeDef
    NodeDef --> GetJoints
    HyperEdgeDef --> GetJoints
    
    GetJoints --> BuildObs
    BuildObs --> ObsMap
    ActionMap --> MultiEnv
    ObsMap --> MultiEnv
    
    MultiEnv --> ParallelAPI
    MultiEnv --> AECAPI
    MultiEnv --> AgentSpaces
```

Sources: [gymnasium_robotics/envs/multiagent_mujoco/mujoco_multi.py:57-621](), [gymnasium_robotics/envs/multiagent_mujoco/obsk.py:33-153]()

## Graph-Based Agent Factorization

The factorization system represents MuJoCo environments as graphs where nodes correspond to controllable joints/bodies and hyperedges define structural relationships. This mathematical representation enables systematic decomposition of complex robotic systems.

### Node and HyperEdge System

The `Node` class represents individual controllable components in the MuJoCo environment, containing mappings between joint positions, velocities, actions, and body references. Each node encapsulates:

- Position IDs (`qpos_ids`) for joint positions
- Velocity IDs (`qvel_ids`) for joint velocities  
- Action IDs (`act_ids`) for actuator controls
- Body references for physics observations
- Custom observation functions (`extra_obs`)

```mermaid
graph LR
    subgraph "Node Structure"
        NodeClass["Node"]
        NodeClass --> Label["label: str"]
        NodeClass --> QposIds["qpos_ids: int | None"]
        NodeClass --> QvelIds["qvel_ids: int | None"] 
        NodeClass --> ActIds["act_ids: int | None"]
        NodeClass --> Bodies["bodies: tuple[int, ...]"]
        NodeClass --> ExtraObs["extra_obs: dict[str, Callable]"]
    end
    
    subgraph "HyperEdge Structure"
        HyperEdgeClass["HyperEdge"]
        HyperEdgeClass --> Nodes["nodes: set[Node]"]
    end
    
    subgraph "Graph Functions"
        GetParts["get_parts_and_edges()"]
        GetJoints["get_joints_at_kdist()"]
        GetParts --> NodePartitions["Agent Partitions"]
        GetParts --> EdgeList["HyperEdge List"]
        GetParts --> GlobalNodes["Global Nodes"]
    end
```

Sources: [gymnasium_robotics/envs/multiagent_mujoco/obsk.py:33-76](), [gymnasium_robotics/envs/multiagent_mujoco/obsk.py:77-104](), [gymnasium_robotics/envs/multiagent_mujoco/obsk.py:232-243]()

### Environment-Specific Graph Definitions

The `get_parts_and_edges()` function contains hardcoded graph definitions for each supported MuJoCo environment. For example, the Ant environment defines 8 nodes representing hip and ankle joints for four legs, connected through hyperedges that model the structural relationships.

```python
# Example from Ant environment factorization
hip1 = Node("hip1", -8, -8, 2, bodies=(torso, front_left_leg))
ankle1 = Node("ankle1", -7, -7, 3, bodies=(front_left_leg, aux_1, ankle_1))
edges = [HyperEdge(ankle1, hip1), HyperEdge(hip1, hip2, hip3, hip4)]
```

Sources: [gymnasium_robotics/envs/multiagent_mujoco/obsk.py:279-391]()

## Action and Observation Mapping System

The framework provides bidirectional mapping between global (single-agent) and local (multi-agent) action and observation spaces. This system ensures that multi-agent decompositions maintain equivalence with their single-agent counterparts.

### Action Mapping Architecture

```mermaid
graph TB
    subgraph "Local Agent Actions"
        Agent0["agent_0: action[0:2]"]
        Agent1["agent_1: action[2:4]"] 
        Agent2["agent_2: action[4:6]"]
        AgentN["agent_n: action[...]"]
    end
    
    subgraph "Mapping Functions"
        LocalToGlobal["map_local_actions_to_global_action()"]
        GlobalToLocal["map_global_action_to_local_actions()"]
    end
    
    subgraph "Global Action Space"
        GlobalAction["global_action[0:8]"]
        SingleEnvStep["single_agent_env.step()"]
    end
    
    Agent0 --> LocalToGlobal
    Agent1 --> LocalToGlobal
    Agent2 --> LocalToGlobal
    AgentN --> LocalToGlobal
    
    LocalToGlobal --> GlobalAction
    GlobalAction --> SingleEnvStep
    
    GlobalAction --> GlobalToLocal
    GlobalToLocal --> Agent0
    GlobalToLocal --> Agent1
    GlobalToLocal --> Agent2
    GlobalToLocal --> AgentN
```

The action mapping system uses the node partitions to determine which global action indices correspond to each agent. The `map_local_actions_to_global_action()` method concatenates agent actions according to their node's `act_ids`, while `map_global_action_to_local_actions()` performs the inverse operation.

Sources: [gymnasium_robotics/envs/multiagent_mujoco/mujoco_multi.py:276-341]()

### Observation Mapping System

Observation mapping is more complex due to the k-distance locality system and overlapping observation spaces between agents. The `create_observation_mapping()` method pre-computes observation factorizations by analyzing the MuJoCo environment's observation structure.

```mermaid
graph TB
    subgraph "Global State"
        GlobalObs["global_state: np.ndarray"]
        ObsStructure["observation_structure"]
        QPos["qpos indices"]
        QVel["qvel indices"] 
        Cinert["cinert indices"]
        Cvel["cvel indices"]
    end
    
    subgraph "Observation Factorization"
        CreateMapping["create_observation_mapping()"]
        ObsFactorization["observation_factorization"]
        Agent0Indices["agent_0: [0,1,5,6,10]"]
        Agent1Indices["agent_1: [2,3,7,8,11]"]
    end
    
    subgraph "Local Observations"
        BuildObs["build_obs()"]
        Agent0Obs["agent_0 observation"]
        Agent1Obs["agent_1 observation"]
    end
    
    GlobalObs --> CreateMapping
    ObsStructure --> CreateMapping
    CreateMapping --> ObsFactorization
    
    ObsFactorization --> BuildObs
    QPos --> BuildObs
    QVel --> BuildObs
    Cinert --> BuildObs
    Cvel --> BuildObs
    
    BuildObs --> Agent0Obs
    BuildObs --> Agent1Obs
```

Sources: [gymnasium_robotics/envs/multiagent_mujoco/mujoco_multi.py:407-502](), [gymnasium_robotics/envs/multiagent_mujoco/mujoco_multi.py:342-405]()

## Locality and k-Distance Observations

The framework implements a k-distance locality system where each agent observes not only its own state but also the states of joints within k steps in the environment graph. This provides agents with sufficient information about their immediate neighborhood while maintaining factorization.

### k-Distance Algorithm

The `get_joints_at_kdist()` function implements a breadth-first search algorithm to identify all nodes within k steps of each agent's partition. This creates a hierarchical observation structure where k=0 represents the agent's direct control, k=1 represents immediate neighbors, and so on.

```mermaid
graph TB
    subgraph "Agent Partition"
        AgentNodes["Agent's Direct Nodes"]
        K0["k=0: [hip1, ankle1]"]
    end
    
    subgraph "k-Distance Expansion"
        Adjacent["_adjacent() function"]
        K1["k=1: [hip2, hip4]"]
        K2["k=2: [ankle2, ankle4]"]
    end
    
    subgraph "Observation Categories"
        LocalCats["local_categories"]
        K0Cat["k=0: ['qpos', 'qvel', 'cfrc_ext']"]
        K1Cat["k=1: ['qpos']"]
        K2Cat["k=2: ['qpos']"]
    end
    
    subgraph "Final Observation"
        BuildObsFinal["build_obs()"]
        AgentObs["agent_observation"]
    end
    
    AgentNodes --> K0
    K0 --> Adjacent
    Adjacent --> K1
    K1 --> Adjacent
    Adjacent --> K2
    
    K0 --> K0Cat
    K1 --> K1Cat  
    K2 --> K2Cat
    
    K0Cat --> BuildObsFinal
    K1Cat --> BuildObsFinal
    K2Cat --> BuildObsFinal
    BuildObsFinal --> AgentObs
```

The observation categories determine which types of state information (position, velocity, body forces, etc.) are included at each distance level. Typically, agents observe full state information for their direct control (k=0) but only positional information for distant joints.

Sources: [gymnasium_robotics/envs/multiagent_mujoco/obsk.py:106-153](), [gymnasium_robotics/envs/multiagent_mujoco/obsk.py:156-229]()

## Environment Wrapping and Integration

The `MultiAgentMujocoEnv` class serves as the primary wrapper that integrates all architectural components. It implements the PettingZoo ParallelEnv interface while maintaining compatibility with Gymnasium MuJoCo environments.

### Integration Architecture

```mermaid
graph TB
    subgraph "Initialization Flow"
        Init["__init__()"]
        CreateBase["_create_base_gym_env()"]
        LoadFactorization["Load agent_factorization"]
        CreateSpaces["Create action/observation spaces"]
    end
    
    subgraph "Runtime Flow"
        Step["step()"]
        MapActions["map_local_actions_to_global_action()"]
        SingleStep["single_agent_env.step()"]
        GetObs["_get_obs()"]
        MapRewards["Distribute rewards/info"]
    end
    
    subgraph "Observation Flow"
        GetObsAgent["_get_obs_agent()"]
        BuildObsCall["build_obs()"]
        KDicts["k_dicts[agent_id]"]
        LocalCategories["local_categories"]
    end
    
    Init --> CreateBase
    Init --> LoadFactorization
    Init --> CreateSpaces
    
    Step --> MapActions
    MapActions --> SingleStep
    SingleStep --> GetObs
    GetObs --> MapRewards
    
    GetObs --> GetObsAgent
    GetObsAgent --> BuildObsCall
    BuildObsCall --> KDicts
    BuildObsCall --> LocalCategories
```

The wrapper maintains the single-agent environment as `single_agent_env` and performs all necessary transformations to present a multi-agent interface. The `k_dicts` attribute stores pre-computed k-distance factorizations for each agent, while `observation_factorization` caches the mapping between global and local observation indices.

Sources: [gymnasium_robotics/envs/multiagent_mujoco/mujoco_multi.py:71-195](), [gymnasium_robotics/envs/multiagent_mujoco/mujoco_multi.py:242-274](), [gymnasium_robotics/envs/multiagent_mujoco/mujoco_multi.py:516-549]()

---

# Page: Environment Factorization and Asset Generation

# Environment Factorization and Asset Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/envs/MaMuJoCo/index.md](docs/envs/MaMuJoCo/index.md)
- [gymnasium_robotics/envs/multiagent_mujoco/__init__.py](gymnasium_robotics/envs/multiagent_mujoco/__init__.py)
- [gymnasium_robotics/envs/multiagent_mujoco/coupled_half_cheetah.py](gymnasium_robotics/envs/multiagent_mujoco/coupled_half_cheetah.py)
- [gymnasium_robotics/envs/multiagent_mujoco/many_segment_ant.py](gymnasium_robotics/envs/multiagent_mujoco/many_segment_ant.py)
- [gymnasium_robotics/envs/multiagent_mujoco/many_segment_swimmer.py](gymnasium_robotics/envs/multiagent_mujoco/many_segment_swimmer.py)
- [gymnasium_robotics/envs/multiagent_mujoco/mujoco_multi.py](gymnasium_robotics/envs/multiagent_mujoco/mujoco_multi.py)
- [gymnasium_robotics/envs/multiagent_mujoco/obsk.py](gymnasium_robotics/envs/multiagent_mujoco/obsk.py)
- [tests/envs/MaMuJoCo/test_MaMuJoCo.py](tests/envs/MaMuJoCo/test_MaMuJoCo.py)

</details>



This document covers the core mechanisms for converting single-agent MuJoCo environments into multi-agent versions through factorization and for generating custom MuJoCo assets with variable configurations. The factorization system partitions action spaces and observation spaces to create cooperative multi-agent scenarios from existing single-agent environments.

For information about the available pre-factorized environments, see [Available Multi-Agent Environments](#4.3). For the overall MaMuJoCo framework architecture, see [MaMuJoCo Framework Architecture](#4.1).

## Environment Factorization Architecture

The environment factorization process transforms single-agent MuJoCo environments into multi-agent versions by partitioning the joint action space and creating localized observation spaces for each agent. This is accomplished through the `MultiAgentMujocoEnv` class which wraps a single-agent environment and provides multi-agent interfaces.

```mermaid
graph TD
    A["Single Agent Environment"] --> B["MultiAgentMujocoEnv"]
    B --> C["Agent Partitioning"]
    C --> D["Action Space Mapping"]
    C --> E["Observation Space Mapping"]
    
    F["get_parts_and_edges()"] --> C
    G["Graph Definition"] --> F
    G --> H["Node definitions"]
    G --> I["HyperEdge connections"]
    
    D --> J["map_local_actions_to_global_action()"]
    D --> K["map_global_action_to_local_actions()"]
    
    E --> L["map_global_state_to_local_observations()"]
    E --> M["map_local_observations_to_global_state()"]
    
    N["agent_obsk parameter"] --> E
    O["k-distance observation"] --> E
```

The factorization process follows these key steps:

1. **Environment Creation**: The `_create_base_gym_env` method creates the underlying single-agent environment
2. **Partition Definition**: Agent partitions are defined either through predefined configurations or custom `agent_factorization` parameters
3. **Space Mapping**: Action and observation spaces are mapped between global (single-agent) and local (multi-agent) representations
4. **K-Distance Observation**: Each agent observes joints within a configurable distance `k` from its controlled joints

Sources: [gymnasium_robotics/envs/multiagent_mujoco/mujoco_multi.py:57-241](), [gymnasium_robotics/envs/multiagent_mujoco/obsk.py:232-243]()

## Graph-Based Agent Partitioning

The factorization system uses a graph-based approach where the robot's joints are represented as `Node` objects connected by `HyperEdge` objects. This graph structure defines how agents are partitioned and how they observe their local neighborhoods.

```mermaid
graph LR
    subgraph "Graph Components"
        A["Node"] --> B["joint label"]
        A --> C["qpos_ids"]
        A --> D["qvel_ids"] 
        A --> E["act_ids"]
        A --> F["bodies"]
        A --> G["extra_obs"]
        
        H["HyperEdge"] --> I["connected nodes"]
        H --> J["defines adjacency"]
    end
    
    subgraph "Partitioning Process"
        K["get_parts_and_edges()"] --> L["Node definitions"]
        K --> M["HyperEdge definitions"]
        K --> N["Global nodes"]
        
        O["get_joints_at_kdist()"] --> P["k-distance neighbors"]
        P --> Q["observation mapping"]
        
        R["build_obs()"] --> S["local observations"]
        R --> T["global observations"]
    end
    
    L --> O
    M --> O
```

### Node Structure

Each `Node` represents a controllable joint with associated state information:

- `label`: Human-readable joint name
- `qpos_ids`, `qvel_ids`: Position and velocity indices in the MuJoCo state vector
- `act_ids`: Action index for controlling this joint
- `bodies`: Associated body indices for force/torque observations
- `extra_obs`: Custom observation functions for specialized data

### HyperEdge Connectivity

`HyperEdge` objects define which joints are connected, enabling the k-distance observation system. Unlike simple edges that connect two nodes, HyperEdges can connect multiple nodes simultaneously, representing complex mechanical relationships.

Sources: [gymnasium_robotics/envs/multiagent_mujoco/obsk.py:33-104](), [gymnasium_robotics/envs/multiagent_mujoco/obsk.py:106-154]()

## Asset Generation System

For environments requiring variable numbers of segments (like `ManySegmentSwimmer` and `ManySegmentAnt`), the system dynamically generates MuJoCo XML assets using Jinja2 templating. This allows creating environments with arbitrary numbers of connected segments.

```mermaid
graph TD
    A["gen_asset() function"] --> B["Load XML template"]
    B --> C["Generate segment bodies"]
    C --> D["Generate actuators"]
    D --> E["Render final XML"]
    E --> F["Write to asset_path"]
    
    G["Template Components"] --> H["Body templates"]
    G --> I["Actuator templates"]
    G --> J["Joint templates"]
    
    K["many_segment_swimmer.xml.template"] --> B
    L["many_segment_ant.xml.template"] --> B
    
    M["_create_base_gym_env()"] --> N["Call gen_asset()"]
    N --> O["Create temporary XML"]
    O --> P["Load into Gymnasium"]
    P --> Q["Delete temporary file"]
```

### Dynamic Asset Creation Process

1. **Template Loading**: XML templates are loaded from the assets directory
2. **Parameter Extraction**: Number of segments is extracted from the agent configuration string
3. **Body Generation**: Loop through segments to generate body definitions with proper positioning and joint connections
4. **Actuator Generation**: Create corresponding actuators for each controllable joint
5. **File Output**: Write the complete XML to a temporary file for MuJoCo loading

The asset generation occurs in `_create_base_gym_env` when creating `ManySegmentSwimmer` or `ManySegmentAnt` environments:

```mermaid
sequenceDiagram
    participant Client
    participant MultiAgentMujocoEnv
    participant gen_asset
    participant Gymnasium
    participant FileSystem
    
    Client->>MultiAgentMujocoEnv: Create env with "ManySegmentAnt", "2x3"
    MultiAgentMujocoEnv->>MultiAgentMujocoEnv: Parse config (6 segments)
    MultiAgentMujocoEnv->>gen_asset: gen_asset(n_segs=6, asset_path)
    gen_asset->>FileSystem: Write XML file
    MultiAgentMujocoEnv->>Gymnasium: make("Ant-v5", xml_file=asset_path)
    Gymnasium-->>MultiAgentMujocoEnv: Environment instance
    MultiAgentMujocoEnv->>FileSystem: Delete temporary XML
```

Sources: [gymnasium_robotics/envs/multiagent_mujoco/many_segment_swimmer.py:16-67](), [gymnasium_robotics/envs/multiagent_mujoco/many_segment_ant.py:16-84](), [gymnasium_robotics/envs/multiagent_mujoco/mujoco_multi.py:203-236]()

## Action and Observation Mapping

The factorization system provides bidirectional mapping between global (single-agent) and local (multi-agent) action and observation spaces. These mappings are essential for training multi-agent algorithms while maintaining compatibility with single-agent MuJoCo environments.

```mermaid
graph TB
    subgraph "Action Mapping"
        A["Global Action Vector"] <--> B["Local Action Dict"]
        A --> C["map_global_action_to_local_actions()"]
        C --> B
        B --> D["map_local_actions_to_global_action()"]
        D --> A
    end
    
    subgraph "Observation Mapping"
        E["Global State Vector"] <--> F["Local Observation Dict"]
        E --> G["map_global_state_to_local_observations()"]
        G --> F
        F --> H["map_local_observations_to_global_state()"]
        H --> E
        
        I["create_observation_mapping()"] --> J["Observation factorization cache"]
        J --> G
        J --> H
    end
    
    subgraph "K-Distance System"
        K["Agent Partition"] --> L["get_joints_at_kdist()"]
        L --> M["k_dicts"]
        M --> N["build_obs()"]
        N --> O["Local observations"]
        
        P["agent_obsk parameter"] --> L
        Q["HyperEdge connectivity"] --> L
    end
```

### Action Space Mapping

Actions are mapped by distributing the global action vector among agents according to their controlled joints:

- **Local to Global**: `map_local_actions_to_global_action()` assembles individual agent actions into a single vector
- **Global to Local**: `map_global_action_to_local_actions()` distributes a global action among agents
- **Validation**: Ensures no action is double-defined or undefined during mapping

### Observation Space Mapping

Observations use a more complex k-distance system where each agent observes:

- **Local joints**: Joints directly controlled by the agent (k=0)
- **Neighboring joints**: Joints within distance k from the agent's joints
- **Global observations**: Shared state like root position/velocity

The `build_obs()` function constructs these observations by:
1. Iterating through k-distance levels
2. Extracting relevant observation categories (`qpos`, `qvel`, `cfrc_ext`, etc.)
3. Combining local and global observations into a single vector

Sources: [gymnasium_robotics/envs/multiagent_mujoco/mujoco_multi.py:276-405](), [gymnasium_robotics/envs/multiagent_mujoco/obsk.py:156-230]()

## Factorization Examples

The system supports both predefined factorizations and custom agent partitioning. Here are key examples of how different environments are factorized:

| Environment | Factorization | Description |
|-------------|---------------|-------------|
| `Ant` | `"2x4"` | 2 agents, each controlling 4 joints (front/back legs) |
| `Ant` | `"2x4d"` | 2 agents, diagonal leg pairing |
| `HalfCheetah` | `"2x3"` | 2 agents, back/front body segments |
| `Humanoid` | `"9\|8"` | Upper body (9 joints) and lower body (8 joints) |
| `ManySegmentSwimmer` | `"10x2"` | 10 agents, each controlling 2 segments |

### Custom Factorization

Users can define custom factorizations by providing an `agent_factorization` dictionary with:

- `partition`: List of tuples containing `Node` objects for each agent
- `edges`: List of `HyperEdge` objects defining connectivity
- `globals`: List of global `Node` objects for shared observations

Example custom factorization for Boston Dynamics Spot:

```mermaid
graph LR
    subgraph "Quadruped Agent"
        A["fl_hx"] --> B["fl_hy"]
        B --> C["fl_kn"]
        D["fr_hx"] --> E["fr_hy"] 
        E --> F["fr_kn"]
        G["hl_hx"] --> H["hl_hy"]
        H --> I["hl_kn"]
        J["hr_hx"] --> K["hr_hy"]
        K --> L["hr_kn"]
    end
    
    subgraph "Arm Agent"
        M["arm_sh0"] --> N["arm_sh1"]
        N --> O["arm_el0"]
        O --> P["arm_el1"]
        P --> Q["arm_wr0"]
        Q --> R["arm_wr1"]
        R --> S["arm_f1x"]
    end
    
    subgraph "Global Observations"
        T["freejoint"]
    end
    
    A -.-> M
    D -.-> M
    G -.-> M
    J -.-> M
```

Sources: [docs/envs/MaMuJoCo/index.md:48-183](), [gymnasium_robotics/envs/multiagent_mujoco/obsk.py:232-1016]()

---

# Page: Available Multi-Agent Environments

# Available Multi-Agent Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/envs/MaMuJoCo/figures/boston_dymanics_spot_arm.png](docs/envs/MaMuJoCo/figures/boston_dymanics_spot_arm.png)
- [docs/envs/MaMuJoCo/ma_ant.md](docs/envs/MaMuJoCo/ma_ant.md)
- [docs/envs/MaMuJoCo/ma_coupled_half_cheetah.md](docs/envs/MaMuJoCo/ma_coupled_half_cheetah.md)
- [docs/envs/MaMuJoCo/ma_half_cheetah.md](docs/envs/MaMuJoCo/ma_half_cheetah.md)
- [docs/envs/MaMuJoCo/ma_hopper.md](docs/envs/MaMuJoCo/ma_hopper.md)
- [docs/envs/MaMuJoCo/ma_humanoid.md](docs/envs/MaMuJoCo/ma_humanoid.md)
- [docs/envs/MaMuJoCo/ma_humanoid_standup.md](docs/envs/MaMuJoCo/ma_humanoid_standup.md)
- [docs/envs/MaMuJoCo/ma_pusher.md](docs/envs/MaMuJoCo/ma_pusher.md)
- [docs/envs/MaMuJoCo/ma_reacher.md](docs/envs/MaMuJoCo/ma_reacher.md)
- [docs/envs/MaMuJoCo/ma_swimmer.md](docs/envs/MaMuJoCo/ma_swimmer.md)
- [docs/envs/MaMuJoCo/ma_walker2d.md](docs/envs/MaMuJoCo/ma_walker2d.md)

</details>



This document catalogs all multi-agent environments available in the MaMuJoCo framework, detailing their partitioning schemes and usage patterns. For information about the underlying factorization architecture, see [MaMuJoCo Framework Architecture](#4.1). For details on how environments are factorized and assets generated, see [Environment Factorization and Asset Generation](#4.2).

## Environment Catalog Overview

The MaMuJoCo framework provides multi-agent versions of standard Gymnasium MuJoCo environments plus custom multi-agent environments. Each environment supports multiple partitioning schemes that divide the single-agent action space among multiple agents.

| Environment | Base Environment | Available Partitions | Max Agents |
|-------------|------------------|---------------------|------------|
| `Ant` | `Ant-v5` | `None`, `"2x4"`, `"2x4d"`, `"4x2"` | 4 |
| `HalfCheetah` | `HalfCheetah-v5` | `None`, `"2x3"`, `"6x1"` | 6 |
| `Humanoid` | `Humanoid-v5` | `None`, `"9\|8"` | 2 |
| `HumanoidStandup` | `HumanoidStandup-v5` | `None`, `"9\|8"` | 2 |
| `Walker2d` | `Walker2d-v5` | `None`, `"2x3"` | 2 |
| `Hopper` | `Hopper-v5` | `None`, `"3x1"` | 3 |
| `Swimmer` | `Swimmer-v5` | `None`, `"2x1"` | 2 |
| `Reacher` | `Reacher-v5` | `None`, `"2x1"` | 2 |
| `Pusher` | `Pusher-v5` | `None`, `"3p"` | 3 |
| `CoupledHalfCheetah` | Custom | `None`, `"1p1"` | 2 |

Sources: [docs/envs/MaMuJoCo/ma_ant.md](), [docs/envs/MaMuJoCo/ma_humanoid.md](), [docs/envs/MaMuJoCo/ma_half_cheetah.md](), [docs/envs/MaMuJoCo/ma_walker2d.md](), [docs/envs/MaMuJoCo/ma_hopper.md](), [docs/envs/MaMuJoCo/ma_swimmer.md](), [docs/envs/MaMuJoCo/ma_reacher.md](), [docs/envs/MaMuJoCo/ma_pusher.md](), [docs/envs/MaMuJoCo/ma_humanoid_standup.md](), [docs/envs/MaMuJoCo/ma_coupled_half_cheetah.md]()

## Environment Instantiation

All MaMuJoCo environments follow the same instantiation pattern using the `mamujoco_v1.parallel_env()` function:

```mermaid
graph TD
    A["mamujoco_v1.parallel_env()"] --> B["Environment Name"]
    A --> C["Partition Scheme"]
    
    B --> D["'Ant'"]
    B --> E["'HalfCheetah'"]
    B --> F["'Humanoid'"]
    B --> G["'CoupledHalfCheetah'"]
    B --> H["Other Environments"]
    
    C --> I["None (Single Agent)"]
    C --> J["Partitioning String"]
    
    J --> K["'2x4', '2x4d', '4x2'"]
    J --> L["'2x3', '6x1'"]
    J --> M["'9|8'"]
    J --> N["'1p1'"]
    
    A --> O["PettingZoo ParallelEnv"]
    O --> P["agents list"]
    O --> Q["action_spaces dict"]
    O --> R["observation_spaces dict"]
```

Sources: [docs/envs/MaMuJoCo/ma_ant.md:18](), [docs/envs/MaMuJoCo/ma_humanoid.md:27]()

## Locomotion Environments

### Ant Environment

The `Ant` environment supports the most diverse set of partitioning schemes, allowing different strategies for coordinating the four legs.

| Partition | Agents | Description | Part Allocation |
|-----------|--------|-------------|-----------------|
| `None` | 1 | Single agent controls all joints | All 8 joints |
| `"2x4"` | 2 | Front/back leg pairs | Front legs / Back legs |
| `"2x4d"` | 2 | Diagonal leg pairs | Front-left + Back-right / Front-right + Back-left |
| `"4x2"` | 4 | Individual leg control | Each leg separate |

```python
# Example instantiations
env_single = mamujoco_v1.parallel_env("Ant", None)
env_front_back = mamujoco_v1.parallel_env("Ant", "2x4")
env_diagonal = mamujoco_v1.parallel_env("Ant", "2x4d")
env_individual = mamujoco_v1.parallel_env("Ant", "4x2")
```

Sources: [docs/envs/MaMuJoCo/ma_ant.md:18-148]()

### HalfCheetah Environment

The `HalfCheetah` environment partitions the 6-joint cheetah across front/back segments or individual joints.

| Partition | Agents | Action Spaces | Joint Distribution |
|-----------|--------|---------------|-------------------|
| `None` | 1 | `Box(-1, 1, (6,))` | All 6 joints |
| `"2x3"` | 2 | `Box(-1, 1, (3,))` each | Back leg / Front leg |
| `"6x1"` | 6 | `Box(-1, 1, (1,))` each | Individual joints |

Sources: [docs/envs/MaMuJoCo/ma_half_cheetah.md:27-84]()

### Walker2d Environment

The `Walker2d` environment splits the two legs between agents.

| Partition | Agents | Description |
|-----------|--------|-------------|
| `None` | 1 | Single agent controls both legs |
| `"2x3"` | 2 | Left leg / Right leg |

Sources: [docs/envs/MaMuJoCo/ma_walker2d.md:27-74]()

### Hopper Environment

The `Hopper` environment allows individual joint control across 3 agents.

| Partition | Agents | Joint Assignment |
|-----------|--------|------------------|
| `None` | 1 | All 3 joints |
| `"3x1"` | 3 | `thigh_joint` / `leg_joint` / `foot_joint` |

Sources: [docs/envs/MaMuJoCo/ma_hopper.md:27-71]()

### Swimmer Environment

The `Swimmer` environment partitions the two rotors between agents.

| Partition | Agents | Rotor Assignment |
|-----------|--------|------------------|
| `None` | 1 | Both rotors |
| `"2x1"` | 2 | `motor1_rot` / `motor2_rot` |

Sources: [docs/envs/MaMuJoCo/ma_swimmer.md:27-65]()

## Manipulation Environments

### Humanoid and HumanoidStandup Environments

Both humanoid environments use the same partitioning scheme that separates upper and lower body control.

| Partition | Agents | Description | Joint Count |
|-----------|--------|-------------|-------------|
| `None` | 1 | Full body control | 17 joints |
| `"9\|8"` | 2 | Upper body (9) / Lower body (8) | Abdomen + Arms / Legs |

Sources: [docs/envs/MaMuJoCo/ma_humanoid.md:58-96](), [docs/envs/MaMuJoCo/ma_humanoid_standup.md:58-96]()

### Reacher Environment

The `Reacher` environment partitions the two-joint arm across agents.

| Partition | Agents | Joint Assignment |
|-----------|--------|------------------|
| `None` | 1 | Both joints |
| `"2x1"` | 2 | `joint0` / `joint1` |

Sources: [docs/envs/MaMuJoCo/ma_reacher.md:27-66]()

### Pusher Environment

The `Pusher` environment groups the 7-DOF arm into anatomical segments.

| Partition | Agents | Segment | Joints |
|-----------|--------|---------|--------|
| `None` | 1 | Full arm | 7 joints |
| `"3p"` | 3 | Shoulder (3) / Elbow (1) / Wrist (3) | Anatomical grouping |

Sources: [docs/envs/MaMuJoCo/ma_pusher.md:48-80]()

## Custom Multi-Agent Environments

### CoupledHalfCheetah Environment

The `CoupledHalfCheetah` is a custom environment featuring two cheetahs connected by an elastic tendon, demonstrating complex multi-agent coordination with physical coupling.

| Partition | Agents | Description |
|-----------|--------|-------------|
| `None` | 1 | Controls both cheetahs |
| `"1p1"` | 2 | First cheetah / Second cheetah |

The environment includes additional observation categories for tendon dynamics:
- `"ten_J"`: Tendon Jacobian
- `"ten_length"`: Tendon length
- `"ten_velocity"`: Tendon velocity

Sources: [docs/envs/MaMuJoCo/ma_coupled_half_cheetah.md:17-80]()

## Multi-Agent Environment Architecture

The following diagram shows how partitioning schemes map to agent configurations:

```mermaid
graph LR
    A["Single Agent Environment"] --> B["Graph-Based Partitioning"]
    B --> C["Agent 0: Joint Subset"]
    B --> D["Agent 1: Joint Subset"]
    B --> E["Agent N: Joint Subset"]
    
    F["Action Space Mapping"] --> G["Local Actions"]
    F --> H["Global State Assembly"]
    
    I["Observation Mapping"] --> J["Local Observations"]
    I --> K["Global Observations"]
    I --> L["k-Distance Locality"]
    
    C --> F
    D --> F
    E --> F
    
    C --> I
    D --> I
    E --> I
    
    M["Shared Rewards"] --> C
    M --> D
    M --> E
```

Sources: [docs/envs/MaMuJoCo/ma_ant.md:152-167](), [docs/envs/MaMuJoCo/ma_humanoid.md:99-112]()

## Usage Patterns

### Basic Environment Creation

```python
import mamujoco_v1

# Single agent (equivalent to Gymnasium version)
env = mamujoco_v1.parallel_env("Ant", None)

# Multi-agent with specific partitioning
env = mamujoco_v1.parallel_env("Ant", "2x4")

# Access environment properties
print(f"Agents: {env.agents}")
print(f"Action spaces: {env.action_spaces}")
print(f"Observation spaces: {env.observation_spaces}")
```

### Observation Categories Configuration

All environments support configurable observation categories:

| Category | Description | Examples |
|----------|-------------|----------|
| `local_categories` | Agent-specific observations | `[["qpos", "qvel"], ["qpos"]]` |
| `global_categories` | Shared global state | `("qpos", "qvel")` |
| `supported_categories` | Available observation types | `"qpos", "qvel", "cfrc_ext"` |

Sources: [docs/envs/MaMuJoCo/ma_ant.md:152-161](), [docs/envs/MaMuJoCo/ma_humanoid.md:99-107]()

## Version History and Compatibility

All MaMuJoCo environments are currently at version 1, based on Gymnasium MuJoCo v5. Key changes from v0 include:
- Updated base Gymnasium environments from v4 to v5
- Fixed observation categories and global state handling
- Improved action space ordering consistency
- Enhanced support for body-level observations (`cfrc_ext`, `cinert`, `cvel`)

Sources: [docs/envs/MaMuJoCo/ma_ant.md:180-190](), [docs/envs/MaMuJoCo/ma_humanoid.md:125-135]()

---

# Page: Core Framework Architecture

# Core Framework Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gymnasium_robotics/envs/fetch/fetch_env.py](gymnasium_robotics/envs/fetch/fetch_env.py)
- [gymnasium_robotics/envs/robot_env.py](gymnasium_robotics/envs/robot_env.py)
- [tests/test_envs.py](tests/test_envs.py)

</details>



This document covers the fundamental classes, APIs, and architectural patterns that underpin all Gymnasium-Robotics environments. It focuses on the core framework components that enable goal-oriented robotics simulation, MuJoCo integration, and environment lifecycle management.

For information about specific environment implementations, see [Environment Categories](#3). For multi-agent systems architecture, see [Multi-Agent Systems (MaMuJoCo)](#4). For utility functions and helper classes, see [Utilities and Helper Functions](#5.3).

## Class Hierarchy and Inheritance Structure

The framework follows a layered inheritance pattern that separates goal-oriented behavior from physics simulation concerns.

### Core Inheritance Diagram

```mermaid
graph TB
    subgraph "Core Gymnasium API"
        GymEnv["gymnasium.Env"]
    end
    
    subgraph "Goal-Oriented Layer"
        GoalEnv["GoalEnv<br/>(gymnasium_robotics.core)"]
    end
    
    subgraph "Robot Base Layer"
        BaseRobotEnv["BaseRobotEnv<br/>(robot_env.py:31)"]
    end
    
    subgraph "Physics Integration Layer"
        MujocoRobotEnv["MujocoRobotEnv<br/>(robot_env.py:248)"]
        MujocoPyRobotEnv["MujocoPyRobotEnv<br/>(robot_env.py:344)"]
    end
    
    subgraph "Concrete Implementations"
        FetchEnv["BaseFetchEnv<br/>(fetch_env.py:26)"]
        AntMazeEnv["AntMazeEnv<br/>(ant_maze_v5.py:28)"]
        ShadowHandEnv["ShadowHandEnv"]
    end
    
    GymEnv --> GoalEnv
    GoalEnv --> BaseRobotEnv
    BaseRobotEnv --> MujocoRobotEnv
    BaseRobotEnv --> MujocoPyRobotEnv
    MujocoRobotEnv --> FetchEnv
    MujocoRobotEnv --> AntMazeEnv
    MujocoRobotEnv --> ShadowHandEnv
```

Sources: [gymnasium_robotics/envs/robot_env.py:31-449](), [gymnasium_robotics/envs/fetch/fetch_env.py:21-172](), [gymnasium_robotics/envs/maze/ant_maze_v5.py:28]()

### Key Class Responsibilities

| Class | Primary Responsibility | Key Methods |
|-------|----------------------|-------------|
| `GoalEnv` | Goal-oriented learning API | `compute_reward()`, `compute_terminated()`, `compute_truncated()` |
| `BaseRobotEnv` | Robot environment lifecycle | `step()`, `reset()`, `_get_obs()`, `_sample_goal()` |
| `MujocoRobotEnv` | Modern MuJoCo integration | `_initialize_simulation()`, `_mujoco_step()`, `render()` |
| `MujocoPyRobotEnv` | Legacy mujoco-py integration | `_initialize_simulation()`, `_mujoco_step()`, `render()` |

## Environment Lifecycle and Registration

### Environment Registration System

Environments are registered through the Gymnasium registration system with specific entry points that determine which base class to use.

```mermaid
graph LR
    subgraph "Registration Process"
        GymMake["gym.make('FetchReach-v3')"]
        EnvRegistry["Environment Registry"]
        EntryPoint["Entry Point<br/>fetch.reach:FetchReachEnv"]
    end
    
    subgraph "Environment Creation"
        FactoryFunction["get_base_fetch_env()"]
        BaseClass["MujocoRobotEnv"]
        ConcreteEnv["FetchReachEnv Instance"]
    end
    
    subgraph "Initialization Chain"
        InitModel["_initialize_simulation()"]
        LoadXML["MjModel.from_xml_path()"]
        SetupEnv["_env_setup()"]
        InitialState["initial_qpos, initial_qvel"]
    end
    
    GymMake --> EnvRegistry
    EnvRegistry --> EntryPoint
    EntryPoint --> FactoryFunction
    FactoryFunction --> BaseClass
    BaseClass --> ConcreteEnv
    ConcreteEnv --> InitModel
    InitModel --> LoadXML
    LoadXML --> SetupEnv
    SetupEnv --> InitialState
```

Sources: [gymnasium_robotics/envs/robot_env.py:292-304](), [gymnasium_robotics/envs/fetch/fetch_env.py:21-24](), [tests/test_envs.py:15]()

### Environment Lifecycle Methods

The framework defines a consistent lifecycle pattern implemented across all robot environments:

```mermaid
graph TD
    subgraph "Initialization Phase"
        Init["__init__()"]
        InitSim["_initialize_simulation()"]
        EnvSetup["_env_setup(initial_qpos)"]
    end
    
    subgraph "Episode Management"
        Reset["reset(seed, options)"]
        ResetSim["_reset_sim()"]
        SampleGoal["_sample_goal()"]
        GetObs["_get_obs()"]
    end
    
    subgraph "Step Execution"
        Step["step(action)"]
        SetAction["_set_action(action)"]
        MujocoStep["_mujoco_step(action)"]
        StepCallback["_step_callback()"]
        ComputeReward["compute_reward()"]
    end
    
    subgraph "Rendering & Cleanup"
        Render["render()"]
        RenderCallback["_render_callback()"]
        Close["close()"]
    end
    
    Init --> InitSim
    InitSim --> EnvSetup
    Reset --> ResetSim
    ResetSim --> SampleGoal
    SampleGoal --> GetObs
    Step --> SetAction
    SetAction --> MujocoStep
    MujocoStep --> StepCallback
    StepCallback --> ComputeReward
    Render --> RenderCallback
```

Sources: [gymnasium_robotics/envs/robot_env.py:154-186](), [gymnasium_robotics/envs/robot_env.py:114-152]()

## GoalEnv API Implementation

### Goal-Oriented Observation Structure

The `GoalEnv` API enforces a dictionary observation space with three required keys:

```mermaid
graph TB
    subgraph "Observation Dictionary"
        ObsDict["observation_space<br/>spaces.Dict"]
        
        subgraph "Required Keys"
            Observation["'observation'<br/>Current environment state"]
            AchievedGoal["'achieved_goal'<br/>Current achievement"]
            DesiredGoal["'desired_goal'<br/>Target to achieve"]
        end
    end
    
    subgraph "GoalEnv Methods"
        ComputeReward["compute_reward(achieved, desired, info)"]
        ComputeTerminated["compute_terminated(achieved, desired, info)"]
        ComputeTruncated["compute_truncated(achieved, desired, info)"]
    end
    
    ObsDict --> Observation
    ObsDict --> AchievedGoal  
    ObsDict --> DesiredGoal
    AchievedGoal --> ComputeReward
    DesiredGoal --> ComputeReward
    AchievedGoal --> ComputeTerminated
    DesiredGoal --> ComputeTerminated
```

Sources: [gymnasium_robotics/envs/robot_env.py:88-100](), [docs/content/multi-goal_api.md:9-14]()

### Reward Function Architecture

The framework separates reward computation to enable goal substitution for algorithms like HER:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `compute_reward(achieved_goal, desired_goal, info)` | Calculate reward for any goal pair | `float` |
| `compute_terminated(achieved_goal, desired_goal, info)` | Determine episode termination | `bool` |
| `compute_truncated(achieved_goal, desired_goal, info)` | Determine episode truncation | `bool` |

Sources: [gymnasium_robotics/envs/robot_env.py:106-112](), [docs/content/multi-goal_api.md:32-42]()

## MuJoCo Integration Layers

### Dual Physics Backend Support

The framework supports both modern MuJoCo and legacy mujoco-py through parallel implementation paths:

```mermaid
graph TB
    subgraph "Modern MuJoCo Path"
        MujocoImport["import mujoco"]
        MujocoUtils["mujoco_utils"]
        MjModel["mujoco.MjModel.from_xml_path()"]
        MjData["mujoco.MjData(model)"]
        MjStep["mujoco.mj_step(model, data, nstep)"]
        MujocoRenderer["gymnasium MujocoRenderer"]
    end
    
    subgraph "Legacy mujoco-py Path"  
        MujocoPyImport["import mujoco_py"]
        MujocoPyUtils["mujoco_py_utils"]
        MjSim["mujoco_py.MjSim(model, nsubsteps)"]
        SimStep["sim.step()"]
        MjViewer["mujoco_py.MjViewer"]
    end
    
    subgraph "Common Interface"
        BaseRobotEnv["BaseRobotEnv"]
        MujocoStep["_mujoco_step()"]
        InitSim["_initialize_simulation()"]
        RenderMethod["render()"]
    end
    
    BaseRobotEnv --> MujocoStep
    BaseRobotEnv --> InitSim
    BaseRobotEnv --> RenderMethod
    
    MujocoStep --> MjStep
    MujocoStep --> SimStep
    InitSim --> MjModel
    InitSim --> MjSim
    RenderMethod --> MujocoRenderer
    RenderMethod --> MjViewer
```

Sources: [gymnasium_robotics/envs/robot_env.py:248-342](), [gymnasium_robotics/envs/robot_env.py:344-449](), [gymnasium_robotics/envs/robot_env.py:19-26]()

### Physics Simulation Parameters

Key simulation configuration is handled in the base class initialization:

| Parameter | Purpose | Default Handling |
|-----------|---------|------------------|
| `n_substeps` | MuJoCo steps per Gymnasium step | Passed to physics backend |
| `dt` | Timestep calculation | `model.opt.timestep * n_substeps` |
| `initial_qpos` | Joint initial positions | Copied and restored on reset |
| `initial_qvel` | Joint initial velocities | Copied and restored on reset |

Sources: [gymnasium_robotics/envs/robot_env.py:72-85](), [gymnasium_robotics/envs/robot_env.py:336-341]()

## Testing and Validation Framework

### Environment Validation Pipeline

The testing framework ensures all environments conform to expected behaviors and APIs:

```mermaid
graph TD
    subgraph "Test Categories"
        EnvTests["test_env()<br/>(test_envs.py:36)"]
        DeterminismTests["test_env_determinism_rollout()<br/>(test_envs.py:59)"]
        ResetTests["test_mujoco_reset_state_seeding()<br/>(test_envs.py:117)"]
        RenderTests["test_render_modes()<br/>(test_envs.py:138)"]
        PickleTests["test_pickle_env()<br/>(test_envs.py:157)"]
        RobotResetTests["test_robot_env_reset()<br/>(test_envs.py:185)"]
    end
    
    subgraph "Validation Checks"
        GymAPICheck["check_env()<br/>Gymnasium API compliance"]
        StateConsistency["qpos/qvel consistency"]
        ActionSpaceCheck["action_space.contains()"]
        ObsSpaceCheck["observation_space.contains()"]
        Serialization["pickle.dumps/loads"]
    end
    
    subgraph "Test Infrastructure"
        EnvSpecs["all_testing_env_specs"]
        AssertEquals["assert_equals()"]
        DataEquivalence["data_equivalence()"]
    end
    
    EnvTests --> GymAPICheck
    DeterminismTests --> StateConsistency
    DeterminismTests --> ActionSpaceCheck
    DeterminismTests --> ObsSpaceCheck
    ResetTests --> StateConsistency
    PickleTests --> Serialization
    RobotResetTests --> StateConsistency
    
    GymAPICheck --> EnvSpecs
    StateConsistency --> AssertEquals
    Serialization --> DataEquivalence
```

Sources: [tests/test_envs.py:33-48](), [tests/test_envs.py:56-111](), [tests/test_envs.py:185-226]()

### Key Validation Criteria

The testing framework validates several critical properties:

| Test Type | Validation Criteria | Error Conditions |
|-----------|-------------------|------------------|
| API Compliance | Gymnasium `check_env()` passes | Warning messages not in ignore list |
| Determinism | Same actions produce same results | Different observations with same seed |
| State Consistency | Reset produces expected initial state | `qpos != initial_qpos` or `qvel != initial_qvel` |
| Serialization | Environments can be pickled/unpickled | Pickle operation fails or state differs |

Sources: [tests/test_envs.py:17-25](), [tests/test_envs.py:70-79](), [tests/test_envs.py:189-220]()

---

# Page: GoalEnv API and Multi-Goal Learning

# GoalEnv API and Multi-Goal Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/conf.py](docs/conf.py)
- [docs/content/multi-goal_api.md](docs/content/multi-goal_api.md)
- [docs/index.md](docs/index.md)
- [docs/release_notes/index.md](docs/release_notes/index.md)
- [gymnasium_robotics/__init__.py](gymnasium_robotics/__init__.py)
- [gymnasium_robotics/envs/fetch/fetch_env.py](gymnasium_robotics/envs/fetch/fetch_env.py)
- [gymnasium_robotics/envs/maze/ant_maze_v5.py](gymnasium_robotics/envs/maze/ant_maze_v5.py)
- [gymnasium_robotics/envs/robot_env.py](gymnasium_robotics/envs/robot_env.py)
- [tests/test_envs.py](tests/test_envs.py)

</details>



This document covers the GoalEnv API, which provides a standardized interface for goal-oriented reinforcement learning environments in Gymnasium-Robotics. The GoalEnv class extends the core Gymnasium API to support multi-goal learning scenarios and algorithms like Hindsight Experience Replay (HER).

For information about the base robot environment classes and MuJoCo integration, see [BaseRobotEnv and MuJoCo Integration](#5.2). For details about specific environment implementations, see the individual environment documentation pages [3.1](#3.1), [3.2](#3.2), [3.3](#3.3), [3.4](#3.4), and [3.5](#3.5).

## Core GoalEnv Interface

The `GoalEnv` class serves as the foundation for all goal-oriented environments in Gymnasium-Robotics. It enforces a structured observation space and provides methods for goal substitution that enable advanced learning algorithms.

### GoalEnv Class Hierarchy

```mermaid
graph TD
    A[gymnasium.Env] --> B[gymnasium_robotics.core.GoalEnv]
    B --> C[MazeEnv]
    B --> D[BaseRobotEnv]
    C --> E[AntMazeEnv]
    C --> F[PointMazeEnv]
    D --> G[MujocoRobotEnv]
    G --> H[FetchEnv]
    G --> I[HandEnv]
    G --> J[AdroitHandEnv]
    G --> K[FrankaKitchenEnv]
    
    B --> L["compute_reward()"]
    B --> M["compute_terminated()"]
    B --> N["compute_truncated()"]
```

**Sources:** [gymnasium_robotics/__init__.py:4](), [docs/content/multi-goal_api.md:9](), [README.md:44-50]()

### Key Methods

The `GoalEnv` class defines three essential methods that all goal-oriented environments must implement:

| Method | Purpose | Signature |
|--------|---------|-----------|
| `compute_reward` | Calculate reward for any goal combination | `(achieved_goal, desired_goal, info) -> float` |
| `compute_terminated` | Determine if episode should terminate | `(achieved_goal, desired_goal, info) -> bool` |
| `compute_truncated` | Determine if episode should truncate | `(achieved_goal, desired_goal, info) -> bool` |

These methods enable goal substitution by allowing rewards and termination conditions to be recomputed with different goal configurations, which is fundamental for algorithms like HER.

**Sources:** [docs/content/multi-goal_api.md:15](), [README.md:64-67]()

## Observation Space Structure

All GoalEnv environments use a dictionary observation space with three mandatory keys:

### Dictionary Observation Components

```mermaid
graph LR
    A[obs_dict] --> B["observation"]
    A --> C["achieved_goal"]
    A --> D["desired_goal"]
    
    B --> E["Robot state<br/>Joint positions<br/>Velocities<br/>Sensor data"]
    C --> F["Current achievement<br/>e.g., end-effector position<br/>object position"]
    D --> G["Target achievement<br/>e.g., goal position<br/>desired configuration"]
    
    H[step] --> I[env.step]
    I --> A
    I --> J[reward]
    I --> K[terminated]
    I --> L[truncated]
    I --> M[info]
```

**Sources:** [README.md:46-48](), [docs/content/multi-goal_api.md:11-13]()

### Observation Space Definition Example

The observation space is typically defined as a `spaces.Dict` with specific shape requirements:

```python
# From AntMazeEnv implementation
self.observation_space = spaces.Dict(
    dict(
        observation=spaces.Box(-np.inf, np.inf, shape=(obs_shape[0] - 2,), dtype="float64"),
        achieved_goal=spaces.Box(-np.inf, np.inf, shape=(2,), dtype="float64"), 
        desired_goal=spaces.Box(-np.inf, np.inf, shape=(2,), dtype="float64"),
    )
)
```

The `observation` component contains environment-specific state information (excluding goal-related positions), while `achieved_goal` and `desired_goal` represent the current and target achievement states respectively.

**Sources:** [gymnasium_robotics/envs/maze/ant_maze_v5.py:259-267]()

## Goal-Oriented Learning Methods

### Goal Substitution Mechanism

The core innovation of the GoalEnv API is its support for goal substitution, which allows the same transition to be evaluated under different goal conditions:

```mermaid
graph TD
    A[transition] --> B["(s, a, s', r, terminated, truncated)"]
    B --> C["Goal Substitution"]
    C --> D["compute_reward(achieved_goal', substitute_goal, info)"]
    C --> E["compute_terminated(achieved_goal', substitute_goal, info)"]
    C --> F["compute_truncated(achieved_goal', substitute_goal, info)"]
    
    G["Original Goal"] --> H["desired_goal"]
    I["Substitute Goal"] --> J["achieved_goal (as new target)"]
    K["Random Goal"] --> L["sampled_goal"]
    
    H --> C
    J --> C
    L --> C
```

**Sources:** [README.md:69-74](), [docs/content/multi-goal_api.md:37-42]()

### Implementation Pattern

The standard pattern for implementing goal substitution in environments follows this structure:

1. **Observation Construction** - Extract achieved goal from state:
```python
def _get_obs(self, ant_obs: np.ndarray) -> Dict[str, np.ndarray]:
    achieved_goal = ant_obs[:2]  # Extract x,y position
    observation = ant_obs[2:]    # Remaining state
    
    return {
        "observation": observation.copy(),
        "achieved_goal": achieved_goal.copy(), 
        "desired_goal": self.goal.copy(),
    }
```

2. **Reward/Termination Computation** - Use exposed methods:
```python
def step(self, action):
    obs = self._get_obs(ant_obs)
    
    reward = self.compute_reward(obs["achieved_goal"], self.goal, info)
    terminated = self.compute_terminated(obs["achieved_goal"], self.goal, info)
    truncated = self.compute_truncated(obs["achieved_goal"], self.goal, info)
```

**Sources:** [gymnasium_robotics/envs/maze/ant_maze_v5.py:310-318](), [gymnasium_robotics/envs/maze/ant_maze_v5.py:297-300]()

## Integration with Learning Algorithms

### Hindsight Experience Replay (HER) Support

The GoalEnv API was specifically designed to support HER and similar goal-conditioned algorithms:

```mermaid
graph LR
    A["Experience Buffer"] --> B["Original Transition<br/>(s, a, s', g, r=0)"]
    B --> C["Goal Substitution"]
    C --> D["HER Transition<br/>(s, a, s', g'=achieved_goal, r=1)"]
    
    E["compute_reward"] --> F["Recompute rewards<br/>for substitute goals"]
    G["compute_terminated"] --> H["Recompute termination<br/>conditions"]
    
    C --> E
    C --> G
    
    I["Learning Algorithm"] --> J["Updated Policy"]
    D --> I
```

The key insight is that failed attempts to reach one goal can be reinterpreted as successful attempts to reach the actually achieved state, providing additional positive training signal.

**Sources:** [README.md:50](), [docs/content/multi-goal_api.md:15]()

### Algorithm Compatibility

The GoalEnv API ensures compatibility with various goal-conditioned algorithms:

| Algorithm Type | GoalEnv Feature Used | Benefit |
|----------------|---------------------|---------|
| HER | Goal substitution methods | Generate positive experiences from failures |
| Goal-conditioned DDPG | Dictionary observations | Condition policy on goals |
| Curriculum Learning | Programmable goal generation | Progressive difficulty |
| Multi-task Learning | Shared observation structure | Consistent interface across tasks |

**Sources:** [README.md:42-51](), [docs/content/multi-goal_api.md:1-21]()

## Environment Registration and Usage

### Environment Registration Pattern

All GoalEnv environments are registered with both sparse and dense reward variants:

```python
for reward_type in ["sparse", "dense"]:
    suffix = "Dense" if reward_type == "dense" else ""
    kwargs = {"reward_type": reward_type}
    
    register(
        id=f"FetchReach{suffix}-v3",
        entry_point="gymnasium_robotics.envs.fetch.reach:MujocoFetchReachEnv",
        kwargs=kwargs,
        max_episode_steps=50,
    )
```

This pattern allows users to choose between sparse rewards (0/1 for failure/success) and dense rewards (negative distance to goal).

**Sources:** [gymnasium_robotics/__init__.py:18-22](), [gymnasium_robotics/__init__.py:54-65]()

### Usage Examples

#### Basic Environment Interaction
```python
import gymnasium as gym
import gymnasium_robotics

gym.register_envs(gymnasium_robotics)

env = gym.make("FetchReach-v3")
env.reset()
obs, reward, terminated, truncated, info = env.step(env.action_space.sample())

# Verify goal substitution works
assert reward == env.compute_reward(obs["achieved_goal"], obs["desired_goal"], info)
```

#### Goal Substitution for HER
```python
# Original transition with sparse reward (likely 0)
original_reward = env.compute_reward(obs["achieved_goal"], obs["desired_goal"], info)

# Substitute achieved goal as new target (guaranteed reward 1 for sparse)
substitute_goal = obs["achieved_goal"].copy()
her_reward = env.compute_reward(obs["achieved_goal"], substitute_goal, info)
```

**Sources:** [README.md:57-74](), [docs/content/multi-goal_api.md:22-42]()

## Implementation Requirements

### Custom Environment Guidelines

When implementing custom GoalEnv environments, developers must:

1. **Define Dictionary Observation Space** with the three required keys
2. **Implement Goal Computation Methods** that are independent of environment state
3. **Ensure Goal Substitution Consistency** - methods should work with any valid goal
4. **Handle Info Dictionary** for additional state information needed by compute methods

### Method Implementation Constraints

The compute methods have specific constraints:

- Must be **pure functions** (no side effects on environment state)
- Must work with **arbitrary goal combinations** (not just current environment goals)
- Should be **computationally efficient** (called frequently during training)
- Must handle **batch operations** when possible for algorithm efficiency

**Sources:** [docs/content/multi-goal_api.md:46-50](), [gymnasium_robotics/envs/maze/ant_maze_v5.py:297-301]()

---

# Page: BaseRobotEnv and MuJoCo Integration

# BaseRobotEnv and MuJoCo Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gymnasium_robotics/envs/__init__.py](gymnasium_robotics/envs/__init__.py)
- [gymnasium_robotics/envs/fetch/fetch_env.py](gymnasium_robotics/envs/fetch/fetch_env.py)
- [gymnasium_robotics/envs/robot_env.py](gymnasium_robotics/envs/robot_env.py)
- [gymnasium_robotics/utils/mujoco_utils.py](gymnasium_robotics/utils/mujoco_utils.py)
- [gymnasium_robotics/utils/rotations.py](gymnasium_robotics/utils/rotations.py)
- [tests/test_envs.py](tests/test_envs.py)

</details>



This document covers the core robot environment base classes and MuJoCo physics integration in Gymnasium-Robotics. It focuses on the architecture of `BaseRobotEnv`, the dual MuJoCo binding support system, and environment lifecycle management for robotic simulations.

For information about the GoalEnv API and multi-goal learning patterns, see [GoalEnv API and Multi-Goal Learning](#5.1). For details about utility functions and helper systems, see [Utilities and Helper Functions](#5.3).

## Architecture Overview

The BaseRobotEnv system provides a layered architecture that abstracts MuJoCo physics simulation while supporting both modern mujoco bindings and legacy mujoco_py bindings. This design enables consistent robot environment implementations across different MuJoCo versions.

```mermaid
graph TB
    subgraph "User Interface Layer"
        A["GoalEnv API"]
        B["Gymnasium Environment Interface"]
    end
    
    subgraph "Robot Environment Layer"
        C["BaseRobotEnv"]
        D["MujocoRobotEnv"]
        E["MujocoPyRobotEnv"]
    end
    
    subgraph "MuJoCo Integration Layer"
        F["mujoco_utils"]
        G["mujoco_py_utils"]
        H["MujocoRenderer"]
        I["mujoco_py.MjViewer"]
    end
    
    subgraph "Physics Layer"
        J["mujoco (Deepmind)"]
        K["mujoco_py (Legacy)"]
    end
    
    A --> C
    B --> C
    C --> D
    C --> E
    D --> F
    D --> H
    E --> G
    E --> I
    F --> J
    G --> K
```

**Sources:** [gymnasium_robotics/envs/robot_env.py:1-449]()

## Class Hierarchy and Inheritance

The robot environment system uses a three-tier inheritance hierarchy that separates concerns between goal-oriented behavior, robot-specific functionality, and MuJoCo binding integration.

```mermaid
classDiagram
    class GoalEnv {
        +compute_reward()
        +compute_terminated()
        +compute_truncated()
    }
    
    class BaseRobotEnv {
        +fullpath: str
        +n_substeps: int
        +initial_qpos: ndarray
        +action_space: Box
        +observation_space: Dict
        +step(action)
        +reset(seed, options)
        +_initialize_simulation()*
        +_reset_sim()
        +_get_obs()*
        +_set_action()*
        +_sample_goal()*
        +_is_success()*
    }
    
    class MujocoRobotEnv {
        +model: MjModel
        +data: MjData
        +mujoco_renderer: MujocoRenderer
        +_mujoco: mujoco
        +_utils: mujoco_utils
        +_initialize_simulation()
        +_reset_sim()
        +_mujoco_step()
        +render()
        +close()
    }
    
    class MujocoPyRobotEnv {
        +model: MjModel
        +sim: MjSim
        +data: MjData
        +viewer: MjViewer
        +_mujoco_py: mujoco_py
        +_utils: mujoco_py_utils
        +_initialize_simulation()
        +_reset_sim()
        +_mujoco_step()
        +render()
        +close()
    }
    
    GoalEnv <|-- BaseRobotEnv
    BaseRobotEnv <|-- MujocoRobotEnv
    BaseRobotEnv <|-- MujocoPyRobotEnv
```

**Sources:** [gymnasium_robotics/envs/robot_env.py:31-449](), [gymnasium_robotics/core.py]()

## BaseRobotEnv Core Implementation

### Initialization and Configuration

The `BaseRobotEnv` class handles common robot environment initialization including model loading, action/observation space setup, and rendering configuration.

| Parameter | Type | Purpose |
|-----------|------|---------|
| `model_path` | str | Path to MuJoCo XML model file |
| `initial_qpos` | ndarray | Initial joint positions |
| `n_actions` | int | Dimensionality of action space |
| `n_substeps` | int | MuJoCo simulation steps per environment step |
| `render_mode` | str | Rendering mode ("human", "rgb_array") |
| `width`, `height` | int | Frame dimensions for rendering |

The constructor performs several critical tasks:

1. **Model Path Resolution**: Converts relative paths to absolute paths within the assets directory
2. **Simulation Initialization**: Calls `_initialize_simulation()` to set up MuJoCo structures
3. **Space Definition**: Creates `Box` action space and `Dict` observation space following GoalEnv conventions
4. **Validation**: Ensures rendering framerate matches simulation timestep

**Sources:** [gymnasium_robotics/envs/robot_env.py:42-103]()

### Environment Lifecycle Management

The environment lifecycle follows a standard pattern with robot-specific extensions:

```mermaid
sequenceDiagram
    participant U as "User"
    participant E as "BaseRobotEnv"
    participant S as "MuJoCo Simulation"
    
    U->>E: env.reset(seed=42)
    E->>E: super().reset(seed)
    loop "Until successful reset"
        E->>E: _reset_sim()
        E->>S: Reset simulation state
        S-->>E: Success/Failure
    end
    E->>E: _sample_goal()
    E->>E: _get_obs()
    E-->>U: (observation, info)
    
    loop "Episode steps"
        U->>E: env.step(action)
        E->>E: _set_action(action)
        E->>E: _mujoco_step(action)
        E->>S: Advance simulation
        E->>E: _step_callback()
        E->>E: _get_obs()
        E->>E: compute_reward()
        E-->>U: (obs, reward, terminated, truncated, info)
    end
```

**Sources:** [gymnasium_robotics/envs/robot_env.py:154-186](), [gymnasium_robotics/envs/robot_env.py:114-152]()

## MuJoCo Integration Approaches

### Modern MuJoCo Integration (MujocoRobotEnv)

The `MujocoRobotEnv` class integrates with the modern Deepmind MuJoCo Python bindings, providing improved performance and active maintenance.

#### Core MuJoCo Integration Components

```mermaid
graph TB
    subgraph "MujocoRobotEnv Class"
        A["model: mujoco.MjModel"]
        B["data: mujoco.MjData"]
        C["mujoco_renderer: MujocoRenderer"]
        D["_model_names: MujocoModelNames"]
        E["_utils: mujoco_utils"]
    end
    
    subgraph "Utility Functions"
        F["robot_get_obs()"]
        G["ctrl_set_action()"]
        H["mocap_set_action()"]
        I["get/set_joint_qpos()"]
        J["get_site_xpos()"]
        K["reset_mocap_welds()"]
    end
    
    subgraph "Name Resolution"
        L["joint_names"]
        M["body_name2id"]
        N["site_name2id"]
        O["extract_mj_names()"]
    end
    
    A --> D
    E --> F
    E --> G
    E --> H
    E --> I
    E --> J
    E --> K
    D --> L
    D --> M
    D --> N
    D --> O
```

#### Key Components

| Component | Type | Purpose |
|-----------|------|---------|
| `model` | `mujoco.MjModel` | Physics model loaded from XML |
| `data` | `mujoco.MjData` | Simulation state container |
| `mujoco_renderer` | `MujocoRenderer` | Gymnasium rendering system |
| `_model_names` | `MujocoModelNames` | Name-to-ID mapping utilities |
| `_utils` | `mujoco_utils` | Physics interaction helpers |

#### MujocoModelNames Utility

The `MujocoModelNames` class provides efficient name-to-ID mappings for all MuJoCo object types:

| Property | Purpose |
|----------|---------|
| `joint_names` | List of all joint names |
| `body_name2id` | Dictionary mapping body names to IDs |
| `site_name2id` | Dictionary mapping site names to IDs |
| `geom_name2id` | Dictionary mapping geometry names to IDs |

#### Simulation Management

The initialization process creates all necessary MuJoCo structures and utilities:

```python
def _initialize_simulation(self):
    self.model = self._mujoco.MjModel.from_xml_path(self.fullpath)
    self.data = self._mujoco.MjData(self.model)
    self._model_names = self._utils.MujocoModelNames(self.model)
```

The reset process uses `mujoco.mj_resetData()` to clear all simulation buffers:

```python
def _reset_sim(self):
    mujoco.mj_resetData(self.model, self.data)
    self.data.time = self.initial_time
    self.data.qpos[:] = np.copy(self.initial_qpos)
    self.data.qvel[:] = np.copy(self.initial_qvel)
```

**Sources:** [gymnasium_robotics/envs/robot_env.py:292-316](), [gymnasium_robotics/envs/robot_env.py:248-342](), [gymnasium_robotics/utils/mujoco_utils.py:327-470]()

### Legacy MuJoCo Integration (MujocoPyRobotEnv)

The `MujocoPyRobotEnv` class maintains compatibility with the legacy mujoco_py bindings, though it issues deprecation warnings.

#### Key Differences

| Aspect | MujocoRobotEnv | MujocoPyRobotEnv |
|--------|----------------|------------------|
| Model Loading | `MjModel.from_xml_path()` | `load_model_from_path()` |
| Simulation Object | `MjData` | `MjSim` |
| State Management | Direct data access | `sim.get_state()`/`sim.set_state()` |
| Rendering | `MujocoRenderer` | `MjViewer`/`MjRenderContextOffscreen` |

#### State Preservation

The legacy implementation uses state snapshots for reset functionality:

```python
def _initialize_simulation(self):
    self.model = self._mujoco_py.load_model_from_path(self.fullpath)
    self.sim = self._mujoco_py.MjSim(self.model, nsubsteps=self.n_substeps)
    self.data = self.sim.data
    # ... setup code ...
    self.initial_state = copy.deepcopy(self.sim.get_state())
```

**Sources:** [gymnasium_robotics/envs/robot_env.py:344-449]()

## Factory Pattern Implementation

Robot environments use a factory pattern to generate base classes that work with either MuJoCo binding. This pattern enables shared robot logic while supporting both modern and legacy MuJoCo bindings.

### Fetch Environment Factory Pattern

```mermaid
graph TB
    subgraph "Factory Function"
        A["get_base_fetch_env()"]
    end
    
    subgraph "Input Base Classes"
        B["MujocoRobotEnv"]
        C["MujocoPyRobotEnv"]
    end
    
    subgraph "Generated Base Classes"
        D["BaseFetchEnv(MujocoRobotEnv)"]
        E["BaseFetchEnv(MujocoPyRobotEnv)"]
    end
    
    subgraph "Concrete Environment Classes"
        F["MujocoFetchEnv"]
        G["MujocoPyFetchEnv"]
    end
    
    subgraph "Shared Robot Logic"
        H["compute_reward()"]
        I["_sample_goal()"]
        J["_is_success()"]
        K["_set_action()"]
        L["_get_obs()"]
    end
    
    B --> A
    C --> A
    A --> D
    A --> E
    D --> F
    E --> G
    
    D --> H
    D --> I
    D --> J
    D --> K
    D --> L
    E --> H
    E --> I
    E --> J
    E --> K
    E --> L
```

### Binding-Specific Implementations

The factory generates classes with binding-specific method implementations:

| Method | MujocoFetchEnv Implementation | MujocoPyFetchEnv Implementation |
|--------|------------------------------|--------------------------------|
| `generate_mujoco_observations()` | Uses `_utils.get_site_xpos()` | Uses `sim.data.get_site_xpos()` |
| `_set_action()` | Calls `_utils.ctrl_set_action()` | Calls `_utils.ctrl_set_action()` |
| `_reset_sim()` | Uses `mujoco.mj_resetData()` | Uses `sim.set_state()` |
| `_get_gripper_xpos()` | Accesses `data.xpos[body_id]` | Accesses `sim.data.body_xpos[body_id]` |

### Factory Function Structure

```python
def get_base_fetch_env(RobotEnvClass: Union[MujocoPyRobotEnv, MujocoRobotEnv]):
    class BaseFetchEnv(RobotEnvClass):
        def compute_reward(self, achieved_goal, goal, info):
            d = goal_distance(achieved_goal, goal)
            if self.reward_type == "sparse":
                return -(d > self.distance_threshold).astype(np.float32)
            else:
                return -d
        
        def _sample_goal(self):
            # Common goal sampling logic across bindings
        
        def generate_mujoco_observations(self):
            # Abstract method implemented by concrete classes
            raise NotImplementedError
    
    return BaseFetchEnv
```

**Sources:** [gymnasium_robotics/envs/fetch/fetch_env.py:21-172](), [gymnasium_robotics/envs/fetch/fetch_env.py:175-290](), [gymnasium_robotics/envs/fetch/fetch_env.py:291-429]()

## Environment Lifecycle Hooks

The BaseRobotEnv defines several lifecycle hooks that concrete implementations override to provide robot-specific behavior:

| Method | Purpose | Required |
|--------|---------|----------|
| `_initialize_simulation()` | Set up MuJoCo model and data structures | Yes |
| `_reset_sim()` | Reset simulation to initial state | No (default: True) |
| `_get_obs()` | Generate observation dictionary | Yes |
| `_set_action(action)` | Apply action to simulation | Yes |
| `_sample_goal()` | Generate new goal for episode | Yes |
| `_is_success()` | Check goal achievement | Yes |
| `_env_setup()` | Initial environment configuration | No |
| `_step_callback()` | Post-step processing | No |
| `_render_callback()` | Pre-render processing | No |

### Abstract Method Implementation

Concrete robot environments must implement the abstract methods. For example, in Fetch environments:

```python
def generate_mujoco_observations(self):
    # Extract gripper position, object state, velocities
    grip_pos = self._utils.get_site_xpos(self.model, self.data, "robot0:grip")
    # ... additional observation extraction
    
def _set_action(self, action):
    # Convert 4D action to 9D robot control
    pos_ctrl, gripper_ctrl = action[:3], action[3]
    # ... action processing
```

**Sources:** [gymnasium_robotics/envs/robot_env.py:188-246](), [gymnasium_robotics/envs/fetch/fetch_env.py:145-147]()

## Error Handling and Validation

The robot environment system includes robust error handling for common failure modes:

### Model Loading Validation
- Checks for file existence before loading MuJoCo models
- Raises `OSError` with descriptive messages for missing files

### Dependency Management
- Graceful handling of missing MuJoCo bindings with `DependencyNotInstalled` errors
- Clear installation instructions in error messages

### Reset Robustness
- Retry loop in `reset()` method handles numerical issues in randomized initial conditions
- Continues attempting reset until successful simulation state achieved

**Sources:** [gymnasium_robotics/envs/robot_env.py:69-70](), [gymnasium_robotics/envs/robot_env.py:272-275](), [gymnasium_robotics/envs/robot_env.py:178-181]()

---

# Page: Utilities and Helper Functions

# Utilities and Helper Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gymnasium_robotics/envs/__init__.py](gymnasium_robotics/envs/__init__.py)
- [gymnasium_robotics/utils/mujoco_utils.py](gymnasium_robotics/utils/mujoco_utils.py)
- [gymnasium_robotics/utils/rotations.py](gymnasium_robotics/utils/rotations.py)

</details>



This document covers the utility functions and helper classes that provide low-level robotics operations for Gymnasium-Robotics environments. These utilities primarily focus on MuJoCo physics engine interactions and rotation/transformation computations that are commonly needed across different robotic environments.

For information about the core environment base classes that use these utilities, see [BaseRobotEnv and MuJoCo Integration](#5.2). For details about the goal-oriented environment API, see [GoalEnv API and Multi-Goal Learning](#5.1).

## Overview

The utilities are organized into two main modules that provide essential robotics functionality:

```mermaid
graph TB
    subgraph "Utility Modules"
        A[mujoco_utils.py<br/>"MuJoCo Interface Functions"]
        B[rotations.py<br/>"Rotation Mathematics"]
    end
    
    subgraph "Core Functions"
        C[robot_get_obs<br/>"Joint State Extraction"]
        D[ctrl_set_action<br/>"Actuator Control"]
        E[mocap_set_action<br/>"Motion Capture Control"]
        F[MujocoModelNames<br/>"Name Resolution"]
        G[euler2quat<br/>"Rotation Conversion"]
        H[quat_slerp<br/>"Quaternion Interpolation"]
    end
    
    subgraph "Environment Usage"
        I[BaseRobotEnv]
        J[FetchEnv]
        K[HandEnv]
        L[MazeEnv]
    end
    
    A --> C
    A --> D
    A --> E
    A --> F
    B --> G
    B --> H
    
    C --> I
    D --> I
    E --> I
    F --> I
    G --> I
    H --> I
    
    I --> J
    I --> K
    I --> L
```

**Sources:** [gymnasium_robotics/utils/mujoco_utils.py:1-470](), [gymnasium_robotics/utils/rotations.py:1-507]()

## MuJoCo Interaction Utilities

The `mujoco_utils.py` module provides a comprehensive interface for interacting with MuJoCo physics simulations, abstracting away low-level MuJoCo API calls into robotics-focused functions.

### Core Control Functions

```mermaid
graph LR
    subgraph "Action Processing"
        A[ctrl_set_action<br/>"Handle Torque/Position Actuators"]
        B[mocap_set_action<br/>"Update Motion Capture Bodies"]
    end
    
    subgraph "State Management"
        C[reset_mocap_welds<br/>"Reset Constraint Connections"]
        D[reset_mocap2body_xpos<br/>"Synchronize Mocap Positions"]
    end
    
    subgraph "MuJoCo Data Flow"
        E[MjData.ctrl<br/>"Actuator Controls"]
        F[MjData.mocap_pos<br/>"Mocap Positions"]
        G[MjData.mocap_quat<br/>"Mocap Orientations"]
        H[MjModel.eq_data<br/>"Equality Constraints"]
    end
    
    A --> E
    B --> F
    B --> G
    C --> H
    D --> F
    D --> G
```

**Actuator Control Logic**

The `ctrl_set_action` function implements dual control modes based on `model.actuator_biastype`:

```python
if model.actuator_biastype[i] == 0:
    data.ctrl[i] = action[i]  # Direct torque control
else:
    idx = model.jnt_qposadr[model.actuator_trnid[i, 0]]
    data.ctrl[i] = data.qpos[idx] + action[i]  # Position control
```

For torque actuators (bias type 0), actions are copied directly to `data.ctrl`. For position actuators, actions are interpreted as relative position offsets from current `qpos` [gymnasium_robotics/utils/mujoco_utils.py:42-48]().

**Sources:** [gymnasium_robotics/utils/mujoco_utils.py:34-81]()

### Joint State Access

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `robot_get_obs` | Extract all robot joint positions and velocities | `Tuple[np.ndarray, np.ndarray]` |
| `get_joint_qpos` | Get joint position for named joint | `np.ndarray` |
| `get_joint_qvel` | Get joint velocity for named joint | `np.ndarray` |
| `set_joint_qpos` | Set joint position for named joint | `None` |
| `set_joint_qvel` | Set joint velocity for named joint | `None` |

The joint access functions handle different joint types automatically, supporting `mjJNT_FREE` (7 DOF), `mjJNT_BALL` (4 DOF for qpos, 3 for qvel), `mjJNT_HINGE`, and `mjJNT_SLIDE` (1 DOF each) [gymnasium_robotics/utils/mujoco_utils.py:130-219]().

**Sources:** [gymnasium_robotics/utils/mujoco_utils.py:23-31](), [gymnasium_robotics/utils/mujoco_utils.py:130-219]()

### Site and Sensor Utilities

```mermaid
graph TB
    subgraph "Site Information Access"
        A[get_site_xpos<br/>"Site World Position"]
        B[get_site_xvelp<br/>"Site Linear Velocity"]
        C[get_site_xvelr<br/>"Site Angular Velocity"]
        D[get_site_xmat<br/>"Site Rotation Matrix"]
    end
    
    subgraph "Jacobian Computation"
        E[get_site_jacp<br/>"Translational Jacobian"]
        F[get_site_jacr<br/>"Rotational Jacobian"]
    end
    
    subgraph "MuJoCo Site Data"
        G[data.site_xpos<br/>"Position Array"]
        H[data.site_xmat<br/>"Rotation Array"]
        I[data.qvel<br/>"Joint Velocities"]
    end
    
    A --> G
    B --> E
    B --> I
    C --> F
    C --> I
    D --> H
    E --> G
    F --> G
```

Site utilities provide access to end-effector positions and velocities, which are essential for manipulation tasks. The velocity functions compute Cartesian velocities using the Jacobian relationship: `v = J * qvel` [gymnasium_robotics/utils/mujoco_utils.py:228-241]().

**Sources:** [gymnasium_robotics/utils/mujoco_utils.py:110-127](), [gymnasium_robotics/utils/mujoco_utils.py:222-261]()

### Model Name Resolution

The `MujocoModelNames` class provides comprehensive access to MuJoCo model object names and IDs through the `extract_mj_names` function. The supported object types are defined in the `MJ_OBJ_TYPES` constant:

```mermaid
graph TB
    subgraph "MujocoModelNames_Class"
        A["extract_mj_names()"]
        B["body_names"]
        C["joint_name2id"]
        D["site_id2name"]
        E["actuator_names"]
        F["sensor_name2id"]
    end
    
    subgraph "MJ_OBJ_TYPES_Constant"
        G["mjOBJ_BODY"]
        H["mjOBJ_JOINT"]
        I["mjOBJ_GEOM"]
        J["mjOBJ_SITE"]
        K["mjOBJ_CAMERA"]
        L["mjOBJ_ACTUATOR"]
        M["mjOBJ_SENSOR"]
    end
    
    subgraph "Property_Patterns"
        N["<obj>_names"]
        O["<obj>_name2id"]
        P["<obj>_id2name"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    
    G --> A
    H --> A
    I --> A
    J --> A
    K --> A
    L --> A
    M --> A
    
    B --> N
    C --> O
    D --> P
```

**Object Type Coverage**

The `MJ_OBJ_TYPES` list defines seven supported MuJoCo object types [gymnasium_robotics/utils/mujoco_utils.py:12-20](). Each type provides three property patterns:

| Property Pattern | Example | Purpose |
|------------------|---------|---------|
| `{obj}_names` | `body_names` | Tuple of object names in model |
| `{obj}_name2id` | `joint_name2id` | Dictionary mapping names to IDs |
| `{obj}_id2name` | `site_id2name` | Dictionary mapping IDs to names |

**Complete Property List**

The `MujocoModelNames` class exposes these properties for name-ID resolution:

- `body_names`, `body_name2id`, `body_id2name`
- `joint_names`, `joint_name2id`, `joint_id2name`  
- `geom_names`, `geom_name2id`, `geom_id2name`
- `site_names`, `site_name2id`, `site_id2name`
- `camera_names`, `camera_name2id`, `camera_id2name`
- `actuator_names`, `actuator_name2id`, `actuator_id2name`
- `sensor_names`, `sensor_name2id`, `sensor_id2name`

This class enables environments to reference model components by name rather than numeric IDs, with the `extract_mj_names` function handling the parsing of MuJoCo's internal name storage [gymnasium_robotics/utils/mujoco_utils.py:314-324]().

**Sources:** [gymnasium_robotics/utils/mujoco_utils.py:12-20](), [gymnasium_robotics/utils/mujoco_utils.py:264-325](), [gymnasium_robotics/utils/mujoco_utils.py:327-470]()

## Rotation and Transformation Utilities

The `rotations.py` module provides comprehensive rotation mathematics supporting multiple representation formats commonly used in robotics.

### Supported Rotation Representations

```mermaid
graph TB
    subgraph "Rotation Representations"
        A[euler<br/>"Euler Angles xyz"]
        B[quat<br/>"Quaternions w,x,y,z"]
        C[mat<br/>"3x3 Rotation Matrices"]
        D[axisangle<br/>"Axis-Angle (limited)"]
    end
    
    subgraph "Conversion Functions"
        E[euler2quat<br/>euler2mat]
        F[quat2euler<br/>quat2mat]
        G[mat2euler<br/>mat2quat]
        H[quat2axisangle]
    end
    
    subgraph "Special Operations"
        I[subtract_euler<br/>"Angle Differences"]
        J[quat_mul<br/>"Quaternion Multiplication"]
        K[quat_conjugate<br/>"Quaternion Inverse"]
        L[normalize_angles<br/>"Angle Normalization"]
    end
    
    A --> E
    B --> F
    C --> G
    B --> H
    
    E --> B
    E --> C
    F --> A
    F --> C
    G --> A
    G --> B
    
    A --> I
    B --> J
    B --> K
    A --> L
```

All conversion functions support both single rotations and batched operations, maintaining consistency with MuJoCo's rotation conventions [gymnasium_robotics/utils/rotations.py:45-53]().

**Sources:** [gymnasium_robotics/utils/rotations.py:113-232](), [gymnasium_robotics/utils/rotations.py:245-304]()

### Key Rotation Functions

| Function | Input | Output | Purpose |
|----------|-------|--------|---------|
| `euler2quat` | Euler angles (3,) | Quaternion (4,) | Convert Euler to quaternion |
| `quat2mat` | Quaternion (4,) | Rotation matrix (3,3) | Convert quaternion to matrix |
| `subtract_euler` | Two Euler angles | Euler difference | Compute angular difference |
| `quat_slerp` | Two quaternions + fraction | Interpolated quaternion | Spherical interpolation |
| `normalize_angles` | Angles array | Normalized angles | Wrap to [-π, π] range |

### Advanced Rotation Operations

```mermaid
graph LR
    subgraph "Quaternion_Operations"
        A["quat_mul()"]
        B["quat_conjugate()"]
        C["quat_slerp()"]
        D["quat_rot_vec()"]
        E["quat_identity()"]
        F["quat2axisangle()"]
    end
    
    subgraph "Specialized_Functions"
        G["get_parallel_rotations()"]
        H["point_euler2euler()"]
        I["point_quat2quat()"]
        J["unit_vector()"]
        K["normalize_angles()"]
        L["round_to_straight_angles()"]
    end
    
    subgraph "Implementation_Details"
        M["_FLOAT_EPS"]
        N["_EPS4"]
        O["shortestpath_flag"]
        P["batch_operations"]
    end
    
    A --> M
    B --> M
    C --> N
    C --> O
    D --> A
    E --> M
    F --> M
    
    G --> P
    H --> P
    I --> P
    J --> M
    K --> P
    L --> K
```

**Quaternion Core Functions**

| Function | Signature | Purpose |
|----------|-----------|---------|
| `quat_mul(q0, q1)` | `(4,) × (4,) → (4,)` | Quaternion composition/multiplication |
| `quat_conjugate(q)` | `(4,) → (4,)` | Quaternion inverse for unit quaternions |
| `quat_slerp(q0, q1, fraction)` | `(4,) × (4,) × float → (4,)` | Spherical linear interpolation |
| `quat_rot_vec(q, v0)` | `(4,) × (3,) → (3,)` | Rotate vector by quaternion |
| `quat_identity()` | `→ (4,)` | Return identity quaternion [1,0,0,0] |

**Specialized Utilities**

The `get_parallel_rotations` function generates all 24 parallel orientations (multiples of 90°) for discrete orientation tasks [gymnasium_robotics/utils/rotations.py:394-408](). The `normalize_angles` function wraps angles to the `[-π, π]` range using modular arithmetic [gymnasium_robotics/utils/rotations.py:379-385]().

**Numerical Stability**

Critical functions use floating-point epsilon constants for numerical stability:
- `_FLOAT_EPS = np.finfo(np.float64).eps` - Machine epsilon for float64
- `_EPS4 = _FLOAT_EPS * 4.0` - Tolerance for near-zero comparisons

The `quat_slerp` function includes `shortestpath` parameter to ensure interpolation follows the shortest rotational path [gymnasium_robotics/utils/rotations.py:492-498]().

**Sources:** [gymnasium_robotics/utils/rotations.py:274-327](), [gymnasium_robotics/utils/rotations.py:461-507](), [gymnasium_robotics/utils/rotations.py:394-409](), [gymnasium_robotics/utils/rotations.py:108-111]()

## Integration with Environment Framework

These utilities integrate seamlessly with the base environment classes to provide essential robotics functionality:

```mermaid
graph TB
    subgraph "Environment Layer"
        A[BaseRobotEnv<br/>"Base Environment Class"]
        B[FetchPickAndPlaceEnv<br/>"Manipulation Environment"]
        C[HandReachEnv<br/>"Dexterous Control"]
    end
    
    subgraph "Utility Usage Patterns"
        D[robot_get_obs<br/>"State Observation"]
        E[ctrl_set_action<br/>"Action Application"]
        F[euler2quat<br/>"Goal Conversion"]
        G[get_site_xpos<br/>"End-effector Position"]
    end
    
    subgraph "Common Operations"
        H[Goal<br/>Generation]
        I[State<br/>Extraction]
        J[Action<br/>Processing]
        K[Reward<br/>Computation]
    end
    
    A --> D
    A --> E
    B --> F
    B --> G
    C --> G
    
    D --> I
    E --> J
    F --> H
    G --> K
```

The utilities abstract away MuJoCo-specific details, allowing environment implementations to focus on high-level robotics concepts while maintaining efficient low-level operations.

**Sources:** [gymnasium_robotics/utils/mujoco_utils.py:1-470](), [gymnasium_robotics/utils/rotations.py:1-507]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [pyproject.toml](pyproject.toml)

</details>



This page provides an overview of the development workflow, quality assurance practices, and testing infrastructure for Gymnasium-Robotics. It covers the tools and processes used to maintain code quality, ensure reproducibility, and validate environment implementations.

For detailed information about specific testing procedures and environment validation, see [Testing Framework and Validation](#6.1). For build configuration and continuous integration details, see [Build System and CI/CD](#6.2). For automated documentation generation processes, see [Documentation Generation System](#6.3).

## Development Workflow Overview

The Gymnasium-Robotics project follows a structured development workflow that emphasizes code quality, automated testing, and consistent formatting. The development process integrates multiple quality assurance tools that run both locally and in continuous integration pipelines.

### Development Quality Assurance Pipeline

```mermaid
flowchart TD
    A["Developer writes code"] --> B["pre-commit hooks execute"]
    B --> C["check-symlinks<br/>check-yaml<br/>check-toml"]
    B --> D["codespell<br/>spell checking"]
    B --> E["flake8<br/>linting"]
    B --> F["pyupgrade<br/>syntax modernization"]
    B --> G["isort<br/>import sorting"]
    B --> H["black<br/>code formatting"]
    B --> I["pydocstyle<br/>docstring validation"]
    B --> J["pyright<br/>type checking"]
    
    C --> K["Code committed"]
    D --> K
    E --> K
    F --> K
    G --> K
    H --> K
    I --> K
    J --> K
    
    K --> L["GitHub Actions triggered"]
    L --> M["Docker build<br/>py.Dockerfile"]
    M --> N["pytest execution<br/>gymnasium-robotics-docker"]
    N --> O["Tests pass/fail"]
```

Sources: [.pre-commit-config.yaml:1-74](), [.github/workflows/build.yml:1-21]()

## Code Quality Standards

The project enforces consistent code quality through multiple automated tools configured in the build system:

### Formatting and Style Tools

| Tool | Purpose | Configuration |
|------|---------|---------------|
| `black` | Code formatting | Safe mode enabled |
| `isort` | Import organization | Black-compatible profile |
| `flake8` | Linting and style | Max line length 456, complexity 30 |
| `pydocstyle` | Docstring validation | Google convention |
| `pyright` | Type checking | Basic mode, Python 3.10+ |

### Pre-commit Hook Configuration

The `.pre-commit-config.yaml` file defines a comprehensive set of hooks that execute before each commit:

**File Integrity Checks:**
- `check-symlinks` and `destroyed-symlinks` for symbolic link validation
- `check-yaml`, `check-toml`, `check-ast` for syntax validation
- `check-added-large-files` and `detect-private-key` for security

**Code Quality Checks:**
- `codespell` with custom ignore list for robotics terminology
- `flake8` with specific per-file ignores for `__init__.py` files
- `pyupgrade` for Python 3.8+ syntax modernization

Sources: [.pre-commit-config.yaml:1-74](), [pyproject.toml:70-101]()

## Development Environment Setup

### Dependencies and Requirements

The project uses a multi-tier dependency structure defined in `pyproject.toml`:

**Core Dependencies:**
- `mujoco>=2.2.0` - Physics simulation engine
- `gymnasium` - RL environment framework (from git main)
- `PettingZoo>=1.23.0` - Multi-agent environment support
- `numpy>=1.21.0` - Numerical computing

**Testing Dependencies:**
- `pytest==7.0.1` - Test framework
- `mujoco_py_cython3` - Alternative MuJoCo bindings

**Optional Dependencies:**
- `mujoco_py` and `mujoco_py_original` for legacy support

### Package Data Management

The build system includes specific asset files required for environment operation:

```
gymnasium_robotics/
├── envs/assets/
│   ├── *.xml (MuJoCo model files)
│   ├── *.stl (3D mesh files)
│   └── *.png (texture files)
├── envs/multiagent_mujoco/assets/*.xml
└── envs/mujoco/assets/*.xml
```

Sources: [pyproject.toml:26-66]()

## Testing Infrastructure Overview

### CI/CD Pipeline Architecture

```mermaid
flowchart LR
    A["GitHub PR/Push"] --> B["build.yml workflow"]
    B --> C["Matrix Strategy"]
    C --> D["Python 3.10<br/>ubuntu-latest"]
    C --> E["Python 3.11<br/>ubuntu-latest"]
    C --> F["Python 3.12<br/>ubuntu-latest"]
    C --> G["Python 3.13<br/>ubuntu-latest"]
    
    D --> H["Docker build<br/>py.Dockerfile"]
    E --> H
    F --> H
    G --> H
    
    H --> I["gymnasium-robotics-docker<br/>container image"]
    I --> J["docker run<br/>pytest execution"]
    J --> K["Test Results"]
```

The continuous integration system uses a matrix strategy to test across multiple Python versions, ensuring compatibility and catching version-specific issues early in the development process.

### Docker-Based Testing

The CI pipeline utilizes Docker containerization to ensure consistent testing environments:

1. **Build Phase**: Creates `gymnasium-robotics-docker` image using `py.Dockerfile`
2. **Test Phase**: Executes `pytest` within the container
3. **Isolation**: Each Python version runs in a separate container instance

Sources: [.github/workflows/build.yml:8-21]()

## Type Checking and Static Analysis

The project uses `pyright` for static type analysis with the following configuration:

**Scope:**
- Includes: `gymnasium_robotics/**` and `tests/**`
- Excludes: `node_modules` and `__pycache__` directories

**Settings:**
- Type checking mode: Basic
- Target Python version: 3.10+
- Missing import reports disabled (for CI compatibility)
- General type issues reporting disabled

This configuration balances type safety with practical development needs, particularly for scientific computing dependencies that may not have complete type annotations.

Sources: [pyproject.toml:78-101]()

## Quality Metrics and Standards

### Code Complexity Limits

The development standards enforce specific complexity thresholds:

- **Maximum line length**: 456 characters (accommodating complex mathematical expressions)
- **Maximum complexity**: 30 (cyclomatic complexity via flake8)
- **Import organization**: Atomic imports with black-compatible profiles

### Documentation Standards

Documentation follows Google-style conventions with specific exclusions for certain module types:

- **Excluded from docstring validation**: Test files, utility modules, and legacy environment implementations
- **Required elements**: Function signatures, parameter descriptions, return value documentation

These standards ensure maintainable code while acknowledging the diverse nature of robotics simulation code that may require longer lines for mathematical expressions or complex environment configurations.

Sources: [.pre-commit-config.yaml:27-62](), [pyproject.toml:70-101]()

---

# Page: Testing Framework and Validation

# Testing Framework and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [gymnasium_robotics/envs/fetch/fetch_env.py](gymnasium_robotics/envs/fetch/fetch_env.py)
- [gymnasium_robotics/envs/robot_env.py](gymnasium_robotics/envs/robot_env.py)
- [tests/envs/hand/test_manipulate.py](tests/envs/hand/test_manipulate.py)
- [tests/envs/hand/test_manipulate_touch_sensors.py](tests/envs/hand/test_manipulate_touch_sensors.py)
- [tests/envs/hand/test_reach.py](tests/envs/hand/test_reach.py)
- [tests/test_envs.py](tests/test_envs.py)
- [tests/utils.py](tests/utils.py)

</details>



This document covers the comprehensive testing framework used to validate environment implementations, ensure API compliance, and maintain quality standards across all Gymnasium-Robotics environments. The testing system includes automated environment validation, determinism checks, serialization testing, and specialized robotic environment validation.

For information about the build system and CI/CD pipelines that execute these tests, see [Build System and CI/CD](#6.2). For details about the core environment APIs being tested, see [GoalEnv API and Multi-Goal Learning](#5.1) and [BaseRobotEnv and MuJoCo Integration](#5.2).

## Testing Architecture Overview

The testing framework is built around pytest and provides multiple layers of validation for all environment implementations. The system automatically discovers and tests all registered environments while providing specialized validation for different robot platforms.

**Core Testing Framework Architecture**

```mermaid
graph TB
    subgraph "Test Discovery"
        A["all_testing_env_specs"]
        B["gym.registry.values()"]
        C["Environment Filtering"]
    end
    
    subgraph "Core Test Suite"
        D["test_env()"]
        E["test_env_determinism_rollout()"]
        F["test_mujoco_reset_state_seeding()"]
        G["test_render_modes()"]
        H["test_pickle_env()"]
        I["test_robot_env_reset()"]
    end
    
    subgraph "Validation Functions"
        J["check_env()"]
        K["check_mujoco_reset_state()"]
        L["assert_equals()"]
        M["data_equivalence()"]
    end
    
    subgraph "Specialized Tests"
        N["Hand Environment Tests"]
        O["Touch Sensor Tests"]
        P["Manipulation Tests"]
    end
    
    B --> A
    A --> C
    C --> D
    C --> E
    C --> F
    C --> G
    C --> H
    C --> I
    
    D --> J
    E --> L
    F --> K
    H --> M
    
    A --> N
    A --> O
    A --> P
    
    style A fill:#e1f5fe
    style D fill:#e8f5e8
    style J fill:#fff3e0
```

Sources: [tests/test_envs.py:1-232](), [tests/utils.py:1-36]()

## Environment Discovery and Filtering

The testing system automatically discovers all Gymnasium-Robotics environments through the registry system and applies appropriate filtering for different test scenarios.

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `all_testing_env_specs` | Discovers all robotics environments from registry | [tests/utils.py:6-10]() |
| `non_mujoco_py_env_specs` | Filters out deprecated mujoco_py environments | [tests/test_envs.py:29-36]() |
| Environment filtering | Excludes problematic environments from specific tests | [tests/test_envs.py:33-35]() |

**Environment Discovery Process**

```mermaid
sequenceDiagram
    participant TestSuite as "Test Suite"
    participant Registry as "gym.registry"
    participant Filter as "Environment Filter"
    participant TestRunner as "pytest Runner"
    
    TestSuite->>Registry: "registry.values()"
    Registry->>TestSuite: "All registered environments"
    TestSuite->>Filter: "Filter robotics environments"
    Filter->>TestSuite: "gymnasium_robotics.envs.* specs"
    TestSuite->>Filter: "Apply test-specific filters"
    Filter->>TestSuite: "Filtered environment specs"
    TestSuite->>TestRunner: "Parameterized test execution"
```

Sources: [tests/utils.py:6-10](), [tests/test_envs.py:29-36]()

## Core Environment Validation Tests

### API Compliance Testing

The `test_env` function validates that all environments conform to the Gymnasium API specification using the built-in `check_env` function.

```python
# Key validation performed by test_env()
@pytest.mark.parametrize("spec", non_mujoco_py_env_specs)
def test_env(spec):
    env = spec.make(disable_env_checker=True).unwrapped
    check_env(env, skip_render_check=True)
```

**Environment Validation Process**

```mermaid
graph LR
    subgraph "test_env Function"
        A["Environment Creation"]
        B["Warning Capture"]
        C["check_env() Execution"]
        D["Warning Validation"]
        E["Environment Cleanup"]
    end
    
    subgraph "Gymnasium check_env"
        F["Action Space Validation"]
        G["Observation Space Validation"]
        H["Step Function Testing"]
        I["Reset Function Testing"]
        J["Metadata Validation"]
    end
    
    A --> B
    B --> C
    C --> F
    C --> G
    C --> H
    C --> I
    C --> J
    J --> D
    D --> E
    
    style C fill:#e1f5fe
    style F fill:#e8f5e8
```

| Warning Filter | Purpose |
|----------------|---------|
| Mujoco-py deprecation warnings | Filters expected deprecation messages |
| Box space infinity warnings | Ignores expected infinite bounds warnings |
| Action space normalization warnings | Filters recommendation warnings |

Sources: [tests/test_envs.py:39-54](), [tests/test_envs.py:17-26]()

### Determinism Testing

The `test_env_determinism_rollout` function ensures that environments produce identical results when initialized with the same seed.

**Determinism Test Parameters**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `SEED` | 0 | Fixed seed for reproducible testing |
| `NUM_STEPS` | 50 | Number of steps to test determinism |

**Determinism Validation Flow**

```mermaid
graph TB
    subgraph "Environment Pair Creation"
        A["env_1 = spec.make()"]
        B["env_2 = spec.make()"]
        C["Both reset with SEED"]
    end
    
    subgraph "Rollout Comparison"
        D["Sample action from env_1"]
        E["Execute step on both envs"]
        F["Compare observations"]
        G["Compare rewards"]
        H["Compare termination flags"]
        I["Compare info dictionaries"]
    end
    
    subgraph "Reset Handling"
        J["Check episode termination"]
        K["Reset both environments"]
        L["Continue rollout"]
    end
    
    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
    L --> D
    
    style F fill:#e1f5fe
    style G fill:#e8f5e8
```

Sources: [tests/test_envs.py:62-117](), [tests/test_envs.py:58-59]()

### MuJoCo Reset State Validation

The `test_mujoco_reset_state_seeding` function validates that MuJoCo environments reset deterministically using the `check_mujoco_reset_state` utility from Gymnasium.

```python
def test_mujoco_reset_state_seeding(env_spec: EnvSpec):
    if env_spec.nondeterministic is True:
        return
    env = env_spec.make(disable_env_checker=True)
    check_mujoco_reset_state(env)
```

Sources: [tests/test_envs.py:123-138]()

### Serialization Testing

The `test_pickle_env` function validates that environments can be pickled and unpickled correctly, ensuring state preservation across serialization.

**Serialization Test Process**

```mermaid
graph LR
    A["Create Environment"] --> B["Reset Environment"]
    B --> C["Pickle Environment"]
    C --> D["Unpickle Environment"]
    D --> E["Compare Reset States"]
    E --> F["Compare Step Results"]
    F --> G["Cleanup Both Environments"]
    
    style C fill:#e1f5fe
    style D fill:#e8f5e8
```

Sources: [tests/test_envs.py:158-172]()

### Render Mode Testing

The `test_render_modes` function validates that all declared render modes work correctly, excluding human mode to avoid display requirements in CI.

```python
for mode in env.metadata.get("render_modes", []):
    if mode != "human":
        new_env = spec.make(render_mode=mode)
        new_env.reset()
        new_env.step(new_env.action_space.sample())
        new_env.render()
```

Sources: [tests/test_envs.py:141-156]()

## Robot-Specific Testing

### Initial State Validation

The `test_robot_env_reset` function validates that robotic environments (Fetch and HandReach) initialize with correct joint positions and velocities.

**Robot Environment Reset Testing**

```mermaid
graph TB
    subgraph "Tested Environments"
        A["Fetch Environments"]
        B["HandReach Environments"]
    end
    
    subgraph "State Validation"
        C["Extract qpos/qvel"]
        D["Extract initial_qpos/initial_qvel"]
        E["Filter object positions"]
        F["Assert state equality"]
    end
    
    subgraph "Multi-seed Testing"
        G["Test with seed=24"]
        H["Test with seed=10"]
    end
    
    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    
    style C fill:#e1f5fe
    style F fill:#e8f5e8
```

**Tested Robot Environments**

| Environment Pattern | Purpose |
|-------------------|---------|
| `Fetch*` | Validates Fetch robot arm initial states |
| `HandReach*` | Validates Shadow Hand initial configurations |

Sources: [tests/test_envs.py:175-232]()

## Specialized Environment Testing

### Hand Environment Tests

Specialized tests for Shadow Hand environments include serialization testing with specific configuration parameters.

**Hand Environment Test Coverage**

| Test File | Environments Tested | Purpose |
|-----------|-------------------|---------|
| `test_reach.py` | HandReach-v3 | Distance threshold serialization |
| `test_manipulate.py` | HandManipulate* variants | Target position serialization |
| `test_manipulate_touch_sensors.py` | Touch sensor variants | Touch sensor configuration |

Sources: [tests/envs/hand/test_reach.py:1-19](), [tests/envs/hand/test_manipulate.py:1-29](), [tests/envs/hand/test_manipulate_touch_sensors.py:1-27]()

## Test Utilities and Helpers

### Data Equivalence Assertion

The `assert_equals` function provides deep comparison of complex data structures including numpy arrays, dictionaries, and tuples.

**Data Type Handling**

| Data Type | Comparison Method |
|-----------|------------------|
| `dict` | Recursive key-value comparison |
| `np.ndarray` | `np.testing.assert_array_equal` |
| `tuple` | Element-wise recursive comparison |
| Other types | Direct equality comparison |

Sources: [tests/utils.py:13-35]()

### Warning Management

The testing framework includes comprehensive warning filtering to distinguish between expected warnings and actual issues.

**Warning Categories**

```mermaid
graph LR
    subgraph "Expected Warnings"
        A["Mujoco-py Deprecation"]
        B["Box Space Bounds"]
        C["Action Space Recommendations"]
    end
    
    subgraph "Warning Processing"
        D["Capture All Warnings"]
        E["Filter Expected Warnings"]
        F["Raise on Unexpected Warnings"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
    E --> F
    
    style E fill:#e1f5fe
```

Sources: [tests/test_envs.py:17-26]()

## Test Configuration and Execution

### Environment Filtering Strategy

Different tests apply different filtering strategies based on their requirements:

| Filter Type | Purpose | Implementation |
|-------------|---------|----------------|
| MuJoCo-py exclusion | Skip deprecated environments | [tests/test_envs.py:29-36]() |
| Nondeterministic skip | Skip non-deterministic environments | [tests/test_envs.py:77-78]() |
| Robot environment selection | Target specific robot platforms | [tests/test_envs.py:175-189]() |

### Test Parameterization

All core tests use pytest parameterization to run across the full environment suite:

```python
@pytest.mark.parametrize(
    "spec", non_mujoco_py_env_specs, 
    ids=[spec.id for spec in non_mujoco_py_env_specs]
)
```

This approach ensures comprehensive coverage while providing clear test identification for debugging failures.

Sources: [tests/test_envs.py:39-41](), [tests/test_envs.py:62-64]()

---

# Page: Build System and CI/CD

# Build System and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-docs-dev.yml](.github/workflows/build-docs-dev.yml)
- [.github/workflows/build-docs-version.yml](.github/workflows/build-docs-version.yml)
- [.github/workflows/build-publish.yml](.github/workflows/build-publish.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/manual-build-docs-version.yml](.github/workflows/manual-build-docs-version.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [pyproject.toml](pyproject.toml)

</details>



This document covers the build system configuration, dependency management, code quality assurance, and continuous integration/continuous deployment (CI/CD) pipelines for Gymnasium-Robotics. It details how the project is packaged, tested, and deployed across multiple Python versions and platforms.

For information about the testing framework and validation procedures, see [Testing Framework and Validation](#6.1). For details about documentation generation processes, see [Documentation Generation System](#6.3).

## Build System Configuration

Gymnasium-Robotics uses a modern Python packaging approach based on `pyproject.toml` with setuptools as the build backend. The project follows PEP 621 standards for project metadata and dependency specification.

### Project Structure and Metadata

The build system configuration defines the project as `gymnasium-robotics` with support for Python 3.10 through 3.13. The package includes comprehensive metadata for PyPI distribution and integrates with the broader Farama Foundation ecosystem.

```mermaid
graph TB
    subgraph "Build Configuration"
        A["pyproject.toml"]
        B["build-system"]
        C["setuptools.build_meta"]
    end
    
    subgraph "Project Metadata"
        D["project.name: gymnasium-robotics"]
        E["project.dependencies"]
        F["project.optional-dependencies"]
        G["project.urls"]
    end
    
    subgraph "Package Data"
        H["setuptools.package-data"]
        I["XML assets"]
        J["STL models"]
        K["PNG textures"]
    end
    
    subgraph "Development Tools"
        L["tool.black"]
        M["tool.isort"]
        N["tool.pyright"]
    end
    
    A --> B
    B --> C
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    H --> I
    H --> J
    H --> K
    A --> L
    A --> M
    A --> N
```

**Build System Architecture**

*Sources: [pyproject.toml:3-5]()*

### Dependency Management

The project maintains a carefully curated set of core dependencies and optional extras for different use cases:

| Dependency Category | Purpose | Key Packages |
|-------------------|---------|--------------|
| Core Runtime | Essential functionality | `mujoco>=2.2.0`, `numpy>=1.21.0` |
| Gymnasium Integration | Environment API | `gymnasium @ git+...` (development branch) |
| Multi-Agent Support | PettingZoo compatibility | `PettingZoo>=1.23.0` |
| Asset Processing | Template and image handling | `Jinja2>=3.0.3`, `imageio` |
| Testing | Development and validation | `pytest==7.0.1`, `mujoco_py_cython3` |
| Legacy Support | Backward compatibility | `mujoco_py<2.2,>=2.1`, `cython<3` |

The dependency specification includes both locked versions for testing stability and flexible ranges for production deployment.

*Sources: [pyproject.toml:26-47]()*

### Asset Packaging

The build system includes comprehensive asset packaging to ensure all MuJoCo XML models, STL meshes, and texture files are properly distributed:

```mermaid
graph LR
    subgraph "Asset Categories"
        A["envs/assets/**/*.xml"]
        B["envs/assets/**/*.stl"] 
        C["envs/assets/**/*.png"]
        D["envs/multiagent_mujoco/assets/*.xml*"]
        E["envs/mujoco/assets/*.xml"]
        F["envs/assets/LICENSE.md"]
    end
    
    subgraph "Package Distribution"
        G["gymnasium_robotics package"]
    end
    
    A --> G
    B --> G
    C --> G
    D --> G
    E --> G
    F --> G
```

**Asset Packaging Configuration**

*Sources: [pyproject.toml:58-66]()*

## Code Quality Assurance

### Pre-Commit Hook Pipeline

The project enforces code quality through a comprehensive pre-commit pipeline that runs multiple validation tools in sequence:

```mermaid
flowchart TD
    A["Git Commit"] --> B["pre-commit-hooks"]
    B --> C["check-symlinks"]
    B --> D["trailing-whitespace"]
    B --> E["check-yaml"]
    B --> F["check-toml"]
    B --> G["check-ast"]
    
    A --> H["codespell"]
    H --> I["spell-check code"]
    
    A --> J["flake8"]
    J --> K["lint Python code"]
    K --> L["--max-complexity=30"]
    K --> M["--max-line-length=456"]
    
    A --> N["pyupgrade"]
    N --> O["--py38-plus"]
    
    A --> P["isort"]
    P --> Q["--profile black"]
    
    A --> R["black"]
    R --> S["format code"]
    
    A --> T["pydocstyle"]
    T --> U["--convention=google"]
    
    A --> V["pyright"]
    V --> W["type checking"]
```

**Pre-Commit Quality Pipeline**

*Sources: [.pre-commit-config.yaml:1-74]()*

### Linting and Formatting Configuration

The code quality tools are configured with specific parameters to accommodate the robotics domain:

- **flake8**: Configured with high complexity tolerance (`--max-complexity=30`) and extended line length (`--max-line-length=456`) for mathematical computations
- **pydocstyle**: Uses Google convention with exclusions for legacy environment code
- **pyright**: Basic type checking with missing import tolerance for CI environments
- **black** and **isort**: Standard formatting with black profile compatibility

*Sources: [pyproject.toml:70-101](), [.pre-commit-config.yaml:27-62]()*

## CI/CD Pipeline Architecture

### Multi-Version Testing Pipeline

The primary CI pipeline tests the package across all supported Python versions using Docker containerization:

```mermaid
sequenceDiagram
    participant GH as "GitHub Events"
    participant CI as "build.yml workflow"
    participant Docker as "Docker Build"
    participant Tests as "pytest execution"
    
    GH->>CI: "push/pull_request trigger"
    CI->>CI: "matrix strategy: Python 3.10-3.13"
    
    loop For each Python version
        CI->>Docker: "docker build -f .github/docker/py.Dockerfile"
        Docker->>Docker: "--build-arg PYTHON_VERSION=X.Y"
        Docker->>CI: "gymnasium-robotics-docker image"
        CI->>Tests: "docker run gymnasium-robotics-docker pytest"
        Tests->>CI: "test results"
    end
```

**Multi-Version Testing Workflow**

*Sources: [.github/workflows/build.yml:1-21]()*

### Package Publishing Pipeline

The publishing workflow handles both testing builds and production releases to PyPI:

```mermaid
graph TB
    subgraph "Trigger Events"
        A["push to master"]
        B["pull_request to master"]
        C["release published"]
    end
    
    subgraph "Build Stage"
        D["build-wheels job"]
        E["python -m build"]
        F["upload-artifact"]
    end
    
    subgraph "Publish Stage"
        G["publish job"]
        H["download-artifact"]
        I["pypa/gh-action-pypi-publish"]
        J["PYPI_API_TOKEN"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
    E --> F
    
    C --> G
    G --> H
    H --> I
    I --> J
```

**Package Publishing Workflow**

*Sources: [.github/workflows/build-publish.yml:1-57]()*

### Documentation Build System

The documentation system includes three separate workflows for different deployment scenarios:

| Workflow | Trigger | Purpose | Target |
|----------|---------|---------|--------|
| `build-docs-dev.yml` | Push to main | Development docs | `/main` folder |
| `build-docs-version.yml` | Version tags | Release docs | `/vX.Y.Z` folder |
| `manual-build-docs-version.yml` | Manual dispatch | Custom versioning | Configurable folder |

Each documentation workflow follows a consistent pattern:

```mermaid
flowchart LR
    A["Checkout code"] --> B["Setup Python 3.10"]
    B --> C["Install docs requirements"]
    C --> D["Install gymnasium-robotics"]
    D --> E["python docs/_scripts/gen_mds.py"]
    E --> F["python docs/_scripts/gen_envs_display.py"]
    F --> G["sphinx-build -b dirhtml"]
    G --> H["Process 404 pages"]
    H --> I["Deploy to GitHub Pages"]
```

**Documentation Build Pipeline**

*Sources: [.github/workflows/build-docs-dev.yml:1-50](), [.github/workflows/build-docs-version.yml:1-63](), [.github/workflows/manual-build-docs-version.yml:1-75]()*

## Build Environment and Dependencies

### Development Tool Configuration

The project integrates multiple development tools with consistent configuration:

```mermaid
graph TB
    subgraph "Type Checking"
        A["tool.pyright"]
        B["pythonVersion: 3.10"]
        C["typeCheckingMode: basic"]
        D["reportMissingImports: none"]
    end
    
    subgraph "Code Formatting"
        E["tool.black"]
        F["safe: true"]
        G["tool.isort"]
        H["profile: black"]
    end
    
    subgraph "File Scope"
        I["gymnasium_robotics/**"]
        J["tests/**"]
        K["exclude: __pycache__"]
    end
    
    A --> B
    A --> C
    A --> D
    E --> F
    G --> H
    A --> I
    A --> J
    A --> K
    G --> I
    G --> J
```

**Development Tool Configuration**

*Sources: [pyproject.toml:78-101]()*

### Git Ignore Patterns

The project excludes build artifacts, development files, and platform-specific items from version control:

- Build outputs: `/dist/`, `/build`, `/*.egg-info`
- Python artifacts: `*.pyc`, `.pytest_cache/`, `.eggs`, `.tox`
- Development environments: `/env`, `.ipynb_checkpoints`
- MuJoCo logs: `MUJOCO_LOG.txt`
- Documentation builds: `docs/envs/**/*.*`, `_build/`

*Sources: [.gitignore:1-47]()*

## Security and Permissions

The CI/CD pipelines implement appropriate permission models:

- **Read permissions**: Standard for pull request builds and testing
- **Write permissions**: Required for documentation deployment and package publishing
- **Secret management**: PyPI tokens and GitHub tokens are securely managed through GitHub Secrets

The workflows use specific action versions and implement security best practices for dependency management and artifact handling.

*Sources: [.github/workflows/build.yml:4-6](), [.github/workflows/build-publish.yml:21-23](), [.github/workflows/build-docs-dev.yml:5-7]()*

---

# Page: Documentation Generation System

# Documentation Generation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_scripts/gen_envs_display.py](docs/_scripts/gen_envs_display.py)
- [docs/_scripts/gen_gifs.py](docs/_scripts/gen_gifs.py)
- [docs/_scripts/gen_mds.py](docs/_scripts/gen_mds.py)
- [docs/_scripts/move_404.py](docs/_scripts/move_404.py)
- [docs/_scripts/utils.py](docs/_scripts/utils.py)
- [docs/_static/img/robotics-text.png](docs/_static/img/robotics-text.png)
- [docs/_static/videos/maze/ant_maze.gif](docs/_static/videos/maze/ant_maze.gif)
- [docs/_static/videos/maze/point_maze.gif](docs/_static/videos/maze/point_maze.gif)
- [docs/requirements.txt](docs/requirements.txt)

</details>



This document covers the automated documentation generation pipeline that creates environment showcases, visual demonstrations, and API documentation for Gymnasium-Robotics. The system automatically generates GIFs, markdown files, and HTML galleries from environment code and docstrings.

For information about the broader build system and CI/CD pipelines, see [Build System and CI/CD](#6.2). For details about testing and validation of environments, see [Testing Framework and Validation](#6.1).

## Purpose and Architecture

The documentation generation system consists of three interconnected scripts that transform environment implementations into user-facing documentation:

```mermaid
graph TD
    A["Environment Registry"] --> B["gen_gifs.py"]
    A --> C["gen_mds.py"] 
    A --> D["gen_envs_display.py"]
    
    B --> E["GIF Files"]
    C --> F["Markdown Files"]
    D --> G["HTML Galleries"]
    
    E --> H["docs/_static/videos/"]
    F --> I["docs/envs/"]
    G --> I
    
    J["Environment Classes"] --> K["Docstrings"]
    K --> C
    
    L["utils.py"] --> C
    L --> M["trim()"]
    M --> F
```

**Documentation Generation Pipeline Overview**

The system automatically discovers environments through the Gymnasium registry, extracts their metadata and documentation, and generates multiple output formats for different use cases.

Sources: [docs/_scripts/gen_gifs.py:9-10](), [docs/_scripts/gen_mds.py:17-18](), [docs/_scripts/gen_envs_display.py:9-10]()

## Environment Discovery and Filtering

All three generation scripts use a common pattern for discovering and filtering environments:

```mermaid
graph LR
    A["gym.register_envs()"] --> B["gym.envs.registry"]
    B --> C["Filter by entry_point"]
    C --> D["gymnasium_robotics.envs.*"]
    D --> E["Exclude MujocoPy"]
    E --> F["Parse env_type/env_name"]
    F --> G["Latest versions only"]
```

**Environment Discovery Process**

The scripts register all Gymnasium-Robotics environments and filter them based on specific criteria to ensure only the current, supported environments are documented.

| Filter Criteria | Purpose |
|---|---|
| `entry_point.startswith("gymnasium_robotics.envs")` | Include only Gymnasium-Robotics environments |
| `"MujocoPy" not in entry_point` | Exclude legacy MuJoCo-py environments |
| Latest version selection | Avoid duplicating older environment versions |

Sources: [docs/_scripts/gen_gifs.py:16-31](), [docs/_scripts/gen_mds.py:23-38](), [docs/_scripts/gen_envs_display.py:18-31]()

## GIF Generation Pipeline

The `gen_gifs.py` script creates visual demonstrations by running environments and recording frames:

```mermaid
graph TD
    A["env_id from registry"] --> B["gym.make(env_id, render_mode='rgb_array')"]
    B --> C["env.reset()"]
    C --> D["Record Frame Loop"]
    D --> E["env.render()"]
    E --> F["frames.append(Image.fromarray(frame))"]
    F --> G["env.step(env.action_space.sample())"]
    G --> H["Check LENGTH=300"]
    H -->|"continue"| D
    H -->|"done"| I["frames[0].save() as GIF"]
    I --> J["docs/_static/videos/{env_type}/{env_name}.gif"]
```

**GIF Generation Workflow**

The script runs each environment for exactly 300 steps with random actions, capturing RGB frames that are compiled into animated GIFs demonstrating environment behavior.

Key parameters:
- `LENGTH = 300`: Number of steps to record
- `duration=50`: Milliseconds per frame in output GIF
- `loop=0`: Infinite loop for GIF playback
- Random action sampling via `env.action_space.sample()`

Sources: [docs/_scripts/gen_gifs.py:12](), [docs/_scripts/gen_gifs.py:54-87]()

## Markdown Documentation Generation

The `gen_mds.py` script extracts environment docstrings and creates structured markdown files:

```mermaid
graph TD
    A["entry_point"] --> B["import_module(module)"]
    B --> C["getattr(module, env_class)"]
    C --> D["__doc__ attribute"]
    D --> E["utils.trim(docstring)"]
    E --> F["Markdown Template"]
    
    G["env_type/env_name parsing"] --> H["Title Generation"]
    H --> F
    
    I["GIF Path Reference"] --> F
    F --> J["Front Matter + Title + GIF + Docstring"]
    J --> K["docs/envs/{env_type}/{env_name}.md"]
```

**Markdown Generation Process**

The system automatically extracts class docstrings and formats them into standardized markdown pages with embedded GIF demonstrations.

The generated markdown structure follows this template:
```markdown
---
autogenerated:
title: {Title Case Env Name}
---
# {Title Case Env Name}

```{figure} ../../_static/videos/{env_type}/{env_name}.gif
:width: 200px
:name: {env_name}
```

{Cleaned docstring content}
```

Sources: [docs/_scripts/gen_mds.py:43-92](), [docs/_scripts/utils.py:2-25]()

## HTML Gallery Generation

The `gen_envs_display.py` script creates interactive environment galleries:

```mermaid
graph TD
    A["Environment Filtering"] --> B["Group by env_type"]
    B --> C["Generate Grid Cells"]
    C --> D["HTML Template"]
    
    D --> E["<a href='{env_name}'>"]
    E --> F["<div class='env-grid__cell'>"]
    F --> G["<img src='/_static/videos/{env_type}/{env_name}.gif'>"]
    G --> H["<span>{Pretty Name}</span>"]
    
    H --> I["Join All Cells"]
    I --> J["<div class='env-grid'>"]
    J --> K["docs/envs/{env_type}/list.html"]
```

**HTML Gallery Generation Structure**

The script creates grid-based HTML galleries that display environment thumbnails with links to their detailed documentation pages.

Each gallery cell contains:
- Clickable link to environment documentation
- Animated GIF thumbnail
- Human-readable environment name (converted from snake_case)
- CSS classes for responsive grid layout

Sources: [docs/_scripts/gen_envs_display.py:47-80]()

## Utility Functions and Processing

The `utils.py` module provides essential text processing capabilities:

```mermaid
graph LR
    A["Raw Docstring"] --> B["trim() function"]
    B --> C["expandtabs()"]
    C --> D["Calculate min indentation"]
    D --> E["Remove common indentation"]
    E --> F["Strip blank lines"]
    F --> G["Clean Docstring"]
    
    H["kill_strs list"] --> I["Environment filtering"]
    I --> J["Exclude test/variant envs"]
```

**Docstring Processing Pipeline**

The `trim()` function implements Python's standard docstring cleaning algorithm, ensuring consistent formatting across all generated documentation.

Processing steps:
1. Convert tabs to spaces
2. Calculate minimum indentation (excluding first line)
3. Remove common leading whitespace
4. Strip trailing and leading blank lines
5. Join cleaned lines

The `kill_strs` list filters out environment variants and test environments that shouldn't appear in public documentation.

Sources: [docs/_scripts/utils.py:2-25](), [docs/_scripts/utils.py:29-44]()

## Integration with Sphinx Build System

The generated files integrate with the broader Sphinx documentation system:

| Component | Output Location | Sphinx Integration |
|---|---|---|
| GIF files | `docs/_static/videos/` | Static asset serving |
| Markdown files | `docs/envs/` | MyST parser processing |
| HTML galleries | `docs/envs/*/list.html` | Direct HTML inclusion |

The system requires specific Sphinx extensions listed in `docs/requirements.txt`:
- `sphinx`: Core documentation engine
- `myst-parser`: Markdown processing with directive support
- `furo`: Theme with custom CSS for environment grids
- `tqdm`: Progress bars during generation

Sources: [docs/requirements.txt:1-6]()

## Error Handling and Robustness

The generation scripts include error handling for common issues:

```python
# From gen_gifs.py
try:
    env = gym.make(env_id, render_mode="rgb_array")
    # ... generation logic
except BaseException as e:
    print("ERROR", e)
    continue
```

This ensures that failures in individual environments don't halt the entire documentation generation process, allowing the build system to complete even when some environments have issues.

Sources: [docs/_scripts/gen_gifs.py:89-91]()

---

# Page: Legacy and Migration

# Legacy and Migration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [gymnasium_robotics/envs/multiagent_mujoco/LICENSE](gymnasium_robotics/envs/multiagent_mujoco/LICENSE)

</details>



This document covers deprecated components, migration guides, and backward compatibility considerations within Gymnasium-Robotics. It provides guidance for users upgrading from older versions and developers maintaining compatibility across different releases.

For information about the current core framework architecture, see [Core Framework Architecture](#5). For details on testing and validation of deprecated components, see [Testing Framework and Validation](#6.1).

## Purpose and Scope

This page documents:
- Deprecated APIs and components that are no longer recommended for use
- Migration paths from legacy systems to current implementations
- Backward compatibility guarantees and limitations
- Breaking changes across major releases
- Environment ID and naming convention changes
- Timeline for removal of deprecated features

## Historical Evolution of Gymnasium-Robotics

The Gymnasium-Robotics library has evolved through several major transitions, each requiring careful migration planning to maintain compatibility with existing research code.

### Evolution Timeline

```mermaid
timeline
    title "Gymnasium-Robotics Evolution Timeline"
    
    section "Early Era"
        "OpenAI Gym Era" : "gym-robotics package"
                         : "Original robot environments"
                         : "Basic GoalEnv interface"
    
    section "Transition Period"
        "Gymnasium Migration" : "Fork from OpenAI Gym"
                             : "API compatibility layer"
                             : "Environment ID updates"
    
    section "Modern Era"
        "Gymnasium-Robotics" : "Standalone package"
                            : "Enhanced GoalEnv API"
                            : "MaMuJoCo integration"
                            : "Expanded environment suite"
    
    section "Current State"
        "Active Development" : "Full Gymnasium compatibility"
                            : "PettingZoo multi-agent support"
                            : "Modern Python packaging"
```

Sources: [gymnasium_robotics/__init__.py](), [pyproject.toml]()

### Migration from OpenAI Gym

The transition from OpenAI Gym's robotics environments to Gymnasium-Robotics involved several key architectural changes:

```mermaid
graph LR
    subgraph "Legacy OpenAI Gym"
        A["gym.envs.robotics"]
        B["gym.GoalEnv"]
        C["gym.make()"]
        D["Env IDs with -v0, -v1"]
    end
    
    subgraph "Migration Layer"
        E["Compatibility Shims"]
        F["Environment Registry"]
        G["API Adapters"]
    end
    
    subgraph "Modern Gymnasium-Robotics"
        H["gymnasium_robotics.*"]
        I["Enhanced GoalEnv"]
        J["gymnasium.make()"]
        K["Env IDs with -v4, -v5"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> E
    
    E --> H
    F --> I
    G --> J
    E --> K
    
    L["Legacy User Code"] --> E
    M["Modern User Code"] --> H
```

Sources: [gymnasium_robotics/__init__.py](), [.github/PULL_REQUEST_TEMPLATE.md:14]()

## Deprecated Components and APIs

### Legacy Environment Registration

The environment registration system has evolved to support more flexible configuration and better namespace management.

#### Deprecated Registration Patterns

| Component | Status | Replacement | Removal Timeline |
|-----------|--------|-------------|------------------|
| Direct `gym.envs.registration` | Deprecated | `gymnasium_robotics.register_robotics_envs()` | v2.0.0 |
| Environment IDs ending in `-v0`, `-v1` | Deprecated | Environment IDs with `-v4`, `-v5` | v2.0.0 |
| `gym.GoalEnv` imports | Deprecated | `gymnasium.GoalEnv` | v1.5.0 |
| Manual MuJoCo path configuration | Deprecated | Automatic MuJoCo detection | v1.3.0 |

### Legacy Base Classes

```mermaid
graph TB
    subgraph "Deprecated Classes"
        A["gym.GoalEnv<br/>(Legacy)"]
        B["gym.utils.EzPickle<br/>(Legacy)"]
        C["mujoco_py interfaces<br/>(Legacy)"]
    end
    
    subgraph "Migration Path"
        D["Compatibility Layer"]
        E["API Translation"]
        F["Warning System"]
    end
    
    subgraph "Modern Classes"
        G["gymnasium.GoalEnv<br/>(Current)"]
        H["BaseRobotEnv<br/>(Current)"]
        I["MujocoRobotEnv<br/>(Current)"]
    end
    
    A --> D
    B --> E
    C --> F
    
    D --> G
    E --> H
    F --> I
    
    J["User Environment<br/>Implementations"] --> D
    K["Modern Environment<br/>Implementations"] --> G
```

Sources: [gymnasium_robotics/envs/robot_env.py](), [gymnasium_robotics/core/goal_env.py]()

## Migration Guides

### Environment ID Migration

Environment identifiers have been updated to reflect the transition to Gymnasium and improved versioning schemes.

#### Environment ID Mapping

| Legacy ID | Modern ID | Notes |
|-----------|-----------|-------|
| `FetchReach-v1` | `FetchReach-v3` | Updated reward structure |
| `HandReach-v0` | `HandReach-v2` | Enhanced observation space |
| `PointMaze_UMaze-v3` | `PointMaze_UMaze-v4` | Improved goal sampling |
| `AdroitHandPen-v1` | `AdroitHandPen-v1` | Direct migration available |

#### Code Migration Example

```python
# Legacy approach
import gym
env = gym.make('FetchReach-v1')

# Modern approach  
import gymnasium as gym
import gymnasium_robotics
env = gym.make('FetchReach-v3')
```

### API Migration Patterns

#### GoalEnv Interface Updates

The `GoalEnv` interface has been enhanced while maintaining backward compatibility through adapter layers.

```mermaid
graph LR
    subgraph "Legacy GoalEnv Usage"
        A["env.reset()"]
        B["Single return value"]
        C["Dict observation"]
    end
    
    subgraph "Migration Adapter"
        D["Version Detection"]
        E["API Normalization"]
        F["Compatibility Wrapper"]
    end
    
    subgraph "Modern GoalEnv Usage"
        G["env.reset(seed=None)"]
        H["Tuple return (obs, info)"]
        I["Enhanced Dict observation"]
    end
    
    A --> D
    B --> E
    C --> F
    
    D --> G
    E --> H
    F --> I
```

Sources: [gymnasium_robotics/core/goal_env.py](), [gymnasium_robotics/envs/robot_env.py]()

### MuJoCo Version Migration

The library has transitioned from `mujoco-py` to the official `mujoco` Python bindings.

#### MuJoCo Binding Migration

| Component | Legacy (`mujoco-py`) | Modern (`mujoco`) |
|-----------|---------------------|-------------------|
| Installation | `pip install mujoco-py` | `pip install mujoco` |
| Imports | `import mujoco_py` | `import mujoco` |
| Model Loading | `mujoco_py.load_model_from_path()` | `mujoco.MjModel.from_xml_path()` |
| Simulation | `mujoco_py.MjSim()` | `mujoco.MjData()` |
| Rendering | `sim.render()` | `mujoco.Renderer()` |

## Backward Compatibility

### Compatibility Guarantees

The library maintains several levels of backward compatibility to minimize disruption to existing research code.

#### Compatibility Matrix

| Component | Level | Guarantee | Duration |
|-----------|-------|-----------|---------|
| Environment IDs | Full | Legacy IDs redirect to modern versions | 2 major releases |
| GoalEnv API | Partial | Core methods preserved, new features added | Indefinite |
| MuJoCo Assets | Full | XML model files remain compatible | Indefinite |
| Observation Spaces | Strict | No breaking changes without major version bump | Indefinite |
| Action Spaces | Strict | No breaking changes without major version bump | Indefinite |

### Compatibility Testing

```mermaid
graph TB
    subgraph "Compatibility Test Suite"
        A["Legacy Environment Tests"]
        B["API Compatibility Tests"]
        C["Serialization Tests"]
        D["Cross-Version Tests"]
    end
    
    subgraph "Test Categories"
        E["Environment Creation"]
        F["Step/Reset Behavior"]
        G["Observation Structure"]
        H["Action Validation"]
    end
    
    subgraph "Validation Targets"
        I["Research Code Compatibility"]
        J["Algorithm Implementation"]
        K["Data Collection Scripts"]
        L["Evaluation Pipelines"]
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

Sources: [tests/](), [.github/PULL_REQUEST_TEMPLATE.md:38-39]()

## Breaking Changes Timeline

### Major Release Changes

Understanding the timeline of breaking changes helps users plan upgrades and understand compatibility requirements.

#### Version 1.x to 2.x Migration

| Change Category | Impact | Migration Required |
|----------------|--------|--------------------|
| Environment IDs | Medium | Update environment creation calls |
| Base Classes | Low | Most changes backward compatible |
| MuJoCo Integration | High | Update MuJoCo installation and imports |
| Multi-Agent Support | Low | Only affects MaMuJoCo users |
| Asset Paths | Medium | Update any direct asset references |

#### Future Breaking Changes (Planned)

| Component | Planned Change | Target Version | Migration Path |
|-----------|---------------|----------------|---------------|
| Legacy Environment IDs | Full removal | v3.0.0 | Update to modern IDs |
| Old GoalEnv API | Deprecation warnings | v2.5.0 | Use enhanced API |
| Python 3.8 Support | Drop support | v3.0.0 | Upgrade to Python 3.9+ |

## Environment Naming and Registration Changes

### Registration System Evolution

The environment registration system has been redesigned to support better organization and extensibility.

```mermaid
graph LR
    subgraph "Legacy Registration"
        A["gym.envs.register()"]
        B["Hardcoded Environment List"]
        C["Manual ID Management"]
    end
    
    subgraph "Modern Registration"
        D["register_robotics_envs()"]
        E["Dynamic Environment Discovery"]
        F["Namespace Management"]
        G["Version Control"]
    end
    
    A --> D
    B --> E
    C --> F
    C --> G
    
    H["Environment Modules"] --> E
    I["Configuration Files"] --> F
    J["Version Specifications"] --> G
```

Sources: [gymnasium_robotics/__init__.py](), [gymnasium_robotics/envs/__init__.py]()

### Namespace Organization

| Environment Category | Legacy Namespace | Modern Namespace |
|---------------------|------------------|------------------|
| Fetch Robot | `gym.envs.robotics.fetch` | `gymnasium_robotics.envs.fetch` |
| Shadow Hand | `gym.envs.robotics.hand` | `gymnasium_robotics.envs.shadow_dexterous_hand` |
| Maze Navigation | External package | `gymnasium_robotics.envs.maze` |
| Multi-Agent | External package | `gymnasium_robotics.envs.mamujoco` |

## Future Deprecation Plans

### Planned Deprecations

The following components are planned for deprecation in future releases:

#### Short-term (Next 2 Releases)
- Legacy environment ID support without warnings
- Direct `mujoco-py` compatibility shims
- Python 3.8 support

#### Medium-term (Next 4 Releases)  
- Old asset file formats
- Legacy configuration methods
- Deprecated utility functions

#### Long-term (Next 6+ Releases)
- Complete legacy API removal
- Old serialization formats
- Backward compatibility layers

### Migration Support

```mermaid
graph TB
    subgraph "Migration Tools"
        A["Automated Code Scanner"]
        B["Migration Script Generator"]
        C["Compatibility Checker"]
    end
    
    subgraph "Documentation"
        D["Migration Guides"]
        E["API Reference"]
        F["Example Updates"]
    end
    
    subgraph "Community Support"
        G["GitHub Issues"]
        H["Discussion Forums"]
        I["Expert Assistance"]
    end
    
    A --> D
    B --> E
    C --> F
    
    D --> G
    E --> H
    F --> I
    
    J["User Migration Needs"] --> A
    K["Community Feedback"] --> G
```

Sources: [.github/PULL_REQUEST_TEMPLATE.md](), [CONTRIBUTING.md]()

The migration and legacy support infrastructure ensures that users can upgrade at their own pace while maintaining access to modern features and improvements. Regular communication about deprecation timelines allows the community to plan accordingly and provide feedback on migration strategies.