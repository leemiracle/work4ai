<!-- source: DeepWiki mcp.deepwiki.com · repo unitreerobotics/unitree_rl_gym · page 2 Core Workflow · fetched 2026-11-13 -->

# Core Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [doc/setup_en.md](doc/setup_en.md)
- [doc/setup_zh.md](doc/setup_zh.md)

</details>



## Purpose and Scope

This document details the four-stage workflow that forms the core of the Unitree RL Gym system: **Train**, **Play**, **Sim2Sim**, and **Sim2Real**. It provides a high-level overview of the pipeline used to develop reinforcement learning policies, from initial simulation training to physical robot deployment.

The following child pages provide in-depth technical details for each stage:
- [Training](#2.1) — Detailed training process and configuration.
- [Evaluation](#2.2) — Visualization, evaluation, and policy export.
- [Sim2Sim Deployment](#2.3) — Deployment to the MuJoCo simulator.
- [Sim2Real Deployment](#2.4) — Deployment to physical Unitree hardware.

## End-to-End Workflow Overview

The Unitree RL Gym workflow follows a progressive path from Isaac Gym simulation to real-world application:

```mermaid
flowchart LR
    subgraph "Stage 1: Train"
        train["train.py
        Isaac Gym Simulation"]
        checkpoint["model_&lt;iteration&gt;.pt
        Checkpoints"]
    end
    
    subgraph "Stage 2: Play"
        play["play.py
        Evaluation & Visualization"]
        export["Exported Policies:
        policy_1.pt (MLP)
        policy_lstm_1.pt (RNN)"]
    end
    
    subgraph "Stage 3: Sim2Sim"
        mujoco["deploy_mujoco.py
        MuJoCo Simulation"]
    end
    
    subgraph "Stage 4: Sim2Real"
        real["deploy_real.py
        Physical Robot"]
    end
    
    train --> checkpoint
    checkpoint --> play
    play --> export
    export --> mujoco
    export --> real
```

Sources: [README.md:26-35]()

## Workflow Stages

### Stage 1: Train
The training phase utilizes the Isaac Gym simulator to allow the robot to interact with its environment. The goal is to find a policy that maximizes the rewards defined in the task configuration. For details, see [Training](#2.1).

*   **Entry Point**: `legged_gym/scripts/train.py` [README.md:44-45]()
*   **Key Parameters**: `--task` (e.g., `go2`, `g1`), `--num_envs`, and `--max_iterations`. [README.md:48-59]()
*   **Output**: Model checkpoints saved as `model_<iteration>.pt`. [README.md:61-61]()

### Stage 2: Play
The Play stage is used to visualize training results and verify policy performance. Critically, this stage handles the export of the Actor network for deployment. For details, see [Evaluation](#2.2).

*   **Entry Point**: `legged_gym/scripts/play.py` [README.md:70-71]()
*   **Export Behavior**: Standard MLP networks are saved as `policy_1.pt`, while RNN/LSTM networks are saved as `policy_lstm_1.pt`. [README.md:81-84]()
*   **Export Path**: `logs/{experiment_name}/exported/policies`. [README.md:81-81]()

### Stage 3: Sim2Sim (MuJoCo)
Before moving to hardware, policies are often tested in MuJoCo. This ensures the policy generalizes beyond Isaac Gym's specific simulation characteristics. For details, see [Sim2Sim Deployment](#2.3).

*   **Entry Point**: `deploy/deploy_mujoco/deploy_mujoco.py` [README.md:98-99]()
*   **Configuration**: Uses YAML files (e.g., `g1.yaml`) located in `deploy/deploy_mujoco/configs/`. [README.md:102-108]()
*   **Model Loading**: Defaults to `deploy/pre_train/{robot}/motion.pt` unless `policy_path` is updated in the YAML. [README.md:112-112]()

### Stage 4: Sim2Real (Physical Robot)
The final stage involves deploying the policy to physical hardware using the Unitree SDK. For details, see [Sim2Real Deployment](#2.4).

*   **Entry Point**: `deploy/deploy_real/deploy_real.py` [README.md:128-129]()
*   **Hardware Interface**: Requires a network interface (e.g., `enp3s0`) to communicate with the robot. [README.md:133-133]()
*   **Alternative Deployment**: A C++ implementation for G1 is also available in `deploy/deploy_real/cpp_g1`. [README.md:144-148]()

## Data Flow and Code Entities

The following diagram maps high-level workflow stages to specific scripts and configuration entities within the codebase.

```mermaid
flowchart TD
    subgraph "Isaac Gym Environment"
        train_script["legged_gym/scripts/train.py"]
        play_script["legged_gym/scripts/play.py"]
        task_cfg["LeggedRobotCfg"]
        ppo_cfg["LeggedRobotCfgPPO"]
    end
    
    subgraph "Deployment Environment"
        mujoco_script["deploy/deploy_mujoco/deploy_mujoco.py"]
        real_script["deploy/deploy_real/deploy_real.py"]
        yaml_cfg["deploy/&lt;env&gt;/configs/&lt;robot&gt;.yaml"]
    end

    subgraph "Artifacts"
        ckpt["logs/&lt;exp&gt;/model_&lt;N&gt;.pt"]
        exported["logs/&lt;exp&gt;/exported/policy_lstm_1.pt"]
    end

    train_script --> ckpt
    ckpt --> play_script
    play_script --> exported
    exported --> yaml_cfg
    yaml_cfg --> mujoco_script
    yaml_cfg --> real_script
```

Sources: [README.md:26-140]()

## Configuration and Artifact Management

The system manages different robot models and training runs through a structured directory and configuration hierarchy.

### Checkpoint and Export Structure
Checkpoints are generated during training, while deployment-ready policies are generated during the "Play" phase.

| Artifact Type | File Pattern | Source Directory |
| :--- | :--- | :--- |
| **Training Checkpoint** | `model_<iteration>.pt` | `logs/<experiment_name>/<run_name>/` |
| **Exported MLP Policy** | `policy_1.pt` | `logs/<experiment_name>/exported/policies/` |
| **Exported LSTM Policy** | `policy_lstm_1.pt` | `logs/<experiment_name>/exported/policies/` |
| **Pre-trained Model** | `motion.pt` | `deploy/pre_train/<robot>/` |

Sources: [README.md:61-61](), [README.md:81-84](), [README.md:112-112]()

### Deployment Configuration Mapping
Deployment scripts (`deploy_mujoco.py` and `deploy_real.py`) rely on YAML configurations that bridge the gap between the RL policy and the target environment's specific parameters.

```mermaid
graph TD
    subgraph "Code Entity: deploy/&lt;stage&gt;/configs/"
        G1_YAML["g1.yaml"]
        H1_YAML["h1.yaml"]
        H1_2_YAML["h1_2.yaml"]
    end

    subgraph "System Targets"
        MUJOCO["MuJoCo Simulator"]
        REAL["Physical Robot (SDK2)"]
    end

    G1_YAML --> MUJOCO
    H1_YAML --> MUJOCO
    G1_YAML --> REAL
    H1_YAML --> REAL
```

Sources: [README.md:102-108](), [README.md:133-134]()

---

