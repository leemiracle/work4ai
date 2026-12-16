<!-- source: DeepWiki mcp.deepwiki.com · repo unitreerobotics/unitree_rl_gym · page 4 Supported Robots · fetched 2026-11-13 -->

# Supported Robots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [legged_gym/envs/__init__.py](legged_gym/envs/__init__.py)
- [legged_gym/envs/g1/g1_config.py](legged_gym/envs/g1/g1_config.py)
- [legged_gym/envs/go2/go2_config.py](legged_gym/envs/go2/go2_config.py)
- [legged_gym/envs/h1/h1_config.py](legged_gym/envs/h1/h1_config.py)
- [legged_gym/envs/h1_2/README.md](legged_gym/envs/h1_2/README.md)
- [legged_gym/envs/h1_2/h1_2_config.py](legged_gym/envs/h1_2/h1_2_config.py)
- [resources/robots/h1/urdf/h1.urdf](resources/robots/h1/urdf/h1.urdf)

</details>



This page provides a technical overview of the robot models supported by the Unitree RL Gym framework. The framework currently supports four Unitree robot models: Go2, G1, H1, and H1_2 [README.md:9-10]().

## Robot Models Overview

The Unitree RL Gym supports various legged robots manufactured by Unitree Robotics. Each robot has different physical characteristics, degrees of freedom (DOF), and joint configurations, which are represented in the simulation environments and deployment interfaces.

```mermaid
graph TD
    subgraph "Robot Model Entities"
        direction TB
        B["LeggedRobot (Base Class)"]
        GO2["Go2 (Task Name)"]
        G1["G1Robot (Class)"]
        H1["H1Robot (Class)"]
        H1_2["H1_2Robot (Class)"]
    end
    
    B --> GO2
    B --> G1
    B --> H1
    B --> H1_2
    
    subgraph "Configuration Mapping"
        direction TB
        BC["LeggedRobotCfg"]
        GO2C["GO2RoughCfg"]
        G1C["G1RoughCfg"]
        H1C["H1RoughCfg"]
        H1_2C["H1_2RoughCfg"]
    end
    
    BC --> GO2C
    BC --> G1C
    BC --> H1C
    BC --> H1_2C
    
    GO2 -.-> GO2C
    G1 -.-> G1C
    H1 -.-> H1C
    H1_2 -.-> H1_2C
```

Sources: [legged_gym/envs/__init__.py:3-10](), [README.md:9-10]()

The following table summarizes the key characteristics of each supported robot as defined in their respective configuration files:

| Robot | Type | Active DOF | Observation Dim | Action Dim | Config Class |
|-------|------|------------|-----------------|------------|--------------|
| Go2   | Quadruped | 12 | (Inherited) | 12 | `GO2RoughCfg` |
| G1    | Humanoid | 12 (Legs) | 47 | 12 | `G1RoughCfg` |
| H1    | Humanoid | 10 (Legs) | 41 | 10 | `H1RoughCfg` |
| H1_2  | Humanoid | 12 (Legs) | 47 | 12 | `H1_2RoughCfg` |

Sources: [legged_gym/envs/go2/go2_config.py:3](), [legged_gym/envs/g1/g1_config.py:23-25](), [legged_gym/envs/h1/h1_config.py:30-32](), [legged_gym/envs/h1_2/h1_2_config.py:38-40]()

## Robot Registration System

The robot models are registered in the `task_registry` system [legged_gym/envs/__init__.py:12](), which allows for consistent access to robot-specific configurations and environments using a string identifier passed via the `--task` argument [README.md:44]().

