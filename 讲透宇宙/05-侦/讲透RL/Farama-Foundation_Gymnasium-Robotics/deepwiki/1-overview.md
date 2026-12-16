<!-- source: DeepWiki mcp.deepwiki.com · repo Farama-Foundation/Gymnasium-Robotics · page 1 Overview · fetched 2026-12-07 -->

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

