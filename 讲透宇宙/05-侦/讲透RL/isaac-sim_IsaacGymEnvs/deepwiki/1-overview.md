<!-- source: DeepWiki mcp.deepwiki.com · repo isaac-sim/IsaacGymEnvs · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/framework.md](docs/framework.md)
- [docs/release_notes.md](docs/release_notes.md)
- [setup.py](setup.py)

</details>



This document provides an introduction to the Isaac Gym Environments (IsaacGymEnvs) framework, a collection of high-performance GPU-accelerated physics simulation environments designed for reinforcement learning (RL) research in robotics. For more detailed information about specific components, please refer to the corresponding sections in subsequent pages of this documentation.

## Purpose and Scope

IsaacGymEnvs is designed to enable efficient training of reinforcement learning policies for robotics applications by leveraging NVIDIA's Isaac Gym physics simulation engine. The key advantages of this framework include:

- **GPU-accelerated physics simulation** allowing thousands of parallel environments
- **End-to-end GPU pipeline** eliminating CPU-GPU transfers during training
- **Vectorized environment design** for efficient batch processing
- **Domain randomization** capabilities for sim-to-real transfer
- **Variety of pre-built environments** for research benchmarking

This framework integrates with popular RL libraries (primarily RL-Games) and provides a consistent API for developing and training RL agents across diverse robotics tasks.

Sources: [README.md:1-10](), [setup.py:35-39]()

## System Architecture

IsaacGymEnvs follows a modular architecture designed to maximize performance while providing flexibility for research and development.

### Core Architecture Diagram

```mermaid
graph TD
    subgraph "IsaacGymEnvs Framework"
        A["isaacgymenvs.make()"] --> B["VecTask Base Class"]
        B --> C["Task Implementations"]
        C --> C1["Locomotion Tasks"]
        C --> C2["Manipulation Tasks"]
        C --> C3["Factory/Industrial Tasks"]
        
        D["Training System"] --> D1["train.py"]
        D1 --> D2["RL-Games Integration"]
        D1 --> D3["Hydra Configuration"]
        
        E["Domain Randomization"] --> E1["Manual DR"]
        E --> E2["Automatic DR (ADR)"]
        
        B <--> D
        E <--> B
    end
    
    subgraph "Isaac Gym Core"
        F["GPU Physics"]
        G["Rendering"]
    end
    
    B <--> F
    B <--> G
```

The architecture is structured around the `VecTask` base class, which provides the foundation for all environments. Task implementations extend this base class to define specific robotic tasks, and the training system interacts with these tasks through a standardized interface.

Sources: [docs/framework.md:6-15](), [README.md:146-151]()

### VecTask Class Hierarchy

```mermaid
classDiagram
    class VecTask {
        +create_sim()
        +pre_physics_step(actions)
        +post_physics_step()
        +reset()
        +reset_idx(env_ids)
        +step(actions)
        +apply_randomizations(dr_params)
    }
    
    class TaskImplementations {
        +AllegroHand
        +ShadowHand
        +Ant
        +Humanoid
        +AnymalTerrain
        +FrankaCabinet
        +FactoryTask
        +IndustRealTask
        +etc...
    }
    
    VecTask <|-- TaskImplementations
```

The `VecTask` base class provides the core functionality that all tasks build upon, including methods for simulation initialization, physics stepping, environment reset, and domain randomization.

Sources: [docs/framework.md:36-100](), [README.md:146-151]()

## Key Components

### Environment Creation API

IsaacGymEnvs provides a simple API to create vectorized environments through the `isaacgymenvs.make()` function. This creates standard Gym-compatible environments that can be used with various RL frameworks.

```python
import isaacgym
import isaacgymenvs
import torch

envs = isaacgymenvs.make(
    seed=0, 
    task="Ant", 
    num_envs=2000, 
    sim_device="cuda:0",
    rl_device="cuda:0",
)
```

This API makes it easy to integrate IsaacGymEnvs with third-party RL libraries beyond the built-in RL-Games integration.

Sources: [README.md:28-52]()

### Training Pipeline