```mermaid
flowchart LR
    subgraph "task_registry.register() [legged_gym/envs/__init__.py]"
        TR["Task Registry"]
        TR --> |"go2"| GO2_REG["LeggedRobot + GO2RoughCfg"]
        TR --> |"h1"| H1_REG["H1Robot + H1RoughCfg"]
        TR --> |"h1_2"| H12_REG["H1_2Robot + H1_2RoughCfg"]
        TR --> |"g1"| G1_REG["G1Robot + G1RoughCfg"]
    end
    
    subgraph "CLI Entry Points"
        TRAIN["train.py --task"]
        PLAY["play.py --task"]
        TRAIN --> TR
        PLAY --> TR
    end
```

Sources: [legged_gym/envs/__init__.py:14-17](), [README.md:44-48]()

## Supported Robot Details

### Go2 Robot
Go2 is a quadruped robot. In this framework, it uses the standard `LeggedRobot` base class for its environment implementation [legged_gym/envs/__init__.py:14](). Its configuration defines a 12-DOF system with 3 joints per leg (hip, thigh, calf) [legged_gym/envs/go2/go2_config.py:7-20]().

### G1 Robot
G1 is a humanoid robot. The environment uses the `G1Robot` class [legged_gym/envs/g1/g1_env.py](). The configuration defines 12 active degrees of freedom for locomotion, focusing on the legs (hip yaw/roll/pitch, knee, and ankle pitch/roll) [legged_gym/envs/g1/g1_config.py:7-18]().
For details, see [G1 Robot](#4.3).

### H1 Robot
H1 is a full-sized humanoid. It uses the `H1Robot` class [legged_gym/envs/h1/h1_env.py]() and its URDF is located at `resources/robots/h1/urdf/h1.urdf` [legged_gym/envs/h1/h1_config.py:72](). The locomotion task is configured for 10 degrees of freedom [legged_gym/envs/h1/h1_config.py:32]().
For details, see [H1 Robot](#4.2).

### H1_2 Robot
H1_2 is an updated version of the H1 humanoid. The framework uses a simplified URDF for this model to improve simulation stability, fixing joints in the hands, wrists, and elbows [legged_gym/envs/h1_2/README.md:3-9](). It utilizes 12 active degrees of freedom for locomotion [legged_gym/envs/h1_2/h1_2_config.py:40]().
For details, see [H1_2 Robot](#4.1).

## Robot Implementation Structure

Each robot is defined by three primary components:
1.  **URDF Asset**: Physical description (e.g., `h1_2_12dof.urdf`) [legged_gym/envs/h1_2/h1_2_config.py:81]().
2.  **Environment Class**: Logic for observations and rewards (e.g., `H1_2Robot`) [legged_gym/envs/h1_2/h1_2_env.py]().
3.  **Configuration**: Parameters for simulation, control, and PPO (e.g., `H1_2RoughCfg`) [legged_gym/envs/h1_2/h1_2_config.py:4]().

```mermaid
flowchart TD
    subgraph "Robot Implementation Logic"
        direction TB
        URDF["URDF (resources/robots/)"]
        CFG["Config (legged_gym/envs/robot_config.py)"]
        ENV["Env Class (legged_gym/envs/robot_env.py)"]
    end
    
    URDF --> |"asset.file path"| CFG
    CFG --> |"passed to"| REG["task_registry.register"]
    ENV --> |"passed to"| REG
    
    subgraph "Deployment Assets"
        YAML["deploy/deploy_mujoco/configs/*.yaml"]
        PT["deploy/pre_train/*/motion.pt"]
    end
    
    REG --> |"Generates Policy"| PT
    PT --> |"Referenced in"| YAML
```

Sources: [legged_gym/envs/h1_2/h1_2_config.py:80-82](), [legged_gym/envs/__init__.py:14-17](), [README.md:112]()

## Deployment Paths

Policies trained for these robots can be deployed across the full pipeline:
*   **Sim2Sim**: Using MuJoCo via `deploy/deploy_mujoco/deploy_mujoco.py` and robot-specific YAML configs [README.md:98-107]().
*   **Sim2Real**: Using `deploy/deploy_real/deploy_real.py` for physical hardware [README.md:128-134]().

Sources: [README.md:28-35]()

---

