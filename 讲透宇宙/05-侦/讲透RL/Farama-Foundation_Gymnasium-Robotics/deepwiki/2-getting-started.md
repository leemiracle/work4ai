<!-- source: DeepWiki mcp.deepwiki.com · repo Farama-Foundation/Gymnasium-Robotics · page 2 Getting Started · fetched 2026-12-07 -->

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

