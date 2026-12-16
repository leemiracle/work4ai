<!-- source: DeepWiki mcp.deepwiki.com · repo ac-93/tactile_gym · page 1 Tactile-Gym 2.0 Overview · fetched 2026-12-07 -->

# Tactile-Gym 2.0 Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/readme_videos/sim_ur5_digit_surf.gif](docs/readme_videos/sim_ur5_digit_surf.gif)
- [docs/readme_videos/sim_ur5_digitac_balance.gif](docs/readme_videos/sim_ur5_digitac_balance.gif)
- [examples/demo_surf_vert_env.py](examples/demo_surf_vert_env.py)
- [examples/demo_trained_agents.py](examples/demo_trained_agents.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tactile_gym/rl_envs/__init__.py](tactile_gym/rl_envs/__init__.py)
- [tactile_gym/sb3_helpers/params/__init__.py](tactile_gym/sb3_helpers/params/__init__.py)

</details>



Tactile-Gym 2.0 is an open-source reinforcement learning (RL) benchmark suite designed for tactile robotics [README.md:1-11](). It provides a collection of [PyBullet](https://github.com/bulletphysics/bullet3) environments where high-resolution tactile data serves as the primary observation for learning complex manipulation and exploration tasks [README.md:13](). The suite is specifically designed to facilitate sim-to-real transfer, allowing policies trained in simulation to be deployed on physical hardware without further fine-tuning [README.md:11]().

### System Purpose and Scope
The primary goal of Tactile-Gym 2.0 is to provide a standardized platform for comparing different tactile sensors and robot arms across diverse tasks [README.md:33-38](). It extends the original Tactile-Gym by adding support for multiple sensor types (Gelsight-style and TacTip-style) and new robot platforms like the DOBOT MG400 [README.md:11]().

### Architecture Overview
The codebase follows a modular design that separates the robot hardware, the tactile sensor simulation, and the RL task logic. This abstraction allows users to swap sensors and arms across different environments by modifying configuration dictionaries [README.md:77-78]().

#### High-Level Subsystems
- **Environment Layer**: Built on the OpenAI Gym interface, handling task-specific logic, rewards, and resets [tactile_gym/rl_envs/__init__.py:3-42]().
- **Robot Abstraction**: Standardized wrappers for different robot arms (UR5, MG400, etc.) providing consistent control interfaces [README.md:79-95]().
- **Tactile Simulation**: A pipeline that generates synthetic tactile images based on physics engine contacts [README.md:11]().
- **RL Pipeline**: Integration with Stable-Baselines3 (SB3) for training, evaluation, and hyperparameter management [tactile_gym/sb3_helpers/params/__init__.py:4-76]().

### Core Components Diagram
The following diagram illustrates how high-level system concepts map to specific code entities within the repository.

**System Architecture Mapping**
```mermaid
graph TD
    subgraph "RL Interface"
        A["Gym Registry"] -->|registers| B["Task Environments"]
        B -->|inherits| C["BaseTactileEnv"]
    end

    subgraph "Hardware Abstraction"
        C --> D["Robot Wrapper"]
        D --> E["BaseRobotArm"]
        E --> F["UR5 / MG400 / Panda"]
    end

    subgraph "Sensing Pipeline"
        C --> G["TactileSensor"]
        G --> H["TacTip / DIGIT / DigiTac"]
    end

    subgraph "Training Pipeline"
        I["train_agent.py"] -->|uses| J["import_parameters()"]
        J -->|loads| K["Task Params (e.g., edge_follow_params.py)"]
        I -->|configures| L["Stable-Baselines3 (PPO/SAC)"]
    end

    [tactile_gym/rl_envs/__init__.py] -.-> A
    [tactile_gym/rl_envs/base_tactile_env.py] -.-> C
    [tactile_gym/robot_sim/robot.py] -.-> D
    [tactile_gym/sb3_helpers/params/__init__.py] -.-> J
```
Sources: [README.md:77-95](), [tactile_gym/rl_envs/__init__.py:3-42](), [tactile_gym/sb3_helpers/params/__init__.py:4-76]()

### Supported Hardware
Tactile-Gym 2.0 supports a matrix of robot arms and tactile sensors, which can be combined to suit specific research needs.

| Category | Supported Entities |
| :--- | :--- |
| **Robot Arms** | UR5, DOBOT MG400, Franka Panda, Kuka iiwa [README.md:79-95]() |
| **Tactile Sensors** | TacTip (Optical/Biomimetic), DIGIT (Gelsight-style), DigiTac (Gelsight-style) [README.md:11]() |

For details on how to configure these combinations, see [Getting Started: Installation and Configuration](#1.1).

### Task Families
The benchmark suite is divided into two main categories of tasks:

1.  **Exploration Tasks**: Focused on traversing surfaces or following geometric features.
    *   `edge_follow-v0`: Following a randomly oriented edge [README.md:101]().
    *   `surface_follow-v0/v1/v2`: Traversing complex terrains while maintaining contact [README.md:102-104]().
2.  **Nonprehensile Manipulation**: Focused on manipulating objects without grasping.
    *   `object_push-v0`: Pushing objects to goal locations [README.md:83]().
    *   `object_roll-v0`: Rolling spherical objects [README.md:92]().
    *   `object_balance-v0`: Balancing objects on the sensor surface [README.md:94]().

### Workflow and Execution
The repository provides demo scripts for manual interaction and training scripts for RL.

**Code Execution Flow**
```mermaid
sequenceDiagram
    participant User
    participant Demo as "demo_example_env.py"
    participant Env as "TaskEnv (e.g. SurfaceFollowVertEnv)"
    participant Sim as "PyBullet / Robot Simulation"

    User->>Demo: Run script
    Demo->>Env: Instantiate with env_modes
    Env->>Sim: Load URDFs (Robot + Sensor)
    Env->>Sim: Initialize Task Assets
    loop Interaction Loop
        User->>Demo: Move Debug Sliders
        Demo->>Env: step(action)
        Env->>Sim: Apply Robot Control
        Sim-->>Env: Return Contact/State Data
        Env->>Env: get_tactile_obs()
        Env-->>Demo: Return Observation/Reward
    end
```
Sources: [examples/demo_surf_vert_env.py:17-56](), [examples/demo_surf_vert_env.py:67-94](), [README.md:63-70]()

### Next Steps
*   To install the suite and run your first demo, see [Getting Started: Installation and Configuration](#1.1).
*   To understand the configuration system and observation modes, see [Repository Structure and Key Concepts](#1.2).

Sources: [README.md:41-49](), [setup.py:18-37](), [requirements.txt:1-8]()

---

