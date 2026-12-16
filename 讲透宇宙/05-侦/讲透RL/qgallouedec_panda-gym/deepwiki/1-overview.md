<!-- source: DeepWiki mcp.deepwiki.com · repo qgallouedec/panda-gym · page 1 Overview · fetched 2026-11-13 -->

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

