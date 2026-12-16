# Page: Overview

# Overview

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



This document provides a high-level introduction to the panda-gym package: its purpose, key features, architecture, and integration with the reinforcement learning ecosystem. For installation instructions, see [Installation](#2.1). For detailed environment specifications, see [Environments](#4). For training with RL algorithms, see [Training with Reinforcement Learning](#6).

## What is panda-gym?

panda-gym is a Python package that provides a suite of robotic manipulation environments built on the PyBullet physics engine and conforming to the gymnasium API. The package implements six manipulation tasks of varying difficulty for the Franka Emika Panda robot arm, with each task available in multiple variants based on control mode and reward structure.

The package is specifically designed for goal-conditioned reinforcement learning research, with observation spaces structured to support Hindsight Experience Replay (HER) and similar techniques.

**Sources:** [README.md:1-83](), [setup.py:11-13]()

## Core Components

```mermaid
graph TB
    subgraph "panda_gym Package"
        INIT["panda_gym/__init__.py<br/>Environment Registration"]
        
        subgraph "Core Abstractions - panda_gym/pybullet.py"
            PBSIM["PyBullet<br/>Simulation Wrapper"]
            PBROBOT["PyBulletRobot<br/>Abstract Base Class"]
        end
        
        subgraph "Core Abstractions - panda_gym/envs/core.py"
            TASK["Task<br/>Abstract Base Class"]
            RTE["RobotTaskEnv<br/>Composition Framework"]
        end
        
        subgraph "Robot Implementation - panda_gym/envs/robots/"
            PANDA["panda.py<br/>Panda class"]
        end
        
        subgraph "Task Implementations - panda_gym/envs/tasks/"
            REACH["reach.py<br/>Reach class"]
            PUSH["push.py<br/>Push class"]
            SLIDE["slide.py<br/>Slide class"]
            PAP["pick_and_place.py<br/>PickAndPlace class"]
            STACK["stack.py<br/>Stack class"]
            FLIP["flip.py<br/>Flip class"]
        end
        
        subgraph "Concrete Environments - panda_gym/envs/"
            PREACH["PandaReachEnv"]
            PPUSH["PandaPushEnv"]
            PSLIDE["PandaSlideEnv"]
            PPAP["PandaPickAndPlaceEnv"]
            PSTACK["PandaStackEnv"]
            PFLIP["PandaFlipEnv"]
        end
    end
    
    INIT -->|"registers"| PREACH
    INIT -->|"registers"| PPUSH
    INIT -->|"registers"| PSLIDE
    INIT -->|"registers"| PPAP
    INIT -->|"registers"| PSTACK
    INIT -->|"registers"| PFLIP
    
    PREACH -->|"extends"| RTE
    PPUSH -->|"extends"| RTE
    PSLIDE -->|"extends"| RTE
    PPAP -->|"extends"| RTE
    PSTACK -->|"extends"| RTE
    PFLIP -->|"extends"| RTE
    
    RTE -->|"composes"| PBROBOT
    RTE -->|"composes"| TASK
    
    PANDA -->|"extends"| PBROBOT
    REACH -->|"extends"| TASK
    PUSH -->|"extends"| TASK
    SLIDE -->|"extends"| TASK
    PAP -->|"extends"| TASK
    STACK -->|"extends"| TASK
    FLIP -->|"extends"| TASK
    
    PBROBOT -->|"uses"| PBSIM
    TASK -->|"uses"| PBSIM
    
    PREACH -->|"instantiates"| PANDA
    PREACH -->|"instantiates"| REACH
    PPUSH -->|"instantiates"| PANDA
    PPUSH -->|"instantiates"| PUSH
```

**Core Component Architecture**

The system is built on three abstract base classes that define the framework:
- `PyBulletRobot`: Abstract interface for robotic manipulators
- `Task`: Abstract interface for manipulation tasks
- `RobotTaskEnv`: Composition framework that combines robots with tasks into gymnasium environments

Concrete implementations include the `Panda` robot class and six task classes (`Reach`, `Push`, `Slide`, `PickAndPlace`, `Stack`, `Flip`), which are composed into six environment types with multiple variants each.

**Sources:** [README.md:54-63](), high-level system architecture diagrams

## Environment Variants

panda-gym provides 24 registered environments derived from 6 base tasks, 2 control modes, and 2 reward types:

| Base Task | Control Mode | Reward Type | Environment ID | Difficulty |
|-----------|--------------|-------------|----------------|------------|
| Reach | End-effector | Dense | `PandaReach-v3` | ⭐ |
| Reach | End-effector | Sparse | `PandaReachDense-v3` | ⭐ |
| Reach | Joints | Dense | `PandaReachJoints-v3` | ⭐ |
| Reach | Joints | Sparse | `PandaReachJointsDense-v3` | ⭐ |
| Push | End-effector | Dense | `PandaPush-v3` | ⭐⭐ |
| Push | End-effector | Sparse | `PandaPushDense-v3` | ⭐⭐ |
| Push | Joints | Dense | `PandaPushJoints-v3` | ⭐⭐ |
| Push | Joints | Sparse | `PandaPushJointsDense-v3` | ⭐⭐ |
| Slide | End-effector | Dense | `PandaSlide-v3` | ⭐⭐ |
| Slide | End-effector | Sparse | `PandaSlideDense-v3` | ⭐⭐ |
| Slide | Joints | Dense | `PandaSlideJoints-v3` | ⭐⭐ |
| Slide | Joints | Sparse | `PandaSlideJointsDense-v3` | ⭐⭐ |
| PickAndPlace | End-effector | Dense | `PandaPickAndPlace-v3` | ⭐⭐⭐ |
| PickAndPlace | End-effector | Sparse | `PandaPickAndPlaceDense-v3` | ⭐⭐⭐ |
| PickAndPlace | Joints | Dense | `PandaPickAndPlaceJoints-v3` | ⭐⭐⭐ |
| PickAndPlace | Joints | Sparse | `PandaPickAndPlaceJointsDense-v3` | ⭐⭐⭐ |
| Stack | End-effector | Dense | `PandaStack-v3` | ⭐⭐⭐⭐ |
| Stack | End-effector | Sparse | `PandaStackDense-v3` | ⭐⭐⭐⭐ |
| Stack | Joints | Dense | `PandaStackJoints-v3` | ⭐⭐⭐⭐ |
| Stack | Joints | Sparse | `PandaStackJointsDense-v3` | ⭐⭐⭐⭐ |
| Flip | End-effector | Dense | `PandaFlip-v3` | ⭐⭐⭐ |
| Flip | End-effector | Sparse | `PandaFlipDense-v3` | ⭐⭐⭐ |
| Flip | Joints | Dense | `PandaFlipJoints-v3` | ⭐⭐⭐ |
| Flip | Joints | Sparse | `PandaFlipJointsDense-v3` | ⭐⭐⭐ |

**Control Modes:**
- **End-effector control**: 3D continuous actions for target position in Cartesian space (inverse kinematics applied internally)
- **Joint control**: 7D continuous actions for joint position targets (direct joint-level control)

**Reward Types:**
- **Sparse**: Binary reward (1.0 for success, 0.0 otherwise)
- **Dense**: Negative distance to goal (facilitates learning but less realistic)

For detailed information about environment variants and configuration, see [Environment Variants](#4.1).

**Sources:** [README.md:54-63](), high-level system architecture diagrams

## Ecosystem Integration

```mermaid
graph TB
    subgraph "User Application Layer"
        USER["User Training Script"]
        NOTEBOOK["Jupyter Notebook"]
    end
    
    subgraph "RL Training Frameworks"
        SB3["stable-baselines3<br/>DDPG, TQC, SAC, TD3"]
        RLZOO["RL Baselines3 Zoo<br/>Hyperparameter configs<br/>Training orchestration"]
        HER["HerReplayBuffer<br/>Hindsight Experience Replay"]
        POLICY["MultiInputPolicy<br/>Dict observation support"]
    end
    
    subgraph "Environment API"
        GYM["gymnasium.Env<br/>Standard RL interface"]
        MAKE["gym.make()<br/>Environment factory"]
    end
    
    subgraph "panda_gym Package"
        REG["panda_gym/__init__.py<br/>gymnasium.register()"]
        ENVS["24 Environment IDs<br/>PandaReach-v3, etc."]
    end
    
    subgraph "Physics Simulation"
        PB["PyBullet<br/>Physics engine"]
    end
    
    USER -->|"imports"| SB3
    USER -->|"imports"| RLZOO
    NOTEBOOK -->|"gym.make()"| MAKE
    
    SB3 -->|"uses"| HER
    SB3 -->|"uses"| POLICY
    SB3 -->|"calls"| MAKE
    RLZOO -->|"orchestrates"| SB3
    
    MAKE -->|"factory for"| GYM
    GYM -->|"requires registration"| REG
    REG -->|"registers"| ENVS
    
    ENVS -->|"simulates via"| PB
    
    HER -.->|"enabled by<br/>goal-conditioned obs"| ENVS
    POLICY -.->|"handles<br/>Dict observation"| ENVS
```

**Reinforcement Learning Ecosystem Integration**

panda-gym integrates with the standard Python RL ecosystem:

1. **gymnasium API**: All environments implement the `gymnasium.Env` interface, providing standard `reset()`, `step()`, `render()`, and `close()` methods.

2. **stable-baselines3**: Environments are compatible with SB3 algorithms (DDPG, TQC, SAC, TD3). The goal-conditioned observation structure (`observation`, `achieved_goal`, `desired_goal`) enables use of `HerReplayBuffer`.

3. **RL Baselines3 Zoo**: Pre-configured hyperparameters and training scripts are available through the RL Zoo framework.

4. **PyBullet**: The underlying physics simulation engine providing realistic dynamics, collision detection, and rendering.

For training examples, see [Training with Reinforcement Learning](#6).

**Sources:** [README.md:34-50](), [README.md:65-67](), high-level system architecture diagrams

## Design Philosophy

### Goal-Conditioned Structure

All environments provide observations as dictionaries with three keys:
- `observation`: Current state of the robot and scene
- `achieved_goal`: What the agent has accomplished in the current state
- `desired_goal`: What the agent should accomplish

This structure follows the goal-conditioned RL paradigm and enables Hindsight Experience Replay (HER), which is critical for learning from sparse rewards by relabeling failed trajectories with the goals they actually achieved.

### Composition Over Inheritance

The architecture uses composition to combine independent robot and task implementations. The `RobotTaskEnv` class serves as a composition framework that:
- Accepts any `PyBulletRobot` implementation
- Accepts any `Task` implementation
- Coordinates their interaction through well-defined interfaces
- Manages the simulation lifecycle

This design supports extensibility: new robots or tasks can be added by implementing the respective abstract base classes without modifying existing code. For details on creating custom components, see [Customization](#7).

### Reproducibility

All environments support deterministic seeding through the `reset(seed=...)` method, ensuring reproducible experiments. The physics simulation, goal sampling, and object placement are all seeded consistently.

**Sources:** [test/seed_test.py:1-123](), high-level system architecture diagrams

## Key Features

| Feature | Description | Implementation |
|---------|-------------|----------------|
| **Multiple Tasks** | 6 manipulation tasks with increasing difficulty | [Tasks Reference](#4.3) |
| **Control Flexibility** | End-effector or joint-level control | `control_type` parameter in environments |
| **Reward Flexibility** | Sparse or dense reward functions | `reward_type` parameter in environments |
| **Goal-Conditioned** | HER-compatible observation structure | All task classes implement `get_achieved_goal()` |
| **Physics Simulation** | PyBullet with collision detection | `PyBullet` wrapper class |
| **Rendering** | Human visualization and RGB array output | `render_mode` parameter: `"human"` or `"rgb_array"` |
| **Cross-Platform** | Windows, macOS, Ubuntu support | Tested on 4 OS × 4 Python versions |
| **Reproducible** | Deterministic seeding support | `reset(seed=...)` method |
| **Type Checked** | Static type checking with pytype | CI/CD pipeline validation |
| **Well Tested** | Comprehensive test coverage | pytest with coverage reporting |

**Sources:** [README.md:1-83](), [.github/workflows/build.yml:1-82](), [setup.py:23-33]()

## Technical Specifications

### Compatibility

- **Python versions**: 3.7, 3.8, 3.9, 3.10
- **Operating systems**: Ubuntu, macOS (Intel and ARM), Windows
- **Core dependencies**: `gymnasium>=0.26`, `pybullet`, `numpy<2`, `scipy`
- **RL framework**: Compatible with stable-baselines3

### Episode Configuration

| Task | Max Episode Length | Objects | Gripper Required |
|------|-------------------|---------|------------------|
| Reach | 50 steps | 0 | No (blocked) |
| Push | 50 steps | 1 (cube) | No (blocked) |
| Slide | 50 steps | 1 (puck) | No (blocked) |
| PickAndPlace | 50 steps | 1 (cube) | Yes |
| Stack | 100 steps | 2 (cubes) | Yes |
| Flip | 50 steps | 1 (box) | Yes |

The Stack task receives double the episode length (100 vs 50 steps) due to its increased complexity requiring sequential subtasks.

**Sources:** [setup.py:23-33](), [.github/workflows/build.yml:8-15](), high-level system architecture diagrams

## Publication and Citation

panda-gym was published at the 4th Robot Learning Workshop: Self-Supervised and Lifelong Learning at NeurIPS 2021. The paper is available at [arXiv:2106.13687](https://arxiv.org/abs/2106.13687).

The environments are inspired by the OpenAI Fetch environments but reimplemented with the Panda robot and using PyBullet instead of MuJoCo.

**Sources:** [README.md:69-82]()

## Documentation Resources

- **Installation**: [Installation Guide](#2.1) provides detailed setup instructions
- **Quick Start**: [Quick Start](#2.2) demonstrates basic environment usage
- **Architecture**: [Architecture](#3) explains the internal system design
- **Environment Reference**: [Environments](#4) details all tasks and variants
- **Training**: [Training with Reinforcement Learning](#6) covers RL algorithm integration
- **Customization**: [Customization](#7) guides extending the package with custom components

**Sources:** [README.md:13-15]()

---

# Page: Getting Started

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [docs/guide/install.rst](docs/guide/install.rst)
- [setup.py](setup.py)
- [test/seed_test.py](test/seed_test.py)

</details>



This page provides comprehensive instructions for installing `panda-gym` on your system. It covers three installation methods: PyPI installation for end users, source installation for those who want the latest features, and development installation for contributors. For information about using the package after installation, see [Quick Start](#2.2).

## Overview

The `panda-gym` package is distributed through PyPI and is compatible with multiple operating systems and Python versions. The installation process sets up the core package dependencies (PyBullet physics engine, Gymnasium interface, NumPy, SciPy) and optionally development tools for contributors.

**Sources:** [docs/guide/install.rst:1-27](), [setup.py:1-35]()

## System Requirements

The following table summarizes the supported platforms and Python versions:

| Component | Supported Versions |
|-----------|-------------------|
| **Operating Systems** | Windows, macOS (x86_64 and ARM64), Ubuntu Linux |
| **Python Versions** | 3.7, 3.8, 3.9, 3.10 |
| **Special Notes** | macOS ARM64 (Apple Silicon) does not support Python 3.7 |

These compatibility requirements are enforced through continuous integration testing across a matrix of 15 configurations (4 OS × 4 Python versions, excluding macOS ARM64 + Python 3.7).

**Sources:** [setup.py:28-33](), [.github/workflows/build.yml:10-15](), [docs/guide/install.rst:6-6]()

### Installation Methods Overview

```mermaid
graph TB
    subgraph "Installation Options"
        PYPI["PyPI Installation<br/>pip install panda-gym"]
        SOURCE["Source Installation<br/>git clone + pip install -e ."]
        DEV["Development Installation<br/>pip install -e .[develop]"]
    end
    
    subgraph "Use Cases"
        UC1["End User:<br/>Training RL agents<br/>Using environments"]
        UC2["Advanced User:<br/>Latest features<br/>Custom modifications"]
        UC3["Contributor:<br/>Testing<br/>Type checking<br/>Documentation"]
    end
    
    subgraph "Installed Components"
        CORE["Core Package<br/>panda_gym/"]
        DEPS["Core Dependencies<br/>gymnasium, pybullet,<br/>numpy, scipy"]
        DEVDEPS["Development Tools<br/>pytest-cov, black,<br/>isort, pytype, sphinx"]
    end
    
    UC1 --> PYPI
    UC2 --> SOURCE
    UC3 --> DEV
    
    PYPI --> CORE
    PYPI --> DEPS
    
    SOURCE --> CORE
    SOURCE --> DEPS
    
    DEV --> CORE
    DEV --> DEPS
    DEV --> DEVDEPS
```

**Sources:** [setup.py:23-26](), [docs/guide/install.rst:8-27](), [.github/workflows/build.yml:28-51]()

## PyPI Installation

For most users, PyPI installation is the recommended method. This installs the latest stable release from the Python Package Index.

### Installation Command

```bash
pip install panda-gym
```

This command performs the following operations:

1. Downloads the `panda-gym` package from PyPI
2. Resolves and installs core dependencies
3. Registers environment entry points with Gymnasium
4. Installs package data including URDF files and version information

### Core Dependencies

The PyPI installation automatically installs these required packages:

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `gymnasium` | >= 0.26 | Environment interface standard |
| `pybullet` | (latest) | Physics simulation engine |
| `numpy` | < 2 | Numerical computations |
| `scipy` | (latest) | Scientific computing utilities |

**Sources:** [setup.py:23-23](), [docs/guide/install.rst:8-15]()

## Source Installation

Installing from source provides access to the latest development features and enables local modifications to the codebase.

### Installation Steps

```bash
git clone https://github.com/qgallouedec/panda-gym/
cd panda-gym
pip install -e .
```

The `-e` flag installs the package in "editable" mode, which means:
- Changes to source files are immediately reflected without reinstallation
- The package is installed as a symbolic link to the cloned repository
- Useful for experimentation and custom modifications

### Package Structure After Source Installation

```mermaid
graph LR
    subgraph "Repository Structure"
        ROOT["panda-gym/"]
        PKG["panda_gym/"]
        SETUP["setup.py"]
        VERSION["panda_gym/version.txt"]
        TESTS["test/"]
        DOCS["docs/"]
    end
    
    subgraph "Python Environment"
        SITEPACKAGES["site-packages/"]
        LINK["panda_gym -> symlink"]
    end
    
    subgraph "Installation Process"
        CMD["pip install -e ."]
    end
    
    CMD --> SETUP
    SETUP --> PKG
    SETUP --> VERSION
    PKG --> LINK
    LINK --> SITEPACKAGES
```

**Sources:** [setup.py:11-34](), [docs/guide/install.rst:17-27](), [.github/workflows/build.yml:28-31]()

## Development Installation

Contributors and developers who want to run tests, perform type checking, or build documentation should use the development installation method.

### Installation Steps

```bash
git clone https://github.com/qgallouedec/panda-gym/
cd panda-gym
pip install -e .[develop]
```

The `[develop]` extra installs additional development tools specified in [setup.py:24-26]():

| Tool | Purpose | Usage in CI/CD |
|------|---------|----------------|
| `pytest-cov` | Testing framework with coverage analysis | [.github/workflows/build.yml:34-36]() |
| `black` | Code formatting (127 char line length) | [.github/workflows/build.yml:63-63]() |
| `isort` | Import statement sorting | [.github/workflows/build.yml:64-64]() |
| `pytype` | Static type checking | [.github/workflows/build.yml:54-57]() |
| `sphinx` | Documentation generation | [.github/workflows/build.yml:67-70]() |
| `sphinx-rtd-theme` | Read the Docs documentation theme | Used with sphinx |

### Development Workflow Integration

```mermaid
sequenceDiagram
    participant DEV as "Developer"
    participant LOCAL as "Local Repository"
    participant TOOLS as "Development Tools"
    participant CI as "CI/CD Pipeline"
    
    DEV->>LOCAL: "git clone + pip install -e .[develop]"
    LOCAL-->>DEV: "Package + Dev Tools Installed"
    
    DEV->>LOCAL: "Modify source code"
    
    DEV->>TOOLS: "black -l 127 --check panda_gym test"
    TOOLS-->>DEV: "Code style validation"
    
    DEV->>TOOLS: "isort -l 127 --profile black --check"
    TOOLS-->>DEV: "Import order validation"
    
    DEV->>TOOLS: "pytype panda_gym"
    TOOLS-->>DEV: "Type checking results"
    
    DEV->>TOOLS: "pytest --cov=./ --cov-report=xml"
    TOOLS-->>DEV: "Test results + coverage"
    
    DEV->>CI: "Push changes / Create PR"
    CI->>CI: "Run same checks on matrix"
    CI-->>DEV: "CI status report"
```

**Sources:** [.github/workflows/build.yml:47-81](), [setup.py:24-26]()

## Dependency Resolution

The installation process resolves dependencies according to the specifications in `setup.py`. Understanding this dependency tree helps troubleshoot installation issues.

### Dependency Tree

```mermaid
graph TD
    PANDAGYM["panda-gym"]
    
    subgraph "Core Dependencies"
        GYM["gymnasium >= 0.26"]
        PYBULLET["pybullet"]
        NUMPY["numpy < 2"]
        SCIPY["scipy"]
    end
    
    subgraph "Development Dependencies (Optional)"
        PYTEST["pytest-cov"]
        BLACK["black"]
        ISORT["isort"]
        PYTYPE["pytype"]
        SPHINX["sphinx"]
        RTD["sphinx-rtd-theme"]
    end
    
    subgraph "Transitive Dependencies"
        GYMAPI["gymnasium.core.Env<br/>gymnasium.spaces"]
        PBAPI["pybullet physics API"]
        NUMPYAPI["numpy arrays"]
        SCIPYAPI["scipy.spatial.transform"]
    end
    
    PANDAGYM --> GYM
    PANDAGYM --> PYBULLET
    PANDAGYM --> NUMPY
    PANDAGYM --> SCIPY
    
    PANDAGYM -.->|"[develop] extra"| PYTEST
    PANDAGYM -.->|"[develop] extra"| BLACK
    PANDAGYM -.->|"[develop] extra"| ISORT
    PANDAGYM -.->|"[develop] extra"| PYTYPE
    PANDAGYM -.->|"[develop] extra"| SPHINX
    PANDAGYM -.->|"[develop] extra"| RTD
    
    GYM --> GYMAPI
    PYBULLET --> PBAPI
    NUMPY --> NUMPYAPI
    SCIPY --> SCIPYAPI
```

**Sources:** [setup.py:23-26]()

### Important Version Constraints

The `numpy<2` constraint in [setup.py:23]() is particularly important because:
- NumPy 2.0 introduced breaking API changes
- PyBullet and other dependencies may not yet be compatible with NumPy 2.0
- The constraint ensures compatibility across the dependency tree

The `gymnasium>=0.26` constraint in [setup.py:23]() reflects:
- Migration from `gym` to `gymnasium` (OpenAI Gym → Gymnasium fork)
- API changes introduced in Gymnasium 0.26
- The package uses dictionary observation spaces and Gymnasium's API

## Installation Verification

After installation, verify that the package is correctly installed and functional.

### Basic Verification

Test that the package can be imported and environments can be created:

```python
import gymnasium as gym
import panda_gym

env = gym.make("PandaReach-v3")
observation, info = env.reset()
print(f"Environment loaded successfully")
print(f"Observation space: {env.observation_space}")
env.close()
```

This code pattern appears in test files such as [test/seed_test.py:1-9]().

### Verification Flow

```mermaid
graph TB
    START["Installation Complete"]
    
    subgraph "Import Tests"
        I1["import gymnasium"]
        I2["import panda_gym"]
        I3["Environment registration occurs"]
    end
    
    subgraph "Environment Creation"
        E1["gym.make('PandaReach-v3')"]
        E2["RobotTaskEnv.__init__"]
        E3["PyBullet connection"]
        E4["URDF loading"]
    end
    
    subgraph "Basic Operation"
        O1["env.reset()"]
        O2["env.step()"]
        O3["env.close()"]
    end
    
    subgraph "Success Indicators"
        S1["No ImportError"]
        S2["Environment ID recognized"]
        S3["PyBullet GUI/DIRECT mode works"]
        S4["Actions produce observations"]
    end
    
    START --> I1
    I1 --> I2
    I2 --> I3
    I3 --> S1
    
    S1 --> E1
    E1 --> E2
    E2 --> E3
    E3 --> E4
    E4 --> S2
    
    S2 --> O1
    O1 --> O2
    O2 --> O3
    O3 --> S3
    S3 --> S4
    S4 --> END["Verification Complete"]
```

**Sources:** [test/seed_test.py:7-9]()

### Development Environment Verification

For development installations, verify the additional tools are available:

```bash
# Test suite
pytest --cov=./ --cov-report=xml

# Code formatting
black -l 127 --check panda_gym test
isort -l 127 --profile black --check panda_gym test

# Type checking
pytype panda_gym

# Documentation build
make html
```

These commands match the CI/CD validation steps in [.github/workflows/build.yml:34-70]().

## Troubleshooting Common Issues

### PyBullet Installation on macOS ARM64

If PyBullet fails to install on Apple Silicon Macs, you may need to use Rosetta 2 or wait for ARM64-native PyBullet wheels. The package is tested on both `macos-13` (x86_64) and `macos-latest` (ARM64) in CI, as shown in [.github/workflows/build.yml:10-10]().

### NumPy Version Conflicts

If you encounter NumPy version conflicts, ensure you're using NumPy < 2.0. The constraint in [setup.py:23]() should handle this automatically, but existing environments may have NumPy 2.x installed.

### Gymnasium Version

The package requires Gymnasium >= 0.26. If you have the older `gym` package installed, uninstall it first:

```bash
pip uninstall gym
pip install gymnasium>=0.26
```

**Sources:** [setup.py:23-23](), [.github/workflows/build.yml:10-15]()

---

# Page: Quick Start

# Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/_static/notebook/PickAndPlace.ipynb](docs/_static/notebook/PickAndPlace.ipynb)
- [examples/PickAndPlace.ipynb](examples/PickAndPlace.ipynb)
- [examples/reach.py](examples/reach.py)
- [examples/rgb_rendering.py](examples/rgb_rendering.py)

</details>



This page provides a minimal working example to get started with panda-gym. You'll learn how to create an environment, interact with it using the gymnasium API, and render the simulation. For installation instructions, see [Installation](#2.1). For detailed usage patterns including manual control and state management, see [Usage Guide](#5).

---

## Basic Usage

The following example demonstrates the core interaction pattern for panda-gym environments:

```python
import gymnasium as gym
import panda_gym

env = gym.make('PandaReach-v3', render_mode="human")

observation, info = env.reset()

for _ in range(1000):
    action = env.action_space.sample()  # random action
    observation, reward, terminated, truncated, info = env.step(action)

    if terminated or truncated:
        observation, info = env.reset()

env.close()
```

This code creates a reaching task, displays it in a window, and executes random actions until manually closed.

**Sources:** [README.md:34-50](), [examples/reach.py:1-16]()

---

## API Call Flow

The following diagram shows the sequence of API calls and data flow during a typical episode:

```mermaid
sequenceDiagram
    participant User
    participant gym
    participant PandaReach
    
    User->>gym: "gym.make('PandaReach-v3', render_mode='human')"
    gym->>PandaReach: "instantiate environment"
    gym-->>User: "env"
    
    User->>PandaReach: "reset()"
    PandaReach-->>User: "observation, info"
    
    loop "Episode Steps"
        User->>User: "action = env.action_space.sample()"
        User->>PandaReach: "step(action)"
        PandaReach-->>User: "observation, reward, terminated, truncated, info"
        
        alt "Episode Ended"
            User->>PandaReach: "reset()"
            PandaReach-->>User: "observation, info"
        end
    end
    
    User->>PandaReach: "close()"
```

**Sources:** [README.md:38-48](), [examples/reach.py:5-16]()

---

## Understanding the Components

### Environment Creation

```python
env = gym.make('PandaReach-v3', render_mode="human")
```

The `gym.make()` function instantiates an environment by its registered ID. The `render_mode` parameter controls visualization:
- `"human"`: Opens a PyBullet GUI window showing the simulation
- `"rgb_array"`: Returns numpy arrays from `env.render()` calls
- `None`: No rendering (fastest for training)

### Observation Structure

The `observation` returned by `reset()` and `step()` is a dictionary with three components:

| Key | Description | Shape |
|-----|-------------|-------|
| `"observation"` | Robot state (joint positions, velocities, gripper state) | Varies by control mode |
| `"achieved_goal"` | Current achieved goal (e.g., end-effector position) | (3,) or (7,) |
| `"desired_goal"` | Target goal to achieve | (3,) or (7,) |

This goal-conditioned structure enables Hindsight Experience Replay (HER) for training. See [Stable-Baselines3 Integration](#6.1) for RL training details.

### Action Space

```python
action = env.action_space.sample()
```

Actions control the robot. The action space depends on the environment variant:
- **End-effector control** (e.g., `PandaReach-v3`): 4D vector `[dx, dy, dz, gripper]`
- **Joint control** (e.g., `PandaReachJoints-v3`): 8D vector for 7 joints + gripper

See [Environment Variants](#4.1) for all available variants.

### Episode Termination

```python
if terminated or truncated:
    observation, info = env.reset()
```

Episodes end when:
- `terminated=True`: Task succeeded or failed (task-dependent)
- `truncated=True`: Maximum episode length reached (50 or 100 steps)

**Sources:** [README.md:40-47](), [examples/reach.py:9-14]()

---

## Observation and Reward Data Flow

```mermaid
graph LR
    subgraph "Environment Components"
        Robot["Panda<br/>(panda_gym/envs/robots/panda.py)"]
        Task["ReachTask<br/>(panda_gym/envs/tasks/reach.py)"]
    end
    
    subgraph "Observation Dict"
        obs["observation"]
        achieved["achieved_goal"]
        desired["desired_goal"]
    end
    
    subgraph "Step Output"
        reward["reward"]
        terminated["terminated"]
        truncated["truncated"]
        info["info"]
    end
    
    Robot-->|"joint states"| obs
    Task-->|"ee position"| achieved
    Task-->|"target position"| desired
    Task-->|"compute_reward()"| reward
    Task-->|"is_success()"| terminated
    Robot-->|"episode length"| truncated
    Task-->|"is_success=True/False"| info
```

**Sources:** [README.md:44]()

---

## Rendering Options

### Human Rendering

```python
env = gym.make('PandaReach-v3', render_mode="human")
# Visualization appears automatically in PyBullet GUI
```

The simulation renders continuously in an interactive window. No explicit `render()` calls needed.

### RGB Array Rendering

```python
env = gym.make('PandaPickAndPlace-v3', render_mode="rgb_array")
observation, info = env.reset()

images = [env.render()]
for _ in range(200):
    action = env.action_space.sample()
    observation, reward, terminated, truncated, info = env.step(action)
    images.append(env.render())
    
    if terminated or truncated:
        observation, info = env.reset()
        images.append(env.render())

env.close()
```

The `render()` method returns numpy arrays (shape: `(height, width, 3)`) that can be saved as videos or animations. For visualization techniques, see [Rendering Options](#5.2).

**Sources:** [examples/PickAndPlace.ipynb:44-64](), [examples/rgb_rendering.py:6-22]()

---

## Available Environments

panda-gym provides 24 environment variants across 6 tasks:

| Task ID | Description | Difficulty |
|---------|-------------|------------|
| `PandaReach-v3` | Move end-effector to target position | ⭐ |
| `PandaPush-v3` | Push object to target position | ⭐⭐ |
| `PandaSlide-v3` | Slide object on low-friction surface | ⭐⭐ |
| `PandaPickAndPlace-v3` | Pick and place object at target | ⭐⭐⭐ |
| `PandaStack-v3` | Stack one object on top of another | ⭐⭐⭐⭐ |
| `PandaFlip-v3` | Flip object to target orientation | ⭐⭐⭐ |

Each task has 4 variants:
- Standard (end-effector control, sparse reward): `PandaReach-v3`
- Dense reward: `PandaReachDense-v3`
- Joint control: `PandaReachJoints-v3`
- Joint control + dense reward: `PandaReachJointsDense-v3`

For detailed task specifications, see [Tasks Reference](#4.3).

**Sources:** [README.md:54-63]()

---

## Quick Start Code Mapping

The following table maps the example code to the underlying implementation:

| API Call | Implementation Class | File Path |
|----------|---------------------|-----------|
| `gym.make('PandaReach-v3')` | Environment registration | [panda_gym/envs/__init__.py]() |
| `env.reset()` | `RobotTaskEnv.reset()` | [panda_gym/envs/core.py]() |
| `env.step(action)` | `RobotTaskEnv.step()` | [panda_gym/envs/core.py]() |
| `env.action_space` | `gymnasium.spaces.Box` | [panda_gym/envs/core.py]() |
| `env.render()` | `RobotTaskEnv.render()` | [panda_gym/envs/core.py]() |
| `env.close()` | `RobotTaskEnv.close()` | [panda_gym/envs/core.py]() |

**Sources:** [README.md:38]()

---

## Next Steps

After completing this quick start:

- **Understand the architecture**: See [Core Abstractions](#3.1) to learn how `RobotTaskEnv`, `PyBulletRobot`, and `Task` compose together
- **Explore rendering**: See [Rendering Options](#5.2) for advanced visualization techniques
- **Manual control**: See [Manual Control](#5.3) to write deterministic policies instead of random actions
- **Train RL agents**: See [Stable-Baselines3 Integration](#6.1) to train policies with reinforcement learning algorithms
- **Custom tasks**: See [Creating Custom Tasks](#7.1) to define your own manipulation tasks

---

## Jupyter Notebook Example

An interactive Jupyter notebook is available that demonstrates the full workflow including animation generation:

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/qgallouedec/panda-gym/blob/master/examples/PickAndPlace.ipynb)

The notebook shows:
1. Environment installation
2. Interaction with random actions
3. Converting frames to animated PNG
4. Displaying the animation

**Sources:** [examples/PickAndPlace.ipynb:1-116](), [README.md:52]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/PickAndPlace.ipynb](examples/PickAndPlace.ipynb)
- [panda_gym/envs/core.py](panda_gym/envs/core.py)
- [panda_gym/pybullet.py](panda_gym/pybullet.py)

</details>



## Purpose and Scope

This document describes the overall system architecture of panda-gym, explaining how the major components fit together and interact. It covers the layered design, composition patterns, and data flow through the system. For detailed information about specific components, see:
- Core abstractions (`PyBulletRobot`, `Task`, `RobotTaskEnv`): [Core Abstractions](#3.1)
- PyBullet simulation wrapper: [PyBullet Wrapper](#3.2)
- Environment registration and variants: [Environment Registration System](#3.3)

---

## Layered Architecture

The system follows a four-layer architecture that separates simulation, abstractions, implementations, and external interfaces.

### System Layers

```mermaid
graph TB
    subgraph "Layer 4: External Interface"
        GYM["gymnasium.make()"]
        REGISTRY["Environment Registry<br/>__init__.py"]
    end
    
    subgraph "Layer 3: Environment Implementations"
        REACH["PandaReachEnv<br/>panda_gym/envs/panda/reach.py"]
        PUSH["PandaPushEnv<br/>panda_gym/envs/panda/push.py"]
        SLIDE["PandaSlideEnv<br/>panda_gym/envs/panda/slide.py"]
        PICK["PandaPickAndPlaceEnv<br/>panda_gym/envs/panda/pick_and_place.py"]
        STACK["PandaStackEnv<br/>panda_gym/envs/panda/stack.py"]
        FLIP["PandaFlipEnv<br/>panda_gym/envs/panda/flip.py"]
    end
    
    subgraph "Layer 2: Core Abstractions"
        RTE["RobotTaskEnv<br/>panda_gym/envs/core.py:197-347"]
        ROBOT["PyBulletRobot<br/>panda_gym/envs/core.py:12-157"]
        TASK["Task<br/>panda_gym/envs/core.py:159-195"]
    end
    
    subgraph "Layer 1: Simulation"
        PB["PyBullet<br/>panda_gym/pybullet.py:13-670"]
        ENGINE["pybullet physics engine"]
    end
    
    GYM --> REGISTRY
    REGISTRY --> REACH
    REGISTRY --> PUSH
    REGISTRY --> SLIDE
    REGISTRY --> PICK
    REGISTRY --> STACK
    REGISTRY --> FLIP
    
    REACH --> RTE
    PUSH --> RTE
    SLIDE --> RTE
    PICK --> RTE
    STACK --> RTE
    FLIP --> RTE
    
    RTE --> ROBOT
    RTE --> TASK
    
    ROBOT --> PB
    TASK --> PB
    
    PB --> ENGINE
```

**Sources:** [panda_gym/envs/core.py:1-347](), [panda_gym/pybullet.py:1-670](), [README.md:1-83]()

### Layer Responsibilities

| Layer | Components | Responsibilities |
|-------|-----------|------------------|
| **External Interface** | `gymnasium.make()`, environment registry | Register environments with gymnasium, handle variant generation (control/reward types) |
| **Environment Implementations** | `PandaReachEnv`, `PandaPushEnv`, etc. | Instantiate specific robot-task combinations, configure parameters |
| **Core Abstractions** | `RobotTaskEnv`, `PyBulletRobot`, `Task` | Define abstract interfaces, compose robot and task, implement gym.Env API |
| **Simulation** | `PyBullet` wrapper class, pybullet engine | Provide high-level physics simulation API, manage simulation state |

**Sources:** [panda_gym/envs/core.py:1-347](), [panda_gym/pybullet.py:13-670]()

---

## Component Composition

The system uses a composition pattern where `RobotTaskEnv` combines a robot and a task to create a complete environment. This design allows any robot to be paired with any task.

### Composition Pattern

```mermaid
graph LR
    subgraph "Concrete Components"
        PANDA["Panda<br/>panda_gym/envs/robots/panda.py"]
        REACH_TASK["Reach<br/>panda_gym/envs/tasks/reach.py"]
        PUSH_TASK["Push<br/>panda_gym/envs/tasks/push.py"]
        SLIDE_TASK["Slide<br/>panda_gym/envs/tasks/slide.py"]
        PICK_TASK["PickAndPlace<br/>panda_gym/envs/tasks/pick_and_place.py"]
        STACK_TASK["Stack<br/>panda_gym/envs/tasks/stack.py"]
        FLIP_TASK["Flip<br/>panda_gym/envs/tasks/flip.py"]
    end
    
    subgraph "Abstract Interfaces"
        ROBOT_ABC["PyBulletRobot<br/>core.py:12-157"]
        TASK_ABC["Task<br/>core.py:159-195"]
    end
    
    subgraph "Composition Framework"
        RTE["RobotTaskEnv<br/>core.py:197-347<br/>__init__(robot, task)"]
    end
    
    subgraph "Resulting Environments"
        ENV1["PandaReachEnv"]
        ENV2["PandaPushEnv"]
        ENV3["PandaSlideEnv"]
        ENV4["PandaPickAndPlaceEnv"]
        ENV5["PandaStackEnv"]
        ENV6["PandaFlipEnv"]
    end
    
    PANDA -.->|implements| ROBOT_ABC
    REACH_TASK -.->|implements| TASK_ABC
    PUSH_TASK -.->|implements| TASK_ABC
    SLIDE_TASK -.->|implements| TASK_ABC
    PICK_TASK -.->|implements| TASK_ABC
    STACK_TASK -.->|implements| TASK_ABC
    FLIP_TASK -.->|implements| TASK_ABC
    
    ROBOT_ABC --> RTE
    TASK_ABC --> RTE
    
    PANDA --> ENV1
    REACH_TASK --> ENV1
    RTE --> ENV1
    
    PANDA --> ENV2
    PUSH_TASK --> ENV2
    RTE --> ENV2
    
    PANDA --> ENV3
    SLIDE_TASK --> ENV3
    RTE --> ENV3
    
    PANDA --> ENV4
    PICK_TASK --> ENV4
    RTE --> ENV4
    
    PANDA --> ENV5
    STACK_TASK --> ENV5
    RTE --> ENV5
    
    PANDA --> ENV6
    FLIP_TASK --> ENV6
    RTE --> ENV6
```

**Sources:** [panda_gym/envs/core.py:197-264]()

### Key Abstract Methods

The abstract interfaces define contracts that concrete implementations must fulfill:

**`PyBulletRobot` interface:**
- `set_action(action)` - Apply action to robot ([core.py:60-65]())
- `get_obs()` - Return robot state observation ([core.py:68-73]())
- `reset()` - Reset robot to initial state ([core.py:76-77]())

**`Task` interface:**
- `reset()` - Sample new goal and reset task objects ([core.py:170-171]())
- `get_obs()` - Return task-specific observations ([core.py:174-175]())
- `get_achieved_goal()` - Return current achieved goal ([core.py:178-179]())
- `compute_reward(achieved_goal, desired_goal, info)` - Calculate reward ([core.py:193-194]())
- `is_success(achieved_goal, desired_goal, info)` - Check success condition ([core.py:189-190]())

**Sources:** [panda_gym/envs/core.py:12-195]()

---

## Data Flow and Lifecycle

### Environment Initialization

```mermaid
sequenceDiagram
    participant User
    participant gym_make as "gymnasium.make()"
    participant EnvClass as "PandaReachEnv<br/>(or other env)"
    participant RTE as "RobotTaskEnv<br/>__init__()"
    participant Panda as "Panda robot"
    participant Task as "Reach task"
    participant PB as "PyBullet sim"
    
    User->>gym_make: "gym.make('PandaReach-v3')"
    gym_make->>EnvClass: "Instantiate"
    EnvClass->>PB: "PyBullet(render_mode, n_substeps)"
    EnvClass->>Panda: "Panda(sim, ...)"
    Panda->>PB: "sim.loadURDF(body_name, fileName, ...)"
    Note over Panda,PB: "Load robot URDF"
    EnvClass->>Task: "Reach(sim, ...)"
    Task->>PB: "sim.create_table(), sim.create_box(), ..."
    Note over Task,PB: "Create scene objects"
    EnvClass->>RTE: "super().__init__(robot, task, ...)"
    RTE->>RTE: "self.robot = robot<br/>self.task = task"
    RTE->>RTE: "reset() - initialize observation spaces"
    RTE-->>User: "env instance"
```

**Sources:** [panda_gym/envs/core.py:215-264](), [panda_gym/pybullet.py:25-59]()

### Episode Execution (reset and step)

```mermaid
sequenceDiagram
    participant User
    participant RTE as "RobotTaskEnv"
    participant Robot as "PyBulletRobot"
    participant Task
    participant PB as "PyBullet"
    
    User->>RTE: "reset()"
    RTE->>Robot: "robot.reset()"
    Robot->>PB: "sim.set_joint_angles(...)"
    RTE->>Task: "task.reset()"
    Note over Task: "Sample new goal"
    Task->>PB: "sim.set_base_pose(body, position, orientation)"
    RTE->>RTE: "_get_obs()"
    RTE->>Robot: "robot.get_obs()"
    Robot->>PB: "sim.get_link_position/velocity/..."
    RTE->>Task: "task.get_obs()<br/>task.get_achieved_goal()<br/>task.get_goal()"
    Task->>PB: "sim.get_base_position/orientation/..."
    RTE-->>User: "observation, info"
    
    loop "Episode steps"
        User->>RTE: "step(action)"
        RTE->>Robot: "robot.set_action(action)"
        Note over Robot: "Compute target joint angles<br/>(IK for ee control)"
        Robot->>PB: "sim.control_joints(...) or<br/>sim.inverse_kinematics(...)"
        RTE->>PB: "sim.step()"
        Note over PB: "Advance physics<br/>n_substeps times"
        RTE->>RTE: "_get_obs()"
        RTE->>Task: "task.compute_reward(achieved, desired, info)"
        RTE->>Task: "task.is_success(achieved, desired)"
        RTE-->>User: "obs, reward, terminated, truncated, info"
    end
```

**Sources:** [panda_gym/envs/core.py:276-326](), [panda_gym/pybullet.py:66-69]()

---

## Shared Simulation Instance

All components share a single `PyBullet` simulation instance, which is created during environment initialization and passed to both the robot and task.

### Simulation Sharing Pattern

```mermaid
graph TB
    subgraph "Environment Initialization"
        ENV["PandaReachEnv.__init__()"]
    end
    
    subgraph "Shared Simulation"
        SIM["PyBullet instance<br/>panda_gym/pybullet.py:13"]
    end
    
    subgraph "Robot Component"
        PANDA["Panda(sim, ...)<br/>panda_gym/envs/robots/panda.py"]
        PANDA_METHODS["Methods:<br/>- set_action(action)<br/>- get_obs()<br/>- reset()"]
    end
    
    subgraph "Task Component"
        TASK["Reach(sim, ...)<br/>panda_gym/envs/tasks/reach.py"]
        TASK_METHODS["Methods:<br/>- reset()<br/>- get_obs()<br/>- compute_reward()"]
    end
    
    ENV -->|"PyBullet()"| SIM
    ENV -->|"Panda(sim, ...)"| PANDA
    ENV -->|"Reach(sim, ...)"| TASK
    
    SIM --> PANDA
    SIM --> TASK
    
    PANDA --> PANDA_METHODS
    TASK --> TASK_METHODS
    
    PANDA_METHODS -.->|"sim.get_link_position()<br/>sim.control_joints()<br/>sim.inverse_kinematics()"| SIM
    TASK_METHODS -.->|"sim.get_base_position()<br/>sim.set_base_pose()<br/>sim.create_box()"| SIM
```

The assertion `assert robot.sim == task.sim` at [core.py:227]() enforces that both components use the same simulation instance.

**Sources:** [panda_gym/envs/core.py:227-232]()

---

## Observation Space Structure

All environments use a goal-conditioned observation structure compatible with Hindsight Experience Replay (HER).

### Observation Dictionary Structure

```mermaid
graph TB
    subgraph "RobotTaskEnv._get_obs()"
        GET_OBS["_get_obs() method<br/>core.py:265-274"]
    end
    
    subgraph "Robot Observation"
        ROBOT_OBS["robot.get_obs()<br/>Returns: np.ndarray"]
        ROBOT_DETAILS["Examples:<br/>- End-effector position (3D)<br/>- End-effector velocity (3D)<br/>- Gripper state (1D or 2D)<br/>- Joint angles (7D, joints mode)"]
    end
    
    subgraph "Task Observation"
        TASK_OBS["task.get_obs()<br/>Returns: np.ndarray"]
        TASK_DETAILS["Examples:<br/>- Object position (3D)<br/>- Object rotation (4D quaternion)<br/>- Object velocity (3D)"]
    end
    
    subgraph "Goal Information"
        ACHIEVED["task.get_achieved_goal()<br/>Returns: np.ndarray"]
        DESIRED["task.get_goal()<br/>Returns: np.ndarray"]
        GOAL_DETAILS["Goal dimensions:<br/>- Reach: 3D position<br/>- Push/Slide: 3D position<br/>- PickAndPlace: 3D position<br/>- Stack: 6D (2 objects)<br/>- Flip: 4D quaternion"]
    end
    
    subgraph "Final Observation Dict"
        OBS_DICT["Dict observation:<br/>- 'observation': robot_obs + task_obs<br/>- 'achieved_goal': achieved_goal<br/>- 'desired_goal': desired_goal"]
    end
    
    GET_OBS --> ROBOT_OBS
    GET_OBS --> TASK_OBS
    GET_OBS --> ACHIEVED
    GET_OBS --> DESIRED
    
    ROBOT_OBS --> ROBOT_DETAILS
    TASK_OBS --> TASK_DETAILS
    ACHIEVED --> GOAL_DETAILS
    DESIRED --> GOAL_DETAILS
    
    ROBOT_OBS --> OBS_DICT
    TASK_OBS --> OBS_DICT
    ACHIEVED --> OBS_DICT
    DESIRED --> OBS_DICT
```

The observation space is defined as a `spaces.Dict` with three keys at [core.py:237-243]():
- `"observation"`: Concatenation of robot and task observations
- `"achieved_goal"`: Current achieved goal from task
- `"desired_goal"`: Target goal to reach

**Sources:** [panda_gym/envs/core.py:237-274]()

---

## Environment Configuration

Each environment is configured through parameters that control rendering, control mode, and reward type.

### Configuration Parameters

| Parameter | Location | Values | Purpose |
|-----------|----------|--------|---------|
| `render_mode` | `PyBullet.__init__()` | `"rgb_array"`, `"human"` | Rendering output mode |
| `control_type` | `Panda.__init__()` | `"ee"`, `"joints"` | End-effector or joint-level control |
| `reward_type` | Task implementations | `"sparse"`, `"dense"` | Sparse (-1/0) or dense (distance-based) rewards |
| `n_substeps` | `PyBullet.__init__()` | integer (default: 20) | Physics substeps per step() call |

**Sources:** [panda_gym/pybullet.py:25-31]()

### Environment Variants Generation

The 24 registered environment variants are generated from combinations of:
- 6 tasks (Reach, Push, Slide, PickAndPlace, Stack, Flip)
- 2 control types (`ee`, `joints`)
- 2 reward types (`sparse`, `dense`)

This results in naming patterns like:
- `PandaReach-v3` (default: ee control, sparse reward)
- `PandaReachJoints-v3` (joints control, sparse reward)
- `PandaReachDense-v3` (ee control, dense reward)
- `PandaReachJointsDense-v3` (joints control, dense reward)

**Sources:** [README.md:54-64]()

---

## State Management

The system supports saving and restoring simulation states for advanced control strategies and planning algorithms.

### State Save/Restore Methods

```mermaid
graph LR
    subgraph "RobotTaskEnv API"
        SAVE["save_state()<br/>core.py:288-296"]
        RESTORE["restore_state(state_id)<br/>core.py:298-305"]
        REMOVE["remove_state(state_id)<br/>core.py:307-314"]
    end
    
    subgraph "PyBullet State Management"
        PB_SAVE["sim.save_state()<br/>pybullet.py:76-83"]
        PB_RESTORE["sim.restore_state(state_id)<br/>pybullet.py:85-91"]
        PB_REMOVE["sim.remove_state(state_id)<br/>pybullet.py:93-99"]
    end
    
    subgraph "Goal Tracking"
        GOAL_DICT["_saved_goal dict<br/>core.py:246"]
    end
    
    SAVE --> PB_SAVE
    SAVE --> GOAL_DICT
    RESTORE --> PB_RESTORE
    RESTORE --> GOAL_DICT
    REMOVE --> PB_REMOVE
    REMOVE --> GOAL_DICT
```

State IDs are integers assigned by PyBullet. The environment tracks goal state separately in `_saved_goal` dictionary since goals are Python objects not managed by the physics engine.

**Sources:** [panda_gym/envs/core.py:288-314](), [panda_gym/pybullet.py:76-99]()

---

## Integration with External Libraries

The system integrates with the reinforcement learning ecosystem through standard interfaces.

### External Integration Points

```mermaid
graph TB
    subgraph "User Code"
        SCRIPT["Training script"]
    end
    
    subgraph "RL Libraries"
        SB3["stable-baselines3<br/>algorithms: DDPG, TQC, SAC, TD3"]
        HER["HerReplayBuffer<br/>goal-conditioned replay"]
        POLICY["MultiInputPolicy<br/>Dict observation support"]
    end
    
    subgraph "Gymnasium Interface"
        GYM["gymnasium.make('PandaReach-v3')"]
        ENV_METHODS["Standard gym.Env methods:<br/>- reset()<br/>- step(action)<br/>- render()<br/>- close()"]
    end
    
    subgraph "panda-gym Environments"
        ENVS["24 environment variants<br/>RobotTaskEnv instances"]
        OBS_SPACE["observation_space<br/>spaces.Dict"]
        ACTION_SPACE["action_space<br/>spaces.Box"]
    end
    
    SCRIPT --> SB3
    SB3 --> HER
    SB3 --> POLICY
    SB3 --> GYM
    GYM --> ENV_METHODS
    ENV_METHODS --> ENVS
    ENVS --> OBS_SPACE
    ENVS --> ACTION_SPACE
    OBS_SPACE -.->|"enables"| HER
    OBS_SPACE -.->|"requires"| POLICY
```

Key integration features:
- **Goal-conditioned observations**: Dict observation space with `achieved_goal` and `desired_goal` keys enables HER
- **Gymnasium compatibility**: All environments inherit from `gym.Env` and implement standard methods
- **Action/Observation spaces**: Defined using `gymnasium.spaces` for compatibility with RL algorithms

**Sources:** [panda_gym/envs/core.py:197-347](), [README.md:32-50]()

---

# Page: Core Abstractions

# Core Abstractions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [panda_gym/envs/core.py](panda_gym/envs/core.py)

</details>



This page documents the three foundational abstract classes that form the framework of panda-gym: `PyBulletRobot`, `Task`, and `RobotTaskEnv`. These abstractions define the contracts for implementing robots, tasks, and their composition into gymnasium-compatible environments. For information about specific implementations of these abstractions (the Panda robot and six task types), see [Environments](#4). For details about the PyBullet simulation wrapper used by these abstractions, see [PyBullet Wrapper](#3.2).

## Overview

The panda-gym architecture is built on three abstract classes defined in [panda_gym/envs/core.py]():

| Class | Purpose | Line Range |
|-------|---------|------------|
| `PyBulletRobot` | Abstract base for robot implementations | [panda_gym/envs/core.py:12-156]() |
| `Task` | Abstract base for manipulation task definitions | [panda_gym/envs/core.py:159-195]() |
| `RobotTaskEnv` | Gymnasium environment combining robot and task | [panda_gym/envs/core.py:197-347]() |

These abstractions implement a composition pattern where `RobotTaskEnv` acts as a coordinator between a `PyBulletRobot` instance and a `Task` instance, both of which interact with a shared `PyBullet` simulation.

```mermaid
graph TB
    RTE["RobotTaskEnv<br/>(gym.Env)"]
    Robot["PyBulletRobot<br/>(ABC)"]
    Task["Task<br/>(ABC)"]
    Sim["PyBullet<br/>(simulation wrapper)"]
    
    RTE -->|"composes"| Robot
    RTE -->|"composes"| Task
    Robot -->|"interacts with"| Sim
    Task -->|"interacts with"| Sim
    RTE -->|"coordinates"| Sim
    
    subgraph "Concrete Implementations"
        Panda["Panda<br/>(extends PyBulletRobot)"]
        Reach["Reach<br/>(extends Task)"]
        Push["Push<br/>(extends Task)"]
        Other["Stack, PickAndPlace,<br/>Slide, Flip"]
    end
    
    Robot -.->|"implemented by"| Panda
    Task -.->|"implemented by"| Reach
    Task -.->|"implemented by"| Push
    Task -.->|"implemented by"| Other
```

**Composition Architecture**: RobotTaskEnv coordinates a robot and task that share a PyBullet simulation instance

Sources: [panda_gym/envs/core.py:1-347]()

## PyBulletRobot Abstract Class

The `PyBulletRobot` class defines the interface for all robot implementations. It handles robot loading, action execution, observation generation, and provides utility methods for accessing robot state from the simulation.

### Class Contract

```mermaid
classDiagram
    class PyBulletRobot {
        <<abstract>>
        +PyBullet sim
        +str body_name
        +spaces.Space action_space
        +np.ndarray joint_indices
        +np.ndarray joint_forces
        
        +__init__(sim, body_name, file_name, base_position, action_space, joint_indices, joint_forces)
        +setup() void
        +set_action(action)* void
        +get_obs()* np.ndarray
        +reset()* void
        
        +get_link_position(link) np.ndarray
        +get_link_velocity(link) np.ndarray
        +get_joint_angle(joint) float
        +get_joint_velocity(joint) float
        +control_joints(target_angles) void
        +set_joint_angles(angles) void
        +inverse_kinematics(link, position, orientation) np.ndarray
    }
```

**PyBulletRobot Class Structure**: Shows abstract methods (marked with *) that subclasses must implement and utility methods provided by the base class

### Constructor and Initialization

The constructor [panda_gym/envs/core.py:22-39]() accepts the following parameters:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `sim` | `PyBullet` | Shared simulation instance |
| `body_name` | `str` | Unique identifier for the robot in simulation |
| `file_name` | `str` | Path to robot URDF file |
| `base_position` | `np.ndarray` | Robot base position (x, y, z) |
| `action_space` | `spaces.Space` | Gymnasium action space definition |
| `joint_indices` | `np.ndarray` | Indices of controllable joints |
| `joint_forces` | `np.ndarray` | Maximum force for each joint |

The initialization sequence calls `_load_robot()` [panda_gym/envs/core.py:41-53]() to load the URDF with `useFixedBase=True`, then calls the optional `setup()` [panda_gym/envs/core.py:55-57]() method that subclasses can override for post-loading configuration.

### Abstract Methods

Subclasses must implement three core methods:

**`set_action(action: np.ndarray) -> None`** [panda_gym/envs/core.py:59-65]()
- Called before each `sim.step()` to apply the action
- Typically translates high-level actions to joint control commands
- May perform inverse kinematics for end-effector control

**`get_obs() -> np.ndarray`** [panda_gym/envs/core.py:67-73]()
- Returns robot state observations (joint positions, velocities, etc.)
- Called by `RobotTaskEnv` to construct the full observation

**`reset() -> None`** [panda_gym/envs/core.py:75-77]()
- Resets robot to initial state at episode start
- Typically sets joint positions and zeros velocities

### Utility Methods

The base class provides convenience methods that delegate to the `PyBullet` wrapper [panda_gym/envs/core.py:79-156]():

- **Link state queries**: `get_link_position()`, `get_link_velocity()`
- **Joint state queries**: `get_joint_angle()`, `get_joint_velocity()`
- **Joint control**: `control_joints()` for position control, `set_joint_angles()` for direct setting
- **Kinematics**: `inverse_kinematics()` for computing joint angles from desired end-effector pose

Sources: [panda_gym/envs/core.py:12-156]()

## Task Abstract Class

The `Task` class defines the interface for manipulation tasks. It handles goal generation, observation of task-relevant state, reward computation, and success evaluation.

### Class Contract

```mermaid
classDiagram
    class Task {
        <<abstract>>
        +PyBullet sim
        +np.ndarray goal
        +np_random
        
        +__init__(sim)
        +reset()* void
        +get_obs()* np.ndarray
        +get_achieved_goal()* np.ndarray
        +get_goal() np.ndarray
        +is_success(achieved_goal, desired_goal, info)* np.ndarray
        +compute_reward(achieved_goal, desired_goal, info)* np.ndarray
    }
```

**Task Class Structure**: Shows abstract methods (marked with *) that subclasses must implement

### Constructor

The constructor [panda_gym/envs/core.py:165-167]() accepts only a `PyBullet` simulation instance. The `goal` attribute is initialized to `None` and set during `reset()`.

### Abstract Methods

Subclasses must implement five methods that define the task semantics:

**`reset() -> None`** [panda_gym/envs/core.py:169-171]()
- Sample a new goal for the episode
- Reset any task-specific objects (blocks, targets, etc.)
- Set the `self.goal` attribute

**`get_obs() -> np.ndarray`** [panda_gym/envs/core.py:173-175]()
- Return task-specific observations (object positions, velocities, etc.)
- Does not include the goal or achieved goal
- Combined with robot observations by `RobotTaskEnv`

**`get_achieved_goal() -> np.ndarray`** [panda_gym/envs/core.py:177-179]()
- Return the current achieved goal state
- Used for goal-conditioned reward computation
- Enables Hindsight Experience Replay (HER)

**`is_success(achieved_goal, desired_goal, info) -> np.ndarray`** [panda_gym/envs/core.py:188-190]()
- Evaluate whether the achieved goal satisfies the desired goal
- Returns boolean or boolean array for vectorized environments
- Determines episode termination

**`compute_reward(achieved_goal, desired_goal, info) -> np.ndarray`** [panda_gym/envs/core.py:192-194]()
- Calculate reward for the current state
- Supports both sparse and dense reward functions
- Used directly as the environment's reward function

### Goal Management

The `get_goal()` method [panda_gym/envs/core.py:181-186]() is implemented by the base class and returns a copy of `self.goal`. It raises a `RuntimeError` if called before `reset()`.

Sources: [panda_gym/envs/core.py:159-195]()

## RobotTaskEnv Class

The `RobotTaskEnv` class implements the `gymnasium.Env` interface by composing a `PyBulletRobot` and a `Task`. It coordinates the simulation loop, observation construction, and rendering.

### Class Structure

```mermaid
classDiagram
    class RobotTaskEnv {
        +PyBullet sim
        +PyBulletRobot robot
        +Task task
        +spaces.Dict observation_space
        +spaces.Space action_space
        +str render_mode
        +dict metadata
        
        +__init__(robot, task, render_width, render_height, ...)
        +reset(seed, options) tuple
        +step(action) tuple
        +render() np.ndarray
        +close() void
        +save_state() int
        +restore_state(state_id) void
        +remove_state(state_id) void
        -_get_obs() dict
    }
    
    class gym_Env {
        <<interface>>
    }
    
    RobotTaskEnv --|> gym_Env
```

**RobotTaskEnv Implementation**: Implements gymnasium.Env by coordinating robot and task components

### Constructor

The constructor [panda_gym/envs/core.py:215-263]() performs several initialization steps:

1. **Validation**: Asserts that robot and task share the same simulation instance [panda_gym/envs/core.py:227]()
2. **Component storage**: Stores references to `sim`, `robot`, and `task`
3. **Space definition**: Calls `reset()` to determine observation shapes, then constructs a `spaces.Dict` observation space with three keys [panda_gym/envs/core.py:237-243]():
   - `"observation"`: Concatenation of robot and task observations
   - `"achieved_goal"`: Current achieved goal from task
   - `"desired_goal"`: Target goal from task
4. **Action space**: Directly uses the robot's action space [panda_gym/envs/core.py:244]()
5. **Reward function**: Binds task's `compute_reward` as environment's reward function [panda_gym/envs/core.py:245]()
6. **Rendering configuration**: Stores camera parameters and positions the visualizer [panda_gym/envs/core.py:248-263]()

| Constructor Parameter | Type | Default | Purpose |
|-----------------------|------|---------|---------|
| `robot` | `PyBulletRobot` | required | Robot instance |
| `task` | `Task` | required | Task instance |
| `render_width` | `int` | 720 | Render image width |
| `render_height` | `int` | 480 | Render image height |
| `render_target_position` | `np.ndarray` | `[0, 0, 0]` | Camera target |
| `render_distance` | `float` | 1.4 | Camera distance |
| `render_yaw` | `float` | 45 | Camera yaw angle |
| `render_pitch` | `float` | -30 | Camera pitch angle |
| `render_roll` | `float` | 0 | Camera roll angle |

### Gymnasium Interface Implementation

**`reset(seed, options) -> (observation, info)`** [panda_gym/envs/core.py:276-286]()

Resets the environment for a new episode:
1. Calls `super().reset()` to handle seeding
2. Provides the random number generator to the task via `task.np_random`
3. Resets robot and task (within `no_rendering()` context for efficiency)
4. Constructs and returns observation and info dictionaries

**`step(action) -> (observation, reward, terminated, truncated, info)`** [panda_gym/envs/core.py:316-325]()

Executes one environment step:
1. Passes action to `robot.set_action()`
2. Advances simulation with `sim.step()`
3. Retrieves observation via `_get_obs()`
4. Evaluates success with `task.is_success()`
5. Computes reward with `task.compute_reward()`
6. Returns the five-tuple required by gymnasium's step API

The `terminated` flag is set to `True` when the task succeeds, and `truncated` is always `False` [panda_gym/envs/core.py:321-322]() (episode length is managed by gymnasium wrappers).

**`render() -> Optional[np.ndarray]`** [panda_gym/envs/core.py:330-346]()

Delegates to `sim.render()` with the stored camera parameters. Returns RGB array if render mode is `"rgb_array"`, otherwise returns `None`.

**`close() -> None`** [panda_gym/envs/core.py:327-328]()

Disconnects the PyBullet simulation.

### Observation Construction

The private `_get_obs()` method [panda_gym/envs/core.py:265-274]() constructs the goal-conditioned observation dictionary:

```mermaid
graph LR
    Robot["robot.get_obs()"]
    Task["task.get_obs()"]
    Achieved["task.get_achieved_goal()"]
    Goal["task.get_goal()"]
    
    Concat["np.concatenate"]
    
    Robot --> Concat
    Task --> Concat
    Concat --> Obs["observation"]
    Achieved --> AchGoal["achieved_goal"]
    Goal --> DesGoal["desired_goal"]
    
    Obs --> Dict["observation_space<br/>(Dict)"]
    AchGoal --> Dict
    DesGoal --> Dict
```

**Observation Construction Flow**: Robot and task observations are concatenated, while goals are stored separately

All observations are cast to `np.float32` for consistency with gymnasium conventions.

### State Management

`RobotTaskEnv` provides advanced state saving functionality for techniques like planning or Monte Carlo tree search:

- **`save_state() -> int`** [panda_gym/envs/core.py:288-296](): Saves simulation state and task goal, returns unique identifier
- **`restore_state(state_id) -> None`** [panda_gym/envs/core.py:298-305](): Restores simulation and goal to saved state
- **`remove_state(state_id) -> None`** [panda_gym/envs/core.py:307-314](): Deletes a saved state

The goal is stored separately in `self._saved_goal` [panda_gym/envs/core.py:246]() because it's not part of the PyBullet simulation state.

Sources: [panda_gym/envs/core.py:197-347]()

## Composition Pattern and Lifecycle

The three abstractions work together through a clear composition pattern:

```mermaid
sequenceDiagram
    participant User
    participant RTE as RobotTaskEnv
    participant Robot as PyBulletRobot
    participant Task as Task
    participant Sim as PyBullet
    
    Note over User,Sim: Initialization Phase
    User->>RTE: __init__(robot, task, ...)
    RTE->>RTE: Validate sim instances match
    RTE->>RTE: Store robot, task, sim refs
    RTE->>RTE: Call reset() to determine spaces
    RTE->>RTE: Define observation_space (Dict)
    RTE->>Robot: Get action_space
    Robot-->>RTE: action_space
    RTE->>Task: Bind compute_reward
    Task-->>RTE: compute_reward function
    
    Note over User,Sim: Episode Start
    User->>RTE: reset(seed)
    RTE->>Task: Set np_random
    RTE->>Robot: reset()
    Robot->>Sim: set_joint_angles(), etc.
    RTE->>Task: reset()
    Task->>Task: Sample goal
    Task->>Sim: Set object poses
    RTE->>Robot: get_obs()
    Robot->>Sim: Query link/joint state
    Robot-->>RTE: robot_obs
    RTE->>Task: get_obs()
    Task->>Sim: Query object state
    Task-->>RTE: task_obs
    RTE->>Task: get_achieved_goal()
    Task-->>RTE: achieved_goal
    RTE->>Task: get_goal()
    Task-->>RTE: desired_goal
    RTE->>RTE: Concatenate observations
    RTE-->>User: observation_dict, info
    
    Note over User,Sim: Episode Step
    User->>RTE: step(action)
    RTE->>Robot: set_action(action)
    Robot->>Sim: control_joints() or inverse_kinematics()
    RTE->>Sim: step() - advance physics
    RTE->>RTE: _get_obs()
    RTE->>Task: is_success(achieved, desired)
    Task-->>RTE: terminated (bool)
    RTE->>Task: compute_reward(achieved, desired, info)
    Task-->>RTE: reward (float)
    RTE-->>User: obs, reward, terminated, truncated, info
```

**Environment Lifecycle**: Complete sequence showing initialization, reset, and step phases

### Design Rationale

This composition architecture provides several benefits:

1. **Separation of Concerns**: Robot handles actuation and proprioception, task handles goals and rewards, environment handles coordination
2. **Reusability**: Any robot can be combined with any task that shares a compatible simulation
3. **Extensibility**: New robots or tasks can be added by implementing the abstract interfaces
4. **HER Compatibility**: The goal-conditioned observation structure (`achieved_goal`, `desired_goal`) enables Hindsight Experience Replay
5. **Testing**: Components can be tested independently before integration

### Implementation Requirements

To create a new environment using these abstractions:

1. Implement a `PyBulletRobot` subclass defining the robot's action space, observations, and control
2. Implement a `Task` subclass defining the goal space, success criteria, and reward function
3. Instantiate both with a shared `PyBullet` simulation
4. Pass both to `RobotTaskEnv` constructor
5. Register the resulting environment with gymnasium

For detailed guides on implementing custom robots and tasks, see [Creating Custom Robots](#7.2) and [Creating Custom Tasks](#7.1).

Sources: [panda_gym/envs/core.py:1-347]()

---

# Page: PyBullet Wrapper

# PyBullet Wrapper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/usage/advanced_rendering.rst](docs/usage/advanced_rendering.rst)
- [docs/usage/environments.rst](docs/usage/environments.rst)
- [panda_gym/envs/panda_tasks.py](panda_gym/envs/panda_tasks.py)
- [panda_gym/pybullet.py](panda_gym/pybullet.py)
- [test/pybullet_test.py](test/pybullet_test.py)

</details>



The PyBullet Wrapper provides a high-level, simplified API for interacting with the PyBullet physics engine. It abstracts away low-level PyBullet details and provides a name-based interface for managing simulated bodies, offering convenience methods for common operations like object creation, state queries, and rendering.

For information about how this wrapper is used within the robot and task abstractions, see [Core Abstractions](#3.1). For details on how rendering parameters are exposed to users, see [Rendering Options](#5.2).

---

## Class Structure

The wrapper is implemented as a single class `PyBullet` in [panda_gym/pybullet.py:13-670](), which encapsulates a `BulletClient` instance and maintains a registry of named bodies.

```mermaid
graph TB
    PyBullet["PyBullet<br/>(panda_gym/pybullet.py)"]
    BulletClient["BulletClient<br/>(pybullet_utils)"]
    Engine["PyBullet Physics Engine<br/>(pybullet)"]
    
    subgraph "Internal State"
        Bodies["_bodies_idx: Dict[str, int]<br/>Name → Body ID mapping"]
        Client["physics_client<br/>BulletClient instance"]
        Params["timestep, n_substeps<br/>render_mode, connection_mode"]
    end
    
    PyBullet --> Client
    Client --> BulletClient
    BulletClient --> Engine
    PyBullet --> Bodies
    PyBullet --> Params
```

**Sources:** [panda_gym/pybullet.py:13-60]()

---

## Initialization and Configuration

The `PyBullet` class is initialized with rendering and simulation parameters. The constructor handles connection mode selection and physics engine setup.

### Constructor Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `render_mode` | str | `"rgb_array"` | Rendering mode: `"human"` or `"rgb_array"` |
| `n_substeps` | int | `20` | Number of physics substeps per `step()` call |
| `background_color` | np.ndarray | `[223, 54, 45]` | RGB background color |
| `renderer` | str | `"Tiny"` | Renderer type: `"Tiny"` or `"OpenGL"` |

### Connection Mode Logic

```mermaid
graph LR
    Init["__init__()"]
    
    subgraph "Render Mode Decision"
        Human["render_mode == 'human'"]
        RGBArray["render_mode == 'rgb_array'"]
    end
    
    subgraph "Connection Mode"
        GUI["connection_mode = p.GUI"]
        DirectTiny["connection_mode = p.DIRECT<br/>(Tiny renderer)"]
        GUIOpenGL["connection_mode = p.GUI<br/>(OpenGL renderer)"]
    end
    
    Init --> Human
    Init --> RGBArray
    
    Human --> GUI
    RGBArray --> DirectTiny
    RGBArray --> GUIOpenGL
    
    DirectTiny -.->|renderer='Tiny'| DirectTiny
    GUIOpenGL -.->|renderer='OpenGL'| GUIOpenGL
```

The connection mode determines whether a GUI window is displayed (`p.GUI`) or the simulation runs headless (`p.DIRECT`).

**Sources:** [panda_gym/pybullet.py:25-59]()

### Physics Configuration

After establishing the connection, the constructor configures the physics simulation:

- **Timestep**: Fixed at `1.0 / 500` seconds (500 Hz) [panda_gym/pybullet.py:54]()
- **Gravity**: Set to `[0, 0, -9.81]` m/s² [panda_gym/pybullet.py:58]()
- **Search Path**: Includes `pybullet_data` for standard assets [panda_gym/pybullet.py:57]()
- **GUI Configuration**: Debug visualizer is disabled [panda_gym/pybullet.py:50-51]()

**Sources:** [panda_gym/pybullet.py:53-59]()

---

## Simulation Lifecycle

The wrapper manages the physics simulation lifecycle through several key methods.

### Effective Timestep

The effective timestep per `step()` call is computed as:

```
dt = timestep × n_substeps = (1/500) × 20 = 0.04 seconds
```

This is exposed via the `dt` property [panda_gym/pybullet.py:62-64]().

### Core Lifecycle Methods

```mermaid
graph TB
    subgraph "Lifecycle Methods"
        Step["step()<br/>Advances simulation"]
        Close["close()<br/>Disconnects physics client"]
        SaveState["save_state()<br/>Returns state_id: int"]
        RestoreState["restore_state(state_id)<br/>Restores saved state"]
        RemoveState["remove_state(state_id)<br/>Frees state_id"]
    end
    
    subgraph "Implementation"
        StepImpl["for i in range(n_substeps):<br/>    physics_client.stepSimulation()"]
        CloseImpl["if physics_client.isConnected():<br/>    physics_client.disconnect()"]
        SaveImpl["return physics_client.saveState()"]
        RestoreImpl["physics_client.restoreState(state_id)"]
        RemoveImpl["physics_client.removeState(state_id)"]
    end
    
    Step --> StepImpl
    Close --> CloseImpl
    SaveState --> SaveImpl
    RestoreState --> RestoreImpl
    RemoveState --> RemoveImpl
```

**Sources:** [panda_gym/pybullet.py:66-99]()

---

## Object Management

The wrapper provides methods to create geometric primitives and load URDF files. All bodies are tracked by unique string names in `_bodies_idx`.

### Body Name Registry

```mermaid
graph LR
    BodyName["body_name: str<br/>'panda', 'object', 'table'"]
    Registry["_bodies_idx: Dict[str, int]"]
    BodyID["body_id: int<br/>PyBullet internal ID"]
    
    BodyName -->|stored in| Registry
    Registry -->|maps to| BodyID
    BodyID -->|used in| PyBulletAPI["PyBullet C API calls"]
```

This name-based approach simplifies body management compared to tracking integer IDs directly.

**Sources:** [panda_gym/pybullet.py:59]()

### Object Creation Methods

| Method | Signature | Purpose |
|--------|-----------|---------|
| `loadURDF()` | `(body_name: str, **kwargs)` | Load a URDF file with given name |
| `create_box()` | `(body_name, half_extents, mass, position, ...)` | Create a box geometry |
| `create_cylinder()` | `(body_name, radius, height, mass, position, ...)` | Create a cylinder geometry |
| `create_sphere()` | `(body_name, radius, mass, position, ...)` | Create a sphere geometry |
| `create_plane()` | `(z_offset: float)` | Create ground plane (thin box) |
| `create_table()` | `(length, width, height, x_offset, ...)` | Create table surface |

### Geometry Creation Pipeline

```mermaid
graph TB
    Create["create_box/cylinder/sphere()"]
    Internal["_create_geometry()"]
    
    subgraph "Shape Creation"
        Visual["createVisualShape(geom_type, **visual_kwargs)"]
        Collision["createCollisionShape(geom_type, **collision_kwargs)"]
    end
    
    subgraph "Body Assembly"
        MultiBody["createMultiBody(<br/>    baseVisualShapeIndex,<br/>    baseCollisionShapeIndex,<br/>    baseMass,<br/>    basePosition<br/>)"]
    end
    
    subgraph "Optional Configuration"
        Lateral["set_lateral_friction()"]
        Spinning["set_spinning_friction()"]
        Texture["loadTexture() + changeVisualShape()"]
    end
    
    Create --> Internal
    Internal --> Visual
    Internal --> Collision
    Visual --> MultiBody
    Collision --> MultiBody
    MultiBody --> Lateral
    MultiBody --> Spinning
    Create --> Texture
```

**Sources:** [panda_gym/pybullet.py:393-669]()

### Ghost Bodies

Bodies can be created as "ghosts" (collision-free) by setting `ghost=True`. This creates only a visual shape with `baseCollisionShapeIndex=-1` [panda_gym/pybullet.py:580-583]().

**Sources:** [panda_gym/pybullet.py:551-594]()

---

## State Queries

The wrapper provides numerous methods to query the state of bodies, links, and joints. All methods use string body names rather than integer IDs.

### Body State Queries

```mermaid
graph TB
    subgraph "Position & Orientation"
        GetBasePos["get_base_position(body)<br/>→ np.ndarray[3]"]
        GetBaseOrient["get_base_orientation(body)<br/>→ np.ndarray[4] quaternion"]
        GetBaseRot["get_base_rotation(body, type)<br/>→ euler or quaternion"]
    end
    
    subgraph "Velocity"
        GetBaseVel["get_base_velocity(body)<br/>→ np.ndarray[3]"]
        GetBaseAngVel["get_base_angular_velocity(body)<br/>→ np.ndarray[3]"]
    end
    
    subgraph "Link State"
        GetLinkPos["get_link_position(body, link)<br/>→ np.ndarray[3]"]
        GetLinkOrient["get_link_orientation(body, link)<br/>→ np.ndarray[4]"]
        GetLinkVel["get_link_velocity(body, link)<br/>→ np.ndarray[3]"]
        GetLinkAngVel["get_link_angular_velocity(body, link)<br/>→ np.ndarray[3]"]
    end
    
    subgraph "Joint State"
        GetJointAngle["get_joint_angle(body, joint)<br/>→ float"]
        GetJointVel["get_joint_velocity(body, joint)<br/>→ float"]
    end
```

### Rotation Type Conversion

The `get_base_rotation()` method supports two rotation representations [panda_gym/pybullet.py:179-196]():

- `type="euler"`: Returns Euler angles via `getEulerFromQuaternion()`
- `type="quaternion"`: Returns quaternion (x, y, z, w)

**Sources:** [panda_gym/pybullet.py:155-296]()

---

## Control Operations

The wrapper provides methods to set body states and control joints.

### State Setting Methods

```mermaid
graph TB
    subgraph "Direct State Manipulation"
        SetBasePose["set_base_pose(body, position, orientation)<br/>resetBasePositionAndOrientation()"]
        SetJointAngle["set_joint_angle(body, joint, angle)<br/>resetJointState()"]
        SetJointAngles["set_joint_angles(body, joints, angles)<br/>calls set_joint_angle() for each"]
    end
    
    subgraph "Motor Control"
        ControlJoints["control_joints(body, joints, target_angles, forces)<br/>setJointMotorControlArray(POSITION_CONTROL)"]
        IK["inverse_kinematics(body, link, position, orientation)<br/>calculateInverseKinematics()"]
    end
    
    SetBasePose -.->|used during| Reset["Environment reset()"]
    SetJointAngles -.->|used during| Reset
    ControlJoints -.->|used during| Step["Environment step()"]
    IK -.->|used for| EEControl["End-effector control mode"]
```

### Joint Control vs State Setting

- **`set_joint_angle()`**: Instantly sets joint position (teleportation) [panda_gym/pybullet.py:323-331]()
- **`control_joints()`**: Commands motor to move to target position with force limit [panda_gym/pybullet.py:333-348]()

The motor control uses `POSITION_CONTROL` mode, which applies PD control to reach the target angle.

**Sources:** [panda_gym/pybullet.py:298-368]()

### Inverse Kinematics

The `inverse_kinematics()` method computes joint angles to achieve a desired end-effector pose [panda_gym/pybullet.py:350-368]():

```python
joint_state = inverse_kinematics(
    body="panda",
    link=11,  # End-effector link index
    position=[0.3, 0.0, 0.2],
    orientation=[0, 0, 0, 1]  # quaternion
)
# Returns: np.ndarray of joint angles for all joints
```

**Sources:** [panda_gym/pybullet.py:350-368]()

---

## Rendering System

The wrapper handles rendering through the `render()` method, which computes camera view and projection matrices.

### Render Method Flow

```mermaid
graph TB
    Render["render(<br/>    width, height,<br/>    target_position,<br/>    distance, yaw, pitch, roll<br/>)"]
    
    CheckMode{"render_mode?"}
    
    subgraph "rgb_array Mode"
        ComputeView["computeViewMatrixFromYawPitchRoll(<br/>    cameraTargetPosition,<br/>    distance, yaw, pitch, roll,<br/>    upAxisIndex=2<br/>)"]
        ComputeProj["computeProjectionMatrixFOV(<br/>    fov=60,<br/>    aspect=width/height,<br/>    nearVal=0.1, farVal=100.0<br/>)"]
        GetImage["getCameraImage(<br/>    width, height,<br/>    viewMatrix, projectionMatrix,<br/>    shadow=True,<br/>    renderer=ER_BULLET_HARDWARE_OPENGL<br/>)"]
        ProcessRGBA["rgba[..., :3]<br/>Extract RGB channels"]
        ReturnArray["return np.ndarray[height, width, 3]"]
    end
    
    ReturnNone["return None"]
    
    Render --> CheckMode
    CheckMode -->|"rgb_array"| ComputeView
    CheckMode -->|"human"| ReturnNone
    ComputeView --> ComputeProj
    ComputeProj --> GetImage
    GetImage --> ProcessRGBA
    ProcessRGBA --> ReturnArray
```

### Default Camera Parameters

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `width` | 720 | Image width in pixels |
| `height` | 480 | Image height in pixels |
| `target_position` | `[0, 0, 0]` | Camera look-at point |
| `distance` | 1.4 | Camera distance from target |
| `yaw` | 45 | Camera yaw angle (degrees) |
| `pitch` | -30 | Camera pitch angle (degrees) |
| `roll` | 0 | Camera roll angle (degrees) |

**Sources:** [panda_gym/pybullet.py:101-153]()

### Camera Placement

The `place_visualizer()` method repositions the debug visualizer camera for the `"human"` render mode [panda_gym/pybullet.py:370-384]():

```python
place_visualizer(
    target_position=[0, 0, 0],
    distance=1.4,
    yaw=45,
    pitch=-30
)
```

### No-Rendering Context

The `no_rendering()` context manager temporarily disables rendering for performance [panda_gym/pybullet.py:386-391]():

```python
with sim.no_rendering():
    # Operations here don't trigger rendering updates
    sim.step()
```

**Sources:** [panda_gym/pybullet.py:370-391]()

---

## Friction Control

The wrapper provides methods to modify surface properties of bodies and links.

### Friction Methods

```mermaid
graph LR
    SetLateral["set_lateral_friction(<br/>    body, link, lateral_friction<br/>)"]
    SetSpinning["set_spinning_friction(<br/>    body, link, spinning_friction<br/>)"]
    
    ChangeDynamics["changeDynamics(<br/>    bodyUniqueId,<br/>    linkIndex,<br/>    lateralFriction/spinningFriction<br/>)"]
    
    SetLateral --> ChangeDynamics
    SetSpinning --> ChangeDynamics
```

Both methods use `link=-1` to modify the base body properties. Friction settings are applied after body creation and can be specified during geometry creation via optional parameters.

**Sources:** [panda_gym/pybullet.py:643-669]()

---

## Integration with panda-gym

The `PyBullet` wrapper is instantiated once per environment and shared between the robot and task components.

### Environment Composition Pattern

```mermaid
graph TB
    EnvInit["PandaReachEnv.__init__()"]
    
    subgraph "Component Initialization"
        CreateSim["sim = PyBullet(<br/>    render_mode=render_mode,<br/>    renderer=renderer<br/>)"]
        CreateRobot["robot = Panda(<br/>    sim,<br/>    block_gripper=True,<br/>    base_position=[-0.6, 0.0, 0.0],<br/>    control_type=control_type<br/>)"]
        CreateTask["task = Reach(<br/>    sim,<br/>    reward_type=reward_type<br/>)"]
    end
    
    SuperInit["super().__init__(<br/>    robot,<br/>    task,<br/>    render_width=...,<br/>    render_height=...,<br/>    ...<br/>)"]
    
    EnvInit --> CreateSim
    CreateSim --> CreateRobot
    CreateSim --> CreateTask
    CreateRobot --> SuperInit
    CreateTask --> SuperInit
```

**Sources:** [panda_gym/envs/panda_tasks.py:187-214]()

### Shared Simulation Instance

The same `PyBullet` instance is passed to both `Panda` robot and `Reach` task constructors. This allows:

1. **Robot**: Uses `sim.loadURDF()` to load Panda URDF, `sim.control_joints()` for control, and state query methods for observations
2. **Task**: Uses `sim.create_box()`, `sim.create_sphere()`, etc. for scene objects, and query methods for computing rewards

This shared-instance pattern ensures all components interact with the same physics simulation.

**Sources:** [panda_gym/envs/panda_tasks.py:201-203]()

---

## Usage Examples

### Creating and Controlling a Robot

```python
from panda_gym.pybullet import PyBullet

# Initialize simulation
sim = PyBullet(render_mode="rgb_array")

# Load robot URDF
sim.loadURDF(
    body_name="panda",
    fileName="franka_panda/panda.urdf",
    basePosition=[0.0, 0.0, 0.0],
    useFixedBase=True
)

# Control joints
sim.control_joints(
    body="panda",
    joints=[0, 1, 2, 3, 4, 5, 6],
    target_angles=[0.0, 0.5, 0.0, -1.5, 0.0, 2.0, 0.0],
    forces=[240.0] * 7
)

# Step simulation
sim.step()

# Query joint state
angle = sim.get_joint_angle("panda", joint=3)

sim.close()
```

**Sources:** [test/pybullet_test.py:110-122]()

### Creating Objects with Friction

```python
# Create a box with custom friction
sim.create_box(
    body_name="object",
    half_extents=[0.025, 0.025, 0.025],
    mass=1.0,
    position=[0.0, 0.0, 0.1],
    rgba_color=[1.0, 0.0, 0.0, 1.0],
    lateral_friction=0.8,
    spinning_friction=0.01
)

# Create a low-friction table surface
sim.create_table(
    length=0.6,
    width=0.6,
    height=0.4,
    lateral_friction=0.1,  # Low friction for sliding tasks
    spinning_friction=0.0
)
```

**Sources:** [panda_gym/pybullet.py:401-452](), [panda_gym/pybullet.py:611-641]()

### Using State Persistence

```python
# Save initial state
state_id = sim.save_state()

# Perform some actions
sim.step()
sim.step()

# Restore to saved state
sim.restore_state(state_id)

# Free the state when done
sim.remove_state(state_id)
```

**Sources:** [panda_gym/pybullet.py:76-99]()

---

## API Summary

### Object Creation
- `loadURDF(body_name, **kwargs)` [panda_gym/pybullet.py:393-399]()
- `create_box(body_name, half_extents, mass, position, ...)` [panda_gym/pybullet.py:401-452]()
- `create_cylinder(body_name, radius, height, mass, position, ...)` [panda_gym/pybullet.py:454-502]()
- `create_sphere(body_name, radius, mass, position, ...)` [panda_gym/pybullet.py:504-549]()
- `create_plane(z_offset)` [panda_gym/pybullet.py:596-609]()
- `create_table(length, width, height, x_offset, ...)` [panda_gym/pybullet.py:611-641]()

### State Queries
- `get_base_position(body)` [panda_gym/pybullet.py:155-165]()
- `get_base_orientation(body)` [panda_gym/pybullet.py:167-177]()
- `get_base_rotation(body, type)` [panda_gym/pybullet.py:179-196]()
- `get_base_velocity(body)` [panda_gym/pybullet.py:198-208]()
- `get_base_angular_velocity(body)` [panda_gym/pybullet.py:210-220]()
- `get_link_position(body, link)` [panda_gym/pybullet.py:222-233]()
- `get_link_orientation(body, link)` [panda_gym/pybullet.py:235-246]()
- `get_link_velocity(body, link)` [panda_gym/pybullet.py:248-259]()
- `get_link_angular_velocity(body, link)` [panda_gym/pybullet.py:261-272]()
- `get_joint_angle(body, joint)` [panda_gym/pybullet.py:274-284]()
- `get_joint_velocity(body, joint)` [panda_gym/pybullet.py:286-296]()

### State Manipulation
- `set_base_pose(body, position, orientation)` [panda_gym/pybullet.py:298-310]()
- `set_joint_angle(body, joint, angle)` [panda_gym/pybullet.py:323-331]()
- `set_joint_angles(body, joints, angles)` [panda_gym/pybullet.py:312-321]()

### Control
- `control_joints(body, joints, target_angles, forces)` [panda_gym/pybullet.py:333-348]()
- `inverse_kinematics(body, link, position, orientation)` [panda_gym/pybullet.py:350-368]()

### Simulation Control
- `step()` [panda_gym/pybullet.py:66-69]()
- `close()` [panda_gym/pybullet.py:71-74]()
- `save_state()` [panda_gym/pybullet.py:76-83]()
- `restore_state(state_id)` [panda_gym/pybullet.py:85-91]()
- `remove_state(state_id)` [panda_gym/pybullet.py:93-99]()

### Rendering
- `render(width, height, target_position, distance, yaw, pitch, roll)` [panda_gym/pybullet.py:101-153]()
- `place_visualizer(target_position, distance, yaw, pitch)` [panda_gym/pybullet.py:370-384]()
- `no_rendering()` [panda_gym/pybullet.py:386-391]()

### Properties & Friction
- `dt` property [panda_gym/pybullet.py:62-64]()
- `set_lateral_friction(body, link, lateral_friction)` [panda_gym/pybullet.py:643-655]()
- `set_spinning_friction(body, link, spinning_friction)` [panda_gym/pybullet.py:657-669]()

**Sources:** [panda_gym/pybullet.py:1-670]()

---

# Page: Environment Registration System

# Environment Registration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/index.rst](docs/index.rst)
- [panda_gym/__init__.py](panda_gym/__init__.py)
- [panda_gym/envs/__init__.py](panda_gym/envs/__init__.py)
- [panda_gym/envs/robots/__init__.py](panda_gym/envs/robots/__init__.py)
- [panda_gym/envs/tasks/__init__.py](panda_gym/envs/tasks/__init__.py)
- [test/envs_test.py](test/envs_test.py)
- [test/save_and_restore_test.py](test/save_and_restore_test.py)

</details>



## Purpose and Scope

This document explains how panda-gym environments are registered with the gymnasium framework and how the variant generation system creates 24 distinct environment IDs from 6 base tasks. The registration system is implemented in [panda_gym/__init__.py]() and executes automatically when the package is imported.

For information about the environment variants themselves (control types and reward types), see [Environment Variants](#4.1). For details on the underlying task and robot implementations, see [Core Abstractions](#3.1).

---

## Registration Mechanism

The registration system leverages gymnasium's `register` function to make environments available through the standard `gym.make()` API. All registration logic executes at package import time in the top-level `__init__.py` file.

### Registration Flow

```mermaid
graph TB
    IMPORT["Import panda_gym"]
    INIT["panda_gym/__init__.py<br/>executes"]
    LOOP["Loop over task × reward × control<br/>combinations"]
    BUILD["Build env_id string<br/>e.g., 'PandaReachDense-v3'"]
    REGISTER["Call gymnasium.register()"]
    APPEND["Append to ENV_IDS list"]
    AVAILABLE["Environment available via<br/>gym.make()"]
    
    IMPORT --> INIT
    INIT --> LOOP
    LOOP --> BUILD
    BUILD --> REGISTER
    REGISTER --> APPEND
    APPEND --> AVAILABLE
    
    LOOP -.->|"6 tasks × 2 rewards × 2 controls<br/>= 24 environments"| BUILD
```

**Sources:** [panda_gym/__init__.py:1-24]()

### Core Registration Code

The registration occurs through nested loops that iterate over all task, reward, and control combinations:

```python
for task in ["Reach", "Slide", "Push", "PickAndPlace", "Stack", "Flip"]:
    for reward_type in ["sparse", "dense"]:
        for control_type in ["ee", "joints"]:
            # Build environment ID
            # Call register()
            # Track in ENV_IDS
```

Each iteration calls gymnasium's `register()` function with the constructed environment ID, entry point, configuration kwargs, and episode length.

**Sources:** [panda_gym/__init__.py:10-24]()

---

## Variant Generation System

The system generates environment variants using a combinatorial approach across three dimensions:

### Dimension Matrix

| Dimension | Options | Count |
|-----------|---------|-------|
| Task | `Reach`, `Slide`, `Push`, `PickAndPlace`, `Stack`, `Flip` | 6 |
| Reward Type | `sparse`, `dense` | 2 |
| Control Type | `ee`, `joints` | 2 |
| **Total Variants** | | **24** |

### Generation Logic

```mermaid
graph LR
    TASKS["6 Tasks"]
    REWARDS["2 Reward Types"]
    CONTROLS["2 Control Types"]
    COMBINATOR["Combinatorial<br/>Generator"]
    VARIANTS["24 Environment<br/>Variants"]
    
    TASKS --> COMBINATOR
    REWARDS --> COMBINATOR
    CONTROLS --> COMBINATOR
    COMBINATOR --> VARIANTS
    
    TASKS -.->|"Reach, Slide, Push,<br/>PickAndPlace, Stack, Flip"| COMBINATOR
    REWARDS -.->|"sparse, dense"| COMBINATOR
    CONTROLS -.->|"ee, joints"| COMBINATOR
```

The generator systematically produces all 24 combinations, ensuring complete coverage of the variant space. Each variant is functionally distinct, with different observation spaces, action spaces, or reward structures.

**Sources:** [panda_gym/__init__.py:10-24]()

---

## Naming Convention

Environment IDs follow a structured naming pattern that encodes the task, control type, and reward type:

### Pattern Structure

```
Panda{Task}{ControlSuffix}{RewardSuffix}-v3
```

### Suffix Rules

| Type | Value | Suffix | Example |
|------|-------|--------|---------|
| **Reward** | `sparse` | *(empty)* | `PandaReach-v3` |
| **Reward** | `dense` | `Dense` | `PandaReachDense-v3` |
| **Control** | `ee` | *(empty)* | `PandaReach-v3` |
| **Control** | `joints` | `Joints` | `PandaReachJoints-v3` |

### Naming Logic

```mermaid
graph TD
    START["Start with 'Panda'"]
    TASK["Append task name"]
    CONTROL{"control_type == 'joints'?"}
    REWARD{"reward_type == 'dense'?"}
    VERSION["Append '-v3'"]
    ENVID["Final env_id"]
    
    START --> TASK
    TASK --> CONTROL
    CONTROL -->|"Yes"| CJOIN["Append 'Joints'"]
    CONTROL -->|"No"| REWARD
    CJOIN --> REWARD
    REWARD -->|"Yes"| RJOIN["Append 'Dense'"]
    REWARD -->|"No"| VERSION
    RJOIN --> VERSION
    VERSION --> ENVID
```

The version suffix `-v3` indicates the current API version. Sparse reward and end-effector control are considered defaults and receive no suffix, keeping IDs concise.

**Sources:** [panda_gym/__init__.py:13-15]()

### Example IDs

| Task | Control | Reward | Environment ID |
|------|---------|--------|----------------|
| Reach | `ee` | `sparse` | `PandaReach-v3` |
| Reach | `ee` | `dense` | `PandaReachDense-v3` |
| Reach | `joints` | `sparse` | `PandaReachJoints-v3` |
| Reach | `joints` | `dense` | `PandaReachJointsDense-v3` |
| Stack | `ee` | `sparse` | `PandaStack-v3` |
| Stack | `joints` | `dense` | `PandaStackJointsDense-v3` |

---

## Entry Point Specification

Each registered environment specifies an entry point that directs gymnasium to the appropriate environment class.

### Entry Point Pattern

All environment classes are located in `panda_gym.envs` and follow the naming pattern `Panda{Task}Env`:

```python
entry_point=f"panda_gym.envs:Panda{task}Env"
```

### Entry Point Mapping

```mermaid
graph LR
    REACH["PandaReach*-v3"]
    PUSH["PandaPush*-v3"]
    SLIDE["PandaSlide*-v3"]
    PAP["PandaPickAndPlace*-v3"]
    STACK["PandaStack*-v3"]
    FLIP["PandaFlip*-v3"]
    
    REACHCLS["panda_gym.envs:PandaReachEnv"]
    PUSHCLS["panda_gym.envs:PandaPushEnv"]
    SLIDECLS["panda_gym.envs:PandaSlideEnv"]
    PAPCLS["panda_gym.envs:PandaPickAndPlaceEnv"]
    STACKCLS["panda_gym.envs:PandaStackEnv"]
    FLIPCLS["panda_gym.envs:PandaFlipEnv"]
    
    REACH --> REACHCLS
    PUSH --> PUSHCLS
    SLIDE --> SLIDECLS
    PAP --> PAPCLS
    STACK --> STACKCLS
    FLIP --> FLIPCLS
```

The asterisk (*) represents any combination of control and reward suffixes. All variants of a given task share the same entry point class, with differentiation achieved through the `kwargs` parameter.

**Sources:** [panda_gym/__init__.py:19](), [panda_gym/envs/__init__.py:1-8]()

### Configuration via Kwargs

The `kwargs` parameter passes configuration to the environment constructor:

```python
kwargs={"reward_type": reward_type, "control_type": control_type}
```

These arguments are forwarded to the `RobotTaskEnv` base class, which configures the robot and task accordingly. This allows a single environment class to support multiple variants without code duplication.

**Sources:** [panda_gym/__init__.py:20]()

---

## Episode Length Configuration

The registration system sets task-specific episode length limits through the `max_episode_steps` parameter.

### Episode Length Rules

| Task | Max Episode Steps | Rationale |
|------|-------------------|-----------|
| `Reach` | 50 | Simple positioning task |
| `Push` | 50 | Single object manipulation |
| `Slide` | 50 | Single object manipulation |
| `PickAndPlace` | 50 | Single object, one phase |
| `Flip` | 50 | Single object orientation |
| `Stack` | 100 | Two objects, two phases (pick + stack) |

The `Stack` task receives double the episode length due to its increased complexity, requiring manipulation of two objects in sequence.

**Sources:** [panda_gym/__init__.py:21]()

### Episode Length Assignment Logic

```mermaid
graph TD
    REG["Registration Loop"]
    CHECK{"task == 'Stack'?"}
    LONG["max_episode_steps = 100"]
    SHORT["max_episode_steps = 50"]
    REGISTER["Pass to gymnasium.register()"]
    
    REG --> CHECK
    CHECK -->|"Yes"| LONG
    CHECK -->|"No"| SHORT
    LONG --> REGISTER
    SHORT --> REGISTER
```

This conditional assignment ensures each task has appropriate time to complete while maintaining standardization across similar complexity levels.

**Sources:** [panda_gym/__init__.py:21]()

---

## ENV_IDS List

The module exports an `ENV_IDS` list containing all registered environment identifiers, enabling programmatic access to available environments.

### ENV_IDS Structure

```python
ENV_IDS = []  # Initialized at module level

# Populated during registration loop
ENV_IDS.append(env_id)  # After each register() call
```

The list is built incrementally as each environment is registered, maintaining the same iteration order as the nested loops.

**Sources:** [panda_gym/__init__.py:8](), [panda_gym/__init__.py:24]()

### Usage Pattern

The `ENV_IDS` list enables test parameterization and environment enumeration:

```python
import panda_gym

# Access all environment IDs
for env_id in panda_gym.ENV_IDS:
    print(env_id)

# Test all environments
@pytest.mark.parametrize("env_id", panda_gym.ENV_IDS)
def test_env(env_id):
    env = gym.make(env_id)
    # ...
```

**Sources:** [test/envs_test.py:21-25](), [test/envs_test.py:28-31]()

### ENV_IDS Contents

After registration, `ENV_IDS` contains exactly 24 strings in iteration order:

```
['PandaReach-v3', 'PandaReachDense-v3', 'PandaReachJoints-v3', 
 'PandaReachJointsDense-v3', 'PandaSlide-v3', 'PandaSlideDense-v3', ...]
```

---

## Integration with Gymnasium

The registration system integrates seamlessly with gymnasium's environment registry, making panda-gym environments discoverable through standard APIs.

### Gymnasium Integration Flow

```mermaid
sequenceDiagram
    participant User
    participant Gymnasium
    participant Registry["Gymnasium Registry"]
    participant PandaInit["panda_gym/__init__.py"]
    participant EnvClass["PandaXxxEnv"]
    
    User->>User: "import panda_gym"
    User->>PandaInit: "Import triggers execution"
    PandaInit->>Registry: "register(id='PandaReach-v3', ...)"
    PandaInit->>Registry: "register(id='PandaReachDense-v3', ...)"
    Note over PandaInit,Registry: "Registers all 24 variants"
    
    User->>Gymnasium: "gym.make('PandaReach-v3')"
    Gymnasium->>Registry: "Lookup 'PandaReach-v3'"
    Registry-->>Gymnasium: "Entry point + kwargs"
    Gymnasium->>EnvClass: "Instantiate with kwargs"
    EnvClass-->>User: "Environment instance"
```

**Sources:** [panda_gym/__init__.py:17-22](), [test/envs_test.py:24]()

### Registration Parameters

Each `register()` call provides gymnasium with the information needed to instantiate environments:

| Parameter | Purpose | Example Value |
|-----------|---------|---------------|
| `id` | Unique environment identifier | `"PandaReach-v3"` |
| `entry_point` | Module path to environment class | `"panda_gym.envs:PandaReachEnv"` |
| `kwargs` | Constructor arguments | `{"reward_type": "sparse", "control_type": "ee"}` |
| `max_episode_steps` | Episode length limit | `50` or `100` |

**Sources:** [panda_gym/__init__.py:17-22]()

### Automatic Import Execution

The registration system activates automatically through Python's import mechanism. When `import panda_gym` executes:

1. The module's top-level code runs
2. Version information is loaded from `version.txt`
3. All 24 environments register with gymnasium
4. The `ENV_IDS` list populates
5. Environments become available to `gym.make()`

No explicit initialization or setup function is required. The package is immediately ready for use after import.

**Sources:** [panda_gym/__init__.py:1-24](), [test/save_and_restore_test.py:6](), [test/envs_test.py:5]()

---

## Testing and Validation

The registration system is validated through comprehensive test coverage that exercises all registered environments.

### Test Coverage

```mermaid
graph TB
    IMPORT["Import panda_gym"]
    ENVIDS["Access panda_gym.ENV_IDS"]
    PARAM["@pytest.mark.parametrize"]
    
    TEST1["test_env(env_id)<br/>Run environment"]
    TEST2["test_check_env(env_id)<br/>Gymnasium checker"]
    
    MAKE["gym.make(env_id)"]
    RUN["Execute episode"]
    CHECK["check_env()"]
    
    IMPORT --> ENVIDS
    ENVIDS --> PARAM
    PARAM --> TEST1
    PARAM --> TEST2
    
    TEST1 --> MAKE
    MAKE --> RUN
    
    TEST2 --> MAKE
    MAKE --> CHECK
```

Tests use pytest's parameterization feature with `ENV_IDS` to ensure every registered environment is validated.

**Sources:** [test/envs_test.py:21-31]()

### Test Implementation

The test suite verifies that each registered environment:
- Can be instantiated through `gym.make()`
- Supports the standard gymnasium API (`reset`, `step`, `close`)
- Passes gymnasium's environment checker
- Can be closed multiple times without error

**Sources:** [test/envs_test.py:8-31]()

---

# Page: Environments

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/index.rst](docs/index.rst)
- [docs/usage/advanced_rendering.rst](docs/usage/advanced_rendering.rst)
- [docs/usage/environments.rst](docs/usage/environments.rst)
- [examples/PickAndPlace.ipynb](examples/PickAndPlace.ipynb)
- [panda_gym/__init__.py](panda_gym/__init__.py)
- [panda_gym/envs/panda_tasks.py](panda_gym/envs/panda_tasks.py)
- [test/envs_test.py](test/envs_test.py)
- [test/pybullet_test.py](test/pybullet_test.py)
- [test/save_and_restore_test.py](test/save_and_restore_test.py)

</details>



This page provides a comprehensive overview of the environment system in panda-gym. It covers the structure and organization of the 24 environment variants, the registration system, and how environments are composed from robots and tasks. For specific details about environment variants and their configurations, see [Environment Variants](#4.1). For information about the Panda robot implementation, see [Panda Robot](#4.2). For task-specific details, see [Tasks Reference](#4.3).

## Environment Structure

panda-gym provides 24 environment variants derived from a systematic combination of three configuration axes:

- **6 Tasks**: Reach, Push, Slide, PickAndPlace, Stack, Flip
- **2 Control Types**: End-effector (`ee`) or joint-level (`joints`) control
- **2 Reward Types**: Sparse or dense rewards

This matrix produces 24 unique environment IDs following the naming convention: `Panda{Task}{ControlSuffix}{RewardSuffix}-v3`

| Configuration | Suffix | Example |
|--------------|--------|---------|
| End-effector control (default) | _(none)_ | `PandaReach-v3` |
| Joint control | `Joints` | `PandaReachJoints-v3` |
| Dense reward | `Dense` | `PandaReachDense-v3` |
| Joint control + Dense reward | `JointsDense` | `PandaReachJointsDense-v3` |

All environments are registered with the gymnasium registry and follow the standard gymnasium API for creation and interaction.

**Sources:** [panda_gym/__init__.py:10-24](), [docs/usage/environments.rst:6-23](), [README.md:54-63]()

## Environment Registration System

The registration system automatically generates all 24 environment variants using a triple-nested loop. Each environment is registered with gymnasium using the same base environment class but different keyword arguments.

```mermaid
graph TB
    subgraph "Registration Loop"
        TASKS["Task Loop<br/>6 tasks:<br/>Reach, Slide, Push,<br/>PickAndPlace, Stack, Flip"]
        REWARD["Reward Type Loop<br/>2 types:<br/>sparse, dense"]
        CONTROL["Control Type Loop<br/>2 types:<br/>ee, joints"]
    end
    
    TASKS --> REWARD
    REWARD --> CONTROL
    
    CONTROL --> NAMING["Build Environment ID<br/>Format: Panda{Task}{ControlSuffix}{RewardSuffix}-v3"]
    
    NAMING --> REGISTER["gymnasium.register()<br/>entry_point: panda_gym.envs:Panda{Task}Env<br/>kwargs: reward_type, control_type<br/>max_episode_steps: 100 (Stack) or 50"]
    
    REGISTER --> ENV_IDS["ENV_IDS list<br/>24 environment identifiers"]
    
    ENV_IDS --> GYMREG["Gymnasium Registry"]
    
    GYMREG --> USER["User Code<br/>gym.make(env_id)"]
    
    style NAMING fill:#f9f9f9
    style REGISTER fill:#f9f9f9
```

**Environment Registration Process**

The registration loop in [panda_gym/__init__.py:10-24]() performs the following:

1. Iterates over all task names
2. For each task, iterates over reward types (`sparse`, `dense`)
3. For each reward type, iterates over control types (`ee`, `joints`)
4. Constructs the environment ID with appropriate suffixes
5. Registers with gymnasium, pointing to the corresponding `Panda{Task}Env` class
6. Sets `max_episode_steps` to 100 for Stack (the most complex task) and 50 for others
7. Stores the environment ID in the `ENV_IDS` list for testing and reference

**Sources:** [panda_gym/__init__.py:1-24](), [test/envs_test.py:21-25]()

## Environment Composition

Each environment is composed of three core components that work together through the `RobotTaskEnv` framework:

```mermaid
graph LR
    subgraph "Concrete Environment Classes"
        REACH["PandaReachEnv"]
        PUSH["PandaPushEnv"]
        SLIDE["PandaSlideEnv"]
        PAP["PandaPickAndPlaceEnv"]
        STACK["PandaStackEnv"]
        FLIP["PandaFlipEnv"]
    end
    
    subgraph "Composition Components"
        SIM["PyBullet<br/>Physics simulation wrapper"]
        ROBOT["Panda<br/>Robot implementation<br/>block_gripper: True/False<br/>control_type: ee/joints"]
        TASK["Task Implementation<br/>Reach, Push, Slide, etc.<br/>reward_type: sparse/dense"]
    end
    
    RTE["RobotTaskEnv<br/>Composition framework<br/>Implements gymnasium.Env"]
    
    REACH --> RTE
    PUSH --> RTE
    SLIDE --> RTE
    PAP --> RTE
    STACK --> RTE
    FLIP --> RTE
    
    RTE --> SIM
    RTE --> ROBOT
    RTE --> TASK
    
    ROBOT --> SIM
    TASK --> SIM
    
    style RTE fill:#f9f9f9
```

**Composition Pattern**

Each concrete environment class (e.g., `PandaReachEnv`) follows the same initialization pattern defined in [panda_gym/envs/panda_tasks.py]():

1. **Create PyBullet instance**: Initializes the physics simulation with specified render mode and renderer
2. **Instantiate Panda robot**: Configures the robot with:
   - `block_gripper`: Set to `True` for tasks that don't require grasping (Reach, Push, Slide)
   - `control_type`: Either `"ee"` (end-effector) or `"joints"` based on variant
   - `base_position`: Fixed at `[-0.6, 0.0, 0.0]`
3. **Instantiate Task**: Creates the task-specific implementation with specified `reward_type`
4. **Initialize RobotTaskEnv**: Composes robot and task with rendering parameters

The `RobotTaskEnv` base class handles the gymnasium API implementation, delegating robot control to the `Panda` instance and task logic to the task implementation. For details on the core abstractions, see [Core Abstractions](#3.1).

**Sources:** [panda_gym/envs/panda_tasks.py:16-314](), [README.md:34-50]()

## Available Environments

The six base tasks represent increasing levels of manipulation complexity:

| Task | Gripper | Objects | Episode Length | Difficulty | Environment Class |
|------|---------|---------|----------------|------------|-------------------|
| **Reach** | Blocked | 0 | 50 | ⭐ | `PandaReachEnv` |
| **Push** | Blocked | 1 (cube) | 50 | ⭐⭐ | `PandaPushEnv` |
| **Slide** | Blocked | 1 (puck) | 50 | ⭐⭐ | `PandaSlideEnv` |
| **PickAndPlace** | Free | 1 (cube) | 50 | ⭐⭐⭐ | `PandaPickAndPlaceEnv` |
| **Flip** | Free | 1 (cube) | 50 | ⭐⭐⭐ | `PandaFlipEnv` |
| **Stack** | Free | 2 (cubes) | 100 | ⭐⭐⭐⭐ | `PandaStackEnv` |

**Complete Environment List**

All 24 registered environment IDs organized by configuration:

**Sparse Reward + End-Effector Control** (default):
- `PandaReach-v3`, `PandaPush-v3`, `PandaSlide-v3`, `PandaPickAndPlace-v3`, `PandaStack-v3`, `PandaFlip-v3`

**Dense Reward + End-Effector Control**:
- `PandaReachDense-v3`, `PandaPushDense-v3`, `PandaSlideDense-v3`, `PandaPickAndPlaceDense-v3`, `PandaStackDense-v3`, `PandaFlipDense-v3`

**Sparse Reward + Joint Control**:
- `PandaReachJoints-v3`, `PandaPushJoints-v3`, `PandaSlideJoints-v3`, `PandaPickAndPlaceJoints-v3`, `PandaStackJoints-v3`, `PandaFlipJoints-v3`

**Dense Reward + Joint Control**:
- `PandaReachJointsDense-v3`, `PandaPushJointsDense-v3`, `PandaSlideJointsDense-v3`, `PandaPickAndPlaceJointsDense-v3`, `PandaStackJointsDense-v3`, `PandaFlipJointsDense-v3`

For detailed information about each task's goal, observation space, and success criteria, see the individual task pages under [Tasks Reference](#4.3).

**Sources:** [docs/usage/environments.rst:1-66](), [panda_gym/__init__.py:10-24](), [README.md:54-63]()

## Environment Instantiation

Environments are instantiated using the standard gymnasium API. The `gym.make()` function looks up the environment ID in the registry and creates an instance with the registered configuration:

```mermaid
graph TB
    USER["User Code<br/>gym.make('PandaReach-v3', render_mode='human')"]
    
    USER --> GYMREG["Gymnasium Registry<br/>Lookup environment ID"]
    
    GYMREG --> ENTRY["Entry Point:<br/>panda_gym.envs:PandaReachEnv"]
    
    ENTRY --> KWARGS["Apply Registered Kwargs:<br/>reward_type='sparse'<br/>control_type='ee'"]
    
    KWARGS --> USERKWARGS["Apply User Kwargs:<br/>render_mode='human'"]
    
    USERKWARGS --> INIT["PandaReachEnv.__init__()<br/>Creates PyBullet, Panda, Reach"]
    
    INIT --> SUPER["Calls RobotTaskEnv.__init__()<br/>Composes robot + task"]
    
    SUPER --> ENVOBJ["Environment Instance<br/>Ready for reset() and step()"]
    
    style INIT fill:#f9f9f9
    style SUPER fill:#f9f9f9
```

**Example Usage**

```python
import gymnasium as gym
import panda_gym

# Create environment with default settings (sparse reward, ee control)
env = gym.make('PandaReach-v3', render_mode="human")

# Create environment with custom configuration
env = gym.make(
    'PandaStackDense-v3',  # Dense reward variant of Stack task
    render_mode="rgb_array",
    renderer="OpenGL",
    render_width=720,
    render_height=480
)
```

The `reward_type` and `control_type` parameters are fixed by the environment ID and cannot be overridden at instantiation time. Rendering parameters can be customized as keyword arguments to `gym.make()`.

**Sources:** [README.md:34-50](), [examples/PickAndPlace.ipynb:48-64]()

## Observation and Action Spaces

All panda-gym environments use a goal-conditioned design with dictionary observation spaces compatible with Hindsight Experience Replay (HER):

**Observation Space Structure**:
- `"observation"`: Robot state (end-effector or joint positions/velocities) and object states
- `"achieved_goal"`: Current achieved goal (e.g., object position/orientation)
- `"desired_goal"`: Target goal to achieve

**Action Space**:
- **End-effector control** (`ee`): 4-dimensional continuous action space
  - 3D displacement of the end-effector
  - Gripper control (open/close)
- **Joint control** (`joints`): 8-dimensional continuous action space
  - 7 joint positions for the Panda arm
  - Gripper control (open/close)

The specific observation dimensions and goal representations vary by task. For detailed space specifications, see [Panda Robot](#4.2) for robot observations and the individual task pages under [Tasks Reference](#4.3) for task-specific goals.

**Sources:** [docs/usage/environments.rst:6-23](), [panda_gym/envs/panda_tasks.py:16-314]()

## Episode Configuration

Episodes have task-specific maximum lengths configured during registration:

| Task Type | Max Episode Steps | Rationale |
|-----------|------------------|-----------|
| Reach, Push, Slide, PickAndPlace, Flip | 50 | Standard manipulation tasks |
| Stack | 100 | More complex; requires picking and placing two objects sequentially |

These limits apply to all variants of each task regardless of control type or reward type. Episodes terminate early if the task is successfully completed (for sparse rewards) or can run to the full limit (typical for dense rewards during training).

**Sources:** [panda_gym/__init__.py:21]()

## Testing and Validation

All 24 environment variants are systematically tested using pytest parametrization:

```mermaid
graph LR
    ENV_IDS["ENV_IDS List<br/>24 environment IDs"]
    
    ENV_IDS --> TEST1["test_env()<br/>Run 1000 random steps<br/>Check reset/step/close"]
    
    ENV_IDS --> TEST2["test_check_env()<br/>gymnasium.utils.env_checker<br/>Validate API compliance"]
    
    TEST1 --> PYTEST["pytest<br/>48 test cases total<br/>2 tests × 24 environments"]
    TEST2 --> PYTEST
    
    PYTEST --> CI["CI/CD Pipeline<br/>4 OS × 4 Python versions"]
```

The test suite in [test/envs_test.py]() verifies:
1. **Functional testing**: Each environment can be created, reset, stepped through 1000 random actions, and closed without errors
2. **API compliance**: Each environment passes gymnasium's official environment checker

**Sources:** [test/envs_test.py:1-32]()

## Related Pages

- **[Environment Variants](#4.1)**: Detailed explanation of control types and reward types
- **[Panda Robot](#4.2)**: Robot implementation, observation space, and control modes
- **[Tasks Reference](#4.3)**: Overview of task implementations and their common patterns
  - [Reach Task](#4.3.1), [Push Task](#4.3.2), [Slide Task](#4.3.3)
  - [PickAndPlace Task](#4.3.4), [Stack Task](#4.3.5), [Flip Task](#4.3.6)
- **[Core Abstractions](#3.1)**: `RobotTaskEnv`, `PyBulletRobot`, and `Task` base classes
- **[Basic Interaction](#5.1)**: Using the gymnasium API with panda-gym environments
- **[Rendering Options](#5.2)**: Configuring rendering modes and viewpoints

---

# Page: Environment Variants

# Environment Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/index.rst](docs/index.rst)
- [examples/PickAndPlace.ipynb](examples/PickAndPlace.ipynb)
- [panda_gym/__init__.py](panda_gym/__init__.py)
- [test/envs_test.py](test/envs_test.py)
- [test/save_and_restore_test.py](test/save_and_restore_test.py)

</details>



This page documents the 24 environment variants available in panda-gym and explains how they are generated from combinations of tasks, control modes, and reward types. For details about the Panda robot's control modes, see [Panda Robot](#4.2). For information about individual task specifications, see [Tasks Reference](#4.3). For implementation details of the registration system, see [Environment Registration System](#3.3).

## Overview

Panda-gym provides 24 registered gymnasium environments created by combining:
- **6 tasks**: Reach, Push, Slide, PickAndPlace, Stack, Flip
- **2 control types**: end-effector (`ee`) or joint-level (`joints`)
- **2 reward types**: sparse or dense

Each combination produces a unique environment ID registered with the gymnasium registry. All variants share the same underlying task implementation but differ in their action space (determined by control type) and reward function (determined by reward type).

**Sources:** [panda_gym/__init__.py:10-24]()

## Variant Generation System

The variant generation occurs programmatically at import time through nested loops in the package initialization file. The system creates all possible combinations and registers them with gymnasium.

### Generation Matrix

```mermaid
graph TB
    subgraph "Tasks[6 Tasks]"
        T1["Reach"]
        T2["Push"]
        T3["Slide"]
        T4["PickAndPlace"]
        T5["Stack"]
        T6["Flip"]
    end
    
    subgraph "Control Types[2 Types]"
        C1["ee<br/>(End-Effector)"]
        C2["joints<br/>(Joint-Level)"]
    end
    
    subgraph "Reward Types[2 Types]"
        R1["sparse"]
        R2["dense"]
    end
    
    subgraph "Registration Process"
        GEN["Variant Generator<br/>Triple Nested Loop"]
        REG["gymnasium.register()"]
    end
    
    subgraph "Output[24 Variants]"
        V1["PandaReach-v3"]
        V2["PandaReachDense-v3"]
        V3["PandaReachJoints-v3"]
        V4["PandaReachJointsDense-v3"]
        VDOTS["..."]
        V21["PandaFlip-v3"]
        V22["PandaFlipDense-v3"]
        V23["PandaFlipJoints-v3"]
        V24["PandaFlipJointsDense-v3"]
    end
    
    T1 --> GEN
    T2 --> GEN
    T3 --> GEN
    T4 --> GEN
    T5 --> GEN
    T6 --> GEN
    
    C1 --> GEN
    C2 --> GEN
    
    R1 --> GEN
    R2 --> GEN
    
    GEN --> REG
    
    REG --> V1
    REG --> V2
    REG --> V3
    REG --> V4
    REG --> VDOTS
    REG --> V21
    REG --> V22
    REG --> V23
    REG --> V24
```

**Sources:** [panda_gym/__init__.py:10-24]()

### Registration Code Flow

```mermaid
sequenceDiagram
    participant Import as "import panda_gym"
    participant Init as "__init__.py"
    participant Loop as "Triple Loop"
    participant Gym as "gymnasium.register()"
    participant List as "ENV_IDS list"
    
    Import->>Init: Execute module
    Init->>Loop: for task in tasks
    Loop->>Loop: for reward_type in types
    Loop->>Loop: for control_type in types
    
    Loop->>Loop: Build env_id string
    Note over Loop: "PandaReachJointsDense-v3"
    
    Loop->>Loop: Determine kwargs
    Note over Loop: {"reward_type": "dense",<br/>"control_type": "joints"}
    
    Loop->>Loop: Determine max_episode_steps
    Note over Loop: 100 for Stack, 50 otherwise
    
    Loop->>Gym: register(id, entry_point,<br/>kwargs, max_episode_steps)
    Loop->>List: ENV_IDS.append(env_id)
    
    Loop-->>Init: Repeat 24 times
```

**Sources:** [panda_gym/__init__.py:10-24]()

## Naming Convention

Environment IDs follow a strict naming pattern that encodes the configuration:

```
Panda{Task}{ControlSuffix}{RewardSuffix}-v3
```

### Naming Rules

| Component | Values | Suffix in Name | Example |
|-----------|--------|----------------|---------|
| Task | Reach, Push, Slide, PickAndPlace, Stack, Flip | Always included | `PandaReach` |
| Control Type | `ee` (default) | (none) | `PandaReach` |
| Control Type | `joints` | `Joints` | `PandaReachJoints` |
| Reward Type | `sparse` (default) | (none) | `PandaReach` |
| Reward Type | `dense` | `Dense` | `PandaReachDense` |
| Version | v3 | `-v3` | `PandaReach-v3` |

### Naming Examples

```mermaid
graph LR
    subgraph "Base Task"
        BASE["Panda + Task Name"]
    end
    
    subgraph "Control Suffix"
        CDEFAULT["(empty for ee)"]
        CJOINTS["Joints"]
    end
    
    subgraph "Reward Suffix"
        RDEFAULT["(empty for sparse)"]
        RDENSE["Dense"]
    end
    
    subgraph "Version"
        VER["-v3"]
    end
    
    subgraph "Examples"
        EX1["PandaReach-v3<br/>ee + sparse"]
        EX2["PandaReachDense-v3<br/>ee + dense"]
        EX3["PandaReachJoints-v3<br/>joints + sparse"]
        EX4["PandaReachJointsDense-v3<br/>joints + dense"]
    end
    
    BASE --> CDEFAULT
    BASE --> CJOINTS
    CDEFAULT --> RDEFAULT
    CDEFAULT --> RDENSE
    CJOINTS --> RDEFAULT
    CJOINTS --> RDENSE
    RDEFAULT --> VER
    RDENSE --> VER
    VER --> EX1
    VER --> EX2
    VER --> EX3
    VER --> EX4
```

**Sources:** [panda_gym/__init__.py:13-15]()

## Complete Variant List

All 24 registered environments:

| Task | Control: `ee` | Control: `joints` |
|------|---------------|-------------------|
| **Reach** | `PandaReach-v3`<br/>`PandaReachDense-v3` | `PandaReachJoints-v3`<br/>`PandaReachJointsDense-v3` |
| **Push** | `PandaPush-v3`<br/>`PandaPushDense-v3` | `PandaPushJoints-v3`<br/>`PandaPushJointsDense-v3` |
| **Slide** | `PandaSlide-v3`<br/>`PandaSlideDense-v3` | `PandaSlideJoints-v3`<br/>`PandaSlideJointsDense-v3` |
| **PickAndPlace** | `PandaPickAndPlace-v3`<br/>`PandaPickAndPlaceDense-v3` | `PandaPickAndPlaceJoints-v3`<br/>`PandaPickAndPlaceJointsDense-v3` |
| **Stack** | `PandaStack-v3`<br/>`PandaStackDense-v3` | `PandaStackJoints-v3`<br/>`PandaStackJointsDense-v3` |
| **Flip** | `PandaFlip-v3`<br/>`PandaFlipDense-v3` | `PandaFlipJoints-v3`<br/>`PandaFlipJointsDense-v3` |

**Sources:** [panda_gym/__init__.py:10-24](), [test/envs_test.py:21-25]()

## Configuration Parameters

Each variant is instantiated with two key parameters passed as `kwargs` during registration:

### Control Type Parameter

The `control_type` parameter determines the robot's action space:

| Value | Action Space | Description |
|-------|--------------|-------------|
| `"ee"` | `Box(4,)` | End-effector control: 3D position delta + gripper |
| `"joints"` | `Box(8,)` | Joint-level control: 7 joint positions + gripper |

The control type affects:
- Action space dimensionality
- Robot control mode (inverse kinematics vs. direct joint control)
- Learning difficulty (end-effector is typically easier)

**See [Panda Robot](#4.2) for detailed control mode specifications.**

### Reward Type Parameter

The `reward_type` parameter determines the reward function behavior:

| Value | Reward Range | Description |
|-------|--------------|-------------|
| `"sparse"` | `{-1, 0}` | Binary: 0 on success, -1 otherwise |
| `"dense"` | `[-∞, 0]` | Continuous: negative distance to goal |

The reward type affects:
- Learning difficulty (sparse rewards are more challenging)
- Suitability for exploration strategies (sparse rewards benefit from HER)
- Convergence speed

**Sources:** [panda_gym/__init__.py:11-20]()

## Episode Length Configuration

The `max_episode_steps` parameter varies by task:

```mermaid
graph TB
    subgraph "Episode Length Assignment"
        STACK["Stack Task"]
        OTHERS["All Other Tasks<br/>(Reach, Push, Slide,<br/>PickAndPlace, Flip)"]
        
        LEN100["max_episode_steps = 100"]
        LEN50["max_episode_steps = 50"]
    end
    
    STACK --> LEN100
    OTHERS --> LEN50
    
    LEN100 -.->|"Justification"| REASON100["More complex task<br/>requires more steps"]
    LEN50 -.->|"Justification"| REASON50["Standard length<br/>sufficient"]
```

The Stack task receives double the episode length (100 steps) compared to other tasks (50 steps) due to its increased complexity involving manipulation of two objects.

**Sources:** [panda_gym/__init__.py:21]()

## Using Variants

### Basic Usage

```python
import gymnasium as gym
import panda_gym

# Sparse reward, end-effector control
env = gym.make("PandaReach-v3")

# Dense reward, end-effector control
env = gym.make("PandaReachDense-v3")

# Sparse reward, joint control
env = gym.make("PandaReachJoints-v3")

# Dense reward, joint control
env = gym.make("PandaReachJointsDense-v3")
```

**Sources:** [README.md:34-50](), [examples/PickAndPlace.ipynb:48-64]()

### Programmatic Access

All registered environment IDs are available in the `ENV_IDS` list:

```python
import panda_gym

# List all 24 environment IDs
print(panda_gym.ENV_IDS)

# Iterate over all variants
for env_id in panda_gym.ENV_IDS:
    env = gym.make(env_id)
    # ... use environment
```

**Sources:** [panda_gym/__init__.py:8-24](), [test/envs_test.py:21-25]()

## Implementation Details

### Registration Process

Each variant is registered using `gymnasium.envs.registration.register()` with:

- **`id`**: The environment identifier string (e.g., `"PandaReachJointsDense-v3"`)
- **`entry_point`**: The class path (e.g., `"panda_gym.envs:PandaReachEnv"`)
- **`kwargs`**: Dictionary containing `reward_type` and `control_type`
- **`max_episode_steps`**: Integer (50 or 100)

All variants for the same task share the same entry point class (e.g., all Reach variants use `PandaReachEnv`). The class constructor receives the `kwargs` to configure its behavior.

```mermaid
graph LR
    subgraph "Registration Call"
        REG["gymnasium.register()"]
    end
    
    subgraph "Parameters"
        ID["id:<br/>'PandaReachJointsDense-v3'"]
        EP["entry_point:<br/>'panda_gym.envs:PandaReachEnv'"]
        KW["kwargs:<br/>{'reward_type': 'dense',<br/>'control_type': 'joints'}"]
        MS["max_episode_steps:<br/>50"]
    end
    
    subgraph "Result"
        ENV["gym.make() creates<br/>PandaReachEnv instance<br/>with specified config"]
    end
    
    ID --> REG
    EP --> REG
    KW --> REG
    MS --> REG
    REG --> ENV
```

**Sources:** [panda_gym/__init__.py:17-22]()

### Testing Coverage

All 24 variants are tested programmatically using pytest parametrization:

```python
@pytest.mark.parametrize("env_id", panda_gym.ENV_IDS)
def test_env(env_id):
    """Tests running panda gym envs."""
    env = gym.make(env_id)
    # ... test logic
```

This ensures that every variant:
- Can be instantiated via `gym.make()`
- Passes the gymnasium environment checker
- Runs through complete episodes without errors

**Sources:** [test/envs_test.py:21-31]()

## Variant Selection Guidelines

When choosing a variant for your use case:

| Consideration | Recommendation |
|---------------|----------------|
| Learning RL from scratch | Start with dense reward variants |
| Using HER or exploration methods | Sparse reward variants are ideal |
| Faster learning | End-effector control (`ee`) is easier |
| More realistic control | Joint control (`joints`) matches real robots |
| Complex stacking tasks | Use Stack variants (100 steps) |
| Simpler tasks | Other tasks (50 steps) |

**Sources:** [panda_gym/__init__.py:10-24]()

---

# Page: Panda Robot

# Panda Robot

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [panda_gym/envs/core.py](panda_gym/envs/core.py)
- [panda_gym/envs/robots/panda.py](panda_gym/envs/robots/panda.py)

</details>



## Purpose and Scope

This document describes the `Panda` robot implementation, which is the concrete robot class used in all panda-gym environments. It provides end-effector and joint-level control for the Franka Emika Panda manipulator in PyBullet simulation.

For information about the abstract robot interface that `Panda` implements, see [Core Abstractions](#3.1). For information about how the robot is composed with tasks to create environments, see [Architecture](#3).

---

## Class Structure

The `Panda` class inherits from `PyBulletRobot` and implements a 7-DOF robotic arm with a parallel-jaw gripper. It is the only robot implementation currently provided in panda-gym.

```mermaid
classDiagram
    class PyBulletRobot {
        <<abstract>>
        +sim: PyBullet
        +body_name: str
        +action_space: Space
        +joint_indices: ndarray
        +joint_forces: ndarray
        +set_action(action)* 
        +get_obs()* ndarray
        +reset()*
        +get_link_position(link) ndarray
        +get_joint_angle(joint) float
        +control_joints(target_angles)
        +inverse_kinematics(link, position, orientation) ndarray
    }
    
    class Panda {
        +block_gripper: bool
        +control_type: str
        +fingers_indices: ndarray
        +neutral_joint_values: ndarray
        +ee_link: int
        +set_action(action)
        +get_obs() ndarray
        +reset()
        +get_ee_position() ndarray
        +get_ee_velocity() ndarray
        +get_fingers_width() float
        +ee_displacement_to_target_arm_angles(ee_displacement) ndarray
        +arm_joint_ctrl_to_target_arm_angles(arm_joint_ctrl) ndarray
    }
    
    PyBulletRobot <|-- Panda
```

**Sources:** [panda_gym/envs/core.py:12-157](), [panda_gym/envs/robots/panda.py:10-141]()

---

## Initialization Parameters

The `Panda` class accepts several configuration parameters that determine its behavior:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `sim` | `PyBullet` | Required | The PyBullet simulation instance |
| `block_gripper` | `bool` | `False` | Whether the gripper is fixed closed (used in tasks that don't require grasping) |
| `base_position` | `np.ndarray` | `[0, 0, 0]` | Base position of the robot as (x, y, z) |
| `control_type` | `str` | `"ee"` | Control mode: `"ee"` for end-effector displacement or `"joints"` for joint angles |

**Sources:** [panda_gym/envs/robots/panda.py:21-28]()

---

## Control Modes

The Panda robot supports two distinct control modes that determine how actions are interpreted.

### End-Effector Control (`control_type="ee"`)

In end-effector control mode, actions represent desired displacements of the end-effector in Cartesian space. The robot uses inverse kinematics to compute the required joint angles.

```mermaid
graph LR
    A["Action<br/>(dx, dy, dz)"] --> B["Scale by 0.05"]
    B --> C["Current EE Position"]
    C --> D["Target EE Position"]
    D --> E["inverse_kinematics()"]
    E --> F["Target Joint Angles<br/>(7 values)"]
    F --> G["control_joints()"]
    G --> H["PyBullet Joint Control"]
```

The displacement is scaled by 0.05 to limit maximum change per step [panda_gym/envs/robots/panda.py:81](). The target z-position is clipped to prevent going below the table surface [panda_gym/envs/robots/panda.py:86]().

**Sources:** [panda_gym/envs/robots/panda.py:72-92]()

### Joint Control (`control_type="joints"`)

In joint control mode, actions directly specify desired changes to the 7 arm joint angles. This provides lower-level control but requires the agent to learn the robot's kinematics.

```mermaid
graph LR
    A["Action<br/>(Δθ₁...Δθ₇)"] --> B["Scale by 0.05"]
    B --> C["Current Joint Angles"]
    C --> D["Target Joint Angles<br/>(7 values)"]
    D --> E["control_joints()"]
    E --> F["PyBullet Joint Control"]
```

The joint control commands are scaled by 0.05 to limit maximum change per step [panda_gym/envs/robots/panda.py:103]().

**Sources:** [panda_gym/envs/robots/panda.py:94-107]()

---

## Action Space

The action space dimensionality depends on the control mode and gripper configuration:

| Configuration | Control Type | Block Gripper | Action Dimensions | Action Components |
|---------------|--------------|---------------|-------------------|-------------------|
| Default | `"ee"` | `False` | 4 | `[dx, dy, dz, gripper_ctrl]` |
| Blocked gripper | `"ee"` | `True` | 3 | `[dx, dy, dz]` |
| Joint control | `"joints"` | `False` | 8 | `[Δθ₁, Δθ₂, Δθ₃, Δθ₄, Δθ₅, Δθ₆, Δθ₇, gripper_ctrl]` |
| Joint + blocked | `"joints"` | `True` | 7 | `[Δθ₁, Δθ₂, Δθ₃, Δθ₄, Δθ₅, Δθ₆, Δθ₇]` |

All actions are normalized to the range `[-1.0, 1.0]` and clipped before processing [panda_gym/envs/robots/panda.py:54]().

### Gripper Control

When the gripper is not blocked, the final action component controls the gripper width. The gripper control is scaled by 0.2 and added to the current width [panda_gym/envs/robots/panda.py:65-67]():

```
target_fingers_width = current_fingers_width + (action[-1] * 0.2)
```

The gripper consists of two parallel fingers (joints 9 and 10), each controlled to half the target width [panda_gym/envs/robots/panda.py:69]().

**Sources:** [panda_gym/envs/robots/panda.py:31-33](), [panda_gym/envs/robots/panda.py:52-70]()

---

## Observation Space

The observation returned by `get_obs()` varies based on gripper configuration:

| Configuration | Observation Dimensions | Observation Components |
|---------------|------------------------|------------------------|
| Gripper free | 7 | `[ee_x, ee_y, ee_z, ee_vx, ee_vy, ee_vz, fingers_width]` |
| Gripper blocked | 6 | `[ee_x, ee_y, ee_z, ee_vx, ee_vy, ee_vz]` |

The observation always includes:
- **End-effector position** (3D): World coordinates of the end-effector link (link 11)
- **End-effector velocity** (3D): Linear velocity of the end-effector
- **Fingers width** (1D, optional): Combined width of both gripper fingers

**Sources:** [panda_gym/envs/robots/panda.py:109-119]()

---

## Physical Configuration

### URDF and Joint Structure

The Panda robot is loaded from the URDF file `franka_panda/panda.urdf` [panda_gym/envs/robots/panda.py:37](). The robot consists of:

- **7 arm joints** (indices 0-6): Revolute joints forming the 7-DOF arm
- **2 finger joints** (indices 9-10): Prismatic joints for the parallel-jaw gripper
- **End-effector link** (index 11): The tool center point

```mermaid
graph TD
    BASE["Base Link<br/>(fixed)"] --> J0["Joint 0<br/>(revolute)"]
    J0 --> J1["Joint 1<br/>(revolute)"]
    J1 --> J2["Joint 2<br/>(revolute)"]
    J2 --> J3["Joint 3<br/>(revolute)"]
    J3 --> J4["Joint 4<br/>(revolute)"]
    J4 --> J5["Joint 5<br/>(revolute)"]
    J5 --> J6["Joint 6<br/>(revolute)"]
    J6 --> HAND["Hand Link"]
    HAND --> F1["Finger Joint 9<br/>(prismatic)"]
    HAND --> F2["Finger Joint 10<br/>(prismatic)"]
    HAND --> EE["End-Effector Link 11<br/>(fixed, TCP)"]
```

**Sources:** [panda_gym/envs/robots/panda.py:36-46]()

### Joint Forces

Each joint is controlled with specific maximum forces [panda_gym/envs/robots/panda.py:41]():

| Joint Index | Type | Maximum Force (N or N·m) |
|-------------|------|--------------------------|
| 0-2 | Arm (shoulder/elbow) | 87.0 |
| 3-4 | Arm (wrist) | 87.0 and 12.0 |
| 5-6 | Arm (wrist rotation) | 120.0 |
| 9-10 | Gripper fingers | 170.0 |

### Friction Properties

The gripper fingers are configured with specific friction properties to enable stable grasping [panda_gym/envs/robots/panda.py:47-50]():

- **Lateral friction**: 1.0 (high friction for grasping)
- **Spinning friction**: 0.001 (low spinning friction)

### Neutral Pose

The robot's neutral pose is a canonical configuration used during reset [panda_gym/envs/robots/panda.py:45]():

```
neutral_joint_values = [0.00, 0.41, 0.00, -1.85, 0.00, 2.26, 0.79, 0.00, 0.00]
```

This pose positions the arm in a safe, stable configuration suitable for starting manipulation tasks.

**Sources:** [panda_gym/envs/robots/panda.py:40-50](), [panda_gym/envs/robots/panda.py:124-126]()

---

## Action Processing Pipeline

The complete action processing flow shows how user actions are transformed into joint commands:

```mermaid
graph TB
    START["step(action)"] --> SETACTION["robot.set_action(action)"]
    SETACTION --> CLIP["Clip action to [-1, 1]"]
    
    CLIP --> CTRLTYPE{"control_type?"}
    
    CTRLTYPE -->|"ee"| EE1["Extract displacement<br/>action[:3]"]
    CTRLTYPE -->|"joints"| J1["Extract joint ctrl<br/>action[:7]"]
    
    EE1 --> EE2["Scale by 0.05"]
    EE2 --> EE3["Add to current EE pos"]
    EE3 --> EE4["Clip z >= 0"]
    EE4 --> EE5["inverse_kinematics()"]
    EE5 --> TARGET["target_arm_angles<br/>(7 values)"]
    
    J1 --> J2["Scale by 0.05"]
    J2 --> J3["Add to current joint angles"]
    J3 --> TARGET
    
    TARGET --> GRIPPER{"block_gripper?"}
    
    GRIPPER -->|"True"| BLK["target_fingers = 0"]
    GRIPPER -->|"False"| FREE1["Extract gripper ctrl<br/>action[-1]"]
    FREE1 --> FREE2["Scale by 0.2"]
    FREE2 --> FREE3["Add to current width"]
    FREE3 --> FREE4["target_fingers_width"]
    
    BLK --> CONCAT["Concatenate arm + finger targets"]
    FREE4 --> CONCAT
    
    CONCAT --> CTRL["control_joints(target_angles)"]
    CTRL --> PB["PyBullet position control"]
    PB --> SIMSTEP["sim.step()"]
    SIMSTEP --> END["Physics simulation"]
```

**Sources:** [panda_gym/envs/robots/panda.py:52-70](), [panda_gym/envs/robots/panda.py:72-107]()

---

## Key Methods

### Core Interface Methods

These methods implement the abstract interface from `PyBulletRobot`:

#### `set_action(action: np.ndarray) -> None`

Processes the action and applies it to the robot. Handles both control modes and gripper control. See the action processing pipeline above for details.

**Sources:** [panda_gym/envs/robots/panda.py:52-70]()

#### `get_obs() -> np.ndarray`

Returns the robot's observation consisting of end-effector position, velocity, and optionally gripper width.

**Sources:** [panda_gym/envs/robots/panda.py:109-119]()

#### `reset() -> None`

Resets the robot to its neutral pose by calling `set_joint_neutral()`.

**Sources:** [panda_gym/envs/robots/panda.py:121-126]()

### Helper Methods

#### `ee_displacement_to_target_arm_angles(ee_displacement: np.ndarray) -> np.ndarray`

Converts end-effector displacement to target joint angles using inverse kinematics. Used in end-effector control mode.

**Sources:** [panda_gym/envs/robots/panda.py:72-92]()

#### `arm_joint_ctrl_to_target_arm_angles(arm_joint_ctrl: np.ndarray) -> np.ndarray`

Converts joint control commands to target joint angles by adding to current angles. Used in joint control mode.

**Sources:** [panda_gym/envs/robots/panda.py:94-107]()

#### `get_ee_position() -> np.ndarray`

Returns the world position of the end-effector link (link 11) as (x, y, z).

**Sources:** [panda_gym/envs/robots/panda.py:134-136]()

#### `get_ee_velocity() -> np.ndarray`

Returns the linear velocity of the end-effector as (vx, vy, vz).

**Sources:** [panda_gym/envs/robots/panda.py:138-140]()

#### `get_fingers_width() -> float`

Returns the combined width of both gripper fingers by summing their joint angles.

**Sources:** [panda_gym/envs/robots/panda.py:128-132]()

---

## Usage in Environments

The `Panda` robot is instantiated and used by all panda-gym environments through the `RobotTaskEnv` composition pattern. Different tasks configure the robot differently:

| Task Category | block_gripper | Rationale |
|---------------|---------------|-----------|
| Reach | `True` | No object manipulation, only positioning |
| Push | `True` | Contact-based manipulation, gripper not needed |
| Slide | `True` | Contact-based manipulation, gripper not needed |
| PickAndPlace | `False` | Requires grasping |
| Stack | `False` | Requires grasping and manipulation |
| Flip | `False` | Requires grasping and orientation control |

The control type is specified when registering environments, creating variants like `PandaReach-v3` (end-effector) and `PandaReachJoints-v3` (joint control).

**Sources:** [panda_gym/envs/robots/panda.py:24]()

---

## Integration with PyBullet

The `Panda` class relies on several inherited methods from `PyBulletRobot` to interact with the physics simulation:

| Inherited Method | Purpose |
|------------------|---------|
| `control_joints()` | Apply position control to joints |
| `inverse_kinematics()` | Compute IK for end-effector control |
| `get_link_position()` | Query link positions |
| `get_link_velocity()` | Query link velocities |
| `get_joint_angle()` | Query joint angles |
| `set_joint_angles()` | Directly set joint positions (used in reset) |

These methods delegate to the `PyBullet` wrapper, which provides a high-level interface to PyBullet's C++ physics engine. For more details on the simulation layer, see [PyBullet Wrapper](#3.2).

**Sources:** [panda_gym/envs/core.py:79-156]()

---

# Page: Tasks Reference

# Tasks Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [panda_gym/envs/tasks/flip.py](panda_gym/envs/tasks/flip.py)
- [panda_gym/envs/tasks/pick_and_place.py](panda_gym/envs/tasks/pick_and_place.py)
- [panda_gym/envs/tasks/push.py](panda_gym/envs/tasks/push.py)
- [panda_gym/envs/tasks/reach.py](panda_gym/envs/tasks/reach.py)
- [panda_gym/envs/tasks/slide.py](panda_gym/envs/tasks/slide.py)
- [panda_gym/envs/tasks/stack.py](panda_gym/envs/tasks/stack.py)

</details>



## Purpose and Scope

This document provides an overview of the six manipulation tasks available in panda-gym and their common implementation patterns. Each task is a concrete implementation of the abstract `Task` class defined in the core abstractions layer (see [Core Abstractions](#3.1)). Tasks define the objective, observation space, reward function, and success criteria for manipulation problems, and are combined with the Panda robot (see [Panda Robot](#4.2)) to create complete environments (see [Environment Variants](#4.1)).

For detailed documentation of individual tasks, see:
- [Reach Task](#4.3.1) - End-effector positioning
- [Push Task](#4.3.2) - Object pushing to target location  
- [Slide Task](#4.3.3) - Low-friction object sliding
- [PickAndPlace Task](#4.3.4) - Grasping and placement
- [Stack Task](#4.3.5) - Stacking two objects
- [Flip Task](#4.3.6) - Object orientation control

## Task Implementations Overview

All six tasks are located in [panda_gym/envs/tasks/]() and inherit from the abstract `Task` class. The following table summarizes their key properties:

| Task | Class | File | Difficulty | Gripper | Objects | Episode Length |
|------|-------|------|------------|---------|---------|----------------|
| Reach | `Reach` | `reach.py` | ⭐ | Blocked | 0 | 50 |
| Push | `Push` | `push.py` | ⭐⭐ | Blocked | 1 | 50 |
| Slide | `Slide` | `slide.py` | ⭐⭐ | Blocked | 1 | 50 |
| PickAndPlace | `PickAndPlace` | `pick_and_place.py` | ⭐⭐⭐ | Free | 1 | 50 |
| Flip | `Flip` | `flip.py` | ⭐⭐⭐ | Free | 1 | 50 |
| Stack | `Stack` | `stack.py` | ⭐⭐⭐⭐ | Free | 2 | 100 |

Sources: [panda_gym/envs/tasks/reach.py](), [panda_gym/envs/tasks/push.py](), [panda_gym/envs/tasks/slide.py](), [panda_gym/envs/tasks/pick_and_place.py](), [panda_gym/envs/tasks/flip.py](), [panda_gym/envs/tasks/stack.py]()

## Task Class Hierarchy

```mermaid
classDiagram
    class Task {
        <<abstract>>
        +sim: PyBullet
        +np_random: Generator
        +goal: ndarray
        +_create_scene()* void
        +get_obs()* ndarray
        +get_achieved_goal()* ndarray  
        +reset()* void
        +is_success(achieved, desired)* ndarray
        +compute_reward(achieved, desired)* ndarray
    }
    
    class Reach {
        +get_ee_position: Callable
        +distance_threshold: float
        +goal_range_low: ndarray
        +goal_range_high: ndarray
        +_create_scene() void
        +get_obs() ndarray
        +get_achieved_goal() ndarray
        +reset() void
        +_sample_goal() ndarray
        +is_success() ndarray
        +compute_reward() ndarray
    }
    
    class Push {
        +object_size: float
        +distance_threshold: float
        +goal_range_low: ndarray
        +goal_range_high: ndarray
        +obj_range_low: ndarray
        +obj_range_high: ndarray
        +_create_scene() void
        +get_obs() ndarray
        +get_achieved_goal() ndarray
        +reset() void
        +_sample_goal() ndarray
        +_sample_object() ndarray
        +is_success() ndarray
        +compute_reward() ndarray
    }
    
    class Slide {
        +object_size: float
        +distance_threshold: float
        +goal_x_offset: float
        +_create_scene() void
        +get_obs() ndarray
        +get_achieved_goal() ndarray
        +reset() void
        +_sample_goal() ndarray
        +_sample_object() ndarray
        +is_success() ndarray
        +compute_reward() ndarray
    }
    
    class PickAndPlace {
        +object_size: float
        +distance_threshold: float
        +goal_z_range: float
        +_create_scene() void
        +get_obs() ndarray
        +get_achieved_goal() ndarray
        +reset() void
        +_sample_goal() ndarray
        +_sample_object() ndarray
        +is_success() ndarray
        +compute_reward() ndarray
    }
    
    class Flip {
        +object_size: float
        +distance_threshold: float
        +_create_scene() void
        +get_obs() ndarray
        +get_achieved_goal() ndarray
        +reset() void
        +_sample_goal() ndarray
        +_sample_object() ndarray
        +is_success() ndarray
        +compute_reward() ndarray
    }
    
    class Stack {
        +object_size: float
        +distance_threshold: float
        +_create_scene() void
        +get_obs() ndarray
        +get_achieved_goal() ndarray
        +reset() void
        +_sample_goal() ndarray
        +_sample_objects() tuple
        +is_success() ndarray
        +compute_reward() ndarray
    }
    
    Task <|-- Reach
    Task <|-- Push
    Task <|-- Slide
    Task <|-- PickAndPlace
    Task <|-- Flip
    Task <|-- Stack
```

Sources: [panda_gym/envs/tasks/reach.py:9-64](), [panda_gym/envs/tasks/push.py:9-97](), [panda_gym/envs/tasks/slide.py:9-101](), [panda_gym/envs/tasks/pick_and_place.py:10-95](), [panda_gym/envs/tasks/flip.py:11-90](), [panda_gym/envs/tasks/stack.py:9-130]()

## Core Task Interface

### Required Abstract Methods

Every task must implement five abstract methods defined by the `Task` base class:

| Method | Purpose | Return Type | Vectorized |
|--------|---------|-------------|------------|
| `_create_scene()` | Initialize PyBullet scene objects | `None` | No |
| `get_obs()` | Return task-specific observations | `np.ndarray` | No |
| `get_achieved_goal()` | Extract current achieved goal state | `np.ndarray` | No |
| `reset()` | Sample new goal and reset scene | `None` | No |
| `is_success(achieved, desired, info)` | Check if goal is achieved | `np.ndarray` (bool) | Yes |
| `compute_reward(achieved, desired, info)` | Calculate reward signal | `np.ndarray` (float32) | Yes |

The `is_success()` and `compute_reward()` methods must be vectorized to support batched goal-conditioned computation, as required by Hindsight Experience Replay (HER).

Sources: [panda_gym/envs/tasks/reach.py:9-64](), [panda_gym/envs/tasks/push.py:9-97]()

## Scene Creation Pattern

All tasks follow a consistent pattern for creating their simulation scenes:

```mermaid
graph TB
    Start["Task.__init__(sim, ...)"]
    NoRender["sim.no_rendering() context"]
    Plane["sim.create_plane(z_offset=-0.4)"]
    Table["sim.create_table(length, width, height, x_offset)"]
    Objects["Create task-specific objects"]
    Targets["Create ghost target visualizations"]
    End["Scene ready"]
    
    Start --> NoRender
    NoRender --> Plane
    Plane --> Table
    Table --> Objects
    Objects --> Targets
    Targets --> End
    
    subgraph "Task-Specific Objects"
        Reach_Obj["Reach: sphere target only"]
        Push_Obj["Push: box object + box target"]
        Slide_Obj["Slide: cylinder object + cylinder target"]
        Pick_Obj["PickAndPlace: box object + box target"]
        Flip_Obj["Flip: textured box + textured target"]
        Stack_Obj["Stack: 2 boxes + 2 targets"]
    end
```

Sources: [panda_gym/envs/tasks/reach.py:24-37](), [panda_gym/envs/tasks/push.py:26-46](), [panda_gym/envs/tasks/slide.py:27-50](), [panda_gym/envs/tasks/pick_and_place.py:28-49](), [panda_gym/envs/tasks/flip.py:25-47](), [panda_gym/envs/tasks/stack.py:26-61]()

### Common Scene Elements

| Element | PyBullet Method | Parameters | All Tasks |
|---------|-----------------|------------|-----------|
| Ground plane | `sim.create_plane()` | `z_offset=-0.4` | Yes |
| Table | `sim.create_table()` | Length: 1.1-1.4m, Width: 0.7m, Height: 0.4m | Yes |
| Target (ghost) | `sim.create_box/sphere/cylinder()` | `mass=0.0`, `ghost=True`, `rgba_color=[..., 0.3]` | Yes |
| Manipulation objects | `sim.create_box/cylinder()` | `mass=1.0-2.0`, task-specific sizes | All except Reach |

Sources: [panda_gym/envs/tasks/reach.py:28-37](), [panda_gym/envs/tasks/push.py:30-46](), [panda_gym/envs/tasks/stack.py:30-61]()

## Goal Representation and Achievement

```mermaid
graph LR
    subgraph "Goal Types"
        R["Reach<br/>get_ee_position()"]
        P["Push<br/>get_base_position(object)"]
        S["Slide<br/>get_base_position(object)"]
        PP["PickAndPlace<br/>get_base_position(object)"]
        F["Flip<br/>get_base_rotation(object, quaternion)"]
        ST["Stack<br/>get_base_position(object1 + object2)"]
    end
    
    subgraph "Goal Dimensions"
        D3["3D Position<br/>(x, y, z)"]
        D4["4D Quaternion<br/>(x, y, z, w)"]
        D6["6D Position<br/>2 × (x, y, z)"]
    end
    
    subgraph "Distance Metrics"
        Euclidean["distance()<br/>Euclidean L2 norm"]
        Angular["angle_distance()<br/>Quaternion angular distance"]
    end
    
    R --> D3
    P --> D3
    S --> D3
    PP --> D3
    F --> D4
    ST --> D6
    
    D3 --> Euclidean
    D4 --> Angular
    D6 --> Euclidean
```

Sources: [panda_gym/envs/tasks/reach.py:42-44](), [panda_gym/envs/tasks/push.py:64-66](), [panda_gym/envs/tasks/flip.py:58-60](), [panda_gym/envs/tasks/stack.py:87-91]()

### Goal Implementation Details

| Task | `get_achieved_goal()` Implementation | Dimensions | Notes |
|------|-------------------------------------|------------|-------|
| `Reach` | `self.get_ee_position()` | 3 | Callback to robot's end-effector position |
| `Push` | `self.sim.get_base_position("object")` | 3 | Object position only |
| `Slide` | `self.sim.get_base_position("object")` | 3 | Object position only |
| `PickAndPlace` | `self.sim.get_base_position("object")` | 3 | Object position only |
| `Flip` | `self.sim.get_base_rotation("object", "quaternion")` | 4 | Orientation as quaternion |
| `Stack` | `np.concatenate((pos1, pos2))` | 6 | Both object positions concatenated |

Sources: [panda_gym/envs/tasks/reach.py:42-44](), [panda_gym/envs/tasks/push.py:64-66](), [panda_gym/envs/tasks/slide.py:68-70](), [panda_gym/envs/tasks/pick_and_place.py:60-62](), [panda_gym/envs/tasks/flip.py:58-60](), [panda_gym/envs/tasks/stack.py:87-91]()

## Task Observations

The `get_obs()` method returns task-specific state information that supplements the robot's observations:

| Task | Observation Components | Total Dimensions |
|------|------------------------|------------------|
| `Reach` | Empty array | 0 |
| `Push` | position (3) + rotation (4) + velocity (3) + angular_velocity (3) | 13 |
| `Slide` | position (3) + rotation (4) + velocity (3) + angular_velocity (3) | 13 |
| `PickAndPlace` | position (3) + rotation (4) + velocity (3) + angular_velocity (3) | 13 |
| `Flip` | position (3) + rotation_quat (4) + velocity (3) + angular_velocity (4) | 14 |
| `Stack` | object1 (13) + object2 (13) | 26 |

The `Reach` task returns an empty observation array because the task state is fully captured by the robot's end-effector position, which is included in the robot observations.

Sources: [panda_gym/envs/tasks/reach.py:39-40](), [panda_gym/envs/tasks/push.py:48-62](), [panda_gym/envs/tasks/slide.py:52-66](), [panda_gym/envs/tasks/pick_and_place.py:51-58](), [panda_gym/envs/tasks/flip.py:49-56](), [panda_gym/envs/tasks/stack.py:63-85]()

### Observation Retrieval from PyBullet

```mermaid
graph TB
    GetObs["task.get_obs()"]
    
    subgraph "PyBullet Queries"
        GetPos["sim.get_base_position(body_name)"]
        GetRot["sim.get_base_rotation(body_name)"]
        GetVel["sim.get_base_velocity(body_name)"]
        GetAngVel["sim.get_base_angular_velocity(body_name)"]
    end
    
    Concat["np.concatenate([position, rotation, velocity, angular_velocity])"]
    Return["Return observation array"]
    
    GetObs --> GetPos
    GetObs --> GetRot
    GetObs --> GetVel
    GetObs --> GetAngVel
    
    GetPos --> Concat
    GetRot --> Concat
    GetVel --> Concat
    GetAngVel --> Concat
    
    Concat --> Return
```

Sources: [panda_gym/envs/tasks/push.py:48-62](), [panda_gym/envs/tasks/slide.py:52-66](), [panda_gym/envs/tasks/stack.py:63-85]()

## Reward Functions

All tasks support two reward types configured via the `reward_type` initialization parameter:

### Sparse Reward

```python
def compute_reward(self, achieved_goal, desired_goal, info={}):
    d = distance(achieved_goal, desired_goal)
    if self.reward_type == "sparse":
        return -np.array(d > self.distance_threshold, dtype=np.float32)
```

Returns `-1.0` if distance exceeds threshold, `0.0` otherwise. This creates a binary reward signal suitable for goal-conditioned RL with HER.

### Dense Reward

```python
def compute_reward(self, achieved_goal, desired_goal, info={}):
    d = distance(achieved_goal, desired_goal)
    if self.reward_type == "dense":
        return -d.astype(np.float32)
```

Returns the negative distance, providing a continuous gradient toward the goal.

Sources: [panda_gym/envs/tasks/reach.py:59-64](), [panda_gym/envs/tasks/push.py:92-97](), [panda_gym/envs/tasks/slide.py:96-101](), [panda_gym/envs/tasks/pick_and_place.py:90-95](), [panda_gym/envs/tasks/flip.py:85-90](), [panda_gym/envs/tasks/stack.py:125-130]()

### Reward Type Comparison

| Reward Type | Value Range | Best For | HER Compatible |
|-------------|-------------|----------|----------------|
| `"sparse"` | `{-1.0, 0.0}` | Goal-conditioned RL, more realistic | Yes |
| `"dense"` | `(-∞, 0.0]` | Faster learning, debugging | Yes |

Both reward types are compatible with HER because they are computed from `achieved_goal` and `desired_goal` pairs.

## Success Criteria

The `is_success()` method determines task completion:

```mermaid
graph LR
    IsSuccess["is_success(achieved, desired)"]
    ComputeDist["Compute distance metric"]
    Compare["d < distance_threshold"]
    Return["Return boolean array"]
    
    IsSuccess --> ComputeDist
    ComputeDist --> Compare
    Compare --> Return
    
    subgraph "Distance Metrics"
        EuclideanDist["distance()<br/>For position-based tasks"]
        AngleDist["angle_distance()<br/>For Flip task"]
    end
    
    ComputeDist --> EuclideanDist
    ComputeDist --> AngleDist
```

Sources: [panda_gym/envs/tasks/reach.py:55-57](), [panda_gym/envs/tasks/push.py:88-90](), [panda_gym/envs/tasks/flip.py:81-83]()

### Success Thresholds

| Task | Distance Metric | Default Threshold | Configurable Parameter |
|------|-----------------|-------------------|------------------------|
| `Reach` | `distance()` | 0.05 | `distance_threshold` |
| `Push` | `distance()` | 0.05 | `distance_threshold` |
| `Slide` | `distance()` | 0.05 | `distance_threshold` |
| `PickAndPlace` | `distance()` | 0.05 | `distance_threshold` |
| `Flip` | `angle_distance()` | 0.2 radians | `distance_threshold` |
| `Stack` | `distance()` | 0.1 | `distance_threshold` |

The `Stack` task uses a larger threshold (0.1 vs 0.05) to account for the difficulty of precisely positioning two objects.

Sources: [panda_gym/envs/tasks/reach.py:10-17](), [panda_gym/envs/tasks/push.py:10-17](), [panda_gym/envs/tasks/slide.py:10-18](), [panda_gym/envs/tasks/pick_and_place.py:11-19](), [panda_gym/envs/tasks/flip.py:12-18](), [panda_gym/envs/tasks/stack.py:10-17]()

## Randomization and Reset

Each task implements randomization in its `reset()` method:

```mermaid
graph TB
    Reset["task.reset()"]
    SampleGoal["_sample_goal()"]
    SampleObj["_sample_object() or _sample_objects()"]
    SetTargetPose["sim.set_base_pose(target, goal, ...)"]
    SetObjectPose["sim.set_base_pose(object, position, ...)"]
    
    Reset --> SampleGoal
    Reset --> SampleObj
    SampleGoal --> SetTargetPose
    SampleObj --> SetObjectPose
    
    subgraph "Goal Sampling Methods"
        UniformPos["Uniform position sampling<br/>np_random.uniform(low, high)"]
        RandomQuat["Random quaternion<br/>R.random(random_state).as_quat()"]
        StackedPos["Stacked configuration<br/>object2 on top of object1"]
    end
    
    SampleGoal --> UniformPos
    SampleGoal --> RandomQuat
    SampleGoal --> StackedPos
```

Sources: [panda_gym/envs/tasks/reach.py:46-53](), [panda_gym/envs/tasks/push.py:68-86](), [panda_gym/envs/tasks/flip.py:62-79](), [panda_gym/envs/tasks/stack.py:93-118]()

### Sampling Range Configuration

| Task | Goal Sampling Parameters | Object Sampling Parameters |
|------|-------------------------|----------------------------|
| `Reach` | `goal_range=0.3` (3D cube) | N/A |
| `Push` | `goal_xy_range=0.3` (planar) | `obj_xy_range=0.3` (planar) |
| `Slide` | `goal_xy_range=0.3`, `goal_x_offset=0.4` | `obj_xy_range=0.3` (planar) |
| `PickAndPlace` | `goal_xy_range=0.3`, `goal_z_range=0.2` | `obj_xy_range=0.3` (planar) |
| `Flip` | Random quaternion (scipy) | `obj_xy_range=0.3` (planar) |
| `Stack` | `goal_xy_range=0.3` (stacked offset) | `obj_xy_range=0.3` (both objects) |

All ranges are centered around `[0, 0, z]` in the robot's coordinate frame.

Sources: [panda_gym/envs/tasks/reach.py:16-23](), [panda_gym/envs/tasks/push.py:15-25](), [panda_gym/envs/tasks/slide.py:15-26](), [panda_gym/envs/tasks/pick_and_place.py:16-27](), [panda_gym/envs/tasks/flip.py:17-24](), [panda_gym/envs/tasks/stack.py:15-25]()

### Goal Sampling Special Cases

**Slide Task**: Goals are offset in the x-direction by 0.4m to require pushing the object across the table surface [panda_gym/envs/tasks/slide.py:16,23]().

**PickAndPlace Task**: 30% of goals have `z=0` (on table surface), 70% are elevated up to 0.2m above the table [panda_gym/envs/tasks/pick_and_place.py:70-76]().

**Stack Task**: Goals are sampled as a stacked configuration with `object2` positioned one cube height above `object1` [panda_gym/envs/tasks/stack.py:101-107]().

## Object Physical Properties

```mermaid
graph TB
    subgraph "Object Properties by Task"
        Reach["Reach<br/>No objects<br/>Only target sphere"]
        Push["Push<br/>Box: 0.04m<br/>Mass: 1.0kg<br/>Color: Green"]
        Slide["Slide<br/>Cylinder: 0.06m radius<br/>Mass: 1.0kg<br/>Friction: 0.04"]
        Pick["PickAndPlace<br/>Box: 0.04m<br/>Mass: 1.0kg<br/>Color: Green"]
        Flip["Flip<br/>Box: 0.04m<br/>Mass: 1.0kg<br/>Texture: colored_cube.png"]
        Stack["Stack<br/>Box1: 0.04m, Mass: 2.0kg, Blue<br/>Box2: 0.04m, Mass: 1.0kg, Green"]
    end
    
    subgraph "PyBullet Creation Methods"
        CreateBox["sim.create_box(body_name, half_extents, mass, position, rgba_color/texture)"]
        CreateCyl["sim.create_cylinder(body_name, radius, height, mass, position, lateral_friction)"]
        CreateSphere["sim.create_sphere(body_name, radius, mass, position)"]
    end
    
    Push --> CreateBox
    Pick --> CreateBox
    Flip --> CreateBox
    Stack --> CreateBox
    Slide --> CreateCyl
    Reach --> CreateSphere
```

Sources: [panda_gym/envs/tasks/reach.py:30-37](), [panda_gym/envs/tasks/push.py:32-38](), [panda_gym/envs/tasks/slide.py:33-40](), [panda_gym/envs/tasks/pick_and_place.py:35-41](), [panda_gym/envs/tasks/flip.py:32-38](), [panda_gym/envs/tasks/stack.py:32-53]()

### Object Properties Table

| Task | Shape | Body Name(s) | Dimensions | Mass(es) | Special Properties |
|------|-------|--------------|------------|----------|-------------------|
| `Reach` | Sphere | `"target"` | radius=0.02 | 0.0 (ghost) | Visualization only |
| `Push` | Box | `"object"` | 0.04m cube | 1.0 kg | Standard friction |
| `Slide` | Cylinder | `"object"` | radius=0.03m | 1.0 kg | `lateral_friction=0.04` |
| `PickAndPlace` | Box | `"object"` | 0.04m cube | 1.0 kg | Standard friction |
| `Flip` | Box | `"object"` | 0.04m cube | 1.0 kg | Textured for visibility |
| `Stack` | Two boxes | `"object1"`, `"object2"` | 0.04m cubes | 2.0 kg, 1.0 kg | Different masses and colors |

Ghost targets (visualization objects with `mass=0.0` and `ghost=True`) are created for all tasks to show the desired goal location.

Sources: [panda_gym/envs/tasks/reach.py:30-37](), [panda_gym/envs/tasks/push.py:29-46](), [panda_gym/envs/tasks/slide.py:30-50](), [panda_gym/envs/tasks/pick_and_place.py:31-49](), [panda_gym/envs/tasks/flip.py:28-47](), [panda_gym/envs/tasks/stack.py:29-61]()

## Task Complexity Hierarchy

The six tasks form a difficulty progression:

```mermaid
graph TB
    subgraph "Level 1: Basic Positioning"
        T1["Reach<br/>Class: Reach<br/>File: reach.py<br/>Gripper: Blocked<br/>Objects: 0<br/>Goal: EE position"]
    end
    
    subgraph "Level 2: Indirect Manipulation"
        T2["Push<br/>Class: Push<br/>File: push.py<br/>Gripper: Blocked<br/>Objects: 1 box<br/>Goal: Object position"]
        T3["Slide<br/>Class: Slide<br/>File: slide.py<br/>Gripper: Blocked<br/>Objects: 1 cylinder<br/>Goal: Object position<br/>Special: Low friction"]
    end
    
    subgraph "Level 3: Grasping Tasks"
        T4["PickAndPlace<br/>Class: PickAndPlace<br/>File: pick_and_place.py<br/>Gripper: Free<br/>Objects: 1 box<br/>Goal: Object position"]
        T5["Flip<br/>Class: Flip<br/>File: flip.py<br/>Gripper: Free<br/>Objects: 1 box<br/>Goal: Object orientation"]
    end
    
    subgraph "Level 4: Multi-Object"
        T6["Stack<br/>Class: Stack<br/>File: stack.py<br/>Gripper: Free<br/>Objects: 2 boxes<br/>Goal: Two positions<br/>Episodes: 100 steps"]
    end
    
    T1 --> T2
    T1 --> T3
    T2 --> T4
    T3 --> T4
    T4 --> T6
    T5 --> T6
```

Sources: [panda_gym/envs/tasks/reach.py](), [panda_gym/envs/tasks/push.py](), [panda_gym/envs/tasks/slide.py](), [panda_gym/envs/tasks/pick_and_place.py](), [panda_gym/envs/tasks/flip.py](), [panda_gym/envs/tasks/stack.py]()

### Difficulty Factors

| Factor | Simple Tasks | Advanced Tasks |
|--------|-------------|----------------|
| Gripper Control | Blocked (Reach, Push, Slide) | Free (PickAndPlace, Flip, Stack) |
| Action Space | End-effector or joint positioning | Includes gripper actuation |
| State Space | Low-dimensional | Higher-dimensional with object dynamics |
| Goal Type | Single position/orientation | Multiple positions (Stack) |
| Episode Length | 50 steps | 100 steps (Stack only) |
| Success Rate | Higher | Lower |

Tasks with blocked grippers automatically close the gripper to a fixed position, simplifying the control problem. Tasks with free grippers require learning when and how to grasp objects.

## Common Initialization Parameters

All task classes accept these parameters in their `__init__()` methods:

| Parameter | Type | Default | Description | All Tasks |
|-----------|------|---------|-------------|-----------|
| `sim` | `PyBullet` | Required | Simulation instance | Yes |
| `reward_type` | `str` | `"sparse"` | Reward function type (`"sparse"` or `"dense"`) | Yes |
| `distance_threshold` | `float` | Task-specific | Success threshold (varies by task) | Yes |

Additional task-specific parameters control sampling ranges for goals and objects. These parameters allow customization of task difficulty by adjusting the workspace size.

Sources: [panda_gym/envs/tasks/reach.py:10-17](), [panda_gym/envs/tasks/push.py:10-17](), [panda_gym/envs/tasks/slide.py:10-18](), [panda_gym/envs/tasks/pick_and_place.py:11-19](), [panda_gym/envs/tasks/flip.py:12-18](), [panda_gym/envs/tasks/stack.py:10-17]()

---

# Page: Reach Task

# Reach Task

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [panda_gym/envs/core.py](panda_gym/envs/core.py)
- [panda_gym/envs/tasks/reach.py](panda_gym/envs/tasks/reach.py)

</details>



This page documents the `Reach` task implementation, the simplest manipulation task in panda-gym. This task requires the robot's end-effector to reach a randomly sampled target position in 3D space without requiring gripper manipulation.

For information about other tasks, see [Tasks Reference](#4.3). For details on how tasks integrate with robots to form complete environments, see [Core Abstractions](#3.1).

## Overview

The Reach task is the foundational task in panda-gym, serving as the simplest benchmark for learning goal-conditioned robotic control. It focuses purely on end-effector positioning without object manipulation or gripper control.

**Key Characteristics:**
- **Difficulty:** ⭐ (Easiest)
- **Gripper Required:** No (gripper is blocked in a closed position)
- **Episode Length:** 50 steps
- **Objects:** 0 (only a target marker)
- **Goal Type:** 3D position (x, y, z)
- **Distance Threshold:** 0.05 meters (5 cm)

The task is implemented in the `Reach` class at [panda_gym/envs/tasks/reach.py:9-65]().

Sources: [panda_gym/envs/tasks/reach.py:1-65]()

## Task Objective

The objective is to position the robot's end-effector at a randomly sampled target location in 3D space. The target is visualized as a semi-transparent green sphere that marks the desired goal position.

```mermaid
graph TB
    subgraph "3D Workspace"
        EE["End-Effector<br/>Current Position"]
        TARGET["Target Sphere<br/>Goal Position"]
        TABLE["Table Surface<br/>z = 0.0"]
    end
    
    subgraph "Goal Sampling Range"
        RANGE["Cubic region:<br/>x: [-0.15, 0.15]<br/>y: [-0.15, 0.15]<br/>z: [0.0, 0.3]"]
    end
    
    EE -->|"Move to reach"| TARGET
    RANGE -->|"Target sampled from"| TARGET
    TARGET -->|"Above"| TABLE
    
    style TARGET fill:#fff
    style EE fill:#fff
```

Sources: [panda_gym/envs/tasks/reach.py:10-23](), [panda_gym/envs/tasks/reach.py:50-53]()

## Implementation Structure

The `Reach` class inherits from the abstract `Task` base class and implements all required methods for task definition.

```mermaid
classDiagram
    class Task {
        <<abstract>>
        +sim: PyBullet
        +goal: np.ndarray
        +reset()* None
        +get_obs()* np.ndarray
        +get_achieved_goal()* np.ndarray
        +get_goal() np.ndarray
        +is_success()* np.ndarray
        +compute_reward()* np.ndarray
    }
    
    class Reach {
        +reward_type: str
        +distance_threshold: float
        +get_ee_position: callable
        +goal_range_low: np.ndarray
        +goal_range_high: np.ndarray
        +__init__(sim, get_ee_position, reward_type, distance_threshold, goal_range)
        +_create_scene() None
        +reset() None
        +get_obs() np.ndarray
        +get_achieved_goal() np.ndarray
        +_sample_goal() np.ndarray
        +is_success(achieved_goal, desired_goal, info) np.ndarray
        +compute_reward(achieved_goal, desired_goal, info) np.ndarray
    }
    
    Task <|-- Reach
```

**Constructor Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `sim` | `PyBullet` | Required | Simulation instance |
| `get_ee_position` | `callable` | Required | Function returning end-effector position |
| `reward_type` | `str` | `"sparse"` | Either `"sparse"` or `"dense"` |
| `distance_threshold` | `float` | `0.05` | Success threshold in meters |
| `goal_range` | `float` | `0.3` | Size of goal sampling cube in meters |

Sources: [panda_gym/envs/tasks/reach.py:9-25](), [panda_gym/envs/core.py:159-195]()

## Scene Setup

The task creates a minimal scene consisting of a ground plane, table, and target sphere. The scene is created once during initialization.

```mermaid
graph TB
    subgraph "Scene Objects"
        PLANE["Plane<br/>z_offset = -0.4<br/>(ground surface)"]
        TABLE["Table<br/>length=1.1, width=0.7, height=0.4<br/>x_offset=-0.3"]
        TARGET["Target Sphere<br/>body_name='target'<br/>radius=0.02<br/>mass=0.0<br/>ghost=True<br/>rgba=[0.1, 0.9, 0.1, 0.3]"]
    end
    
    PLANE -->|"Supports"| TABLE
    TABLE -->|"Provides workspace"| TARGET
    
    style PLANE fill:#fff
    style TABLE fill:#fff
    style TARGET fill:#fff
```

The target sphere has the following properties:
- **Ghost Object:** `mass=0.0` and `ghost=True` make it non-physical (no collisions)
- **Visual Marker:** Semi-transparent green color (RGB: 0.1, 0.9, 0.1, alpha: 0.3)
- **Small Radius:** 0.02 meters (2 cm) for precise visual feedback

Sources: [panda_gym/envs/tasks/reach.py:27-37]()

## Goal Sampling

Goals are uniformly sampled from a cubic region above the table surface on each episode reset.

**Sampling Region:**

| Axis | Minimum | Maximum | Range |
|------|---------|---------|-------|
| x | -0.15 m | +0.15 m | 0.3 m |
| y | -0.15 m | +0.15 m | 0.3 m |
| z | 0.0 m | +0.3 m | 0.3 m |

The region is centered at the origin (0, 0, 0) in the robot's reference frame, with the table surface at z=0.

```mermaid
sequenceDiagram
    participant Env as "RobotTaskEnv"
    participant Reach as "Reach Task"
    participant Sim as "PyBullet"
    participant RNG as "np_random"
    
    Env->>Reach: reset()
    Reach->>Reach: _sample_goal()
    Reach->>RNG: uniform(goal_range_low, goal_range_high)
    RNG-->>Reach: goal [x, y, z]
    Reach->>Sim: set_base_pose("target", goal, orientation)
    Note over Sim: Target sphere moved to goal position
    Reach-->>Env: (goal sampled and visualized)
```

The `_sample_goal()` method at [panda_gym/envs/tasks/reach.py:50-53]() uses the environment's random number generator for reproducibility:

```python
goal = self.np_random.uniform(self.goal_range_low, self.goal_range_high)
```

Sources: [panda_gym/envs/tasks/reach.py:46-53](), [panda_gym/envs/tasks/reach.py:22-23]()

## Observation Space

The Reach task follows the goal-conditioned reinforcement learning paradigm with a dictionary observation space containing three components:

### Task-Specific Observations

The `get_obs()` method returns an **empty array** at [panda_gym/envs/tasks/reach.py:39-40](). All necessary information is captured by the achieved goal and desired goal.

### Achieved Goal

The `get_achieved_goal()` method returns the current end-effector position as a 3D coordinate:

```python
ee_position = np.array(self.get_ee_position())
return ee_position  # shape: (3,)
```

The `get_ee_position` function is provided during initialization and typically calls the robot's `get_link_position()` method for the end-effector link.

### Desired Goal

The desired goal is retrieved via the inherited `get_goal()` method from the `Task` base class, returning the sampled target position as a 3D coordinate (shape: `(3,)`).

### Complete Observation Dictionary

When integrated into `RobotTaskEnv`, the complete observation has this structure:

| Key | Shape | Description |
|-----|-------|-------------|
| `observation` | `(n,)` | Concatenation of robot observation + task observation (task returns empty array) |
| `achieved_goal` | `(3,)` | Current end-effector position (x, y, z) |
| `desired_goal` | `(3,)` | Target position (x, y, z) |

Sources: [panda_gym/envs/tasks/reach.py:39-48](), [panda_gym/envs/core.py:265-274]()

## Success Criteria

Success is determined by the Euclidean distance between the achieved goal (end-effector position) and the desired goal (target position).

```mermaid
graph LR
    AG["Achieved Goal<br/>(end-effector position)"]
    DG["Desired Goal<br/>(target position)"]
    DIST["Euclidean Distance<br/>d = ||achieved - desired||"]
    THRESH["Distance Threshold<br/>0.05 meters"]
    SUCCESS["is_success<br/>bool"]
    
    AG --> DIST
    DG --> DIST
    DIST --> COMP["Compare"]
    THRESH --> COMP
    COMP -->|"d < threshold"| SUCCESS
    
    style SUCCESS fill:#fff
```

The `is_success()` method at [panda_gym/envs/tasks/reach.py:55-57]() implements this check:

```python
d = distance(achieved_goal, desired_goal)
return np.array(d < self.distance_threshold, dtype=bool)
```

Where:
- `distance()` is a utility function computing Euclidean distance
- `self.distance_threshold` defaults to 0.05 meters (5 cm)
- Returns a boolean numpy array for vectorized computation

Sources: [panda_gym/envs/tasks/reach.py:55-57](), [panda_gym/utils.py:1-6]()

## Reward Computation

The task supports two reward types: **sparse** and **dense**, configurable via the `reward_type` parameter.

### Sparse Reward

Returns `-1.0` if the distance exceeds the threshold, `0.0` if within threshold:

```python
if self.reward_type == "sparse":
    return -np.array(d > self.distance_threshold, dtype=np.float32)
```

### Dense Reward

Returns the negative Euclidean distance, providing gradient information:

```python
else:
    return -d.astype(np.float32)
```

**Comparison:**

| Reward Type | Formula | Range | Learning Difficulty |
|-------------|---------|-------|---------------------|
| Sparse | `-1.0` if `d > 0.05` else `0.0` | `{-1.0, 0.0}` | Harder (requires exploration) |
| Dense | `-d` | `(-∞, 0.0]` | Easier (gradient signal) |

```mermaid
graph TB
    subgraph "Reward Computation Flow"
        AG["achieved_goal"]
        DG["desired_goal"]
        DIST["distance(achieved_goal, desired_goal)"]
        TYPE{{"reward_type<br/>parameter"}}
        SPARSE["Sparse Reward<br/>-float(d > threshold)"]
        DENSE["Dense Reward<br/>-d"]
        REWARD["reward value"]
    end
    
    AG --> DIST
    DG --> DIST
    DIST --> TYPE
    TYPE -->|"'sparse'"| SPARSE
    TYPE -->|"'dense'"| DENSE
    SPARSE --> REWARD
    DENSE --> REWARD
    
    style REWARD fill:#fff
```

Sources: [panda_gym/envs/tasks/reach.py:59-64]()

## Integration with Environment

The `Reach` task is composed with the `Panda` robot via `RobotTaskEnv` to create complete environments. The task interacts with the environment lifecycle through specific method calls.

```mermaid
sequenceDiagram
    participant User
    participant RTE as "RobotTaskEnv"
    participant Panda as "Panda Robot"
    participant Reach as "Reach Task"
    
    Note over User,Reach: Episode Reset
    User->>RTE: reset()
    RTE->>Panda: reset()
    RTE->>Reach: reset()
    Reach->>Reach: _sample_goal()
    Note over Reach: Target sphere positioned
    RTE->>Panda: get_obs()
    RTE->>Reach: get_obs()
    RTE->>Reach: get_achieved_goal()
    RTE->>Reach: get_goal()
    RTE-->>User: observation dict
    
    Note over User,Reach: Episode Step
    User->>RTE: step(action)
    RTE->>Panda: set_action(action)
    Note over RTE: sim.step() - physics update
    RTE->>Panda: get_obs()
    RTE->>Reach: get_obs()
    RTE->>Reach: get_achieved_goal()
    RTE->>Reach: get_goal()
    RTE->>Reach: compute_reward(achieved_goal, desired_goal, info)
    Reach-->>RTE: reward
    RTE->>Reach: is_success(achieved_goal, desired_goal, info)
    Reach-->>RTE: is_success
    RTE-->>User: obs, reward, terminated, truncated, info
```

**Key Integration Points:**

1. **Initialization:** `get_ee_position` callback is passed from the robot to the task at [panda_gym/envs/tasks/reach.py:13]()
2. **Reset:** Task samples a new goal and positions the target marker
3. **Observation:** Task provides achieved goal (end-effector position) and desired goal
4. **Reward:** Task computes reward based on distance and reward type
5. **Termination:** Task determines success via `is_success()` method

Sources: [panda_gym/envs/tasks/reach.py:9-65](), [panda_gym/envs/core.py:197-326]()

## Environment Variants

The Reach task is used to create four environment variants through different control and reward configurations:

| Environment ID | Control Type | Reward Type |
|----------------|--------------|-------------|
| `PandaReach-v3` | End-effector | Sparse |
| `PandaReachDense-v3` | End-effector | Dense |
| `PandaReachJoints-v3` | Joint | Sparse |
| `PandaReachJointsDense-v3` | Joint | Dense |

All variants share the same task logic but differ in:
- **Control Interface:** End-effector position control vs. joint angle control (see [Panda Robot](#4.2))
- **Reward Signal:** Sparse binary reward vs. dense distance-based reward

For details on how these variants are registered, see [Environment Registration System](#3.3).

Sources: [panda_gym/envs/tasks/reach.py:1-65]()

## Usage Example

```python
import gymnasium as gym
import panda_gym

# Create environment with sparse rewards
env = gym.make("PandaReach-v3", render_mode="human")

# Reset and get initial observation
observation, info = env.reset()

# observation is a dictionary with:
# - observation['observation']: robot state (end-effector pos, vel, etc.)
# - observation['achieved_goal']: current end-effector position [x, y, z]
# - observation['desired_goal']: target position [x, y, z]

for _ in range(1000):
    # Random action (end-effector control)
    action = env.action_space.sample()
    
    # Step environment
    observation, reward, terminated, truncated, info = env.step(action)
    
    # Check if target reached
    if info['is_success']:
        print("Target reached!")
        break

env.close()
```

Sources: [panda_gym/envs/tasks/reach.py:1-65](), [panda_gym/envs/core.py:197-326]()

---

# Page: Push Task

# Push Task

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [panda_gym/envs/core.py](panda_gym/envs/core.py)
- [panda_gym/envs/tasks/push.py](panda_gym/envs/tasks/push.py)

</details>



This page documents the Push task, one of six manipulation tasks available in panda-gym. The Push task requires the robot to push a cube object to a target position on the table without using the gripper. For an overview of all tasks, see [Tasks Reference](#4.3). For information about how tasks combine with robots to create environments, see [Core Abstractions](#3.1).

## Purpose and Scope

The Push task is a moderate-difficulty manipulation task (⭐⭐ difficulty) that tests the robot's ability to manipulate objects through contact without grasping. The agent must learn to position the end-effector to push a movable cube to a target location. This task does not require gripper control—the gripper remains in a fixed state throughout the episode.

**Key Characteristics:**
- **Difficulty:** Moderate (⭐⭐)
- **Gripper Required:** No (gripper state is blocked)
- **Episode Length:** 50 steps
- **Objects:** 1 movable cube, 1 ghost target marker
- **Goal Type:** 3D position (primarily x-y positioning on table)

## Task Overview

The Push task presents a simple but non-trivial manipulation challenge: move a cube from a random starting position to a random target position through pushing motions.

### Scene Setup

The task creates a standardized manipulation scene consisting of:

| Element | Type | Purpose | Properties |
|---------|------|---------|------------|
| Plane | Static | Ground surface | z_offset = -0.4 |
| Table | Static | Work surface | 1.1m × 0.7m × 0.4m height |
| Object (cube) | Dynamic | Manipulandum | 0.04m sides, mass = 1.0 kg, green |
| Target (cube) | Ghost | Goal visualization | 0.04m sides, semi-transparent green |

```mermaid
graph TB
    subgraph "Push Task Scene"
        PLANE["Plane<br/>(ground surface)"]
        TABLE["Table<br/>(1.1m x 0.7m x 0.4m)"]
        OBJECT["object<br/>(green cube, mass=1.0kg)<br/>0.04m sides"]
        TARGET["target<br/>(ghost cube)<br/>semi-transparent"]
        EE["Robot End-Effector<br/>(from Panda robot)"]
    end
    
    subgraph "Task Configuration"
        OBJ_RANGE["obj_xy_range<br/>default: 0.3m"]
        GOAL_RANGE["goal_xy_range<br/>default: 0.3m"]
        THRESHOLD["distance_threshold<br/>default: 0.05m"]
    end
    
    PLANE -->|"supports"| TABLE
    TABLE -->|"supports"| OBJECT
    TABLE -->|"supports"| TARGET
    EE -->|"pushes"| OBJECT
    OBJECT -.->|"move to"| TARGET
    
    OBJ_RANGE -.->|"constrains sampling"| OBJECT
    GOAL_RANGE -.->|"constrains sampling"| TARGET
    THRESHOLD -.->|"defines success"| TARGET
```

**Diagram: Push Task Scene Composition**

Sources: [panda_gym/envs/tasks/push.py:29-46]()

### Goal Specification

During each episode reset, both the object and target positions are randomly sampled within configurable ranges around the table center. The goal is defined as the 3D position of the target marker.

**Sampling Ranges (relative to table center):**
- Object initial position: ±0.15m in x and y (configurable via `obj_xy_range`)
- Goal position: ±0.15m in x and y (configurable via `goal_xy_range`)
- Z-position is fixed at `object_size / 2` (0.02m) to keep objects on the table surface

## Implementation Details

The Push task is implemented in the `Push` class, which inherits from the abstract `Task` base class.

```mermaid
classDiagram
    class Task {
        <<abstract>>
        +sim: PyBullet
        +goal: np.ndarray
        +reset()
        +get_obs()
        +get_achieved_goal()
        +get_goal()
        +is_success()
        +compute_reward()
    }
    
    class Push {
        +reward_type: str
        +distance_threshold: float
        +object_size: float
        +goal_range_low: np.ndarray
        +goal_range_high: np.ndarray
        +obj_range_low: np.ndarray
        +obj_range_high: np.ndarray
        +__init__(sim, reward_type, distance_threshold, goal_xy_range, obj_xy_range)
        +_create_scene()
        +_sample_goal()
        +_sample_object()
        +get_obs()
        +get_achieved_goal()
        +reset()
        +is_success()
        +compute_reward()
    }
    
    Task <|-- Push
```

**Diagram: Push Class Structure**

Sources: [panda_gym/envs/core.py:159-195](), [panda_gym/envs/tasks/push.py:9-98]()

### Constructor Parameters

The `Push` class constructor accepts the following configuration parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `sim` | PyBullet | Required | Simulation instance |
| `reward_type` | str | `"sparse"` | Reward function type: `"sparse"` or `"dense"` |
| `distance_threshold` | float | `0.05` | Success threshold in meters |
| `goal_xy_range` | float | `0.3` | Range for goal sampling (±range/2) |
| `obj_xy_range` | float | `0.3` | Range for object initial position sampling (±range/2) |

Sources: [panda_gym/envs/tasks/push.py:10-17]()

## Observation Space

The Push task provides a 13-dimensional observation vector that captures the complete state of the manipulated object.

### Task Observation Components

The observation returned by `Push.get_obs()` concatenates four components:

| Component | Dimensions | Description | Range |
|-----------|------------|-------------|-------|
| `object_position` | 3 | Position as (x, y, z) in world frame | Approx. [-0.5, 0.5] per axis |
| `object_rotation` | 4 | Orientation as quaternion (x, y, z, w) | [-1, 1] (normalized) |
| `object_velocity` | 3 | Linear velocity as (vx, vy, vz) | Variable |
| `object_angular_velocity` | 3 | Angular velocity as (wx, wy, wz) | Variable |

**Total Task Observation:** 13 dimensions

```mermaid
graph LR
    subgraph "Push.get_obs() Flow"
        A["sim.get_base_position('object')"]
        B["sim.get_base_rotation('object')"]
        C["sim.get_base_velocity('object')"]
        D["sim.get_base_angular_velocity('object')"]
        
        E["np.concatenate()"]
        F["observation<br/>(13D array)"]
    end
    
    A -->|"3D position"| E
    B -->|"4D quaternion"| E
    C -->|"3D velocity"| E
    D -->|"3D angular velocity"| E
    E --> F
```

**Diagram: Observation Construction**

Sources: [panda_gym/envs/tasks/push.py:48-62]()

### Full Environment Observation

When combined with the robot observation in `RobotTaskEnv`, the complete observation becomes a dictionary with three keys:

- **`observation`**: Concatenation of robot observation and task observation
- **`achieved_goal`**: Current object position (3D)
- **`desired_goal`**: Target position (3D)

The robot observation size depends on the control mode (see [Panda Robot](#4.2)). For end-effector control, the combined observation is approximately 28 dimensions (15D robot + 13D task).

Sources: [panda_gym/envs/core.py:265-274]()

## Goals and Success Criteria

The Push task uses goal-conditioned reinforcement learning with separate achieved and desired goal representations.

### Achieved Goal

The achieved goal is simply the current 3D position of the object:

```
achieved_goal = object_position  # (x, y, z)
```

Sources: [panda_gym/envs/tasks/push.py:64-66]()

### Desired Goal

The desired goal is sampled randomly at the start of each episode within the configured `goal_xy_range`:

1. Start with base position at table center: `[0.0, 0.0, object_size/2]`
2. Add uniform random noise: `noise ~ U[-goal_xy_range/2, goal_xy_range/2]` for x and y
3. Z-coordinate remains at `object_size/2` to keep target on table surface

Sources: [panda_gym/envs/tasks/push.py:74-79]()

### Success Condition

Success is determined by the Euclidean distance between achieved and desired goals:

```
success = distance(achieved_goal, desired_goal) < distance_threshold
```

The default `distance_threshold` is **0.05 meters** (5 cm).

```mermaid
graph TB
    subgraph "Success Evaluation Pipeline"
        AG["achieved_goal<br/>(object position)"]
        DG["desired_goal<br/>(target position)"]
        
        DIST["distance()<br/>Euclidean distance"]
        THRESH["distance_threshold<br/>default: 0.05m"]
        COMP["Compare:<br/>d < threshold"]
        RESULT["is_success<br/>(boolean)"]
    end
    
    AG --> DIST
    DG --> DIST
    DIST --> COMP
    THRESH --> COMP
    COMP --> RESULT
```

**Diagram: Success Determination Logic**

Sources: [panda_gym/envs/tasks/push.py:88-90](), [panda_gym/utils.py]()

## Reward Function

The Push task supports two reward function types, configurable via the `reward_type` parameter.

### Sparse Reward

With `reward_type="sparse"` (default), the agent receives:
- **0.0** if the task is successful (distance < threshold)
- **-1.0** otherwise

This creates a binary reward signal that only provides feedback upon task completion.

### Dense Reward

With `reward_type="dense"`, the agent receives:
- **-distance** where distance is the Euclidean distance to the goal

This provides continuous feedback proportional to the current distance, making the learning problem easier but potentially less sample-efficient at convergence.

### Reward Computation Logic

```mermaid
graph TB
    AG["achieved_goal"]
    DG["desired_goal"]
    RT["reward_type"]
    
    DIST["d = distance(achieved_goal, desired_goal)"]
    
    BRANCH{"reward_type?"}
    SPARSE["reward = -1.0 if d > threshold else 0.0"]
    DENSE["reward = -d"]
    
    RETURN["return reward"]
    
    AG --> DIST
    DG --> DIST
    DIST --> BRANCH
    RT --> BRANCH
    
    BRANCH -->|"sparse"| SPARSE
    BRANCH -->|"dense"| DENSE
    
    SPARSE --> RETURN
    DENSE --> RETURN
```

**Diagram: Reward Computation Flow**

Sources: [panda_gym/envs/tasks/push.py:92-97]()

## Environment Registration

The Push task is combined with the Panda robot to create four registered environment variants:

| Environment Name | Control Type | Reward Type | Episode Length |
|-----------------|--------------|-------------|----------------|
| `PandaPush-v3` | End-effector | Dense | 50 steps |
| `PandaPushDense-v3` | End-effector | Dense | 50 steps |
| `PandaPushJoints-v3` | Joint angles | Dense | 50 steps |
| `PandaPushJointsDense-v3` | Joint angles | Dense | 50 steps |

Note: Despite the naming, all Push variants currently use dense rewards by default. For sparse rewards, instantiate with `reward_type="sparse"` when creating custom environments. See [Environment Variants](#4.1) for details on the registration system.

## Task Lifecycle

The following diagram illustrates how the Push task integrates with the environment lifecycle:

```mermaid
sequenceDiagram
    participant Env as RobotTaskEnv
    participant Push as Push Task
    participant Sim as PyBullet
    
    Note over Env,Sim: Initialization Phase
    Env->>Push: __init__(sim, reward_type, ...)
    Push->>Sim: create_plane(), create_table()
    Push->>Sim: create_box("object", ...)
    Push->>Sim: create_box("target", ghost=True)
    
    Note over Env,Sim: Reset Phase
    Env->>Push: reset()
    Push->>Push: _sample_goal()
    Push->>Push: _sample_object()
    Push->>Sim: set_base_pose("target", goal)
    Push->>Sim: set_base_pose("object", object_position)
    
    Note over Env,Sim: Step Phase
    loop Each Step
        Env->>Push: get_obs()
        Push->>Sim: get_base_position("object")
        Push->>Sim: get_base_rotation("object")
        Push->>Sim: get_base_velocity("object")
        Push->>Sim: get_base_angular_velocity("object")
        Push-->>Env: observation (13D)
        
        Env->>Push: get_achieved_goal()
        Push->>Sim: get_base_position("object")
        Push-->>Env: achieved_goal (3D)
        
        Env->>Push: compute_reward(achieved_goal, desired_goal)
        Push->>Push: distance(achieved_goal, desired_goal)
        Push-->>Env: reward (float)
        
        Env->>Push: is_success(achieved_goal, desired_goal)
        Push->>Push: distance < threshold
        Push-->>Env: success (bool)
    end
```

**Diagram: Push Task Lifecycle and Method Calls**

Sources: [panda_gym/envs/core.py:276-325](), [panda_gym/envs/tasks/push.py:48-97]()

## Configuration and Customization

To create a custom Push environment with different parameters:

```python
import gymnasium as gym
from panda_gym.envs.robots.panda import Panda
from panda_gym.envs.tasks.push import Push
from panda_gym.envs.core import RobotTaskEnv
from panda_gym.pybullet import PyBullet

# Create simulation
sim = PyBullet(render_mode="human")

# Create custom task with modified parameters
task = Push(
    sim=sim,
    reward_type="sparse",          # Use sparse rewards
    distance_threshold=0.03,        # Tighter success threshold
    goal_xy_range=0.2,             # Smaller goal sampling range
    obj_xy_range=0.15              # Smaller object sampling range
)

# Create robot
robot = Panda(sim=sim, block_gripper=True, base_position=np.array([0.0, 0.0, 0.0]))

# Compose into environment
env = RobotTaskEnv(robot=robot, task=task)
```

For standard usage with registered environments, see [Basic Interaction](#5.1).

Sources: [panda_gym/envs/tasks/push.py:10-27](), [panda_gym/envs/core.py:197-264]()

## Related Tasks

- **[Reach Task](#4.3.1)**: Simpler task with no object manipulation
- **[Slide Task](#4.3.3)**: Similar pushing task but with low-friction surface dynamics
- **[PickAndPlace Task](#4.3.4)**: More complex task requiring gripper to grasp and move object
- **[Stack Task](#4.3.5)**: Most complex task involving stacking two objects
- **[Flip Task](#4.3.6)**: Task requiring orientation control with gripper

---

# Page: Slide Task

# Slide Task

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [panda_gym/envs/core.py](panda_gym/envs/core.py)
- [panda_gym/envs/tasks/slide.py](panda_gym/envs/tasks/slide.py)

</details>



This document describes the Slide manipulation task, one of six task types available in panda-gym. The Slide task requires the robot to push a low-friction cylindrical object across a table surface to reach a target position. This page covers the task's goal specification, observation space, success criteria, reward functions, and implementation details.

For information about other tasks, see [4.3 Tasks Reference](#4.3). For details on how tasks are combined with robots to create environments, see [3.1 Core Abstractions](#3.1). For environment variants (control types and reward types), see [4.1 Environment Variants](#4.1).

## Task Overview

The Slide task presents a manipulation challenge where the robot must move a cylindrical object with extremely low friction (`lateral_friction=0.04`) to a goal position on the table. Unlike the Push task (see [4.3.2](#4.3.2)), the low friction coefficient makes the object slide more easily, requiring careful control to avoid overshooting the target. The task does not require gripper manipulation—the robot's gripper remains blocked throughout the episode.

**Key Characteristics:**
- **Difficulty**: ⭐⭐ (Intermediate)
- **Gripper Usage**: Not required (gripper blocked)
- **Episode Length**: 50 steps
- **Object Count**: 1 (cylindrical object)
- **Goal Type**: 3D position

Sources: [panda_gym/envs/tasks/slide.py:9-18]()

## Environment Variants

The Slide task is registered as multiple gymnasium environments based on control mode and reward type:

| Environment ID | Control Mode | Reward Type |
|---------------|--------------|-------------|
| `PandaSlide-v3` | End-effector | Dense |
| `PandaSlideDense-v3` | End-effector | Dense |
| `PandaSlideSparse-v3` | End-effector | Sparse |
| `PandaSlideJoints-v3` | Joint-level | Dense |
| `PandaSlideJointsDense-v3` | Joint-level | Dense |
| `PandaSlideJointsSparse-v3` | Joint-level | Sparse |

Sources: [panda_gym/envs/tasks/slide.py:9-18]()

## Scene Composition

The Slide task creates a simulation scene consisting of a plane, table, object, and target marker. The scene is initialized once during task construction in the `_create_scene()` method.

```mermaid
graph TB
    subgraph "Physical Scene Components"
        PLANE["Plane<br/>(z_offset=-0.4)"]
        TABLE["Table<br/>(1.4m × 0.7m × 0.4m<br/>x_offset=-0.1)"]
        OBJECT["object<br/>(Cylinder)<br/>radius=0.03m<br/>height=0.03m<br/>mass=1.0kg<br/>lateral_friction=0.04<br/>color: green"]
        TARGET["target<br/>(Ghost Cylinder)<br/>radius=0.03m<br/>height=0.03m<br/>mass=0.0<br/>semi-transparent"]
    end
    
    subgraph "Spatial Hierarchy"
        PLANE -->|"supports"| TABLE
        TABLE -->|"surface for"| OBJECT
        TABLE -->|"surface for"| TARGET
    end
    
    subgraph "Configuration Parameters"
        SIZE["object_size=0.06"]
        FRICTION["lateral_friction=0.04"]
        RANGES["goal_xy_range=0.3<br/>obj_xy_range=0.3<br/>goal_x_offset=0.4"]
    end
    
    SIZE -.->|"defines"| OBJECT
    SIZE -.->|"defines"| TARGET
    FRICTION -.->|"sets"| OBJECT
    RANGES -.->|"constrains"| OBJECT
    RANGES -.->|"constrains"| TARGET
```

**Low Friction Design**: The object's lateral friction coefficient of `0.04` is significantly lower than typical values (standard friction ~0.5-1.0), making the object slide easily across the table surface. This distinguishes the Slide task from the Push task, which uses normal friction values.

Sources: [panda_gym/envs/tasks/slide.py:30-50]()

## Observation Space

The Slide task provides observations about the object's state, including position, rotation, velocities, and angular velocities. These observations are concatenated with robot observations by the `RobotTaskEnv` to form the complete observation.

### Task Observation Components

The `get_obs()` method returns a 13-dimensional vector:

| Component | Dimensions | Description | Source Method |
|-----------|-----------|-------------|---------------|
| Object Position | 3 | (x, y, z) coordinates | `sim.get_base_position("object")` |
| Object Rotation | 4 | Quaternion (x, y, z, w) | `sim.get_base_rotation("object")` |
| Object Velocity | 3 | Linear velocity (vx, vy, vz) | `sim.get_base_velocity("object")` |
| Object Angular Velocity | 3 | Angular velocity (wx, wy, wz) | `sim.get_base_angular_velocity("object")` |

**Total Task Observation Size**: 13 dimensions

```mermaid
graph LR
    subgraph "Slide.get_obs() - Line 52-66"
        GET_POS["sim.get_base_position('object')"]
        GET_ROT["sim.get_base_rotation('object')"]
        GET_VEL["sim.get_base_velocity('object')"]
        GET_ANG["sim.get_base_angular_velocity('object')"]
        
        GET_POS -->|"3D"| CONCAT["np.concatenate"]
        GET_ROT -->|"4D"| CONCAT
        GET_VEL -->|"3D"| CONCAT
        GET_ANG -->|"3D"| CONCAT
        
        CONCAT -->|"13D vector"| OBS["observation"]
    end
```

Sources: [panda_gym/envs/tasks/slide.py:52-66]()

### Complete Environment Observation

The `RobotTaskEnv` combines task observations with robot observations and goal information into a dictionary observation space:

```python
observation = {
    "observation": np.concatenate([robot_obs, task_obs]),  # Robot state + task state
    "achieved_goal": object_position,  # Current object position (3D)
    "desired_goal": goal_position       # Target position (3D)
}
```

This goal-conditioned observation structure enables compatibility with Hindsight Experience Replay (HER). See [6.1 Stable-Baselines3 Integration](#6.1) for training details.

Sources: [panda_gym/envs/core.py:265-274](), [panda_gym/envs/tasks/slide.py:52-66]()

## Goal Specification

Goals in the Slide task are 3D positions on the table surface where the object should be moved. Both the goal location and the object's initial position are randomized at the start of each episode.

### Goal Sampling

```mermaid
graph TB
    subgraph "Slide.reset() - Line 72-76"
        RESET_START["reset()"]
        RESET_START --> SAMPLE_GOAL["_sample_goal()"]
        RESET_START --> SAMPLE_OBJ["_sample_object()"]
        
        SAMPLE_GOAL --> SET_TARGET["sim.set_base_pose('target', goal, ...)"]
        SAMPLE_OBJ --> SET_OBJECT["sim.set_base_pose('object', position, ...)"]
    end
    
    subgraph "Goal Sampling Logic - Line 78-83"
        BASE_GOAL["base = [0, 0, object_size/2]"]
        GOAL_NOISE["noise ~ Uniform(goal_range_low, goal_range_high)"]
        
        BASE_GOAL --> ADD_NOISE["goal = base + noise"]
        GOAL_NOISE --> ADD_NOISE
        
        RANGE_LOW["goal_range_low = [-0.15 + 0.4, -0.15, 0]"]
        RANGE_HIGH["goal_range_high = [0.15 + 0.4, 0.15, 0]"]
        
        RANGE_LOW -.->|"defines"| GOAL_NOISE
        RANGE_HIGH -.->|"defines"| GOAL_NOISE
    end
    
    subgraph "Object Sampling Logic - Line 85-90"
        BASE_OBJ["base = [0, 0, object_size/2]"]
        OBJ_NOISE["noise ~ Uniform(obj_range_low, obj_range_high)"]
        
        BASE_OBJ --> ADD_OBJ_NOISE["object_pos = base + noise"]
        OBJ_NOISE --> ADD_OBJ_NOISE
        
        OBJ_LOW["obj_range_low = [-0.15, -0.15, 0]"]
        OBJ_HIGH["obj_range_high = [0.15, 0.15, 0]"]
        
        OBJ_LOW -.->|"defines"| OBJ_NOISE
        OBJ_HIGH -.->|"defines"| OBJ_NOISE
    end
```

**Goal Positioning**: Goals are sampled from a 0.3m × 0.3m square region centered at `(0.4, 0.0)` on the table, with a deliberate x-offset (`goal_x_offset=0.4`) that typically places the goal away from the object's initial position. This offset increases task difficulty by requiring non-trivial pushing maneuvers.

**Object Positioning**: The object is initially placed within a 0.3m × 0.3m square centered at the table origin `(0.0, 0.0)`.

Sources: [panda_gym/envs/tasks/slide.py:72-90]()

### Achieved Goal

The achieved goal is the object's current 3D position, extracted by `get_achieved_goal()`:

```python
achieved_goal = sim.get_base_position("object")  # Returns (x, y, z)
```

Sources: [panda_gym/envs/tasks/slide.py:68-70]()

## Success Criteria

The task is considered successful when the Euclidean distance between the object's position (achieved goal) and the target position (desired goal) is below a threshold.

```mermaid
graph LR
    subgraph "Slide.is_success() - Line 92-94"
        ACHIEVED["achieved_goal<br/>(object position)"]
        DESIRED["desired_goal<br/>(target position)"]
        
        ACHIEVED --> DIST["distance(achieved, desired)"]
        DESIRED --> DIST
        
        DIST --> COMPARE["d < distance_threshold"]
        THRESHOLD["distance_threshold = 0.05"] -.->|"parameter"| COMPARE
        
        COMPARE -->|"True/False"| SUCCESS["is_success"]
    end
```

**Distance Threshold**: The default threshold is `0.05` meters (5 cm). The object must be within this radius of the target to be considered successfully positioned.

**Distance Function**: The `distance()` utility function computes the Euclidean distance:
```python
distance = np.linalg.norm(achieved_goal - desired_goal, axis=-1)
```

Sources: [panda_gym/envs/tasks/slide.py:92-94](), [panda_gym/utils.py]()

## Reward Function

The Slide task supports both sparse and dense reward types, configured via the `reward_type` parameter during initialization.

### Reward Computation Logic

```mermaid
graph TB
    subgraph "Slide.compute_reward() - Line 96-101"
        START["compute_reward(achieved_goal, desired_goal, info)"]
        START --> CALC_DIST["d = distance(achieved_goal, desired_goal)"]
        
        CALC_DIST --> CHECK_TYPE{"reward_type?"}
        
        CHECK_TYPE -->|"'sparse'"| SPARSE["d > threshold ?"]
        CHECK_TYPE -->|"'dense'"| DENSE["reward = -d"]
        
        SPARSE -->|"True"| RETURN_NEG1["return -1.0"]
        SPARSE -->|"False"| RETURN_ZERO["return 0.0"]
        
        DENSE --> RETURN_DIST["return -d"]
    end
```

### Sparse Reward

The sparse reward provides binary feedback:
- **Reward = 0.0**: Success (distance ≤ threshold)
- **Reward = -1.0**: Failure (distance > threshold)

This reward structure encourages techniques like Hindsight Experience Replay (HER) to learn from failed attempts by relabeling goals.

### Dense Reward

The dense reward provides continuous feedback proportional to the distance:
- **Reward = -d**: Where `d` is the Euclidean distance to the goal
- The reward approaches 0 as the object approaches the target
- The reward becomes more negative as the object moves farther away

Sources: [panda_gym/envs/tasks/slide.py:96-101]()

## Task Lifecycle

The following diagram illustrates how the `Slide` task methods are invoked during environment interaction:

```mermaid
sequenceDiagram
    participant Env as RobotTaskEnv
    participant Slide as Slide Task
    participant Sim as PyBullet
    
    Note over Env,Sim: Initialization Phase
    Env->>Slide: __init__(sim, reward_type, ...)
    Slide->>Sim: _create_scene()
    Sim-->>Slide: Scene created
    
    Note over Env,Sim: Reset Phase
    Env->>Slide: reset()
    Slide->>Slide: _sample_goal()
    Slide->>Slide: _sample_object()
    Slide->>Sim: set_base_pose("target", goal, ...)
    Slide->>Sim: set_base_pose("object", position, ...)
    
    Note over Env,Sim: Step Phase (repeated)
    Env->>Slide: get_obs()
    Slide->>Sim: get_base_position("object")
    Slide->>Sim: get_base_rotation("object")
    Slide->>Sim: get_base_velocity("object")
    Slide->>Sim: get_base_angular_velocity("object")
    Sim-->>Slide: state vectors
    Slide-->>Env: observation (13D)
    
    Env->>Slide: get_achieved_goal()
    Slide->>Sim: get_base_position("object")
    Sim-->>Slide: position (3D)
    Slide-->>Env: achieved_goal (3D)
    
    Env->>Slide: is_success(achieved_goal, desired_goal)
    Slide->>Slide: distance(achieved_goal, desired_goal)
    Slide-->>Env: success (bool)
    
    Env->>Slide: compute_reward(achieved_goal, desired_goal, info)
    Slide->>Slide: distance(achieved_goal, desired_goal)
    Slide-->>Env: reward (float)
```

Sources: [panda_gym/envs/tasks/slide.py:1-102](), [panda_gym/envs/core.py:197-346]()

## Difficulty and Training Considerations

The Slide task has a difficulty rating of ⭐⭐ (intermediate), positioned between simple tasks like Reach and more complex tasks like PickAndPlace.

### Challenge Factors

1. **Low Friction Dynamics**: The object's lateral friction coefficient (`0.04`) makes it slide easily, requiring precise control to avoid overshooting or undershooting the target.

2. **Goal Offset**: Goals are typically offset from the object's initial position by approximately 0.4m in the x-direction, requiring the robot to execute non-trivial pushing trajectories.

3. **Velocity Control**: Unlike static positioning tasks, successfully sliding requires managing the object's momentum. The observation includes velocity information to help the agent predict and control the object's motion.

4. **No Gripper**: The gripper remains blocked, so the agent must push the object using the robot's end-effector or arm links.

### Comparison with Push Task

| Aspect | Slide Task | Push Task |
|--------|-----------|-----------|
| Friction | Very low (0.04) | Normal (~1.0) |
| Dynamics | Object slides easily | Object resists motion |
| Control Challenge | Prevent overshooting | Overcome static friction |
| Episode Length | 50 steps | 50 steps |
| Difficulty | ⭐⭐ | ⭐⭐ |

See [4.3.2 Push Task](#4.3.2) for detailed comparison.

### Training Recommendations

- **Algorithm**: DDPG, TD3, or SAC with Hindsight Experience Replay (HER)
- **Reward Type**: Start with sparse rewards + HER; switch to dense for fine-tuning
- **Episode Length**: Default 50 steps is usually sufficient
- **Buffer Size**: Large replay buffer (≥100K) recommended for HER

See [6.1 Stable-Baselines3 Integration](#6.1) and [6.3 Training Examples](#6.3) for implementation details.

Sources: [panda_gym/envs/tasks/slide.py:1-102]()

## Implementation Reference

### Class Structure

```
Task (ABC)
└── Slide
    ├── __init__(sim, reward_type, distance_threshold, ...)
    ├── _create_scene()
    ├── reset()
    ├── _sample_goal()
    ├── _sample_object()
    ├── get_obs()
    ├── get_achieved_goal()
    ├── is_success(achieved_goal, desired_goal, info)
    └── compute_reward(achieved_goal, desired_goal, info)
```

### Key Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `reward_type` | `"sparse"` | Reward function type: `"sparse"` or `"dense"` |
| `distance_threshold` | `0.05` | Success threshold in meters |
| `goal_xy_range` | `0.3` | Size of goal sampling region (meters) |
| `goal_x_offset` | `0.4` | X-offset for goal region center (meters) |
| `obj_xy_range` | `0.3` | Size of object sampling region (meters) |
| `object_size` | `0.06` | Diameter of cylindrical object (meters) |
| `lateral_friction` | `0.04` | Object-table friction coefficient |

Sources: [panda_gym/envs/tasks/slide.py:10-26]()

### File Location

- **Implementation**: [panda_gym/envs/tasks/slide.py:1-102]()
- **Base Class**: [panda_gym/envs/core.py:159-195]()
- **Integration**: [panda_gym/envs/panda/__init__.py]()

For information on creating custom tasks based on the `Task` interface, see [7.1 Creating Custom Tasks](#7.1).

---

# Page: PickAndPlace Task

# PickAndPlace Task

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [panda_gym/envs/core.py](panda_gym/envs/core.py)
- [panda_gym/envs/tasks/pick_and_place.py](panda_gym/envs/tasks/pick_and_place.py)

</details>



This page documents the PickAndPlace task implementation, which is one of six manipulation tasks available in panda-gym. The PickAndPlace task requires the robot to grasp a cube and move it to a target location in 3D space.

For an overview of all tasks and their common patterns, see [Tasks Reference](#4.3). For information about the Panda robot that performs this task, see [Panda Robot](#4.2). For details on environment variants and configuration options, see [Environment Variants](#4.1).

## Overview

The PickAndPlace task is a fundamental manipulation task where the robot must pick up a cube from the table and place it at a target position. This task requires gripper control, distinguishing it from simpler tasks like Reach, Push, or Slide.

**Difficulty**: ⭐⭐⭐ (Medium-High)

**Key Characteristics**:
- **Gripper Required**: Yes - the robot must grasp the object
- **Episode Length**: 50 timesteps
- **Object Count**: 1 manipulable cube + 1 ghost target marker
- **Success Criterion**: Object position within 0.05m of goal position
- **Goal Space**: 3D (can be above table surface)

The task is implemented in the `PickAndPlace` class, which inherits from the abstract `Task` base class.

**Sources**: [panda_gym/envs/tasks/pick_and_place.py:10-96]()

## Task Goal and Success Criteria

The objective is to move the green cube to match the position of the semi-transparent ghost cube (target marker). Success is achieved when the Euclidean distance between the object center and the target position is less than the distance threshold.

```mermaid
graph TB
    subgraph "Initial State"
        OBJ_I["object<br/>(green cube)<br/>Random position on table"]
        TARGET_I["target<br/>(ghost cube)<br/>Random 3D position"]
    end
    
    subgraph "Robot Actions"
        GRASP["Grasp object<br/>using gripper"]
        LIFT["Lift object<br/>if goal is elevated"]
        MOVE["Move to target<br/>position"]
        RELEASE["Release object<br/>at target"]
    end
    
    subgraph "Success State"
        OBJ_F["object position"]
        TARGET_F["target position"]
        DIST["distance < 0.05m"]
    end
    
    OBJ_I --> GRASP
    GRASP --> LIFT
    LIFT --> MOVE
    MOVE --> RELEASE
    RELEASE --> OBJ_F
    TARGET_I --> TARGET_F
    OBJ_F --> DIST
    TARGET_F --> DIST
    
    DIST -->|True| SUCCESS["is_success() returns True"]
    DIST -->|False| FAIL["is_success() returns False"]
```

**Success Function**: The `is_success` method [panda_gym/envs/tasks/pick_and_place.py:86-88]() computes the Euclidean distance and compares it to the threshold:

| Metric | Value |
|--------|-------|
| Distance Function | Euclidean distance in 3D space |
| Success Threshold | 0.05 meters |
| Return Type | `np.ndarray` (boolean) |

**Sources**: [panda_gym/envs/tasks/pick_and_place.py:86-88]()

## Scene Composition

The task creates a physical scene with four main components. The scene setup occurs in the `_create_scene` method during task initialization.

```mermaid
graph TB
    subgraph "Scene Hierarchy"
        PLANE["sim.create_plane()<br/>z_offset=-0.4"]
        TABLE["sim.create_table()<br/>length=1.1, width=0.7<br/>height=0.4, x_offset=-0.3"]
        OBJECT["sim.create_box()<br/>body_name='object'<br/>half_extents=0.02<br/>mass=1.0<br/>rgba=[0.1, 0.9, 0.1, 1.0]"]
        TARGET["sim.create_box()<br/>body_name='target'<br/>half_extents=0.02<br/>mass=0.0<br/>ghost=True<br/>rgba=[0.1, 0.9, 0.1, 0.3]"]
    end
    
    PLANE --> TABLE
    TABLE --> OBJECT
    TABLE --> TARGET
    
    OBJECT -.->|"collision enabled"| PHYSICS["PyBullet Physics"]
    TARGET -.->|"ghost (no collision)"| VISUAL["Visual Only"]
```

### Scene Objects

| Object | Body Name | Type | Dimensions | Mass | Visual Properties |
|--------|-----------|------|------------|------|-------------------|
| Ground Plane | (unnamed) | Plane | Infinite XY | Static | Gray surface at z=-0.4 |
| Table | (unnamed) | Box | 1.1 × 0.7 × 0.4 m | Static | Brown, centered at x=-0.3 |
| Manipulable Cube | `"object"` | Box | 0.04 × 0.04 × 0.04 m | 1.0 kg | Green, opaque (RGBA: [0.1, 0.9, 0.1, 1.0]) |
| Target Marker | `"target"` | Box (ghost) | 0.04 × 0.04 × 0.04 m | 0.0 kg | Green, transparent (RGBA: [0.1, 0.9, 0.1, 0.3]) |

The `"object"` body is the cube that must be manipulated. The `"target"` body is a ghost object (no collision) that serves as a visual indicator of the goal position.

**Sources**: [panda_gym/envs/tasks/pick_and_place.py:31-49]()

## Observation Space

The PickAndPlace task provides observations about the manipulable object's state. These observations are concatenated with robot observations by the `RobotTaskEnv` class to form the complete observation.

### Task Observation Components

The `get_obs` method [panda_gym/envs/tasks/pick_and_place.py:51-58]() returns a 13-dimensional observation vector:

```mermaid
graph LR
    subgraph "PyBullet Queries"
        Q1["sim.get_base_position('object')"]
        Q2["sim.get_base_rotation('object')"]
        Q3["sim.get_base_velocity('object')"]
        Q4["sim.get_base_angular_velocity('object')"]
    end
    
    subgraph "Observation Vector (13D)"
        OBS["np.concatenate([<br/>position (3D),<br/>rotation (4D quaternion),<br/>velocity (3D),<br/>angular_velocity (3D)<br/>])"]
    end
    
    Q1 --> OBS
    Q2 --> OBS
    Q3 --> OBS
    Q4 --> OBS
    
    OBS --> TASK_OBS["task.get_obs()<br/>returns observation"]
```

| Component | Dimensions | Description | Source Method |
|-----------|------------|-------------|---------------|
| Object Position | 3 (x, y, z) | 3D position of cube center | `sim.get_base_position("object")` |
| Object Rotation | 4 (x, y, z, w) | Quaternion orientation | `sim.get_base_rotation("object")` |
| Object Velocity | 3 (vx, vy, vz) | Linear velocity vector | `sim.get_base_velocity("object")` |
| Object Angular Velocity | 3 (wx, wy, wz) | Angular velocity vector | `sim.get_base_angular_velocity("object")` |
| **Total** | **13** | | |

### Achieved Goal

The `get_achieved_goal` method [panda_gym/envs/tasks/pick_and_place.py:60-62]() returns only the object position (3D), which is used for reward computation and success checking. This is a subset of the full observation.

**Sources**: [panda_gym/envs/tasks/pick_and_place.py:51-62]()

## Goal and Object Sampling

At each episode reset, the task samples random positions for both the goal location and the initial object placement. The sampling is controlled by configurable ranges.

### Sampling Process

```mermaid
flowchart TD
    RESET["reset() called"]
    
    RESET --> SAMPLE_GOAL["_sample_goal()"]
    RESET --> SAMPLE_OBJ["_sample_object()"]
    
    SAMPLE_GOAL --> BASE_G["base = [0, 0, object_size/2]"]
    BASE_G --> NOISE_G["noise ~ Uniform(goal_range_low, goal_range_high)"]
    NOISE_G --> PROB["random() < 0.3?"]
    PROB -->|Yes| ZERO_Z["noise[2] = 0.0<br/>(goal on table)"]
    PROB -->|No| KEEP_Z["keep z noise<br/>(goal elevated)"]
    ZERO_Z --> GOAL["goal = base + noise"]
    KEEP_Z --> GOAL
    
    SAMPLE_OBJ --> BASE_O["base = [0, 0, object_size/2]"]
    BASE_O --> NOISE_O["noise ~ Uniform(obj_range_low, obj_range_high)"]
    NOISE_O --> OBJ_POS["object_position = base + noise"]
    
    GOAL --> SET_TARGET["sim.set_base_pose('target', goal)"]
    OBJ_POS --> SET_OBJ["sim.set_base_pose('object', object_position)"]
```

### Sampling Ranges

The sampling ranges are configured during task initialization [panda_gym/envs/tasks/pick_and_place.py:11-27]():

| Parameter | Default | Range Low | Range High | Description |
|-----------|---------|-----------|------------|-------------|
| `goal_xy_range` | 0.3 | [-0.15, -0.15, 0] | [0.15, 0.15, `goal_z_range`] | XY region for goal sampling |
| `goal_z_range` | 0.2 | - | - | Maximum height above table (0 to 0.2m) |
| `obj_xy_range` | 0.3 | [-0.15, -0.15, 0] | [0.15, 0.15, 0] | XY region for object initial position |

**Special Goal Sampling**: With 30% probability [panda_gym/envs/tasks/pick_and_place.py:74-75](), the goal z-coordinate is set to 0, placing the target on the table surface. This creates a mix of "pick and place on table" (30%) and "pick and lift to height" (70%) episodes.

**Sources**: [panda_gym/envs/tasks/pick_and_place.py:11-27](), [panda_gym/envs/tasks/pick_and_place.py:64-84]()

## Reward Function

The PickAndPlace task supports two reward types: sparse and dense. The reward type is specified during task initialization and affects the `compute_reward` method's behavior.

### Reward Computation

```mermaid
graph TB
    COMPUTE["compute_reward(achieved_goal, desired_goal)"]
    
    COMPUTE --> DIST["d = distance(achieved_goal, desired_goal)"]
    
    DIST --> CHECK_TYPE{"reward_type?"}
    
    CHECK_TYPE -->|"'sparse'"| SPARSE["d > distance_threshold?"]
    CHECK_TYPE -->|"'dense'"| DENSE["return -d"]
    
    SPARSE -->|True| SPARSE_FAIL["return -1.0"]
    SPARSE -->|False| SPARSE_SUCCESS["return 0.0"]
```

### Reward Formulas

| Reward Type | Formula | Range | Characteristics |
|-------------|---------|-------|-----------------|
| **Sparse** | `-1` if d > 0.05 else `0` | {-1, 0} | Binary reward, requires success for non-negative reward |
| **Dense** | `-d` | (-∞, 0] | Continuous, distance-based guidance |

Where `d` is the Euclidean distance between `achieved_goal` (object position) and `desired_goal` (target position).

### Implementation Details

The `compute_reward` method [panda_gym/envs/tasks/pick_and_place.py:90-95]() uses the `distance` utility function from `panda_gym.utils` to compute Euclidean distance, then applies the appropriate reward formula based on `self.reward_type`.

**Sources**: [panda_gym/envs/tasks/pick_and_place.py:90-95]()

## Configuration Parameters

The `PickAndPlace` task accepts several configuration parameters during initialization that control its behavior:

### Initialization Parameters

```mermaid
graph LR
    INIT["PickAndPlace.__init__()"]
    
    INIT --> P1["sim: PyBullet<br/>(required)"]
    INIT --> P2["reward_type: str<br/>(default: 'sparse')"]
    INIT --> P3["distance_threshold: float<br/>(default: 0.05)"]
    INIT --> P4["goal_xy_range: float<br/>(default: 0.3)"]
    INIT --> P5["goal_z_range: float<br/>(default: 0.2)"]
    INIT --> P6["obj_xy_range: float<br/>(default: 0.3)"]
    
    P1 --> CREATE_SCENE["_create_scene()"]
    P2 --> REWARD_METHOD["compute_reward()"]
    P3 --> SUCCESS_METHOD["is_success()"]
    P4 --> SAMPLE_GOAL["_sample_goal()"]
    P5 --> SAMPLE_GOAL
    P6 --> SAMPLE_OBJECT["_sample_object()"]
```

### Parameter Reference

| Parameter | Type | Default | Valid Values | Purpose |
|-----------|------|---------|--------------|---------|
| `sim` | `PyBullet` | Required | PyBullet instance | Simulation environment reference |
| `reward_type` | `str` | `"sparse"` | `"sparse"`, `"dense"` | Controls reward function behavior |
| `distance_threshold` | `float` | `0.05` | > 0 | Success threshold in meters |
| `goal_xy_range` | `float` | `0.3` | > 0 | Width/depth of goal sampling region |
| `goal_z_range` | `float` | `0.2` | > 0 | Maximum height of elevated goals |
| `obj_xy_range` | `float` | `0.3` | > 0 | Width/depth of object initial position region |

### Derived Parameters

These parameters are computed from the initialization parameters:

| Parameter | Computation | Value (with defaults) | Purpose |
|-----------|-------------|-----------------------|---------|
| `object_size` | Hardcoded | `0.04` | Cube dimensions in meters |
| `goal_range_low` | `[-goal_xy_range/2, -goal_xy_range/2, 0]` | `[-0.15, -0.15, 0]` | Lower bound for goal sampling |
| `goal_range_high` | `[goal_xy_range/2, goal_xy_range/2, goal_z_range]` | `[0.15, 0.15, 0.2]` | Upper bound for goal sampling |
| `obj_range_low` | `[-obj_xy_range/2, -obj_xy_range/2, 0]` | `[-0.15, -0.15, 0]` | Lower bound for object initial position |
| `obj_range_high` | `[obj_xy_range/2, obj_xy_range/2, 0]` | `[0.15, 0.15, 0]` | Upper bound for object initial position |

**Sources**: [panda_gym/envs/tasks/pick_and_place.py:11-27]()

## Integration with Environment Variants

The `PickAndPlace` task is composed with the `Panda` robot to create the `PandaPickAndPlaceEnv` environment. This environment is then registered with gymnasium in multiple variants.

### Environment Composition Pattern

```mermaid
graph TB
    subgraph "Task Layer"
        PICK_PLACE["PickAndPlace(sim, reward_type)"]
    end
    
    subgraph "Robot Layer"
        PANDA["Panda(sim, block_gripper, control_type)"]
    end
    
    subgraph "Composition Layer"
        ENV["PandaPickAndPlaceEnv(render_mode)"]
        RTE["RobotTaskEnv(robot, task)"]
    end
    
    subgraph "Registration Layer"
        REG1["PandaPickAndPlace-v3<br/>(ee, dense)"]
        REG2["PandaPickAndPlaceDense-v3<br/>(ee, dense)"]
        REG3["PandaPickAndPlaceJoints-v3<br/>(joints, dense)"]
        REG4["PandaPickAndPlaceJointsDense-v3<br/>(joints, dense)"]
    end
    
    PICK_PLACE --> RTE
    PANDA --> RTE
    RTE --> ENV
    
    ENV --> REG1
    ENV --> REG2
    ENV --> REG3
    ENV --> REG4
```

### Registered Environment IDs

The PickAndPlace task is available through these gymnasium environment IDs:

| Environment ID | Control Type | Reward Type | Block Gripper |
|----------------|--------------|-------------|---------------|
| `PandaPickAndPlace-v3` | End-effector (`ee`) | Dense | No |
| `PandaPickAndPlaceDense-v3` | End-effector (`ee`) | Dense | No |
| `PandaPickAndPlaceJoints-v3` | Joints | Dense | No |
| `PandaPickAndPlaceJointsDense-v3` | Joints | Dense | No |

**Note**: Unlike simpler tasks (Reach, Push, Slide), PickAndPlace does not have sparse reward variants in the default registration. All registered variants use dense rewards. Additionally, `block_gripper=False` for all variants since gripper control is essential for this task.

For details on how to use these environments, see [Basic Interaction](#5.1). For information about training reinforcement learning agents on PickAndPlace, see [Training Examples](#6.3).

**Sources**: [panda_gym/envs/core.py:197-346](), [panda_gym/envs/tasks/pick_and_place.py:10-96]()

---

# Page: Stack Task

# Stack Task

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [panda_gym/envs/core.py](panda_gym/envs/core.py)
- [panda_gym/envs/tasks/stack.py](panda_gym/envs/tasks/stack.py)

</details>



This page documents the Stack task, one of the six manipulation tasks available in panda-gym. The Stack task is the most complex manipulation task in the suite, requiring the robot to stack two cubic objects at specified target positions. For information about other tasks, see [Tasks Reference](#4.3). For general environment usage patterns, see [Basic Interaction](#5.1).

## Overview

The Stack task requires the Panda robot to manipulate two cubic objects and stack them at target positions. This is the only task in panda-gym that involves manipulating multiple objects simultaneously, making it significantly more challenging than single-object tasks like [PickAndPlace](#4.3.4).

**Key Characteristics:**
- **Difficulty:** ⭐⭐⭐⭐ (highest in panda-gym)
- **Objects:** 2 manipulable cubes
- **Gripper:** Required (must grasp and release objects)
- **Episode Length:** 100 steps (double the standard 50 steps)
- **Primary Challenge:** Sequential manipulation and precise placement

The task is implemented in the `Stack` class at [panda_gym/envs/tasks/stack.py:9-131]().

Sources: [panda_gym/envs/tasks/stack.py:9-28]()

## Scene Configuration

The Stack task creates a scene with two cubic objects and corresponding ghost target visualizations:

```mermaid
graph TB
    subgraph "Scene Components"
        Plane["sim.create_plane()<br/>z_offset=-0.4"]
        Table["sim.create_table()<br/>length=1.1, width=0.7, height=0.4"]
        
        subgraph "Object 1 (Blue)"
            Obj1["object1<br/>mass=2.0<br/>size=0.04m<br/>rgba=[0.1,0.1,0.9,1.0]"]
            Target1["target1 (ghost)<br/>mass=0.0<br/>size=0.04m<br/>rgba=[0.1,0.1,0.9,0.3]"]
        end
        
        subgraph "Object 2 (Green)"
            Obj2["object2<br/>mass=1.0<br/>size=0.04m<br/>rgba=[0.1,0.9,0.1,1.0]"]
            Target2["target2 (ghost)<br/>mass=0.0<br/>size=0.04m<br/>rgba=[0.1,0.9,0.1,0.3]"]
        end
    end
    
    Plane --> Table
    Table --> Obj1
    Table --> Obj2
    Obj1 -.->|"visualizes goal"| Target1
    Obj2 -.->|"visualizes goal"| Target2
```

**Scene Properties:**

| Component | Body Name | Half Extents | Mass | Ghost | Color (RGBA) |
|-----------|-----------|--------------|------|-------|--------------|
| Object 1 | `object1` | [0.02, 0.02, 0.02] | 2.0 | No | [0.1, 0.1, 0.9, 1.0] (Blue) |
| Target 1 | `target1` | [0.02, 0.02, 0.02] | 0.0 | Yes | [0.1, 0.1, 0.9, 0.3] (Translucent Blue) |
| Object 2 | `object2` | [0.02, 0.02, 0.02] | 1.0 | No | [0.1, 0.9, 0.1, 1.0] (Green) |
| Target 2 | `target2` | [0.02, 0.02, 0.02] | 0.0 | Yes | [0.1, 0.9, 0.1, 0.3] (Translucent Green) |

The scene is created in [panda_gym/envs/tasks/stack.py:29-61]() using PyBullet simulation primitives. Ghost targets are non-physical bodies that provide visual feedback for the desired goal positions.

Sources: [panda_gym/envs/tasks/stack.py:29-61]()

## Observation Space

The Stack task provides comprehensive state information for both objects in the scene. The observation concatenates state vectors for both objects, resulting in a 28-dimensional observation vector:

```mermaid
graph LR
    subgraph "get_obs() Implementation"
        O1P["object1_position<br/>(3D)"]
        O1R["object1_rotation<br/>(4D quaternion)"]
        O1V["object1_velocity<br/>(3D)"]
        O1AV["object1_angular_velocity<br/>(3D)"]
        O2P["object2_position<br/>(3D)"]
        O2R["object2_rotation<br/>(4D quaternion)"]
        O2V["object2_velocity<br/>(3D)"]
        O2AV["object2_angular_velocity<br/>(3D)"]
        
        Concat["np.concatenate()"]
        
        O1P --> Concat
        O1R --> Concat
        O1V --> Concat
        O1AV --> Concat
        O2P --> Concat
        O2R --> Concat
        O2V --> Concat
        O2AV --> Concat
        
        Concat --> Obs["observation<br/>(28D vector)"]
    end
    
    GetBase["sim.get_base_position()<br/>sim.get_base_rotation()<br/>sim.get_base_velocity()<br/>sim.get_base_angular_velocity()"]
    
    GetBase -.->|"queries for<br/>object1 & object2"| O1P
```

**Observation Vector Structure:**

| Index Range | Component | Dimension | Source |
|-------------|-----------|-----------|--------|
| 0-2 | Object 1 Position (x, y, z) | 3 | `sim.get_base_position("object1")` |
| 3-6 | Object 1 Rotation (quaternion) | 4 | `sim.get_base_rotation("object1")` |
| 7-9 | Object 1 Velocity | 3 | `sim.get_base_velocity("object1")` |
| 10-12 | Object 1 Angular Velocity | 3 | `sim.get_base_angular_velocity("object1")` |
| 13-15 | Object 2 Position (x, y, z) | 3 | `sim.get_base_position("object2")` |
| 16-19 | Object 2 Rotation (quaternion) | 4 | `sim.get_base_rotation("object2")` |
| 20-22 | Object 2 Velocity | 3 | `sim.get_base_velocity("object2")` |
| 23-25 | Object 2 Angular Velocity | 3 | `sim.get_base_angular_velocity("object2")` |
| **Total** | | **28** | |

The observation implementation is at [panda_gym/envs/tasks/stack.py:63-85](). Note that this task observation is combined with robot observations by `RobotTaskEnv` to form the complete environment observation (see [panda_gym/envs/core.py:265-274]()).

Sources: [panda_gym/envs/tasks/stack.py:63-85](), [panda_gym/envs/core.py:265-274]()

## Goal Representation

The Stack task uses a 6-dimensional goal representation, concatenating the target positions for both objects:

```mermaid
graph TB
    subgraph "Goal Sampling Logic"
        SampleGoal["_sample_goal()"]
        
        Base1["goal1_base = [0, 0, object_size/2]<br/>(ground level)"]
        Base2["goal2_base = [0, 0, 3*object_size/2]<br/>(one cube height above)"]
        
        Noise["noise = np_random.uniform()<br/>range: goal_xy_range"]
        
        Goal1["goal1 = base1 + noise<br/>(3D position)"]
        Goal2["goal2 = base2 + noise<br/>(same xy noise!)"]
        
        Concat["np.concatenate([goal1, goal2])"]
        FinalGoal["goal (6D)"]
        
        SampleGoal --> Base1
        SampleGoal --> Base2
        SampleGoal --> Noise
        Base1 --> Goal1
        Base2 --> Goal2
        Noise --> Goal1
        Noise --> Goal2
        Goal1 --> Concat
        Goal2 --> Concat
        Concat --> FinalGoal
    end
    
    subgraph "Achieved Goal"
        AG1["object1_position<br/>sim.get_base_position('object1')"]
        AG2["object2_position<br/>sim.get_base_position('object2')"]
        AGConcat["np.concatenate([obj1_pos, obj2_pos])"]
        AchievedGoal["achieved_goal (6D)"]
        
        AG1 --> AGConcat
        AG2 --> AGConcat
        AGConcat --> AchievedGoal
    end
```

**Goal Structure:**

| Component | Dimension | Description | Implementation |
|-----------|-----------|-------------|----------------|
| Desired Goal | 6D | `[goal1_x, goal1_y, goal1_z, goal2_x, goal2_y, goal2_z]` | `_sample_goal()` at [panda_gym/envs/tasks/stack.py:101-107]() |
| Achieved Goal | 6D | `[obj1_x, obj1_y, obj1_z, obj2_x, obj2_y, obj2_z]` | `get_achieved_goal()` at [panda_gym/envs/tasks/stack.py:87-91]() |

**Key Goal Properties:**

1. **Vertical Stacking:** `goal2_z = goal1_z + object_size`, ensuring object 2 is positioned one cube height above object 1
2. **Shared XY Offset:** Both goals receive the same random XY noise, maintaining the stacking alignment
3. **Randomization Ranges:**
   - Goal sampling: `goal_xy_range` (default: 0.3m, configured at [panda_gym/envs/tasks/stack.py:15]())
   - Object sampling: `obj_xy_range` (default: 0.3m, configured at [panda_gym/envs/tasks/stack.py:16]())

Sources: [panda_gym/envs/tasks/stack.py:87-107]()

## Success Criteria

Success is determined by computing the Euclidean distance between the achieved goal and desired goal across all 6 dimensions:

```mermaid
graph LR
    AchievedGoal["achieved_goal<br/>[obj1_xyz, obj2_xyz]<br/>(6D)"]
    DesiredGoal["desired_goal<br/>[goal1_xyz, goal2_xyz]<br/>(6D)"]
    
    Distance["distance(achieved, desired)<br/>Euclidean norm"]
    
    Threshold["distance_threshold<br/>default: 0.1"]
    
    Compare["d < threshold"]
    
    Success["is_success<br/>(boolean)"]
    
    AchievedGoal --> Distance
    DesiredGoal --> Distance
    Distance --> Compare
    Threshold --> Compare
    Compare --> Success
```

**Success Condition:**
```
is_success = distance(achieved_goal, desired_goal) < distance_threshold
```

Where:
- `distance()` computes the Euclidean distance: `np.linalg.norm(achieved_goal - desired_goal, axis=-1)`
- `distance_threshold` defaults to 0.1 (10cm tolerance for combined position error of both objects)

The success check is implemented at [panda_gym/envs/tasks/stack.py:120-123]() and must be vectorized to support batch evaluation (used by HER replay buffer).

**Important:** The distance threshold applies to the combined 6D error, not to each object independently. This means:
- If object 1 is 7cm from target and object 2 is 7cm from target: `sqrt(0.07² + 0.07²) = 0.099 < 0.1` → **Success**
- If object 1 is 8cm from target and object 2 is 8cm from target: `sqrt(0.08² + 0.08²) = 0.113 > 0.1` → **Failure**

Sources: [panda_gym/envs/tasks/stack.py:120-123](), [panda_gym/utils.py]()

## Reward Function

The Stack task supports both sparse and dense reward types, configured via the `reward_type` parameter at [panda_gym/envs/tasks/stack.py:13]():

```mermaid
graph TB
    AG["achieved_goal (6D)"]
    DG["desired_goal (6D)"]
    
    Dist["d = distance(achieved, desired)"]
    
    AG --> Dist
    DG --> Dist
    
    RType{"reward_type?"}
    
    Dist --> RType
    
    Sparse["sparse:<br/>reward = -1.0 if d > threshold<br/>reward = 0.0 if d <= threshold"]
    Dense["dense:<br/>reward = -d<br/>(negative distance)"]
    
    RType -->|"'sparse'"| Sparse
    RType -->|"'dense'"| Dense
    
    Sparse --> Return["return reward"]
    Dense --> Return
```

**Reward Specifications:**

| Reward Type | Formula | Range | Properties |
|-------------|---------|-------|------------|
| **Sparse** | `-1.0` if `d > threshold`, else `0.0` | [-1.0, 0.0] | Binary feedback; encourages exploration via HER |
| **Dense** | `-d` | (-∞, 0.0] | Continuous guidance; easier to learn without HER |

The reward function is implemented at [panda_gym/envs/tasks/stack.py:125-130]() and follows the same vectorized pattern as `is_success()` to support batch computation.

**Reward Type Selection:**
- Sparse rewards are recommended with Hindsight Experience Replay (HER) for sample efficiency
- Dense rewards provide smoother gradients but may require more samples to converge
- Environment variants with sparse/dense rewards are registered as separate environment IDs (e.g., `PandaStack-v3` vs `PandaStackDense-v3`)

Sources: [panda_gym/envs/tasks/stack.py:125-130]()

## Episode Configuration

The Stack task receives special episode configuration due to its increased complexity:

**Episode Parameters:**

| Parameter | Value | Comparison to Other Tasks |
|-----------|-------|---------------------------|
| Max Episode Steps | 100 | 2× longer than standard tasks (50 steps) |
| Goal XY Range | 0.3m | Same as PickAndPlace |
| Object XY Range | 0.3m | Same as PickAndPlace |
| Distance Threshold | 0.1 (10cm) | Larger than PickAndPlace (5cm) |
| Object Size | 0.04m (4cm cubes) | Standard cube size |

The doubled episode length at [panda_gym/envs/__init__.py]() (see environment registration) reflects the sequential nature of the task: the robot must typically:
1. Grasp object 2
2. Move object 2 to target position
3. Release object 2
4. Grasp object 1 (if needed)
5. Move object 1 under object 2
6. Adjust both objects for final stacking

Sources: [panda_gym/envs/tasks/stack.py:10-26]()

## Difficulty Analysis

The Stack task is rated as the most difficult task in panda-gym (⭐⭐⭐⭐ difficulty) due to several compounding factors:

```mermaid
graph TB
    subgraph "Complexity Factors"
        F1["Multi-Object Manipulation<br/>2 objects vs 1 in other tasks"]
        F2["Sequential Operations<br/>Must manipulate both objects"]
        F3["Precise Placement<br/>Stacking requires alignment"]
        F4["6D Goal Space<br/>Double the dimensionality"]
        F5["Object Dependencies<br/>Object 2 must be on Object 1"]
        F6["Longer Horizon<br/>100 steps vs 50"]
    end
    
    F1 --> Difficulty["High Task Difficulty"]
    F2 --> Difficulty
    F3 --> Difficulty
    F4 --> Difficulty
    F5 --> Difficulty
    F6 --> Difficulty
    
    subgraph "Learning Challenges"
        C1["Sparse Reward:<br/>Only success at end"]
        C2["Credit Assignment:<br/>Which object caused failure?"]
        C3["Exploration:<br/>Unlikely to succeed randomly"]
    end
    
    Difficulty --> C1
    Difficulty --> C2
    Difficulty --> C3
    
    C1 --> Solution["Requires HER for efficient learning"]
    C2 --> Solution
    C3 --> Solution
```

**Comparison with Other Tasks:**

| Task | Objects | Goal Dim | Episode Steps | Difficulty |
|------|---------|----------|---------------|------------|
| Reach | 0 | 3 | 50 | ⭐ |
| Push | 1 | 3 | 50 | ⭐⭐ |
| Slide | 1 | 3 | 50 | ⭐⭐ |
| PickAndPlace | 1 | 3 | 50 | ⭐⭐⭐ |
| Flip | 1 | 4 | 50 | ⭐⭐⭐ |
| **Stack** | **2** | **6** | **100** | **⭐⭐⭐⭐** |

**Why Stack is Difficult:**

1. **Multi-Object Coordination:** Unlike all other tasks, Stack requires manipulating two objects and coordinating their final positions
2. **Sequential Dependencies:** Object 2 must typically be moved first, then object 1, requiring temporal planning
3. **Compounded Error:** The 6D goal means errors accumulate across both objects; both must be correctly placed
4. **Physical Constraints:** Stacking requires object 1 to support object 2, adding physical stability requirements
5. **Sparse Success:** With random actions, the probability of success is extremely low (~10^-6), making random exploration ineffective

**Recommended Training Approach:**
- Use Hindsight Experience Replay (HER) with off-policy algorithms (DDPG, TQC, SAC, TD3)
- Start with dense rewards for initial learning, then switch to sparse for final tuning
- Increase replay buffer size to handle longer episodes
- See [Training Examples](#6.3) for complete training scripts

Sources: [panda_gym/envs/tasks/stack.py:1-131]()

## Implementation Details

The Stack task inherits from the `Task` base class and implements all required abstract methods:

```mermaid
classDiagram
    class Task {
        <<abstract>>
        +sim: PyBullet
        +goal: np.ndarray
        +reset()* void
        +get_obs()* np.ndarray
        +get_achieved_goal()* np.ndarray
        +get_goal() np.ndarray
        +is_success(achieved, desired)* bool
        +compute_reward(achieved, desired)* float
    }
    
    class Stack {
        +reward_type: str
        +distance_threshold: float
        +object_size: float
        +goal_range_low: np.ndarray
        +goal_range_high: np.ndarray
        +obj_range_low: np.ndarray
        +obj_range_high: np.ndarray
        -_create_scene() void
        -_sample_goal() np.ndarray
        -_sample_objects() Tuple
        +reset() void
        +get_obs() np.ndarray
        +get_achieved_goal() np.ndarray
        +is_success(achieved, desired) bool
        +compute_reward(achieved, desired) float
    }
    
    Task <|-- Stack
    
    note for Stack "Implements double object<br/>stacking manipulation"
```

**Constructor Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `sim` | `PyBullet` | (required) | Simulation instance |
| `reward_type` | `str` | `"sparse"` | Reward function type |
| `distance_threshold` | `float` | `0.1` | Success distance threshold |
| `goal_xy_range` | `float` | `0.3` | Goal randomization range |
| `obj_xy_range` | `float` | `0.3` | Object spawn randomization range |

**Key Methods:**

- `_create_scene()` [panda_gym/envs/tasks/stack.py:29-61](): Creates plane, table, two objects, and two ghost targets
- `_sample_goal()` [panda_gym/envs/tasks/stack.py:101-107](): Samples aligned 6D goal with vertical stacking offset
- `_sample_objects()` [panda_gym/envs/tasks/stack.py:109-118](): Samples initial positions for both objects
- `reset()` [panda_gym/envs/tasks/stack.py:93-99](): Resets goal and object positions
- `get_obs()` [panda_gym/envs/tasks/stack.py:63-85](): Returns 28D observation vector
- `get_achieved_goal()` [panda_gym/envs/tasks/stack.py:87-91](): Returns 6D achieved goal
- `is_success()` [panda_gym/envs/tasks/stack.py:120-123](): Checks distance threshold
- `compute_reward()` [panda_gym/envs/tasks/stack.py:125-130](): Computes sparse or dense reward

The task is instantiated and composed with the Panda robot via `RobotTaskEnv` (see [Architecture](#3)) to create the complete `PandaStackEnv` environment.

Sources: [panda_gym/envs/tasks/stack.py:9-131](), [panda_gym/envs/core.py:159-195]()

---

# Page: Flip Task

# Flip Task

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [panda_gym/envs/core.py](panda_gym/envs/core.py)
- [panda_gym/envs/tasks/flip.py](panda_gym/envs/tasks/flip.py)

</details>



This document describes the Flip task implementation, which challenges a robotic agent to manipulate a cube to match a target orientation. This is one of six manipulation tasks available in panda-gym and focuses specifically on orientation control using quaternion representations.

For information about the overall task system and common patterns, see [Tasks Reference](#4.3). For details about the Panda robot that performs this task, see [Panda Robot](#4.2). For training examples on this task, see [Training Examples](#6.3).

## Overview

The Flip task requires the agent to grasp and rotate a cube object to match a randomly sampled target orientation. Unlike position-based tasks (Reach, Push, Slide) that focus on moving objects to target locations, the Flip task evaluates success based on rotational alignment using quaternion distance metrics.

**Key Characteristics:**
- **Difficulty**: ⭐⭐⭐ (Medium-Hard)
- **Gripper Requirement**: Yes - the agent must grasp and manipulate the cube
- **Episode Length**: 50 steps
- **Primary Challenge**: Orientation control and manipulation dexterity
- **Control Type**: Supports both end-effector and joint-level control modes
- **Reward Types**: Sparse (binary success) or dense (continuous distance)

The task is implemented in the `Flip` class at [panda_gym/envs/tasks/flip.py:11-91]().

Sources: [panda_gym/envs/tasks/flip.py:11-91]()

## Task Comparison Matrix

| Task Feature | Reach | Push | Slide | PickAndPlace | Stack | **Flip** |
|--------------|-------|------|-------|--------------|-------|----------|
| Gripper Used | No | No | No | Yes | Yes | **Yes** |
| Objects | 0 | 1 | 1 | 1 | 2 | **1** |
| Goal Type | Position | Position | Position | Position | Position | **Orientation** |
| Goal Dimension | 3D | 3D | 3D | 3D | 3D | **4D (quat)** |
| Episode Steps | 50 | 50 | 50 | 50 | 100 | **50** |
| Distance Metric | Euclidean | Euclidean | Euclidean | Euclidean | Euclidean | **Angle** |

Sources: [panda_gym/envs/tasks/flip.py:11-91](), High-level system diagrams

## Scene Configuration

The Flip task creates a manipulation scene with a textured cube that must be flipped to match a semi-transparent ghost target cube.

```mermaid
graph TB
    subgraph Scene["Scene Layout"]
        Plane["Plane<br/>z = -0.4"]
        Table["Table<br/>1.1m × 0.7m × 0.4m<br/>x_offset = -0.3"]
        Object["Object Cube<br/>size = 0.04m<br/>mass = 1.0kg<br/>texture = colored_cube.png"]
        Target["Target Ghost Cube<br/>size = 0.04m<br/>mass = 0.0kg<br/>rgba = [1,1,1,0.5]<br/>shows goal orientation"]
        Robot["Panda Robot<br/>7-DOF arm + gripper"]
    end
    
    Plane -->|"supports"| Table
    Table -->|"on surface"| Object
    Object -.->|"must match"| Target
    Robot -->|"manipulates"| Object
    
    subgraph Initialization["Object Initialization"]
        ObjPos["Object Position<br/>x,y ∈ [-0.15, 0.15]<br/>z = 0.02 (on table)"]
        ObjRot["Object Rotation<br/>Initially: [0, 0, 0]<br/>(euler angles)"]
        TargetPos["Target Position<br/>Fixed: [0, 0, 0.06]"]
        TargetRot["Target Rotation<br/>Random quaternion<br/>via scipy.Rotation"]
    end
```

**Scene Creation Process:**

The `_create_scene()` method at [panda_gym/envs/tasks/flip.py:28-47]() sets up:

1. **Plane**: Ground plane at z=-0.4 for stability
2. **Table**: Workspace surface (1.1m × 0.7m × 0.4m) offset at x=-0.3
3. **Object Cube**: 0.04m cube with mass=1.0kg and colored texture at [panda_gym/envs/tasks/flip.py:32-38]()
4. **Target Cube**: Ghost cube (mass=0.0, semi-transparent) showing goal orientation at [panda_gym/envs/tasks/flip.py:39-47]()

**Randomization:**

At episode reset, `_sample_object()` [panda_gym/envs/tasks/flip.py:73-79]() randomizes the object's starting position within a 0.3m × 0.3m workspace centered at the origin, while keeping the object initially upright (zero rotation).

Sources: [panda_gym/envs/tasks/flip.py:28-79]()

## Goal Definition and Representation

The Flip task defines goals in **orientation space** rather than position space, using quaternion representation for mathematical convenience and to avoid gimbal lock.

```mermaid
graph LR
    subgraph Goal["Goal Sampling"]
        Random["scipy.spatial.transform<br/>Rotation.random()"]
        Quat["Quaternion [x,y,z,w]<br/>4D unit vector"]
        Visual["Ghost Target Cube<br/>rendered at fixed position<br/>with goal orientation"]
    end
    
    subgraph Achievement["Achieved Goal"]
        ObjState["Object Rotation<br/>sim.get_base_rotation"]
        ObjQuat["Object Quaternion [x,y,z,w]<br/>4D unit vector"]
    end
    
    subgraph Success["Success Evaluation"]
        AngleDist["angle_distance()<br/>quaternion distance metric"]
        Threshold["distance_threshold<br/>default = 0.2 radians<br/>≈ 11.5 degrees"]
        Result["is_success<br/>True if distance < threshold"]
    end
    
    Random --> Quat
    Quat --> Visual
    Quat --> Success
    ObjState --> ObjQuat
    ObjQuat --> Success
    AngleDist --> Result
    Threshold --> Result
```

**Goal Sampling:**

The `_sample_goal()` method at [panda_gym/envs/tasks/flip.py:68-71]() generates a uniformly random rotation quaternion using `scipy.spatial.transform.Rotation.random()`. This ensures goals are evenly distributed across all possible 3D orientations.

**Goal Space:**
- **Type**: 4D quaternion `[x, y, z, w]`
- **Range**: Unit quaternion (magnitude = 1)
- **Distribution**: Uniform over SO(3) rotation group

**Distance Metric:**

Success is evaluated using the `angle_distance()` utility function [panda_gym/utils.py]() which computes the geodesic distance between two quaternions. The default threshold is 0.2 radians (approximately 11.5 degrees), defined at [panda_gym/envs/tasks/flip.py:16]().

Sources: [panda_gym/envs/tasks/flip.py:68-71](), [panda_gym/envs/tasks/flip.py:81-83]()

## Observation Space Structure

The Flip task provides a 13-dimensional observation vector capturing the complete state of the manipulated object.

```mermaid
graph TB
    subgraph Observation["Full Observation Dictionary"]
        Obs["observation<br/>(robot_obs + task_obs)"]
        Achieved["achieved_goal<br/>(4D quaternion)"]
        Desired["desired_goal<br/>(4D quaternion)"]
    end
    
    subgraph TaskObs["Task Observation (13D)"]
        Pos["object_position<br/>[x, y, z]<br/>3D vector"]
        Rot["object_rotation<br/>[qx, qy, qz, qw]<br/>4D quaternion"]
        Vel["object_velocity<br/>[vx, vy, vz]<br/>3D vector"]
        AngVel["object_angular_velocity<br/>[wx, wy, wz]<br/>3D vector"]
    end
    
    subgraph RobotObs["Robot Observation"]
        PandaState["See Panda Robot page<br/>End-effector pose + gripper"]
    end
    
    Obs --> RobotObs
    Obs --> TaskObs
    TaskObs --> Pos
    TaskObs --> Rot
    TaskObs --> Vel
    TaskObs --> AngVel
    Achieved --> Rot
    Desired -.->|"from goal"| Achieved
```

**Task Observation Breakdown:**

The `get_obs()` method at [panda_gym/envs/tasks/flip.py:49-56]() returns a 13D vector:

| Component | Dimensions | Source | Description |
|-----------|------------|--------|-------------|
| Position | 3 | `sim.get_base_position("object")` | Object center of mass (x, y, z) |
| Rotation | 4 | `sim.get_base_rotation("object", "quaternion")` | Orientation as quaternion (qx, qy, qz, qw) |
| Velocity | 3 | `sim.get_base_velocity("object")` | Linear velocity (vx, vy, vz) |
| Angular Velocity | 3 | `sim.get_base_angular_velocity("object")` | Rotational velocity (wx, wy, wz) |

**Achieved Goal:**

The `get_achieved_goal()` method at [panda_gym/envs/tasks/flip.py:58-60]() extracts only the 4D quaternion representing the current object orientation. This is compared against the desired goal during reward computation.

**Goal-Conditioned Structure:**

As with all panda-gym tasks, observations follow the goal-conditioned format required by Hindsight Experience Replay (HER):
- `observation`: Concatenation of robot state and task observations
- `achieved_goal`: Current object orientation (4D quaternion)
- `desired_goal`: Target orientation (4D quaternion)

Sources: [panda_gym/envs/tasks/flip.py:49-60](), [panda_gym/envs/core.py:265-274]()

## Success Criteria

Success in the Flip task is determined by angular distance between the achieved and desired quaternion orientations.

```mermaid
graph LR
    subgraph Input["Inputs"]
        Achieved["achieved_goal<br/>object quaternion"]
        Desired["desired_goal<br/>target quaternion"]
    end
    
    subgraph Computation["angle_distance Function"]
        Multiply["quaternion multiplication<br/>q_achieved * q_desired^(-1)"]
        Extract["extract rotation angle<br/>from resulting quaternion"]
        Angle["angular distance<br/>in radians"]
    end
    
    subgraph Decision["Success Check"]
        Threshold["distance_threshold<br/>0.2 radians"]
        Compare["distance < threshold"]
        Success["is_success<br/>boolean result"]
    end
    
    Achieved --> Multiply
    Desired --> Multiply
    Multiply --> Extract
    Extract --> Angle
    Angle --> Compare
    Threshold --> Compare
    Compare --> Success
```

**Success Method:**

The `is_success()` method at [panda_gym/envs/tasks/flip.py:81-83]() evaluates:

```python
d = angle_distance(achieved_goal, desired_goal)
return np.array(d < self.distance_threshold, dtype=bool)
```

**Angle Distance Computation:**

The `angle_distance()` function [panda_gym/utils.py]() computes the geodesic distance on the quaternion manifold. This metric correctly handles:
- Quaternion double-cover (q and -q represent same rotation)
- Shortest path on SO(3) rotation group
- Range: [0, π] radians

**Default Threshold:**

The default `distance_threshold = 0.2` radians (≈11.5 degrees) is set at [panda_gym/envs/tasks/flip.py:16](). This threshold can be customized at task initialization.

**Success Characteristics:**
- Metric is **rotation-invariant** - only relative orientation matters
- Does not consider object position (unlike PickAndPlace)
- More forgiving than exact matching due to 11.5° tolerance
- Task terminates immediately upon success

Sources: [panda_gym/envs/tasks/flip.py:81-83](), [panda_gym/envs/tasks/flip.py:12-18]()

## Reward Function

The Flip task supports two reward computation modes: sparse and dense. Both use the angular distance metric but provide different reward signals.

```mermaid
graph TB
    subgraph Inputs["Reward Inputs"]
        AG["achieved_goal"]
        DG["desired_goal"]
        Info["info dict"]
        Type["reward_type<br/>'sparse' or 'dense'"]
    end
    
    subgraph Computation["Reward Computation"]
        Dist["d = angle_distance<br/>(achieved_goal, desired_goal)"]
    end
    
    subgraph Sparse["Sparse Reward"]
        Check1["d > distance_threshold"]
        Reward1["reward = -1.0<br/>if not success<br/>0.0 if success"]
    end
    
    subgraph Dense["Dense Reward"]
        Continuous["reward = -d<br/>(negative distance)"]
        Range["range: [-π, 0]<br/>0 when perfectly aligned"]
    end
    
    AG --> Dist
    DG --> Dist
    Dist --> Check1
    Dist --> Continuous
    Type -.->|"if 'sparse'"| Sparse
    Type -.->|"if 'dense'"| Dense
```

**Reward Method:**

The `compute_reward()` method at [panda_gym/envs/tasks/flip.py:85-90]() implements:

```python
d = angle_distance(achieved_goal, desired_goal)
if self.reward_type == "sparse":
    return -np.array(d > self.distance_threshold, dtype=np.float32)
else:
    return -d.astype(np.float32)
```

**Sparse Reward:**
- Returns `-1.0` if angular distance exceeds threshold (failure)
- Returns `0.0` if within threshold (success)
- **Pros**: Clear binary signal, matches typical RL benchmarks
- **Cons**: No gradient for learning, requires HER or exploration strategies

**Dense Reward:**
- Returns negative angular distance: `reward = -d`
- Range: `[-π, 0]` where 0 is perfect alignment
- **Pros**: Continuous gradient guides learning, easier optimization
- **Cons**: May be harder to interpret, scale differs from sparse

**Reward Type Selection:**

The reward type is specified at task initialization [panda_gym/envs/tasks/flip.py:15]() and propagates through environment variants (e.g., `PandaFlip-v3` uses sparse, `PandaFlipDense-v3` uses dense).

Sources: [panda_gym/envs/tasks/flip.py:85-90](), [panda_gym/envs/tasks/flip.py:12-18]()

## Task Lifecycle and Key Methods

```mermaid
sequenceDiagram
    participant Env as RobotTaskEnv
    participant Flip as Flip Task
    participant Sim as PyBullet
    participant Utils as scipy.Rotation
    
    Note over Env,Utils: Initialization
    Env->>Flip: __init__(sim, reward_type, distance_threshold)
    Flip->>Sim: _create_scene()
    Sim-->>Flip: plane, table, object, target created
    
    Note over Env,Utils: Episode Reset
    Env->>Flip: reset()
    Flip->>Utils: _sample_goal() → random quaternion
    Utils-->>Flip: goal quaternion
    Flip->>Flip: _sample_object() → random position
    Flip->>Sim: set_base_pose("target", position, goal)
    Flip->>Sim: set_base_pose("object", position, rotation)
    
    Note over Env,Utils: During Episode
    loop Each Step
        Env->>Flip: get_obs()
        Flip->>Sim: get_base_position/rotation/velocity("object")
        Sim-->>Flip: 13D observation
        
        Env->>Flip: get_achieved_goal()
        Flip->>Sim: get_base_rotation("object", "quaternion")
        Sim-->>Flip: 4D quaternion
        
        Env->>Flip: is_success(achieved, desired)
        Flip->>Flip: angle_distance(achieved, desired)
        Flip-->>Env: bool (distance < threshold)
        
        Env->>Flip: compute_reward(achieved, desired)
        Flip->>Flip: angle_distance(achieved, desired)
        Flip-->>Env: scalar reward
    end
```

**Key Methods Overview:**

| Method | Location | Purpose |
|--------|----------|---------|
| `__init__` | [11-26]() | Initialize task parameters and create scene |
| `_create_scene` | [28-47]() | Instantiate plane, table, object, and target cubes |
| `reset` | [62-66]() | Sample new goal and object position for episode |
| `_sample_goal` | [68-71]() | Generate random target orientation quaternion |
| `_sample_object` | [73-79]() | Randomize object starting position |
| `get_obs` | [49-56]() | Return 13D task observation vector |
| `get_achieved_goal` | [58-60]() | Extract current object orientation |
| `is_success` | [81-83]() | Check if orientation matches goal within threshold |
| `compute_reward` | [85-90]() | Calculate sparse or dense reward based on distance |

**Parameter Configuration:**

The task accepts three initialization parameters at [panda_gym/envs/tasks/flip.py:12-18]():
- `reward_type`: "sparse" or "dense" (default: "sparse")
- `distance_threshold`: Success threshold in radians (default: 0.2)
- `obj_xy_range`: Workspace size for object sampling (default: 0.3m)

Sources: [panda_gym/envs/tasks/flip.py:11-91]()

## Implementation Details

### Object and Target Configuration

The Flip task creates two visually identical cubes with distinct physical properties:

**Object Cube** [panda_gym/envs/tasks/flip.py:32-38]():
- Size: 0.04m (4cm) per side
- Mass: 1.0 kg (physical object)
- Texture: `colored_cube.png` for visual distinction
- Position: Randomized on table surface
- Rotation: Initially upright, agent must flip

**Target Cube** [panda_gym/envs/tasks/flip.py:39-47]():
- Size: 0.04m (identical to object)
- Mass: 0.0 kg (ghost object, no physics)
- RGBA: `[1.0, 1.0, 1.0, 0.5]` (semi-transparent white)
- Position: Fixed at `[0, 0, 3*object_size/2]` (elevated)
- Rotation: Shows desired goal orientation
- Ghost flag: `True` (no collision detection)

### Workspace Randomization

The `_sample_object()` method [panda_gym/envs/tasks/flip.py:73-79]() randomizes initial placement:

```
object_position = [0, 0, object_size/2] + uniform([-0.15, -0.15, 0], [0.15, 0.15, 0])
object_rotation = [0, 0, 0]  # Euler angles
```

- X, Y randomized within ±15cm centered workspace
- Z fixed at half object height (on table surface)  
- Initial rotation always upright (no initial randomization)
- Ensures object starts in graspable, stable configuration

### Quaternion Handling

The task uses quaternions throughout for orientation representation:

1. **Generation**: `scipy.spatial.transform.Rotation.random()` ensures uniform sampling over SO(3)
2. **Storage**: PyBullet stores rotations as quaternions `[x, y, z, w]`
3. **Distance**: Custom `angle_distance()` function handles quaternion double-cover
4. **Observation**: Quaternion included in 13D observation vector

This avoids gimbal lock and singularities that occur with Euler angles, critical for arbitrary orientations.

Sources: [panda_gym/envs/tasks/flip.py:32-79]()

## Usage Examples

### Creating Flip Environments

The Flip task is exposed through registered gymnasium environments with different configurations:

```python
import gymnasium as gym

# Sparse reward, end-effector control
env = gym.make("PandaFlip-v3", render_mode="human")

# Dense reward, end-effector control  
env = gym.make("PandaFlipDense-v3")

# Sparse reward, joint-level control
env = gym.make("PandaFlipJoints-v3")

# Dense reward, joint-level control
env = gym.make("PandaFlipJointsDense-v3")
```

For details on control modes and reward types, see [Environment Variants](#4.1).

### Observation Inspection

```python
obs, info = env.reset()

# Dictionary with three keys
robot_and_task_obs = obs["observation"]  # Robot state + 13D task obs
achieved_orientation = obs["achieved_goal"]  # Current object quaternion (4D)
desired_orientation = obs["desired_goal"]  # Target quaternion (4D)

# Task observation components (last 13 dimensions of observation)
task_obs = robot_and_task_obs[-13:]
object_pos = task_obs[0:3]      # [x, y, z]
object_quat = task_obs[3:7]     # [qx, qy, qz, qw]
object_vel = task_obs[7:10]     # [vx, vy, vz]
object_ang_vel = task_obs[10:13] # [wx, wy, wz]
```

### Success and Reward Evaluation

```python
# Check success manually
from panda_gym.utils import angle_distance

angular_dist = angle_distance(obs["achieved_goal"], obs["desired_goal"])
is_success = angular_dist < 0.2  # Default threshold

# Reward computation (automatically done by env.step)
if sparse:
    reward = -1.0 if angular_dist > 0.2 else 0.0
else:  # dense
    reward = -angular_dist
```

Sources: [panda_gym/envs/tasks/flip.py:11-91](), [panda_gym/envs/__init__.py]()

## Relationship to Base Classes

```mermaid
graph TB
    subgraph Base["Core Abstractions"]
        TaskBase["Task<br/>panda_gym/envs/core.py"]
        RTE["RobotTaskEnv<br/>Composes robot + task"]
    end
    
    subgraph Implementation["Flip Implementation"]
        FlipTask["Flip<br/>panda_gym/envs/tasks/flip.py"]
        FlipEnv["PandaFlipEnv<br/>panda_gym/envs/panda_envs.py"]
    end
    
    subgraph Methods["Implemented Methods"]
        M1["reset()"]
        M2["get_obs()"]
        M3["get_achieved_goal()"]
        M4["is_success()"]
        M5["compute_reward()"]
        M6["_create_scene()"]
        M7["_sample_goal()"]
        M8["_sample_object()"]
    end
    
    subgraph Registration["Gymnasium Registration"]
        R1["PandaFlip-v3"]
        R2["PandaFlipDense-v3"]
        R3["PandaFlipJoints-v3"]
        R4["PandaFlipJointsDense-v3"]
    end
    
    TaskBase -.->|"inherits"| FlipTask
    FlipTask --> FlipEnv
    RTE --> FlipEnv
    FlipTask --> M1
    FlipTask --> M2
    FlipTask --> M3
    FlipTask --> M4
    FlipTask --> M5
    FlipTask --> M6
    FlipTask --> M7
    FlipTask --> M8
    FlipEnv --> R1
    FlipEnv --> R2
    FlipEnv --> R3
    FlipEnv --> R4
```

The `Flip` class inherits from the abstract `Task` base class [panda_gym/envs/core.py:159-195]() and implements all required methods:

- `reset()`: Required by Task interface [panda_gym/envs/core.py:170-171]()
- `get_obs()`: Required by Task interface [panda_gym/envs/core.py:173-175]()
- `get_achieved_goal()`: Required by Task interface [panda_gym/envs/core.py:177-179]()
- `is_success()`: Required by Task interface [panda_gym/envs/core.py:188-190]()
- `compute_reward()`: Required by Task interface [panda_gym/envs/core.py:192-194]()

The task is combined with the Panda robot via `RobotTaskEnv` [panda_gym/envs/core.py:197-346]() to create complete environments registered with gymnasium. See [Environment Registration System](#3.3) for details.

Sources: [panda_gym/envs/core.py:159-195](), [panda_gym/envs/tasks/flip.py:11-91]()

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/_static/notebook/PickAndPlace.ipynb](docs/_static/notebook/PickAndPlace.ipynb)
- [docs/custom/custom_env.rst](docs/custom/custom_env.rst)
- [docs/usage/manual_control.rst](docs/usage/manual_control.rst)
- [docs/usage/save_restore_state.rst](docs/usage/save_restore_state.rst)
- [examples/PickAndPlace.ipynb](examples/PickAndPlace.ipynb)
- [examples/reach.py](examples/reach.py)
- [examples/rgb_rendering.py](examples/rgb_rendering.py)

</details>



This page provides practical guidance for interacting with panda-gym environments through the gymnasium API. It covers the basic workflow patterns, environment lifecycle, and common usage scenarios.

For detailed information on specific topics, see:
- **Basic Interaction**: [5.1](#5.1) - Detailed explanation of the gymnasium API methods
- **Rendering Options**: [5.2](#5.2) - Visual output and display modes
- **Manual Control**: [5.3](#5.3) - Writing deterministic control policies
- **State Management**: [5.4](#5.4) - Save and restore functionality for advanced control
- **Training with RL**: [6](#6) - Integration with reinforcement learning frameworks

---

## Environment Interaction Workflow

The following diagram illustrates the standard interaction pattern with panda-gym environments:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Gym as "gymnasium.make()"
    participant Env as "PandaEnv"
    participant Sim as "PyBullet Simulation"
    
    User->>Gym: "gym.make('PandaReach-v3', render_mode='human')"
    Gym->>Env: "Instantiate environment"
    Env->>Sim: "Initialize robot and task"
    Gym-->>User: "env instance"
    
    User->>Env: "reset()"
    Env->>Sim: "Reset robot and task states"
    Sim-->>Env: "Initial state"
    Env-->>User: "observation, info"
    
    loop "Episode"
        User->>Env: "step(action)"
        Env->>Sim: "Apply action to robot"
        Sim->>Sim: "Advance physics simulation"
        Sim-->>Env: "New state"
        Env->>Env: "compute_reward(), is_success()"
        Env-->>User: "obs, reward, terminated, truncated, info"
        
        alt "Episode ends"
            User->>Env: "reset()"
            Env-->>User: "observation, info"
        end
    end
    
    User->>Env: "close()"
    Env->>Sim: "Disconnect physics engine"
```

**Sources**: [README.md:34-50](), [examples/reach.py:1-17](), [examples/PickAndPlace.ipynb:48-64]()

---

## Basic Usage Pattern

The minimal usage pattern follows the standard gymnasium interface:

```mermaid
graph TB
    Import["import gymnasium as gym<br/>import panda_gym"]
    Make["env = gym.make('PandaReach-v3')"]
    Reset["observation, info = env.reset()"]
    Loop["Episode Loop"]
    Sample["action = env.action_space.sample()"]
    Step["obs, reward, terminated,<br/>truncated, info = env.step(action)"]
    Check{"terminated or<br/>truncated?"}
    ResetAgain["observation, info = env.reset()"]
    Close["env.close()"]
    
    Import-->Make
    Make-->Reset
    Reset-->Loop
    Loop-->Sample
    Sample-->Step
    Step-->Check
    Check-->|"Yes"|ResetAgain
    ResetAgain-->Loop
    Check-->|"No"|Loop
    Loop-->|"After N steps"|Close
    
    style Make fill:#f9f9f9
    style Reset fill:#f9f9f9
    style Step fill:#f9f9f9
    style Close fill:#f9f9f9
```

**Sources**: [README.md:34-50](), [examples/reach.py:1-17]()

---

## Usage Scenarios

The following table summarizes common usage patterns and their purposes:

| Scenario | Render Mode | Action Source | Typical Use Case | Example File |
|----------|-------------|---------------|------------------|--------------|
| **Random Exploration** | `"human"` or `None` | `env.action_space.sample()` | Testing environment, debugging | [examples/reach.py:1-17]() |
| **Manual Control** | `"human"` | Deterministic policy based on observations | Algorithm development, baseline testing | [docs/usage/manual_control.rst:8-26]() |
| **RL Training** | `None` | RL agent policy | Training reinforcement learning agents | See [6](#6) |
| **Video Recording** | `"rgb_array"` | Any action source | Creating demonstrations, recording rollouts | [examples/rgb_rendering.py:1-25]() |
| **State Search** | Any | Lookahead search algorithms | Planning, model-based control | [docs/usage/save_restore_state.rst:8-42]() |

**Sources**: [README.md:34-50](), [examples/reach.py:1-17](), [examples/rgb_rendering.py:1-25](), [docs/usage/manual_control.rst:1-30](), [docs/usage/save_restore_state.rst:1-42]()

---

## Environment Creation Options

When creating environments with `gym.make()`, the following parameters are commonly used:

```mermaid
graph LR
    Make["gym.make()"]
    EnvID["env_id<br/>e.g., 'PandaReach-v3'"]
    RenderMode["render_mode<br/>'human' | 'rgb_array' | None"]
    
    Variants["Environment Variants"]
    Control["Control Type:<br/>joints vs ee"]
    Reward["Reward Type:<br/>sparse vs dense"]
    Task["Task Type:<br/>Reach, Push, Slide,<br/>PickAndPlace, Stack, Flip"]
    
    Make-->EnvID
    Make-->RenderMode
    
    EnvID-.->Variants
    Variants-->Task
    Variants-->Control
    Variants-->Reward
    
    style Make fill:#f9f9f9
    style Variants fill:#f9f9f9
```

The environment ID encodes three configuration choices:
- **Task type**: Which manipulation task to perform (6 options)
- **Control mode**: Joint-level or end-effector control (encoded in ID suffix)
- **Reward type**: Sparse or dense rewards (Dense suffix optional)

For details on environment variants, see [4.1](#4.1).

**Sources**: [README.md:34-50](), [examples/reach.py:5](), [examples/PickAndPlace.ipynb:51]()

---

## Observation and Action Spaces

All panda-gym environments use a goal-conditioned observation space structure:

```mermaid
graph TB
    ObsSpace["observation<br/>(Dict Space)"]
    
    Observation["'observation' key<br/>Robot + object state"]
    Achieved["'achieved_goal' key<br/>Current task achievement"]
    Desired["'desired_goal' key<br/>Target task goal"]
    
    ObsSpace-->Observation
    ObsSpace-->Achieved
    ObsSpace-->Desired
    
    RobotState["Robot: position,<br/>velocity, finger state"]
    ObjectState["Objects: position,<br/>velocity, orientation"]
    
    Observation-->RobotState
    Observation-->ObjectState
    
    AchGoal["Current object position<br/>or orientation"]
    Achieved-->AchGoal
    
    DesGoal["Target object position<br/>or orientation"]
    Desired-->DesGoal
    
    style ObsSpace fill:#f9f9f9
    style Observation fill:#f9f9f9
    style Achieved fill:#f9f9f9
    style Desired fill:#f9f9f9
```

This structure enables Hindsight Experience Replay (HER) for reinforcement learning. See [6.1](#6.1) for details on training with HER.

**Sources**: [docs/usage/manual_control.rst:17-19]()

---

## Quick Reference: Core Methods

The following table provides a quick reference for the main methods used in environment interaction:

| Method | Parameters | Returns | Purpose |
|--------|-----------|---------|---------|
| `gym.make()` | `env_id: str`<br/>`render_mode: str` | `env` instance | Create environment |
| `env.reset()` | `seed: int` (optional)<br/>`options: dict` (optional) | `observation: dict`<br/>`info: dict` | Initialize/restart episode |
| `env.step()` | `action: np.ndarray` | `observation: dict`<br/>`reward: float`<br/>`terminated: bool`<br/>`truncated: bool`<br/>`info: dict` | Execute one timestep |
| `env.render()` | None | `np.ndarray` (if rgb_array)<br/>`None` (if human) | Get visual output |
| `env.close()` | None | None | Clean up resources |
| `env.save_state()` | None | `state_id: int` | Save simulation state |
| `env.restore_state()` | `state_id: int` | None | Restore saved state |
| `env.remove_state()` | `state_id: int` | None | Delete saved state |

**Sources**: [README.md:40-47](), [docs/usage/save_restore_state.rst:19-33]()

---

## Action Space Details

The action space varies based on the control mode specified in the environment ID:

| Control Mode | Action Space Dimension | Action Meaning |
|--------------|------------------------|----------------|
| **End-effector** (default) | 4 | `[dx, dy, dz, gripper]` - Relative end-effector displacement + gripper state |
| **Joint-level** (`Joints` suffix) | 8 | `[joint1, ..., joint7, gripper]` - Target joint positions + gripper state |

The gripper action is always the last dimension:
- `-1`: Close gripper
- `+1`: Open gripper

For end-effector control, actions are relative displacements clipped to `[-1, 1]` and scaled internally.

**Sources**: [README.md:58-63]()

---

## Simple Examples

### Random Actions

```python
import gymnasium as gym
import panda_gym

env = gym.make("PandaReach-v3", render_mode="human")
observation, info = env.reset()

for _ in range(1000):
    action = env.action_space.sample()  # Random action
    observation, reward, terminated, truncated, info = env.step(action)
    
    if terminated or truncated:
        observation, info = env.reset()

env.close()
```

**Source**: [examples/reach.py:1-17]()

### Deterministic Control

```python
import gymnasium as gym
import panda_gym

env = gym.make("PandaReach-v3", render_mode="human")
observation, info = env.reset()

for _ in range(1000):
    # Extract positions from observation dict
    current_position = observation["observation"][0:3]
    desired_position = observation["desired_goal"][0:3]
    
    # Proportional control toward goal
    action = 5.0 * (desired_position - current_position)
    observation, reward, terminated, truncated, info = env.step(action)
    
    if terminated or truncated:
        observation, info = env.reset()

env.close()
```

**Source**: [docs/usage/manual_control.rst:8-26]()

### Recording Video

```python
import gymnasium as gym
import panda_gym

env = gym.make("PandaStack-v3", render_mode="rgb_array")
images = []

observation, info = env.reset()
images.append(env.render())

for _ in range(1000):
    action = env.action_space.sample()
    observation, reward, terminated, truncated, info = env.step(action)
    images.append(env.render())
    
    if terminated or truncated:
        observation, info = env.reset()
        images.append(env.render())

env.close()

# Save as animation (requires numpngw)
from numpngw import write_apng
write_apng("stack.png", images, delay=40)
```

**Source**: [examples/rgb_rendering.py:1-25]()

---

## Advanced Usage

For more advanced usage patterns, refer to the following pages:

- **State Save/Restore**: Use `save_state()`, `restore_state()`, and `remove_state()` for lookahead search and planning algorithms. See [5.4](#5.4).
- **Custom Environments**: Create your own tasks and robots by implementing the `Task` and `PyBulletRobot` interfaces. See [7](#7).
- **RL Training**: Train agents using stable-baselines3 with Hindsight Experience Replay. See [6](#6).

**Sources**: [docs/usage/save_restore_state.rst:1-42](), [docs/custom/custom_env.rst:1-45]()

---

# Page: Basic Interaction

# Basic Interaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/_static/notebook/PickAndPlace.ipynb](docs/_static/notebook/PickAndPlace.ipynb)
- [examples/PickAndPlace.ipynb](examples/PickAndPlace.ipynb)
- [examples/reach.py](examples/reach.py)
- [examples/rgb_rendering.py](examples/rgb_rendering.py)

</details>



This page covers the fundamental gymnasium API operations for interacting with panda-gym environments: creating environments, resetting, stepping through episodes, rendering, and cleanup. For details on rendering modes and visualization, see [Rendering Options](#5.2). For information on writing control policies and accessing observations, see [Manual Control](#5.3). For advanced state manipulation, see [State Management](#5.4).

## Purpose and Scope

This document explains how to use the standard gymnasium interface to interact with panda-gym environments. All panda-gym environments follow the gymnasium API specification, making them compatible with any tool or framework that supports gymnasium environments (e.g., stable-baselines3, RLlib).

## Environment Creation

Environments are instantiated using the `gym.make()` function with a registered environment ID. The panda-gym package registers all 24 environment variants when imported.

```python
import gymnasium as gym
import panda_gym

env = gym.make("PandaReach-v3", render_mode="human")
```

### Environment IDs

All environment IDs follow the pattern `Panda{Task}{ControlMode}{RewardType}-v3`. For the complete list of 24 variants, see [Environment Variants](#4.1). Common examples include:

| Environment ID | Description |
|----------------|-------------|
| `PandaReach-v3` | Reach task with end-effector control and dense rewards |
| `PandaReachJoints-v3` | Reach task with joint control and dense rewards |
| `PandaReachSparse-v3` | Reach task with end-effector control and sparse rewards |
| `PandaPush-v3` | Push task with end-effector control and dense rewards |
| `PandaPickAndPlace-v3` | Pick-and-place task with end-effector control and dense rewards |

### Render Mode Parameter

The `render_mode` parameter must be specified at environment creation:

- `"human"`: Opens a PyBullet GUI window for real-time visualization
- `"rgb_array"`: Returns numpy arrays from `env.render()` for programmatic access
- `None`: No rendering (default, most efficient for training)

See [Rendering Options](#5.2) for detailed rendering configuration.

**Sources:** [README.md:34-49](), [examples/reach.py:1-16]()

---

## Episode Lifecycle

The following diagram illustrates the complete lifecycle of environment interaction, from creation through episode execution to cleanup.

```mermaid
stateDiagram-v2
    [*] --> Created: gym.make()
    Created --> Ready: env.reset()
    Ready --> Stepping: env.step(action)
    Stepping --> Ready: terminated or truncated
    Stepping --> Stepping: continue episode
    Ready --> Closed: env.close()
    Stepping --> Closed: env.close()
    Closed --> [*]
    
    note right of Created
        Environment object exists
        but not initialized
    end note
    
    note right of Ready
        Episode ready to start
        Initial observation available
    end note
    
    note right of Stepping
        Episode in progress
        Action -> Observation loop
    end note
```

**Sources:** [README.md:40-47](), [examples/reach.py:7-14]()

---

## Reset Operation

The `reset()` method initializes or reinitializes the environment for a new episode. It randomizes robot and object positions according to task-specific sampling ranges.

### Method Signature

```python
observation, info = env.reset(seed=None, options=None)
```

### Return Values

| Return Value | Type | Description |
|--------------|------|-------------|
| `observation` | `dict` | Goal-conditioned observation containing `observation`, `achieved_goal`, and `desired_goal` |
| `info` | `dict` | Auxiliary information (typically empty for panda-gym) |

### Observation Structure

All panda-gym environments return dictionary observations compatible with Hindsight Experience Replay (HER):

```python
observation = {
    "observation": np.ndarray,      # Robot and object state
    "achieved_goal": np.ndarray,    # Current achieved goal
    "desired_goal": np.ndarray      # Target goal to reach
}
```

The specific contents depend on the robot control mode and task type. See [Panda Robot](#4.2) and [Tasks Reference](#4.3) for details.

### Example Usage

```python
observation, info = env.reset()

# Access observation components
robot_state = observation["observation"]
current_position = observation["achieved_goal"]
target_position = observation["desired_goal"]
```

**Sources:** [README.md:40-47](), [examples/reach.py:7-14](), [examples/PickAndPlace.ipynb:52-62]()

---

## Step Operation

The `step()` method advances the environment by one timestep given an action. It performs the following sequence:

1. Applies the action to the robot controller
2. Advances the physics simulation
3. Computes the new observation
4. Calculates reward and checks termination conditions

```mermaid
sequenceDiagram
    participant User
    participant Env as "RobotTaskEnv"
    participant Robot as "Panda"
    participant Task
    participant PyBullet
    
    User->>Env: step(action)
    Env->>Robot: set_action(action)
    Robot->>PyBullet: "Apply joint control or IK"
    Env->>PyBullet: "stepSimulation()"
    Env->>Robot: get_obs()
    Robot-->>Env: "robot observation"
    Env->>Task: get_obs()
    Task-->>Env: "achieved_goal"
    Env->>Task: get_goal()
    Task-->>Env: "desired_goal"
    Env->>Task: compute_reward()
    Task-->>Env: reward
    Env->>Task: is_success()
    Task-->>Env: "success boolean"
    Env-->>User: "obs, reward, terminated, truncated, info"
```

### Method Signature

```python
observation, reward, terminated, truncated, info = env.step(action)
```

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `action` | `np.ndarray` | Action vector from the action space (see below) |

### Action Space

Actions are continuous vectors with shape and semantics depending on control mode:

| Control Mode | Action Dimension | Semantics |
|--------------|-----------------|-----------|
| End-effector (`ee`) | 4 | `[dx, dy, dz, gripper]` - Cartesian displacement + gripper command |
| Joint (`joints`) | 4 | `[q1, q2, q3, gripper]` - Joint position targets + gripper command |

All action components are normalized to `[-1, 1]`. The gripper command controls opening (`> 0`) or closing (`< 0`).

### Return Values

| Return Value | Type | Description |
|--------------|------|-------------|
| `observation` | `dict` | New observation (same structure as `reset()`) |
| `reward` | `float` | Reward signal (sparse: `{0, 1}` or dense: `[-∞, 0]`) |
| `terminated` | `bool` | Episode ended due to task completion (always `False` in panda-gym) |
| `truncated` | `bool` | Episode ended due to time limit (50 or 100 steps depending on task) |
| `info` | `dict` | Contains `{"is_success": bool}` indicating task completion |

### Example Usage

```python
for _ in range(1000):
    action = env.action_space.sample()  # Random action
    observation, reward, terminated, truncated, info = env.step(action)
    
    if terminated or truncated:
        observation, info = env.reset()
```

**Sources:** [README.md:42-47](), [examples/reach.py:9-14](), [examples/PickAndPlace.ipynb:55-62]()

---

## Render Operation

The `render()` method produces visualization of the current environment state. Behavior depends on the `render_mode` specified during environment creation.

### Method Signature

```python
result = env.render()
```

### Return Values

| Render Mode | Return Type | Description |
|-------------|-------------|-------------|
| `"human"` | `None` | Updates PyBullet GUI window (automatic) |
| `"rgb_array"` | `np.ndarray` | Returns RGB image array of shape `(height, width, 3)` |

### RGB Array Rendering

When using `render_mode="rgb_array"`, images can be collected and processed programmatically:

```python
env = gym.make("PandaReach-v3", render_mode="rgb_array")
observation, info = env.reset()

images = [env.render()]  # Capture initial state

for _ in range(100):
    action = env.action_space.sample()
    observation, reward, terminated, truncated, info = env.step(action)
    images.append(env.render())  # Capture each frame
    
    if terminated or truncated:
        observation, info = env.reset()
        images.append(env.render())
```

The captured images can be saved as videos or animations. See [Rendering Options](#5.2) for camera configuration and advanced rendering features.

**Sources:** [examples/rgb_rendering.py:1-25](), [examples/PickAndPlace.ipynb:54-62](), [docs/_static/notebook/PickAndPlace.ipynb:54-62]()

---

## Close Operation

The `close()` method disconnects from the PyBullet physics server and releases resources. Always call this method when finished with an environment to avoid resource leaks.

### Method Signature

```python
env.close()
```

### Example Usage

```python
env = gym.make("PandaReach-v3", render_mode="human")

try:
    observation, info = env.reset()
    
    for _ in range(1000):
        action = env.action_space.sample()
        observation, reward, terminated, truncated, info = env.step(action)
        
        if terminated or truncated:
            observation, info = env.reset()
finally:
    env.close()  # Ensure cleanup even if exception occurs
```

**Sources:** [README.md:49](), [examples/reach.py:16](), [examples/rgb_rendering.py:22]()

---

## Complete Interaction Pattern

The following diagram shows the complete data flow through the gymnasium API, connecting user code to the panda-gym implementation.

```mermaid
graph TB
    subgraph "User Code"
        MK["gym.make()"]
        RS["env.reset()"]
        ST["env.step(action)"]
        RN["env.render()"]
        CL["env.close()"]
    end
    
    subgraph "Gymnasium Registry"
        REG["Environment Registry"]
    end
    
    subgraph "panda_gym.__init__"
        INIT["register() calls"]
    end
    
    subgraph "Environment Instance"
        PANDA_ENV["PandaReachEnv / PandaPushEnv / etc."]
        RTE["RobotTaskEnv (parent)"]
    end
    
    subgraph "Components"
        ROBOT["Panda robot"]
        TASK["Task (Reach/Push/etc.)"]
    end
    
    subgraph "PyBullet Backend"
        PB["PyBullet Physics Engine"]
    end
    
    MK -->|"env_id='PandaReach-v3'"| REG
    REG -->|"lookup registered ID"| INIT
    INIT -->|"instantiate"| PANDA_ENV
    PANDA_ENV --> RTE
    
    RS -->|"randomize scene"| RTE
    RTE -->|"reset robot"| ROBOT
    RTE -->|"reset task & sample goal"| TASK
    ROBOT --> PB
    TASK --> PB
    
    ST -->|"action vector"| RTE
    RTE -->|"set_action()"| ROBOT
    RTE -->|"stepSimulation()"| PB
    RTE -->|"get_obs()"| ROBOT
    RTE -->|"get_obs() + compute_reward()"| TASK
    
    RN -->|"render request"| RTE
    RTE -->|"getCameraImage()"| PB
    
    CL -->|"cleanup"| RTE
    RTE -->|"disconnect()"| PB
```

### Minimal Example

This complete example demonstrates the standard interaction pattern:

```python
import gymnasium as gym
import panda_gym

# Create environment
env = gym.make("PandaReach-v3", render_mode="human")

# Initialize episode
observation, info = env.reset()

# Run episode
for _ in range(1000):
    # Sample random action
    action = env.action_space.sample()
    
    # Execute action
    observation, reward, terminated, truncated, info = env.step(action)
    
    # Check episode termination
    if terminated or truncated:
        observation, info = env.reset()

# Cleanup
env.close()
```

**Sources:** [README.md:34-49](), [examples/reach.py:1-16]()

---

## Common Patterns

### Episode Loop with Success Tracking

```python
env = gym.make("PandaPickAndPlace-v3")
observation, info = env.reset()

successes = 0
episodes = 0

for _ in range(10000):
    action = env.action_space.sample()
    observation, reward, terminated, truncated, info = env.step(action)
    
    if terminated or truncated:
        if info["is_success"]:
            successes += 1
        episodes += 1
        observation, info = env.reset()

success_rate = successes / episodes
env.close()
```

### Collecting Trajectory Data

```python
env = gym.make("PandaPush-v3", render_mode="rgb_array")
observation, info = env.reset()

trajectory = {
    "observations": [],
    "actions": [],
    "rewards": [],
    "images": []
}

for _ in range(50):
    action = env.action_space.sample()
    
    trajectory["observations"].append(observation)
    trajectory["actions"].append(action)
    trajectory["images"].append(env.render())
    
    observation, reward, terminated, truncated, info = env.step(action)
    trajectory["rewards"].append(reward)
    
    if terminated or truncated:
        break

env.close()
```

**Sources:** [examples/reach.py:1-16](), [examples/rgb_rendering.py:1-25]()

---

# Page: Rendering Options

# Rendering Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_static/notebook/PickAndPlace.ipynb](docs/_static/notebook/PickAndPlace.ipynb)
- [docs/usage/advanced_rendering.rst](docs/usage/advanced_rendering.rst)
- [docs/usage/environments.rst](docs/usage/environments.rst)
- [examples/reach.py](examples/reach.py)
- [examples/rgb_rendering.py](examples/rgb_rendering.py)
- [panda_gym/envs/panda_tasks.py](panda_gym/envs/panda_tasks.py)
- [test/pybullet_test.py](test/pybullet_test.py)

</details>



This page documents the rendering and visualization options available in panda-gym environments. It covers the two render modes (`"human"` and `"rgb_array"`), the two renderer engines (OpenGL and Tiny), and camera configuration parameters for customizing the viewpoint.

For basic environment interaction including the `render()` method, see [Basic Interaction](#5.1). For creating custom environments with rendering support, see [Creating Custom Environments](#7.3).

## Overview

All panda-gym environments support visual rendering through PyBullet's rendering engines. Rendering behavior is configured at environment creation time through parameters passed to `gym.make()`. The rendering system provides two distinct workflows:

1. **Interactive visualization** - Display a live window during training or evaluation
2. **Programmatic rendering** - Generate RGB arrays for logging, video creation, or visual observation spaces

## Render Modes

The `render_mode` parameter determines how rendering output is produced. This parameter must be specified when creating the environment and cannot be changed afterward.

| Render Mode | Output Type | Use Case | Window Display |
|------------|-------------|----------|----------------|
| `"human"` | None (side effect) | Interactive debugging, manual control | Opens GUI window |
| `"rgb_array"` | numpy.ndarray of shape (height, width, 3) | Video recording, visual observations, headless training | No window |

### Human Mode

In human mode, PyBullet creates a GUI window that displays the simulation in real-time. The `render()` method returns `None` but has the side effect of updating the display window.

```python
import gymnasium as gym
import panda_gym

env = gym.make("PandaReach-v3", render_mode="human")
observation, info = env.reset()

for _ in range(1000):
    action = env.action_space.sample()
    observation, reward, terminated, truncated, info = env.step(action)
    # Window updates automatically, render() returns None
    
    if terminated or truncated:
        observation, info = env.reset()

env.close()
```

**Sources:** [examples/reach.py:1-16]()

### RGB Array Mode

In RGB array mode, the `render()` method returns an RGB image as a numpy array. This mode is required for recording videos, creating animations, or using visual observations in learning algorithms.

```python
import gymnasium as gym
import panda_gym

env = gym.make("PandaPickAndPlace-v3", render_mode="rgb_array")
observation, info = env.reset()

images = []
for _ in range(1000):
    action = env.action_space.sample()
    observation, reward, terminated, truncated, info = env.step(action)
    image = env.render()  # Returns numpy array of shape (480, 720, 3)
    images.append(image)
    
    if terminated or truncated:
        observation, info = env.reset()
        images.append(env.render())

env.close()

# Images can be saved as video or animation
from numpngw import write_apng
write_apng("animation.png", images, delay=40)
```

**Sources:** [examples/rgb_rendering.py:1-24](), [docs/_static/notebook/PickAndPlace.ipynb:44-64]()

## Rendering Engines

The `renderer` parameter selects which PyBullet rendering engine to use. This parameter is only relevant when `render_mode="rgb_array"`. For `render_mode="human"`, OpenGL is always used.

### Renderer Comparison

| Renderer | Headless Support | Visual Quality | Transparency | Shadows | Background | Speed |
|----------|------------------|----------------|--------------|---------|------------|-------|
| `"OpenGL"` | No (requires display) | High | Full support | Yes | Proper | Fast |
| `"Tiny"` | Yes | Medium | Limited | Minimal | Flat | Fast |

### Specifying the Renderer

The renderer is specified via the `renderer` parameter during environment creation:

```python
# Using OpenGL renderer (requires display server)
env = gym.make("PandaReach-v3", render_mode="rgb_array", renderer="OpenGL")

# Using Tiny renderer (works in headless mode)
env = gym.make("PandaReach-v3", render_mode="rgb_array", renderer="Tiny")
```

### Default Behavior

The default renderer depends on the render mode:
- `render_mode="human"`: Always uses OpenGL (cannot be changed)
- `render_mode="rgb_array"`: Defaults to `"Tiny"` for headless compatibility

**Sources:** [panda_gym/envs/panda_tasks.py:37-64](), [docs/usage/advanced_rendering.rst:7-35]()

## Render Mode and Renderer Selection Flow

```mermaid
flowchart TD
    Start["gym.make(env_id, render_mode, renderer)"]
    
    CheckMode{"render_mode?"}
    Start --> CheckMode
    
    Human["render_mode='human'"]
    RGBArray["render_mode='rgb_array'"]
    CheckMode --> Human
    CheckMode --> RGBArray
    
    ForceOpenGL["Renderer: OpenGL<br/>(forced)"]
    Human --> ForceOpenGL
    
    CheckRenderer{"renderer<br/>parameter?"}
    RGBArray --> CheckRenderer
    
    UseOpenGL["Renderer: OpenGL<br/>(requires display)"]
    UseTiny["Renderer: Tiny<br/>(headless OK)"]
    DefaultTiny["Renderer: Tiny<br/>(default)"]
    
    CheckRenderer -->|"renderer='OpenGL'"| UseOpenGL
    CheckRenderer -->|"renderer='Tiny'"| UseTiny
    CheckRenderer -->|"not specified"| DefaultTiny
    
    CreatePyBullet["PyBullet(render_mode, renderer)"]
    ForceOpenGL --> CreatePyBullet
    UseOpenGL --> CreatePyBullet
    UseTiny --> CreatePyBullet
    DefaultTiny --> CreatePyBullet
    
    RenderCall["env.render()"]
    CreatePyBullet --> RenderCall
    
    ReturnType{"Output type?"}
    RenderCall --> ReturnType
    
    ReturnNone["Returns None<br/>(updates GUI window)"]
    ReturnArray["Returns np.ndarray<br/>shape: (height, width, 3)<br/>dtype: uint8"]
    
    ReturnType -->|"human mode"| ReturnNone
    ReturnType -->|"rgb_array mode"| ReturnArray
```

**Sources:** [panda_gym/envs/panda_tasks.py:37-51](), [docs/usage/advanced_rendering.rst:9-11]()

## Camera Configuration

All panda-gym environments accept camera configuration parameters that control the viewpoint, resolution, and camera position. These parameters are specified during environment creation and remain fixed for the environment's lifetime.

### Camera Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `render_width` | int | 720 | Image width in pixels |
| `render_height` | int | 480 | Image height in pixels |
| `render_target_position` | np.ndarray | `[0., 0., 0.]` | Point the camera looks at (x, y, z) |
| `render_distance` | float | 1.4 | Distance from camera to target |
| `render_yaw` | float | 45 | Camera yaw angle in degrees |
| `render_pitch` | float | -30 | Camera pitch angle in degrees |
| `render_roll` | float | 0 | Camera roll angle in degrees |

### Environment Constructor Signatures

All environment classes in [panda_gym/envs/panda_tasks.py]() accept these parameters:

```python
class PandaReachEnv(RobotTaskEnv):
    def __init__(
        self,
        render_mode: str = "rgb_array",
        reward_type: str = "sparse",
        control_type: str = "ee",
        renderer: str = "Tiny",
        render_width: int = 720,
        render_height: int = 480,
        render_target_position: Optional[np.ndarray] = None,
        render_distance: float = 1.4,
        render_yaw: float = 45,
        render_pitch: float = -30,
        render_roll: float = 0,
    ) -> None:
        # ...
```

**Sources:** [panda_gym/envs/panda_tasks.py:187-214]()

### Camera Parameter Flow

```mermaid
flowchart LR
    UserCode["User Code:<br/>gym.make()"]
    
    EnvClass["Environment Class<br/>(e.g., PandaReachEnv)"]
    UserCode -->|"render_width,<br/>render_height,<br/>render_target_position,<br/>render_distance,<br/>render_yaw,<br/>render_pitch,<br/>render_roll"| EnvClass
    
    RobotTaskEnv["RobotTaskEnv.__init__()"]
    EnvClass -->|"passes camera<br/>parameters"| RobotTaskEnv
    
    PyBulletWrapper["PyBullet.place_visualizer()"]
    RobotTaskEnv -->|"render_target_position,<br/>render_distance,<br/>render_yaw,<br/>render_pitch"| PyBulletWrapper
    
    PyBulletRender["PyBullet.render()"]
    RobotTaskEnv -->|"render_width,<br/>render_height"| PyBulletRender
    
    Camera["PyBullet Camera State"]
    PyBulletWrapper --> Camera
    PyBulletRender --> Camera
    
    RGBOutput["RGB Array Output<br/>(height, width, 3)"]
    Camera --> RGBOutput
```

**Sources:** [panda_gym/envs/panda_tasks.py:54-64](), [test/pybullet_test.py:269-274]()

### Custom Viewpoint Example

To render from a custom viewpoint, specify the camera parameters when creating the environment:

```python
import gymnasium as gym
import panda_gym

env = gym.make(
    "PandaSlide-v3",
    render_mode="rgb_array",
    renderer="OpenGL",
    render_width=480,          # Square aspect ratio
    render_height=480,
    render_target_position=[0.2, 0, 0],  # Look at offset position
    render_distance=1.0,       # Closer to the scene
    render_yaw=90,             # View from the side
    render_pitch=-70,          # Look down from steep angle
    render_roll=0,
)

env.reset()
image = env.render()  # Returns array of shape (480, 480, 3)
env.close()
```

This configuration produces a top-down view of the scene, useful for observing planar tasks like Push and Slide.

**Sources:** [docs/usage/advanced_rendering.rst:50-76]()

## Parameter Organization by Class

```mermaid
classDiagram
    class PandaReachEnv {
        +__init__(render_mode, renderer, render_width, render_height, ...)
    }
    
    class PandaPushEnv {
        +__init__(render_mode, renderer, render_width, render_height, ...)
    }
    
    class PandaSlideEnv {
        +__init__(render_mode, renderer, render_width, render_height, ...)
    }
    
    class PandaPickAndPlaceEnv {
        +__init__(render_mode, renderer, render_width, render_height, ...)
    }
    
    class PandaStackEnv {
        +__init__(render_mode, renderer, render_width, render_height, ...)
    }
    
    class PandaFlipEnv {
        +__init__(render_mode, renderer, render_width, render_height, ...)
    }
    
    class RobotTaskEnv {
        +__init__(robot, task, render_width, render_height, ...)
        +render() ndarray or None
        -_render_callback()
    }
    
    class PyBullet {
        +__init__(render_mode, renderer)
        +place_visualizer(target, distance, yaw, pitch)
        +render(width, height) ndarray
    }
    
    PandaReachEnv --|> RobotTaskEnv : inherits
    PandaPushEnv --|> RobotTaskEnv : inherits
    PandaSlideEnv --|> RobotTaskEnv : inherits
    PandaPickAndPlaceEnv --|> RobotTaskEnv : inherits
    PandaStackEnv --|> RobotTaskEnv : inherits
    PandaFlipEnv --|> RobotTaskEnv : inherits
    
    RobotTaskEnv --> PyBullet : uses
    
    note for RobotTaskEnv "All rendering parameters<br/>flow through this base class"
    note for PyBullet "Wraps pybullet rendering<br/>Handles both OpenGL and Tiny"
```

**Sources:** [panda_gym/envs/panda_tasks.py:16-315]()

## Common Use Cases

### Video Recording

To record a video of environment episodes:

```python
import gymnasium as gym
import panda_gym

env = gym.make("PandaStack-v3", render_mode="rgb_array", renderer="OpenGL")
images = []

observation, info = env.reset()
images.append(env.render())

for _ in range(1000):
    action = env.action_space.sample()
    observation, reward, terminated, truncated, info = env.step(action)
    images.append(env.render())
    
    if terminated or truncated:
        observation, info = env.reset()
        images.append(env.render())

env.close()

# Save as animated PNG
from numpngw import write_apng
write_apng("recording.png", images, delay=40)  # 40ms = 25fps
```

**Sources:** [examples/rgb_rendering.py:1-24]()

### Interactive Debugging

For manual testing and debugging with visual feedback:

```python
import gymnasium as gym
import panda_gym

# Opens a GUI window
env = gym.make("PandaReach-v3", render_mode="human")

observation, info = env.reset()
for _ in range(1000):
    action = env.action_space.sample()
    observation, reward, terminated, truncated, info = env.step(action)
    # Window updates automatically
    
env.close()  # Closes the window
```

**Sources:** [examples/reach.py:1-16]()

### Headless Training with Periodic Visualization

For training on a server without display while generating occasional evaluation videos:

```python
import gymnasium as gym
import panda_gym

# Training environment: no rendering
train_env = gym.make("PandaPush-v3")  # No render_mode specified

# Evaluation environment: headless rendering
eval_env = gym.make(
    "PandaPush-v3", 
    render_mode="rgb_array",
    renderer="Tiny"  # Works without display server
)

# Train for many episodes
for episode in range(1000):
    obs, info = train_env.reset()
    # ... training loop ...
    
    # Periodically evaluate and record
    if episode % 100 == 0:
        obs, info = eval_env.reset()
        frames = [eval_env.render()]
        # ... evaluation loop collecting frames ...
        # Save frames to video

train_env.close()
eval_env.close()
```

### Custom Viewpoint for Top-Down Observation

For tasks that benefit from overhead views:

```python
import gymnasium as gym
import panda_gym

env = gym.make(
    "PandaPush-v3",
    render_mode="rgb_array",
    renderer="OpenGL",
    render_width=256,
    render_height=256,
    render_target_position=[0.0, 0.0, 0.0],
    render_distance=1.2,
    render_yaw=0,
    render_pitch=-90,  # Look straight down
    render_roll=0,
)

observation, info = env.reset()
top_down_view = env.render()  # Shape: (256, 256, 3)
```

**Sources:** [docs/usage/advanced_rendering.rst:50-76]()

## Rendering Parameter Summary Table

| Parameter | Accepted Values | Default | Applies To | Can Change? |
|-----------|----------------|---------|------------|-------------|
| `render_mode` | `"human"`, `"rgb_array"`, `None` | `"rgb_array"` | All modes | No (set at creation) |
| `renderer` | `"OpenGL"`, `"Tiny"` | `"Tiny"` | `rgb_array` only | No (set at creation) |
| `render_width` | int > 0 | 720 | `rgb_array` only | No (set at creation) |
| `render_height` | int > 0 | 480 | `rgb_array` only | No (set at creation) |
| `render_target_position` | [x, y, z] array | `[0., 0., 0.]` | All modes | No (set at creation) |
| `render_distance` | float > 0 | 1.4 | All modes | No (set at creation) |
| `render_yaw` | float (degrees) | 45 | All modes | No (set at creation) |
| `render_pitch` | float (degrees) | -30 | All modes | No (set at creation) |
| `render_roll` | float (degrees) | 0 | All modes | No (set at creation) |

**Sources:** [panda_gym/envs/panda_tasks.py:37-50](), [docs/usage/advanced_rendering.rst:42-48]()

---

# Page: Manual Control

# Manual Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/custom/custom_env.rst](docs/custom/custom_env.rst)
- [docs/usage/manual_control.rst](docs/usage/manual_control.rst)
- [docs/usage/save_restore_state.rst](docs/usage/save_restore_state.rst)

</details>



This page documents how to implement deterministic control policies that compute actions based on observations from panda-gym environments. Manual control allows you to programmatically control the robot without training a reinforcement learning agent, using simple algorithmic approaches like proportional controllers or state machines.

For basic environment interaction patterns (reset, step, render), see [Basic Interaction](#5.1). For advanced control strategies that require simulation rollbacks, see [State Management](#5.4).

## Purpose and Scope

Manual control in panda-gym refers to implementing deterministic policies that read the environment's observation dictionary and compute actions algorithmically. This is useful for:

- Testing environment behavior with known control strategies
- Creating baseline solutions for benchmarking RL agents
- Prototyping task-solving approaches before implementing RL training
- Educational demonstrations of robot control concepts

Unlike random sampling (`env.action_space.sample()`) or learned policies, manual control uses domain knowledge encoded directly in code to map observations to actions.

## Control Loop Architecture

The basic pattern for manual control follows the standard gymnasium API but replaces random or learned actions with computed ones based on the current observation.

```mermaid
graph TB
    Start["Start"]
    Reset["observation, info = env.reset()"]
    ExtractObs["Extract relevant observations:<br/>- current state<br/>- desired goal<br/>- achieved goal"]
    ComputeAction["Compute action = f(observation)<br/>using control logic"]
    Step["observation, reward, terminated,<br/>truncated, info = env.step(action)"]
    CheckDone{"terminated or<br/>truncated?"}
    ResetLoop["observation, info = env.reset()"]
    CheckContinue{"Continue<br/>episode?"}
    Close["env.close()"]
    End["End"]
    
    Start --> Reset
    Reset --> ExtractObs
    ExtractObs --> ComputeAction
    ComputeAction --> Step
    Step --> CheckDone
    CheckDone -->|No| CheckContinue
    CheckDone -->|Yes| ResetLoop
    ResetLoop --> ExtractObs
    CheckContinue -->|Yes| ExtractObs
    CheckContinue -->|No| Close
    Close --> End
```

**Sources:** [docs/usage/manual_control.rst:1-30]()

## Basic Manual Control Example

The simplest manual control strategy is a proportional controller that drives the robot toward a goal. Here's the canonical example for the Reach task:

```python
import gymnasium as gym
import panda_gym

env = gym.make("PandaReach-v3", render_mode="human")
observation, info = env.reset()

for _ in range(1000):
    current_position = observation["observation"][0:3]
    desired_position = observation["desired_goal"][0:3]
    action = 5.0 * (desired_position - current_position)
    observation, reward, terminated, truncated, info = env.step(action)

    if terminated or truncated:
        observation, info = env.reset()

env.close()
```

This implements a proportional controller with gain `5.0` that computes velocity commands toward the goal position.

**Sources:** [docs/usage/manual_control.rst:8-25]()

## Observation Dictionary Structure

All panda-gym environments return observations as dictionaries with a consistent structure. Understanding this structure is essential for extracting the right information for control.

```mermaid
graph TB
    subgraph "Observation Dictionary"
        ObsDict["observation: Dict"]
        
        ObsDict --> Obs["observation: np.ndarray<br/>Robot + object states"]
        ObsDict --> Achieved["achieved_goal: np.ndarray<br/>Current task achievement"]
        ObsDict --> Desired["desired_goal: np.ndarray<br/>Target for task"]
    end
    
    subgraph "Robot State Components"
        Obs --> EEPos["End-effector position (3D)"]
        Obs --> EEVel["End-effector velocity (3D)"]
        Obs --> GripperState["Gripper state<br/>(distance or joint angles)"]
        Obs --> ObjectStates["Object positions/orientations<br/>(task-dependent)"]
    end
    
    subgraph "Goal Structure"
        Desired --> GoalPos["Target position (3D)"]
        Desired --> GoalRot["Target rotation (4D quaternion)<br/>(task-dependent)"]
        
        Achieved --> AchPos["Current object position"]
        Achieved --> AchRot["Current object rotation<br/>(task-dependent)"]
    end
    
    subgraph "Control Computation"
        EEPos --> Error["error = desired_goal - current_state"]
        Desired --> Error
        Error --> Action["action = control_law(error)"]
    end
```

**Sources:** [docs/usage/manual_control.rst:17-19]()

## Observation Space Mapping by Control Type

The observation structure varies depending on whether the environment uses end-effector control or joint control.

| Control Type | Environment Suffix | Action Space | Observation Components |
|--------------|-------------------|--------------|------------------------|
| End-effector | `-v3` (default) | `(dx, dy, dz, gripper)` | `observation[0:3]`: ee position<br/>`observation[3:6]`: ee velocity<br/>`observation[6+]`: gripper & objects |
| Joint | `Joints-v3` | `(q1, q2, ..., q7, gripper)` | `observation[0:7]`: joint positions<br/>`observation[7:14]`: joint velocities<br/>`observation[14+]`: gripper & objects |

For end-effector control, actions are interpreted as velocities in Cartesian space. For joint control, actions are interpreted as target joint positions.

**Sources:** See page [4.2](#4.2) for detailed Panda robot control modes.

## Control Law Patterns

Different tasks require different control strategies. Here are common patterns:

### Proportional Control

The most common strategy: action is proportional to error.

```python
# Position-based proportional control
current_position = observation["observation"][0:3]
desired_position = observation["desired_goal"][0:3]
position_error = desired_position - current_position
action = gain * position_error  # gain typically in range [1.0, 10.0]
```

### Proportional with Gripper Control

For tasks requiring grasping, combine position control with gripper commands.

```python
# Proportional control + gripper state
ee_position = observation["observation"][0:3]
target_position = observation["desired_goal"][0:3]
position_error = target_position - ee_position

# First 3 dimensions: end-effector velocity
action = np.zeros(4)
action[0:3] = 5.0 * position_error

# 4th dimension: gripper command (-1 = close, 1 = open)
action[3] = -1.0  # close gripper
```

### State Machine Control

Complex tasks may require switching between control modes based on the current state.

```mermaid
stateDiagram-v2
    [*] --> ApproachObject
    ApproachObject --> CloseGripper: distance < threshold
    CloseGripper --> LiftObject: gripper closed
    LiftObject --> MoveToGoal: object lifted
    MoveToGoal --> OpenGripper: at goal position
    OpenGripper --> [*]: object released
    
    note right of ApproachObject
        action = k * (object_pos - ee_pos)
        gripper = 1.0 (open)
    end note
    
    note right of CloseGripper
        action[0:3] = 0 (stationary)
        action[3] = -1.0 (close)
    end note
    
    note right of LiftObject
        action[0:2] = 0
        action[2] = lift_speed
        gripper = -1.0 (closed)
    end note
    
    note right of MoveToGoal
        action[0:3] = k * (goal - ee_pos)
        gripper = -1.0 (closed)
    end note
```

**Sources:** [docs/usage/manual_control.rst:17-20]()

## Task-Specific Control Considerations

Different tasks have different observation and goal structures:

### Reach Task

- **Goal**: Position only (3D)
- **Gripper**: Blocked (actions ignored)
- **Strategy**: Simple proportional control on position error

```python
# PandaReach-v3
current_position = observation["observation"][0:3]
desired_position = observation["desired_goal"][0:3]
action = 5.0 * (desired_position - current_position)
```

### Push/Slide Tasks

- **Goal**: Object position (3D)
- **Gripper**: Blocked
- **Strategy**: First move to object, then push toward goal
- **Key difference**: `desired_goal` refers to object target, not end-effector target

```python
# PandaPush-v3 or PandaSlide-v3
ee_position = observation["observation"][0:3]
object_position = observation["achieved_goal"][0:3]  # current object position
target_position = observation["desired_goal"][0:3]   # target object position

# Compute direction to push
push_direction = target_position - object_position
# Move end-effector to object with offset
action = 5.0 * ((object_position + push_offset) - ee_position)
```

### PickAndPlace/Stack/Flip Tasks

- **Goal**: Object position (and rotation for Flip)
- **Gripper**: Free (must be controlled)
- **Strategy**: State machine with approach → grasp → transport → release

```python
# PandaPickAndPlace-v3 (conceptual)
ee_pos = observation["observation"][0:3]
object_pos = observation["achieved_goal"][0:3]
target_pos = observation["desired_goal"][0:3]

action = np.zeros(4)

if not object_grasped:
    # Approach and grasp
    action[0:3] = 5.0 * (object_pos - ee_pos)
    action[3] = -1.0 if distance < threshold else 1.0
else:
    # Transport to goal
    action[0:3] = 5.0 * (target_pos - ee_pos)
    action[3] = -1.0  # keep closed
```

**Sources:** See pages [4.3.1](#4.3.1) through [4.3.6](#4.3.6) for detailed task specifications.

## Action Space Bounds and Clipping

All panda-gym environments have bounded action spaces. Actions outside these bounds are automatically clipped.

| Control Type | Action Dimension | Bounds | Interpretation |
|--------------|------------------|--------|----------------|
| End-effector | 0, 1, 2 (x, y, z) | `[-1, 1]` | Velocity commands (scaled internally) |
| End-effector | 3 (gripper) | `[-1, 1]` | -1 = close, 1 = open |
| Joint | 0-6 (joints) | `[-1, 1]` | Target joint positions (normalized) |
| Joint | 7 (gripper) | `[-1, 1]` | -1 = close, 1 = open |

When implementing manual control:

```python
# Good: let environment handle clipping
action = 10.0 * position_error  # may exceed [-1, 1]
# Environment automatically clips to valid range

# Also valid: explicit clipping
action = np.clip(5.0 * position_error, -1.0, 1.0)
```

High gains in proportional controllers often result in actions that exceed bounds, which is acceptable since clipping provides saturation behavior.

**Sources:** See page [4.2](#4.2) for Panda robot action space details.

## Debugging Manual Control

Common issues when implementing manual control:

### Observation Indexing Errors

Different tasks have different observation dimensions. Always check the observation space:

```python
env = gym.make("PandaPush-v3")
print(env.observation_space)
# Dict('observation': Box(shape=(25,)), 'achieved_goal': Box(shape=(3,)), ...)
```

### Control Gain Tuning

If the robot oscillates or moves too slowly:

```python
# Too high: oscillation, instability
action = 100.0 * position_error  # likely to cause oscillation

# Too low: slow convergence
action = 0.1 * position_error    # may not reach goal in episode

# Typical range: 1.0 to 10.0
action = 5.0 * position_error    # reasonable starting point
```

### Goal vs. Achieved Goal Confusion

```python
# WRONG: for Push task, this moves ee to target, not object
action = 5.0 * (observation["desired_goal"] - observation["observation"][0:3])

# CORRECT: compute where to push object
object_pos = observation["achieved_goal"][0:3]
target_pos = observation["desired_goal"][0:3]
# Then compute ee action based on pushing strategy
```

## Performance Considerations

Manual control performance is typically measured by success rate over multiple episodes:

```python
import gymnasium as gym
import panda_gym

env = gym.make("PandaReach-v3")
num_episodes = 100
successes = 0

for episode in range(num_episodes):
    observation, info = env.reset()
    
    for step in range(50):  # max episode length
        current_position = observation["observation"][0:3]
        desired_position = observation["desired_goal"][0:3]
        action = 5.0 * (desired_position - current_position)
        observation, reward, terminated, truncated, info = env.step(action)
        
        if terminated or truncated:
            if info.get("is_success", False):
                successes += 1
            break

print(f"Success rate: {successes / num_episodes * 100:.1f}%")
env.close()
```

A well-tuned proportional controller typically achieves:
- **Reach**: >95% success rate
- **Push/Slide**: 60-80% success rate
- **PickAndPlace**: 40-70% success rate (requires state machine)
- **Stack**: <30% success rate (highly sensitive)

**Sources:** [docs/usage/manual_control.rst:16-24]()

## Integration with State Management

For more sophisticated control strategies, manual control can be combined with state saving and restoration to implement lookahead search or model predictive control. See [State Management](#5.4) for details on using `save_state()` and `restore_state()`.

**Sources:** [docs/usage/save_restore_state.rst:1-41]()

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/custom/custom_env.rst](docs/custom/custom_env.rst)
- [docs/index.rst](docs/index.rst)
- [docs/usage/manual_control.rst](docs/usage/manual_control.rst)
- [docs/usage/save_restore_state.rst](docs/usage/save_restore_state.rst)
- [panda_gym/__init__.py](panda_gym/__init__.py)
- [test/envs_test.py](test/envs_test.py)
- [test/save_and_restore_test.py](test/save_and_restore_test.py)

</details>



This page documents the state saving and restoration functionality in panda-gym environments, which allows saving and restoring the complete simulation state. This capability enables advanced control strategies such as lookahead search, tree search algorithms, and what-if analysis.

For basic environment interaction (reset, step, render), see [Basic Interaction](#5.1). For deterministic control policies without state manipulation, see [Manual Control](#5.3).

## Overview

The state management system provides the ability to:
- Save a complete snapshot of the simulation state at any point
- Restore the simulation to a previously saved state
- Remove saved states to free memory

This functionality is particularly useful for:
- **Lookahead search**: Evaluate multiple action sequences from the same starting state
- **Tree search algorithms**: Explore decision trees by branching from saved states
- **Debugging and analysis**: Replay specific scenarios deterministically

The state management methods are exposed through the unwrapped environment and directly interact with PyBullet's state saving mechanism.

Sources: [docs/usage/save_restore_state.rst:1-6](), [test/save_and_restore_test.py:9-28]()

## State Management API

The state management system consists of three methods available on the unwrapped environment:

| Method | Parameters | Return Type | Purpose |
|--------|-----------|-------------|---------|
| `save_state()` | None | `int` | Saves current simulation state, returns state ID |
| `restore_state(state_id)` | `state_id: int` | None | Restores simulation to saved state |
| `remove_state(state_id)` | `state_id: int` | None | Removes saved state from memory |

### Method Details

#### `save_state()`

Captures the complete current state of the simulation, including:
- Robot joint positions and velocities
- Object positions and velocities
- Goal positions
- Gripper state
- Physics simulation state

Returns a unique integer state ID that can be used to restore or remove the state later.

```python
state_id = env.unwrapped.save_state()
```

#### `restore_state(state_id)`

Restores the simulation to a previously saved state. After restoration:
- All positions and velocities return to their saved values
- The same action will produce deterministic results
- The observation will match what it was at save time

```python
env.unwrapped.restore_state(state_id)
```

#### `remove_state(state_id)`

Removes a saved state from memory. This is important for memory management when performing many state saves. Attempting to restore a removed state raises a `pybullet.error`.

```python
env.unwrapped.remove_state(state_id)
```

Sources: [test/save_and_restore_test.py:9-36](), [docs/usage/save_restore_state.rst:8-41]()

## State Management Workflow

The following diagram illustrates the typical workflow for state management operations:

```mermaid
sequenceDiagram
    participant User
    participant Env as "env.unwrapped"
    participant PyBullet
    
    User->>Env: reset()
    Env->>PyBullet: Reset simulation
    
    User->>Env: step(action1)
    Note over Env,PyBullet: Simulation advances
    
    User->>Env: save_state()
    Env->>PyBullet: saveState()
    PyBullet-->>Env: state_id
    Env-->>User: state_id
    
    User->>Env: step(action2)
    Note over Env,PyBullet: Simulation continues
    
    User->>Env: step(action3)
    Note over Env,PyBullet: Simulation continues
    
    User->>Env: restore_state(state_id)
    Env->>PyBullet: restoreState(state_id)
    Note over Env,PyBullet: Back to saved point
    
    User->>Env: step(action2)
    Note over Env,PyBullet: Deterministic replay
    
    User->>Env: remove_state(state_id)
    Env->>PyBullet: removeState(state_id)
    Note over PyBullet: Memory freed
```

Sources: [test/save_and_restore_test.py:9-28](), [docs/usage/save_restore_state.rst:8-41]()

## Usage Patterns

### Greedy Random Search

A common pattern is to evaluate multiple random actions and select the one with the best immediate reward:

```python
import gymnasium as gym
import numpy as np
import panda_gym

env = gym.make("PandaReachDense-v3")
observation, _ = env.reset()

for _ in range(1000):
    state_id = env.unwrapped.save_state()
    
    # Evaluate 5 random actions
    best_reward = -np.inf
    best_action = None
    for _ in range(5):
        env.unwrapped.restore_state(state_id)
        action = env.action_space.sample()
        observation, reward, _, _, _ = env.step(action)
        if reward > best_reward:
            best_reward = reward
            best_action = action
    
    # Execute the best action
    env.unwrapped.restore_state(state_id)
    env.unwrapped.remove_state(state_id)
    observation, reward, terminated, truncated, info = env.step(best_action)
    
    if terminated or truncated:
        observation, info = env.reset()

env.close()
```

This example demonstrates:
1. Saving state before exploration
2. Restoring state multiple times for action evaluation
3. Removing state after it's no longer needed
4. Executing the selected action from the original state

Sources: [docs/usage/save_restore_state.rst:8-41]()

### Deterministic Replay

State management enables deterministic replay of action sequences:

```python
env = gym.make("PandaReach-v3")
env.reset()

# Save initial state
state_id = env.unwrapped.save_state()

# Execute action
action = env.action_space.sample()
observation1, _, _, _, _ = env.step(action)

# Restore and replay
env.reset()
env.unwrapped.restore_state(state_id)
observation2, _, _, _, _ = env.step(action)

# observations are identical
assert np.all(observation1["achieved_goal"] == observation2["achieved_goal"])
assert np.all(observation1["observation"] == observation2["observation"])
assert np.all(observation1["desired_goal"] == observation2["desired_goal"])
```

This pattern is useful for:
- Testing and debugging
- Comparing different action strategies
- Implementing planning algorithms

Sources: [test/save_and_restore_test.py:9-28]()

## Implementation Details

### PyBullet State Mechanism

The state management system directly wraps PyBullet's state saving functionality:

```mermaid
graph TB
    subgraph "panda-gym Layer"
        SaveState["env.unwrapped.save_state()"]
        RestoreState["env.unwrapped.restore_state(state_id)"]
        RemoveState["env.unwrapped.remove_state(state_id)"]
    end
    
    subgraph "PyBullet Layer"
        PBSave["pybullet.saveState()"]
        PBRestore["pybullet.restoreState(stateId)"]
        PBRemove["pybullet.removeState(stateId)"]
    end
    
    subgraph "Simulation State"
        Joints["Joint Positions & Velocities"]
        Objects["Object Positions & Velocities"]
        Goals["Goal Positions"]
        Physics["Physics State"]
    end
    
    SaveState --> PBSave
    RestoreState --> PBRestore
    RemoveState --> PBRemove
    
    PBSave -.->|"captures"| Joints
    PBSave -.->|"captures"| Objects
    PBSave -.->|"captures"| Goals
    PBSave -.->|"captures"| Physics
    
    PBRestore -.->|"restores"| Joints
    PBRestore -.->|"restores"| Objects
    PBRestore -.->|"restores"| Goals
    PBRestore -.->|"restores"| Physics
```

### State Completeness

Each saved state includes:

| Component | Description |
|-----------|-------------|
| Robot state | Joint angles, velocities, gripper position |
| Object state | Position, orientation, linear and angular velocities |
| Task state | Goal positions, target configurations |
| Physics state | Contact points, constraint states |

This ensures that restoration produces an exact replica of the simulation at the save point.

Sources: [test/save_and_restore_test.py:9-28](), [panda_gym/__init__.py:10-24]()

## Memory Management Considerations

### State Storage

Each saved state consumes memory proportional to the complexity of the simulation. For environments with multiple objects, this can be significant.

```mermaid
graph LR
    subgraph "Memory Impact"
        Simple["Simple Task<br/>(e.g., Reach)<br/>Low memory per state"]
        Medium["Medium Task<br/>(e.g., Push, PickAndPlace)<br/>Medium memory per state"]
        Complex["Complex Task<br/>(e.g., Stack)<br/>High memory per state"]
    end
    
    subgraph "Best Practices"
        Remove["Remove states after use"]
        Limit["Limit concurrent saves"]
        Cleanup["Cleanup on episode end"]
    end
    
    Simple -.->|"fewer objects"| Remove
    Medium -.->|"more objects"| Limit
    Complex -.->|"multiple objects"| Cleanup
```

### Best Practices

1. **Remove unused states**: Call `remove_state()` when a state is no longer needed
2. **Limit concurrent states**: Avoid accumulating many saved states
3. **Episode cleanup**: Consider tracking and removing all states at episode boundaries

Example of proper cleanup:

```python
saved_states = []

for _ in range(episode_steps):
    state_id = env.unwrapped.save_state()
    saved_states.append(state_id)
    
    # ... perform lookahead search ...
    
    # Clean up old states periodically
    if len(saved_states) > 10:
        old_state = saved_states.pop(0)
        env.unwrapped.remove_state(old_state)

# Final cleanup
for state_id in saved_states:
    env.unwrapped.remove_state(state_id)
```

Sources: [test/save_and_restore_test.py:30-36](), [docs/usage/save_restore_state.rst:33]()

## Error Handling

### Invalid State ID

Attempting to restore or remove a non-existent state raises a `pybullet.error`:

```python
import pybullet
import pytest

env = gym.make("PandaReach-v3")
env.reset()
state_id = env.unwrapped.save_state()
env.unwrapped.remove_state(state_id)

# This will raise pybullet.error
with pytest.raises(pybullet.error):
    env.unwrapped.restore_state(state_id)
```

### Common Errors

| Error | Cause | Solution |
|-------|-------|----------|
| `pybullet.error` on restore | State ID doesn't exist or was removed | Verify state_id is valid before restoring |
| `pybullet.error` on remove | State ID doesn't exist | Check if state was already removed |
| Memory issues | Too many saved states | Implement cleanup strategy |

Sources: [test/save_and_restore_test.py:30-36]()

## Integration with Environment Lifecycle

### Relationship to reset()

State saving is independent of `reset()`:
- Saved states persist across `reset()` calls
- Can restore to pre-reset state after calling `reset()`
- States are only cleared when explicitly removed or when the environment is closed

```mermaid
graph TB
    Reset1["reset() - Episode 1"]
    Save1["save_state() -> state_id"]
    Steps1["step() multiple times"]
    Reset2["reset() - Episode 2"]
    Steps2["step() multiple times"]
    Restore["restore_state(state_id)"]
    StateValid["State still valid<br/>from Episode 1"]
    
    Reset1 --> Save1
    Save1 --> Steps1
    Steps1 --> Reset2
    Reset2 --> Steps2
    Steps2 --> Restore
    Restore --> StateValid
```

### Interaction with Unwrapped Access

State management requires accessing the unwrapped environment:

```python
# Correct
env = gym.make("PandaReach-v3")
state_id = env.unwrapped.save_state()

# Incorrect - wrapper doesn't expose these methods
# state_id = env.save_state()  # AttributeError
```

The unwrapped environment provides direct access to the underlying `RobotTaskEnv` implementation where state management is implemented.

Sources: [test/save_and_restore_test.py:10-27](), [test/envs_test.py:8-18]()

## Use Cases

### Lookahead Planning

State management enables efficient lookahead planning where multiple future trajectories are explored:

```mermaid
graph TD
    S0["Current State<br/>save_state()"]
    
    S0 -->|"action A"| S1A["Evaluate<br/>reward_A"]
    S0 -->|"action B"| S1B["Evaluate<br/>reward_B"]
    S0 -->|"action C"| S1C["Evaluate<br/>reward_C"]
    
    S1A -.->|"restore"| S0
    S1B -.->|"restore"| S0
    S1C -.->|"restore"| S0
    
    S0 -->|"best action"| Execute["Execute Best"]
    Execute --> Next["Continue to<br/>Next State"]
```

### Monte Carlo Tree Search (MCTS)

State saving enables MCTS implementation by allowing efficient tree exploration:

1. Save state at tree nodes
2. Explore child nodes through simulation
3. Restore to parent nodes for backpropagation
4. Remove states of pruned branches

### Model-Predictive Control (MPC)

MPC algorithms can use state management to:
1. Save current state
2. Simulate multiple control sequences
3. Select optimal sequence
4. Restore and execute first action
5. Repeat at next timestep

Sources: [docs/usage/save_restore_state.rst:6]()

## Testing

The test suite verifies state management functionality:

| Test | Purpose | Location |
|------|---------|----------|
| `test_save_and_restore_state` | Verifies deterministic restoration | [test/save_and_restore_test.py:9-28]() |
| `test_remove_state` | Verifies proper cleanup and error handling | [test/save_and_restore_test.py:30-36]() |

The tests ensure:
- Restored observations exactly match original observations
- Removed states cannot be restored
- State management works across all environment variants

Sources: [test/save_and_restore_test.py:9-36]()

---

# Page: Training with Reinforcement Learning

# Training with Reinforcement Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/custom/custom_task.rst](docs/custom/custom_task.rst)
- [docs/usage/train_with_sb3.rst](docs/usage/train_with_sb3.rst)
- [examples/PickAndPlace.ipynb](examples/PickAndPlace.ipynb)
- [examples/train_push.py](examples/train_push.py)

</details>



## Purpose and Scope

This page provides an overview of training reinforcement learning agents on panda-gym environments. It covers the design principles that make panda-gym suitable for RL, the goal-conditioned environment structure, and the general training workflow. For specific integration details, see [Stable-Baselines3 Integration](#6.1), [RL Baselines3 Zoo](#6.2), and [Training Examples](#6.3). For basic environment interaction without RL training, see [Basic Interaction](#5.1).

**Sources:** [README.md:65-67](), [docs/usage/train_with_sb3.rst:1-10]()

## Goal-Conditioned Design

panda-gym environments implement a goal-conditioned design that makes them particularly suited for reinforcement learning with techniques like Hindsight Experience Replay (HER). This design separates the observation into three distinct components:

| Component | Type | Description |
|-----------|------|-------------|
| `observation` | `dict` | Contains robot state and task-specific observations |
| `achieved_goal` | `np.ndarray` | The goal currently achieved by the agent |
| `desired_goal` | `np.ndarray` | The goal the agent should achieve |

The environment's `step()` method returns observations as a dictionary with these three keys, enabling goal-conditioned RL algorithms to work directly without modification.

### Observation Structure Diagram

```mermaid
graph TB
    subgraph "Environment Step Return"
        OBS["obs: dict"]
        REWARD["reward: float"]
        TERM["terminated: bool"]
        TRUNC["truncated: bool"]
        INFO["info: dict"]
    end
    
    subgraph "Observation Dictionary Structure"
        OBS_DICT["observation: np.ndarray<br/>(robot state + task observations)"]
        ACH_GOAL["achieved_goal: np.ndarray<br/>(current goal state)"]
        DES_GOAL["desired_goal: np.ndarray<br/>(target goal state)"]
    end
    
    subgraph "Task Methods"
        GET_OBS["Task.get_obs()"]
        GET_ACH["Task.get_achieved_goal()"]
        COMPUTE_REW["Task.compute_reward(achieved_goal, desired_goal)"]
        IS_SUCCESS["Task.is_success(achieved_goal, desired_goal)"]
    end
    
    OBS --> OBS_DICT
    OBS --> ACH_GOAL
    OBS --> DES_GOAL
    
    GET_OBS --> OBS_DICT
    GET_ACH --> ACH_GOAL
    GET_ACH --> COMPUTE_REW
    COMPUTE_REW --> REWARD
    IS_SUCCESS --> INFO
    
    DES_GOAL -.->|"sampled in Task.reset()"| GET_ACH
```

**Sources:** [docs/custom/custom_task.rst:14-20](), [examples/train_push.py:4-12]()

## Sparse vs Dense Rewards

Each environment variant is available with two reward types:

- **Sparse rewards**: Return `1.0` when the task succeeds, `0.0` otherwise. Corresponds to `Task.is_success()` cast to float.
- **Dense rewards**: Typically use negative distance to goal, providing continuous reward signal.

Sparse reward environments require techniques like HER to train effectively, as successful episodes are rare during initial exploration. Dense reward environments can be trained with standard off-policy algorithms but may be less sample-efficient for complex tasks.

Environment naming convention: 
- Sparse: `PandaPush-v3` (default)
- Dense: `PandaPushDense-v3`

**Sources:** [docs/custom/custom_task.rst:60-62](), [docs/usage/train_with_sb3.rst:19-29]()

## Training Workflow Overview

```mermaid
graph TB
    subgraph "RL Training Loop"
        MAKE["gym.make('PandaPush-v3')"]
        MODEL["RL Algorithm<br/>(DDPG, SAC, TQC, TD3)"]
        POLICY["MultiInputPolicy<br/>(handles dict observations)"]
        BUFFER["HerReplayBuffer<br/>(for sparse rewards)"]
    end
    
    subgraph "panda-gym Environment"
        ENV["RobotTaskEnv"]
        ROBOT["Panda Robot"]
        TASK["Task (Push, Reach, etc.)"]
    end
    
    subgraph "Training Data Flow"
        ACTION["action: np.ndarray"]
        OBS_OUT["obs: dict<br/>{observation, achieved_goal, desired_goal}"]
        REWARD_OUT["reward: float"]
    end
    
    subgraph "Key Components"
        HER["Hindsight Experience Replay<br/>Relabels failed transitions<br/>with achieved goals"]
        GOAL_COND["Goal-Conditioned Policy<br/>π(s, g) → a"]
    end
    
    MAKE --> ENV
    ENV --> ROBOT
    ENV --> TASK
    
    MODEL --> POLICY
    MODEL --> BUFFER
    BUFFER --> HER
    
    POLICY --> ACTION
    ACTION --> ENV
    ENV --> OBS_OUT
    ENV --> REWARD_OUT
    
    OBS_OUT --> POLICY
    OBS_OUT --> BUFFER
    REWARD_OUT --> BUFFER
    
    HER -.->|"enables sparse reward learning"| TASK
    POLICY --> GOAL_COND
    OBS_OUT -.->|"achieved_goal, desired_goal"| GOAL_COND
```

**Sources:** [examples/train_push.py:1-13](), [docs/usage/train_with_sb3.rst:16-33]()

## Reinforcement Learning Frameworks

### Primary Framework: stable-baselines3

panda-gym environments are designed to work with [stable-baselines3](https://stable-baselines3.readthedocs.io/) (SB3), a popular RL library built on PyTorch. SB3 provides:

- **Algorithms**: DDPG, SAC, TD3, TQC (all compatible with continuous action spaces)
- **MultiInputPolicy**: Handles dictionary observation spaces natively
- **HerReplayBuffer**: Implements Hindsight Experience Replay for goal-conditioned environments
- **Training utilities**: Callbacks, logging, model saving/loading

**Important Version Compatibility Note:**

⚠️ As of the current version, SB3 is **not compatible with panda-gym v3**. To use SB3 with panda-gym, you must use `panda-gym==2.0.0`. See [SB3 PR#780](https://github.com/DLR-RM/stable-baselines3/pull/780) for progress on gymnasium compatibility.

### Extended Framework: RL Baselines3 Zoo

The RL Baselines3 Zoo provides a higher-level training framework built on top of SB3, offering:

- Pre-configured hyperparameters for various environments
- Training scripts with experiment management
- Evaluation and plotting utilities
- Video recording capabilities

⚠️ The current version of RL Baselines3 Zoo provides hyperparameters for panda-gym v1 only. Users must manually configure hyperparameters in `hyperparameters/<ALGO>.yml` for newer versions.

**Sources:** [docs/usage/train_with_sb3.rst:6-43](), [README.md:65-67]()

## Training Components Mapping

The following table maps high-level RL concepts to specific code entities in the panda-gym + SB3 ecosystem:

| Concept | Code Entity | Location | Purpose |
|---------|-------------|----------|---------|
| Environment Creation | `gym.make("PandaPush-v3")` | gymnasium registry | Instantiates environment |
| Policy Network | `MultiInputPolicy` | stable_baselines3 | Handles dict observations |
| RL Algorithm | `DDPG`, `SAC`, `TQC`, `TD3` | stable_baselines3 | Off-policy algorithms |
| Experience Replay | `HerReplayBuffer` | stable_baselines3 | HER implementation |
| Observation Dict | `{"observation": ..., "achieved_goal": ..., "desired_goal": ...}` | Task methods | Goal-conditioned obs |
| Reward Function | `Task.compute_reward(achieved_goal, desired_goal, info)` | [panda_gym/envs/core.py]() | Task-specific rewards |
| Success Metric | `Task.is_success(achieved_goal, desired_goal, info)` | [panda_gym/envs/core.py]() | Binary success check |
| Goal Sampling | `Task.reset()` sets `self.goal` | Task implementations | Random goal generation |

**Sources:** [examples/train_push.py:3-11](), [docs/custom/custom_task.rst:14-62]()

## Algorithm Selection

Different tasks benefit from different RL algorithms:

### Recommended Algorithms

| Task Complexity | Algorithms | Notes |
|----------------|------------|-------|
| Simple (Reach, Push, Slide) | DDPG, TD3 | Efficient for simpler tasks |
| Medium (PickAndPlace, Flip) | SAC, TQC | Better exploration |
| Complex (Stack) | TQC, SAC | Requires sophisticated exploration |

All algorithms should be paired with `HerReplayBuffer` when using sparse rewards. For dense rewards, standard replay buffers may suffice.

### Training Configuration

Basic training configuration requires:

1. **Policy**: Always use `MultiInputPolicy` for dict observations
2. **Replay Buffer**: Use `HerReplayBuffer` for sparse rewards
3. **Timesteps**: Typical ranges:
   - Simple tasks: 30,000 - 100,000 steps
   - Complex tasks: 500,000 - 1,000,000 steps
4. **Verbosity**: Set `verbose=1` for training progress output

**Sources:** [docs/usage/train_with_sb3.rst:19-58](), [examples/train_push.py:10-12]()

## Goal-Conditioned RL and HER

### Why Hindsight Experience Replay?

With sparse rewards, random exploration rarely achieves the goal initially, making the agent receive almost all zero rewards. HER solves this by:

1. Collecting experience with the original goal (mostly failures)
2. Replaying transitions by replacing the desired goal with the achieved goal
3. Treating "failures" as successes for different goals
4. Learning value functions that generalize across goals

```mermaid
graph LR
    subgraph "Original Transition"
        S1["State: s"]
        A1["Action: a"]
        S2["Next State: s'"]
        G1["Desired Goal: g_desired"]
        R1["Reward: 0<br/>(failed to reach g_desired)"]
    end
    
    subgraph "HER Replayed Transition"
        S1_H["State: s"]
        A1_H["Action: a"]
        S2_H["Next State: s'"]
        G2["Desired Goal: g_achieved<br/>(from original achieved_goal)"]
        R2["Reward: 1<br/>(successfully reached g_achieved)"]
    end
    
    S1 --> A1
    A1 --> S2
    S2 --> G1
    G1 --> R1
    
    S1_H --> A1_H
    A1_H --> S2_H
    S2_H --> G2
    G2 --> R2
    
    R1 -.->|"HER relabeling"| R2
```

The `HerReplayBuffer` from stable-baselines3 implements this automatically when used with panda-gym's goal-conditioned observation structure.

**Sources:** [examples/train_push.py:4](), [docs/usage/train_with_sb3.rst:9-10]()

## Control Types and Training

Each task is available with two control modes, which affect action space and training difficulty:

| Control Type | Action Space Dimension | Description | Training Difficulty |
|--------------|----------------------|-------------|---------------------|
| End-effector (`ee`) | 4 (3 position + 1 gripper) | Cartesian space control | Easier (default) |
| Joint-level (`joints`) | 8 (7 joints + 1 gripper) | Joint angle control | Harder, more DoF |

Environment naming:
- End-effector: `PandaPush-v3` (default)
- Joint-level: `PandaPushJoints-v3`

The end-effector control mode is recommended for initial training as it reduces the action space dimensionality and leverages the robot's inverse kinematics.

**Sources:** [README.md:54-63]()

## Next Steps

For detailed information on specific aspects of training:

- **[Stable-Baselines3 Integration](#6.1)**: Detailed SB3 setup, API usage, and configuration options
- **[RL Baselines3 Zoo](#6.2)**: Using the Zoo framework for automated training and evaluation
- **[Training Examples](#6.3)**: Complete, runnable training scripts with explanations

For environment customization that affects training:
- **[Creating Custom Tasks](#7.1)**: Define custom reward functions and success criteria
- **[Environment Variants](#4.1)**: Understanding the 24 built-in environment variants

**Sources:** [docs/usage/train_with_sb3.rst:1-67](), [README.md:1-83]()

---

# Page: Stable-Baselines3 Integration

# Stable-Baselines3 Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/custom/custom_task.rst](docs/custom/custom_task.rst)
- [docs/usage/train_with_sb3.rst](docs/usage/train_with_sb3.rst)
- [examples/train_push.py](examples/train_push.py)

</details>



## Purpose and Scope

This page documents how to use [Stable-Baselines3 (SB3)](https://stable-baselines3.readthedocs.io/) to train reinforcement learning agents on panda-gym environments. It covers the goal-conditioned observation structure, policy requirements, Hindsight Experience Replay integration, and version compatibility considerations.

For advanced training workflows using hyperparameter management and evaluation tools, see [RL Baselines3 Zoo](#6.2). For complete training scripts, see [Training Examples](#6.3).

---

## Version Compatibility

**Important**: As of the current release, Stable-Baselines3 is not fully compatible with panda-gym v3 due to the transition from OpenAI Gym to Gymnasium. The compatibility fix is tracked in [SB3 PR#780](https://github.com/DLR-RM/stable-baselines3/pull/780).

**Workaround**: To use SB3 with panda-gym, install version 2.0.0:
```bash
pip install panda-gym==2.0.0
```

This limitation affects:
- Direct SB3 usage (algorithms like DDPG, SAC, TD3, TQC)
- RL Baselines3 Zoo workflows
- Example scripts in [examples/train_push.py:1-13]()

The following documentation describes the integration patterns that will work once compatibility is restored.

**Sources**: [docs/usage/train_with_sb3.rst:6-7](), [examples/train_push.py:1-2]()

---

## Goal-Conditioned Observation Structure

Panda-gym environments use a **goal-conditioned** design that structures observations as dictionaries with three keys: `observation`, `achieved_goal`, and `desired_goal`. This design pattern is fundamental to how panda-gym integrates with SB3.

### Observation Dictionary Structure

```mermaid
graph LR
    subgraph "panda-gym Environment"
        STEP["step() / reset()"]
    end
    
    subgraph "Observation Dict"
        OBS["observation<br/>Current state<br/>(robot + objects)"]
        ACHIEVED["achieved_goal<br/>What was achieved<br/>(e.g., object position)"]
        DESIRED["desired_goal<br/>Target to reach<br/>(sampled goal)"]
    end
    
    subgraph "SB3 Components"
        POLICY["MultiInputPolicy<br/>Handles dict inputs"]
        BUFFER["HerReplayBuffer<br/>(optional)<br/>Relabels goals"]
    end
    
    STEP --> OBS
    STEP --> ACHIEVED
    STEP --> DESIRED
    
    OBS --> POLICY
    ACHIEVED --> POLICY
    DESIRED --> POLICY
    
    ACHIEVED --> BUFFER
    DESIRED --> BUFFER
    
    style OBS fill:#f9f9f9
    style ACHIEVED fill:#f9f9f9
    style DESIRED fill:#f9f9f9
```

**Observation Components**:

| Key | Purpose | Example Content | Source |
|-----|---------|----------------|--------|
| `observation` | Complete state including robot and objects | Joint angles, gripper state, object positions/velocities | Robot `get_obs()` + Task `get_obs()` |
| `achieved_goal` | What the agent actually achieved | Current end-effector position, current object position | Task `get_achieved_goal()` |
| `desired_goal` | Target the agent should reach | Sampled target position, target object configuration | Task goal (set in `reset()`) |

Each task implements these methods:
- `get_obs()` - Returns task-specific observations [docs/custom/custom_task.rst:44-47]()
- `get_achieved_goal()` - Returns what was achieved [docs/custom/custom_task.rst:49-52]()
- Goal sampling in `reset()` [docs/custom/custom_task.rst:38-42]()

**Sources**: [docs/custom/custom_task.rst:44-52]()

---

## MultiInputPolicy Requirement

Because panda-gym environments return dictionary observations, you **must** use `MultiInputPolicy` when creating SB3 models. Standard policies like `MlpPolicy` expect flat vectors and will fail.

### Policy Selection

```python
from stable_baselines3 import DDPG
import gymnasium as gym
import panda_gym

env = gym.make("PandaReach-v2")

# CORRECT: Use MultiInputPolicy for dict observations
model = DDPG(policy="MultiInputPolicy", env=env)

# INCORRECT: MlpPolicy will fail
# model = DDPG(policy="MlpPolicy", env=env)  # Error!
```

The `MultiInputPolicy` architecture processes each dictionary component through separate network layers before combining them.

```mermaid
graph TB
    subgraph "Input Layer"
        OBS_IN["observation input"]
        ACH_IN["achieved_goal input"]
        DES_IN["desired_goal input"]
    end
    
    subgraph "MultiInputPolicy Architecture"
        OBS_NET["observation<br/>feature extractor"]
        ACH_NET["achieved_goal<br/>feature extractor"]
        DES_NET["desired_goal<br/>feature extractor"]
        
        CONCAT["Concatenate<br/>features"]
        
        SHARED["Shared layers"]
    end
    
    subgraph "Output Layer"
        ACTION["action output"]
    end
    
    OBS_IN --> OBS_NET
    ACH_IN --> ACH_NET
    DES_IN --> DES_NET
    
    OBS_NET --> CONCAT
    ACH_NET --> CONCAT
    DES_NET --> CONCAT
    
    CONCAT --> SHARED
    SHARED --> ACTION
```

**Sources**: [docs/usage/train_with_sb3.rst:28](), [examples/train_push.py:10]()

---

## Supported Algorithms

Panda-gym environments use continuous `Box` action spaces, requiring off-policy algorithms that support continuous control. The following SB3 algorithms are compatible:

| Algorithm | Full Name | Key Characteristics | Recommended For |
|-----------|-----------|---------------------|-----------------|
| **DDPG** | Deep Deterministic Policy Gradient | Deterministic policy, simple | Quick prototyping, simpler tasks |
| **TD3** | Twin Delayed DDPG | Improved DDPG with stability features | More robust training |
| **SAC** | Soft Actor-Critic | Entropy regularization, stochastic policy | Sample efficiency, exploration |
| **TQC** | Truncated Quantile Critics | Distributional RL, multiple critics | Best performance, complex tasks |

**Not compatible**: PPO, A2C, DQN (designed for discrete actions or on-policy learning)

### Basic Training Example

```python
import gymnasium as gym
from stable_baselines3 import DDPG
import panda_gym

# Create environment
env = gym.make("PandaReach-v2")

# Create model with MultiInputPolicy
model = DDPG(policy="MultiInputPolicy", env=env)

# Train for 30,000 timesteps
model.learn(total_timesteps=30_000)

# Save trained model
model.save("panda_reach_ddpg")
```

For hyperparameter tuning, logging, and advanced features, refer to the [SB3 documentation](https://stable-baselines3.readthedocs.io/).

**Sources**: [docs/usage/train_with_sb3.rst:21-30]()

---

## Hindsight Experience Replay (HER)

Hindsight Experience Replay is a critical technique for training on panda-gym's **sparse reward** tasks (e.g., `PandaReach-v3`, `PandaPush-v3`). HER dramatically improves sample efficiency by learning from failures.

### Why HER Matters

Most panda-gym tasks use sparse rewards:
- Reward = 0.0 until success
- Reward = 1.0 only when goal is achieved
- Success threshold typically 0.05m distance

Without HER, the agent must randomly discover success before learning, which is extremely inefficient in high-dimensional spaces.

### How HER Works

```mermaid
sequenceDiagram
    participant Agent
    participant Env as "panda-gym Environment"
    participant Buffer as "HerReplayBuffer"
    participant Trainer as "SB3 Algorithm"
    
    Agent->>Env: "step(action)"
    Env-->>Agent: "obs, reward=0.0, terminated=False"
    Note over Env: Failed to reach goal<br/>desired=[0.5, 0.3, 0.2]<br/>achieved=[0.1, 0.1, 0.1]
    
    Agent->>Buffer: "Store transition"
    Note over Buffer: Original: (s, a, r=0.0, s', goal=[0.5, 0.3, 0.2])
    
    Buffer->>Buffer: "Relabel goal in hindsight"
    Note over Buffer: Relabeled: (s, a, r=1.0, s', goal=[0.1, 0.1, 0.1])<br/>"Pretend achieved goal was the target"
    
    Trainer->>Buffer: "Sample batch for training"
    Buffer-->>Trainer: "Mixed original + relabeled transitions"
    
    Note over Trainer: Learns from both:<br/>- Original failures (sparse)<br/>- Relabeled successes (dense)
```

The key insight: Even failed episodes contain useful information. If the agent reaches position A instead of goal B, we can relabel the experience as if A was the goal—turning a failure into a success.

### Using HerReplayBuffer

To enable HER, pass `HerReplayBuffer` when creating your SB3 model:

```python
from stable_baselines3 import DDPG, HerReplayBuffer
import gymnasium as gym
import panda_gym

env = gym.make("PandaPush-v3")

# Enable HER by specifying replay_buffer_class
model = DDPG(
    policy="MultiInputPolicy",
    env=env,
    replay_buffer_class=HerReplayBuffer,
    verbose=1
)

model.learn(total_timesteps=100_000)
```

**HerReplayBuffer Configuration**:
The buffer automatically:
- Detects `achieved_goal` and `desired_goal` from observations
- Relabels goals using the `future` strategy by default
- Computes new rewards using the environment's `compute_reward()` method

### HER Strategy Options

SB3's `HerReplayBuffer` supports multiple goal relabeling strategies (configurable via `goal_selection_strategy` parameter):

- **`future`** (default): Sample goals from future states in the same episode
- **`episode`**: Sample goals from any state in the episode
- **`final`**: Use the final achieved state as the goal

The `future` strategy typically provides the best performance.

**Sources**: [examples/train_push.py:10]()

---

## Complete Training Workflow

```mermaid
graph TB
    subgraph "1. Environment Setup"
        IMPORT["import gymnasium, panda_gym, stable_baselines3"]
        MAKE["gym.make('PandaPush-v3')"]
    end
    
    subgraph "2. Model Configuration"
        ALGO["Choose algorithm<br/>(DDPG, TD3, SAC, TQC)"]
        POLICY["Set policy='MultiInputPolicy'"]
        HER["Optional: replay_buffer_class=HerReplayBuffer"]
        HYPERPARAMS["Set hyperparameters<br/>(learning_rate, buffer_size, etc.)"]
    end
    
    subgraph "3. Training Loop"
        LEARN["model.learn(total_timesteps)"]
        ROLLOUT["Collect experience:<br/>agent interacts with env"]
        BUFFER_STORE["Store in replay buffer<br/>(with HER relabeling)"]
        UPDATE["Update policy<br/>(gradient descent)"]
    end
    
    subgraph "4. Evaluation & Saving"
        SAVE["model.save('trained_model')"]
        EVAL["Evaluate success rate"]
        RENDER["Visualize with render_mode='human'"]
    end
    
    IMPORT --> MAKE
    MAKE --> ALGO
    ALGO --> POLICY
    POLICY --> HER
    HER --> HYPERPARAMS
    
    HYPERPARAMS --> LEARN
    LEARN --> ROLLOUT
    ROLLOUT --> BUFFER_STORE
    BUFFER_STORE --> UPDATE
    UPDATE --> ROLLOUT
    
    LEARN --> SAVE
    SAVE --> EVAL
    EVAL --> RENDER
```

### Minimal Working Example

The following code demonstrates the complete workflow from environment creation to training:

```python
import gymnasium as gym
from stable_baselines3 import DDPG, HerReplayBuffer
import panda_gym

# Step 1: Create environment
env = gym.make("PandaPush-v3")

# Step 2: Create model with HER
model = DDPG(
    policy="MultiInputPolicy",
    env=env,
    replay_buffer_class=HerReplayBuffer,
    verbose=1
)

# Step 3: Train
model.learn(total_timesteps=100_000)

# Step 4: Save and evaluate
model.save("panda_push_ddpg_her")

# Test trained agent
obs, info = env.reset()
for _ in range(1000):
    action, _states = model.predict(obs, deterministic=True)
    obs, reward, terminated, truncated, info = env.step(action)
    if terminated or truncated:
        obs, info = env.reset()
```

**Sources**: [examples/train_push.py:1-13]()

---

## Algorithm-Specific Considerations

### DDPG vs TD3

**DDPG** [docs/usage/train_with_sb3.rst:25]():
- Simpler, faster per-step
- May suffer from Q-value overestimation
- Good for initial prototyping

**TD3**:
- Adds three improvements over DDPG: twin critics, delayed policy updates, target policy smoothing
- More stable training
- Slightly slower but more reliable

### SAC and TQC

**SAC**:
- Automatically balances exploration vs exploitation via entropy regularization
- Often the most sample-efficient
- Good default choice for most tasks

**TQC**:
- Uses distributional RL with multiple quantile critics
- Best performance but higher computational cost
- Recommended for complex tasks like `PandaStack-v3`

**Sources**: Inferred from algorithm characteristics and high-level diagram Diagram 5

---

## Integration with panda-gym's Task Interface

The goal-conditioned design in panda-gym aligns with SB3's expectations through the task interface:

```mermaid
graph TB
    subgraph "Task Methods (panda_gym/envs/core.py)"
        RESET["reset()<br/>Samples self.goal"]
        GET_OBS["get_obs()<br/>Returns task observation"]
        GET_ACHIEVED["get_achieved_goal()<br/>Returns achieved state"]
        COMPUTE_REWARD["compute_reward(achieved, desired, info)<br/>Returns reward"]
        IS_SUCCESS["is_success(achieved, desired, info)<br/>Returns bool"]
    end
    
    subgraph "RobotTaskEnv Integration"
        ENV_RESET["RobotTaskEnv.reset()"]
        ENV_STEP["RobotTaskEnv.step()"]
        OBS_DICT["Construct observation dict:<br/>{observation, achieved_goal, desired_goal}"]
    end
    
    subgraph "SB3 Usage"
        SB3_COMPUTE_REWARD["compute_reward()<br/>called by HerReplayBuffer<br/>for goal relabeling"]
    end
    
    RESET --> ENV_RESET
    GET_OBS --> OBS_DICT
    GET_ACHIEVED --> OBS_DICT
    
    ENV_RESET --> OBS_DICT
    ENV_STEP --> OBS_DICT
    
    OBS_DICT --> SB3_COMPUTE_REWARD
    COMPUTE_REWARD --> SB3_COMPUTE_REWARD
```

Key interface points:
- `compute_reward()` is called both by the environment during `step()` and by `HerReplayBuffer` when relabeling goals [docs/custom/custom_task.rst:60-62]()
- `is_success()` populates `info["is_success"]` for evaluation [docs/custom/custom_task.rst:54-58]()
- The `goal` attribute set in `reset()` becomes `desired_goal` in observations [docs/custom/custom_task.rst:40]()

**Sources**: [docs/custom/custom_task.rst:14-21](), [docs/custom/custom_task.rst:38-62]()

---

## Common Issues and Solutions

### Issue: AttributeError with Dict Observations

**Symptom**: `AttributeError: 'dict' object has no attribute 'shape'`

**Cause**: Using `MlpPolicy` instead of `MultiInputPolicy`

**Solution**: Always use `policy="MultiInputPolicy"` for panda-gym environments

### Issue: No Learning Progress on Sparse Rewards

**Symptom**: Reward stays at 0.0, no improvement over thousands of steps

**Cause**: Not using HER on sparse reward tasks

**Solution**: Add `replay_buffer_class=HerReplayBuffer` to your model configuration

### Issue: Gymnasium Compatibility Errors

**Symptom**: Import errors, API mismatches between gym and gymnasium

**Cause**: SB3 v2.x uses OpenAI Gym, panda-gym v3 uses Gymnasium

**Solution**: Use `panda-gym==2.0.0` until SB3 compatibility is restored

**Sources**: [docs/usage/train_with_sb3.rst:6-7]()

---

## Next Steps

- For production training workflows with hyperparameter management: [RL Baselines3 Zoo](#6.2)
- For complete, runnable training scripts: [Training Examples](#6.3)
- For creating custom tasks compatible with SB3/HER: [Creating Custom Tasks](#7.1)

---

# Page: RL Baselines3 Zoo

# RL Baselines3 Zoo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/custom/custom_task.rst](docs/custom/custom_task.rst)
- [docs/usage/train_with_sb3.rst](docs/usage/train_with_sb3.rst)

</details>



## Purpose and Scope

This page documents the integration between panda-gym and the RL Baselines3 Zoo training framework. The Zoo provides advanced training workflows, hyperparameter management, and evaluation tools built on top of stable-baselines3. For basic SB3 integration without the Zoo framework, see [Stable-Baselines3 Integration](#6.1). For complete training code examples, see [Training Examples](#6.3).

**Sources:** [docs/usage/train_with_sb3.rst:36-44]()

## Overview

RL Baselines3 Zoo is a training framework that wraps stable-baselines3 to provide:

- Command-line training scripts with configurable hyperparameters
- Pre-optimized hyperparameters for various environments and algorithms
- Automated logging and tensorboard integration
- Video recording capabilities
- Evaluation and plotting utilities
- Model management and checkpointing

The Zoo acts as an orchestration layer between user commands and the underlying SB3 algorithms, handling configuration management and workflow automation.

**Sources:** [docs/usage/train_with_sb3.rst:36-41]()

## System Integration

```mermaid
graph TB
    subgraph "User Interface"
        CLI["Command Line<br/>train.py / enjoy.py"]
    end
    
    subgraph "RL Baselines3 Zoo"
        TRAIN["train.py<br/>--algo, --env, --seed"]
        ENJOY["enjoy.py<br/>--folder, --env-kwargs"]
        HYPER["hyperparameters/<br/>tqc.yml, sac.yml, etc."]
        UTILS["Utils:<br/>Logging, Recording,<br/>Evaluation"]
    end
    
    subgraph "Stable-Baselines3"
        ALGO["Algorithms:<br/>TQC, SAC, DDPG, TD3"]
        POLICY["MultiInputPolicy"]
        HER["HerReplayBuffer"]
    end
    
    subgraph "panda-gym"
        REGISTRY["gym.make()"]
        ENVS["Environment Variants:<br/>PandaPickAndPlace-v3,<br/>PandaReach-v3, etc."]
    end
    
    subgraph "Outputs"
        MODELS["Trained Models:<br/>best_model.zip"]
        LOGS["Training Logs:<br/>Tensorboard files"]
        VIDEOS["Videos:<br/>rgb_array recordings"]
        EVAL["Evaluation Results:<br/>Success rates, rewards"]
    end
    
    CLI --> TRAIN
    CLI --> ENJOY
    
    TRAIN --> HYPER
    TRAIN --> ALGO
    TRAIN --> UTILS
    
    ENJOY --> UTILS
    
    ALGO --> POLICY
    ALGO --> HER
    ALGO --> REGISTRY
    
    REGISTRY --> ENVS
    
    UTILS --> MODELS
    UTILS --> LOGS
    UTILS --> VIDEOS
    UTILS --> EVAL
```

**Diagram: RL Zoo Integration Architecture**

This diagram shows how RL Baselines3 Zoo orchestrates the training pipeline, from command-line scripts through SB3 algorithms to panda-gym environments, producing various output artifacts.

**Sources:** [docs/usage/train_with_sb3.rst:36-67]()

## Installation

RL Baselines3 Zoo must be installed separately from panda-gym and stable-baselines3. Follow the installation instructions in the [RL Zoo documentation](https://stable-baselines3.readthedocs.io/en/master/guide/rl_zoo.html#installation).

The typical installation process involves:

```bash
git clone https://github.com/DLR-RM/rl-baselines3-zoo
cd rl-baselines3-zoo
pip install -r requirements.txt
```

**Sources:** [docs/usage/train_with_sb3.rst:48]()

## Training Workflow

### Command Structure

The primary training interface is `train.py`, which accepts algorithm and environment specifications:

```bash
python train.py --algo <ALGO> --env <ENV>
```

**Command-Line Arguments:**

| Argument | Description | Example Values |
|----------|-------------|----------------|
| `--algo` | RL algorithm to use | `tqc`, `sac`, `ddpg`, `td3` |
| `--env` | Environment identifier | `PandaPickAndPlace-v3`, `PandaReach-v3` |
| `--seed` | Random seed | `0`, `1`, `42` |
| `--eval-freq` | Evaluation frequency | `10000` |
| `--n-eval-episodes` | Episodes per evaluation | `10` |

**Sources:** [docs/usage/train_with_sb3.rst:50-58]()

### Training Example

To train a TQC agent on the PickAndPlace task:

```bash
python train.py --algo tqc --env PandaPickAndPlace-v3
```

This command:
1. Loads hyperparameters from `hyperparameters/tqc.yml`
2. Creates the `PandaPickAndPlace-v3` environment via `gym.make()`
3. Instantiates the TQC algorithm with `MultiInputPolicy`
4. Trains the agent with periodic evaluations
5. Saves the best model and training logs

**Sources:** [docs/usage/train_with_sb3.rst:54-58]()

## Hyperparameter Management

```mermaid
graph LR
    subgraph "Hyperparameter Files"
        TQC["hyperparameters/tqc.yml"]
        SAC["hyperparameters/sac.yml"]
        DDPG["hyperparameters/ddpg.yml"]
        TD3["hyperparameters/td3.yml"]
    end
    
    subgraph "Configuration Structure"
        ENV_KEY["Environment Key:<br/>PandaPickAndPlace-v3"]
        PARAMS["Parameters:<br/>learning_rate,<br/>buffer_size,<br/>batch_size,<br/>gamma, etc."]
        WRAPPER["Wrapper Config:<br/>HerReplayBuffer settings"]
    end
    
    subgraph "Application"
        TRAIN_PY["train.py<br/>Loads and applies config"]
        MODEL["Algorithm Instance<br/>Initialized with params"]
    end
    
    TQC --> ENV_KEY
    SAC --> ENV_KEY
    DDPG --> ENV_KEY
    TD3 --> ENV_KEY
    
    ENV_KEY --> PARAMS
    ENV_KEY --> WRAPPER
    
    PARAMS --> TRAIN_PY
    WRAPPER --> TRAIN_PY
    
    TRAIN_PY --> MODEL
```

**Diagram: Hyperparameter Configuration Flow**

The Zoo uses YAML files in the `hyperparameters/` directory to store algorithm-specific configurations, which `train.py` loads based on the `--algo` argument.

**Sources:** [docs/usage/train_with_sb3.rst:42-43]()

### Version Compatibility Warning

**Important:** The current version of RL Baselines3 Zoo contains pre-optimized hyperparameters only for panda-gym v1. These hyperparameters are **not validated** for v2 or v3 environments.

To use the Zoo with panda-gym v3:
1. Create custom hyperparameter configurations
2. Edit the appropriate `hyperparameters/<ALGO>.yml` file
3. Add entries for v3 environments (e.g., `PandaPickAndPlace-v3`)

**Hyperparameter File Structure:**

```yaml
PandaPickAndPlace-v3:
  n_timesteps: 1000000
  policy: 'MultiInputPolicy'
  learning_rate: 0.001
  buffer_size: 1000000
  batch_size: 2048
  gamma: 0.95
  tau: 0.05
  policy_kwargs: "dict(net_arch=[512, 512, 512])"
  replay_buffer_class: HerReplayBuffer
  replay_buffer_kwargs: "dict(
    n_sampled_goal=4,
    goal_selection_strategy='future',
  )"
```

**Sources:** [docs/usage/train_with_sb3.rst:42-43]()

## Evaluation and Visualization

### Trained Agent Visualization

The `enjoy.py` script loads trained models and visualizes their behavior:

```bash
python enjoy.py --algo <ALGO> --env <ENV> --folder <TRAIN_AGENT_FOLDER> --env-kwargs render_mode:human
```

**Required Arguments:**

| Argument | Description |
|----------|-------------|
| `--algo` | Algorithm used for training |
| `--env` | Environment identifier |
| `--folder` | Directory containing trained model |
| `--env-kwargs` | Environment constructor arguments |

**Critical Configuration:** The `--env-kwargs render_mode:human` argument is **required** to visualize the agent in a window. Without this, the script will run but not display the simulation.

**Sources:** [docs/usage/train_with_sb3.rst:60-67]()

### Output Artifacts

```mermaid
graph TB
    subgraph "Training Session"
        TRAIN["train.py execution"]
    end
    
    subgraph "Output Directory Structure"
        ROOT["logs/<ALGO>/<ENV>_<SEED>/"]
        
        subgraph "Models"
            BEST["best_model.zip<br/>Highest eval reward"]
            CHECKPOINTS["rl_model_<STEPS>_steps.zip<br/>Periodic checkpoints"]
        end
        
        subgraph "Logs"
            MONITOR["monitor.csv<br/>Episode rewards, lengths"]
            TB["Tensorboard events<br/>Training metrics"]
            EVAL["evaluations.npz<br/>Eval results, timesteps"]
        end
        
        subgraph "Videos"
            VIDEO["rl-video-episode-<N>.mp4<br/>Recorded episodes"]
        end
    end
    
    TRAIN --> ROOT
    ROOT --> BEST
    ROOT --> CHECKPOINTS
    ROOT --> MONITOR
    ROOT --> TB
    ROOT --> EVAL
    ROOT --> VIDEO
```

**Diagram: Training Output Structure**

The Zoo organizes outputs in a hierarchical directory structure under `logs/`, with separate subdirectories for each algorithm-environment-seed combination.

**Sources:** [docs/usage/train_with_sb3.rst:36-41]()

## Integration with panda-gym Environments

### Environment Compatibility

All 24 panda-gym environment variants are compatible with RL Baselines3 Zoo:

| Environment Pattern | Control Modes | Reward Types | Total |
|---------------------|---------------|--------------|-------|
| `PandaReach-v3` | `ee`, `joints` | `dense`, `sparse` | 4 |
| `PandaPush-v3` | `ee`, `joints` | `dense`, `sparse` | 4 |
| `PandaSlide-v3` | `ee`, `joints` | `dense`, `sparse` | 4 |
| `PandaPickAndPlace-v3` | `ee`, `joints` | `dense`, `sparse` | 4 |
| `PandaStack-v3` | `ee`, `joints` | `dense`, `sparse` | 4 |
| `PandaFlip-v3` | `ee`, `joints` | `dense`, `sparse` | 4 |

The Zoo's hyperparameter files should specify configurations for each desired variant separately.

**Sources:** [docs/usage/train_with_sb3.rst:54-58]()

### Goal-Conditioned Learning

Panda-gym environments use dictionary observation spaces with `observation`, `achieved_goal`, and `desired_goal` keys, making them compatible with Hindsight Experience Replay (HER):

```mermaid
graph LR
    subgraph "Environment"
        OBS["Observation Space:<br/>Dict with 3 keys"]
    end
    
    subgraph "SB3 Components"
        POLICY["MultiInputPolicy<br/>Handles dict observations"]
        BUFFER["HerReplayBuffer<br/>Relabels goals"]
    end
    
    subgraph "Zoo Configuration"
        YAML["hyperparameters/<ALGO>.yml<br/>replay_buffer_class: HerReplayBuffer<br/>goal_selection_strategy: 'future'"]
    end
    
    OBS --> POLICY
    OBS --> BUFFER
    
    YAML --> POLICY
    YAML --> BUFFER
```

**Diagram: Goal-Conditioned Learning Components**

The Zoo's hyperparameter files configure both the policy and replay buffer to leverage the goal-conditioned structure.

**Sources:** [docs/usage/train_with_sb3.rst:36-41]()

## Recommended Algorithms

Based on the goal-conditioned nature of panda-gym environments, the following algorithms are recommended:

| Algorithm | Replay Buffer | Policy | Suitable Tasks |
|-----------|---------------|--------|----------------|
| TQC | HerReplayBuffer | MultiInputPolicy | All tasks, especially complex |
| SAC | HerReplayBuffer | MultiInputPolicy | All tasks |
| DDPG | HerReplayBuffer | MultiInputPolicy | Simpler tasks (Reach, Push) |
| TD3 | HerReplayBuffer | MultiInputPolicy | All tasks |

**Note:** All algorithms must use `MultiInputPolicy` to handle the dictionary observation space.

**Sources:** [docs/usage/train_with_sb3.rst:19-29]()

## Limitations and Warnings

### Version Compatibility Issues

1. **SB3 v3 Incompatibility:** As of this writing, stable-baselines3 version 3 is not compatible with panda-gym v3. To use panda-gym with SB3 and the Zoo, use `panda-gym==2.0.0`.

2. **Hyperparameter Availability:** Pre-optimized hyperparameters are only available for panda-gym v1 environments. Users must define custom hyperparameters for v2 and v3 environments.

**Sources:** [docs/usage/train_with_sb3.rst:6-7](), [docs/usage/train_with_sb3.rst:42-43]()

### Rendering Configuration

The `enjoy.py` script requires explicit rendering mode specification via `--env-kwargs render_mode:human`. Without this argument, the environment will run but not display visualization.

**Sources:** [docs/usage/train_with_sb3.rst:63-67]()

## Additional Resources

For detailed information about RL Baselines3 Zoo features, configuration options, and advanced usage:
- [RL Zoo Documentation](https://stable-baselines3.readthedocs.io/en/master/guide/rl_zoo.html)
- [RL Zoo GitHub Repository](https://github.com/DLR-RM/rl-baselines3-zoo)

For information about the underlying SB3 algorithms, see [Stable-Baselines3 Integration](#6.1).

For complete training code examples without the Zoo framework, see [Training Examples](#6.3).

**Sources:** [docs/usage/train_with_sb3.rst:36-67]()

---

# Page: Training Examples

# Training Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/train_push.py](examples/train_push.py)

</details>



## Purpose and Scope

This page provides complete, runnable example scripts demonstrating how to train reinforcement learning agents on panda-gym environments using stable-baselines3. The examples focus on DDPG (Deep Deterministic Policy Gradient) training with HER (Hindsight Experience Replay), which is particularly effective for goal-conditioned manipulation tasks.

For background on stable-baselines3 integration and core concepts, see [Stable-Baselines3 Integration](#6.1). For advanced training workflows with hyperparameter management, see [RL Baselines3 Zoo](#6.2).

---

## Basic Training Script Structure

The repository includes a reference training script that demonstrates the essential components needed to train an RL agent on panda-gym environments. The script is located at [examples/train_push.py:1-13]() and provides a minimal but complete training setup.

```mermaid
graph TB
    subgraph "Training Script Execution Flow"
        IMPORT["Import Dependencies<br/>gymnasium, stable_baselines3, panda_gym"]
        CREATE["gym.make('PandaPush-v3')<br/>Create Environment"]
        CONFIGURE["DDPG(...)<br/>Configure Algorithm"]
        TRAIN["model.learn(total_timesteps=100000)<br/>Execute Training Loop"]
        
        IMPORT --> CREATE
        CREATE --> CONFIGURE
        CONFIGURE --> TRAIN
    end
    
    subgraph "Required Imports"
        GYM["gymnasium"]
        SB3["stable_baselines3.DDPG"]
        HER["stable_baselines3.HerReplayBuffer"]
        PANDA["panda_gym"]
    end
    
    subgraph "Key Configuration Parameters"
        POLICY["policy='MultiInputPolicy'<br/>Handles Dict observation space"]
        BUFFER["replay_buffer_class=HerReplayBuffer<br/>Enables hindsight learning"]
        VERBOSE["verbose=1<br/>Training progress output"]
    end
    
    IMPORT -.->|imports| GYM
    IMPORT -.->|imports| SB3
    IMPORT -.->|imports| HER
    IMPORT -.->|imports| PANDA
    
    CONFIGURE -.->|uses| POLICY
    CONFIGURE -.->|uses| BUFFER
    CONFIGURE -.->|uses| VERBOSE
```

**Sources:** [examples/train_push.py:1-13]()

---

## Component Breakdown

### Environment Initialization

The script creates an environment using the standard gymnasium API:

```python
env = gym.make("PandaPush-v3")
```

Reference: [examples/train_push.py:8]()

This instantiates the PandaPush environment with default configuration (end-effector control, sparse rewards, 50 timesteps per episode). The environment is automatically registered when the `panda_gym` module is imported.

### Algorithm Configuration

The training algorithm is configured with three essential components:

| Component | Value | Purpose |
|-----------|-------|---------|
| `policy` | `"MultiInputPolicy"` | Handles dictionary observation spaces (observation, achieved_goal, desired_goal) |
| `env` | `env` | The environment instance to train on |
| `replay_buffer_class` | `HerReplayBuffer` | Enables Hindsight Experience Replay for sparse reward learning |
| `verbose` | `1` | Prints training progress to console |

Reference: [examples/train_push.py:10]()

```mermaid
graph LR
    subgraph "DDPG Algorithm Components"
        ALGO["DDPG<br/>(stable_baselines3)"]
        
        subgraph "Policy Network"
            POLICY["MultiInputPolicy"]
            ACTOR["Actor Network<br/>observation → action"]
            CRITIC["Critic Network<br/>observation + action → Q-value"]
        end
        
        subgraph "Replay Buffer"
            HER["HerReplayBuffer"]
            STANDARD["Standard transitions"]
            HINDSIGHT["Hindsight transitions<br/>(relabeled goals)"]
        end
        
        subgraph "Environment Interface"
            ENV["PandaPush-v3"]
            OBS["Dict observation:<br/>observation, achieved_goal,<br/>desired_goal"]
        end
    end
    
    ALGO --> POLICY
    POLICY --> ACTOR
    POLICY --> CRITIC
    
    ALGO --> HER
    HER --> STANDARD
    HER --> HINDSIGHT
    
    ALGO --> ENV
    ENV --> OBS
    OBS -.->|processed by| POLICY
    
    ACTOR -.->|selects| ACTION["action"]
    ACTION -.->|sent to| ENV
    
    ENV -.->|stores in| HER
```

**Sources:** [examples/train_push.py:10]()

### MultiInputPolicy Requirement

The `MultiInputPolicy` is specifically designed for dictionary observation spaces. Panda-gym environments return observations in the format:

```python
{
    "observation": np.array([...]),      # Robot state + object state
    "achieved_goal": np.array([...]),    # Current object position/orientation
    "desired_goal": np.array([...])      # Target position/orientation
}
```

The policy network processes these three components to produce actions. Using a standard policy (e.g., `MlpPolicy`) would fail because it cannot handle dictionary inputs.

### HerReplayBuffer

The `HerReplayBuffer` is critical for learning from sparse rewards. It implements Hindsight Experience Replay, which:

1. Stores transitions with their original goals
2. Creates additional synthetic transitions by relabeling goals
3. Treats "failed" episodes as successes for different goals
4. Dramatically improves sample efficiency on sparse reward tasks

Without HER, DDPG would struggle to learn from the sparse reward signal provided by panda-gym tasks.

---

## Training Process

The training loop is initiated with a single method call:

```python
model.learn(total_timesteps=100000)
```

Reference: [examples/train_push.py:12]()

This executes 100,000 environment steps, which corresponds to approximately 2,000 episodes for the PandaPush task (50 steps per episode).

```mermaid
sequenceDiagram
    participant Script as train_push.py
    participant DDPG as DDPG Algorithm
    participant HER as HerReplayBuffer
    participant Env as PandaPush-v3
    participant PyBullet as PyBullet Engine
    
    Script->>DDPG: model.learn(total_timesteps=100000)
    
    loop Until timesteps exhausted
        DDPG->>Env: reset()
        Env->>PyBullet: Reset simulation
        Env-->>DDPG: obs (dict)
        
        loop Episode (max 50 steps)
            DDPG->>DDPG: Select action (with exploration noise)
            DDPG->>Env: step(action)
            Env->>PyBullet: Advance physics
            Env-->>DDPG: obs, reward, terminated, truncated, info
            
            DDPG->>HER: store(transition)
            HER->>HER: Store original transition
            HER->>HER: Generate hindsight transitions
            
            alt Training step
                DDPG->>HER: sample(batch_size)
                HER-->>DDPG: batch (with hindsight goals)
                DDPG->>DDPG: Update actor and critic networks
            end
            
            alt Episode terminated or truncated
                break
            end
        end
    end
    
    DDPG-->>Script: Training complete
```

**Sources:** [examples/train_push.py:12]()

### Training Progress

With `verbose=1`, the script outputs training statistics including:
- Current timestep count
- Episodes completed
- Episode reward statistics
- Training metrics (actor loss, critic loss)

---

## Adapting to Other Tasks

The training script can be easily adapted to other panda-gym environments by changing the environment identifier:

| Task | Environment ID | Difficulty | Episode Length |
|------|---------------|------------|----------------|
| Reach | `"PandaReach-v3"` | ⭐ | 50 |
| Push | `"PandaPush-v3"` | ⭐⭐ | 50 |
| Slide | `"PandaSlide-v3"` | ⭐⭐ | 50 |
| Pick and Place | `"PandaPickAndPlace-v3"` | ⭐⭐⭐ | 50 |
| Flip | `"PandaFlip-v3"` | ⭐⭐⭐ | 50 |
| Stack | `"PandaStack-v3"` | ⭐⭐⭐⭐ | 100 |

### Control and Reward Variants

Each task has four variants based on control type and reward type:

- **Control Types:** `ee` (end-effector) or `joints` (joint angles)
- **Reward Types:** sparse or dense

Examples:
- `"PandaPush-v3"` - End-effector control, sparse rewards
- `"PandaPushJoints-v3"` - Joint control, sparse rewards
- `"PandaPushDense-v3"` - End-effector control, dense rewards
- `"PandaPushJointsDense-v3"` - Joint control, dense rewards

### Training Duration Recommendations

More complex tasks require longer training:

| Task | Recommended Timesteps | Notes |
|------|----------------------|-------|
| Reach | 100,000 - 200,000 | Simplest task, converges quickly |
| Push | 200,000 - 500,000 | Requires learning contact dynamics |
| Slide | 200,000 - 500,000 | Low friction makes it challenging |
| PickAndPlace | 500,000 - 1,000,000 | Requires mastering grasp |
| Flip | 500,000 - 1,000,000 | Complex orientation control |
| Stack | 1,000,000+ | Most complex, two objects |

---

## Alternative Algorithms

While the example uses DDPG, other stable-baselines3 algorithms are compatible with panda-gym:

```mermaid
graph TB
    subgraph "Compatible Algorithms"
        DDPG["DDPG<br/>stable_baselines3.DDPG"]
        TD3["TD3<br/>stable_baselines3.TD3"]
        SAC["SAC<br/>stable_baselines3.SAC"]
        TQC["TQC<br/>sb3_contrib.TQC"]
    end
    
    subgraph "Shared Configuration"
        MIP["policy='MultiInputPolicy'"]
        HER_BUF["replay_buffer_class=HerReplayBuffer"]
    end
    
    subgraph "Algorithm-Specific Parameters"
        DDPG_P["learning_rate, buffer_size,<br/>learning_starts, batch_size,<br/>tau, gamma, train_freq"]
        TD3_P["policy_delay,<br/>target_policy_noise,<br/>target_noise_clip"]
        SAC_P["ent_coef, target_entropy"]
        TQC_P["n_quantiles, top_quantiles_to_drop"]
    end
    
    DDPG -.->|requires| MIP
    TD3 -.->|requires| MIP
    SAC -.->|requires| MIP
    TQC -.->|requires| MIP
    
    DDPG -.->|recommended| HER_BUF
    TD3 -.->|recommended| HER_BUF
    SAC -.->|recommended| HER_BUF
    TQC -.->|recommended| HER_BUF
    
    DDPG -.->|has| DDPG_P
    TD3 -.->|has| TD3_P
    SAC -.->|has| SAC_P
    TQC -.->|has| TQC_P
```

All algorithms require `MultiInputPolicy` for dictionary observations and benefit significantly from `HerReplayBuffer` for sparse reward tasks.

**Sources:** Inferred from [examples/train_push.py:10]() and stable-baselines3 documentation patterns

---

## Important Compatibility Note

The training script includes a critical warning at the beginning:

```python
# WARNING, This file will not be functional until stable-baselines3 is compatible
# with gymnasium. See https://github.com/DLR-RM/stable-baselines3/pull/780 for more information.
```

Reference: [examples/train_push.py:1-2]()

### Version Compatibility Issues

| Component | Current Status | Required Version |
|-----------|---------------|------------------|
| panda-gym | v3.x (uses gymnasium) | Latest |
| stable-baselines3 | v2.x (uses gym) | Not yet released with gymnasium support |
| gymnasium | v0.26+ | Latest |

**Workaround:** Until stable-baselines3 releases full gymnasium support, users have two options:

1. **Use panda-gym v2.x** with stable-baselines3 v2.x (both use gym)
2. **Use development versions** of stable-baselines3 with gymnasium support
3. **Adapt the environments** to be compatible with gym instead of gymnasium

### Future Compatibility

The script demonstrates the intended API once stable-baselines3 completes its migration to gymnasium. The structure and components will remain the same; only the underlying compatibility layer will change.

**Sources:** [examples/train_push.py:1-2]()

---

## Complete Script Reference

The full training script structure:

```mermaid
graph TB
    subgraph "examples/train_push.py"
        L1_2["Lines 1-2:<br/>Compatibility Warning"]
        L3_6["Lines 3-6:<br/>Import Statements<br/>(gymnasium, DDPG, HerReplayBuffer, panda_gym)"]
        L8["Line 8:<br/>gym.make('PandaPush-v3')"]
        L10["Line 10:<br/>DDPG(policy='MultiInputPolicy',<br/>env=env,<br/>replay_buffer_class=HerReplayBuffer,<br/>verbose=1)"]
        L12["Line 12:<br/>model.learn(total_timesteps=100000)"]
    end
    
    L1_2 --> L3_6
    L3_6 --> L8
    L8 --> L10
    L10 --> L12
    
    L3_6 -.->|enables| REGISTRY["Environment Registry<br/>from panda_gym.__init__"]
    L8 -.->|uses| REGISTRY
    L10 -.->|creates| MODEL["DDPG model instance<br/>with HER buffer"]
    L12 -.->|executes| LOOP["Training loop<br/>(100,000 steps)"]
```

**Sources:** [examples/train_push.py:1-13]()

---

## Summary

The training example demonstrates the minimal configuration required for successful RL training on panda-gym environments:

1. **Import** stable-baselines3 algorithm and HerReplayBuffer
2. **Create** environment with `gym.make()`
3. **Configure** algorithm with `MultiInputPolicy` and `HerReplayBuffer`
4. **Train** with `model.learn()`

The combination of DDPG, MultiInputPolicy, and HerReplayBuffer is specifically designed for goal-conditioned manipulation tasks with sparse rewards. While the example uses PandaPush, the same structure applies to all six tasks with only the environment ID and training duration changing.

**Sources:** [examples/train_push.py:1-13]()

---

# Page: Customization

# Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/custom/custom_env.rst](docs/custom/custom_env.rst)
- [docs/usage/manual_control.rst](docs/usage/manual_control.rst)
- [docs/usage/save_restore_state.rst](docs/usage/save_restore_state.rst)
- [panda_gym/envs/core.py](panda_gym/envs/core.py)

</details>



This page explains how to extend panda-gym by creating custom robots, tasks, and environments. The panda-gym framework is designed with extensibility as a core principle, allowing you to implement new manipulation tasks, integrate different robot models, or compose entirely new robotic environments while leveraging the existing PyBullet simulation infrastructure.

For detailed implementation guides, see:
- Creating custom tasks: [7.1](#7.1)
- Creating custom robots: [7.2](#7.2)  
- Creating custom environments: [7.3](#7.3)

For information about using existing environments, see [5](#5). For training RL agents, see [6](#6).

---

## Extensibility Architecture

The panda-gym codebase is built on three abstract base classes that define clear extension points:

```mermaid
graph TB
    subgraph "Abstract Interfaces (panda_gym/envs/core.py)"
        PyBulletRobot["PyBulletRobot<br/>(Abstract Base Class)<br/>Lines 12-157"]
        Task["Task<br/>(Abstract Base Class)<br/>Lines 159-195"]
        RobotTaskEnv["RobotTaskEnv<br/>(Concrete Composition)<br/>Lines 197-347"]
    end
    
    subgraph "User Implementations"
        CustomRobot["MyRobot<br/>extends PyBulletRobot"]
        CustomTask["MyTask<br/>extends Task"]
        CustomEnv["MyRobotTaskEnv<br/>extends RobotTaskEnv"]
    end
    
    subgraph "Shared Infrastructure"
        PyBullet["PyBullet<br/>Simulation Wrapper"]
    end
    
    CustomRobot -->|"implements abstract methods"| PyBulletRobot
    CustomTask -->|"implements abstract methods"| Task
    CustomEnv -->|"composes"| CustomRobot
    CustomEnv -->|"composes"| CustomTask
    CustomEnv -->|"inherits from"| RobotTaskEnv
    
    PyBulletRobot -.->|"uses"| PyBullet
    Task -.->|"uses"| PyBullet
    RobotTaskEnv -.->|"uses"| PyBullet
```

**Sources:** [panda_gym/envs/core.py:1-347](), [docs/custom/custom_env.rst:1-46]()

---

## Three Extension Points

The framework defines three types of customization, each targeting a specific aspect of the robotic environment:

| Component | Base Class | Primary Responsibility | Abstract Methods to Implement |
|-----------|------------|------------------------|-------------------------------|
| **Robot** | `PyBulletRobot` | Robot control, kinematics, joint management, observations from robot state | `set_action()`, `get_obs()`, `reset()` |
| **Task** | `Task` | Goal specification, scene objects, reward computation, success criteria | `reset()`, `get_obs()`, `get_achieved_goal()`, `is_success()`, `compute_reward()` |
| **Environment** | `RobotTaskEnv` | Composition of robot + task, gymnasium interface, rendering configuration | None (concrete class, override `__init__()` only) |

**Sources:** [panda_gym/envs/core.py:12-195]()

---

## Abstract Method Requirements

### PyBulletRobot Interface

The `PyBulletRobot` class requires implementation of three abstract methods:

```mermaid
classDiagram
    class PyBulletRobot {
        <<abstract>>
        +sim: PyBullet
        +body_name: str
        +action_space: spaces.Space
        +joint_indices: np.ndarray
        +joint_forces: np.ndarray
        +__init__(sim, body_name, file_name, base_position, action_space, joint_indices, joint_forces)
        +setup() void
        +set_action(action)* void
        +get_obs()* np.ndarray
        +reset()* void
        +get_link_position(link) np.ndarray
        +get_link_velocity(link) np.ndarray
        +get_joint_angle(joint) float
        +get_joint_velocity(joint) float
        +control_joints(target_angles) void
        +set_joint_angles(angles) void
        +inverse_kinematics(link, position, orientation) np.ndarray
    }
    
    class MyRobot {
        +set_action(action) void
        +get_obs() np.ndarray
        +reset() void
    }
    
    MyRobot --|> PyBulletRobot : extends
```

The base class provides utility methods for accessing simulation state ([panda_gym/envs/core.py:79-156]()), while concrete implementations must define:
- `set_action()`: Convert actions to robot commands ([panda_gym/envs/core.py:60-65]())
- `get_obs()`: Return robot state observations ([panda_gym/envs/core.py:68-73]())
- `reset()`: Initialize robot to starting configuration ([panda_gym/envs/core.py:76-77]())

**Sources:** [panda_gym/envs/core.py:12-157]()

### Task Interface

The `Task` class requires implementation of five abstract methods:

```mermaid
classDiagram
    class Task {
        <<abstract>>
        +sim: PyBullet
        +goal: np.ndarray
        +np_random: np.random.Generator
        +__init__(sim)
        +reset()* void
        +get_obs()* np.ndarray
        +get_achieved_goal()* np.ndarray
        +get_goal() np.ndarray
        +is_success(achieved_goal, desired_goal, info)* np.ndarray
        +compute_reward(achieved_goal, desired_goal, info)* np.ndarray
    }
    
    class MyTask {
        +reset() void
        +get_obs() np.ndarray
        +get_achieved_goal() np.ndarray
        +is_success(achieved_goal, desired_goal, info) np.ndarray
        +compute_reward(achieved_goal, desired_goal, info) np.ndarray
    }
    
    MyTask --|> Task : extends
```

These methods define the task's behavior:
- `reset()`: Sample new goal and reset scene objects ([panda_gym/envs/core.py:170-171]())
- `get_obs()`: Return task-specific observations (object positions, etc.) ([panda_gym/envs/core.py:174-175]())
- `get_achieved_goal()`: Extract current goal achievement state ([panda_gym/envs/core.py:178-179]())
- `is_success()`: Determine if goal is achieved ([panda_gym/envs/core.py:189-190]())
- `compute_reward()`: Calculate reward signal ([panda_gym/envs/core.py:193-194]())

**Sources:** [panda_gym/envs/core.py:159-195]()

---

## Composition Pattern

Custom environments are created by composing a robot implementation with a task implementation through the `RobotTaskEnv` class:

```mermaid
graph LR
    subgraph "Your Implementation"
        MyRobot["MyRobot(PyBulletRobot)"]
        MyTask["MyTask(Task)"]
        MyEnv["MyRobotTaskEnv(RobotTaskEnv)"]
    end
    
    subgraph "Initialization Flow"
        Init["__init__(render_mode)"]
        CreateSim["sim = PyBullet(render_mode)"]
        CreateRobot["robot = MyRobot(sim)"]
        CreateTask["task = MyTask(sim)"]
        SuperInit["super().__init__(robot, task)"]
    end
    
    Init --> CreateSim
    CreateSim --> CreateRobot
    CreateSim --> CreateTask
    CreateRobot --> SuperInit
    CreateTask --> SuperInit
    
    SuperInit -.->|"uses"| MyRobot
    SuperInit -.->|"uses"| MyTask
    
    MyRobot -.->|"instance of"| MyEnv
    MyTask -.->|"instance of"| MyEnv
```

The `RobotTaskEnv` base class handles:
- Gymnasium API compliance ([panda_gym/envs/core.py:276-326]())
- Observation space construction from robot and task ([panda_gym/envs/core.py:237-243]())
- Goal-conditioned observation dictionary ([panda_gym/envs/core.py:265-274]())
- Rendering configuration ([panda_gym/envs/core.py:248-263]())
- State save/restore functionality ([panda_gym/envs/core.py:288-314]())

**Sources:** [panda_gym/envs/core.py:197-347](), [docs/custom/custom_env.rst:9-26]()

---

## Minimal Implementation Example

Here is the minimal code structure for creating a custom environment:

```python
from panda_gym.envs.core import RobotTaskEnv
from panda_gym.pybullet import PyBullet


class MyRobotTaskEnv(RobotTaskEnv):
    """My custom robot-task environment."""

    def __init__(self, render_mode):
        sim = PyBullet(render_mode=render_mode)
        robot = MyRobot(sim)
        task = MyTask(sim)
        super().__init__(robot, task)
```

This pattern ([docs/custom/custom_env.rst:11-24]()):
1. Creates a `PyBullet` simulation instance with specified render mode
2. Instantiates the robot with the simulation
3. Instantiates the task with the same simulation
4. Delegates to `RobotTaskEnv.__init__()` for environment setup

The `RobotTaskEnv` superclass automatically:
- Validates that robot and task share the same simulation ([panda_gym/envs/core.py:227]())
- Constructs the observation space by probing robot and task ([panda_gym/envs/core.py:233-243]())
- Sets up the action space from the robot ([panda_gym/envs/core.py:244]())
- Configures rendering parameters ([panda_gym/envs/core.py:248-263]())

**Sources:** [docs/custom/custom_env.rst:11-26](), [panda_gym/envs/core.py:215-263]()

---

## Shared Simulation Instance

A critical requirement is that the robot and task must share the same `PyBullet` simulation instance:

```mermaid
graph TB
    Sim["PyBullet Simulation Instance<br/>sim = PyBullet(render_mode)"]
    
    Robot["MyRobot(sim)<br/>self.sim = sim"]
    Task["MyTask(sim)<br/>self.sim = sim"]
    
    Env["RobotTaskEnv.__init__(robot, task)<br/>assert robot.sim == task.sim"]
    
    Sim -->|"passed to"| Robot
    Sim -->|"passed to"| Task
    
    Robot -->|"composed into"| Env
    Task -->|"composed into"| Env
    
    Env -.->|"validates"| Assertion["Assertion Check<br/>Line 227"]
```

This ensures that:
- Robot and task interact with the same physics world
- Object loading and manipulation occur in a single simulation
- State management functions correctly

The validation occurs in [panda_gym/envs/core.py:227]() with: `assert robot.sim == task.sim`

**Sources:** [panda_gym/envs/core.py:227](), [docs/custom/custom_env.rst:21-23]()

---

## Customization Workflow Summary

The typical workflow for creating a custom environment:

| Step | Action | Details | See Page |
|------|--------|---------|----------|
| 1 | **Design Task** | Define goal structure, objects needed, success criteria, reward function | [7.1](#7.1) |
| 2 | **Implement Task** | Extend `Task` class, implement 5 abstract methods | [7.1](#7.1) |
| 3 | **Design Robot** (optional) | Define control mode, action space, joint configuration | [7.2](#7.2) |
| 4 | **Implement Robot** (optional) | Extend `PyBulletRobot` class, implement 3 abstract methods | [7.2](#7.2) |
| 5 | **Compose Environment** | Create `RobotTaskEnv` subclass that instantiates robot + task | [7.3](#7.3) |
| 6 | **Test** | Run environment with random actions, verify behavior | [7.3](#7.3) |
| 7 | **Register** (optional) | Register with gymnasium for `gym.make()` compatibility | [3.3](#3.3) |

**Sources:** [docs/custom/custom_env.rst:1-46]()

---

## Key Design Principles

The customization system follows these design principles:

**Separation of Concerns**: Robot handles control and kinematics; Task handles goals and rewards; Environment handles composition and API compliance. This allows independent development and testing of each component.

**Shared Simulation**: Both robot and task reference the same `PyBullet` instance, enabling them to modify the same physics world while maintaining separate responsibilities.

**Goal-Conditioned Design**: The Task interface enforces goal-conditioned structure (`achieved_goal`, `desired_goal`) compatible with Hindsight Experience Replay (HER) and other goal-conditioned RL algorithms.

**Minimal Interface**: Abstract methods are kept minimal - only what varies between implementations. Common functionality is provided by base classes through concrete helper methods.

**Composition over Inheritance**: Environments are created by composing robot and task instances rather than through deep inheritance hierarchies.

**Sources:** [panda_gym/envs/core.py:12-347]()

---

## Next Steps

For detailed implementation guides:
- **[Creating Custom Tasks](#7.1)**: Implement the `Task` interface to define new manipulation objectives
- **[Creating Custom Robots](#7.2)**: Implement the `PyBulletRobot` interface for new robot models
- **[Creating Custom Environments](#7.3)**: Complete examples of composing robots and tasks into working environments

For working with existing components, see:
- **[Panda Robot](#4.2)**: Reference implementation showing end-effector and joint control
- **[Tasks Reference](#4.3)**: Six example task implementations demonstrating different complexity levels
- **[PyBullet Wrapper](#3.2)**: Simulation API used by robot and task implementations

**Sources:** [docs/custom/custom_env.rst:1-46]()

---

# Page: Creating Custom Tasks

# Creating Custom Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/custom/custom_task.rst](docs/custom/custom_task.rst)
- [docs/usage/train_with_sb3.rst](docs/usage/train_with_sb3.rst)
- [panda_gym/envs/core.py](panda_gym/envs/core.py)
- [panda_gym/envs/tasks/reach.py](panda_gym/envs/tasks/reach.py)

</details>



This page documents how to create custom manipulation tasks by implementing the `Task` interface. Tasks define the objectives, observations, goals, and reward functions for robotic manipulation problems. For information about implementing custom robots, see [Creating Custom Robots](#7.2). For composing custom tasks with robots into full environments, see [Creating Custom Environments](#7.3).

## Task Interface Overview

The `Task` abstract base class defines the contract that all task implementations must satisfy. It is located at [panda_gym/envs/core.py:159-195]() and requires five abstract methods to be implemented:

```mermaid
classDiagram
    class Task {
        <<abstract>>
        +PyBullet sim
        +np.ndarray goal
        +np_random
        __init__(sim)
        reset()* 
        get_obs()* np.ndarray
        get_achieved_goal()* np.ndarray
        get_goal() np.ndarray
        is_success(achieved_goal, desired_goal, info)* np.ndarray
        compute_reward(achieved_goal, desired_goal, info)* np.ndarray
    }
    
    class Reach {
        +str reward_type
        +float distance_threshold
        +callable get_ee_position
        +np.ndarray goal_range_low
        +np.ndarray goal_range_high
        __init__(sim, get_ee_position, reward_type, distance_threshold, goal_range)
        _create_scene()
        _sample_goal() np.ndarray
        reset()
        get_obs() np.ndarray
        get_achieved_goal() np.ndarray
        is_success(achieved_goal, desired_goal, info) np.ndarray
        compute_reward(achieved_goal, desired_goal, info) np.ndarray
    }
    
    class PyBullet {
        +create_sphere()
        +create_box()
        +create_table()
        +create_plane()
        +set_base_pose()
        +get_base_position()
        +no_rendering()
    }
    
    Task <|-- Reach : implements
    Task --> PyBullet : uses
    Reach --> PyBullet : uses
```

**Required Methods:**
| Method | Return Type | Purpose |
|--------|-------------|---------|
| `reset()` | `None` | Sample new goal and reset task state; must set `self.goal` |
| `get_obs()` | `np.ndarray` | Return task-specific observations (object states) |
| `get_achieved_goal()` | `np.ndarray` | Return the currently achieved goal state |
| `is_success(achieved_goal, desired_goal, info)` | `np.ndarray` | Determine if goal is achieved |
| `compute_reward(achieved_goal, desired_goal, info)` | `np.ndarray` | Calculate reward for current state |

**Inherited Properties:**
- `self.sim`: `PyBullet` simulation instance for creating and manipulating objects
- `self.goal`: Current goal state; must be set in `reset()`
- `self.np_random`: Random number generator for reproducible sampling

**Sources:** [panda_gym/envs/core.py:159-195]()

## Task Lifecycle and Integration

Tasks integrate with the `RobotTaskEnv` framework, which orchestrates their lifecycle. Understanding when each method is called is essential for correct implementation:

```mermaid
sequenceDiagram
    participant User
    participant RobotTaskEnv
    participant Task
    participant PyBullet
    
    Note over User,PyBullet: Environment Initialization
    User->>RobotTaskEnv: __init__(robot, task)
    RobotTaskEnv->>Task: __init__(sim)
    Task->>PyBullet: create_scene objects
    Note over Task: Constructor creates<br/>static scene elements
    
    Note over User,PyBullet: Episode Start
    User->>RobotTaskEnv: reset()
    RobotTaskEnv->>Task: reset()
    Task->>Task: _sample_goal()
    Task->>Task: self.goal = ...
    Task->>PyBullet: set_base_pose("target", goal)
    RobotTaskEnv->>Task: get_obs()
    Task-->>RobotTaskEnv: task_obs
    RobotTaskEnv->>Task: get_achieved_goal()
    Task-->>RobotTaskEnv: achieved_goal
    RobotTaskEnv->>Task: get_goal()
    Task-->>RobotTaskEnv: self.goal
    RobotTaskEnv->>Task: is_success(achieved, desired)
    Task-->>RobotTaskEnv: success_bool
    RobotTaskEnv-->>User: observation, info
    
    Note over User,PyBullet: Episode Step
    User->>RobotTaskEnv: step(action)
    RobotTaskEnv->>PyBullet: step()
    RobotTaskEnv->>Task: get_obs()
    Task-->>RobotTaskEnv: task_obs
    RobotTaskEnv->>Task: get_achieved_goal()
    Task-->>RobotTaskEnv: achieved_goal
    RobotTaskEnv->>Task: is_success(achieved, desired)
    Task-->>RobotTaskEnv: terminated
    RobotTaskEnv->>Task: compute_reward(achieved, desired, info)
    Task-->>RobotTaskEnv: reward
    RobotTaskEnv-->>User: obs, reward, terminated, truncated, info
```

**Key Integration Points:**

1. **Constructor (`__init__`)**: Called once during environment creation. Create static scene elements here (table, plane, objects). Use `self.sim.no_rendering()` context manager for efficiency.

2. **Episode Reset (`reset`)**: Called at the start of each episode. Sample `self.goal` and reset object positions. Must set `self.goal` attribute.

3. **Observation Collection**: `get_obs()` and `get_achieved_goal()` are called after every simulation step to construct the observation dictionary.

4. **Reward and Termination**: `compute_reward()` and `is_success()` are called after each step. The `info` parameter contains `{"is_success": bool}` from the success check.

**Sources:** [panda_gym/envs/core.py:276-286](), [panda_gym/envs/core.py:316-325]()

## Implementation Requirements

### Constructor Pattern

The constructor initializes the task and creates the static scene. Follow this pattern:

```mermaid
graph TB
    subgraph "Task Constructor Flow"
        A["__init__(sim, **params)"]
        B["super().__init__(sim)"]
        C["Store task-specific parameters"]
        D["Define goal sampling ranges"]
        E["with self.sim.no_rendering():"]
        F["_create_scene()"]
        G["create_plane()"]
        H["create_table()"]
        I["create task objects"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
```

**Example from Reach task:**
- Constructor at [panda_gym/envs/tasks/reach.py:10-25]()
- Stores `reward_type`, `distance_threshold`, `get_ee_position` callback
- Defines `goal_range_low` and `goal_range_high` for goal sampling
- Calls `_create_scene()` within `no_rendering()` context

**Common Parameters:**
| Parameter | Type | Purpose |
|-----------|------|---------|
| `sim` | `PyBullet` | Required simulation instance |
| `reward_type` | `str` | "sparse" or "dense" reward function |
| `distance_threshold` | `float` | Success distance threshold |
| `goal_range` | `float` | Range for goal sampling |

**Sources:** [panda_gym/envs/tasks/reach.py:10-25](), [docs/custom/custom_task.rst:32-36]()

### Reset Method

The `reset()` method must sample and set `self.goal`, then reset all dynamic objects:

```mermaid
graph LR
    A["reset()"] --> B["Sample self.goal"]
    B --> C["Reset object positions"]
    C --> D["Set goal visualization"]
    
    subgraph "Example: Reach Task"
        E["self.goal = self._sample_goal()"]
        F["sim.set_base_pose('target', self.goal, ...)"]
    end
    
    B -.-> E
    D -.-> F
```

**Requirements:**
1. Must set `self.goal` attribute (required by base class `get_goal()` method)
2. Use `self.np_random` for reproducible sampling (set by `RobotTaskEnv`)
3. Reset all movable object poses via `self.sim.set_base_pose()`
4. Update goal visualization if present

**Example from Reach:** [panda_gym/envs/tasks/reach.py:46-48]()
- Samples goal uniformly within defined range using `self.np_random.uniform()`
- Updates target sphere position to visualize goal

**Sources:** [panda_gym/envs/tasks/reach.py:46-53](), [docs/custom/custom_task.rst:38-42]()

### Observation Methods

Two methods provide observations: `get_obs()` for task-specific state and `get_achieved_goal()` for goal-conditioned learning:

```mermaid
graph TB
    subgraph "Observation Structure"
        A["RobotTaskEnv._get_obs()"]
        B["robot.get_obs()"]
        C["task.get_obs()"]
        D["task.get_achieved_goal()"]
        E["task.get_goal()"]
        
        F["Concatenate:<br/>robot_obs + task_obs"]
        G["observation dict:<br/>{observation, achieved_goal, desired_goal}"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    B --> F
    C --> F
    F --> G
    D --> G
    E --> G
```

**`get_obs()`:** Return task-specific observations
- Object positions, velocities, orientations
- May return empty array if no task-specific observation needed
- Example: Reach returns `np.array([])` [panda_gym/envs/tasks/reach.py:39-40]()

**`get_achieved_goal()`:** Return the achieved goal state
- Must match dimensionality of sampled goal
- Used for computing distances and rewards
- Example: Reach returns end-effector position [panda_gym/envs/tasks/reach.py:42-44]()

**Key Principle:** The achieved goal represents what the robot has accomplished, while the observation includes additional state information that may help learning.

**Sources:** [panda_gym/envs/core.py:265-274](), [panda_gym/envs/tasks/reach.py:39-44]()

### Success and Reward Methods

These methods define the task objective and learning signal:

```mermaid
graph TB
    subgraph "Success and Reward Logic"
        A["is_success(achieved, desired, info)"]
        B["Compute distance metric"]
        C["Compare to threshold"]
        D["Return bool array"]
        
        E["compute_reward(achieved, desired, info)"]
        F{"reward_type?"}
        G["Sparse: -1 if failed, 0 if success"]
        H["Dense: -distance"]
    end
    
    A --> B
    B --> C
    C --> D
    
    E --> F
    F -->|"sparse"| G
    F -->|"dense"| H
```

**`is_success(achieved_goal, desired_goal, info)`:**
- Returns `np.ndarray` of boolean values (supports vectorized environments)
- Typically checks if distance is below threshold
- Example: [panda_gym/envs/tasks/reach.py:55-57]()

**`compute_reward(achieved_goal, desired_goal, info)`:**
- Returns `np.ndarray` of float32 values
- Two common patterns:
  - **Sparse:** -1.0 if not successful, 0.0 if successful
  - **Dense:** Negative distance (closer is better)
- Example implementations: [panda_gym/envs/tasks/reach.py:59-64]()

**Info Parameter:** The `info` dictionary is passed from `RobotTaskEnv.step()` and contains `{"is_success": bool}`. Can be used for conditional reward calculation.

**Sources:** [panda_gym/envs/tasks/reach.py:55-64](), [docs/custom/custom_task.rst:54-62]()

## Scene Creation

Creating the simulation scene involves using the `PyBullet` wrapper API to instantiate objects:

```mermaid
graph TB
    subgraph "Common Scene Elements"
        A["create_plane(z_offset)"]
        B["create_table(length, width, height, x_offset)"]
        C["create_box(body_name, half_extents, mass, position)"]
        D["create_sphere(body_name, radius, mass, ghost, position, rgba_color)"]
        E["create_cylinder(body_name, radius, height, mass, position)"]
    end
    
    subgraph "Scene Setup Pattern"
        F["_create_scene()"]
        G["Create ground plane"]
        H["Create table/workspace"]
        I["Create manipulable objects"]
        J["Create goal visualization"]
    end
    
    F --> G
    G --> H
    H --> I
    I --> J
    
    G -.-> A
    H -.-> B
    I -.-> C
    I -.-> E
    J -.-> D
```

**Common Scene Setup Methods:**

| Method | Purpose | Example Usage |
|--------|---------|---------------|
| `create_plane(z_offset)` | Ground plane | `sim.create_plane(z_offset=-0.4)` |
| `create_table(...)` | Workspace table | `sim.create_table(length=1.1, width=0.7, height=0.4, x_offset=-0.3)` |
| `create_box(...)` | Rectangular object | Used in Push, Slide, Stack tasks |
| `create_sphere(...)` | Spherical object/target | Used in Reach for goal visualization |
| `create_cylinder(...)` | Cylindrical object | Used in Flip task |

**Ghost Objects:** Set `ghost=True` and `mass=0.0` for non-physical visualization markers (e.g., goal targets). Example at [panda_gym/envs/tasks/reach.py:30-37]().

**Best Practices:**
1. Create static elements (plane, table) in constructor
2. Use descriptive `body_name` for later reference
3. Wrap scene creation in `with self.sim.no_rendering():` for efficiency
4. Store body names as attributes if you need to manipulate them later

**Sources:** [panda_gym/envs/tasks/reach.py:27-37](), [docs/custom/custom_task.rst:35-36]()

## Goal Specification Patterns

Different tasks use different goal representations:

```mermaid
graph TB
    subgraph "Goal Types"
        A["Position Goals"]
        B["Orientation Goals"]
        C["Multi-Object Goals"]
        
        D["3D position: np.array([x, y, z])"]
        E["Quaternion: np.array([x, y, z, w])"]
        F["Concatenated: np.concatenate([pos1, pos2])"]
        
        A --> D
        B --> E
        C --> F
    end
    
    subgraph "Sampling Patterns"
        G["Uniform in Range"]
        H["np_random.uniform(low, high)"]
        
        I["Fixed Y/Z with Random X"]
        J["Constrained Sampling"]
        
        K["Two Independent Goals"]
        L["Per-object sampling"]
    end
    
    G --> H
    I --> J
    C --> K
    K --> L
```

**Position Goals (Reach, Push, Slide):**
- 3D position: `(x, y, z)`
- Sampled uniformly within workspace bounds
- Example: [panda_gym/envs/tasks/reach.py:50-53]()

**Orientation Goals (Flip):**
- Quaternion representation: `(x, y, z, w)`
- May involve random rotations around specific axes

**Multi-Object Goals (Stack):**
- Concatenated positions of multiple objects
- Each object sampled independently or with constraints

**Distance Calculation:**
The `panda_gym.utils.distance()` function is commonly used:
- Computes Euclidean distance for positions
- Handles both single samples and batched arrays
- Used in both `is_success()` and `compute_reward()`

**Sources:** [panda_gym/envs/tasks/reach.py:50-53](), [panda_gym/envs/tasks/reach.py:56]()

## Complete Implementation Example

Here is the structure of a complete task implementation, using Reach as a reference:

```mermaid
graph TB
    subgraph "Reach Task Implementation"
        A["class Reach(Task)"]
        
        B["Constructor"]
        C["Store: reward_type, distance_threshold, get_ee_position"]
        D["Define: goal_range_low, goal_range_high"]
        E["Call: _create_scene()"]
        
        F["_create_scene()"]
        G["create_plane, create_table"]
        H["create_sphere for goal visualization"]
        
        I["reset()"]
        J["Sample: self.goal = self._sample_goal()"]
        K["Update: set_base_pose('target', self.goal)"]
        
        L["_sample_goal()"]
        M["Return: np_random.uniform(low, high)"]
        
        N["get_obs()"]
        O["Return: np.array([])"]
        
        P["get_achieved_goal()"]
        Q["Return: get_ee_position()"]
        
        R["is_success()"]
        S["Compute: distance(achieved, desired)"]
        T["Return: d < distance_threshold"]
        
        U["compute_reward()"]
        V{"reward_type?"}
        W["Sparse: -(d > threshold)"]
        X["Dense: -d"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    
    A --> I
    I --> J
    J --> K
    
    A --> L
    L --> M
    
    A --> N
    N --> O
    
    A --> P
    P --> Q
    
    A --> R
    R --> S
    S --> T
    
    A --> U
    U --> V
    V --> W
    V --> X
```

**Full Implementation Reference:** [panda_gym/envs/tasks/reach.py:9-64]()

**Key Design Decisions in Reach:**
1. No task-specific observations (empty array) - robot state is sufficient
2. Achieved goal is end-effector position (via callback)
3. Goal sampling restricted to workspace bounds
4. Both sparse and dense reward options
5. Ghost sphere for goal visualization

**Sources:** [panda_gym/envs/tasks/reach.py:1-64]()

## Testing Custom Tasks

Test your task implementation independently before integration:

```mermaid
graph LR
    A["Create PyBullet sim"] --> B["Instantiate Task"]
    B --> C["Call reset()"]
    C --> D["Call get_obs()"]
    D --> E["Call get_achieved_goal()"]
    E --> F["Call is_success()"]
    F --> G["Call compute_reward()"]
    G --> H["Verify outputs"]
```

**Standalone Testing Pattern:**

Reference the example at [docs/custom/custom_task.rst:74-84]():

1. Create a `PyBullet` simulation with rendering
2. Instantiate your task class
3. Call `reset()` and verify `self.goal` is set
4. Call observation methods and check shapes
5. Call success and reward methods with test inputs
6. Visually verify scene in rendered window

**Validation Checklist:**
- [ ] `reset()` sets `self.goal` attribute
- [ ] `get_obs()` returns consistent shape array
- [ ] `get_achieved_goal()` matches goal dimensionality
- [ ] `is_success()` returns boolean array
- [ ] `compute_reward()` returns float32 array
- [ ] Scene objects are created and visible
- [ ] Goal visualization updates on reset

**Common Issues:**
- Forgetting to set `self.goal` in `reset()` causes runtime error in base class
- Mismatched array shapes between achieved_goal and desired_goal
- Not using `self.np_random` breaks reproducibility
- Creating scene outside `no_rendering()` context is inefficient

**Sources:** [docs/custom/custom_task.rst:68-84](), [panda_gym/envs/core.py:182-186]()

## Integration with RobotTaskEnv

Once your task is implemented, integrate it into an environment:

```mermaid
graph TB
    subgraph "Environment Composition"
        A["YourCustomEnv"]
        B["RobotTaskEnv.__init__()"]
        C["Panda robot"]
        D["YourTask"]
        
        E["Pass to parent"]
        F["RobotTaskEnv"]
        G["Handles gym.Env interface"]
        H["Combines robot + task observations"]
        I["Calls task.compute_reward()"]
    end
    
    A --> E
    E --> F
    C --> B
    D --> B
    F --> G
    F --> H
    F --> I
```

**Next Steps:**
- See [Creating Custom Environments](#7.3) for full environment creation
- See [Environment Registration System](#3.3) for registering with gymnasium
- See [Training with Reinforcement Learning](#6) for using your task with RL algorithms

**Sources:** [panda_gym/envs/core.py:197-264]()

---

**Related Pages:**
- [Tasks Reference](#4.3) - Examples of all built-in task implementations
- [Core Abstractions](#3.1) - Deep dive into Task, Robot, and RobotTaskEnv classes
- [Creating Custom Robots](#7.2) - Implementing new robot models
- [Creating Custom Environments](#7.3) - Composing custom tasks and robots

---

# Page: Creating Custom Robots

# Creating Custom Robots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [panda_gym/envs/core.py](panda_gym/envs/core.py)
- [panda_gym/envs/robots/panda.py](panda_gym/envs/robots/panda.py)

</details>



## Purpose and Scope

This document explains how to implement the `PyBulletRobot` interface to create custom robot models for use in panda-gym environments. Custom robots can then be combined with existing tasks or custom tasks (see [Creating Custom Tasks](#7.1)) to form complete environments (see [Creating Custom Environments](#7.3)).

The `PyBulletRobot` abstract base class defines the interface that all robots must implement. This page covers the required abstract methods, available helper methods, initialization patterns, and implementation considerations.

## PyBulletRobot Abstract Base Class

The `PyBulletRobot` class [panda_gym/envs/core.py:12-157]() serves as the foundation for all robot implementations in panda-gym. It provides a high-level interface for robot control while delegating low-level physics simulation to PyBullet.

### Class Structure

```mermaid
classDiagram
    class PyBulletRobot {
        <<abstract>>
        +PyBullet sim
        +str body_name
        +spaces.Space action_space
        +np.ndarray joint_indices
        +np.ndarray joint_forces
        +__init__(sim, body_name, file_name, base_position, action_space, joint_indices, joint_forces)
        +setup() void
        +set_action(action)* void
        +get_obs()* np.ndarray
        +reset()* void
        +get_link_position(link) np.ndarray
        +get_link_velocity(link) np.ndarray
        +get_joint_angle(joint) float
        +get_joint_velocity(joint) float
        +control_joints(target_angles) void
        +set_joint_angles(angles) void
        +inverse_kinematics(link, position, orientation) np.ndarray
    }
    
    class Panda {
        +bool block_gripper
        +str control_type
        +np.ndarray fingers_indices
        +np.ndarray neutral_joint_values
        +int ee_link
        +set_action(action) void
        +get_obs() np.ndarray
        +reset() void
        +ee_displacement_to_target_arm_angles(ee_displacement) np.ndarray
        +arm_joint_ctrl_to_target_arm_angles(arm_joint_ctrl) np.ndarray
        +get_fingers_width() float
        +get_ee_position() np.ndarray
        +get_ee_velocity() np.ndarray
        +set_joint_neutral() void
    }
    
    class PyBullet {
        +loadURDF()
        +control_joints()
        +set_joint_angles()
        +inverse_kinematics()
        +get_link_position()
        +get_joint_angle()
        +step()
    }
    
    PyBulletRobot <|-- Panda : implements
    PyBulletRobot --> PyBullet : uses
    Panda --> PyBullet : uses
```

**Sources:** [panda_gym/envs/core.py:12-157](), [panda_gym/envs/robots/panda.py:10-141]()

## Required Abstract Methods

Every robot implementation must implement three abstract methods that define the robot's behavior:

### set_action

```python
@abstractmethod
def set_action(self, action: np.ndarray) -> None:
    """Set the action. Must be called just before sim.step()."""
```

[panda_gym/envs/core.py:59-65]()

This method receives an action from the agent and translates it into low-level control commands for the robot. The action format and interpretation are defined by the robot's `action_space`.

**Responsibilities:**
- Parse the action array according to the robot's action space
- Compute target joint angles or end-effector positions
- Apply control commands via `control_joints()` or other control methods

### get_obs

```python
@abstractmethod
def get_obs(self) -> np.ndarray:
    """Return the observation associated to the robot."""
```

[panda_gym/envs/core.py:67-73]()

This method returns the robot's state observation that will be included in the environment observation dictionary.

**Responsibilities:**
- Query current robot state (positions, velocities, gripper state, etc.)
- Format state into a flat numpy array
- Return consistently sized observation vector

### reset

```python
@abstractmethod
def reset(self) -> None:
    """Reset the robot and return the observation."""
```

[panda_gym/envs/core.py:75-77]()

This method resets the robot to its initial state at the beginning of each episode.

**Responsibilities:**
- Set robot joints to neutral or starting configuration
- Clear any internal state if applicable
- Prepare robot for new episode

**Sources:** [panda_gym/envs/core.py:59-77]()

## Initialization Process

### Constructor Parameters

The `PyBulletRobot` constructor [panda_gym/envs/core.py:22-39]() requires the following parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `sim` | `PyBullet` | Simulation instance that manages physics |
| `body_name` | `str` | Unique identifier for the robot in the simulation |
| `file_name` | `str` | Path to the URDF file defining robot geometry and kinematics |
| `base_position` | `np.ndarray` | 3D position (x, y, z) where robot base is placed |
| `action_space` | `spaces.Space` | Gymnasium space defining valid actions |
| `joint_indices` | `np.ndarray` | Indices of controllable joints in the URDF |
| `joint_forces` | `np.ndarray` | Maximum forces for each controllable joint |

### Initialization Sequence

```mermaid
sequenceDiagram
    participant Subclass as "Custom Robot"
    participant Base as "PyBulletRobot.__init__"
    participant Sim as "PyBullet"
    
    Subclass->>Base: __init__(sim, body_name, file_name, ...)
    Base->>Base: Store parameters
    Base->>Sim: no_rendering() context
    activate Sim
    Base->>Base: _load_robot(file_name, base_position)
    Base->>Sim: loadURDF(body_name, fileName, basePosition, useFixedBase=True)
    Sim-->>Base: Robot loaded
    Base->>Subclass: setup()
    Note over Subclass: Optional: Configure friction,<br/>store link indices, etc.
    deactivate Sim
    Base->>Base: Store action_space, joint_indices, joint_forces
    Base-->>Subclass: Initialization complete
```

**Sources:** [panda_gym/envs/core.py:22-57]()

### The setup Method

The `setup()` method [panda_gym/envs/core.py:55-57]() is called after the URDF is loaded but before rendering is enabled. This is the appropriate place to:

- Configure friction properties for grippers or contact surfaces
- Store link indices for important robot parts
- Set initial joint configurations
- Perform any other post-loading setup

Example from Panda robot:

```python
# In __init__, after super().__init__(...):
self.sim.set_lateral_friction(self.body_name, self.fingers_indices[0], lateral_friction=1.0)
self.sim.set_lateral_friction(self.body_name, self.fingers_indices[1], lateral_friction=1.0)
self.sim.set_spinning_friction(self.body_name, self.fingers_indices[0], spinning_friction=0.001)
self.sim.set_spinning_friction(self.body_name, self.fingers_indices[1], spinning_friction=0.001)
```

[panda_gym/envs/robots/panda.py:47-50]()

**Sources:** [panda_gym/envs/core.py:55-57](), [panda_gym/envs/robots/panda.py:47-50]()

## Helper Methods Provided by Base Class

The `PyBulletRobot` base class provides several helper methods that wrap PyBullet simulation calls:

### State Query Methods

| Method | Purpose | Returns |
|--------|---------|---------|
| `get_link_position(link)` | Get 3D position of a link | `np.ndarray` (x, y, z) |
| `get_link_velocity(link)` | Get 3D velocity of a link | `np.ndarray` (vx, vy, vz) |
| `get_joint_angle(joint)` | Get current angle of a joint | `float` |
| `get_joint_velocity(joint)` | Get current velocity of a joint | `float` |

[panda_gym/envs/core.py:79-121]()

### Control Methods

| Method | Purpose | Parameters |
|--------|---------|------------|
| `control_joints(target_angles)` | Apply position control to joints | `target_angles`: array of target angles for controllable joints |
| `set_joint_angles(angles)` | Directly set joint positions (can cause collisions) | `angles`: array of joint angles |
| `inverse_kinematics(link, position, orientation)` | Compute IK for a link | `link`: link index<br/>`position`: (x, y, z)<br/>`orientation`: (x, y, z, w) quaternion |

[panda_gym/envs/core.py:123-156]()

These methods automatically use the stored `body_name`, `joint_indices`, and `joint_forces` attributes, simplifying implementation.

**Sources:** [panda_gym/envs/core.py:79-156]()

## Reference Implementation: Panda Robot

The `Panda` class [panda_gym/envs/robots/panda.py:10-141]() demonstrates a complete robot implementation with two control modes.

### Class Architecture

```mermaid
graph TB
    subgraph "Panda Robot Configuration"
        CONFIG["Configuration Parameters<br/>• block_gripper: bool<br/>• control_type: 'ee' | 'joints'<br/>• base_position: np.ndarray"]
    end
    
    subgraph "Action Processing"
        ACTION["action: np.ndarray<br/>(3 or 4 for 'ee')<br/>(7 or 8 for 'joints')"]
        CLIP["Clip to action_space"]
        
        BRANCH{"control_type?"}
        
        EE["ee_displacement_to_target_arm_angles()<br/>• Scale displacement by 0.05<br/>• Get current ee_position<br/>• Compute target_ee_position<br/>• Call inverse_kinematics()"]
        
        JOINTS["arm_joint_ctrl_to_target_arm_angles()<br/>• Scale control by 0.05<br/>• Get current joint angles<br/>• Add control to angles"]
        
        GRIPPER["Gripper Control<br/>• Extract fingers_ctrl from action[-1]<br/>• Scale by 0.2<br/>• Add to current width"]
        
        CONTROL["control_joints(target_angles)<br/>Concatenate arm angles + finger widths"]
    end
    
    subgraph "Observation"
        OBS["get_obs()<br/>• get_ee_position(): (x, y, z)<br/>• get_ee_velocity(): (vx, vy, vz)<br/>• get_fingers_width(): width<br/>• Concatenate into array"]
    end
    
    CONFIG --> ACTION
    ACTION --> CLIP
    CLIP --> BRANCH
    BRANCH -->|"ee"| EE
    BRANCH -->|"joints"| JOINTS
    EE --> GRIPPER
    JOINTS --> GRIPPER
    GRIPPER --> CONTROL
    
    style BRANCH fill:#f9f9f9
    style EE fill:#f0f0f0
    style JOINTS fill:#f0f0f0
```

**Sources:** [panda_gym/envs/robots/panda.py:52-141]()

### Constructor Implementation

The Panda constructor [panda_gym/envs/robots/panda.py:21-42]() demonstrates key patterns:

```python
def __init__(
    self,
    sim: PyBullet,
    block_gripper: bool = False,
    base_position: Optional[np.ndarray] = None,
    control_type: str = "ee",
) -> None:
    base_position = base_position if base_position is not None else np.zeros(3)
    self.block_gripper = block_gripper
    self.control_type = control_type
    
    # Determine action space dimensions based on control type and gripper
    n_action = 3 if self.control_type == "ee" else 7
    n_action += 0 if self.block_gripper else 1
    action_space = spaces.Box(-1.0, 1.0, shape=(n_action,), dtype=np.float32)
    
    # Call parent constructor with robot-specific parameters
    super().__init__(
        sim,
        body_name="panda",
        file_name="franka_panda/panda.urdf",
        base_position=base_position,
        action_space=action_space,
        joint_indices=np.array([0, 1, 2, 3, 4, 5, 6, 9, 10]),  # 7 arm + 2 fingers
        joint_forces=np.array([87.0, 87.0, 87.0, 87.0, 12.0, 120.0, 120.0, 170.0, 170.0]),
    )
```

**Key patterns:**
1. Define configuration parameters that affect action space dimensionality
2. Compute action space based on control options
3. Specify joint indices for all controllable joints (arms + grippers)
4. Provide appropriate force limits for each joint

**Sources:** [panda_gym/envs/robots/panda.py:21-42]()

### set_action Implementation

The Panda robot supports two control modes, implemented in `set_action` [panda_gym/envs/robots/panda.py:52-70]():

#### End-Effector Control Mode

When `control_type == "ee"`, the action represents displacement in Cartesian space:

```python
if self.control_type == "ee":
    ee_displacement = action[:3]
    target_arm_angles = self.ee_displacement_to_target_arm_angles(ee_displacement)
```

The `ee_displacement_to_target_arm_angles` method [panda_gym/envs/robots/panda.py:72-92]():
1. Scales displacement by 0.05 to limit movement per step
2. Computes target end-effector position from current position + displacement
3. Clips z-coordinate to prevent going below table
4. Uses inverse kinematics to find joint angles that achieve target position
5. Returns first 7 angles (arm joints only)

#### Joint Control Mode

When `control_type == "joints"`, the action directly controls joint angles:

```python
else:
    arm_joint_ctrl = action[:7]
    target_arm_angles = self.arm_joint_ctrl_to_target_arm_angles(arm_joint_ctrl)
```

The `arm_joint_ctrl_to_target_arm_angles` method [panda_gym/envs/robots/panda.py:94-107]():
1. Scales control by 0.05 to limit movement per step
2. Adds control to current joint angles
3. Returns target joint angles

#### Gripper Control

Both modes append gripper control when `block_gripper == False`:

```python
if self.block_gripper:
    target_fingers_width = 0
else:
    fingers_ctrl = action[-1] * 0.2  # limit maximum change
    fingers_width = self.get_fingers_width()
    target_fingers_width = fingers_width + fingers_ctrl

target_angles = np.concatenate((target_arm_angles, [target_fingers_width / 2, target_fingers_width / 2]))
self.control_joints(target_angles=target_angles)
```

**Sources:** [panda_gym/envs/robots/panda.py:52-92](), [panda_gym/envs/robots/panda.py:94-107]()

### get_obs Implementation

The observation includes end-effector state and optionally gripper width [panda_gym/envs/robots/panda.py:109-119]():

```python
def get_obs(self) -> np.ndarray:
    ee_position = np.array(self.get_ee_position())
    ee_velocity = np.array(self.get_ee_velocity())
    
    if not self.block_gripper:
        fingers_width = self.get_fingers_width()
        observation = np.concatenate((ee_position, ee_velocity, [fingers_width]))
    else:
        observation = np.concatenate((ee_position, ee_velocity))
    
    return observation
```

This produces:
- 7-dimensional observation when gripper is free: (x, y, z, vx, vy, vz, width)
- 6-dimensional observation when gripper is blocked: (x, y, z, vx, vy, vz)

**Sources:** [panda_gym/envs/robots/panda.py:109-119](), [panda_gym/envs/robots/panda.py:134-140]()

### reset Implementation

The reset method restores the robot to its neutral pose [panda_gym/envs/robots/panda.py:121-126]():

```python
def reset(self) -> None:
    self.set_joint_neutral()

def set_joint_neutral(self) -> None:
    """Set the robot to its neutral pose."""
    self.set_joint_angles(self.neutral_joint_values)
```

The `neutral_joint_values` are defined in `__init__` [panda_gym/envs/robots/panda.py:45]():
```python
self.neutral_joint_values = np.array([0.00, 0.41, 0.00, -1.85, 0.00, 2.26, 0.79, 0.00, 0.00])
```

**Sources:** [panda_gym/envs/robots/panda.py:45](), [panda_gym/envs/robots/panda.py:121-126]()

## Implementation Checklist

When creating a custom robot, follow this checklist:

### 1. Robot Configuration

- [ ] Obtain or create a URDF file for your robot
- [ ] Identify controllable joint indices from the URDF
- [ ] Determine appropriate force limits for each joint
- [ ] Define neutral/starting joint configuration
- [ ] Choose base position in the environment

### 2. Action Space Design

- [ ] Decide on control type(s) your robot will support
- [ ] Determine action space dimensionality
- [ ] Define action space bounds (typically [-1, 1])
- [ ] Document action format for users

### 3. Constructor Implementation

```python
class MyRobot(PyBulletRobot):
    def __init__(self, sim: PyBullet, ...) -> None:
        # 1. Process configuration parameters
        # 2. Define action_space
        # 3. Call super().__init__() with:
        #    - sim
        #    - body_name (unique identifier)
        #    - file_name (URDF path)
        #    - base_position
        #    - action_space
        #    - joint_indices
        #    - joint_forces
        # 4. Store important link/joint indices
        # 5. Configure friction if needed
```

### 4. Abstract Method Implementation

```python
def set_action(self, action: np.ndarray) -> None:
    # 1. Copy and clip action to action_space
    # 2. Parse action components
    # 3. Compute target joint angles
    # 4. Call self.control_joints(target_angles)

def get_obs(self) -> np.ndarray:
    # 1. Query robot state via helper methods
    # 2. Format as flat numpy array
    # 3. Return consistently sized observation

def reset(self) -> None:
    # 1. Restore robot to neutral pose
    # 2. Use self.set_joint_angles() or similar
```

### 5. Optional Helper Methods

Consider implementing helper methods for:
- Computing inverse kinematics for specific links
- Retrieving end-effector or gripper state
- Handling multiple control modes
- Converting between control representations

**Sources:** [panda_gym/envs/core.py:12-157](), [panda_gym/envs/robots/panda.py:10-141]()

## Integration with RobotTaskEnv

Once implemented, your custom robot integrates with the environment framework through `RobotTaskEnv`:

```mermaid
sequenceDiagram
    participant Env as "RobotTaskEnv"
    participant Robot as "Custom Robot"
    participant Task as "Task"
    participant Sim as "PyBullet"
    
    Note over Env,Sim: Initialization
    Env->>Robot: __init__(sim, ...)
    Robot->>Sim: Load URDF
    Env->>Task: __init__(sim)
    
    Note over Env,Sim: Episode Start
    Env->>Robot: reset()
    Robot->>Sim: set_joint_angles(neutral_values)
    Env->>Task: reset()
    Env->>Robot: get_obs()
    Robot->>Sim: Query state
    Robot-->>Env: robot_obs
    
    Note over Env,Sim: Step Loop
    Env->>Robot: set_action(action)
    Robot->>Sim: control_joints(target_angles)
    Env->>Sim: step()
    Note over Sim: Physics simulation
    Env->>Robot: get_obs()
    Robot->>Sim: Query state
    Robot-->>Env: robot_obs
    Env->>Task: get_achieved_goal()
    Env->>Task: compute_reward()
```

The `RobotTaskEnv` class [panda_gym/envs/core.py:197-346]():
1. Stores robot and task instances
2. Calls `robot.reset()` during episode reset
3. Calls `robot.set_action(action)` before simulation step
4. Calls `robot.get_obs()` to construct observations
5. Combines robot observations with task observations

Your robot implementation only needs to focus on its own state and control, while `RobotTaskEnv` handles the full environment lifecycle.

**Sources:** [panda_gym/envs/core.py:197-346]()

## Key Considerations

### Action Scaling

Both Panda control modes scale actions to limit maximum change per step:
- End-effector displacement: scaled by 0.05 [panda_gym/envs/robots/panda.py:81]()
- Joint angle control: scaled by 0.05 [panda_gym/envs/robots/panda.py:103]()
- Gripper control: scaled by 0.2 [panda_gym/envs/robots/panda.py:65]()

This ensures smooth, stable control and prevents large, unrealistic movements. Choose scaling factors appropriate for your robot's dynamics.

### Observation Consistency

The `get_obs()` method must return a consistently sized array across all episodes and timesteps. The observation space is determined during `RobotTaskEnv` initialization by calling `reset()` and inspecting the returned observation shape [panda_gym/envs/core.py:233-243]().

### URDF Requirements

Your URDF file must:
- Define all robot links and joints with accurate geometry
- Use `useFixedBase=True` for stationary robots [panda_gym/envs/core.py:52]()
- Include collision geometry for interaction with objects
- Specify joint limits and dynamics

### Joint Indexing

Joint indices in `joint_indices` must correspond to the joint ordering in your URDF file. The PyBullet simulation uses these indices when applying control commands. For the Panda robot, indices [0-6] are arm joints and [9-10] are finger joints [panda_gym/envs/robots/panda.py:40]().

### Friction Configuration

For robots with grippers, configure appropriate friction:
- `set_lateral_friction()` for grip strength
- `set_spinning_friction()` for rotational resistance

The Panda uses high lateral friction (1.0) and low spinning friction (0.001) on finger links [panda_gym/envs/robots/panda.py:47-50]().

**Sources:** [panda_gym/envs/core.py:22-57](), [panda_gym/envs/robots/panda.py:40](), [panda_gym/envs/robots/panda.py:47-50](), [panda_gym/envs/robots/panda.py:65](), [panda_gym/envs/robots/panda.py:81](), [panda_gym/envs/robots/panda.py:103]()

---

# Page: Creating Custom Environments

# Creating Custom Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/custom/custom_env.rst](docs/custom/custom_env.rst)
- [docs/usage/advanced_rendering.rst](docs/usage/advanced_rendering.rst)
- [docs/usage/environments.rst](docs/usage/environments.rst)
- [docs/usage/manual_control.rst](docs/usage/manual_control.rst)
- [docs/usage/save_restore_state.rst](docs/usage/save_restore_state.rst)
- [panda_gym/envs/core.py](panda_gym/envs/core.py)
- [panda_gym/envs/panda_tasks.py](panda_gym/envs/panda_tasks.py)
- [test/pybullet_test.py](test/pybullet_test.py)

</details>



This page explains how to compose robots and tasks into new `RobotTaskEnv` environments in panda-gym. For creating custom tasks, see [Creating Custom Tasks](#7.1). For creating custom robots, see [Creating Custom Robots](#7.2).

## Overview

A custom environment combines a robot implementation with a task definition through the `RobotTaskEnv` base class. The environment handles the orchestration of observations, actions, rewards, and episode management by delegating to the robot and task components.

```mermaid
graph LR
    subgraph "Your Custom Environment"
        ENV["MyCustomEnv<br/>(inherits RobotTaskEnv)"]
    end
    
    subgraph "Components"
        SIM["PyBullet<br/>(simulation instance)"]
        ROBOT["Robot Implementation<br/>(PyBulletRobot subclass)"]
        TASK["Task Implementation<br/>(Task subclass)"]
    end
    
    subgraph "Base Classes"
        RTE["RobotTaskEnv<br/>panda_gym.envs.core"]
        GYM["gymnasium.Env"]
    end
    
    ENV -->|"instantiates"| SIM
    ENV -->|"instantiates"| ROBOT
    ENV -->|"instantiates"| TASK
    ENV -->|"calls super().__init__"| RTE
    RTE -->|"inherits from"| GYM
    ROBOT -->|"uses"| SIM
    TASK -->|"uses"| SIM
```

Sources: [panda_gym/envs/core.py:197-347](), [docs/custom/custom_env.rst:1-46]()

## The RobotTaskEnv Class

The `RobotTaskEnv` class provides the gymnasium interface and coordinates interactions between the robot and task. It handles:

- **Observation Space Construction**: Combines robot observations, task observations, achieved goal, and desired goal into a `spaces.Dict`
- **Action Space**: Uses the robot's action space
- **Episode Management**: Delegates `reset()` to robot and task
- **Step Logic**: Calls `robot.set_action()`, advances simulation, collects observations, computes rewards
- **State Management**: Supports `save_state()` and `restore_state()` for lookahead search
- **Rendering**: Configures camera parameters and delegates to PyBullet

```mermaid
graph TB
    subgraph "RobotTaskEnv Methods"
        INIT["__init__(robot, task, render_params)"]
        RESET["reset()"]
        STEP["step(action)"]
        GETOBS["_get_obs()"]
        RENDER["render()"]
        SAVE["save_state()"]
        RESTORE["restore_state(state_id)"]
    end
    
    subgraph "Delegates to Robot"
        R_RESET["robot.reset()"]
        R_SETACTION["robot.set_action(action)"]
        R_GETOBS["robot.get_obs()"]
    end
    
    subgraph "Delegates to Task"
        T_RESET["task.reset()"]
        T_GETOBS["task.get_obs()"]
        T_GETGOAL["task.get_achieved_goal()"]
        T_REWARD["task.compute_reward()"]
        T_SUCCESS["task.is_success()"]
    end
    
    subgraph "Simulation"
        SIM_STEP["sim.step()"]
        SIM_SAVE["sim.save_state()"]
        SIM_RESTORE["sim.restore_state()"]
    end
    
    RESET --> R_RESET
    RESET --> T_RESET
    
    STEP --> R_SETACTION
    STEP --> SIM_STEP
    STEP --> GETOBS
    STEP --> T_REWARD
    STEP --> T_SUCCESS
    
    GETOBS --> R_GETOBS
    GETOBS --> T_GETOBS
    GETOBS --> T_GETGOAL
    
    SAVE --> SIM_SAVE
    RESTORE --> SIM_RESTORE
```

Sources: [panda_gym/envs/core.py:197-347]()

## Creating a Custom Environment

### Basic Structure

To create a custom environment, inherit from `RobotTaskEnv` and instantiate a `PyBullet` simulation, a robot, and a task in the `__init__` method:

```python
from panda_gym.envs.core import RobotTaskEnv
from panda_gym.pybullet import PyBullet

class MyCustomEnv(RobotTaskEnv):
    def __init__(
        self,
        render_mode: str = "rgb_array",
        reward_type: str = "sparse",
        control_type: str = "ee",
        renderer: str = "Tiny",
        # ... other parameters
    ) -> None:
        # 1. Create simulation instance
        sim = PyBullet(render_mode=render_mode, renderer=renderer)
        
        # 2. Instantiate robot
        robot = MyRobot(sim, control_type=control_type)
        
        # 3. Instantiate task
        task = MyTask(sim, reward_type=reward_type)
        
        # 4. Call parent constructor
        super().__init__(robot, task)
```

**Important**: The robot and task must share the same `PyBullet` simulation instance. The `RobotTaskEnv` constructor verifies this at [panda_gym/envs/core.py:227]().

Sources: [docs/custom/custom_env.rst:9-26](), [panda_gym/envs/core.py:215-226]()

### Constructor Parameters

The `RobotTaskEnv.__init__()` method accepts the following parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `robot` | `PyBulletRobot` | Required | Robot implementation instance |
| `task` | `Task` | Required | Task implementation instance |
| `render_width` | `int` | 720 | Width of rendered images |
| `render_height` | `int` | 480 | Height of rendered images |
| `render_target_position` | `np.ndarray` | `[0., 0., 0.]` | Camera target position (x, y, z) |
| `render_distance` | `float` | 1.4 | Camera distance from target |
| `render_yaw` | `float` | 45 | Camera yaw angle in degrees |
| `render_pitch` | `float` | -30 | Camera pitch angle in degrees |
| `render_roll` | `float` | 0 | Camera roll angle in degrees |

You should expose these parameters in your custom environment's constructor and pass them to `super().__init__()` to allow users to customize rendering.

Sources: [panda_gym/envs/core.py:197-226]()

## Real-World Examples

### PandaReachEnv

The `PandaReachEnv` is the simplest environment, combining the Panda robot with the Reach task:

```mermaid
graph LR
    subgraph "PandaReachEnv Implementation"
        INIT["__init__()"]
    end
    
    subgraph "Component Instantiation"
        SIM["PyBullet(render_mode, renderer)"]
        ROBOT["Panda(sim, block_gripper=True,<br/>base_position=[-0.6, 0.0, 0.0],<br/>control_type)"]
        TASK["Reach(sim, reward_type,<br/>get_ee_position=robot.get_ee_position)"]
    end
    
    subgraph "Parent Constructor"
        SUPER["super().__init__(robot, task,<br/>render_width, render_height, ...)"]
    end
    
    INIT --> SIM
    INIT --> ROBOT
    INIT --> TASK
    INIT --> SUPER
    
    ROBOT -->|"requires"| SIM
    TASK -->|"requires"| SIM
```

**Key Configuration**:
- `block_gripper=True`: Gripper is fixed (not needed for reaching)
- `base_position=[-0.6, 0.0, 0.0]`: Robot positioned on table
- `get_ee_position=robot.get_ee_position`: Task receives robot's end-effector position callback

Sources: [panda_gym/envs/panda_tasks.py:167-214]()

### PandaPickAndPlaceEnv

The `PandaPickAndPlaceEnv` requires gripper control:

```mermaid
graph LR
    subgraph "PandaPickAndPlaceEnv Implementation"
        INIT["__init__()"]
    end
    
    subgraph "Component Instantiation"
        SIM["PyBullet(render_mode, renderer)"]
        ROBOT["Panda(sim, block_gripper=False,<br/>base_position=[-0.6, 0.0, 0.0],<br/>control_type)"]
        TASK["PickAndPlace(sim, reward_type)"]
    end
    
    subgraph "Parent Constructor"
        SUPER["super().__init__(robot, task,<br/>render_width, render_height, ...)"]
    end
    
    INIT --> SIM
    INIT --> ROBOT
    INIT --> TASK
    INIT --> SUPER
    
    ROBOT -->|"requires"| SIM
    TASK -->|"requires"| SIM
```

**Key Configuration**:
- `block_gripper=False`: Gripper control enabled for grasping

Sources: [panda_gym/envs/panda_tasks.py:67-114]()

### Complete Example Structure

All environment implementations in panda-gym follow this pattern from [panda_gym/envs/panda_tasks.py:1-315]():

| Environment Class | Robot Config | Task | Episode Length |
|------------------|--------------|------|----------------|
| `PandaReachEnv` | `block_gripper=True` | `Reach` | 50 steps |
| `PandaPushEnv` | `block_gripper=True` | `Push` | 50 steps |
| `PandaSlideEnv` | `block_gripper=True` | `Slide` | 50 steps |
| `PandaPickAndPlaceEnv` | `block_gripper=False` | `PickAndPlace` | 50 steps |
| `PandaStackEnv` | `block_gripper=False` | `Stack` | 100 steps |
| `PandaFlipEnv` | `block_gripper=False` | `Flip` | 50 steps |

Each class exposes these constructor parameters:
- `render_mode`: `"human"` or `"rgb_array"`
- `reward_type`: `"sparse"` or `"dense"`
- `control_type`: `"ee"` or `"joints"`
- `renderer`: `"Tiny"` or `"OpenGL"`
- Render configuration parameters

Sources: [panda_gym/envs/panda_tasks.py:1-315]()

## Observation and Action Spaces

The `RobotTaskEnv` automatically constructs spaces based on robot and task:

```mermaid
graph TB
    subgraph "Space Construction During __init__"
        RESET["reset() called to get sample observation"]
        CONSTRUCT["observation_space constructed"]
        ACTION["action_space = robot.action_space"]
    end
    
    subgraph "Observation Space Structure"
        DICT["spaces.Dict"]
        OBS["'observation': Box(-10, 10, shape=...)"]
        ACHIEVED["'achieved_goal': Box(-10, 10, shape=...)"]
        DESIRED["'desired_goal': Box(-10, 10, shape=...)"]
    end
    
    subgraph "Observation Components"
        ROBOT_OBS["robot.get_obs()"]
        TASK_OBS["task.get_obs()"]
        CONCAT["np.concatenate"]
        ACHIEVED_GOAL["task.get_achieved_goal()"]
        DESIRED_GOAL["task.get_goal()"]
    end
    
    RESET --> CONSTRUCT
    CONSTRUCT --> DICT
    DICT --> OBS
    DICT --> ACHIEVED
    DICT --> DESIRED
    
    OBS --> CONCAT
    CONCAT --> ROBOT_OBS
    CONCAT --> TASK_OBS
    ACHIEVED --> ACHIEVED_GOAL
    DESIRED --> DESIRED_GOAL
```

The observation space is goal-conditioned by design, enabling Hindsight Experience Replay (HER) for RL training. All observations are clipped to `[-10.0, 10.0]` bounds.

Sources: [panda_gym/envs/core.py:233-244](), [panda_gym/envs/core.py:265-274]()

## Testing Your Environment

After creating your custom environment, test it with basic interactions:

```python
# Instantiate environment
env = MyCustomEnv(render_mode="human")

# Reset and get initial observation
observation, info = env.reset()

# Run episode
for _ in range(1000):
    action = env.action_space.sample()  # or use custom policy
    observation, reward, terminated, truncated, info = env.step(action)
    
    if terminated or truncated:
        observation, info = env.reset()

env.close()
```

**Verify**:
1. `observation` is a dict with keys: `"observation"`, `"achieved_goal"`, `"desired_goal"`
2. `reward` is computed correctly by your task
3. `info["is_success"]` indicates task completion
4. Rendering displays correctly if `render_mode="human"`

Sources: [docs/custom/custom_env.rst:28-45]()

## Advanced Configuration

### Custom Render Parameters

You can expose custom render parameters in your environment constructor:

```python
class MyCustomEnv(RobotTaskEnv):
    def __init__(
        self,
        render_mode: str = "rgb_array",
        # ... other params
        render_width: int = 720,
        render_height: int = 480,
        render_target_position: Optional[np.ndarray] = None,
        render_distance: float = 1.4,
        render_yaw: float = 45,
        render_pitch: float = -30,
        render_roll: float = 0,
    ) -> None:
        sim = PyBullet(render_mode=render_mode, renderer=renderer)
        robot = MyRobot(sim)
        task = MyTask(sim)
        
        super().__init__(
            robot,
            task,
            render_width=render_width,
            render_height=render_height,
            render_target_position=render_target_position,
            render_distance=render_distance,
            render_yaw=render_yaw,
            render_pitch=render_pitch,
            render_roll=render_roll,
        )
```

This allows users to customize the camera view when rendering. See [Advanced Rendering](#5.2) for details on render parameters.

Sources: [panda_gym/envs/panda_tasks.py:37-64](), [panda_gym/envs/core.py:215-263]()

### State Management

Your custom environment automatically inherits state save/restore functionality:

```python
env = MyCustomEnv(render_mode="rgb_array")
observation, _ = env.reset()

# Save current state
state_id = env.save_state()

# Take some actions
env.step(action1)
env.step(action2)

# Restore to saved state
env.restore_state(state_id)

# Clean up
env.remove_state(state_id)
```

The `RobotTaskEnv` saves both the PyBullet simulation state and the task's goal. This is useful for planning algorithms that require lookahead search.

Sources: [panda_gym/envs/core.py:288-314](), [docs/usage/save_restore_state.rst:1-42]()

## Registering with Gymnasium

To make your environment available via `gym.make()`, register it with gymnasium:

```python
from gymnasium.envs.registration import register

register(
    id="MyCustomEnv-v0",
    entry_point="my_package.my_module:MyCustomEnv",
    max_episode_steps=50,
)
```

Then users can instantiate it with:

```python
import gymnasium as gym
env = gym.make("MyCustomEnv-v0", render_mode="human")
```

For variant generation (e.g., dense vs. sparse, ee vs. joints), see [Environment Registration System](#3.3).

Sources: [panda_gym/envs/core.py:1-347]()

## Summary

Creating a custom environment requires:

1. **Define Robot**: Implement `PyBulletRobot` interface (see [Creating Custom Robots](#7.2))
2. **Define Task**: Implement `Task` interface (see [Creating Custom Tasks](#7.1))
3. **Create Environment Class**: Inherit from `RobotTaskEnv`
4. **Instantiate Components**: Create `PyBullet`, robot, and task in `__init__`
5. **Call Parent Constructor**: Pass robot and task to `super().__init__()`
6. **Optional Registration**: Register with gymnasium for `gym.make()` support

The `RobotTaskEnv` base class handles all gymnasium API requirements, observation/action space construction, and episode management automatically.

Sources: [panda_gym/envs/core.py:197-347](), [panda_gym/envs/panda_tasks.py:1-315](), [docs/custom/custom_env.rst:1-46]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [docs/conf.py](docs/conf.py)
- [docs/guide/install.rst](docs/guide/install.rst)
- [docs/index.rst](docs/index.rst)
- [panda_gym/__init__.py](panda_gym/__init__.py)
- [panda_gym/version.txt](panda_gym/version.txt)
- [setup.py](setup.py)
- [test/envs_test.py](test/envs_test.py)
- [test/save_and_restore_test.py](test/save_and_restore_test.py)
- [test/seed_test.py](test/seed_test.py)

</details>



This page provides an overview of the development infrastructure for contributors to panda-gym. It covers the development environment setup, quality assurance pipeline, test suite organization, and continuous integration workflow.

For detailed information about specific aspects:
- Test suite structure and CI/CD pipeline details: see [Testing Infrastructure](#8.1)
- Sphinx configuration and documentation generation: see [Documentation System](#8.2)
- Package metadata, dependencies, and PyPI publishing: see [Package Distribution](#8.3)

## Development Environment Setup

The development environment requires additional dependencies beyond the standard installation. The package provides an `extras_require` section in `setup.py` that installs all development tools:

```bash
git clone https://github.com/qgallouedec/panda-gym/
cd panda-gym
pip install -e .[develop]
```

This installs the package in editable mode (`-e`) and adds the development dependencies defined in [setup.py:24-25]().

| Tool | Purpose | Version/Config |
|------|---------|----------------|
| `pytest-cov` | Test execution and coverage reporting | Used with `--cov` flag |
| `black` | Code formatting | Line length: 127 |
| `isort` | Import sorting | Line length: 127, profile: black |
| `pytype` | Static type checking | Runs on `panda_gym/` directory |
| `sphinx` | Documentation generation | See [Documentation System](#8.2) |
| `sphinx-rtd-theme` | Documentation theme | Read the Docs theme |

**Sources:** [setup.py:24-26](), [.github/workflows/build.yml:48-70]()

## Quality Assurance Pipeline

### Diagram: Development Tools and Their Execution Context

```mermaid
graph TB
    subgraph "Local Development"
        DEV["Developer"]
        LOCAL_TEST["pytest<br/>Local Testing"]
        LOCAL_FORMAT["black + isort<br/>Manual Formatting"]
        LOCAL_TYPE["pytype<br/>Optional Type Check"]
        LOCAL_DOCS["make html<br/>Local Doc Build"]
    end
    
    subgraph "CI Pipeline (GitHub Actions)"
        subgraph "All Matrix Combinations"
            MATRIX["4 OS × 4 Python versions<br/>15 total combinations"]
            PYTEST["pytest --cov<br/>Test Execution"]
            COVERAGE_XML["coverage.xml<br/>Coverage Report"]
        end
        
        subgraph "Ubuntu 3.10 Only"
            ARTIFACT["Upload Artifact<br/>coverage-report"]
            DEV_INSTALL["pip install -e .[develop]"]
            PYTYPE["pytype panda_gym"]
            CODESTYLE["black --check<br/>isort --check"]
            MAKEDOCS["make html"]
            CODECOV["codecov/codecov-action@v4"]
        end
    end
    
    subgraph "External Services"
        GH_ARTIFACTS["GitHub Artifacts"]
        CODECOV_SERVICE["Codecov Service"]
    end
    
    DEV -->|"commits & pushes"| MATRIX
    
    MATRIX --> PYTEST
    PYTEST --> COVERAGE_XML
    
    COVERAGE_XML --> ARTIFACT
    COVERAGE_XML --> DEV_INSTALL
    
    ARTIFACT --> GH_ARTIFACTS
    
    DEV_INSTALL --> PYTYPE
    DEV_INSTALL --> CODESTYLE
    DEV_INSTALL --> MAKEDOCS
    DEV_INSTALL --> CODECOV
    
    CODECOV --> CODECOV_SERVICE
    
    DEV -.->|"optional local run"| LOCAL_TEST
    DEV -.->|"before commit"| LOCAL_FORMAT
    DEV -.->|"optional"| LOCAL_TYPE
    DEV -.->|"test docs"| LOCAL_DOCS
```

The quality assurance pipeline enforces code quality through automated checks. The full test suite runs on all platform/Python combinations, but expensive quality checks (type checking, style checking, documentation building) run only on Ubuntu with Python 3.10 to optimize CI runtime.

**Sources:** [.github/workflows/build.yml:6-81]()

### Code Style Enforcement

Code style is enforced through `black` and `isort` with consistent configuration:

- **Line length:** 127 characters for both tools
- **isort profile:** `black` (ensures compatibility)
- **Checked paths:** `panda_gym` and `test` directories
- **Mode:** `--check` in CI (fail on violations), auto-fix locally

The CI pipeline executes these checks at [.github/workflows/build.yml:60-64]():
```bash
black -l 127 --check panda_gym test
isort -l 127 --profile black --check panda_gym test
```

**Sources:** [.github/workflows/build.yml:59-64]()

### Static Type Checking

Type checking is performed using `pytype`, Google's static analyzer for Python. It runs only on the main package directory (`panda_gym`), not on tests:

- **Execution:** [.github/workflows/build.yml:54-57]()
- **Scope:** `panda_gym/` directory only
- **Platform:** Ubuntu 3.10 only (pytype has platform-specific behavior)

**Sources:** [.github/workflows/build.yml:54-57](), [setup.py:25]()

## Test Suite Architecture

### Diagram: Test Organization and Coverage

```mermaid
graph TB
    subgraph "Test Files"
        ENVS_TEST["test/envs_test.py<br/>Environment Testing"]
        SEED_TEST["test/seed_test.py<br/>Reproducibility Testing"]
        STATE_TEST["test/save_and_restore_test.py<br/>State Management Testing"]
    end
    
    subgraph "Test Functions in envs_test.py"
        RUN_ENV["run_env(env)<br/>Basic environment execution<br/>1000 random steps"]
        TEST_ENV["test_env(env_id)<br/>Parameterized: all 24 ENV_IDS"]
        CHECK_ENV["test_check_env(env_id)<br/>Gymnasium env_checker<br/>Parameterized: all 24 ENV_IDS"]
    end
    
    subgraph "Test Functions in seed_test.py"
        TEST_REACH["test_seed_reach()<br/>seed=12345"]
        TEST_PUSH["test_seed_push()<br/>seed=6789"]
        TEST_SLIDE["test_seed_slide()<br/>seed=13795"]
        TEST_PAP["test_seed_pick_and_place()<br/>seed=794512"]
        TEST_STACK["test_seed_stack()<br/>seed=657894"]
    end
    
    subgraph "Test Functions in state_test.py"
        TEST_SAVE_RESTORE["test_save_and_restore_state()<br/>Verifies observations match"]
        TEST_REMOVE["test_remove_state()<br/>Verifies pybullet.error raised"]
    end
    
    subgraph "Tested Components"
        ALL_ENVS["24 Environment Variants<br/>panda_gym.ENV_IDS"]
        GYM_API["gymnasium.make()<br/>Environment creation"]
        GYM_CHECKER["gymnasium.utils.env_checker<br/>API compliance"]
        SEED_SYSTEM["Random seed system<br/>Reproducibility"]
        STATE_API["save_state()<br/>restore_state()<br/>remove_state()"]
    end
    
    ENVS_TEST --> RUN_ENV
    ENVS_TEST --> TEST_ENV
    ENVS_TEST --> CHECK_ENV
    
    SEED_TEST --> TEST_REACH
    SEED_TEST --> TEST_PUSH
    SEED_TEST --> TEST_SLIDE
    SEED_TEST --> TEST_PAP
    SEED_TEST --> TEST_STACK
    
    STATE_TEST --> TEST_SAVE_RESTORE
    STATE_TEST --> TEST_REMOVE
    
    RUN_ENV -.->|"validates"| ALL_ENVS
    TEST_ENV -.->|"validates"| ALL_ENVS
    CHECK_ENV -.->|"validates"| GYM_CHECKER
    
    TEST_REACH -.->|"validates"| SEED_SYSTEM
    TEST_PUSH -.->|"validates"| SEED_SYSTEM
    TEST_SLIDE -.->|"validates"| SEED_SYSTEM
    TEST_PAP -.->|"validates"| SEED_SYSTEM
    TEST_STACK -.->|"validates"| SEED_SYSTEM
    
    TEST_SAVE_RESTORE -.->|"validates"| STATE_API
    TEST_REMOVE -.->|"validates"| STATE_API
```

The test suite is organized into three main files, each testing a specific aspect of the system:

### Environment Testing (`test/envs_test.py`)

This file contains tests that validate all 24 environment variants work correctly with the gymnasium API:

- **`run_env(env)`** [test/envs_test.py:8-18](): Executes 1000 random steps in an environment, handling episode resets and ensuring the environment can be closed multiple times without error.

- **`test_env(env_id)`** [test/envs_test.py:21-25](): Parameterized test that runs `run_env()` for each environment ID in `panda_gym.ENV_IDS`.

- **`test_check_env(env_id)`** [test/envs_test.py:28-31](): Parameterized test that validates each environment using gymnasium's official `check_env` utility (with render checks skipped).

**Sources:** [test/envs_test.py:1-32]()

### Reproducibility Testing (`test/seed_test.py`)

This file ensures that environment behavior is deterministic when seeded. Each test:
1. Resets the environment with a specific seed twice
2. Executes the same sequence of actions
3. Verifies that final observations match using `np.allclose()`

| Test Function | Environment | Seed | Action Dimension |
|---------------|-------------|------|------------------|
| `test_seed_reach()` | PandaReach-v3 | 12345 | 3 (end-effector) |
| `test_seed_push()` | PandaPush-v3 | 6789 | 3 (end-effector) |
| `test_seed_slide()` | PandaSlide-v3 | 13795 | 3 (end-effector) |
| `test_seed_pick_and_place()` | PandaPickAndPlace-v3 | 794512 | 4 (ee + gripper) |
| `test_seed_stack()` | PandaStack-v3 | 657894 | 4 (ee + gripper) |

Each test verifies that all three observation dictionary keys (`observation`, `achieved_goal`, `desired_goal`) produce identical values across runs with the same seed.

**Sources:** [test/seed_test.py:1-123]()

### State Management Testing (`test/save_and_restore_test.py`)

This file tests the PyBullet state save/restore functionality:

- **`test_save_and_restore_state()`** [test/save_and_restore_test.py:9-27](): Saves a state, executes an action, restores the state, executes the same action again, and verifies observations match.

- **`test_remove_state()`** [test/save_and_restore_test.py:30-36](): Verifies that calling `restore_state()` with a removed state ID raises `pybullet.error`.

**Sources:** [test/save_and_restore_test.py:1-37]()

## Continuous Integration Workflow

### Diagram: CI Pipeline Execution Flow

```mermaid
graph TB
    TRIGGER["Trigger:<br/>pull_request or<br/>workflow_dispatch"]
    
    subgraph "Test Matrix Strategy"
        MATRIX_SETUP["Matrix Configuration:<br/>os: [ubuntu-latest, macos-latest,<br/>macos-13, windows-latest]<br/>python: [3.7, 3.8, 3.9, 3.10]<br/>exclude: macos-latest + 3.7"]
        TOTAL["15 Total Jobs<br/>(16 - 1 excluded)"]
    end
    
    subgraph "Standard Job Steps (All 15 Jobs)"
        CHECKOUT["actions/checkout@v4"]
        SETUP_PY["actions/setup-python@v5<br/>Set up Python $matrix.python-version"]
        INSTALL["pip install --upgrade pip<br/>pip install -e .<br/>pip install pytest-cov"]
        PYTEST["pytest --cov=./ --cov-report=xml"]
    end
    
    subgraph "Conditional Steps (Ubuntu 3.10 Only)"
        SAVE_COV["actions/upload-artifact@v4<br/>name: coverage-report<br/>path: ./coverage.xml"]
        INSTALL_DEV["pip install -e .[develop]"]
        PYTYPE_CHECK["pytype panda_gym"]
        CODESTYLE_CHECK["black -l 127 --check panda_gym test<br/>isort -l 127 --profile black --check"]
        DOCS_BUILD["make html"]
        CODECOV_UPLOAD["codecov/codecov-action@v4<br/>token: CODECOV_TOKEN"]
    end
    
    SUCCESS["All Checks Pass"]
    FAILURE["CI Failure"]
    
    TRIGGER --> MATRIX_SETUP
    MATRIX_SETUP --> TOTAL
    TOTAL --> CHECKOUT
    CHECKOUT --> SETUP_PY
    SETUP_PY --> INSTALL
    INSTALL --> PYTEST
    
    PYTEST -->|"if ubuntu-latest<br/>and python 3.10"| SAVE_COV
    SAVE_COV --> INSTALL_DEV
    INSTALL_DEV --> PYTYPE_CHECK
    INSTALL_DEV --> CODESTYLE_CHECK
    INSTALL_DEV --> DOCS_BUILD
    INSTALL_DEV --> CODECOV_UPLOAD
    
    PYTEST -->|"14 other jobs"| SUCCESS
    PYTYPE_CHECK --> SUCCESS
    CODESTYLE_CHECK --> SUCCESS
    DOCS_BUILD --> SUCCESS
    CODECOV_UPLOAD --> SUCCESS
    
    PYTEST -->|"test failure"| FAILURE
    PYTYPE_CHECK -->|"type error"| FAILURE
    CODESTYLE_CHECK -->|"format violation"| FAILURE
    DOCS_BUILD -->|"doc error"| FAILURE
    CODECOV_UPLOAD -->|"upload failure"| FAILURE
```

The CI workflow is defined in [.github/workflows/build.yml]() and executes on two triggers:
- **`pull_request`**: Automatically runs on all pull requests
- **`workflow_dispatch`**: Manual trigger from GitHub Actions UI

**Sources:** [.github/workflows/build.yml:1-81]()

### Test Matrix Configuration

The test matrix ensures cross-platform compatibility by testing all supported configurations. The matrix is defined at [.github/workflows/build.yml:8-15]():

| Matrix Dimension | Values | Notes |
|------------------|--------|-------|
| Operating Systems | `ubuntu-latest`, `macos-latest`, `macos-13`, `windows-latest` | 4 OS variants |
| Python Versions | `3.7`, `3.8`, `3.9`, `3.10` | 4 Python versions |
| Exclusions | `macos-latest` + `3.7` | ARM64 macOS doesn't support Python 3.7 |
| **Total Jobs** | **15** | (4 × 4) - 1 = 15 |

This matrix strategy provides comprehensive testing coverage while excluding incompatible combinations. The exclusion is necessary because the newer ARM64-based macOS runners (`macos-latest`) cannot run Python 3.7.

**Sources:** [.github/workflows/build.yml:7-15]()

### Conditional Quality Checks

To optimize CI runtime, expensive quality assurance checks run only on a single canonical configuration (Ubuntu with Python 3.10). The conditional is expressed at [.github/workflows/build.yml:41](), [.github/workflows/build.yml:49](), [.github/workflows/build.yml:55](), [.github/workflows/build.yml:61](), [.github/workflows/build.yml:68](), and [.github/workflows/build.yml:74]():

```yaml
if: matrix.os == 'ubuntu-latest' && matrix.python-version == '3.10'
```

This conditional applies to:
1. **Coverage artifact upload** [.github/workflows/build.yml:40-45]()
2. **Development dependencies installation** [.github/workflows/build.yml:48-51]()
3. **Static type checking with pytype** [.github/workflows/build.yml:54-57]()
4. **Code style checking** [.github/workflows/build.yml:60-64]()
5. **Documentation build** [.github/workflows/build.yml:67-70]()
6. **Coverage upload to Codecov** [.github/workflows/build.yml:73-81]()

**Sources:** [.github/workflows/build.yml:38-81]()

### Coverage Reporting

Code coverage is measured using `pytest-cov` and reported to Codecov:

1. **Collection:** All 15 matrix jobs run `pytest --cov=./ --cov-report=xml` [.github/workflows/build.yml:35-36]()
2. **Artifact:** The Ubuntu 3.10 job uploads `coverage.xml` as a GitHub Actions artifact [.github/workflows/build.yml:40-45]()
3. **Upload:** The same job uploads to Codecov using `codecov/codecov-action@v4` with a secret token [.github/workflows/build.yml:73-81]()

The Codecov upload includes several parameters:
- **`files`**: Points to `./coverage.xml`
- **`fail_ci_if_error`**: Set to `true` to fail the build if upload fails
- **`name`**: `codecov-umbrella`
- **`verbose`**: `true` for detailed logging
- **`token`**: `${{ secrets.CODECOV_TOKEN }}` for authentication

**Sources:** [.github/workflows/build.yml:34-81]()

## Version Management

The package version is centrally managed in [panda_gym/version.txt](), which contains a single line with the version number (`3.0.8`). This file is read by:

1. **`setup.py`** [setup.py:5-6](): Reads the version when building the package
2. **`panda_gym/__init__.py`** [panda_gym/__init__.py:5-6](): Exposes the version as `__version__`
3. **`docs/conf.py`** [docs/conf.py:26](): Sets the documentation release version (currently hardcoded as `v3.0.8`)

This centralized approach ensures version consistency across the codebase, though the documentation configuration currently requires manual synchronization.

**Sources:** [panda_gym/version.txt:1](), [setup.py:5-6](), [panda_gym/__init__.py:5-6](), [docs/conf.py:26]()

## Platform Compatibility

The package officially supports:

| Platform | Versions | Validation Method |
|----------|----------|-------------------|
| **Operating Systems** | Ubuntu, macOS (Intel and ARM), Windows | CI test matrix |
| **Python** | 3.7, 3.8, 3.9, 3.10 | CI test matrix + `setup.py` classifiers |
| **Architecture** | x86_64, ARM64 (macOS only) | Implicit through OS support |

Platform support is declared in [setup.py:27-33]() through package classifiers and validated by the CI test matrix. The setup file also includes package metadata at [setup.py:11-22]() that defines the package name, description, author information, and README as the long description.

**Sources:** [setup.py:27-33](), [.github/workflows/build.yml:8-15](), [docs/guide/install.rst:1-27]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [docs/guide/install.rst](docs/guide/install.rst)
- [docs/index.rst](docs/index.rst)
- [panda_gym/__init__.py](panda_gym/__init__.py)
- [setup.py](setup.py)
- [test/envs_test.py](test/envs_test.py)
- [test/save_and_restore_test.py](test/save_and_restore_test.py)
- [test/seed_test.py](test/seed_test.py)

</details>



## Purpose

This document describes the testing and quality assurance infrastructure for panda-gym, including the CI/CD pipeline, test suite organization, quality checks, and how to run tests locally. For information about building documentation, see [Documentation System](#8.2). For package distribution mechanics, see [Package Distribution](#8.3).

## CI/CD Pipeline Architecture

The testing infrastructure is implemented through GitHub Actions with a comprehensive multi-platform test matrix and quality assurance checks.

### Pipeline Trigger and Job Flow

```mermaid
graph TB
    subgraph "Trigger Events"
        PR["Pull Request"]
        MANUAL["workflow_dispatch"]
    end
    
    subgraph "CI Pipeline Job"
        TEST["test job<br/>[.github/workflows/build.yml:6]"]
        
        subgraph "Matrix Execution"
            M1["ubuntu-latest"]
            M2["macos-latest"]
            M3["macos-13"]
            M4["windows-latest"]
        end
        
        subgraph "Steps - All Matrix Cells"
            S1["actions/checkout@v4"]
            S2["actions/setup-python@v5"]
            S3["Install dependencies<br/>pip install -e .<br/>pip install pytest-cov"]
            S4["pytest --cov<br/>Generate coverage.xml"]
        end
        
        subgraph "Steps - ubuntu-latest + Python 3.10 Only"
            S5["Save coverage report<br/>actions/upload-artifact@v4"]
            S6["Install dev dependencies<br/>pip install -e .[develop]"]
            S7["pytype panda_gym<br/>Static type checking"]
            S8["black + isort<br/>Code style validation"]
            S9["make html<br/>Sphinx documentation build"]
            S10["codecov/codecov-action@v4<br/>Upload to Codecov"]
        end
    end
    
    PR --> TEST
    MANUAL --> TEST
    
    TEST --> M1
    TEST --> M2
    TEST --> M3
    TEST --> M4
    
    M1 --> S1
    M2 --> S1
    M3 --> S1
    M4 --> S1
    
    S1 --> S2 --> S3 --> S4
    
    S4 -->|"if ubuntu-latest && 3.10"| S5
    S5 --> S6 --> S7 --> S8 --> S9 --> S10
```

**Sources:** [.github/workflows/build.yml:1-82]()

### Test Matrix Configuration

The CI pipeline tests across 16 platform/version combinations to ensure broad compatibility:

| Operating System | Python Versions Tested | Notes |
|-----------------|------------------------|-------|
| `ubuntu-latest` | 3.7, 3.8, 3.9, 3.10 | All versions |
| `macos-latest` (ARM64) | 3.8, 3.9, 3.10 | Excludes 3.7 (ARM64 incompatible) |
| `macos-13` (x86_64) | 3.7, 3.8, 3.9, 3.10 | All versions |
| `windows-latest` | 3.7, 3.8, 3.9, 3.10 | All versions |

This matrix is defined in [.github/workflows/build.yml:7-15](), with the macOS ARM64/Python 3.7 exclusion explicitly configured in [.github/workflows/build.yml:12-15]().

**Sources:** [.github/workflows/build.yml:7-15](), [docs/guide/install.rst:1-27]()

### Dependency Installation Strategy

The pipeline uses a two-tier dependency installation approach:

1. **Base dependencies** (all matrix cells): Core package with test coverage tools
   - Installed via `pip install -e .` [.github/workflows/build.yml:30]()
   - Adds `pytest-cov` for coverage reporting [.github/workflows/build.yml:31]()

2. **Development dependencies** (ubuntu-latest + Python 3.10 only): Quality assurance tools
   - Installed via `pip install -e .[develop]` [.github/workflows/build.yml:51]()
   - Includes: `pytest-cov`, `black`, `isort`, `pytype`, `sphinx`, `sphinx-rtd-theme`

The development extras are defined in [setup.py:24-26]():

```python
extras_require={
    "develop": ["pytest-cov", "black", "isort", "pytype", "sphinx", "sphinx-rtd-theme"],
}
```

**Sources:** [.github/workflows/build.yml:26-31](), [.github/workflows/build.yml:47-51](), [setup.py:24-26]()

## Test Suite Organization

The test suite is organized into three specialized test modules, each targeting a specific aspect of functionality:

```mermaid
graph LR
    subgraph "Test Suite [test/]"
        E["envs_test.py<br/>Environment execution"]
        S["seed_test.py<br/>Reproducibility"]
        SR["save_and_restore_test.py<br/>State management"]
    end
    
    subgraph "Test Functions"
        subgraph "envs_test.py"
            E1["test_env()<br/>Parameterized x24 envs"]
            E2["test_check_env()<br/>Parameterized x24 envs"]
            E3["run_env()<br/>Helper function"]
        end
        
        subgraph "seed_test.py"
            S1["test_seed_reach()"]
            S2["test_seed_push()"]
            S3["test_seed_slide()"]
            S4["test_seed_pick_and_place()"]
            S5["test_seed_stack()"]
        end
        
        subgraph "save_and_restore_test.py"
            SR1["test_save_and_restore_state()"]
            SR2["test_remove_state()"]
        end
    end
    
    subgraph "Tested Components"
        ENV["All 24 Environment Variants<br/>panda_gym.ENV_IDS"]
        SEED["Deterministic Seeding<br/>env.reset(seed=...)"]
        STATE["State Management API<br/>save_state() / restore_state()"]
    end
    
    E --> E1
    E --> E2
    E --> E3
    
    S --> S1
    S --> S2
    S --> S3
    S --> S4
    S --> S5
    
    SR --> SR1
    SR --> SR2
    
    E1 --> ENV
    E2 --> ENV
    S1 --> SEED
    S2 --> SEED
    S3 --> SEED
    S4 --> SEED
    S5 --> SEED
    SR1 --> STATE
    SR2 --> STATE
```

**Sources:** [test/envs_test.py:1-32](), [test/seed_test.py:1-123](), [test/save_and_restore_test.py:1-37]()

### Environment Execution Tests

The `envs_test.py` module validates that all environments can be instantiated and executed:

#### `test_env()` Function

Parameterized test that runs across all 24 environment IDs from `panda_gym.ENV_IDS` [test/envs_test.py:21-25]():
- Creates environment via `gym.make(env_id)`
- Executes 1000 random actions via helper function `run_env()`
- Tests episode termination/truncation handling
- Validates multiple `close()` calls don't cause errors [test/envs_test.py:17-18]()

#### `test_check_env()` Function

Parameterized test using gymnasium's built-in validation [test/envs_test.py:28-31]():
- Runs `gymnasium.utils.env_checker.check_env()` on each environment
- Skips render checks via `skip_render_check=True` parameter
- Validates API compliance with gymnasium interface

The test list `panda_gym.ENV_IDS` contains all 24 registered environment variants, defined in [panda_gym/__init__.py:8-24]().

**Sources:** [test/envs_test.py:1-32](), [panda_gym/__init__.py:8-24]()

### Reproducibility Tests

The `seed_test.py` module ensures deterministic behavior through seeding. Each task has a dedicated test function that:

1. Creates an environment for the specific task
2. Runs a sequence of predefined actions twice with the same seed
3. Asserts that final observations are identical across runs

Test coverage by task:

| Test Function | Environment | Seed Value | Action Sequence |
|--------------|-------------|------------|-----------------|
| `test_seed_reach()` | `PandaReach-v3` | 12345 | 6 actions (3D) |
| `test_seed_push()` | `PandaPush-v3` | 6789 | 6 actions (3D) |
| `test_seed_slide()` | `PandaSlide-v3` | 13795 | 6 actions (3D) |
| `test_seed_pick_and_place()` | `PandaPickAndPlace-v3` | 794512 | 6 actions (4D) |
| `test_seed_stack()` | `PandaStack-v3` | 657894 | 6 actions (4D) |

Each test validates three observation components using `np.allclose()`:
- `observation["observation"]` - Robot and object state
- `observation["achieved_goal"]` - Current achieved goal
- `observation["desired_goal"]` - Target goal

Example assertion pattern from [test/seed_test.py:26-28]():
```python
assert np.allclose(final_observations[0]["observation"], final_observations[1]["observation"])
assert np.allclose(final_observations[0]["achieved_goal"], final_observations[1]["achieved_goal"])
assert np.allclose(final_observations[0]["desired_goal"], final_observations[1]["desired_goal"])
```

**Sources:** [test/seed_test.py:1-123]()

### State Management Tests

The `save_and_restore_test.py` module validates the state save/restore API:

#### `test_save_and_restore_state()` Function

Tests that saved states can be restored to produce identical behavior [test/save_and_restore_test.py:9-27]():
1. Resets environment and saves state via `env.unwrapped.save_state()`
2. Executes an action and records observation
3. Resets environment again and restores saved state via `env.unwrapped.restore_state(state_id)`
4. Executes the same action
5. Asserts observations are identical

#### `test_remove_state()` Function

Tests that removed states cannot be restored [test/save_and_restore_test.py:30-36]():
1. Saves a state
2. Removes it via `env.unwrapped.remove_state(state_id)`
3. Asserts that attempting to restore raises `pybullet.error`

These tests use the `unwrapped` attribute to access the underlying environment's state management methods, bypassing any wrappers.

**Sources:** [test/save_and_restore_test.py:1-37]()

## Quality Assurance Checks

Quality checks run exclusively on the canonical configuration (ubuntu-latest + Python 3.10) to validate code quality without duplicating work across the test matrix.

```mermaid
graph TB
    subgraph "Quality Check Gates"
        COND["Condition:<br/>matrix.os == 'ubuntu-latest'<br/>matrix.python-version == '3.10'"]
    end
    
    subgraph "Type Checking"
        PYTYPE["pytype panda_gym<br/>[.github/workflows/build.yml:54-57]"]
        PYTYPE_DESC["Static type analysis<br/>Validates type hints<br/>Detects type errors"]
    end
    
    subgraph "Code Style"
        BLACK["black -l 127 --check<br/>[.github/workflows/build.yml:63]"]
        ISORT["isort -l 127 --profile black --check<br/>[.github/workflows/build.yml:64]"]
        STYLE_DESC["Line length: 127 chars<br/>Black-compatible import sorting<br/>No auto-formatting, check only"]
    end
    
    subgraph "Documentation Build"
        SPHINX["make html<br/>[.github/workflows/build.yml:70]"]
        SPHINX_DESC["Validates documentation builds<br/>Catches RST syntax errors<br/>Ensures doc completeness"]
    end
    
    COND --> PYTYPE
    COND --> BLACK
    COND --> ISORT
    COND --> SPHINX
    
    PYTYPE --> PYTYPE_DESC
    BLACK --> STYLE_DESC
    ISORT --> STYLE_DESC
    SPHINX --> SPHINX_DESC
```

**Sources:** [.github/workflows/build.yml:38-81]()

### Type Checking with Pytype

Pytype performs static type analysis on the `panda_gym` package [.github/workflows/build.yml:54-57]():

```bash
pytype panda_gym
```

This validates:
- Type hint correctness
- Type consistency across function calls
- Proper use of typing annotations

The check targets only the main package (`panda_gym/`), not the test suite.

**Sources:** [.github/workflows/build.yml:54-57](), [setup.py:25]()

### Code Style Validation

Two tools enforce consistent code formatting:

#### Black

Validates code formatting with a 127-character line limit [.github/workflows/build.yml:63]():
```bash
black -l 127 --check panda_gym test
```

The `--check` flag runs in validation mode without modifying files.

#### Isort

Validates import ordering with Black compatibility [.github/workflows/build.yml:64]():
```bash
isort -l 127 --profile black --check panda_gym test
```

Configuration details:
- Line length: 127 characters
- Profile: `black` (ensures compatibility)
- Targets: Both `panda_gym/` and `test/` directories
- Mode: Check-only (fails on violations)

**Sources:** [.github/workflows/build.yml:59-64]()

### Documentation Build Validation

The pipeline builds Sphinx documentation to catch errors [.github/workflows/build.yml:67-70]():

```bash
make html
```

This executes the Makefile in the repository root, which builds HTML documentation from the `docs/` directory. The build fails if:
- RST syntax is invalid
- Cross-references are broken
- Sphinx configuration has errors

**Sources:** [.github/workflows/build.yml:67-70]()

## Coverage Reporting

Coverage reporting uses a two-stage artifact system to upload test results to Codecov:

```mermaid
sequenceDiagram
    participant pytest as "pytest --cov"
    participant xml as "coverage.xml"
    participant artifact as "GitHub Artifact"
    participant codecov as "Codecov Service"
    
    Note over pytest: All matrix cells generate coverage
    pytest->>xml: Generate coverage report
    
    Note over xml,artifact: ubuntu-latest + Python 3.10 only
    xml->>artifact: actions/upload-artifact@v4<br/>name: coverage-report
    
    Note over artifact,codecov: ubuntu-latest + Python 3.10 only
    artifact->>codecov: codecov/codecov-action@v4<br/>with CODECOV_TOKEN
    codecov-->>codecov: Fail CI if upload fails<br/>fail_ci_if_error: true
```

**Sources:** [.github/workflows/build.yml:34-81]()

### Coverage Generation

All matrix cells generate coverage during test execution [.github/workflows/build.yml:34-36]():

```bash
pytest --cov=./ --cov-report=xml
```

This produces `coverage.xml` in the repository root with coverage data for all executed tests.

**Sources:** [.github/workflows/build.yml:34-36]()

### Coverage Upload Strategy

Only the canonical configuration (ubuntu-latest + Python 3.10) uploads coverage:

1. **Artifact Upload** [.github/workflows/build.yml:40-45]():
   - Action: `actions/upload-artifact@v4`
   - Artifact name: `coverage-report`
   - File: `./coverage.xml`

2. **Codecov Upload** [.github/workflows/build.yml:73-81]():
   - Action: `codecov/codecov-action@v4`
   - Authentication: `${{ secrets.CODECOV_TOKEN }}`
   - Configuration:
     - `fail_ci_if_error: true` - Fails CI if upload fails
     - `verbose: true` - Detailed logging
     - `name: codecov-umbrella` - Report identifier

**Sources:** [.github/workflows/build.yml:40-45](), [.github/workflows/build.yml:73-81]()

## Running Tests Locally

### Basic Test Execution

Install the package with test dependencies:

```bash
pip install -e .
pip install pytest-cov
```

Run all tests with coverage:

```bash
pytest --cov=./ --cov-report=xml
```

Run specific test modules:

```bash
pytest test/envs_test.py
pytest test/seed_test.py
pytest test/save_and_restore_test.py
```

**Sources:** [.github/workflows/build.yml:26-36]()

### Running Quality Checks

Install development dependencies:

```bash
pip install -e .[develop]
```

Run individual quality checks:

```bash
# Type checking
pytype panda_gym

# Code style validation
black -l 127 --check panda_gym test
isort -l 127 --profile black --check panda_gym test

# Documentation build
make html
```

To auto-fix code style issues (remove `--check` flags):

```bash
black -l 127 panda_gym test
isort -l 127 --profile black panda_gym test
```

**Sources:** [.github/workflows/build.yml:47-70](), [setup.py:24-26]()

### Test Parameterization

The environment tests use pytest's parameterization to test all 24 environments. To run tests for a specific environment:

```bash
pytest test/envs_test.py::test_env[PandaReach-v3]
pytest test/envs_test.py::test_check_env[PandaStackDense-v3]
```

The full list of environment IDs is available in `panda_gym.ENV_IDS` [panda_gym/__init__.py:8-24]().

**Sources:** [test/envs_test.py:21-31](), [panda_gym/__init__.py:8-24]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/conf.py](docs/conf.py)
- [panda_gym/version.txt](panda_gym/version.txt)

</details>



This document describes the documentation infrastructure for panda-gym, including Sphinx configuration, version management, and the automated documentation generation process. This page focuses on the technical implementation of the documentation system. For information about the overall development infrastructure and CI/CD pipeline, see [Testing Infrastructure](#8.1). For package distribution and PyPI publishing, see [Package Distribution](#8.3).

## Overview

The panda-gym documentation system is built on Sphinx with automated generation through the CI/CD pipeline. The system generates API documentation from Python docstrings and combines it with manually written narrative documentation.

**Key Components:**

| Component | Purpose | Location |
|-----------|---------|----------|
| Sphinx Configuration | Defines documentation build settings | [docs/conf.py:1-57]() |
| Version Source | Single source of truth for version numbers | [panda_gym/version.txt:1-2]() |
| Autodoc Extensions | Automatic API documentation from code | [docs/conf.py:34]() |
| Read the Docs Theme | HTML styling and layout | [docs/conf.py:51]() |

Sources: [docs/conf.py:1-57](), [panda_gym/version.txt:1-2]()

## Sphinx Configuration

The documentation system is configured through `docs/conf.py`, which defines the Sphinx build behavior, extensions, and output formatting.

### Configuration Structure

```mermaid
graph TB
    confpy["conf.py<br/>Sphinx Configuration"]
    
    subgraph "Project Metadata"
        proj["project = 'panda-gym'"]
        auth["author = 'Quentin Gallouédec'"]
        rel["release = 'v3.0.8'"]
    end
    
    subgraph "Extensions"
        autodoc["sphinx.ext.autodoc<br/>API generation from docstrings"]
        coverage["sphinx.ext.coverage<br/>Documentation coverage checking"]
        napoleon["sphinx.ext.napoleon<br/>Google/NumPy style docstrings"]
    end
    
    subgraph "Output Configuration"
        theme["html_theme = 'sphinx_rtd_theme'"]
        static["html_static_path = ['_static']"]
        templates["templates_path = ['_templates']"]
    end
    
    confpy --> proj
    confpy --> auth
    confpy --> rel
    confpy --> autodoc
    confpy --> coverage
    confpy --> napoleon
    confpy --> theme
    confpy --> static
    confpy --> templates
```

**Diagram: Sphinx Configuration Components**

Sources: [docs/conf.py:1-57]()

### Project Metadata

The configuration defines core project information at [docs/conf.py:21-26]():

```python
project = "panda-gym"
copyright = "2021, Quentin Gallouédec"
author = "Quentin Gallouédec"
release = "v3.0.8"
```

The `release` variable controls the version displayed in the generated documentation. This must be manually synchronized with [panda_gym/version.txt:1]() when releasing new versions.

Sources: [docs/conf.py:21-26]()

### Sphinx Extensions

Three extensions are configured at [docs/conf.py:34]():

| Extension | Purpose | Usage in panda-gym |
|-----------|---------|-------------------|
| `sphinx.ext.autodoc` | Extracts documentation from Python docstrings | Generates API reference for classes like `PyBulletRobot`, `Task`, `RobotTaskEnv` |
| `sphinx.ext.coverage` | Reports documentation coverage statistics | Identifies undocumented classes and methods |
| `sphinx.ext.napoleon` | Parses Google and NumPy style docstrings | Converts formatted docstrings to reStructuredText |

The Napoleon extension is customized at [docs/conf.py:35]() to treat `Returns` sections with parameter-style formatting:

```python
napoleon_custom_sections = [("Returns", "params_style")]
```

Sources: [docs/conf.py:34-35]()

### Path Configuration

The configuration establishes paths for module discovery and resources at [docs/conf.py:13-16]():

```python
sys.path.insert(0, os.path.abspath("."))
```

This allows Sphinx to import and document the `panda_gym` package. Template files are loaded from `_templates/` and static resources from `_static/` as defined at [docs/conf.py:38]() and [docs/conf.py:56]().

Sources: [docs/conf.py:13-16](), [docs/conf.py:38](), [docs/conf.py:56]()

### HTML Theme

The documentation uses the Read the Docs theme at [docs/conf.py:51]():

```python
html_theme = "sphinx_rtd_theme"
```

This theme provides responsive design, navigation sidebar, and search functionality commonly used in Python documentation projects.

Sources: [docs/conf.py:51]()

## Version Management

Version numbers in panda-gym are managed through a single-source-of-truth approach with manual synchronization points.

### Version Storage

```mermaid
graph LR
    versiontxt["version.txt<br/>'3.0.8'"]
    
    subgraph "Manual Synchronization Required"
        confpy["docs/conf.py<br/>release = 'v3.0.8'"]
        setuppy["setup.py<br/>reads version.txt"]
    end
    
    versiontxt -->|"automatically read by"| setuppy
    versiontxt -.->|"must manually sync"| confpy
    
    setuppy -->|"used for"| pypi["PyPI Package Version"]
    confpy -->|"used for"| htmldocs["HTML Documentation Version"]
```

**Diagram: Version Propagation Flow**

Sources: [panda_gym/version.txt:1-2](), [docs/conf.py:26]()

The authoritative version is stored at [panda_gym/version.txt:1]() containing:

```
3.0.8
```

**Version Synchronization Points:**

| File | Usage | Synchronization |
|------|-------|-----------------|
| `panda_gym/version.txt` | Source of truth | Updated during release |
| `setup.py` | PyPI package version | Automatically reads `version.txt` |
| `docs/conf.py` | Documentation version | **Must be manually updated** |

The documentation version at [docs/conf.py:26]() must be manually synchronized when releasing. This includes the "v" prefix:

```python
release = "v3.0.8"  # Must match version.txt but with "v" prefix
```

Sources: [panda_gym/version.txt:1-2](), [docs/conf.py:26]()

## Documentation Generation Process

Documentation is generated automatically as part of the CI/CD pipeline and can be built locally for development.

### Build Process Integration

```mermaid
sequenceDiagram
    participant PR as "Pull Request / Manual Trigger"
    participant CI as "GitHub Actions CI"
    participant Ubuntu as "Ubuntu + Python 3.10<br/>(canonical configuration)"
    participant Sphinx as "sphinx-build"
    participant Output as "HTML Documentation"
    
    PR->>CI: Trigger workflow
    CI->>Ubuntu: Run on specific config only
    Ubuntu->>Sphinx: Execute documentation build
    
    Sphinx->>Sphinx: Import panda_gym package
    Sphinx->>Sphinx: Read conf.py configuration
    Sphinx->>Sphinx: Process docstrings via autodoc
    Sphinx->>Sphinx: Generate reStructuredText from Napoleon
    Sphinx->>Sphinx: Apply sphinx_rtd_theme
    
    Sphinx->>Output: Generate HTML files
    Output-->>CI: Build success/failure status
```

**Diagram: Documentation Build Pipeline**

Sources: Based on Diagram 6 from high-level architecture

### CI/CD Integration

Documentation building is one of four quality checks performed in the CI/CD pipeline:

| Quality Check | Purpose | Configuration |
|---------------|---------|---------------|
| pytype | Static type checking | Ubuntu 3.10 only |
| black + isort | Code formatting | Ubuntu 3.10 only |
| **sphinx** | **Documentation build** | **Ubuntu 3.10 only** |
| codecov | Coverage upload | Ubuntu 3.10 only |

Unlike the test matrix which runs on 16 configurations (4 OS × 4 Python versions), documentation building runs only on Ubuntu with Python 3.10 for efficiency.

The documentation build serves as a validation check—if Sphinx cannot successfully build documentation, the CI pipeline fails, preventing merges of code that breaks documentation generation.

Sources: Based on Diagram 6 from high-level architecture

### Local Documentation Build

Contributors can build documentation locally using standard Sphinx commands:

```bash
cd docs/
sphinx-build -b html . _build/html
```

This generates HTML output in `docs/_build/html/` which can be viewed in a browser. The build process will report warnings for any documentation issues such as:
- Undocumented classes or methods
- Invalid reStructuredText syntax
- Broken cross-references
- Import errors in documented modules

Sources: Standard Sphinx workflow

## Documentation Structure

The documentation system automatically generates API reference pages from Python source code while supporting manually written guides.

### API Documentation Generation

```mermaid
graph TB
    subgraph "Source Code"
        robot["panda_gym/pybullet.py<br/>PyBulletRobot class"]
        task["panda_gym/pybullet.py<br/>Task class"]
        env["panda_gym/pybullet.py<br/>RobotTaskEnv class"]
        panda["panda_gym/envs/robots/panda.py<br/>Panda class"]
        tasks["panda_gym/envs/tasks/*.py<br/>Task implementations"]
    end
    
    subgraph "Sphinx Processing"
        autodoc["sphinx.ext.autodoc<br/>Extract docstrings"]
        napoleon["sphinx.ext.napoleon<br/>Parse formatting"]
        rst["Generate reStructuredText"]
    end
    
    subgraph "Generated Documentation"
        api_robot["API: PyBulletRobot"]
        api_task["API: Task"]
        api_env["API: RobotTaskEnv"]
        api_panda["API: Panda"]
        api_tasks["API: Task Classes"]
    end
    
    robot --> autodoc
    task --> autodoc
    env --> autodoc
    panda --> autodoc
    tasks --> autodoc
    
    autodoc --> napoleon
    napoleon --> rst
    
    rst --> api_robot
    rst --> api_task
    rst --> api_env
    rst --> api_panda
    rst --> api_tasks
```

**Diagram: API Documentation Generation from Source Code**

Sources: [docs/conf.py:34](), Based on architecture diagrams

### Docstring Style

The `sphinx.ext.napoleon` extension at [docs/conf.py:34]() allows use of Google-style or NumPy-style docstrings in the source code. These are more readable than raw reStructuredText.

**Example docstring structure for panda-gym code:**

```python
def compute_reward(self, achieved_goal, desired_goal, info):
    """Compute the reward for achieving a goal.
    
    Args:
        achieved_goal: The goal that was achieved
        desired_goal: The goal that was desired
        info: Additional information dictionary
        
    Returns:
        float: The reward value (0.0 or -1.0 for sparse rewards)
    """
```

The Napoleon extension converts this to reStructuredText that Sphinx can process into HTML.

Sources: [docs/conf.py:34-35]()

### Coverage Reporting

The `sphinx.ext.coverage` extension at [docs/conf.py:34]() can be used to generate documentation coverage reports showing which classes, methods, and functions lack docstrings. This helps maintain documentation completeness as the codebase evolves.

Sources: [docs/conf.py:34]()

## Configuration Reference

### Complete Configuration File Structure

The `docs/conf.py` file follows standard Sphinx conventions with these sections:

| Section | Lines | Purpose |
|---------|-------|---------|
| Path Setup | [docs/conf.py:7-16]() | Configure Python path for imports |
| Project Information | [docs/conf.py:19-26]() | Define project metadata and version |
| General Configuration | [docs/conf.py:29-43]() | Enable extensions and configure templates |
| HTML Output Options | [docs/conf.py:46-56]() | Define theme and static file paths |

### Extension Configuration Details

Each extension can be customized beyond the basic list at [docs/conf.py:34](). Current customizations:

**Napoleon Configuration** at [docs/conf.py:35]():
```python
napoleon_custom_sections = [("Returns", "params_style")]
```

This treats the `Returns` section in docstrings with parameter-style formatting rather than the default narrative style, making return value documentation more structured.

### Excluded Patterns

No patterns are currently excluded from documentation at [docs/conf.py:43]():
```python
exclude_patterns = []
```

This means all `.py` files in the source directory are candidates for documentation generation.

Sources: [docs/conf.py:1-57]()

---

# Page: Package Distribution

# Package Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [docs/guide/install.rst](docs/guide/install.rst)
- [setup.py](setup.py)
- [test/seed_test.py](test/seed_test.py)

</details>



This page documents how panda-gym is configured for distribution as a Python package through PyPI. It covers the `setup.py` configuration, dependency management, version control, and the relationship between package distribution and the CI/CD pipeline. For information about installing the package as a user, see [Installation](#2.1). For information about the CI/CD testing infrastructure, see [Testing Infrastructure](#8.1).

## Package Configuration Overview

The panda-gym package is distributed through PyPI using setuptools. The primary configuration file is [setup.py:1-35](), which defines all package metadata, dependencies, and distribution settings.

**Sources:** [setup.py:1-35]()

## Version Management

The package version is managed through a separate `version.txt` file rather than being hardcoded in `setup.py`. This approach allows version updates without modifying Python code.

```mermaid
graph LR
    VERSION_FILE["version.txt<br/>(source of truth)"]
    SETUP_PY["setup.py<br/>reads version at build time"]
    PACKAGE_DATA["Package Distribution<br/>includes version.txt"]
    
    VERSION_FILE -->|"read via open()"|SETUP_PY
    VERSION_FILE -->|"included via package_data"|PACKAGE_DATA
    SETUP_PY -->|"provides __version__"|PACKAGE_DATA
```

The version is read at build time in [setup.py:5-6]():

```python
with open(os.path.join("panda_gym", "version.txt"), "r") as file_handler:
    __version__ = file_handler.read().strip()
```

The `version.txt` file is explicitly included in the package distribution through the `package_data` configuration in [setup.py:21]():

```python
package_data={"panda_gym": ["version.txt"]}
```

**Sources:** [setup.py:5-6](), [setup.py:21]()

## Dependencies

### Core Dependencies

The package defines runtime dependencies through the `install_requires` parameter in [setup.py:23]():

| Dependency | Version Constraint | Purpose |
|------------|-------------------|---------|
| `gymnasium` | `>=0.26` | Environment interface and registration system |
| `pybullet` | (no constraint) | Physics simulation engine |
| `numpy` | `<2` | Numerical operations and array handling |
| `scipy` | (no constraint) | Scientific computing utilities |

The `numpy<2` constraint ensures compatibility with the current codebase, as numpy 2.0 introduced breaking changes.

### Development Dependencies

Development tools are specified as optional extras in [setup.py:24-26]():

| Tool | Purpose |
|------|---------|
| `pytest-cov` | Test coverage measurement |
| `black` | Code formatting |
| `isort` | Import sorting |
| `pytype` | Static type checking |
| `sphinx` | Documentation generation |
| `sphinx-rtd-theme` | Documentation theme |

These can be installed using:
```bash
pip install panda-gym[develop]
```

```mermaid
graph TB
    USER["User Installation"]
    DEV["Developer Installation"]
    
    CORE_DEPS["Core Dependencies<br/>gymnasium>=0.26<br/>pybullet<br/>numpy<2<br/>scipy"]
    
    DEV_DEPS["Development Dependencies<br/>pytest-cov<br/>black<br/>isort<br/>pytype<br/>sphinx<br/>sphinx-rtd-theme"]
    
    TEST_SUITE["Test Suite<br/>test/"]
    TYPE_CHECK["Type Checking<br/>pytype"]
    FORMAT_CHECK["Code Formatting<br/>black + isort"]
    DOC_BUILD["Documentation<br/>sphinx"]
    
    USER -->|"pip install panda-gym"|CORE_DEPS
    DEV -->|"pip install -e .[develop]"|CORE_DEPS
    DEV -->|"installs extras_require"|DEV_DEPS
    
    DEV_DEPS --> TEST_SUITE
    DEV_DEPS --> TYPE_CHECK
    DEV_DEPS --> FORMAT_CHECK
    DEV_DEPS --> DOC_BUILD
```

**Sources:** [setup.py:23-26](), [.github/workflows/build.yml:48-51]()

## Package Metadata

The `setup.py` file defines comprehensive metadata for PyPI distribution:

| Field | Value | Purpose |
|-------|-------|---------|
| `name` | `"panda_gym"` | Package name on PyPI |
| `description` | "Set of robotic environments..." | Short description |
| `author` | "Quentin GALLOUÉDEC" | Package author |
| `author_email` | "gallouedec.quentin@gmail.com" | Contact email |
| `long_description` | (from README.md) | Detailed description for PyPI page |
| `long_description_content_type` | `"text/markdown"` | Format of long description |
| `url` | "https://github.com/qgallouedec/panda-gym" | Project homepage |

The long description is read from `README.md` at build time in [setup.py:8-9]():

```python
with open("README.md", "r") as f:
    long_description = f.read()
```

**Sources:** [setup.py:8-9](), [setup.py:11-18]()

## Python Version Compatibility

The package declares compatibility with Python 3.7 through 3.10 via classifiers in [setup.py:27-33]():

```python
classifiers=[
    "License :: OSI Approved :: MIT License",
    "Programming Language :: Python :: 3.7",
    "Programming Language :: Python :: 3.8",
    "Programming Language :: Python :: 3.9",
    "Programming Language :: Python :: 3.10",
]
```

This compatibility is validated by the CI/CD pipeline, which tests across multiple Python versions as defined in [.github/workflows/build.yml:11]():

```yaml
python-version: ['3.7', '3.8', '3.9', '3.10']
```

### Platform Compatibility

The CI/CD pipeline tests on multiple operating systems in [.github/workflows/build.yml:10]():

```yaml
os: [ubuntu-latest, macos-latest, macos-13, windows-latest]
```

One notable exception: macOS-latest (ARM64) excludes Python 3.7 because ARM64 architecture doesn't support it, as documented in [.github/workflows/build.yml:12-15]().

```mermaid
graph TB
    subgraph "Compatibility Matrix"
        direction TB
        
        UBUNTU["ubuntu-latest<br/>Python 3.7, 3.8, 3.9, 3.10"]
        MACOS_INTEL["macos-13 (Intel)<br/>Python 3.7, 3.8, 3.9, 3.10"]
        MACOS_ARM["macos-latest (ARM64)<br/>Python 3.8, 3.9, 3.10<br/>(3.7 excluded)"]
        WINDOWS["windows-latest<br/>Python 3.7, 3.8, 3.9, 3.10"]
    end
    
    subgraph "Test Pipeline"
        MATRIX["Test Matrix<br/>15 combinations<br/>(16 - 1 exclusion)"]
        PYTEST["pytest --cov=./ --cov-report=xml"]
    end
    
    UBUNTU --> MATRIX
    MACOS_INTEL --> MATRIX
    MACOS_ARM --> MATRIX
    WINDOWS --> MATRIX
    
    MATRIX --> PYTEST
```

**Sources:** [setup.py:27-33](), [.github/workflows/build.yml:10-15]()

## Package Contents

### File Discovery

The package uses `find_packages()` from setuptools to automatically discover all Python packages in [setup.py:19]():

```python
packages=find_packages()
```

This discovers the `panda_gym` package and all its submodules.

### Package Data Inclusion

Non-Python files are included through the `include_package_data=True` and `package_data` parameters in [setup.py:20-21]():

```python
include_package_data=True,
package_data={"panda_gym": ["version.txt"]},
```

The following files are included in the distribution:

| File Type | Purpose | Inclusion Method |
|-----------|---------|------------------|
| Python modules (`.py`) | Code implementation | Automatic via `find_packages()` |
| `version.txt` | Version information | Explicit via `package_data` |
| URDF files | Robot models | Via `include_package_data=True` |
| Asset files | Textures, meshes | Via `include_package_data=True` |

```mermaid
graph TB
    subgraph "Source Repository"
        PANDA_GYM["panda_gym/"]
        VERSION_TXT["panda_gym/version.txt"]
        PY_FILES["panda_gym/**/*.py"]
        URDF_FILES["panda_gym/pybullet/assets/**/*.urdf"]
        ASSETS["panda_gym/pybullet/assets/**"]
    end
    
    subgraph "setup.py Configuration"
        FIND_PACKAGES["find_packages()"]
        PACKAGE_DATA["package_data"]
        INCLUDE_DATA["include_package_data=True"]
    end
    
    subgraph "Distributed Package"
        DIST_PY["Python Modules"]
        DIST_VERSION["version.txt"]
        DIST_ASSETS["Asset Files"]
    end
    
    PY_FILES -->|"discovered by"|FIND_PACKAGES
    VERSION_TXT -->|"specified in"|PACKAGE_DATA
    URDF_FILES -->|"included via"|INCLUDE_DATA
    ASSETS -->|"included via"|INCLUDE_DATA
    
    FIND_PACKAGES --> DIST_PY
    PACKAGE_DATA --> DIST_VERSION
    INCLUDE_DATA --> DIST_ASSETS
```

**Sources:** [setup.py:19-21]()

## Distribution Workflow

While the actual PyPI publishing workflow is not present in the provided files, the package is configured for standard PyPI distribution. The typical workflow would be:

1. **Version Update**: Update `panda_gym/version.txt` with new version number
2. **Build**: Run `python setup.py sdist bdist_wheel` to create distribution files
3. **Upload**: Use `twine upload dist/*` to publish to PyPI
4. **Installation**: Users install via `pip install panda-gym`

### Integration with CI/CD

The package configuration is validated by the CI/CD pipeline defined in [.github/workflows/build.yml:1-82](). The pipeline:

1. Installs the package in editable mode via `pip install -e .` in [.github/workflows/build.yml:30]()
2. Runs tests to validate functionality in [.github/workflows/build.yml:34-36]()
3. Installs development dependencies via `pip install -e .[develop]` in [.github/workflows/build.yml:51]()
4. Validates package quality through type checking, formatting, and documentation builds

```mermaid
graph LR
    subgraph "Package Configuration"
        SETUP["setup.py<br/>package metadata"]
        VERSION["version.txt<br/>version number"]
    end
    
    subgraph "CI/CD Pipeline"
        INSTALL_PKG["pip install -e .<br/>installs core deps"]
        INSTALL_DEV["pip install -e .[develop]<br/>installs dev deps"]
        TEST["pytest --cov<br/>validates functionality"]
        QUALITY["pytype, black, isort<br/>validates code quality"]
    end
    
    subgraph "Distribution"
        BUILD["python setup.py sdist bdist_wheel<br/>creates distribution files"]
        PYPI["PyPI Registry<br/>pip install panda-gym"]
    end
    
    SETUP -->|"defines"|INSTALL_PKG
    SETUP -->|"defines extras_require"|INSTALL_DEV
    VERSION -->|"read by"|SETUP
    
    INSTALL_PKG --> TEST
    INSTALL_DEV --> QUALITY
    
    SETUP -->|"used by"|BUILD
    BUILD --> PYPI
```

**Sources:** [.github/workflows/build.yml:28-36](), [.github/workflows/build.yml:47-64]()

## Testing Package Installation

The test suite validates that seeding works correctly after installation, which indirectly tests that all necessary package data is included. Examples include:

- [test/seed_test.py:7-29](): Tests PandaReach environment seeding
- [test/seed_test.py:31-53](): Tests PandaPush environment seeding
- [test/seed_test.py:55-76](): Tests PandaSlide environment seeding
- [test/seed_test.py:78-100](): Tests PandaPickAndPlace environment seeding
- [test/seed_test.py:102-123](): Tests PandaStack environment seeding

These tests use `gym.make()` to instantiate environments, which requires:
1. Package to be properly installed
2. Asset files (URDFs) to be accessible
3. Environment registration to work correctly

All tests create environments via [test/seed_test.py:9]():
```python
env = gym.make("PandaReach-v3")
```

This pattern validates that the package distribution includes all necessary files for environment creation.

**Sources:** [test/seed_test.py:1-123]()