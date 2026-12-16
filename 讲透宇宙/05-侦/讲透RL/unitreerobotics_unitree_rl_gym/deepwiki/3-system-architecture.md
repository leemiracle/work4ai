<!-- source: DeepWiki mcp.deepwiki.com · repo unitreerobotics/unitree_rl_gym · page 3 System Architecture · fetched 2026-11-13 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [legged_gym/envs/base/legged_robot.py](legged_gym/envs/base/legged_robot.py)
- [legged_gym/scripts/play.py](legged_gym/scripts/play.py)
- [legged_gym/scripts/train.py](legged_gym/scripts/train.py)
- [legged_gym/utils/task_registry.py](legged_gym/utils/task_registry.py)

</details>



This document provides a comprehensive overview of the Unitree RL Gym system architecture. It explains the high-level organization, core components, and how they interact to form a complete reinforcement learning pipeline for training and deploying control policies on Unitree robots.

For specific details about the Task Registry, see [Task Registry](#3.1). For information about the LeggedRobot base class, see [Legged Robot Base Class](#3.2). For details about robot configurations, see [Robot Configurations](#3.3).

## Core System Components

The Unitree RL Gym system architecture consists of several interconnected components organized around a modular design. The architecture enables a complete workflow from policy training in simulation to deploying on physical robots.

### System Entity Relationship
The following diagram maps high-level system components to their respective code entities.

```mermaid
graph TD
    subgraph "Core Architecture"
        TR["task_registry (TaskRegistry)"]
        LG["legged_gym (Package)"]
        TRAIN["train.py (Script)"]
        PLAY["play.py (Script)"]
        DEPLOY_MJ["deploy_mujoco.py (Script)"]
        DEPLOY_REAL["deploy_real.py (Script)"]
        RSL["rsl_rl (Library)"]
        ISAAC["isaacgym (Library)"]
        
        LG --- TR
        TR --> TRAIN
        TR --> PLAY
        LG --> DEPLOY_MJ
        LG --> DEPLOY_REAL
        
        TRAIN --> RSL
        TRAIN --> ISAAC
        PLAY --> ISAAC
    end
    
    subgraph "Robot Environments"
        GO2["Go2 (Registered Task)"]
        G1["G1 (Registered Task)"]
        H1["H1 (Registered Task)"]
        H1_2["H1_2 (Registered Task)"]
        BASE["LeggedRobot (Base Class)"]
        
        BASE --> GO2
        BASE --> G1
        BASE --> H1
        BASE --> H1_2
        
        TR -.-> BASE
    end
    
    subgraph "Configuration System"
        BASE_CFG["LeggedRobotCfg (Base Class)"]
        PPO_CFG["LeggedRobotCfgPPO (Base Class)"]
        ROBOT_CFG["Robot-specific Configs (Inherited)"]
        
        BASE_CFG --> ROBOT_CFG
        PPO_CFG --> ROBOT_CFG
    end
```

Sources:
- [legged_gym/utils/task_registry.py:15-127]()
- [legged_gym/scripts/train.py:11-14]()
- [legged_gym/scripts/play.py:15-45]()
- [legged_gym/envs/base/legged_robot.py:21-47]()

## Training to Deployment Workflow

The system implements a complete workflow from training to deployment, consisting of four main stages:

```mermaid
flowchart LR
    subgraph "Training Stage"
        train["train.py
        Isaac Gym Simulation"]
        checkpoint["model_&lt;iteration&gt;.pt
        Checkpoint"]
    end
    
    subgraph "Evaluation Stage"
        play["play.py
        Visualization"]
        export["Exported Policies:
        policy_1.pt (MLP)
        policy_lstm_1.pt (RNN)"]
    end
    
    subgraph "Deployment Stage"
        sim2sim["deploy_mujoco.py
        MuJoCo Simulation"]
        sim2real["deploy_real.py
        Physical Robot"]
    end
    
    train --> checkpoint
    checkpoint --> play
    play --> export
    export --> sim2sim
    export --> sim2real
```

### 1. Training

The training process uses `train.py` to train policies in Isaac Gym's parallelized simulation environment [legged_gym/scripts/train.py:11-14](). The workflow leverages the `task_registry` to create environments and algorithm runners.

```python
# Training workflow in train.py
env, env_cfg = task_registry.make_env(name=args.task, args=args)
ppo_runner, train_cfg = task_registry.make_alg_runner(env=env, name=args.task, args=args)
ppo_runner.learn(num_learning_iterations=train_cfg.runner.max_iterations, init_at_random_ep_len=True)
```

Sources:
- [legged_gym/scripts/train.py:11-14]()
- [legged_gym/utils/task_registry.py:36-73]()

### 2. Evaluation

The `play.py` script is used to visualize and evaluate trained policies in the Isaac Gym simulator [legged_gym/scripts/play.py:15-45](). It also allows exporting policies as JIT modules for deployment.

```python
# Evaluation and Export workflow in play.py
env, _ = task_registry.make_env(name=args.task, args=args, env_cfg=env_cfg)
ppo_runner, train_cfg = task_registry.make_alg_runner(env=env, name=args.task, args=args, train_cfg=train_cfg)
policy = ppo_runner.get_inference_policy(device=env.device)
# Export policy as a jit module
export_policy_as_jit(ppo_runner.alg.actor_critic, path)
```

Sources:
- [legged_gym/scripts/play.py:33-40]()
- [README.md:81-84]()

### 3. Deployment

The final stage involves deploying trained policies either to:
- MuJoCo simulation (sim2sim) using `deploy/deploy_mujoco/deploy_mujoco.py` [README.md:98-99]()
- Physical robots (sim2real) using `deploy/deploy_real/deploy_real.py` [README.md:128-129]()

## Task Registry System

The `TaskRegistry` is a central component that manages environment registration, creation, and configuration. It acts as a factory for creating environments and algorithm runners [legged_gym/utils/task_registry.py:15-127]().

```mermaid
classDiagram
    class TaskRegistry {
        +task_classes: dict
        +env_cfgs: dict
        +train_cfgs: dict
        +register(name, task_class, env_cfg, train_cfg)
        +get_task_class(name)
        +get_cfgs(name)
        +make_env(name, args, env_cfg)
        +make_alg_runner(env, name, args, train_cfg, log_root)
    }
    
    class VecEnv {
        +step(actions)
        +get_observations()
        +reset()
    }
    
    class OnPolicyRunner {
        +learn(num_learning_iterations)
        +get_inference_policy(device)
        +load(path)
    }
    
    TaskRegistry --> VecEnv : creates via make_env()
    TaskRegistry --> OnPolicyRunner : creates via make_alg_runner()
```

The Task Registry maintains mappings between task names and:
1. Environment classes (`task_classes`) [legged_gym/utils/task_registry.py:17]()
2. Environment configurations (`env_cfgs`) [legged_gym/utils/task_registry.py:18]()
3. Training configurations (`train_cfgs`) [legged_gym/utils/task_registry.py:19]()

Sources:
- [legged_gym/utils/task_registry.py:15-127]()

## Configuration System

The configuration system uses an inheritance-based approach to manage robot properties and simulation parameters. `LeggedRobotCfg` and `LeggedRobotCfgPPO` serve as the base structures [legged_gym/utils/task_registry.py:13]() which are then specialized for each robot (e.g., Go2, G1, H1).

Sources:
- [legged_gym/utils/task_registry.py:13-14]()
- [legged_gym/envs/base/legged_robot_config.py:19]()

## Environment Class Hierarchy

The environment system uses an inheritance-based approach. All legged robot environments inherit from `LeggedRobot`, which in turn inherits from `BaseTask` [legged_gym/envs/base/legged_robot.py:21]().

```mermaid
classDiagram
    class BaseTask {
        +step(actions)
        +reset()
    }

    class LeggedRobot {
        +step(actions)
        +post_physics_step()
        +check_termination()
        +compute_reward()
        +reset_idx(env_ids)
    }
    
    class Go2Environment {
        +robot-specific configurations
    }
    
    class G1Environment {
        +robot-specific configurations
    }
    
    BaseTask <|-- LeggedRobot
    LeggedRobot <|-- Go2Environment
    LeggedRobot <|-- G1Environment
```

Sources:
- [legged_gym/envs/base/legged_robot.py:15-21]()
- [legged_gym/envs/base/legged_robot.py:49-80]()

## Data Flow During Training

```mermaid
sequenceDiagram
    participant train_py as train.py
    participant task_registry as task_registry
    participant Environment as LeggedRobot Instance
    participant PPO_Runner as OnPolicyRunner
    
    train_py->>task_registry: make_env(name=args.task)
    task_registry->>Environment: __init__(cfg, sim_params, ...)
    Environment-->>train_py: env instance
    
    train_py->>task_registry: make_alg_runner(env, name=args.task)
    task_registry->>PPO_Runner: __init__(env, train_cfg_dict, ...)
    PPO_Runner-->>train_py: ppo_runner instance
    
    train_py->>PPO_Runner: learn(num_learning_iterations)
    
    loop Training Loop (Inside RSL_RL)
        PPO_Runner->>Environment: step(actions)
        Environment->>Environment: _compute_torques()
        Environment->>Environment: gym.simulate()
        Environment->>Environment: post_physics_step()
        Environment-->>PPO_Runner: obs_buf, rew_buf, etc.
    end
```

Sources:
- [legged_gym/scripts/train.py:11-14]()
- [legged_gym/envs/base/legged_robot.py:49-80]()
- [legged_gym/utils/task_registry.py:75-126]()

## System Components Table

| Component | Description | Responsibility |
|-----------|-------------|----------------|
| `legged_gym` | Main library | Provides base classes and utilities for RL with legged robots |
| `task_registry` | Registration system | Manages environment registration and creation [legged_gym/utils/task_registry.py:15]() |
| `train.py` | Training script | Handles the training process using PPO algorithm [legged_gym/scripts/train.py:11]() |
| `play.py` | Evaluation script | Visualizes trained policies and exports them [legged_gym/scripts/play.py:15]() |
| `deploy_mujoco.py` | MuJoCo deployment | Deploys trained policies to MuJoCo simulator [README.md:98]() |
| `deploy_real.py` | Real robot deployment | Deploys trained policies to physical robots [README.md:128]() |
| `LeggedRobot` | Base environment class | Provides common functionality for robot environments [legged_gym/envs/base/legged_robot.py:21]() |
| `LeggedRobotCfg` | Base configuration | Defines basic robot and simulation parameters [legged_gym/envs/base/legged_robot_config.py:19]() |

Sources:
- [legged_gym/utils/task_registry.py:15-127]()
- [legged_gym/scripts/train.py:1-18]()
- [legged_gym/scripts/play.py:1-51]()
- [legged_gym/envs/base/legged_robot.py:21-47]()

---