The training process is managed through a training script (`train.py`) that leverages the Hydra configuration framework and integrates with RL-Games for reinforcement learning algorithms.

```mermaid
sequenceDiagram
    participant User
    participant train.py
    participant Hydra
    participant RLGames
    participant VecTask
    participant IsaacGym
    
    User->>train.py: python train.py task=TaskName
    train.py->>Hydra: Load configuration
    Hydra-->>train.py: Return config
    train.py->>VecTask: Create environment
    VecTask->>IsaacGym: Initialize simulation
    IsaacGym-->>VecTask: Return simulation handle
    train.py->>RLGames: Initialize algorithm
    
    loop Training Loop
        RLGames->>VecTask: Get observations
        VecTask-->>RLGames: Return observations
        RLGames->>RLGames: Compute actions
        RLGames->>VecTask: Apply actions
        VecTask->>IsaacGym: Step simulation
        VecTask->>VecTask: Compute rewards
        VecTask-->>RLGames: Return rewards
        RLGames->>RLGames: Update policy
    end
```

This diagram illustrates the flow of data and control during the training process, showing how the various components interact.

Sources: [README.md:57-85](), [docs/framework.md:7-34]()

### Available Environment Tasks

IsaacGymEnvs includes a variety of pre-built environment tasks across different categories:

| Category | Tasks | Description |
|----------|-------|-------------|
| Locomotion | Ant, Humanoid, AnymalTerrain, Ingenuity | Tasks focused on teaching agents to walk, run, or fly |
| Manipulation | AllegroHand, ShadowHand, FrankaCabinet, BallBalance | Dexterous manipulation tasks with robotic hands and arms |
| Factory/Industrial | FactoryTaskNutBoltPick, FactoryTaskNutBoltPlace, IndustRealTaskPegsInsert | Realistic industrial automation tasks |
| Motion-Based | HumanoidAMP | Tasks using motion capture data for realistic character animation |

Each task inherits from the `VecTask` base class and implements the specific simulation environment, reward function, and observation space needed for that task.

Sources: [README.md:146-154](), [docs/release_notes.md:11-71]()

### Domain Randomization

IsaacGymEnvs includes a robust domain randomization framework to help with sim-to-real transfer, allowing both manual and automatic domain randomization:

```mermaid
graph TD
    A["Domain Randomization"] --> B["Manual DR"]
    A --> C["Automatic DR (ADR)"]
    
    B --> B1["Physics Parameters"]
    B --> B2["Robot Parameters"]
    B --> B3["Environment Parameters"]
    
    C --> C1["Performance-based Adaptation"]
    C --> C2["Curriculum Learning"]
    
    D["VecTask.apply_randomizations()"] --> B
    D --> C
```

Domain randomization helps bridge the reality gap by varying simulation parameters during training, making policies more robust to real-world conditions.

Sources: [README.md:156-159](), [docs/release_notes.md:35-36]()

## Framework Benefits

### Performance

The main benefit of IsaacGymEnvs is its performance. By leveraging GPU-accelerated physics simulation and an end-to-end GPU pipeline, it can simulate thousands of environments in parallel, significantly speeding up RL training compared to traditional CPU-based simulators.

### Ease of Use

The framework provides a user-friendly API built on top of the Gym interface, making it compatible with existing RL codebases. Configuration is managed through Hydra, allowing for easy customization of environments and training parameters.

### Extensibility

Researchers can create custom tasks by extending the `VecTask` base class and implementing the required methods. The framework also supports integration with external RL libraries beyond the built-in RL-Games integration.

Sources: [README.md:8-23](), [docs/framework.md:103-178]()

## Version Information

The current version of IsaacGymEnvs is 1.5.1, which includes:

- Various benchmark environments for high-speed robot learning
- Integration with RL-Games for reinforcement learning algorithms
- Support for domain randomization and sim-to-real transfer
- Multi-GPU training capabilities
- Population-based training support

Sources: [docs/release_notes.md:1-82](), [setup.py:35-39]()

For information on getting started with IsaacGymEnvs, including installation and basic usage, see [Getting Started](#2).

---

