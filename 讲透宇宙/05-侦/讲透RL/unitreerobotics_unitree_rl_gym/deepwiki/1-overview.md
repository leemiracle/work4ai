<!-- source: DeepWiki mcp.deepwiki.com · repo unitreerobotics/unitree_rl_gym · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [doc/setup_en.md](doc/setup_en.md)
- [doc/setup_zh.md](doc/setup_zh.md)
- [setup.py](setup.py)

</details>



The Unitree RL Gym is a comprehensive framework for training, evaluating, and deploying reinforcement learning policies for Unitree robots. It provides a complete pipeline from simulation-based training to deployment on physical hardware, supporting various Unitree models including Go2, G1, H1, and H1_2 [README.md:8-10]().

This page provides a high-level overview of the system's components, architecture, and workflow. For detailed installation instructions, see [Installation & Setup](#1.1). For an explanation of the directory organization, see [Project Structure](#1.2).

Sources: [README.md:8-10](), [setup.py:4-11]()

## Core Components

The Unitree RL Gym consists of four primary components that form a complete reinforcement learning pipeline. It bridges high-level reinforcement learning logic with low-level hardware interfaces and physics engines.

### Natural Language to Code Entity Mapping (Architecture)

The following diagram maps the conceptual components of the RL pipeline to their specific implementations and dependencies in the codebase.

```mermaid
flowchart TD
    subgraph "Core Components (Python Scripts)"
        TR["Training
        'train.py'"]
        PL["Play/Evaluation
        'play.py'"]
        STS["Sim2Sim
        'deploy_mujoco.py'"]
        STR["Sim2Real
        'deploy_real.py'"]
    end
    
    subgraph "External Libraries (Code Entities)"
        RSL["'rsl_rl'
        (PPO Implementation)"]
        ISAAC["'isaacgym'
        (Parallel Physics)"]
        MUJOCO["'mujoco'
        (Validation Sim)"]
        SDK["'unitree_sdk2py'
        (Robot Communication)"]
    end
    
    TR --> PL
    PL --> STS
    PL --> STR
    
    TR --> RSL
    TR --> ISAAC
    PL --> ISAAC
    STS --> MUJOCO
    STR --> SDK
```

*   **Training System**: Utilizes `isaacgym` for parallel physics simulation and `rsl_rl` for implementing PPO (Proximal Policy Optimization) [README.md:147-148]().
*   **Play/Evaluation System**: Visualizes results and exports the Actor network as `.pt` files [README.md:81-83]().
*   **Sim2Sim System**: Transfers policies to the MuJoCo simulator to ensure they are not overfit to Isaac Gym characteristics [README.md:34]().
*   **Sim2Real System**: Deploys policies to physical hardware via the `unitree_sdk2_python` interface [README.md:150]().

Sources: [README.md:32-35](), [README.md:144-150](), [setup.py:11]()

## Supported Robots

The system supports a variety of Unitree models, ranging from quadrupeds to humanoids [README.md:9-10]().

| Robot Model | Type | Training Task Identifier |
|-------------|------|--------------------------|
| **Go2**     | Quadruped | `go2` |
| **G1**      | Humanoid | `g1` |
| **H1**      | Humanoid | `h1` |
| **H1_2**    | Humanoid | `h1_2` |

Each robot model has specific configuration files and URDF descriptions, but they all share a unified workflow [README.md:48]().

Sources: [README.md:9-10](), [README.md:48]()

## Workflow Overview

The complete workflow for training and deploying reinforcement learning policies consists of four main stages.

### Workflow Code Mapping

The following diagram illustrates the data flow and file interactions between the main execution scripts.

```mermaid
sequenceDiagram
    participant TR as "legged_gym/scripts/train.py"
    participant PL as "legged_gym/scripts/play.py"
    participant S2S as "deploy/deploy_mujoco/deploy_mujoco.py"
    participant S2R as "deploy/deploy_real/deploy_real.py"
    
    Note over TR: Isaac Gym Training
    TR->>TR: PPO optimization loop
    TR->>PL: Saves 'model_XXX.pt' in 'logs/'
    
    Note over PL: Policy Evaluation & Export
    PL->>PL: Visual verification
    PL->>S2S: Exports 'policy_1.pt' (MLP) or 'policy_lstm_1.pt' (RNN)
    PL->>S2R: Exports 'policy_1.pt' (MLP) or 'policy_lstm_1.pt' (RNN)
    
    Note over S2S: MuJoCo Validation
    S2S->>S2S: Run with 'g1.yaml' or similar config
    
    Note over S2R: Physical Deployment
    S2R->>S2R: Real-time control via SDK2
```

1.  **Training**: Run via `train.py` using the `--task` argument. It saves models to the `logs/` directory [README.md:44-61]().
2.  **Evaluation (Play)**: Run via `play.py`. This script is responsible for exporting the policy into a format compatible with deployment scripts (MLP or RNN) [README.md:70-83]().
3.  **Sim2Sim**: Uses `deploy_mujoco.py` to run the exported policy in MuJoCo, typically configured via YAML files in `deploy/deploy_mujoco/configs/` [README.md:98-102]().
4.  **Sim2Real**: The final stage involves `deploy_real.py` for Python-based deployment or `deploy/deploy_real/cpp_g1` for high-performance C++ deployment [README.md:128-148]().

Sources: [README.md:26-35](), [README.md:44-61](), [README.md:70-83](), [README.md:98-102](), [README.md:128-148]()

## System Architecture

The Unitree RL Gym is built using a modular architecture that separates environment logic, robot configurations, and deployment interfaces.

### Task Registry and Base Classes

The system uses a central registration pattern to manage different robot tasks.

*   **Task Registry**: Manages the mapping between task names (e.g., `go2`, `g1`) and their respective environment classes and configurations.
*   **LeggedRobot**: The base environment class that provides common functionality like observation computation and reward processing.
*   **Robot Configurations**: Inheritance-based configuration classes (e.g., `LeggedRobotCfg`) define simulation parameters, asset paths, and reward weights.

### Deployment Architecture

For deployment, the system provides both Python and C++ implementations.
*   **Python Deployment**: Flexible and easy to iterate on, using `deploy_real.py` [README.md:128]().
*   **C++ Deployment**: Located in `deploy/deploy_real/cpp_g1`, this implementation uses **LibTorch** for high-performance inference on the robot's onboard computer [README.md:145-162]().

Sources: [README.md:128](), [README.md:145-162]()

## Dependencies

The system relies on several core external projects:

| Dependency | Purpose |
|------------|---------|
| **Isaac Gym** | High-performance parallel GPU physics simulation [doc/setup_en.md:59-61]() |
| **rsl_rl** | Implementation of the PPO algorithm [doc/setup_en.md:87-89]() |
| **MuJoCo** | Secondary physics engine for Sim2Sim validation [setup.py:11]() |
| **unitree_sdk2py** | Communication library for physical Unitree hardware [doc/setup_en.md:133-135]() |
| **PyTorch** | Neural network training and inference framework [doc/setup_en.md:51-53]() |

Sources: [doc/setup_en.md:51-151](), [setup.py:11]()

---

