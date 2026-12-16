<!-- source: DeepWiki mcp.deepwiki.com · repo qgallouedec/panda-gym · page 2 Getting Started · fetched 2026-11-13 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [README.md](README.md)
- [docs/guide/install.rst](docs/guide/install.rst)
- [examples/PickAndPlace.ipynb](examples/PickAndPlace.ipynb)
- [setup.py](setup.py)
- [test/seed_test.py](test/seed_test.py)

</details>



This page provides an overview of how to install and begin using panda-gym environments. For detailed installation instructions, see [Installation](#2.1). For comprehensive usage examples, see [Quick Start](#2.2).

## Purpose and Scope

This guide covers the essential steps to:
- Install the panda-gym package
- Import and create your first environment
- Understand the environment naming convention
- Take basic actions and observe results

For information about training reinforcement learning agents, see [Training with Reinforcement Learning](#6). For details on the underlying architecture, see [Architecture](#3).

## Prerequisites

**System Requirements**

panda-gym is compatible with multiple platforms and Python versions:

| Requirement | Supported Versions |
|-------------|-------------------|
| Operating Systems | Ubuntu, macOS, Windows |
| Python | 3.7, 3.8, 3.9, 3.10 |
| Architecture | x86_64, ARM64 (macOS only for Python 3.8+) |

**Dependencies**

The package automatically installs the following core dependencies:

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `gymnasium` | >=0.26 | Environment API interface |
| `pybullet` | (latest) | Physics simulation engine |
| `numpy` | <2 | Numerical operations |
| `scipy` | (latest) | Scientific computations |

Sources: [setup.py:23](), [.github/workflows/build.yml:10-14](), [docs/guide/install.rst:6]()

## Installation Overview

### Package Installation Flow

```mermaid
graph TB
    START["User decides to install"]
    
    subgraph "Installation Methods"
        PIP["PyPI Installation<br/>pip install panda-gym"]
        SOURCE["Source Installation<br/>git clone + pip install -e"]
    end
    
    subgraph "Package Setup Process"
        SETUP["setup.py execution"]
        VERSION["Read version from<br/>panda_gym/version.txt"]
        DEPS["Install dependencies:<br/>gymnasium, pybullet,<br/>numpy, scipy"]
        PKGDATA["Include package data:<br/>URDF files, version.txt"]
    end
    
    subgraph "Post-Installation"
        IMPORT["import panda_gym"]
        REGISTER["Auto-register 24 environments<br/>with gymnasium"]
        READY["Ready to use<br/>gym.make()"]
    end
    
    START --> PIP
    START --> SOURCE
    
    PIP --> SETUP
    SOURCE --> SETUP
    
    SETUP --> VERSION
    SETUP --> DEPS
    SETUP --> PKGDATA
    
    DEPS --> IMPORT
    PKGDATA --> IMPORT
    
    IMPORT --> REGISTER
    REGISTER --> READY
```

### Quick Installation

**Option 1: Install from PyPI (Recommended)**

```bash
pip install panda-gym
```

**Option 2: Install from Source**

```bash
git clone https://github.com/qgallouedec/panda-gym.git
cd panda-gym
pip install -e .
```

For development setup including testing and documentation tools, see [Installation](#2.1).

Sources: [README.md:19-30](), [setup.py:11-34](), [docs/guide/install.rst:8-26]()

## Basic Environment Interaction

### Minimal Working Example

The following code demonstrates the core interaction pattern:

```python
import gymnasium as gym
import panda_gym

# Create environment
env = gym.make('PandaReach-v3', render_mode="human")

# Reset environment
observation, info = env.reset()

# Interaction loop
for _ in range(1000):
    action = env.action_space.sample()  # random action
    observation, reward, terminated, truncated, info = env.step(action)
    
    if terminated or truncated:
        observation, info = env.reset()

env.close()
```

Sources: [README.md:34-50](), [examples/PickAndPlace.ipynb:48-64]()

### Environment Interaction Flow

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Gym as "gymnasium.make()"
    participant Import as "panda_gym module"
    participant Env as "PandaReach-v3<br/>(RobotTaskEnv)"
    participant PyBullet as "PyBullet Engine"
    
    User->>Gym: "gym.make('PandaReach-v3')"
    Gym->>Import: "Import triggers registration"
    Import-->>Gym: "24 environments registered"
    Gym->>Env: "Instantiate environment"
    Env->>PyBullet: "Connect to physics server"
    Env->>PyBullet: "Load Panda URDF + scene"
    Env-->>User: "Environment instance"
    
    User->>Env: "reset()"
    Env->>PyBullet: "Reset simulation state"
    Env-->>User: "observation, info"
    
    loop "Episode Steps"
        User->>Env: "step(action)"
        Env->>PyBullet: "Apply action + physics step"
        Env->>PyBullet: "Query state"
        Env-->>User: "obs, reward, terminated, truncated, info"
    end
    
    User->>Env: "close()"
    Env->>PyBullet: "Disconnect"
```

Sources: [README.md:34-50](), [test/seed_test.py:9-28]()

## Understanding Environment Names

### Environment Naming Convention

panda-gym uses a structured naming scheme to generate environment variants:

```mermaid
graph LR
    subgraph "Environment Name Structure"
        BASE["Base Name<br/>PandaReach<br/>PandaPush<br/>PandaSlide<br/>PandaPickAndPlace<br/>PandaStack<br/>PandaFlip"]
        VERSION["Version<br/>-v3"]
    end
    
    subgraph "Configuration Variants"
        CONTROL["Control Mode<br/>Default: end-effector<br/>Joints: suffix added"]
        REWARD["Reward Type<br/>Default: sparse<br/>Dense: suffix added"]
    end
    
    BASE --> VERSION
    
    CONTROL -.->|"modifies"| BASE
    REWARD -.->|"modifies"| BASE
    
    subgraph "Example Environment IDs"
        E1["PandaReach-v3<br/>(ee control, sparse)"]
        E2["PandaReachJoints-v3<br/>(joint control, sparse)"]
        E3["PandaReachDense-v3<br/>(ee control, dense)"]
        E4["PandaReachJointsDense-v3<br/>(joint control, dense)"]
    end
```

### Complete Environment Catalog

The following table shows all 24 registered environments:

| Task | Base Environment | Joints Variant | Dense Variant | Joints+Dense Variant |
|------|-----------------|----------------|---------------|---------------------|
| **Reach** | `PandaReach-v3` | `PandaReachJoints-v3` | `PandaReachDense-v3` | `PandaReachJointsDense-v3` |
| **Push** | `PandaPush-v3` | `PandaPushJoints-v3` | `PandaPushDense-v3` | `PandaPushJointsDense-v3` |
| **Slide** | `PandaSlide-v3` | `PandaSlideJoints-v3` | `PandaSlideDense-v3` | `PandaSlideJointsDense-v3` |
| **PickAndPlace** | `PandaPickAndPlace-v3` | `PandaPickAndPlaceJoints-v3` | `PandaPickAndPlaceDense-v3` | `PandaPickAndPlaceJointsDense-v3` |
| **Stack** | `PandaStack-v3` | `PandaStackJoints-v3` | `PandaStackDense-v3` | `PandaStackJointsDense-v3` |
| **Flip** | `PandaFlip-v3` | `PandaFlipJoints-v3` | `PandaFlipDense-v3` | `PandaFlipJointsDense-v3` |

**Control Modes:**
- **End-effector (default)**: Actions directly control end-effector position (3D for tasks without gripper, 4D with gripper)
- **Joints**: Actions control individual joint positions (7D for arm joints, or 8D including gripper)

**Reward Types:**
- **Sparse (default)**: Binary reward (0 or -1) based on goal achievement
- **Dense**: Distance-based continuous reward for smoother learning

Sources: [README.md:54-63]()

## Import and Registration Pattern

### Code Entity Mapping

When you import panda-gym, the following registration happens automatically:

```mermaid
graph TB
    subgraph "User Code"
        IMPORT["import panda_gym"]
        MAKE["gym.make('PandaReach-v3')"]
    end
    
    subgraph "panda_gym/__init__.py"
        INIT["Module initialization"]
        REG_CALL["Call register_envs()"]
    end
    
    subgraph "panda_gym/envs/__init__.py"
        REGISTER["register() function"]
        
        subgraph "Environment Classes"
            REACH["PandaReachEnv"]
            PUSH["PandaPushEnv"]
            SLIDE["PandaSlideEnv"]
            PICK["PandaPickAndPlaceEnv"]
            STACK["PandaStackEnv"]
            FLIP["PandaFlipEnv"]
        end
    end
    
    subgraph "gymnasium.registry"
        REGISTRY["Environment Registry"]
        SPEC["EnvSpec objects<br/>24 total variants"]
    end
    
    IMPORT --> INIT
    INIT --> REG_CALL
    REG_CALL --> REGISTER
    
    REGISTER --> REACH
    REGISTER --> PUSH
    REGISTER --> SLIDE
    REGISTER --> PICK
    REGISTER --> STACK
    REGISTER --> FLIP
    
    REACH --> REGISTRY
    PUSH --> REGISTRY
    SLIDE --> REGISTRY
    PICK --> REGISTRY
    STACK --> REGISTRY
    FLIP --> REGISTRY
    
    REGISTRY --> SPEC
    
    MAKE --> REGISTRY
    REGISTRY --> REACH
```

**Key Code Entities:**
- `panda_gym`: Top-level package that triggers registration on import
- `gym.make()`: Gymnasium function that looks up registered environments
- `PandaReach-v3`, `PandaPush-v3`, etc.: Environment IDs registered with gymnasium
- `PandaReachEnv`, `PandaPushEnv`, etc.: Concrete environment classes

Sources: [README.md:35-38](), [test/seed_test.py:1-4]()

## Observation and Action Spaces

### Space Structure

All panda-gym environments use **dictionary observation spaces** with three keys:

```mermaid
graph TB
    subgraph "Observation Dictionary"
        OBS["observation['observation']<br/>Robot state:<br/>- End-effector position<br/>- Gripper state<br/>- Object states (if any)"]
        ACHIEVED["observation['achieved_goal']<br/>Current achieved goal state"]
        DESIRED["observation['desired_goal']<br/>Target goal to reach"]
    end
    
    subgraph "Action Space"
        ACTION["Continuous action vector<br/>Range: [-1, 1]<br/>Size depends on control mode"]
        
        EE_MODE["End-effector mode:<br/>3D (no gripper) or 4D (with gripper)"]
        JOINT_MODE["Joint mode:<br/>7D (arm only) or 8D (arm + gripper)"]
        
        ACTION --> EE_MODE
        ACTION --> JOINT_MODE
    end
    
    subgraph "Goal-Conditioned Design"
        HER["Enables Hindsight Experience Replay<br/>for sparse reward tasks"]
    end
    
    ACHIEVED -.->|"compared with"| DESIRED
    DESIRED -.->|"enables"| HER
```

**Observation Example:**
```python
observation = {
    'observation': array([...]),      # Robot + object states
    'achieved_goal': array([...]),    # Current goal achievement
    'desired_goal': array([...])      # Target goal
}
```

Sources: [test/seed_test.py:26-28](), [test/seed_test.py:50-52]()

## Rendering Options

### Render Modes

When creating an environment, specify the `render_mode` parameter:

| Render Mode | Description | Use Case |
|-------------|-------------|----------|
| `"human"` | Opens a window showing the simulation | Interactive visualization, debugging |
| `"rgb_array"` | Returns numpy array of rendered image | Recording videos, remote execution |
| `None` (default) | No rendering | Fast training |

**Example with rendering:**
```python
# Visual window
env = gym.make('PandaReach-v3', render_mode="human")

# Programmatic image capture
env = gym.make('PandaReach-v3', render_mode="rgb_array")
image = env.render()  # Returns numpy array
```

Sources: [README.md:38](), [examples/PickAndPlace.ipynb:51]()

## Next Steps

### Learning Path

```mermaid
graph TB
    START["Getting Started<br/>(Current Page)"]
    
    INSTALL["Installation Details<br/>Page 2.1"]
    QUICKSTART["Quick Start Examples<br/>Page 2.2"]
    
    ARCH["Architecture Overview<br/>Page 3"]
    ENVS["Environment Details<br/>Page 4"]
    USAGE["Usage Patterns<br/>Page 5"]
    
    TRAINING["RL Training<br/>Page 6"]
    CUSTOM["Customization<br/>Page 7"]
    
    START --> INSTALL
    START --> QUICKSTART
    
    QUICKSTART --> ARCH
    QUICKSTART --> ENVS
    QUICKSTART --> USAGE
    
    USAGE --> TRAINING
    ARCH --> CUSTOM
```

**Recommended Next Steps:**

1. **For first-time users**: Start with [Quick Start](#2.2) to see complete working examples
2. **To understand the system**: Read [Architecture](#3) for the design overview
3. **To choose an environment**: Browse [Environment Variants](#4.1) and [Tasks Reference](#4.3)
4. **To train RL agents**: Follow [Training with Reinforcement Learning](#6)
5. **To extend the system**: Learn [Customization](#7) patterns

### Additional Resources

- **Interactive Notebook**: Try the [Google Colab notebook](https://colab.research.google.com/github/qgallouedec/panda-gym/blob/master/examples/PickAndPlace.ipynb)
- **Documentation Site**: https://panda-gym.readthedocs.io/
- **Example Scripts**: Located in `examples/` directory of the repository
- **Test Suite**: See `test/` directory for usage patterns and API examples

Sources: [README.md:52](), [README.md:15]()

---

