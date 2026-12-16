# Page: Tactile-Gym 2.0 Overview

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

# Page: Getting Started: Installation and Configuration

# Getting Started: Installation and Configuration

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



This page provides a comprehensive guide to setting up the `tactile_gym` environment, configuring the simulation parameters, and running initial demonstrations. The package is designed for Reinforcement Learning (RL) research focusing on high-resolution tactile sensors (TacTip, DIGIT, DigiTac) integrated with industrial robot arms (UR5, MG400) in PyBullet.

## Installation

The installation process handles Python dependencies and ensures that the extensive asset library (URDFs, meshes, and textures) is correctly mapped within the package.

### Prerequisites
The codebase has been developed and tested on **Ubuntu 18.04** using **Python 3.8** [README.md:54-54]().

### Steps
1. **Clone the repository**:
   ```bash
   git clone https://github.com/yijionglin/tactile_gym_2
   cd tactile_gym
   ```
2. **Install the package**:
   The `setup.py` script automatically reads dependencies from `requirements.txt` and includes all necessary simulation assets [setup.py:9-37]().
   ```bash
   python setup.py install
   ```

### Dependencies
The following core libraries are required for simulation and training [requirements.txt:1-8]():
* `pybullet >= 3.1.0`: Physics engine and visualization.
* `stable_baselines3 >= 1.0`: RL algorithm implementations (PPO, SAC).
* `opencv-python >= 4.5.1`: Processing tactile images.
* `opensimplex`: Procedural generation of terrain for surface following.
* `numpy`, `matplotlib`, `six`.

**Sources:** [README.md:53-61](), [setup.py:1-37](), [requirements.txt:1-8]()

---

## Configuration with env_params.py

The behavior of the environments is primarily controlled through an `env_modes` dictionary. While many examples define this locally, it is the standard interface for configuring robot types, sensor types, and observation modalities.

### Key Configuration Keys
| Key | Description | Options |
| :--- | :--- | :--- |
| `arm_type` | Selects the robot manipulator. | `"ur5"`, `"mg400"`, `"panda"`, `"iiwa"` |
| `tactile_sensor_name`| Selects the tactile sensor head. | `"tactip"`, `"digit"`, `"digitac"` |
| `observation_mode` | Defines the data returned by `step()`. | `"oracle"`, `"tactile"`, `"visual"`, `"visuotactile"` |
| `control_mode` | Defines the action space mapping. | `"TCP_position_control"`, `"TCP_velocity_control"` |
| `movement_mode` | Restricts the degrees of freedom. | `"yz"`, `"xRz"`, `"xyz"`, `"xyzRxRy"` |

**Sources:** [examples/demo_surf_vert_env.py:17-48](), [README.md:77-78]()

---

## Gym Environment Registration

`tactile_gym` uses standard OpenAI Gym registration, allowing environments to be instantiated via `gym.make()`. The entry points are defined in `tactile_gym/rl_envs/__init__.py`.

### Registered Environments
| ID | Entry Point Class |
| :--- | :--- |
| `edge_follow-v0` | `EdgeFollowEnv` [tactile_gym/rl_envs/__init__.py:3-6]() |
| `surface_follow-v0` | `SurfaceFollowAutoEnv` [tactile_gym/rl_envs/__init__.py:14-17]() |
| `surface_follow-v2` | `SurfaceFollowVertEnv` [tactile_gym/rl_envs/__init__.py:39-41]() |
| `object_push-v0` | `ObjectPushEnv` [tactile_gym/rl_envs/__init__.py:29-32]() |
| `object_balance-v0` | `ObjectBalanceEnv` [tactile_gym/rl_envs/__init__.py:33-36]() |

**Sources:** [tactile_gym/rl_envs/__init__.py:1-42]()

---

## Running Demos

### 1. Manual Control Demo
To verify the installation and explore environment physics, use the demo scripts in the `examples/` directory. These scripts often include PyBullet debug sliders for manual teleoperation.

**Example: Surface Follow (Vertical)**
The script `examples/demo_surf_vert_env.py` instantiates a `SurfaceFollowVertEnv` and uses `demo_rl_env` to run a control loop where actions are sourced from GUI sliders [examples/demo_surf_vert_env.py:50-94]().

### 2. Trained Agent Demo
The `examples/demo_trained_agents.py` script provides a unified interface to load and evaluate pre-trained models using Stable-Baselines3.

**Command Structure:**
```bash
python examples/demo_trained_agents.py -env surface_follow-v0 -algo rad_ppo -obs tactile
```
This script calls `final_evaluation()` from `eval_agent_utils.py`, which handles loading the policy from the `saved_models/` directory structure [examples/demo_trained_agents.py:44-57]().

### Data Flow: Demo Execution
The following diagram illustrates how a demo script bridges the gap between the user interface and the environment logic.

**Demo Control Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Input (Sliders/Args)"]
    end

    subgraph "Code Entity Space"
        DemoScript["examples/demo_surf_vert_env.py"]
        BaseEnv["tactile_gym.rl_envs.base_tactile_env.BaseTactileEnv"]
        PB["PyBullet Server"]
        DemoLoop["tactile_gym.rl_envs.demo_rl_env_base.demo_rl_env"]
        
        User -- "GUI Sliders" --> DemoScript
        DemoScript -- "gym.make()" --> BaseEnv
        BaseEnv -- "loadURDF()" --> PB
        DemoScript -- "env, action_ids" --> DemoLoop
        DemoLoop -- "env.step(action)" --> BaseEnv
    end
```
**Sources:** [examples/demo_surf_vert_env.py:7-94](), [examples/demo_trained_agents.py:1-58]()

---

## RL Training Entry Point

For users looking to start training, the `import_parameters` function in `tactile_gym/sb3_helpers/params/__init__.py` acts as the central registry for hyperparameter configurations. It maps an environment ID and algorithm name to specific parameter files (e.g., `edge_follow_params.py`) [tactile_gym/sb3_helpers/params/__init__.py:4-76]().

**System Architecture: Parameters to Environment**
```mermaid
graph LR
    subgraph "Parameter Management"
        Init["sb3_helpers/params/__init__.py: import_parameters()"]
        TaskParams["edge_follow_params.py"]
    end

    subgraph "Environment Factory"
        RLUtils["rl_utils.py: make_training_envs()"]
        GymReg["rl_envs/__init__.py: register()"]
    end

    Init -- "loads" --> TaskParams
    TaskParams -- "rl_params" --> RLUtils
    RLUtils -- "gym.make()" --> GymReg
```
**Sources:** [tactile_gym/sb3_helpers/params/__init__.py:4-76](), [tactile_gym/rl_envs/__init__.py:1-42]()

---

# Page: Repository Structure and Key Concepts

# Repository Structure and Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/readme_videos/sim_ur5_digit_surf.gif](docs/readme_videos/sim_ur5_digit_surf.gif)
- [docs/readme_videos/sim_ur5_digitac_balance.gif](docs/readme_videos/sim_ur5_digitac_balance.gif)
- [examples/demo_edge_env.py](examples/demo_edge_env.py)
- [tactile_gym/rl_envs/base_tactile_env.py](tactile_gym/rl_envs/base_tactile_env.py)
- [tactile_gym/sb3_helpers/train_agent.py](tactile_gym/sb3_helpers/train_agent.py)

</details>



This page provides a technical map of the `tactile_gym` repository, detailing the architectural layout, the configuration systems governing environment behavior, and the underlying philosophy of sim-to-real transfer that informs the codebase design.

## Repository Layout

The repository is organized into a core library, training utilities, and execution examples.

| Directory | Description | Key Entities |
| :--- | :--- | :--- |
| `tactile_gym/` | Core package containing environment logic, assets, and RL helpers. | `BaseTactileEnv`, `TactileSensor`, `Robot` |
| `tactile_gym/assets/` | URDF models, meshes, and textures for robots and sensors. | `shared_assets`, `rl_env_assets` |
| `tactile_gym/rl_envs/` | Implementations of specific Gym tasks. | `exploration/`, `manipulation/` |
| `tactile_gym/sb3_helpers/` | Integration with Stable-Baselines3 for training and evaluation. | `train_agent.py`, `params/` |
| `examples/` | Scripts for testing environments and running manual demos. | `demo_example_env.py` |

**Sources:** [README.md:58-69](), [tactile_gym/rl_envs/base_tactile_env.py:9-13]()

## The `env_modes` Configuration Dictionary

The behavior of any environment in `tactile_gym` is primarily determined by the `env_modes` dictionary passed during initialization. This dictionary acts as a high-level configuration layer that selects the robot hardware, sensor type, and observation space.

### Key Configuration Keys
*   **`arm_type`**: Specifies the robot arm (e.g., `"ur5"`, `"mg400"`, `"panda"`, `"iiwa"`). [examples/demo_edge_env.py:20-20]()
*   **`tactile_sensor_name`**: Selects the sensor implementation (e.g., `"tactip"`, `"digit"`, `"digitac"`). [examples/demo_edge_env.py:23-25]()
*   **`observation_mode`**: Determines the input data for the RL agent. [examples/demo_edge_env.py:38-41]()
*   **`control_mode`**: Sets the movement logic, typically `"TCP_velocity_control"` or `"TCP_position_control"`. [examples/demo_edge_env.py:28-29]()
*   **`movement_mode`**: Restricts the degrees of freedom (e.g., `"xy"`, `"xyz"`, `"xyRz"`, `"xyzRz"`). [examples/demo_edge_env.py:17-17]()

**Sources:** [examples/demo_edge_env.py:15-46](), [README.md:77-78]()

## Observation Modes

The repository supports multiple observation modalities, allowing for comparisons between "perfect" information and realistic sensor data.

| Mode | Description | Code Implementation |
| :--- | :--- | :--- |
| **Oracle** | Low-dimensional state vector containing ground-truth physics (e.g., exact distance to edge). | `get_oracle_obs()` [tactile_gym/rl_envs/base_tactile_env.py:89-90]() |
| **Tactile** | High-resolution tactile images generated by the sensor simulation pipeline. | `get_tactile_obs()` [tactile_gym/rl_envs/base_tactile_env.py:92-93]() |
| **Visual** | RGB images from an external workspace camera. | `get_visual_obs()` [tactile_gym/rl_envs/base_tactile_env.py:95-96]() |
| **Visuotactile** | A combination of both tactile and visual image streams. | [tactile_gym/rl_envs/base_tactile_env.py:98-99]() |

**Sources:** [tactile_gym/rl_envs/base_tactile_env.py:76-115](), [README.md:111-113]()

## Sim-to-Real Transfer Philosophy

The `tactile_gym` framework is designed specifically to facilitate zero-shot sim-to-real transfer. This is achieved through three primary pillars:

1.  **High-Fidelity Tactile Simulation**: The `TactileSensor` class simulates sensor deformations and internal camera views (e.g., TacTip or GelSight styles) rather than simplified contact forces. [README.md:11-13]()
2.  **Hardware Abstraction**: By using the `Robot` wrapper, policies are trained against abstract Tool Center Point (TCP) commands, making them agnostic to the underlying arm kinematics (e.g., transferring from a UR5 to an MG400). [README.md:77-83]()
3.  **Observation Augmentation**: During training, image-based observations can be processed through `RAD_PPO` or `RAD_SAC` using augmentations (like random translations) to improve robustness against real-world lighting and positioning noise. [tactile_gym/sb3_helpers/train_agent.py:34-37]()

### Logic Flow: From Config to Execution
The following diagram illustrates how a user's configuration propagates through the system to create a functional RL environment.

**Configuration Flow Diagram**
```mermaid
graph TD
    User["User Script (demo_edge_env.py)"] -- "defines" --> EnvModes["env_modes Dict"]
    EnvModes -- "arm_type: 'ur5'" --> RobotLayer["Robot Class (robot.py)"]
    EnvModes -- "tactile_sensor_name: 'tactip'" --> SensorLayer["TactileSensor (tactile_sensor.py)"]
    EnvModes -- "observation_mode: 'tactile'" --> ObsSpace["setup_observation_space()"]
    
    subgraph "BaseTactileEnv (base_tactile_env.py)"
        ObsSpace
        RobotLayer
        SensorLayer
    end
    
    ObsSpace -- "configures" --> GymSpace["gym.spaces.Dict"]
    RobotLayer -- "loads" --> URDF["UR5 URDF Asset"]
```
**Sources:** [examples/demo_edge_env.py:15-53](), [tactile_gym/rl_envs/base_tactile_env.py:12-32](), [tactile_gym/rl_envs/base_tactile_env.py:76-114]()

### Data Flow: Observation Pipeline
This diagram maps the relationship between simulation entities and the resulting data provided to the RL agent.

**Observation Data Flow**
```mermaid
graph LR
    subgraph "PyBullet Physics"
        TCP["Tool Center Point"]
        Obj["Environment Object"]
        Contact["Collision Data"]
    end

    Contact -- "depth map" --> TactileSim["TactileSensor.get_tactile_obs()"]
    TCP & Obj -- "relative pose" --> OracleSim["BaseTactileEnv.get_oracle_obs()"]
    
    TactileSim -- "uint8 image" --> Combined["CustomCombinedExtractor"]
    OracleSim -- "float32 vector" --> Combined
    
    Combined -- "features" --> Policy["SB3 Policy (PPO/SAC)"]
```
**Sources:** [tactile_gym/rl_envs/base_tactile_env.py:116-123](), [tactile_gym/sb3_helpers/train_agent.py:121-128](), [tactile_gym/sb3_helpers/train_agent.py:31-32]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tactile_gym/rl_envs/base_tactile_env.py](tactile_gym/rl_envs/base_tactile_env.py)
- [tactile_gym/rl_envs/exploration/edge_follow/edge_follow_env.py](tactile_gym/rl_envs/exploration/edge_follow/edge_follow_env.py)
- [tactile_gym/rl_envs/exploration/surface_follow/base_surface_env.py](tactile_gym/rl_envs/exploration/surface_follow/base_surface_env.py)
- [tactile_gym/robots/arms/robot.py](tactile_gym/robots/arms/robot.py)
- [tactile_gym/sb3_helpers/train_agent.py](tactile_gym/sb3_helpers/train_agent.py)

</details>



The `tactile_gym` codebase is organized into a layered architecture that separates high-level Reinforcement Learning (RL) logic from low-level physics simulation and sensor processing. This design allows for modular swapping of robot arms, tactile sensors, and task objectives.

### System Overview Diagram

The following diagram illustrates the relationship between the core components, mapping the conceptual layers to their respective code entities.

**Architecture Component Mapping**
```mermaid
graph TD
    subgraph RL_Layer ["RL Environment Layer"]
        A["Task Environment (e.g., EdgeFollowEnv)"] -- "inherits" --> B["BaseTactileEnv"]
    end

    subgraph Hardware_Abstraction ["Hardware Abstraction Layer"]
        B -- "owns" --> C["Robot Wrapper"]
        C -- "manages" --> D["BaseRobotArm Implementation"]
        C -- "manages" --> E["TactileSensor Pipeline"]
    end

    subgraph Simulation_Engine ["Simulation Engine"]
        D -- "commands" --> F["PyBullet Client (bc.BulletClient)"]
        E -- "queries" --> F
    end

    style RL_Layer stroke-dasharray: 5 5
    style Hardware_Abstraction stroke-dasharray: 5 5
```
Sources: [tactile_gym/rl_envs/base_tactile_env.py:12-13](), [tactile_gym/robots/arms/robot.py:17-18](), [tactile_gym/rl_envs/exploration/edge_follow/edge_follow_env.py:22-22]()

---

### BaseTactileEnv: The Environment Base Class

`BaseTactileEnv` is the primary interface between the RL algorithm and the simulation. It inherits from `gym.Env` and handles the boilerplate for PyBullet initialization, observation space construction, and the step loop.

Key responsibilities include:
*   **PyBullet Connection**: Managing the `bc.BulletClient` in either `GUI` or `DIRECT` (headless) mode [tactile_gym/rl_envs/base_tactile_env.py:37-57]().
*   **Observation Management**: Constructing `gym.spaces.Dict` based on the selected `observation_mode` (e.g., oracle, tactile, visual, or visuotactile) [tactile_gym/rl_envs/base_tactile_env.py:76-114]().
*   **Action Scaling**: Mapping normalized RL actions to physical ranges (meters or radians) before sending them to the robot [tactile_gym/rl_envs/base_tactile_env.py:141-164]().
*   **Step Loop**: Orchestrating the call to the robot's `apply_action` and collecting rewards and observations [tactile_gym/rl_envs/base_tactile_env.py:166-185]().

For details, see [BaseTactileEnv: The Environment Base Class](#2.1).

---

### Robot Abstraction Layer

The `Robot` class acts as a high-level container that synchronizes a robot arm implementation with a tactile sensor. This allows the environment to treat the "robot" as a single entity regardless of whether it is a UR5, MG400, or Franka Panda.

**Robot Entity Relationships**
```mermaid
graph LR
    subgraph Robot_Class ["class Robot (robot.py)"]
        direction TB
        ARM["self.arm (BaseRobotArm)"]
        SENSOR["self.t_s (TactileSensor)"]
    end

    ARM -- "provides" --> J["Jacobian / IK"]
    SENSOR -- "provides" --> I["Tactile Images"]
    
    Robot_Class -- "apply_action()" --> ARM
    Robot_Class -- "step_sim()" --> PB["PyBullet stepSimulation()"]
```
Sources: [tactile_gym/robots/arms/robot.py:17-93](), [tactile_gym/robots/arms/robot.py:131-155]()

The abstraction layer provides:
*   **Unified Control**: Methods like `apply_action()` handle different control modes such as `TCP_velocity_control` or `joint_velocity_control` [tactile_gym/robots/arms/robot.py:156-187]().
*   **Simulation Stepping**: The `step_sim()` method applies gravity compensation to the arm before stepping the physics engine [tactile_gym/robots/arms/robot.py:131-142]().
*   **Coordinate Transforms**: Handling movements relative to a `workframe` (task-space) vs the `worldframe` (simulation-space) [tactile_gym/robots/arms/robot.py:122-124]().

For details, see [Robot Abstraction Layer](#2.2).

---

### Tactile Sensor Simulation

The `TactileSensor` class (and its specific implementations like `TacTip`) simulates optical tactile sensors. Instead of complex Finite Element Method (FEM) simulations, it uses a high-performance image-processing pipeline based on depth-buffer subtraction.

*   **Rendering Pipeline**: It captures depth maps from a virtual camera mounted inside the sensor tip [tactile_gym/robots/arms/robot.py:81-93]().
*   **Visual Output**: It generates simulated tactile images by comparing the current tip deformation against reference "no-deformation" images (`nodef_gray.npy`) [tactile_gym/robots/arms/robot.py:25-30]().
*   **Collision Masking**: It manages collisions between the sensor "tip" and environment objects while ignoring internal sensor "body" collisions [tactile_gym/robots/arms/robot.py:68-71]().

For details, see [Tactile Sensor Simulation](#2.3).

---

### Interaction Flow

The following table describes the standard sequence of operations during a single environment step.

| Phase | Responsible Class | Action |
| :--- | :--- | :--- |
| **Input** | `BaseTactileEnv` | Receives normalized action from RL policy. |
| **Scaling** | `BaseTactileEnv` | Calls `scale_actions()` to convert to physical units [tactile_gym/rl_envs/base_tactile_env.py:141](). |
| **Dispatch** | `Robot` | Calls `apply_action()` which routes to `self.arm` [tactile_gym/robots/arms/robot.py:156](). |
| **Physics** | `Robot` | Calls `step_sim()`, invoking PyBullet's `stepSimulation()` [tactile_gym/robots/arms/robot.py:131](). |
| **Sensing** | `TactileSensor` | Captures new tactile image if `observation_mode` requires it [tactile_gym/robots/arms/robot.py:81](). |
| **Output** | `BaseTactileEnv` | Returns the observation dict, reward, and done flag [tactile_gym/rl_envs/base_tactile_env.py:185](). |

Sources: [tactile_gym/rl_envs/base_tactile_env.py:166-185](), [tactile_gym/robots/arms/robot.py:131-187]()

---

# Page: BaseTactileEnv: The Environment Base Class

# BaseTactileEnv: The Environment Base Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tactile_gym/rl_envs/base_tactile_env.py](tactile_gym/rl_envs/base_tactile_env.py)
- [tactile_gym/rl_envs/nonprehensile_manipulation/base_object_env.py](tactile_gym/rl_envs/nonprehensile_manipulation/base_object_env.py)
- [tactile_gym/sb3_helpers/eval_agent_utils.py](tactile_gym/sb3_helpers/eval_agent_utils.py)
- [tactile_gym/sb3_helpers/train_agent.py](tactile_gym/sb3_helpers/train_agent.py)

</details>



`BaseTactileEnv` is the fundamental abstract base class for all environments in `tactile_gym`. It inherits from `gym.Env` and provides the core infrastructure for PyBullet simulation management, observation space construction across multiple modalities, and synchronized rendering of visual and tactile data.

### 1. PyBullet Client Setup and Simulation Management

The class handles the initialization of the PyBullet physics engine in either `GUI` or `DIRECT` (headless) mode [tactile_gym/rl_envs/base_tactile_env.py:37-57](). 

*   **GUI Mode**: Enables the interactive visualizer and configures debug previews for RGB, depth, and segmentation buffers [tactile_gym/rl_envs/base_tactile_env.py:39-49]().
*   **DIRECT Mode**: Utilizes `eglRenderer` for hardware-accelerated headless rendering, which is essential for high-performance RL training [tactile_gym/rl_envs/base_tactile_env.py:51-56]().
*   **Physics Configuration**: Standardizes gravity at -9.81 $m/s^2$ and sets solver iterations and contact breaking thresholds for stable tactile interactions [tactile_gym/rl_envs/base_tactile_env.py:127-130]().

To prevent memory leaks and visual rendering failures common in long-running PyBullet sessions, the class implements a `reset_limit` (default 1000) that triggers a `full_reset()` to clear internal caches [tactile_gym/rl_envs/base_tactile_env.py:34-35](), [tactile_gym/rl_envs/nonprehensile_manipulation/base_object_env.py:161-164]().

**Sources:** [tactile_gym/rl_envs/base_tactile_env.py:31-60](), [tactile_gym/rl_envs/base_tactile_env.py:125-140](), [tactile_gym/rl_envs/nonprehensile_manipulation/base_object_env.py:193-204]().

---

### 2. Observation Space Construction

`BaseTactileEnv` dynamically constructs its `observation_space` based on the `observation_mode` specified in the environment parameters. It uses `gym.spaces.Dict` to support multi-modal inputs.

| Mode | Components | Description |
| :--- | :--- | :--- |
| `oracle` | `oracle` | Direct ground-truth state vectors. |
| `tactile` | `tactile` | Raw or processed tactile sensor images. |
| `visual` | `visual` | RGB images from the environment camera. |
| `visuotactile` | `tactile`, `visual` | Combined tactile and visual image streams. |
| `*_and_feature` | `*`, `extended_feature` | Adds non-image features (e.g., robot state) to the observation. |

**Sources:** [tactile_gym/rl_envs/base_tactile_env.py:76-114](), [tactile_gym/rl_envs/base_tactile_env.py:116-123]().

---

### 3. Action Scaling and Step Loop

The environment follows a standard RL execution loop but includes specific logic for scaling neural network outputs to physical robot limits.

#### Action Pipeline
1.  **Encode**: `encode_actions()` (implemented by subclasses) maps the raw flat array from the RL policy to specific control dimensions [tactile_gym/rl_envs/base_tactile_env.py:169]().
2.  **Scale**: `scale_actions()` performs a linear transformation from the policy's action range (typically $[-1, 1]$) to the robot's physical movement limits (`x_act_min` to `x_act_max`, etc.) [tactile_gym/rl_envs/base_tactile_env.py:141-164]().
3.  **Apply**: The scaled actions are passed to the `Robot` wrapper, which executes them using the chosen `control_mode` [tactile_gym/rl_envs/base_tactile_env.py:174-179]().

#### The `step()` Function
The `step()` method orchestrates the transition:
*   Increments `_env_step_counter` [tactile_gym/rl_envs/base_tactile_env.py:172]().
*   Commands the robot movement [tactile_gym/rl_envs/base_tactile_env.py:174]().
*   Calls `get_step_data()` (subclass defined) to calculate reward and termination status [tactile_gym/rl_envs/base_tactile_env.py:181]().
*   Retrieves the new observation via `get_observation()` [tactile_gym/rl_envs/base_tactile_env.py:183]().

**Sources:** [tactile_gym/rl_envs/base_tactile_env.py:141-185]().

---

### 4. Data Flow: From Simulation to Observation

The following diagram illustrates how the base class aggregates data from different simulation components into a unified observation dictionary.

**Observation Data Flow**
```mermaid
graph TD
    subgraph "Simulation State"
        PB["PyBullet Engine"]
        TS["TactileSensor (in Robot)"]
    end

    subgraph "BaseTactileEnv Methods"
        GVO["get_visual_obs()"]
        GTO["get_tactile_obs()"]
        GEF["get_extended_feature_array()"]
        GO["get_observation()"]
    end

    PB -- "getCameraImage (RGB)" --> GVO
    TS -- "get_sensor_image()" --> GTO
    PB -- "Joint/Link States" --> GEF

    GVO -- "visual" --> GO
    GTO -- "tactile" --> GO
    GEF -- "extended_feature" --> GO

    GO -- "gym.spaces.Dict" --> RL["RL Agent (SB3)"]
```
**Sources:** [tactile_gym/rl_envs/base_tactile_env.py:187-210](), [tactile_gym/rl_envs/base_tactile_env.py:212-218]().

---

### 5. Visualization and Rendering

The `render()` method is designed for debugging and evaluation, providing a side-by-side view of the environment and the tactile sensor's perspective.

*   **get_visual_obs()**: Captures an RGB image of the scene using `pb.getCameraImage` with parameters defined in `setup_rgb_obs_camera_params()` [tactile_gym/rl_envs/base_tactile_env.py:187-210]().
*   **get_tactile_obs()**: Retrieves the simulated tactile image from the `Robot` instance's sensor [tactile_gym/rl_envs/base_tactile_env.py:212-218]().
*   **Side-by-Side View**: If `mode="rgb_array"`, the method concatenates the visual observation and the tactile observation horizontally using OpenCV. If the tactile image is smaller than the visual image, it is padded with black pixels to maintain a consistent height [tactile_gym/rl_envs/base_tactile_env.py:228-259]().

**Visualization Pipeline**
```mermaid
graph LR
    subgraph "Rendering Logic (render())"
        V_OBS["Visual Obs (RGB)"]
        T_OBS["Tactile Obs (Grayscale/RGB)"]
        PAD["Padding/Resize"]
        CONCAT["cv2.hconcat"]
        FINAL["Side-by-Side Image"]
    end

    V_OBS --> CONCAT
    T_OBS --> PAD
    PAD --> CONCAT
    CONCAT --> FINAL
    FINAL --> VID["VideoWriter (eval_agent_utils.py)"]
```
**Sources:** [tactile_gym/rl_envs/base_tactile_env.py:220-264](), [tactile_gym/sb3_helpers/eval_agent_utils.py:19-27]().

---

### 6. Key Function Definitions

| Function | File:Lines | Purpose |
| :--- | :--- | :--- |
| `connect_pybullet` | [tactile_gym/rl_envs/base_tactile_env.py:37-60]() | Initializes the Bullet client and loads EGL plugins if necessary. |
| `setup_observation_space` | [tactile_gym/rl_envs/base_tactile_env.py:76-114]() | Configures `gym.spaces.Dict` based on the selected `observation_mode`. |
| `scale_actions` | [tactile_gym/rl_envs/base_tactile_env.py:141-164]() | Maps normalized RL actions to robot-specific coordinate ranges. |
| `step` | [tactile_gym/rl_envs/base_tactile_env.py:166-185]() | The main simulation loop: encodes actions, moves robot, collects data. |
| `render` | [tactile_gym/rl_envs/base_tactile_env.py:220-264]() | Generates visual frames for human monitoring or video recording. |

**Sources:** [tactile_gym/rl_envs/base_tactile_env.py:1-264]()

---

# Page: Robot Abstraction Layer

# Robot Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/readme_images/tactile_gym_hierarchy.png](docs/readme_images/tactile_gym_hierarchy.png)
- [tactile_gym/rl_envs/exploration/edge_follow/edge_follow_env.py](tactile_gym/rl_envs/exploration/edge_follow/edge_follow_env.py)
- [tactile_gym/rl_envs/exploration/surface_follow/base_surface_env.py](tactile_gym/rl_envs/exploration/surface_follow/base_surface_env.py)
- [tactile_gym/rl_envs/nonprehensile_manipulation/object_push/object_push_env.py](tactile_gym/rl_envs/nonprehensile_manipulation/object_push/object_push_env.py)
- [tactile_gym/robots/arms/base_robot_arm.py](tactile_gym/robots/arms/base_robot_arm.py)
- [tactile_gym/robots/arms/mg400/mg400.py](tactile_gym/robots/arms/mg400/mg400.py)
- [tactile_gym/robots/arms/robot.py](tactile_gym/robots/arms/robot.py)
- [tactile_gym/sb3_helpers/params/object_push_params.py](tactile_gym/sb3_helpers/params/object_push_params.py)
- [tactile_gym/sensors/tactile_sensor.py](tactile_gym/sensors/tactile_sensor.py)

</details>



The Robot Abstraction Layer provides a unified interface for controlling different robotic manipulators (UR5, MG400, Franka Panda, Kuka iiwa) within the `tactile_gym` framework. It abstracts the complexities of PyBullet's joint-level control and coordinate transformations, allowing RL agents to operate in a standardized Task Space (TCP) across various hardware platforms.

## Core Architecture

The abstraction is built on a two-tier hierarchy: the `Robot` wrapper class and the `BaseRobotArm` hardware-specific implementations.

### The Robot Wrapper Class
The `Robot` class acts as the primary entry point for the environment. It handles the loading of URDF models, initializes the specific arm type, and manages the attachment of the `TactileSensor`.

*   **Initialization**: Loads the robot URDF based on `arm_type` and `t_s_type` (sensor configuration) [tactile_gym/robots/arms/robot.py:18-40]().
*   **Asset Composition**: Dynamically constructs the URDF path to include the specific arm and sensor assembly [tactile_gym/robots/arms/robot.py:102-107]().
*   **Step Logic**: The `step_sim()` method applies gravity compensation before stepping the PyBullet simulation [tactile_gym/robots/arms/robot.py:131-141]().

### BaseRobotArm and Implementations
Every supported robot inherits from `BaseRobotArm`, which provides shared utilities for kinematics and frame transformations [tactile_gym/robots/arms/base_robot_arm.py:6-7]().

| Entity | Role |
| :--- | :--- |
| `BaseRobotArm` | Defines the interface for control and coordinate transformations. |
| `UR5`, `MG400`, etc. | Implement arm-specific joint mappings and Jacobian calculations. |
| `TCP_link_id` | The PyBullet link index representing the Tool Center Point. |
| `EE_link_id` | The PyBullet link index for the physical End Effector flange. |

**Robot Entity Mapping**
```mermaid
graph TD
    subgraph "Code Entity Space"
        Robot["class Robot (robot.py)"]
        BaseArm["class BaseRobotArm (base_robot_arm.py)"]
        MG400["class MG400 (mg400.py)"]
        UR5["class UR5 (ur5.py)"]
        TSensor["class TactileSensor (tactile_sensor.py)"]
    end

    subgraph "Natural Language Space"
        Wrapper["Robot Wrapper"]
        Hardware["Hardware Implementation"]
        Sensor["Tactile Sensor Attachment"]
    end

    Robot --> BaseArm
    BaseArm --> MG400
    BaseArm --> UR5
    Robot --> TSensor
    Wrapper -.-> Robot
    Hardware -.-> BaseArm
    Sensor -.-> TSensor
```
Sources: [tactile_gym/robots/arms/robot.py:17-65](), [tactile_gym/robots/arms/base_robot_arm.py:6-16](), [tactile_gym/robots/arms/mg400/mg400.py:6-13]()

---

## Control Modes

The abstraction layer supports three primary control modes via the `apply_action` method [tactile_gym/robots/arms/robot.py:156-172]().

### 1. TCP_position_control
Actions specify desired changes in pose ($\Delta x, \Delta y, \Delta z, \Delta roll, \Delta pitch, \Delta yaw$) relative to the **Workframe**.
*   **Implementation**: Uses Inverse Kinematics (IK) via `calculateInverseKinematics` to determine required joint positions [tactile_gym/robots/arms/mg400/mg400.py:157-165]().
*   **Blocking Move**: This mode typically uses `blocking_move()` to step the simulation until the target pose is reached within a tolerance [tactile_gym/robots/arms/robot.py:188-206]().

### 2. TCP_velocity_control
Actions specify desired linear and angular velocities in the **Workframe**.
*   **Jacobian Mapping**: Velocities are mapped to joint space using the Jacobian matrix ($J$).
*   **Formula**: $\dot{q} = J^{\dagger} \cdot v_{target}$, where $J^{\dagger}$ is the Moore-Penrose pseudo-inverse [tactile_gym/robots/arms/mg400/mg400.py:98-111]().
*   **Safety**: Velocities are capped if they would push the TCP outside of defined `TCP_lims` [tactile_gym/robots/arms/mg400/mg400.py:86]().

### 3. joint_velocity_control
Directly sets the target velocities for each controllable joint. This mode bypasses the Task Space abstraction.

Sources: [tactile_gym/robots/arms/robot.py:164-187](), [tactile_gym/robots/arms/mg400/mg400.py:77-130](), [tactile_gym/robots/arms/mg400/mg400.py:131-191]()

---

## Coordinate Frames and Transformations

A critical feature of the Robot Abstraction Layer is the separation of coordinate frames.

*   **Worldframe**: The global PyBullet coordinate system.
*   **Workframe**: A local task-specific frame (e.g., centered on a table or object). RL agents typically operate within this frame to improve generalization.
*   **TCP Frame**: The frame attached to the sensor tip.

### Transformation Logic
The `BaseRobotArm` class provides methods to convert between these frames:
*   `workframe_to_worldframe`: Transforms a pose using `multiplyTransforms` [tactile_gym/robots/arms/base_robot_arm.py:47-59]().
*   `workvel_to_worldvel`: Rotates velocity vectors into the world orientation using the workframe's rotation matrix [tactile_gym/robots/arms/base_robot_arm.py:96-105]().

**Transformation Data Flow**
```mermaid
flowchart LR
    subgraph "Action Space (RL Agent)"
        A["Action (Workframe)"]
    end

    subgraph "Robot Abstraction (robot.py / base_robot_arm.py)"
        B["check_TCP_pos_lims"]
        C["workframe_to_worldframe"]
        D["calculateInverseKinematics"]
    end

    subgraph "Physics Engine (PyBullet)"
        E["setJointMotorControlArray"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
```
Sources: [tactile_gym/robots/arms/base_robot_arm.py:39-118](), [tactile_gym/robots/arms/mg400/mg400.py:150-154]()

---

## Key Functions and Implementation Details

### Gravity Compensation
To ensure the robot does not collapse under its own weight in the physics simulation, `apply_gravity_compensation()` calculates the required torques to counteract gravity using `calculateInverseDynamics` and applies them as additional forces [tactile_gym/robots/arms/base_robot_arm.py:174-181]().

### Blocking Move
The `blocking_move` function is used for precise positioning. It loops for a maximum of `max_steps`, checking the distance between the current TCP pose and the target pose [tactile_gym/robots/arms/robot.py:188-207](). It terminates early if the error falls below `pos_tol` and `orn_tol`.

### MG400 Parallel Linkage Handling
The MG400 implementation includes specific logic to handle its parallel linkage structure. In `tcp_velocity_control` and `tcp_position_control`, joint positions/velocities for mimic joints are manually calculated and updated before being sent to PyBullet [tactile_gym/robots/arms/mg400/mg400.py:115-120](), [tactile_gym/robots/arms/mg400/mg400.py:167-172]().

Sources: [tactile_gym/robots/arms/robot.py:188-207](), [tactile_gym/robots/arms/base_robot_arm.py:174-181](), [tactile_gym/robots/arms/mg400/mg400.py:115-120]()

---

# Page: Tactile Sensor Simulation

# Tactile Sensor Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/readme_images/tactile_gym_hierarchy.png](docs/readme_images/tactile_gym_hierarchy.png)
- [tactile_gym/assets/robot_assets/digit/reference_images/forward/128x128/border_mask.npy](tactile_gym/assets/robot_assets/digit/reference_images/forward/128x128/border_mask.npy)
- [tactile_gym/assets/robot_assets/digit/reference_images/forward/128x128/nodef_dep.npy](tactile_gym/assets/robot_assets/digit/reference_images/forward/128x128/nodef_dep.npy)
- [tactile_gym/assets/robot_assets/digit/reference_images/forward/128x128/nodef_gray.npy](tactile_gym/assets/robot_assets/digit/reference_images/forward/128x128/nodef_gray.npy)
- [tactile_gym/assets/robot_assets/digit/reference_images/forward/256x256/border_mask.npy](tactile_gym/assets/robot_assets/digit/reference_images/forward/256x256/border_mask.npy)
- [tactile_gym/assets/robot_assets/digit/reference_images/forward/256x256/nodef_dep.npy](tactile_gym/assets/robot_assets/digit/reference_images/forward/256x256/nodef_dep.npy)
- [tactile_gym/assets/robot_assets/digit/reference_images/forward/256x256/nodef_gray.npy](tactile_gym/assets/robot_assets/digit/reference_images/forward/256x256/nodef_gray.npy)
- [tactile_gym/assets/robot_assets/digit/reference_images/forward/64x64/border_mask.npy](tactile_gym/assets/robot_assets/digit/reference_images/forward/64x64/border_mask.npy)
- [tactile_gym/assets/robot_assets/digit/reference_images/forward/64x64/nodef_dep.npy](tactile_gym/assets/robot_assets/digit/reference_images/forward/64x64/nodef_dep.npy)
- [tactile_gym/assets/robot_assets/digit/reference_images/forward/64x64/nodef_gray.npy](tactile_gym/assets/robot_assets/digit/reference_images/forward/64x64/nodef_gray.npy)
- [tactile_gym/assets/robot_assets/digit/reference_images/forward/680x480/border_mask.npy](tactile_gym/assets/robot_assets/digit/reference_images/forward/680x480/border_mask.npy)
- [tactile_gym/assets/robot_assets/digit/reference_images/right_angle/128x128/border_mask.npy](tactile_gym/assets/robot_assets/digit/reference_images/right_angle/128x128/border_mask.npy)
- [tactile_gym/assets/robot_assets/digit/reference_images/right_angle/128x128/nodef_dep.npy](tactile_gym/assets/robot_assets/digit/reference_images/right_angle/128x128/nodef_dep.npy)
- [tactile_gym/assets/robot_assets/digit/reference_images/right_angle/128x128/nodef_gray.npy](tactile_gym/assets/robot_assets/digit/reference_images/right_angle/128x128/nodef_gray.npy)
- [tactile_gym/assets/robot_assets/digit/reference_images/right_angle/256x256/border_mask.npy](tactile_gym/assets/robot_assets/digit/reference_images/right_angle/256x256/border_mask.npy)
- [tactile_gym/assets/robot_assets/digit/reference_images/right_angle/256x256/nodef_dep.npy](tactile_gym/assets/robot_assets/digit/reference_images/right_angle/256x256/nodef_dep.npy)
- [tactile_gym/assets/robot_assets/digit/reference_images/right_angle/256x256/nodef_gray.npy](tactile_gym/assets/robot_assets/digit/reference_images/right_angle/256x256/nodef_gray.npy)
- [tactile_gym/assets/robot_assets/digit/reference_images/right_angle/64x64/border_mask.npy](tactile_gym/assets/robot_assets/digit/reference_images/right_angle/64x64/border_mask.npy)
- [tactile_gym/assets/robot_assets/digit/reference_images/right_angle/64x64/nodef_dep.npy](tactile_gym/assets/robot_assets/digit/reference_images/right_angle/64x64/nodef_dep.npy)
- [tactile_gym/assets/robot_assets/digit/reference_images/right_angle/64x64/nodef_gray.npy](tactile_gym/assets/robot_assets/digit/reference_images/right_angle/64x64/nodef_gray.npy)
- [tactile_gym/assets/robot_assets/digitac/reference_images/forward/128x128/nodef_dep.npy](tactile_gym/assets/robot_assets/digitac/reference_images/forward/128x128/nodef_dep.npy)
- [tactile_gym/assets/robot_assets/digitac/reference_images/forward/128x128/nodef_gray.npy](tactile_gym/assets/robot_assets/digitac/reference_images/forward/128x128/nodef_gray.npy)
- [tactile_gym/assets/robot_assets/digitac/reference_images/right_angle/128x128/border_mask.npy](tactile_gym/assets/robot_assets/digitac/reference_images/right_angle/128x128/border_mask.npy)
- [tactile_gym/assets/robot_assets/digitac/reference_images/right_angle/128x128/nodef_dep.npy](tactile_gym/assets/robot_assets/digitac/reference_images/right_angle/128x128/nodef_dep.npy)
- [tactile_gym/assets/robot_assets/digitac/reference_images/right_angle/128x128/nodef_gray.npy](tactile_gym/assets/robot_assets/digitac/reference_images/right_angle/128x128/nodef_gray.npy)
- [tactile_gym/assets/robot_assets/digitac/reference_images/right_angle/256x256/border_mask.npy](tactile_gym/assets/robot_assets/digitac/reference_images/right_angle/256x256/border_mask.npy)
- [tactile_gym/assets/robot_assets/digitac/reference_images/right_angle/256x256/nodef_dep.npy](tactile_gym/assets/robot_assets/digitac/reference_images/right_angle/256x256/nodef_dep.npy)
- [tactile_gym/assets/robot_assets/digitac/reference_images/right_angle/256x256/nodef_gray.npy](tactile_gym/assets/robot_assets/digitac/reference_images/right_angle/256x256/nodef_gray.npy)
- [tactile_gym/assets/robot_assets/digitac/reference_images/right_angle/64x64/border_mask.npy](tactile_gym/assets/robot_assets/digitac/reference_images/right_angle/64x64/border_mask.npy)
- [tactile_gym/assets/robot_assets/digitac/reference_images/right_angle/64x64/nodef_dep.npy](tactile_gym/assets/robot_assets/digitac/reference_images/right_angle/64x64/nodef_dep.npy)
- [tactile_gym/assets/robot_assets/digitac/reference_images/right_angle/64x64/nodef_gray.npy](tactile_gym/assets/robot_assets/digitac/reference_images/right_angle/64x64/nodef_gray.npy)
- [tactile_gym/rl_envs/nonprehensile_manipulation/object_push/object_push_env.py](tactile_gym/rl_envs/nonprehensile_manipulation/object_push/object_push_env.py)
- [tactile_gym/robots/arms/mg400/mg400.py](tactile_gym/robots/arms/mg400/mg400.py)
- [tactile_gym/sb3_helpers/params/object_push_params.py](tactile_gym/sb3_helpers/params/object_push_params.py)
- [tactile_gym/sensors/tactile_sensor.py](tactile_gym/sensors/tactile_sensor.py)
- [tactile_gym/sensors/tactip/tactip.py](tactile_gym/sensors/tactip/tactip.py)

</details>



This page details the implementation of the tactile sensor simulation pipeline within `tactile_gym`. The system is designed to provide realistic synthetic tactile images by processing depth and RGB data from internal cameras mounted inside the sensor shells.

## Overview

The simulation architecture centers around the `TactileSensor` class, which serves as a generic interface for various sensor types (TacTip, DIGIT, DIGITAC). It manages the loading of reference images, camera configuration within PyBullet, and the image processing pipeline required to generate tactile observations [tactile_gym/sensors/tactile_sensor.py:9-23]().

### Core Components

| Component | File | Description |
|:---|:---|:---|
| `TactileSensor` | [tactile_gym/sensors/tactile_sensor.py]() | Main pipeline for image acquisition and depth-subtraction. |
| `TacTip` | [tactile_gym/sensors/tactip/tactip.py]() | Specialized implementation for TacTip-style sensors. |
| Reference Assets | `robot_assets/[sensor_name]/reference_images/` | Pre-rendered `.npy` files for undeformed states. |

Sources: [tactile_gym/sensors/tactile_sensor.py:9-40](), [tactile_gym/sensors/tactip/tactip.py:9-38]()

## Tactile Sensor Pipeline

The simulation generates tactile images by comparing the current state of the sensor against a pre-recorded "no-deformation" state.

### Image Processing Flow

1.  **Reference Loading**: Upon initialization, the sensor loads three critical files based on the requested `image_size` and `t_s_type`: `nodef_gray.npy`, `nodef_dep.npy`, and `border_mask.npy` [tactile_gym/sensors/tactile_sensor.py:63-81]().
2.  **Image Acquisition**: The `get_imgs()` function uses `pb.getCameraImage` to retrieve RGB, depth, and segmentation masks from the internal camera [tactile_gym/sensors/tactile_sensor.py:186-213]().
3.  **Depth Subtraction**: To simulate tip penetration, the current depth map is subtracted from the `no_deformation_dep` map. This highlights the indentation caused by contact [tactile_gym/sensors/tactile_sensor.py:228-232]().
4.  **Border Masking**: The `border_mask` is applied to the final image to hide the sensor's internal housing/body, ensuring the agent only sees the sensitive surface [tactile_gym/sensors/tactile_sensor.py:236-242]().

### Pipeline Visualization

The following diagram illustrates the transformation from PyBullet raw data to the final tactile observation.

**Tactile Image Generation Logic**
```mermaid
graph TD
    subgraph "PyBullet Simulation Space"
        CAM["pb.getCameraImage"]
        LNK["pb.getLinkState (body)"]
    end

    subgraph "TactileSensor Class"
        CAM --> |Raw RGB/Depth| PROC["process_imgs()"]
        LNK --> |Pose Update| UCF["update_cam_frame()"]
        
        REF_D["no_deformation_dep"]
        REF_G["no_deformation_gray"]
        MASK["border_mask"]
        
        REF_D --> |Subtraction| SUB["Depth Subtraction"]
        PROC --> |Current Depth| SUB
        
        SUB --> |Result| COMB["Combine with Gray"]
        REF_G --> COMB
        
        COMB --> |Apply| BM["Apply border_mask"]
        MASK --> BM
    end

    BM --> |Final Obs| RL["RL Observation Space"]
```
Sources: [tactile_gym/sensors/tactile_sensor.py:150-167](), [tactile_gym/sensors/tactile_sensor.py:221-255]()

## Camera and Collision Setup

### Camera Configuration
The internal camera is positioned relative to the sensor's "body" link. Parameters such as `focal_dist` and `fov` are tailored to specific hardware models:
*   **TacTip**: Focal distance ~0.065, FOV 60 [tactile_gym/sensors/tactile_sensor.py:131-135]().
*   **DIGIT/DIGITAC**: Focal distance ~0.0015, FOV 40 [tactile_gym/sensors/tactile_sensor.py:136-144]().

The camera pose is updated every step via `update_cam_frame()`, which performs a transform multiplication between the sensor body link and the hardcoded camera offset [tactile_gym/sensors/tactile_sensor.py:150-184]().

### Collision Masking
To optimize simulation performance and prevent self-collisions between the sensor body and the robot, the `turn_off_t_s_collisions()` method is called during initialization [tactile_gym/sensors/tactile_sensor.py:46-58](). It uses `setCollisionFilterGroupMask` to disable collisions for:
*   The sensor `body` link [tactile_gym/sensors/tactile_sensor.py:51]().
*   The `adapter` link (for right-angle or forward configurations) [tactile_gym/sensors/tactile_sensor.py:53-54]().
*   The `tip` link (if `t_s_core` is "no_core") [tactile_gym/sensors/tactile_sensor.py:56-57]().

Sources: [tactile_gym/sensors/tactile_sensor.py:46-62](), [tactile_gym/sensors/tactile_sensor.py:127-149]()

## TacTip-Specific Implementation

The `TacTip` class in `tactip/tactip.py` mirrors the `TactileSensor` structure but is optimized for the TacTip's unique geometry and markers.

**Code Entity Mapping: TacTip Sensor**
```mermaid
classDiagram
    class TacTip {
        +pb client
        +robot_id
        +tactile_link_ids
        +load_reference_images()
        +setup_camera_info()
        +update_cam_frame()
        +get_imgs()
    }
    class TactileSensor {
        <<Interface>>
        +process_imgs()
        +show_tactile()
    }
    TacTip --|> TactileSensor : Logic matches
```
Sources: [tactile_gym/sensors/tactip/tactip.py:9-22](), [tactile_gym/sensors/tactile_sensor.py:9-23]()

### Reference Data Structure
Reference images are stored in a hierarchical directory structure based on the sensor configuration:
`robot_assets/[sensor_name]/reference_images/[type]/[resolution]/`

Files include:
*   `nodef_gray.npy`: Grayscale reference for lighting/texture [tactile_gym/assets/robot_assets/digit/reference_images/forward/128x128/nodef_gray.npy]().
*   `nodef_dep.npy`: Depth map of the undeformed surface [tactile_gym/assets/robot_assets/digit/reference_images/forward/128x128/nodef_dep.npy]().
*   `border_mask.npy`: Binary mask where `1` represents the sensitive area and `0` represents the housing [tactile_gym/assets/robot_assets/digit/reference_images/forward/128x128/border_mask.npy]().

Sources: [tactile_gym/sensors/tactile_sensor.py:63-81](), [tactile_gym/sensors/tactip/tactip.py:59-77]()

## Rendering and Visualization

The simulation supports real-time visualization of the tactile feed via the `show_tactile` parameter. When enabled in the environment (e.g., `ObjectPushEnv`), the `TactileSensor` pipeline outputs the processed image to an OpenCV window [tactile_gym/sensors/tactile_sensor.py:245-254]().

In multi-sensor setups, `t_s_num` is used to differentiate windows for each sensor [tactile_gym/sensors/tactile_sensor.py:22]().

Sources: [tactile_gym/rl_envs/nonprehensile_manipulation/object_push/object_push_env.py:32](), [tactile_gym/sensors/tactile_sensor.py:245-255]()

---

# Page: RL Task Environments

# RL Task Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/readme_videos/sim_ur5_digit_surf.gif](docs/readme_videos/sim_ur5_digit_surf.gif)
- [docs/readme_videos/sim_ur5_digitac_balance.gif](docs/readme_videos/sim_ur5_digitac_balance.gif)
- [tactile_gym/rl_envs/__init__.py](tactile_gym/rl_envs/__init__.py)
- [tactile_gym/sb3_helpers/params/__init__.py](tactile_gym/sb3_helpers/params/__init__.py)

</details>



The `tactile_gym` suite provides a collection of [OpenAI Gym](https://github.com/openai/gym) environments designed for Reinforcement Learning (RL) with high-resolution tactile sensors. These environments are categorized into two primary task families: **Exploration** (following edges or surfaces) and **Nonprehensile Manipulation** (interacting with objects without grasping).

All environments are registered via `gym.make()` and support various observation modes, including oracle (state-based), tactile (image-based), and visual.

### Registered Environments and Versioning

Environments are registered in `tactile_gym/rl_envs/__init__.py` [tactile_gym/rl_envs/__init__.py:1-42](). Each environment is mapped to a specific entry point and follows a versioning convention (e.g., `-v0`, `-v1`, `-v2`) to distinguish between task complexities or robot-specific configurations.

| Task Family | Env ID | Entry Point Class |
| :--- | :--- | :--- |
| **Exploration** | `edge_follow-v0` | `EdgeFollowEnv` |
| **Exploration** | `surface_follow-v0` | `SurfaceFollowAutoEnv` |
| **Exploration** | `surface_follow-v1` | `SurfaceFollowGoalEnv` |
| **Exploration** | `surface_follow-v2` | `SurfaceFollowVertEnv` |
| **Manipulation** | `object_push-v0` | `ObjectPushEnv` |
| **Manipulation** | `object_roll-v0` | `ObjectRollEnv` |
| **Manipulation** | `object_balance-v0` | `ObjectBalanceEnv` |

**Sources:** [tactile_gym/rl_envs/__init__.py:1-42](), [README.md:79-105]()

---

### Task Family: Exploration

Exploration environments focus on the robot's ability to navigate unknown geometries using tactile feedback. These tasks often involve procedurally generated surfaces or edges.

*   **Edge Follow:** The agent must traverse a randomly oriented edge while keeping it centered on the sensor [README.md:101-101]().
*   **Surface Follow:** The agent maintains a specific penetration depth and normal orientation against a complex terrain generated via OpenSimplex noise [README.md:102-104]().

For implementation details on heightfield generation and surface normal calculations, see **[Exploration Environments: Edge Follow and Surface Follow](#3.1)**.

**Sources:** [README.md:101-104](), [tactile_gym/rl_envs/__init__.py:3-21]()

---

### Task Family: Nonprehensile Manipulation

Manipulation environments involve interacting with dynamic objects. These tasks require the agent to manage the physics of the object (friction, rolling, balancing) using tactile observations to infer state.

*   **Object Push:** Pushing an object to a sequence of goal locations [README.md:106-106]().
*   **Object Roll:** Rolling a spherical object to a target on the sensor surface [README.md:104-104]().
*   **Object Balance:** Maintaining a ball's position on a tray or sensor while moving [README.md:105-105]().

For details on the sequential-goal system and coordinate frame transformations, see **[Nonprehensile Manipulation Environments](#3.2)**.

**Sources:** [README.md:104-106](), [tactile_gym/rl_envs/__init__.py:24-36]()

---

### Task Mapping and Configuration

The system uses a centralized parameter management system to load RL hyperparameters (PPO/SAC) and data augmentations based on the environment ID.

#### Environment-to-Code Mapping
This diagram shows how a `gym.make()` call resolves to specific environment implementations and their corresponding parameter files.

```mermaid
graph TD
    subgraph "Gym Registration Space"
        ID1["edge_follow-v0"]
        ID2["surface_follow-v0"]
        ID3["object_push-v0"]
    end

    subgraph "Code Entity Space (tactile_gym/rl_envs/)"
        EF["EdgeFollowEnv (exploration/edge_follow/)"]
        SFA["SurfaceFollowAutoEnv (exploration/surface_follow/)"]
        OP["ObjectPushEnv (nonprehensile_manipulation/object_push/)"]
    end

    subgraph "Parameter Space (sb3_helpers/params/)"
        P1["edge_follow_params.py"]
        P2["surface_follow_auto_params.py"]
        P3["object_push_params.py"]
    end

    ID1 --> EF
    ID2 --> SFA
    ID3 --> OP

    EF -.-> P1
    SFA -.-> P2
    OP -.-> P3
```
**Sources:** [tactile_gym/rl_envs/__init__.py:3-42](), [tactile_gym/sb3_helpers/params/__init__.py:4-68]()

---

### Development and Debugging

The codebase includes an `ExampleArmEnv` located in `example_arm_env.py` which serves as a boilerplate for creating new tasks. Additionally, the `demo_rl_env_base.py` provides a standard control loop used by all demo scripts to visualize environment behavior.

#### Demo Control Flow
This diagram illustrates how `demo_rl_env_base.py` interacts with the environment classes to provide a user-controllable interface.

```mermaid
graph LR
    subgraph "User Interface"
        GUI["PyBullet GUI Sliders"]
    end

    subgraph "Demo Logic"
        DRB["demo_rl_env_base.py"]
    end

    subgraph "Environment Instance"
        ENV["BaseTactileEnv Subclass"]
        ROB["Robot Class"]
    end

    GUI -->|"Read Sliders"| DRB
    DRB -->|"env.step(action)"| ENV
    ENV -->|"robot.apply_action()"| ROB
    ROB -->|"Update Sim"| GUI
```

For a guide on building new environments using the `ExampleArmEnv` template, see **[Example and Demo Environments](#3.3)**.

**Sources:** [README.md:65-69](), [tactile_gym/rl_envs/__init__.py:1-42]()

---

# Page: Exploration Environments: Edge Follow and Surface Follow

# Exploration Environments: Edge Follow and Surface Follow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/demo_balance_env.py](examples/demo_balance_env.py)
- [examples/demo_edge_env.py](examples/demo_edge_env.py)
- [examples/demo_roll_env.py](examples/demo_roll_env.py)
- [examples/demo_surf_auto_env.py](examples/demo_surf_auto_env.py)
- [examples/demo_surf_goal_env.py](examples/demo_surf_goal_env.py)
- [tactile_gym/assets/robot_assets/mg400/digit/mg400_with_forward_digit.urdf](tactile_gym/assets/robot_assets/mg400/digit/mg400_with_forward_digit.urdf)
- [tactile_gym/rl_envs/exploration/edge_follow/edge_follow_env.py](tactile_gym/rl_envs/exploration/edge_follow/edge_follow_env.py)
- [tactile_gym/rl_envs/exploration/surface_follow/base_surface_env.py](tactile_gym/rl_envs/exploration/surface_follow/base_surface_env.py)
- [tactile_gym/rl_envs/exploration/surface_follow/rest_poses.py](tactile_gym/rl_envs/exploration/surface_follow/rest_poses.py)
- [tactile_gym/rl_envs/exploration/surface_follow/surface_follow_auto/surface_follow_auto_env.py](tactile_gym/rl_envs/exploration/surface_follow/surface_follow_auto/surface_follow_auto_env.py)
- [tactile_gym/rl_envs/exploration/surface_follow/surface_follow_vert/__init__.py](tactile_gym/rl_envs/exploration/surface_follow/surface_follow_vert/__init__.py)
- [tactile_gym/rl_envs/exploration/surface_follow/surface_follow_vert/surface_follow_vert_env.py](tactile_gym/rl_envs/exploration/surface_follow/surface_follow_vert/surface_follow_vert_env.py)
- [tactile_gym/robots/arms/robot.py](tactile_gym/robots/arms/robot.py)

</details>



This page covers the exploration-based Reinforcement Learning (RL) environments in `tactile_gym`. These environments focus on procedural geometry following using tactile feedback, specifically tracking edges or traversing complex heightfield surfaces.

## Core Implementation Overview

Exploration environments are built upon `BaseTactileEnv` and utilize procedural generation to create varied stimuli for every episode. They rely on a `workframe` coordinate system to define the interaction area relative to the robot's base.

### Procedural Generation and Simplex Noise
The environments use `OpenSimplex` noise to generate heightfields and surface perturbations.
*   **Surface Follow**: Uses 2D simplex noise to create "hills" and "valleys" on a flat plane [tactile_gym/rl_envs/exploration/surface_follow/base_surface_env.py:4]().
*   **Edge Follow**: Uses simplex noise to perturb the path of the edge, ensuring the agent cannot simply learn a fixed trajectory [tactile_gym/rl_envs/exploration/edge_follow/edge_follow_env.py:47-49]().

### Workframe and Embed Distance
A critical component of these environments is the `embed_dist`. This parameter defines the target penetration depth of the tactile sensor into the stimulus to ensure high-quality tactile features.
*   **Initialization**: The `workframe_pos` is typically set at the height of the stimulus (e.g., `self.edge_height`) [tactile_gym/rl_envs/exploration/edge_follow/edge_follow_env.py:106]().
*   **Targeting**: RL rewards often incentivize maintaining a specific penetration depth, defined by `self.embed_dist`, which varies by sensor type (e.g., 0.0025m for TacTip, 0.0015m for DIGIT) [tactile_gym/rl_envs/exploration/surface_follow/base_surface_env.py:68-74]().

---

## Edge Follow Environment (`EdgeFollowEnv`)

The `EdgeFollowEnv` tasks the robot with following a procedurally generated edge using tactile feedback.

### Key Functions
*   **`setup_edge()`**: Defines the geometry of the edge. It uses simplex noise to create a path and calculates the edge's orientation [tactile_gym/rl_envs/exploration/edge_follow/edge_follow_env.py:98]().
*   **`update_edge()`**: Called during `reset()` to regenerate the edge path for the new episode, providing variety in curvature and position.
*   **`dist_to_center_edge()`**: Calculates the Euclidean distance from the sensor's Tool Center Point (TCP) to the nearest point on the procedurally generated edge. This is a primary component of the reward function.

### Reward Structure
The environment typically uses a dense reward:
$$ Reward = -(W_{dist} \cdot dist\_to\_edge + W_{embed} \cdot |current\_embed - target\_embed|) $$
This encourages the agent to stay centered on the edge while maintaining the optimal contact pressure [tactile_gym/rl_envs/exploration/edge_follow/edge_follow_env.py:43-46]().

---

## Surface Follow Environments

Surface follow environments involve traversing a 3D heightfield. They share a common base class `BaseSurfaceEnv`.

### Class Hierarchy and Variants
| Class | Purpose |
| :--- | :--- |
| `BaseSurfaceEnv` | Abstract base handling simplex surface generation, normal calculation, and robot setup [tactile_gym/rl_envs/exploration/surface_follow/base_surface_env.py:14](). |
| `SurfaceFollowAutoEnv` | The agent is automatically moved across the surface at a constant velocity in the XY plane; the RL policy only controls height (Z) and orientation (Rx, Ry) to maintain contact [tactile_gym/rl_envs/exploration/surface_follow/surface_follow_auto/surface_follow_auto_env.py:15](). |
| `SurfaceFollowGoalEnv` | The agent must navigate from a starting point to a specific goal location on the surface while maintaining contact. |
| `SurfaceFollowVertEnv` | A variant where the surface is oriented vertically, requiring the sensor to be mounted at a "forward" angle [tactile_gym/rl_envs/exploration/surface_follow/base_surface_env.py:60-61](). |

### Surface Geometry and Normals
The environment calculates the surface normal at the sensor's current contact point to reward proper alignment.
*   **`update_surface()`**: Generates the heightfield using `OpenSimplex`.
*   **Normal Calculation**: The surface normal is derived by taking the gradient of the simplex noise at the TCP's current $(x, y)$ coordinates.
*   **`cos_dist_to_surface_normal()`**: Measures the angular error between the sensor's Z-axis and the surface normal [tactile_gym/rl_envs/exploration/surface_follow/surface_follow_auto/surface_follow_auto_env.py:85]().

---

## Data Flow and Control

The following diagrams illustrate how the environment state is processed and how actions are mapped to the robot.

### Control Loop and Action Encoding
This diagram shows how the RL policy's output is transformed into robot commands within `SurfaceFollowAutoEnv`.

```mermaid
graph TD
    subgraph "Policy Space"
        A["Policy Output (Actions)"]
    end

    subgraph "Environment Space (SurfaceFollowAutoEnv)"
        B["encode_actions(actions)"]
        C["workframe_directions"]
        D["max_action"]
    end

    subgraph "Robot Space (Robot Class)"
        E["apply_action()"]
        F["TCP_velocity_control"]
    end

    A --> B
    C --> B
    D --> B
    B -- "Encoded Vector (6 DOF)" --> E
    E --> F
```
**Sources:** [tactile_gym/rl_envs/exploration/surface_follow/surface_follow_auto/surface_follow_auto_env.py:27-57](), [tactile_gym/robots/arms/robot.py:156-187]()

### Environment Initialization Flow
This diagram maps the natural language concept of "Setting up the task" to the specific code entities involved in initializing the exploration environments.

```mermaid
sequenceDiagram
    participant E as EdgeFollowEnv / BaseSurfaceEnv
    participant S as OpenSimplex
    participant R as Robot Class
    participant P as PyBullet

    E->>S: setup_edge() / setup_surface()
    Note over E,S: Generate procedural heightfield
    E->>P: load_environment()
    Note over E,P: Load table and static assets
    E->>E: Initialize workframe_pos & embed_dist
    E->>R: __init__(rest_poses, TCP_lims)
    R->>P: loadURDF(robot_with_sensor)
    E->>E: reset()
    E->>R: reset(reset_TCP_pos)
```
**Sources:** [tactile_gym/rl_envs/exploration/edge_follow/edge_follow_env.py:98-128](), [tactile_gym/rl_envs/exploration/surface_follow/base_surface_env.py:82-146](), [tactile_gym/robots/arms/robot.py:17-43]()

## Key Implementation Details

### Action Scaling
Actions from the RL policy (typically in range $[-1, 1]$ or $[-0.25, 0.25]$) are rescaled to physical units (m/s or rad/s) based on the `control_mode`.
*   **Velocity Control**: For `mg400`, `max_pos_vel` is typically 0.01 m/s [tactile_gym/rl_envs/exploration/edge_follow/edge_follow_env.py:157]().
*   **Position Control**: `max_pos_change` is typically 0.001 m per step [tactile_gym/rl_envs/exploration/edge_follow/edge_follow_env.py:145]().

### Observation Modes
These environments support multiple observation modes defined in `env_modes`:
*   **Oracle**: Returns ground truth state (e.g., `dist_to_edge`, `relative_pose`) [examples/demo_edge_env.py:38]().
*   **Tactile**: Returns the processed tactile image from the sensor [examples/demo_edge_env.py:39]().
*   **Visuotactile**: Combines camera images and tactile data [examples/demo_edge_env.py:41]().

**Sources:**
*   `tactile_gym/rl_envs/exploration/edge_follow/edge_follow_env.py`
*   `tactile_gym/rl_envs/exploration/surface_follow/base_surface_env.py`
*   `tactile_gym/rl_envs/exploration/surface_follow/surface_follow_auto/surface_follow_auto_env.py`
*   `tactile_gym/robots/arms/robot.py`
*   `examples/demo_edge_env.py`
*   `examples/demo_surf_auto_env.py`

---

# Page: Nonprehensile Manipulation Environments

# Nonprehensile Manipulation Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/readme_images/tactile_gym_hierarchy.png](docs/readme_images/tactile_gym_hierarchy.png)
- [examples/demo_balance_env.py](examples/demo_balance_env.py)
- [examples/demo_push_env.py](examples/demo_push_env.py)
- [examples/demo_roll_env.py](examples/demo_roll_env.py)
- [examples/demo_surf_auto_env.py](examples/demo_surf_auto_env.py)
- [examples/demo_surf_goal_env.py](examples/demo_surf_goal_env.py)
- [tactile_gym/assets/robot_assets/mg400/tactip/mg400_with_right_angle_tactip.urdf](tactile_gym/assets/robot_assets/mg400/tactip/mg400_with_right_angle_tactip.urdf)
- [tactile_gym/assets/robot_assets/mg400/tactip/mg400_with_standard_tactip.urdf](tactile_gym/assets/robot_assets/mg400/tactip/mg400_with_standard_tactip.urdf)
- [tactile_gym/assets/robot_assets/ur5/digit/ur5_with_right_angle_digit.urdf](tactile_gym/assets/robot_assets/ur5/digit/ur5_with_right_angle_digit.urdf)
- [tactile_gym/assets/robot_assets/ur5/digitac/ur5_with_right_angle_digitac.urdf](tactile_gym/assets/robot_assets/ur5/digitac/ur5_with_right_angle_digitac.urdf)
- [tactile_gym/rl_envs/nonprehensile_manipulation/base_object_env.py](tactile_gym/rl_envs/nonprehensile_manipulation/base_object_env.py)
- [tactile_gym/rl_envs/nonprehensile_manipulation/object_balance/object_balance_env.py](tactile_gym/rl_envs/nonprehensile_manipulation/object_balance/object_balance_env.py)
- [tactile_gym/rl_envs/nonprehensile_manipulation/object_push/object_push_env.py](tactile_gym/rl_envs/nonprehensile_manipulation/object_push/object_push_env.py)
- [tactile_gym/rl_envs/nonprehensile_manipulation/object_push/rest_poses.py](tactile_gym/rl_envs/nonprehensile_manipulation/object_push/rest_poses.py)
- [tactile_gym/rl_envs/nonprehensile_manipulation/object_roll/object_roll_env.py](tactile_gym/rl_envs/nonprehensile_manipulation/object_roll/object_roll_env.py)
- [tactile_gym/robots/arms/mg400/mg400.py](tactile_gym/robots/arms/mg400/mg400.py)
- [tactile_gym/sb3_helpers/eval_agent_utils.py](tactile_gym/sb3_helpers/eval_agent_utils.py)
- [tactile_gym/sb3_helpers/params/object_push_params.py](tactile_gym/sb3_helpers/params/object_push_params.py)
- [tactile_gym/sensors/tactile_sensor.py](tactile_gym/sensors/tactile_sensor.py)

</details>



This page covers the nonprehensile manipulation task family in `tactile_gym`. These environments involve interacting with objects without grasping, utilizing contact forces to push, roll, or balance them. The architecture relies on a hierarchical structure where `BaseObjectEnv` provides shared utilities for coordinate transformations and simulation management.

## BaseObjectEnv

`BaseObjectEnv` is the abstract base class for all nonprehensile manipulation tasks. It extends `BaseTactileEnv` and adds object-specific logic, including world-to-object frame transformations and a robust reset mechanism to prevent simulation memory leaks.

### Coordinate Frame Transformations
The environment manages three primary coordinate frames:
1.  **World Frame**: The global PyBullet coordinate system.
2.  **Work Frame**: A task-specific frame defined relative to the robot's workspace, used for simplified action and observation representation [tactile_gym/rl_envs/nonprehensile_manipulation/base_object_env.py:118-125]().
3.  **Object Frame**: A frame centered on the manipulated object, useful for calculating relative poses [tactile_gym/rl_envs/nonprehensile_manipulation/base_object_env.py:141-152]().

### Cache Clearing: full_reset()
A key feature of `BaseObjectEnv` is the `full_reset()` mechanism. Due to PyBullet's tendency to accumulate memory when frequently loading/unloading URDFs, the environment tracks a `reset_counter`. When the `reset_limit` is reached, it calls `self._pb.resetSimulation()`, reloads the robot, and clears internal caches [tactile_gym/rl_envs/nonprehensile_manipulation/base_object_env.py:154-164](), [tactile_gym/rl_envs/nonprehensile_manipulation/base_object_env.py:193-203]().

**Sources:** [tactile_gym/rl_envs/nonprehensile_manipulation/base_object_env.py:7-50](), [tactile_gym/rl_envs/nonprehensile_manipulation/base_object_env.py:118-152]()

---

## ObjectPushEnv

`ObjectPushEnv` focuses on pushing objects along trajectories. It supports various robot arms (UR5, MG400, etc.) and tactile sensors (TacTip, DIGIT, DIGITAC) [tactile_gym/rl_envs/nonprehensile_manipulation/object_push/object_push_env.py:46-66]().

### Trajectory Generation
The environment supports two trajectory types:
*   **Straight**: Linear paths for the object.
*   **Simplex**: Uses `OpenSimplex` noise to generate smooth, randomized trajectories that the agent must follow [tactile_gym/rl_envs/nonprehensile_manipulation/object_push/object_push_env.py:19-22]().

### Sequential-Goal System
Instead of a single static goal, the environment uses a sequential goal system where the "goal" moves along the generated trajectory. The reward structure is typically **dense**, penalizing the distance between the object's current position/orientation and the current trajectory waypoint [tactile_gym/rl_envs/nonprehensile_manipulation/object_push/object_push_env.py:149-160]().

**Sources:** [tactile_gym/rl_envs/nonprehensile_manipulation/object_push/object_push_env.py:25-117](), [examples/demo_push_env.py:17-55]()

---

## ObjectBalanceEnv

In `ObjectBalanceEnv`, the agent must maintain the equilibrium of an object (e.g., a pole or a plate) placed on the sensor tip.

### Constraint-Based Balancing
To improve simulation stability for delicate balancing tasks, the environment can apply PyBullet constraints (e.g., `createConstraint`) to simulate the friction or pivot point between the sensor and the object [tactile_gym/rl_envs/nonprehensile_manipulation/object_balance/object_balance_env.py:110-111]().

### Task Variants
The environment supports multiple modes via `object_mode`:
*   **pole**: Balancing a vertical rod [tactile_gym/rl_envs/nonprehensile_manipulation/object_balance/object_balance_env.py:178-182]().
*   **ball_on_plate**: Keeping a ball centered on a plate held by the robot [tactile_gym/rl_envs/nonprehensile_manipulation/object_balance/object_balance_env.py:187-192]().
*   **spinning_plate**: Maintaining a plate while it undergoes rotational forces [tactile_gym/rl_envs/nonprehensile_manipulation/object_balance/object_balance_env.py:198-200]().

**Sources:** [tactile_gym/rl_envs/nonprehensile_manipulation/object_balance/object_balance_env.py:22-103](), [examples/demo_balance_env.py:17-55]()

---

## ObjectRollEnv
`ObjectRollEnv` involves manipulating cylindrical or spherical objects by rolling them across a surface or the sensor's own face. It utilizes `rand_obj_size` and `rand_embed_dist` to ensure the policy generalizes across different contact geometries [examples/demo_roll_env.py:31-34]().

**Sources:** [examples/demo_roll_env.py:17-45](), [tactile_gym/rl_envs/nonprehensile_manipulation/object_roll/object_roll_env.py]()

---

## System Architecture Diagrams

### Code Entity Space: Environment Hierarchy
This diagram illustrates how high-level task definitions map to specific implementation classes and their configurations.

```mermaid
graph TD
    subgraph "Natural Language Tasks"
        PUSH["Pushing Objects"]
        BAL["Balancing Poles/Plates"]
        ROLL["Rolling Objects"]
    end

    subgraph "Code Entity Space (tactile_gym.rl_envs)"
        BTE["BaseTactileEnv"] --> BOE["BaseObjectEnv"]
        BOE --> OPE["ObjectPushEnv"]
        BOE --> OBE["ObjectBalanceEnv"]
        BOE --> ORE["ObjectRollEnv"]
        
        OPE -.-> PUSH
        OBE -.-> BAL
        ORE -.-> ROLL
        
        subgraph "Configuration (env_modes)"
            MM["movement_mode (e.g., 'yRz', 'xy')"]
            CM["control_mode (TCP_velocity_control)"]
            OM["observation_mode (tactile, oracle)"]
        end
        
        OPE --- MM
        OBE --- CM
    end
```
**Sources:** [tactile_gym/rl_envs/nonprehensile_manipulation/base_object_env.py:7-24](), [tactile_gym/rl_envs/nonprehensile_manipulation/object_push/object_push_env.py:25-50]()

### Data Flow: Transformation Pipeline
This diagram tracks how a coordinate is processed from the raw PyBullet World Frame into the Work Frame used by RL agents.

```mermaid
graph LR
    subgraph "PyBullet Engine"
        RAW["getBasePositionAndOrientation()"]
    end

    subgraph "BaseObjectEnv Logic"
        WF["get_obj_pos_workframe()"]
        TF["worldframe_to_workframe()"]
    end

    subgraph "RL Agent Space"
        OBS["Observation Vector"]
    end

    RAW --> WF
    WF --> TF
    TF --> OBS
```
**Sources:** [tactile_gym/rl_envs/nonprehensile_manipulation/base_object_env.py:111-125](), [tactile_gym/rl_envs/nonprehensile_manipulation/base_object_env.py:133-139]()

---

## Implementation Details

### Reward Structures
| Mode | Description | Implementation |
| :--- | :--- | :--- |
| **Dense** | Continuous reward based on Euclidean distance and angular error to goal/trajectory. | Default for all manipulation tasks. |
| **Sparse** | Binary reward (1.0) only when the object is within `termination_pos_dist`. | Supported but rarely used for training. |

### Movement Modes
The `movement_mode` string determines the active degrees of freedom in the action space:
*   `yRz`: Translation in Y and Rotation in Z (Yaw). Common for pushing [tactile_gym/rl_envs/nonprehensile_manipulation/object_push/object_push_env.py:14-15]().
*   `xy`: Translation in X and Y. Common for balancing [tactile_gym/rl_envs/nonprehensile_manipulation/object_balance/object_balance_env.py:11-12]().
*   `TyRz`: Tangential Y and Rotation Z [examples/demo_push_env.py:22]().

**Sources:** [tactile_gym/rl_envs/nonprehensile_manipulation/object_push/object_push_env.py:14-22](), [tactile_gym/rl_envs/nonprehensile_manipulation/object_balance/object_balance_env.py:11-19](), [examples/demo_push_env.py:17-55]()

---

# Page: Example and Demo Environments

# Example and Demo Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/demo_balance_env.py](examples/demo_balance_env.py)
- [examples/demo_edge_env.py](examples/demo_edge_env.py)
- [examples/demo_example_arm_env.py](examples/demo_example_arm_env.py)
- [examples/demo_roll_env.py](examples/demo_roll_env.py)
- [examples/demo_surf_auto_env.py](examples/demo_surf_auto_env.py)
- [examples/demo_surf_goal_env.py](examples/demo_surf_goal_env.py)
- [tactile_gym/assets/robot_assets/franka_panda/digit/franka_panda_with_standard_digit.urdf](tactile_gym/assets/robot_assets/franka_panda/digit/franka_panda_with_standard_digit.urdf)
- [tactile_gym/rl_envs/example_envs/example_arm_env/example_arm_env.py](tactile_gym/rl_envs/example_envs/example_arm_env/example_arm_env.py)
- [tactile_gym/rl_envs/example_envs/example_arm_env/rest_poses.py](tactile_gym/rl_envs/example_envs/example_arm_env/rest_poses.py)

</details>



The `tactile_gym` repository provides a set of example environments and demonstration scripts designed to serve as templates for developing new tactile RL tasks. These environments leverage a standardized control loop and a debug-slider pattern for manual teleoperation and verification.

## ExampleArmEnv

The `ExampleArmEnv` class, defined in [tactile_gym/rl_envs/example_envs/example_arm_env/example_arm_env.py:18-18](), is a reference implementation for building custom robotic arm environments. It inherits from `BaseTactileEnv` and demonstrates how to integrate the `Robot` abstraction layer with task-specific logic.

### Implementation Details
*   **Initialization**: The environment sets up simulation timing, including `_sim_time_step` (1/240s) and `_control_rate` (1/10s), calculating the necessary `_velocity_action_repeat` for stable velocity control [tactile_gym/rl_envs/example_envs/example_arm_env/example_arm_env.py:29-31]().
*   **Workframe Setup**: It defines a `workframe_pos` and `workframe_rpy` [tactile_gym/rl_envs/example_envs/example_arm_env/example_arm_env.py:64-65](), which serves as the local coordinate system for robot actions.
*   **Robot Loading**: The `Robot` class is instantiated with parameters for the specific arm (e.g., UR5, Panda), sensor (e.g., TacTip, DIGIT), and sensor dynamics [tactile_gym/rl_envs/example_envs/example_arm_env/example_arm_env.py:71-86]().
*   **Action Space**: It supports both `TCP_position_control` and `TCP_velocity_control` [tactile_gym/rl_envs/example_envs/example_arm_env/example_arm_env.py:101-124](). Actions are encoded into a 6-DOF vector (XYZ and RxRyRz) before being passed to the robot [tactile_gym/rl_envs/example_envs/example_arm_env/example_arm_env.py:171-191]().

### Reset Mechanism
To ensure simulation stability, `ExampleArmEnv` implements a `full_reset()` mechanism that triggers after a certain number of episodes (`reset_limit`) to clear the PyBullet cache and prevent visual rendering failures [tactile_gym/rl_envs/example_envs/example_arm_env/example_arm_env.py:147-152]().

### Configuration: rest_poses.py
New environments require a mapping of joint positions for different arm/sensor combinations. The `rest_poses_dict` in [tactile_gym/rl_envs/example_envs/example_arm_env/rest_poses.py:3-3]() provides these initial configurations for UR5, Kuka iiwa, Franka Panda, and MG400.

**Sources:** [tactile_gym/rl_envs/example_envs/example_arm_env/example_arm_env.py:1-191](), [tactile_gym/rl_envs/example_envs/example_arm_env/rest_poses.py:1-160]()

---

## Demo Control Loop

All demonstration scripts (e.g., `demo_edge_env.py`, `demo_surf_auto_env.py`) utilize the `demo_rl_env` function as their main execution loop. This function handles the interaction between the user, the environment, and the PyBullet GUI.

### Data Flow and Logic
The following diagram illustrates how the demo scripts bridge the gap between user input (GUI Sliders) and the environment's `step()` function.

**Title: Demo Execution Flow**
```mermaid
graph TD
    subgraph "User Interaction Space"
        "GUI_Sliders"["PyBullet Debug Sliders"]
    end

    subgraph "Demo Script (e.g. demo_example_arm_env.py)"
        "Main"["main()"]
        "Add_Params"["addUserDebugParameter()"]
    end

    subgraph "Control Loop (demo_rl_env_base.py)"
        "Loop"["demo_rl_env()"]
        "Read_Sliders"["readUserDebugParameter()"]
    end

    subgraph "Environment (example_arm_env.py)"
        "Env_Step"["step(action)"]
        "Robot_Ctrl"["robot.apply_action()"]
    end

    "Main" --> "Add_Params"
    "Add_Params" -- "returns" --> "action_ids"
    "Main" --> "Loop"
    "Loop" --> "Read_Sliders"
    "Read_Sliders" -- "uses" --> "action_ids"
    "Read_Sliders" -- "outputs" --> "action_vector"
    "Loop" --> "Env_Step"
    "Env_Step" --> "Robot_Ctrl"
```
**Sources:** [examples/demo_example_arm_env.py:60-84](), [examples/demo_edge_env.py:59-86]()

---

## Manual Teleoperation Pattern

The demo scripts implement a standardized pattern for manual teleoperation using PyBullet debug sliders. This allows developers to test environment bounds, rewards, and tactile sensor responses before training.

### Slider Registration
Sliders are registered based on the `movement_mode` specified in the `env_modes` dictionary. For example, in `demo_edge_env.py`, if `movement_mode` is "xy", sliders for "dX" and "dY" are created [examples/demo_edge_env.py:65-67](). In `demo_example_arm_env.py`, a full 6-DOF set is registered [examples/demo_example_arm_env.py:64-81]().

### Common Demo Scripts
The repository includes several specialized demo scripts:

| Script | Environment Class | Key Features |
| :--- | :--- | :--- |
| `demo_example_arm_env.py` | `ExampleArmEnv` | Template for 6-DOF TCP control [examples/demo_example_arm_env.py:17-17](). |
| `demo_edge_env.py` | `EdgeFollowEnv` | Demonstrates edge tracking with variable height noise [examples/demo_edge_env.py:35-35](). |
| `demo_surf_auto_env.py`| `SurfaceFollowAutoEnv` | Shows surface following on procedural heightfields [examples/demo_surf_auto_env.py:39-39](). |
| `demo_balance_env.py` | `ObjectBalanceEnv` | Covers object balancing (pole, ball) [examples/demo_balance_env.py:34-36](). |
| `demo_roll_env.py` | `ObjectRollEnv` | Interaction with movable objects [examples/demo_roll_env.py:2-4](). |

### Entity Mapping
The following diagram maps the high-level demonstration concepts to the specific code entities involved in the teleoperation pipeline.

**Title: Teleoperation Entity Mapping**
```mermaid
graph LR
    subgraph "GUI Components"
        "Slider_ID"["action_ids (list)"]
    end

    subgraph "Core Entities"
        "Env_Class"["ExampleArmEnv"]
        "Robot_Wrapper"["Robot (robot.py)"]
        "PB_Client"["self._pb (PyBullet)"]
    end

    subgraph "Control Functions"
        "Get_Action"["readUserDebugParameter"]
        "Process_Action"["encode_actions()"]
        "Move_Robot"["apply_action()"]
    end

    "Env_Class" -- "contains" --> "Robot_Wrapper"
    "Env_Class" -- "uses" --> "PB_Client"
    "PB_Client" -- "manages" --> "Slider_ID"
    "Get_Action" -- "reads" --> "Slider_ID"
    "Get_Action" -- "passes to" --> "Process_Action"
    "Process_Action" -- "feeds" --> "Move_Robot"
```

**Sources:** [examples/demo_example_arm_env.py:15-84](), [tactile_gym/rl_envs/example_envs/example_arm_env/example_arm_env.py:18-86](), [examples/demo_edge_env.py:15-86]()

---

# Page: Robot Arms and URDF Assets

# Robot Arms and URDF Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/demo_push_env.py](examples/demo_push_env.py)
- [tactile_gym/assets/robot_assets/mg400/digit/mg400_with_forward_digit.urdf](tactile_gym/assets/robot_assets/mg400/digit/mg400_with_forward_digit.urdf)
- [tactile_gym/assets/robot_assets/mg400/tactip/mg400_with_right_angle_tactip.urdf](tactile_gym/assets/robot_assets/mg400/tactip/mg400_with_right_angle_tactip.urdf)
- [tactile_gym/assets/robot_assets/mg400/tactip/mg400_with_standard_tactip.urdf](tactile_gym/assets/robot_assets/mg400/tactip/mg400_with_standard_tactip.urdf)
- [tactile_gym/assets/robot_assets/ur5/digit/ur5_with_right_angle_digit.urdf](tactile_gym/assets/robot_assets/ur5/digit/ur5_with_right_angle_digit.urdf)
- [tactile_gym/assets/robot_assets/ur5/digitac/ur5_with_right_angle_digitac.urdf](tactile_gym/assets/robot_assets/ur5/digitac/ur5_with_right_angle_digitac.urdf)
- [tactile_gym/rl_envs/exploration/surface_follow/rest_poses.py](tactile_gym/rl_envs/exploration/surface_follow/rest_poses.py)
- [tactile_gym/rl_envs/nonprehensile_manipulation/object_push/rest_poses.py](tactile_gym/rl_envs/nonprehensile_manipulation/object_push/rest_poses.py)

</details>



This section provides an overview of the robot arm implementations and the URDF asset library within Tactile-Gym 2.0. The framework supports multiple industrial and collaborative robots, each integrated with tactile sensors through a modular URDF composition system.

### Supported Robot Arms

Tactile-Gym 2.0 supports four primary robot arms, selected for their relevance in research and industrial tactile applications. These arms are configured in the environment via the `arm_type` key in the `env_modes` dictionary [examples/demo_push_env.py:26-28]().

| Robot Arm | Implementation File | Key Features |
| :--- | :--- | :--- |
| **UR5** | `ur5.py` | 6-DOF industrial cobot; standard benchmark for manipulation. |
| **MG400** | `mg400.py` | Desktop robot with a parallel-linkage mechanism and mimic joints [tactile_gym/rl_envs/exploration/surface_follow/rest_poses.py:153-156](). |
| **Franka Panda** | `franka_panda.py` | 7-DOF torque-controlled arm commonly used in RL. |
| **Kuka iiwa** | `kuka_iiwa.py` | 7-DOF redundant manipulator. |

Each arm utilizes a `rest_poses_dict` to define task-specific initial joint configurations based on the attached sensor and its orientation [tactile_gym/rl_envs/exploration/surface_follow/rest_poses.py:3-4]().

For detailed implementation specifics, including IK solvers and the MG400 Jacobian pipeline, see **[Supported Robot Arms: UR5, MG400, Franka Panda, Kuka iiwa](#4.1)**.

**Sources:** [examples/demo_push_env.py:25-28](), [tactile_gym/rl_envs/exploration/surface_follow/rest_poses.py:3-149]().

### URDF Composition and Sensor Attachment

Sensors are not treated as separate entities in the physics engine but are composed into a single unified URDF for each robot-sensor combination. This ensures kinematic consistency and simplifies collision handling. The system supports multiple attachment configurations: `standard`, `forward`, `right_angle`, and `mini_right_angle` [tactile_gym/rl_envs/nonprehensile_manipulation/object_push/rest_poses.py:6-80]().

#### Kinematic Chain Diagram
The following diagram illustrates how the `ee_link` (End Effector) of a robot is extended to the `tcp_link` (Tool Center Point) where the tactile sensor resides.

```mermaid
graph TD
    subgraph "Robot URDF Structure"
        A["base_link"] --> B["..."]
        B --> C["wrist_3_link / link4_1"]
        C --> D["ee_link"]
    end
    
    subgraph "Sensor Attachment"
        D --> E["sensor_adapter_link"]
        E --> F["sensor_body_link"]
        F --> G["tcp_link (Tactile Surface)"]
    end

    style G stroke-width:4px
```

For details on mesh choices and naming conventions, see **[URDF Composition: Robot-Sensor Assemblies](#4.2)**.

**Sources:** [tactile_gym/assets/robot_assets/ur5/digit/ur5_with_right_angle_digit.urdf:213-220](), [tactile_gym/rl_envs/nonprehensile_manipulation/object_push/rest_poses.py:6-19]().

### Simulation Assets Library

The repository contains a diverse library of URDF and STL assets used to construct training environments. These are loaded dynamically using `add_assets_path()`.

*   **Shared Assets:** Common environmental components like the `plane`, `table`, and `tray`.
*   **Edge Stimuli:** Procedural and static objects for exploration tasks, including `long_edge_flat`, `saddle`, and `clover`.
*   **Manipulation Objects:** Specifically for the `ObjectPushEnv`, including the `doraemon_bowl`, `green_cup`, and `pink_tea_box`.

#### Asset-to-Code Mapping
This diagram maps the physical asset categories to the environment configurations that utilize them.

```mermaid
graph LR
    subgraph "Asset Categories"
        OBJ["Object Assets"]
        EDGE["Edge/Surface Assets"]
        ROB["Robot URDFs"]
    end

    subgraph "Code Entities"
        PUSH["ObjectPushEnv"]
        FOLLOW["EdgeFollowEnv"]
        ARM["BaseRobotArm"]
    end

    OBJ -- "loaded by" --> PUSH
    EDGE -- "loaded by" --> FOLLOW
    ROB -- "instantiated by" --> ARM
```

For a full list of available objects and stimuli, see **[Simulation Assets: Environment Objects and Edge Stimuli](#4.3)**.

**Sources:** [examples/demo_push_env.py:57-63](), [tactile_gym/assets/robot_assets/mg400/digit/mg400_with_forward_digit.urdf:48-101]().

---

# Page: Supported Robot Arms: UR5, MG400, Franka Panda, Kuka iiwa

# Supported Robot Arms: UR5, MG400, Franka Panda, Kuka iiwa

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/readme_images/tactile_gym_hierarchy.png](docs/readme_images/tactile_gym_hierarchy.png)
- [tactile_gym/assets/robot_assets/franka_panda/tactip/franka_panda_with_standard_tactip.urdf](tactile_gym/assets/robot_assets/franka_panda/tactip/franka_panda_with_standard_tactip.urdf)
- [tactile_gym/assets/robot_assets/kuka_iiwa/tactip/kuka_iiwa_with_right_angle_tactip.urdf](tactile_gym/assets/robot_assets/kuka_iiwa/tactip/kuka_iiwa_with_right_angle_tactip.urdf)
- [tactile_gym/assets/robot_assets/kuka_iiwa/tactip/kuka_iiwa_with_standard_tactip.urdf](tactile_gym/assets/robot_assets/kuka_iiwa/tactip/kuka_iiwa_with_standard_tactip.urdf)
- [tactile_gym/assets/robot_assets/mg400/meshes/link1.STL](tactile_gym/assets/robot_assets/mg400/meshes/link1.STL)
- [tactile_gym/assets/robot_assets/mg400/urdf/mg400_description.urdf](tactile_gym/assets/robot_assets/mg400/urdf/mg400_description.urdf)
- [tactile_gym/rl_envs/nonprehensile_manipulation/object_push/object_push_env.py](tactile_gym/rl_envs/nonprehensile_manipulation/object_push/object_push_env.py)
- [tactile_gym/robots/arms/mg400/__init__.py](tactile_gym/robots/arms/mg400/__init__.py)
- [tactile_gym/robots/arms/mg400/mg400.py](tactile_gym/robots/arms/mg400/mg400.py)
- [tactile_gym/sb3_helpers/params/object_push_params.py](tactile_gym/sb3_helpers/params/object_push_params.py)
- [tactile_gym/sensors/tactile_sensor.py](tactile_gym/sensors/tactile_sensor.py)

</details>



This page details the implementation of the four robot arms supported in `tactile_gym`. Each arm is integrated via a specific class inheriting from `BaseRobotArm`, utilizing PyBullet for physics simulation and Inverse Kinematics (IK). The system supports standardized control interfaces across different kinematics, including parallel-linkage robots like the MG400.

## Overview of Supported Arms

The repository provides a modular approach to robot arms. Each arm implementation handles its own joint mapping, coordinate frames, and kinematic constraints.

| Robot Arm | Implementation File | Key Characteristics |
| :--- | :--- | :--- |
| **UR5** | `ur5.py` | Standard 6-DOF industrial arm. |
| **MG400** | `mg400.py` | 4-DOF desktop arm with parallel-linkage mimic joints. |
| **Franka Panda** | `franka_panda.py` | 7-DOF research arm with high dexterity. |
| **Kuka iiwa** | `kuka_iiwa.py` | 7-DOF redundant manipulator. |

Sources: [tactile_gym/rl_envs/nonprehensile_manipulation/object_push/object_push_env.py:47-51](), [tactile_gym/robots/arms/mg400/mg400.py:6-17]()

## Implementation Architecture

The following diagram illustrates how the `Robot` wrapper interacts with specific arm implementations and their URDF assets.

### Robot Entity Mapping
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["Robot (robot.py)"] -- "wraps" --> B["BaseRobotArm (base_robot_arm.py)"]
        B -- "inherited by" --> C["MG400 (mg400.py)"]
        B -- "inherited by" --> D["UR5 (ur5.py)"]
        B -- "inherited by" --> E["Panda (panda.py)"]
        B -- "inherited by" --> F["Kuka (kuka.py)"]
        
        C -- "loads" --> G["mg400_description.urdf"]
        E -- "loads" --> H["franka_panda_with_standard_tactip.urdf"]
    end

    subgraph "System Functions"
        I["tcp_velocity_control()"]
        J["tcp_position_control()"]
        K["calculateInverseKinematics()"]
    end

    C --> I
    C --> J
    J --> K
```
Sources: [tactile_gym/robots/arms/mg400/mg400.py:6-13](), [tactile_gym/robots/arms/base_robot_arm.py:1-20](), [tactile_gym/assets/robot_assets/franka_panda/tactip/franka_panda_with_standard_tactip.urdf:3-16]()

## MG400 Implementation (mg400.py)

The MG400 is unique due to its parallel linkage. While it has 4 physical degrees of freedom, the URDF defines multiple joints to maintain the linkage structure in simulation.

### Mimic Joint Pipeline
The MG400 implementation must manually handle the dependencies between joints `j2`, `j3`, and `j4`. In both `tcp_velocity_control` and `tcp_position_control`, the following mapping is applied to ensure the parallel linkage remains consistent:
- `joint_poses[-3] = joint_poses[1]`
- `joint_poses[-2] = -joint_poses[1]`
- `joint_poses[-1] = joint_poses[1] + joint_poses[2]`

Sources: [tactile_gym/robots/arms/mg400/mg400.py:115-120](), [tactile_gym/robots/arms/mg400/mg400.py:167-172]()

### Jacobian-based Velocity Control
For `TCP_velocity_control`, the MG400 uses a Jacobian pipeline to map Cartesian velocities in the workframe to joint velocities:

1. **Velocity Transformation**: Converts workframe velocities to worldframe using `workvel_to_worldvel`.
2. **Jacobian Calculation**: Calls `self._pb.calculateJacobian` for the `TCP_link_id`.
3. **Pseudo-Inverse**: Uses `np.linalg.pinv(jac)` because the Jacobian matrix for the MG400's specific joint configuration is irregular.
4. **Joint Mapping**: Multiplies the inverse Jacobian by desired velocities and applies the mimic joint logic before calling `setJointMotorControlArray`.

Sources: [tactile_gym/robots/arms/mg400/mg400.py:77-129]()

## Configuration and Rest Poses

All arms utilize a `rest_poses_dict` pattern to ensure the robot resets to a valid configuration that avoids self-collisions and positions the sensor correctly relative to the workspace.

### Data Flow: Rest Pose Initialization
```mermaid
graph LR
    A["Environment Init"] --> B["rest_poses_dict"]
    B --> C["arm_type (e.g. 'mg400')"]
    C --> D["sensor_name (e.g. 'tactip')"]
    D --> E["sensor_type (e.g. 'right_angle')"]
    E --> F["rest_poses (Joint angles)"]
    F --> G["BaseRobotArm.reset()"]
```
Sources: [tactile_gym/rl_envs/nonprehensile_manipulation/object_push/object_push_env.py:107-117](), [tactile_gym/robots/arms/mg400/mg400.py:20]()

## Control Modes

The arms support three primary control modes defined in the `Robot` abstraction layer but implemented via the arm-specific classes:

### 1. TCP Position Control
Uses PyBullet's Inverse Kinematics (IK) solver.
- **Function**: `tcp_position_control(desired_delta_pose)` [tactile_gym/robots/arms/mg400/mg400.py:131]()
- **Process**: Calculates target worldframe position/orientation $\rightarrow$ `calculateInverseKinematics` $\rightarrow$ `POSITION_CONTROL`.

### 2. TCP Velocity Control
Uses the Jacobian transpose/inverse mapping.
- **Function**: `tcp_velocity_control(desired_vels)` [tactile_gym/robots/arms/mg400/mg400.py:77]()
- **Process**: Limits velocities $\rightarrow$ Transform to worldframe $\rightarrow$ Jacobian $\rightarrow$ `VELOCITY_CONTROL`.

### 3. Direct Workframe Move
A blocking move used during environment resets or task initialization.
- **Function**: `tcp_direct_workframe_move(target_pos, target_rpy)` [tactile_gym/robots/arms/mg400/mg400.py:192]()

## URDF and Link Naming
Standardized link names are required for the `TactileSensor` to attach correctly:
- **EE_link**: The mounting point for the sensor adapter (e.g., `ee_link`).
- **TCP_link**: The virtual link representing the Tool Center Point (e.g., `tcp_link`).

In the MG400, specific links like `link4_1`, `link4_2`, and `link5` have their collision filters disabled to prevent internal collisions during movement.

Sources: [tactile_gym/robots/arms/mg400/mg400.py:55-72](), [tactile_gym/assets/robot_assets/mg400/urdf/mg400_description.urdf:183-200]()

---

# Page: URDF Composition: Robot-Sensor Assemblies

# URDF Composition: Robot-Sensor Assemblies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/demo_push_env.py](examples/demo_push_env.py)
- [tactile_gym/assets/robot_assets/franka_panda/digitac/franka_panda_with_standard_digitac.urdf](tactile_gym/assets/robot_assets/franka_panda/digitac/franka_panda_with_standard_digitac.urdf)
- [tactile_gym/assets/robot_assets/franka_panda/tactip/franka_panda_with_flat_tactip.urdf](tactile_gym/assets/robot_assets/franka_panda/tactip/franka_panda_with_flat_tactip.urdf)
- [tactile_gym/assets/robot_assets/franka_panda/tactip/franka_panda_with_right_angle_tactip.urdf](tactile_gym/assets/robot_assets/franka_panda/tactip/franka_panda_with_right_angle_tactip.urdf)
- [tactile_gym/assets/robot_assets/kuka_iiwa/digit/kuka_iiwa_with_standard_digit.urdf](tactile_gym/assets/robot_assets/kuka_iiwa/digit/kuka_iiwa_with_standard_digit.urdf)
- [tactile_gym/assets/robot_assets/kuka_iiwa/digitac/kuka_iiwa_with_standard_digitac.urdf](tactile_gym/assets/robot_assets/kuka_iiwa/digitac/kuka_iiwa_with_standard_digitac.urdf)
- [tactile_gym/assets/robot_assets/kuka_iiwa/tactip/kuka_iiwa_with_flat_tactip.urdf](tactile_gym/assets/robot_assets/kuka_iiwa/tactip/kuka_iiwa_with_flat_tactip.urdf)
- [tactile_gym/assets/robot_assets/mg400/digit/mg400_with_right_angle_digit.urdf](tactile_gym/assets/robot_assets/mg400/digit/mg400_with_right_angle_digit.urdf)
- [tactile_gym/assets/robot_assets/mg400/digit/mg400_with_standard_digit.urdf](tactile_gym/assets/robot_assets/mg400/digit/mg400_with_standard_digit.urdf)
- [tactile_gym/assets/robot_assets/mg400/digitac/mg400_with_forward_digitac.urdf](tactile_gym/assets/robot_assets/mg400/digitac/mg400_with_forward_digitac.urdf)
- [tactile_gym/assets/robot_assets/mg400/digitac/mg400_with_right_angle_digitac.urdf](tactile_gym/assets/robot_assets/mg400/digitac/mg400_with_right_angle_digitac.urdf)
- [tactile_gym/assets/robot_assets/mg400/tactip/mg400_with_forward_tactip.urdf](tactile_gym/assets/robot_assets/mg400/tactip/mg400_with_forward_tactip.urdf)
- [tactile_gym/assets/robot_assets/mg400/tactip/mg400_with_right_angle_tactip.urdf](tactile_gym/assets/robot_assets/mg400/tactip/mg400_with_right_angle_tactip.urdf)
- [tactile_gym/assets/robot_assets/mg400/tactip/mg400_with_standard_tactip.urdf](tactile_gym/assets/robot_assets/mg400/tactip/mg400_with_standard_tactip.urdf)
- [tactile_gym/assets/robot_assets/ur5/LICENSE.txt](tactile_gym/assets/robot_assets/ur5/LICENSE.txt)
- [tactile_gym/assets/robot_assets/ur5/digit/ur5_with_right_angle_digit.urdf](tactile_gym/assets/robot_assets/ur5/digit/ur5_with_right_angle_digit.urdf)
- [tactile_gym/assets/robot_assets/ur5/digit/ur5_with_standard_digit.urdf](tactile_gym/assets/robot_assets/ur5/digit/ur5_with_standard_digit.urdf)
- [tactile_gym/assets/robot_assets/ur5/digitac/ur5_with_right_angle_digitac.urdf](tactile_gym/assets/robot_assets/ur5/digitac/ur5_with_right_angle_digitac.urdf)
- [tactile_gym/assets/robot_assets/ur5/digitac/ur5_with_standard_digitac.urdf](tactile_gym/assets/robot_assets/ur5/digitac/ur5_with_standard_digitac.urdf)
- [tactile_gym/rl_envs/nonprehensile_manipulation/object_push/rest_poses.py](tactile_gym/rl_envs/nonprehensile_manipulation/object_push/rest_poses.py)

</details>



This page details the structural composition of robot-sensor assemblies within `tactile_gym`. The framework uses a modular URDF (Unified Robot Description Format) approach to attach various tactile sensors (TacTip, DIGIT, DIGITAC) to multiple robotic platforms (UR5, MG400, Franka Panda, Kuka iiwa) in diverse configurations.

## Kinematic Chain Overview

Every robot-sensor assembly follows a standardized kinematic chain that extends the base robot's end-effector link to a designated Tool Center Point (TCP). This chain ensures that control commands and coordinate transformations remain consistent regardless of the specific sensor or adapter geometry used.

The general structure is:
`ee_link` (Robot End Effector) → `sensor_adapter` (Mounting Geometry) → `sensor_body` → `tcp_link` (Operational Point).

### Standard Link Naming Conventions
To maintain compatibility across the RL environment, the following link and joint names are typically used in the URDFs:
*   **ee_joint**: Fixed joint connecting the last robot link to the sensor assembly [tactile_gym/assets/robot_assets/ur5/digitac/ur5_with_standard_digitac.urdf:5660-5660]().
*   **tcp_joint**: Fixed joint defining the operational tip of the sensor, used for coordinate frames in the RL tasks [tactile_gym/rl_envs/nonprehensile_manipulation/object_push/rest_poses.py:19-19]().
*   **sensor_tip**: The physical point of contact, often associated with the `tcp_link`.

### Assembly Kinematics Diagram
The following diagram illustrates the relationship between robot links and sensor components.

Title: Robot-Sensor Kinematic Chain
```mermaid
graph TD
    subgraph "Robot Arm Structure"
        A["base_link"] --> B["..."]
        B --> C["wrist_3_link / panda_link8"]
    end

    subgraph "Sensor Assembly"
        C -- "ee_joint (fixed)" --> D["sensor_adapter_link"]
        D -- "adapter_to_body (fixed)" --> E["sensor_body_link"]
        E -- "body_to_tip (fixed)" --> F["tcp_link"]
    end

    style F stroke-width:4px
```
Sources: [tactile_gym/assets/robot_assets/ur5/digitac/ur5_with_standard_digitac.urdf:213-220](), [tactile_gym/rl_envs/nonprehensile_manipulation/object_push/rest_poses.py:15-19]()

## Sensor Attachment Configurations

The codebase supports four primary attachment configurations, which are reflected in the URDF file naming and the `rest_poses.py` configurations.

| Configuration | Description | Typical Use Case |
| :--- | :--- | :--- |
| **Standard** | Sensor is aligned axially with the final robot link. | Direct pressing, surface following. |
| **Right Angle** | Sensor is mounted at 90° to the end effector axis. | Lateral pushing, edge following with specific arm constraints. |
| **Forward** | Specific to MG400, mounts sensor extending forward. | Nonprehensile manipulation. |
| **Mini Right Angle** | Compact 90° mount for smaller workspaces. | MG400 specialized tasks. |

### Configuration Mapping in Code
The choice of configuration is determined by the `env_modes` dictionary passed during environment initialization [examples/demo_push_env.py:17-55]().

Title: Environment Configuration to URDF Mapping
```mermaid
graph LR
    subgraph "env_modes (Code Entity)"
        ARM["arm_type: 'ur5'"]
        SENS["tactile_sensor_name: 'tactip'"]
    end

    subgraph "URDF Assets (File System)"
        U1["ur5_with_standard_tactip.urdf"]
        U2["ur5_with_right_angle_tactip.urdf"]
    end

    ARM & SENS -->|Selection Logic| U1
    ARM & SENS -->|Selection Logic| U2
```
Sources: [examples/demo_push_env.py:26-33](), [tactile_gym/assets/robot_assets/ur5/digitac/ur5_with_standard_digitac.urdf:3-3]()

## Mesh and Inertial Properties

### Visual vs. Collision Meshes
URDFs differentiate between visual meshes (high detail `.obj` or `.STL`) and collision meshes (simplified `.stl` or primitive shapes).
*   **Visual**: Used for GUI rendering and `get_visual_obs()` [tactile_gym/assets/robot_assets/ur5/digitac/ur5_with_standard_digitac.urdf:55-60]().
*   **Collision**: Used by the PyBullet physics engine to calculate contacts. In many `tactile_gym` assets, the collision mesh is identical to or a simplified version of the visual mesh to ensure accurate tactile simulation [tactile_gym/assets/robot_assets/ur5/digitac/ur5_with_standard_digitac.urdf:61-65]().

### Inertial Definitions
For the sensors, inertial values are often simplified or set to zero if the sensor mass is negligible compared to the arm. However, the robot links contain precise mass and inertia tensors to support gravity compensation and realistic dynamics [tactile_gym/assets/robot_assets/ur5/digitac/ur5_with_standard_digitac.urdf:66-70]().

## Rest Pose Management

Because adding a sensor assembly changes the kinematic limits and the "neutral" position of the robot, the system maintains a `rest_poses_dict`. This dictionary maps the combination of **Robot Arm × Sensor × Configuration** to a specific joint vector.

### Example: UR5 with DIGITAC (Right Angle)
The rest pose defines the state of all 12+ joints (including fixed joints represented in the URDF) to ensure the robot starts in a valid configuration for the task [tactile_gym/rl_envs/nonprehensile_manipulation/object_push/rest_poses.py:41-60]().

```python
# From tactile_gym/rl_envs/nonprehensile_manipulation/object_push/rest_poses.py
"ur5": {
    "digitac": {
        "right_angle": np.array([
            0.00, # world_joint
            -0.2457, # base_joint
            -2.1420, # shoulder_joint
            # ... additional joints ...
            0.00 # tcp_joint
        ])
    }
}
```
Sources: [tactile_gym/rl_envs/nonprehensile_manipulation/object_push/rest_poses.py:41-60]()

## Implementation Details across Arms

### MG400 Parallel Linkage
The MG400 URDFs are unique as they include mimic joints to simulate the parallel linkage mechanism. Joints `j2_2`, `j3_2`, and `j4_2` are constrained relative to the primary actuators [tactile_gym/rl_envs/nonprehensile_manipulation/object_push/rest_poses.py:75-77]().

### Franka Panda and Kuka iiwa
These arms utilize a 7-DOF chain. The sensor is attached to `panda_link8` or `lbr_iiwa_link_7` respectively. The URDFs for these arms often include safety controller parameters like `soft_lower_limit` and `soft_upper_limit` [tactile_gym/assets/robot_assets/franka_panda/digitac/franka_panda_with_standard_digitac.urdf:66-66]().

Sources:
*   [tactile_gym/assets/robot_assets/ur5/digitac/ur5_with_standard_digitac.urdf:1-220]()
*   [tactile_gym/assets/robot_assets/mg400/digitac/mg400_with_right_angle_digitac.urdf:1-202]()
*   [tactile_gym/assets/robot_assets/franka_panda/digitac/franka_panda_with_standard_digitac.urdf:1-231]()
*   [tactile_gym/assets/robot_assets/kuka_iiwa/digit/kuka_iiwa_with_standard_digit.urdf:1-178]()
*   [tactile_gym/rl_envs/nonprehensile_manipulation/object_push/rest_poses.py:1-142]()
*   [examples/demo_push_env.py:17-55]()

---

# Page: Simulation Assets: Environment Objects and Edge Stimuli

# Simulation Assets: Environment Objects and Edge Stimuli

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tactile_gym/assets/rl_env_assets/exploration/edge_follow/edge_stimuli/ball/ball.urdf](tactile_gym/assets/rl_env_assets/exploration/edge_follow/edge_stimuli/ball/ball.urdf)
- [tactile_gym/assets/rl_env_assets/exploration/edge_follow/edge_stimuli/circle/circle.urdf](tactile_gym/assets/rl_env_assets/exploration/edge_follow/edge_stimuli/circle/circle.urdf)
- [tactile_gym/assets/rl_env_assets/exploration/edge_follow/edge_stimuli/clover/clover.blend](tactile_gym/assets/rl_env_assets/exploration/edge_follow/edge_stimuli/clover/clover.blend)
- [tactile_gym/assets/rl_env_assets/exploration/edge_follow/edge_stimuli/clover/clover.blend1](tactile_gym/assets/rl_env_assets/exploration/edge_follow/edge_stimuli/clover/clover.blend1)
- [tactile_gym/assets/rl_env_assets/exploration/edge_follow/edge_stimuli/clover/clover.mtl](tactile_gym/assets/rl_env_assets/exploration/edge_follow/edge_stimuli/clover/clover.mtl)
- [tactile_gym/assets/rl_env_assets/exploration/edge_follow/edge_stimuli/clover/clover.obj](tactile_gym/assets/rl_env_assets/exploration/edge_follow/edge_stimuli/clover/clover.obj)
- [tactile_gym/assets/rl_env_assets/exploration/edge_follow/edge_stimuli/clover/clover.urdf](tactile_gym/assets/rl_env_assets/exploration/edge_follow/edge_stimuli/clover/clover.urdf)
- [tactile_gym/assets/rl_env_assets/exploration/edge_follow/edge_stimuli/foil/foil.blend](tactile_gym/assets/rl_env_assets/exploration/edge_follow/edge_stimuli/foil/foil.blend)
- [tactile_gym/assets/rl_env_assets/exploration/edge_follow/edge_stimuli/foil/foil.blend1](tactile_gym/assets/rl_env_assets/exploration/edge_follow/edge_stimuli/foil/foil.blend1)
- [tactile_gym/assets/rl_env_assets/exploration/edge_follow/edge_stimuli/foil/foil.mtl](tactile_gym/assets/rl_env_assets/exploration/edge_follow/edge_stimuli/foil/foil.mtl)
- [tactile_gym/assets/rl_env_assets/exploration/edge_follow/edge_stimuli/long_edge_flat/long_edge.blend](tactile_gym/assets/rl_env_assets/exploration/edge_follow/edge_stimuli/long_edge_flat/long_edge.blend)
- [tactile_gym/assets/rl_env_assets/exploration/edge_follow/edge_stimuli/long_edge_flat/long_edge.blend1](tactile_gym/assets/rl_env_assets/exploration/edge_follow/edge_stimuli/long_edge_flat/long_edge.blend1)
- [tactile_gym/assets/rl_env_assets/exploration/edge_follow/edge_stimuli/long_edge_flat/long_edge.obj](tactile_gym/assets/rl_env_assets/exploration/edge_follow/edge_stimuli/long_edge_flat/long_edge.obj)
- [tactile_gym/assets/rl_env_assets/exploration/edge_follow/edge_stimuli/long_edge_flat/short_edge.urdf](tactile_gym/assets/rl_env_assets/exploration/edge_follow/edge_stimuli/long_edge_flat/short_edge.urdf)
- [tactile_gym/assets/rl_env_assets/exploration/edge_follow/edge_stimuli/saddle/saddle.urdf](tactile_gym/assets/rl_env_assets/exploration/edge_follow/edge_stimuli/saddle/saddle.urdf)
- [tactile_gym/assets/rl_env_assets/exploration/edge_follow/edge_stimuli/square/square.urdf](tactile_gym/assets/rl_env_assets/exploration/edge_follow/edge_stimuli/square/square.urdf)
- [tactile_gym/assets/rl_env_assets/nonprehensile_manipulation/object_push/cube/cube.urdf](tactile_gym/assets/rl_env_assets/nonprehensile_manipulation/object_push/cube/cube.urdf)
- [tactile_gym/assets/rl_env_assets/nonprehensile_manipulation/object_push/doraemon_bowl/collision.obj](tactile_gym/assets/rl_env_assets/nonprehensile_manipulation/object_push/doraemon_bowl/collision.obj)
- [tactile_gym/assets/rl_env_assets/nonprehensile_manipulation/object_push/doraemon_bowl/model.urdf](tactile_gym/assets/rl_env_assets/nonprehensile_manipulation/object_push/doraemon_bowl/model.urdf)
- [tactile_gym/assets/rl_env_assets/nonprehensile_manipulation/object_push/doraemon_bowl/textured.obj](tactile_gym/assets/rl_env_assets/nonprehensile_manipulation/object_push/doraemon_bowl/textured.obj)
- [tactile_gym/assets/rl_env_assets/nonprehensile_manipulation/object_push/doraemon_bowl/textured.obj.mtl](tactile_gym/assets/rl_env_assets/nonprehensile_manipulation/object_push/doraemon_bowl/textured.obj.mtl)
- [tactile_gym/assets/rl_env_assets/nonprehensile_manipulation/object_push/doraemon_bowl/textured_map.jpg](tactile_gym/assets/rl_env_assets/nonprehensile_manipulation/object_push/doraemon_bowl/textured_map.jpg)
- [tactile_gym/assets/rl_env_assets/nonprehensile_manipulation/object_push/doraemon_bowl/visual.ply](tactile_gym/assets/rl_env_assets/nonprehensile_manipulation/object_push/doraemon_bowl/visual.ply)
- [tactile_gym/assets/rl_env_assets/nonprehensile_manipulation/object_push/green_cup/collision.obj](tactile_gym/assets/rl_env_assets/nonprehensile_manipulation/object_push/green_cup/collision.obj)
- [tactile_gym/assets/rl_env_assets/nonprehensile_manipulation/object_push/green_cup/model.urdf](tactile_gym/assets/rl_env_assets/nonprehensile_manipulation/object_push/green_cup/model.urdf)
- [tactile_gym/assets/robot_assets/mg400/meshes/base_link.STL](tactile_gym/assets/robot_assets/mg400/meshes/base_link.STL)

</details>



This page details the asset library used within `tactile_gym` for constructing simulation environments. These assets include static environmental components (tables, trays), stimuli for exploration tasks (geometric edges), and manipulatable objects for nonprehensile tasks.

## Asset Loading Mechanism

Assets are managed through a centralized path registration system. The simulation environment uses `pybullet.setAdditionalSearchPath()` and internal helpers to resolve URDF, OBJ, and STL file locations.

### Key Loading Pattern
The environments typically load assets by specifying relative paths within the `tactile_gym/assets/` directory. For example, the `ObjectPushEnv` loads objects from `rl_env_assets/nonprehensile_manipulation/object_push/` based on the configuration provided in the environment parameters.

## Shared Environment Assets

Shared assets provide the structural foundation for most RL tasks. These are located in `tactile_gym/assets/shared_assets/`.

| Asset | Description | File Reference |
| :--- | :--- | :--- |
| **Plane** | The ground plane for the simulation. | `shared_assets/plane.urdf` |
| **Table** | The primary workspace surface for robot arms. | `shared_assets/table/table.urdf` |
| **Tray** | Used in manipulation tasks to constrain object movement. | `shared_assets/tray/tray.urdf` |
| **Goal Indicators** | Visual markers (often small spheres or discs) used to represent target positions. | `shared_assets/goal_indicator.urdf` |

## Edge Stimuli (Exploration Assets)

These assets are specifically designed for the `EdgeFollow` and `SurfaceFollow` task families. They provide varied geometric features for the tactile sensor to traverse.

### Geometric Edge Stimuli
Located in `tactile_gym/assets/rl_env_assets/exploration/edge_follow/edge_stimuli/`.

*   **long_edge_flat**: A basic rectangular prism used for linear edge following. [tactile_gym/assets/rl_env_assets/exploration/edge_follow/edge_stimuli/long_edge_flat/long_edge.obj:1-41]()
*   **long_edge_sharp**: A variation with a reduced fillet radius to test sensor sensitivity to sharp transitions.
*   **saddle**: A hyperbolic paraboloid surface for complex curvature following.
*   **square / circle / clover**: Closed-loop geometric shapes mounted on base plates. [tactile_gym/assets/rl_env_assets/exploration/edge_follow/edge_stimuli/clover/clover.urdf:1-66]()
*   **foil**: A thin, complex curved surface resembling an airfoil. [tactile_gym/assets/rl_env_assets/exploration/edge_follow/edge_stimuli/foil/foil.mtl:1-11]()
*   **ball**: A spherical stimulus for surface normal estimation.

### Stimulus Structure Diagram
The following diagram shows the relationship between the URDF definitions and the physical mesh files for a complex stimulus like the `clover`.

**Stimulus Entity Mapping**
```mermaid
graph TD
    subgraph "Code Entity Space (URDF/OBJ)"
        URDF["clover.urdf"]
        BASE_LINK["Link: base (Box)"]
        CLOVER_LINK["Link: clover (Mesh)"]
        JOINT["Joint: base_joint (Fixed)"]
        OBJ["clover.obj (Vertices/Faces)"]
        MTL["clover.mtl (Material)"]
    end

    subgraph "Natural Language Space"
        S1["Base Plate"]
        S2["Tactile Feature"]
        S3["Geometry Definition"]
    end

    URDF --> BASE_LINK
    URDF --> CLOVER_LINK
    URDF --> JOINT
    CLOVER_LINK -- "references" --> OBJ
    OBJ -- "uses" --> MTL
    
    BASE_LINK -.-> S1
    CLOVER_LINK -.-> S2
    OBJ -.-> S3
```
**Sources:** [tactile_gym/assets/rl_env_assets/exploration/edge_follow/edge_stimuli/clover/clover.urdf:4-63](), [tactile_gym/assets/rl_env_assets/exploration/edge_follow/edge_stimuli/clover/clover.obj:1-10]()

## Manipulation Objects (Object Push Assets)

These assets are used in the `ObjectPushEnv` and other nonprehensile manipulation tasks. They vary in mass, friction, and geometric complexity.

### Object Library
Located in `tactile_gym/assets/rl_env_assets/nonprehensile_manipulation/object_push/`.

| Object | Characteristics | Implementation Detail |
| :--- | :--- | :--- |
| **Cube** | Simple geometry, stable sliding. | Mass: 0.491kg, Friction: 1.0 [tactile_gym/assets/rl_env_assets/nonprehensile_manipulation/object_push/cube/cube.urdf:6-10]() |
| **Doraemon Bowl** | Hemispherical, prone to rocking/rolling. | Uses `collision.obj` and `textured.obj` [tactile_gym/assets/rl_env_assets/nonprehensile_manipulation/object_push/doraemon_bowl/model.urdf:1-20]() |
| **Green Cup** | Cylindrical with a handle (asymmetric). | `collision.obj` mesh [tactile_gym/assets/rl_env_assets/nonprehensile_manipulation/object_push/green_cup/model.urdf:1-15]() |
| **Lipton Tea** | Rectangular box, light weight. | `lipton_tea_box.urdf` |
| **Pink Tea Box** | Rectangular box, different dimensions. | `pink_tea_box.urdf` |

### Manipulation Object Data Flow
This diagram illustrates how a physical object is represented in the simulation for a task like `ObjectPush`.

**Manipulation Object Representation**
```mermaid
graph LR
    subgraph "PyBullet Engine"
        PB_BODY["p.loadURDF()"]
        PB_CONTACT["Lateral Friction"]
        PB_INERTIA["Mass/Inertia Tensor"]
    end

    subgraph "Asset Files"
        URDF_FILE["cube.urdf"]
        VIS_BOX["visual/geometry/box"]
        COL_BOX["collision/geometry/box"]
    end

    URDF_FILE -- "defines" --> VIS_BOX
    URDF_FILE -- "defines" --> COL_BOX
    URDF_FILE -- "loads into" --> PB_BODY
    
    PB_BODY -- "Physics Props" --> PB_CONTACT
    PB_BODY -- "Physics Props" --> PB_INERTIA
```
**Sources:** [tactile_gym/assets/rl_env_assets/nonprehensile_manipulation/object_push/cube/cube.urdf:3-28]()

## Technical Implementation Details

### Inertial Properties
Most assets define explicit inertial properties to ensure realistic physics interactions. For example, the `cube.urdf` defines an inertia tensor where `ixx`, `iyy`, and `izz` are set to 1.0 with a mass of 0.491. [tactile_gym/assets/rl_env_assets/nonprehensile_manipulation/object_push/cube/cube.urdf:8-12]()

### Contact Parameters
To enable stable tactile interactions, contact parameters are tuned in the URDFs:
*   `<lateral_friction>`: Usually set to 1.0 for stimuli and objects to prevent excessive slipping during initial contact. [tactile_gym/assets/rl_env_assets/exploration/edge_follow/edge_stimuli/long_edge_flat/short_edge.urdf:7-7]()
*   `<friction_anchor>`: Often included to improve the stability of the friction cone calculation in PyBullet. [tactile_gym/assets/rl_env_assets/exploration/edge_follow/edge_stimuli/long_edge_flat/short_edge.urdf:6-6]()

### Mesh Scaling
Some assets reuse the same `.obj` file but apply different scales within the URDF. The `short_edge.urdf` reuses `long_edge.obj` but scales it by `0.6` on the X-axis. [tactile_gym/assets/rl_env_assets/exploration/edge_follow/edge_stimuli/long_edge_flat/short_edge.urdf:17-17]()

**Sources:**
*   `tactile_gym/assets/rl_env_assets/nonprehensile_manipulation/object_push/cube/cube.urdf`
*   `tactile_gym/assets/rl_env_assets/exploration/edge_follow/edge_stimuli/long_edge_flat/short_edge.urdf`
*   `tactile_gym/assets/rl_env_assets/exploration/edge_follow/edge_stimuli/clover/clover.urdf`
*   `tactile_gym/assets/rl_env_assets/exploration/edge_follow/edge_stimuli/clover/clover.obj`

---

# Page: Training and Evaluation Pipeline

# Training and Evaluation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tactile_gym/rl_envs/base_tactile_env.py](tactile_gym/rl_envs/base_tactile_env.py)
- [tactile_gym/rl_envs/nonprehensile_manipulation/base_object_env.py](tactile_gym/rl_envs/nonprehensile_manipulation/base_object_env.py)
- [tactile_gym/sb3_helpers/eval_agent_utils.py](tactile_gym/sb3_helpers/eval_agent_utils.py)
- [tactile_gym/sb3_helpers/train_agent.py](tactile_gym/sb3_helpers/train_agent.py)

</details>



The **Tactile-Gym 2.0** training system is built upon **Stable-Baselines3 (SB3)** and **SB3-contrib**, providing a standardized pipeline for training, retraining, and evaluating Reinforcement Learning agents across diverse tactile tasks. The system is designed to handle multi-modal observations (tactile images, visual images, and state vectors) through custom neural network architectures and vectorized environments.

### System Overview

The pipeline is orchestrated by `train_agent.py`, which integrates environment creation, hyperparameter loading, and callback management. The diagram below illustrates the relationship between the primary code entities.

#### Training Orchestration Flow
```mermaid
graph TD
    subgraph "CLI / Entry Point"
        TA["train_agent.py"]
    end

    subgraph "Configuration"
        P["params/ (e.g., edge_follow_params.py)"]
        IP["import_parameters()"]
    end

    subgraph "Environment Factory"
        RU["rl_utils.py"]
        MTE["make_training_envs()"]
        MEE["make_eval_env()"]
    end

    subgraph "Stable-Baselines3 Core"
        PPO["PPO / SAC / RAD_PPO"]
        CB["EvalCallback / FullPlottingCallback"]
    end

    TA --> IP
    IP --> P
    TA --> MTE
    TA --> MEE
    MTE --> RU
    MEE --> RU
    TA --> PPO
    PPO --> CB
    PPO -->|"model.learn()"| TA
```
**Sources:** [tactile_gym/sb3_helpers/train_agent.py:7-26](), [tactile_gym/sb3_helpers/train_agent.py:70-137]()

---

### Training Agents with Stable-Baselines3
The primary entry point for training is the `train_agent()` function in `train_agent.py`. It initializes the save directory structure, exports parameters to JSON for reproducibility, and sets up parallelized environments using `SubprocVecEnv`. The system also supports **RAD (Reinforcement Learning with Augmented Data)** via `RAD_PPO` and `RAD_SAC` to improve sim-to-real transfer through image augmentations.

For details on training logic, directory structures, and sim-to-real retraining, see [Training Agents with Stable-Baselines3](#5.1).

**Sources:** [tactile_gym/sb3_helpers/train_agent.py:70-93](), [tactile_gym/sb3_helpers/train_agent.py:121-130]()

---

### Hyperparameter Configuration Files
Each task (e.g., `edge_follow`, `object_push`) has a dedicated parameters file. These files define two critical dictionaries:
1.  **`rl_params`**: High-level training settings like `total_timesteps`, `n_envs`, `eval_freq`, and the `observation_mode`.
2.  **`algo_params`**: Algorithm-specific hyperparameters passed directly to SB3 (e.g., `learning_rate`, `batch_size`, `n_steps`).

For details on per-task configurations and RAD augmentation settings, see [Hyperparameter Configuration Files](#5.2).

**Sources:** [tactile_gym/sb3_helpers/train_agent.py:14](), [tactile_gym/sb3_helpers/train_agent.py:90-91]()

---

### Neural Network Architecture
Tactile-Gym uses a specialized feature extractor, `CustomCombinedExtractor`, to process multi-modal inputs. It branches the observation dictionary:
*   **CNN Branch**: Uses `NatureCNN` or `ImpalaCNN` to process tactile and visual images.
*   **MLP Branch**: Processes "extended features" (state vectors like TCP position or object velocity).

The features are concatenated before being passed to the policy and value networks.

#### Data Flow in CustomCombinedExtractor
```mermaid
graph LR
    subgraph "Observation Dictionary"
        T["'tactile' (Image)"]
        V["'visual' (Image)"]
        EF["'extended_feature' (Vector)"]
    end

    subgraph "CustomCombinedExtractor"
        CNN_T["ImpalaCNN / NatureCNN"]
        CNN_V["ImpalaCNN / NatureCNN"]
        MLP["Flatten / Linear"]
        CONCAT["torch.cat()"]
    end

    T --> CNN_T
    V --> CNN_V
    EF --> MLP
    CNN_T --> CONCAT
    CNN_V --> CONCAT
    MLP --> CONCAT
    CONCAT -->|"Latent Features"| Policy["SB3 Policy Network"]
```
For details on the CNN implementations and wiring via `policy_kwargs`, see [Neural Network Architecture: CustomCombinedExtractor](#5.3).

**Sources:** [tactile_gym/sb3_helpers/custom/custom_torch_layers.py](), [tactile_gym/sb3_helpers/train_agent.py:32]()

---

### Evaluation, Callbacks, and Plotting
The pipeline includes automated evaluation during and after training:
*   **`EvalCallback`**: Periodically runs the agent in a separate `make_eval_env` to track the "best" model based on mean reward.
*   **`FullPlottingCallback`**: Generates real-time training curves (reward, success rate, episode length).
*   **`final_evaluation()`**: Executed post-training to record `.mp4` videos of the agent's performance using OpenCV.

For details on evaluation utilities and plotting tools, see [Evaluation, Callbacks, and Plotting](#5.4).

**Sources:** [tactile_gym/sb3_helpers/eval_agent_utils.py:13-77](), [tactile_gym/sb3_helpers/train_agent.py:106-119]()

---

# Page: Training Agents with Stable-Baselines3

# Training Agents with Stable-Baselines3

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/demo_surf_vert_env.py](examples/demo_surf_vert_env.py)
- [examples/demo_trained_agents.py](examples/demo_trained_agents.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tactile_gym/rl_envs/base_tactile_env.py](tactile_gym/rl_envs/base_tactile_env.py)
- [tactile_gym/sb3_helpers/train_agent.py](tactile_gym/sb3_helpers/train_agent.py)

</details>



This page details the reinforcement learning (RL) training pipeline implemented in `tactile_gym`. The system leverages **Stable-Baselines3 (SB3)** and its contributed extensions (SB3-Contrib) to train agents across various tactile manipulation and exploration tasks. It covers the orchestration of training runs, environment vectorization, and the specialized sim-to-real transfer workflow.

## Training Orchestration

The primary entry point for training is `train_agent.py`. This script manages the lifecycle of an RL experiment, including directory creation, parameter serialization, environment instantiation, and callback integration.

### `train_agent()`
The `train_agent()` function handles the standard training workflow [tactile_gym/sb3_helpers/train_agent.py:70-76](). It performs the following steps:
1.  **Directory Management**: Creates a timestamped directory structure under `saved_models/` organized by environment name, algorithm, seed, and observation mode [tactile_gym/sb3_helpers/train_agent.py:79-87]().
2.  **Parameter Logging**: Saves `rl_params` and `algo_params` as JSON files for reproducibility [tactile_gym/sb3_helpers/train_agent.py:90-91]().
3.  **Environment Creation**: Calls `make_training_envs()` and `make_eval_env()` to set up vectorized training and evaluation instances [tactile_gym/sb3_helpers/train_agent.py:96-103]().
4.  **Model Initialization**: Supports `PPO`, `SAC`, and their RAD (Reinforcement Learning with Augmented Data) variants `RAD_PPO` and `RAD_SAC` [tactile_gym/sb3_helpers/train_agent.py:121-130]().
5.  **Learning Loop**: Executes `model.learn()` with a suite of callbacks, including `EvalCallback` for periodic evaluation and `FullPlottingCallback` for real-time performance tracking [tactile_gym/sb3_helpers/train_agent.py:133-137]().

### `retrain_agent()` and Sim-to-Real Workflow
The `retrain_agent()` function is specifically designed for fine-tuning or sim-to-real transfer [tactile_gym/sb3_helpers/train_agent.py:158-163](). It is triggered via the `--if_retrain` command-line argument. This workflow allows loading a pre-trained model and continuing training in a new environment configuration (e.g., with different noise parameters or physical properties) while saving results in a dedicated `retrain_models/` directory [tactile_gym/sb3_helpers/train_agent.py:167-172]().

**Sources:** [tactile_gym/sb3_helpers/train_agent.py:70-206]()

## Environment Vectorization and Wrappers

The `rl_utils.py` module provides helper functions to prepare Gym environments for SB3, focusing on parallelism and observation preprocessing.

### Vectorization with `SubprocVecEnv`
To accelerate training, `make_training_envs()` uses `SubprocVecEnv` to run multiple environment instances in parallel across CPU cores [tactile_gym/sb3_helpers/rl_utils.py](). The number of environments is controlled by the `n_envs` parameter in the task's RL configuration.

### Observation Wrappers
Tactile-Gym uses specific wrappers to ensure observations are in the format expected by SB3's neural network extractors:
*   **`VecTransposeImage`**: Reorders image dimensions from `(H, W, C)` to `(C, H, W)` for PyTorch compatibility.
*   **`VecFrameStack`**: Stacks sequential observations (controlled by `n_stack`) to provide the agent with temporal context, which is critical for tasks involving velocity or dynamic contact [tactile_gym/sb3_helpers/train_agent.py]().

### Data Flow Diagram: Training Pipeline
The following diagram illustrates the flow from configuration to the SB3 training loop.

```mermaid
graph TD
    subgraph "Configuration Space"
        PARAMS["import_parameters()"]
        RL_P["rl_params"]
        ALGO_P["algo_params"]
    end

    subgraph "Environment Factory (rl_utils.py)"
        MTE["make_training_envs()"]
        SUB["SubprocVecEnv (Parallel Envs)"]
        VTI["VecTransposeImage"]
        VFS["VecFrameStack"]
    end

    subgraph "Stable-Baselines3 Model"
        PPO["PPO / SAC / RAD"]
        CE["CustomCombinedExtractor"]
        LEARN["model.learn()"]
    end

    PARAMS --> RL_P
    PARAMS --> ALGO_P
    RL_P --> MTE
    MTE --> SUB
    SUB --> VTI
    VTI --> VFS
    VFS --> PPO
    ALGO_P --> PPO
    PPO --> LEARN
    LEARN --> EVAL["EvalCallback"]
    LEARN --> PLOT["FullPlottingCallback"]
```
**Sources:** [tactile_gym/sb3_helpers/train_agent.py:96-137](), [tactile_gym/sb3_helpers/rl_utils.py]()

## Directory Structure and Model Saving

Training results are strictly organized to facilitate evaluation and retraining.

| Directory Level | Purpose |
| :--- | :--- |
| `saved_models/` | Root directory for all training runs [tactile_gym/sb3_helpers/train_agent.py:81](). |
| `[env_name]/[timestamp]/` | Groups runs by task and time of execution [tactile_gym/sb3_helpers/train_agent.py:82](). |
| `[algo]/s[seed]_[obs_mode]/` | Final leaf directory containing specific experiment artifacts [tactile_gym/sb3_helpers/train_agent.py:82-84](). |
| `trained_models/` | Sub-folder containing `best_model.zip` (from `EvalCallback`) and `final_model.zip` [tactile_gym/sb3_helpers/train_agent.py:108, 140](). |
| `rl_params.json` | Serialized RL configuration for reproducibility [tactile_gym/sb3_helpers/train_agent.py:90](). |

**Sources:** [tactile_gym/sb3_helpers/train_agent.py:78-94]()

## Training Logic and Code Entities

The following diagram maps the high-level training logic to the specific code entities responsible for each phase.

```mermaid
graph LR
    subgraph "Script: train_agent.py"
        TA["train_agent()"]
        RA["retrain_agent()"]
        PBM["ProgressBarManager"]
    end

    subgraph "Module: rl_utils.py"
        MTE_FUNC["make_training_envs()"]
        MEE_FUNC["make_eval_env()"]
    end

    subgraph "Module: custom_callbacks.py"
        FPC["FullPlottingCallback"]
    end

    subgraph "Module: eval_agent_utils.py"
        FE["final_evaluation()"]
    end

    TA --> MTE_FUNC
    TA --> MEE_FUNC
    TA --> FPC
    TA --> PBM
    TA --> FE
    RA --> TA
```

### Key Training Components
*   **`ProgressBarManager`**: A context manager used to display training progress in the console [tactile_gym/sb3_helpers/train_agent.py:133]().
*   **`EvalCallback`**: Periodically runs the agent in `eval_env` to track performance on non-training seeds and saves the "best" model based on mean reward [tactile_gym/sb3_helpers/train_agent.py:106-115]().
*   **`final_evaluation()`**: After `model.learn()` completes, this function is called to run a final 10-episode benchmark and generate a video of the agent's performance [tactile_gym/sb3_helpers/train_agent.py:145-155]().

**Sources:** [tactile_gym/sb3_helpers/train_agent.py:106-155](), [tactile_gym/sb3_helpers/custom/custom_callbacks.py:23-26]()

---

# Page: Hyperparameter Configuration Files

# Hyperparameter Configuration Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/readme_images/tactile_gym_hierarchy.png](docs/readme_images/tactile_gym_hierarchy.png)
- [tactile_gym/rl_envs/exploration/edge_follow/rest_poses.py](tactile_gym/rl_envs/exploration/edge_follow/rest_poses.py)
- [tactile_gym/rl_envs/nonprehensile_manipulation/object_push/object_push_env.py](tactile_gym/rl_envs/nonprehensile_manipulation/object_push/object_push_env.py)
- [tactile_gym/robots/arms/mg400/mg400.py](tactile_gym/robots/arms/mg400/mg400.py)
- [tactile_gym/sb3_helpers/custom/custom_torch_layers.py](tactile_gym/sb3_helpers/custom/custom_torch_layers.py)
- [tactile_gym/sb3_helpers/params/edge_follow_params.py](tactile_gym/sb3_helpers/params/edge_follow_params.py)
- [tactile_gym/sb3_helpers/params/object_balance_params.py](tactile_gym/sb3_helpers/params/object_balance_params.py)
- [tactile_gym/sb3_helpers/params/object_push_params.py](tactile_gym/sb3_helpers/params/object_push_params.py)
- [tactile_gym/sb3_helpers/params/object_roll_params.py](tactile_gym/sb3_helpers/params/object_roll_params.py)
- [tactile_gym/sb3_helpers/params/surface_follow_auto_params.py](tactile_gym/sb3_helpers/params/surface_follow_auto_params.py)
- [tactile_gym/sb3_helpers/params/surface_follow_goal_params.py](tactile_gym/sb3_helpers/params/surface_follow_goal_params.py)
- [tactile_gym/sb3_helpers/params/surface_follow_vert_params.py](tactile_gym/sb3_helpers/params/surface_follow_vert_params.py)
- [tactile_gym/sensors/tactile_sensor.py](tactile_gym/sensors/tactile_sensor.py)

</details>



Hyperparameter configuration files in `tactile_gym` define the environment settings, reinforcement learning (RL) algorithm parameters, and neural network architectures for each specific task. These files serve as the central source of truth for training experiments, allowing users to toggle between observation modes (e.g., tactile vs. oracle), control modes, and hardware configurations without modifying the core environment logic.

## Configuration Structure

Each task-specific parameter file (e.g., `edge_follow_params.py`, `object_push_params.py`) follows a standardized structure composed of three primary dictionaries: `rl_params_[algo]`, `[algo]_params`, and an optional `augmentations` sequence.

### 1. General RL Parameters (`rl_params_ppo` / `rl_params_sac`)
This dictionary contains high-level experiment settings and the `env_modes` sub-dictionary which is passed directly to the Gym environment constructor.

*   **`env_name`**: The registered Gym ID (e.g., `edge_follow-v0` [tactile_gym/sb3_helpers/params/edge_follow_params.py:15]()).
*   **`n_envs`**: Number of parallel environments used for collection. PPO typically uses 8-10 for stability [tactile_gym/sb3_helpers/params/edge_follow_params.py:51](), while SAC is often set to 1 [tactile_gym/sb3_helpers/params/edge_follow_params.py:122]().
*   **`n_stack`**: Number of consecutive observations to stack as input to the policy [tactile_gym/sb3_helpers/params/edge_follow_params.py:48]().
*   **`env_modes`**: A nested dictionary defining:
    *   `arm_type`: Which robot to load (e.g., `ur5`, `mg400`) [tactile_gym/sb3_helpers/params/edge_follow_params.py:23]().
    *   `tactile_sensor_name`: Choice of sensor simulation (e.g., `tactip`, `digit`, `digitac`) [tactile_gym/sb3_helpers/params/edge_follow_params.py:26]().
    *   `observation_mode`: Sets the input stream (e.g., `tactile`, `oracle`, `visuotactile`) [tactile_gym/sb3_helpers/params/edge_follow_params.py:37]().
    *   `control_mode`: Typically `TCP_velocity_control` or `TCP_position_control` [tactile_gym/sb3_helpers/params/edge_follow_params.py:29]().

### 2. Algorithm-Specific Parameters (`ppo_params` / `sac_params`)
These dictionaries map directly to the keyword arguments of the Stable-Baselines3 algorithm classes.

*   **`policy_kwargs`**: Configures the neural network architecture.
    *   `features_extractor_class`: Almost always set to `CustomCombinedExtractor` to handle multi-modal Dict observations [tactile_gym/sb3_helpers/params/edge_follow_params.py:58]().
    *   `features_extractor_kwargs`: Defines the `cnn_base` (e.g., `NatureCNN` or `ImpalaCNN`) and the architecture of the MLP branch for non-image features [tactile_gym/sb3_helpers/params/edge_follow_params.py:60-63]().
    *   `net_arch`: Defines the depth and width of the policy (`pi`) and value/Q-function (`vf`/`qf`) networks [tactile_gym/sb3_helpers/params/edge_follow_params.py:64]().
*   **Hyperparameters**: Standard RL constants such as `learning_rate`, `batch_size`, `gamma`, and `gae_lambda` [tactile_gym/sb3_helpers/params/edge_follow_params.py:69-74]().

### 3. Reinforcement Learning with Augmentations (RAD)
The `augmentations` variable uses `kornia` to apply differentiable computer vision transformations to tactile images during training to improve robustness and sim-to-real transfer.
*   **Implementation**: A `nn.Sequential` block, typically applying `RandomAffine` transformations [tactile_gym/sb3_helpers/params/edge_follow_params.py:7-9]().

---

## Configuration Data Flow

The following diagram illustrates how these Python dictionaries are consumed by the training pipeline to instantiate the RL agent and the simulation.

**Hyperparameter Distribution Diagram**
```mermaid
graph TD
    subgraph "Params File (e.g. edge_follow_params.py)"
        RL_P["rl_params_ppo"]
        PPO_P["ppo_params"]
        AUG["augmentations"]
    end

    subgraph "SB3 Helper Logic"
        RL_UTILS["rl_utils.py"]
        TRAIN["train_agent.py"]
    end

    RL_P -->|env_modes| ENV["EdgeFollowEnv"]
    RL_P -->|n_envs| VEC["SubprocVecEnv"]
    PPO_P -->|policy_kwargs| EXT["CustomCombinedExtractor"]
    AUG -->|RAD| WRAP["RAD Wrapper"]
    
    ENV -->|obs| VEC
    VEC -->|obs| WRAP
    WRAP -->|augmented obs| PPO["SB3 PPO Agent"]
```
**Sources:** [tactile_gym/sb3_helpers/params/edge_follow_params.py:12-83](), [tactile_gym/sb3_helpers/custom/custom_torch_layers.py:17-37]()

---

## Comparison: PPO vs. SAC Configurations

The repository provides configurations for both Proximal Policy Optimization (PPO) and Soft Actor-Critic (SAC). The primary differences lie in the memory management and network architectures.

| Feature | PPO Config (`ppo_params`) | SAC Config (`sac_params`) |
| :--- | :--- | :--- |
| **Network Architecture** | Shared extractor; separate `pi` and `vf` heads [tactile_gym/sb3_helpers/params/edge_follow_params.py:64]() | Shared extractor; separate `pi` and `qf` heads [tactile_gym/sb3_helpers/params/edge_follow_params.py:135]() |
| **Parallelism** | High (`n_envs: 10`) [tactile_gym/sb3_helpers/params/edge_follow_params.py:51]() | Low (`n_envs: 1`) [tactile_gym/sb3_helpers/params/edge_follow_params.py:122]() |
| **Buffer Type** | Rollout Buffer (On-policy) | Replay Buffer (Off-policy, `buffer_size: 1e5`) [tactile_gym/sb3_helpers/params/edge_follow_params.py:141]() |
| **Updates** | `n_epochs: 10` per rollout [tactile_gym/sb3_helpers/params/edge_follow_params.py:72]() | `gradient_steps: 1` per environment step [tactile_gym/sb3_helpers/params/edge_follow_params.py:147]() |

**Sources:** [tactile_gym/sb3_helpers/params/edge_follow_params.py:55-156]()

---

## Per-Task Configuration Details

### Exploration Tasks
*   **Edge Follow**: Focuses on `rand_height` noise modes to ensure the sensor can track edges at varying contact depths [tactile_gym/sb3_helpers/params/edge_follow_params.py:33]().
*   **Surface Follow**: Uses `movement_mode: xyzRxRy` for 5-DOF tracking and `simplex` noise to simulate irregular surface geometry [tactile_gym/sb3_helpers/params/surface_follow_auto_params.py:23, 37]().
*   **Goal-Based Follow**: Includes `observation_mode: tactile_and_feature` to provide the agent with the relative goal vector in addition to tactile images [tactile_gym/sb3_helpers/params/surface_follow_goal_params.py:42]().

### Manipulation Tasks
*   **Object Push**: Configured for `mg400` or `ur5`. Uses `traj_type: simplex` to generate random pushing paths for the agent to follow [tactile_gym/sb3_helpers/params/object_push_params.py:27, 43]().
*   **Object Balance**: Specifically uses `n_stack: 2` in PPO to provide temporal information required to estimate the velocity of the balancing object (e.g., a pole) [tactile_gym/sb3_helpers/params/object_balance_params.py:57]().
*   **Object Roll**: Uses `tactile_and_feature` to provide the agent with the current object orientation and the target orientation [tactile_gym/sb3_helpers/params/object_roll_params.py:37]().

---

## Policy and Feature Extraction Entity Mapping

The configuration files link the high-level task definitions to the specific neural network implementations in `custom_torch_layers.py`.

**Neural Network Entity Mapping**
```mermaid
classDiagram
    class PolicyParams {
        features_extractor_class: CustomCombinedExtractor
        features_extractor_kwargs: dict
        net_arch: list
    }
    class CustomCombinedExtractor {
        cnn_extractors: nn.ModuleDict
        mlp_extractor: nn.Sequential
        forward(observations)
    }
    class NatureCNN {
        cnn: nn.Sequential
    }
    class ImpalaCNN {
        cnn: nn.Sequential
        ImpalaResidual
    }

    PolicyParams ..> CustomCombinedExtractor : "instantiates"
    CustomCombinedExtractor *-- NatureCNN : "image branch"
    CustomCombinedExtractor *-- ImpalaCNN : "alternative image branch"
```

**Sources:** [tactile_gym/sb3_helpers/custom/custom_torch_layers.py:17-104](), [tactile_gym/sb3_helpers/params/edge_follow_params.py:57-66]()

### Key Classes
*   **`CustomCombinedExtractor`**: Defined in [tactile_gym/sb3_helpers/custom/custom_torch_layers.py:17](). It iterates through the Gym `Dict` observation space. If a subspace is an image, it applies the `cnn_base`. If it is a vector, it flattens it and optionally passes it through an MLP defined by `mlp_extractor_net_arch` [tactile_gym/sb3_helpers/custom/custom_torch_layers.py:46-73]().
*   **`ImpalaCNN`**: An alternative feature extractor [tactile_gym/sb3_helpers/custom/custom_torch_layers.py:107]() that uses residual blocks (`ImpalaResidual`) [tactile_gym/sb3_helpers/custom/custom_torch_layers.py:146](), often providing better performance in visually complex tasks compared to the standard `NatureCNN`.

**Sources:** [tactile_gym/sb3_helpers/custom/custom_torch_layers.py:17-162](), [tactile_gym/sb3_helpers/params/edge_follow_params.py:58-65]()

---

# Page: Neural Network Architecture: CustomCombinedExtractor

# Neural Network Architecture: CustomCombinedExtractor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tactile_gym/rl_envs/exploration/edge_follow/rest_poses.py](tactile_gym/rl_envs/exploration/edge_follow/rest_poses.py)
- [tactile_gym/sb3_helpers/custom/custom_torch_layers.py](tactile_gym/sb3_helpers/custom/custom_torch_layers.py)
- [tactile_gym/sb3_helpers/params/edge_follow_params.py](tactile_gym/sb3_helpers/params/edge_follow_params.py)
- [tactile_gym/sb3_helpers/params/object_balance_params.py](tactile_gym/sb3_helpers/params/object_balance_params.py)
- [tactile_gym/sb3_helpers/params/object_roll_params.py](tactile_gym/sb3_helpers/params/object_roll_params.py)
- [tactile_gym/sb3_helpers/params/surface_follow_auto_params.py](tactile_gym/sb3_helpers/params/surface_follow_auto_params.py)
- [tactile_gym/sb3_helpers/params/surface_follow_goal_params.py](tactile_gym/sb3_helpers/params/surface_follow_goal_params.py)

</details>



The `tactile_gym` repository utilizes a modular neural network architecture designed to handle multimodal observations, specifically combining high-dimensional tactile images with low-dimensional state vectors (features). The core of this architecture is the `CustomCombinedExtractor`, which serves as a flexible feature extraction backbone for Stable-Baselines3 (SB3) policies.

## CustomCombinedExtractor Overview

`CustomCombinedExtractor` is a specialized feature extractor defined in [tactile_gym/sb3_helpers/custom/custom_torch_layers.py:17-83](). It is designed for `gym.spaces.Dict` observation spaces, which are common in tactile tasks where the agent receives both a tactile image (e.g., from a DIGIT or TacTip sensor) and a vector representing the robot's state or goal information.

### Architecture Logic
The extractor automatically partitions the dictionary observation space into two categories:
1.  **Image-like observations**: Processed via a Convolutional Neural Network (CNN) branch [tactile_gym/sb3_helpers/custom/custom_torch_layers.py:47-49]().
2.  **Vector observations**: Processed via a Multi-Layer Perceptron (MLP) branch [tactile_gym/sb3_helpers/custom/custom_torch_layers.py:50-53]().

### Data Flow Diagram: CustomCombinedExtractor
The following diagram illustrates how different observation keys are routed through the network.

**Data Routing and Concatenation**
```mermaid
graph TD
    subgraph "Observation Space (Dict)"
        OBS_IMG["'tactile' or 'visual' (Image)"]
        OBS_VEC["'feature' (Vector)"]
    end

    subgraph "CustomCombinedExtractor"
        CNN_BASE["cnn_base (e.g., NatureCNN)"]
        FLATTEN["nn.Flatten()"]
        MLP_ENC["mlp_extractor (MLP)"]
        CONCAT["torch.cat()"]
    end

    OBS_IMG --> CNN_BASE
    OBS_VEC --> FLATTEN
    FLATTEN --> MLP_ENC
    CNN_BASE --> CONCAT
    MLP_ENC --> CONCAT

    CONCAT --> OUT["Final Features Vector"]
```
Sources: [tactile_gym/sb3_helpers/custom/custom_torch_layers.py:41-83]()

## CNN Branches: NatureCNN and ImpalaCNN

The architecture supports interchangeable CNN backbones via the `cnn_base` parameter [tactile_gym/sb3_helpers/custom/custom_torch_layers.py:36]().

### NatureCNN
By default, most task parameters (e.g., `edge_follow`) use the standard SB3 `NatureCNN` [tactile_gym/sb3_helpers/params/edge_follow_params.py:60](). This is a shallow architecture suitable for standard RL tasks.

### ImpalaCNN
For more complex visual processing, the repository provides `ImpalaCNN` [tactile_gym/sb3_helpers/custom/custom_torch_layers.py:107-144](). 
- **Structure**: It consists of sequences of convolutional layers followed by `ImpalaResidual` blocks [tactile_gym/sb3_helpers/custom/custom_torch_layers.py:120-126]().
- **Residual Blocks**: Each block uses two convolutional layers with a skip connection (`out + x`) to facilitate gradient flow in deeper networks [tactile_gym/sb3_helpers/custom/custom_torch_layers.py:146-162]().

## MLP Branch and Feature Fusion

The vector observations (such as TCP position or goal distance) are first flattened and then optionally passed through an MLP defined by `mlp_extractor_net_arch` [tactile_gym/sb3_helpers/custom/custom_torch_layers.py:65-72]().

- **MLP Encoding**: If an architecture is provided (e.g., `[64, 64]`), the flattened vectors are compressed before fusion [tactile_gym/sb3_helpers/custom/custom_torch_layers.py:133]().
- **Fusion**: The final feature vector is a concatenation of the CNN output (size `cnn_output_dim`) and the MLP output [tactile_gym/sb3_helpers/custom/custom_torch_layers.py:98-102]().

**Feature Fusion Implementation**
| Component | Implementation Entity | Purpose |
| :--- | :--- | :--- |
| **CNN Base** | `self.cnn_extractors` | Extracts spatial features from images. |
| **Vector Encoder** | `self.mlp_extractor` | Encodes state/feature vectors. |
| **Concatenation** | `th.cat([*cnn_encoded, extracted_tensor])` | Combines modalities into one latent vector. |
| **Output Dim** | `self._features_dim` | Total size of the combined latent representation. |

Sources: [tactile_gym/sb3_helpers/custom/custom_torch_layers.py:78-104]()

## Policy Configuration via policy_kwargs

The `CustomCombinedExtractor` is injected into SB3 algorithms (PPO/SAC) using the `policy_kwargs` dictionary in the task parameter files.

**Class Association Diagram**
```mermaid
graph LR
    subgraph "Parameter Files (e.g., edge_follow_params.py)"
        PK["policy_kwargs"]
        FEK["features_extractor_kwargs"]
    end

    subgraph "Custom Torch Layers"
        CCE["CustomCombinedExtractor"]
        ICNN["ImpalaCNN"]
    end

    subgraph "Stable Baselines 3"
        NCNN["NatureCNN"]
        MIP["MultiInputPolicy"]
    end

    PK -- "features_extractor_class" --> CCE
    FEK -- "cnn_base" --> NCNN
    FEK -- "cnn_base" --> ICNN
    PK -- "policy" --> MIP
```
Sources: [tactile_gym/sb3_helpers/params/edge_follow_params.py:57-66](), [tactile_gym/sb3_helpers/custom/custom_torch_layers.py:17-37]()

### Example Configuration: Edge Follow
In `edge_follow_params.py`, the extractor is configured to use `NatureCNN` for the tactile images and a two-layer MLP for state features:
- **CNN Output**: 256 dimensions [tactile_gym/sb3_helpers/params/edge_follow_params.py:61]().
- **MLP Arch**: `[64, 64]` [tactile_gym/sb3_helpers/params/edge_follow_params.py:62]().
- **Actor/Critic Net**: The concatenated features then feed into a separate policy network (`pi`) and value network (`vf`), both with architecture `[256, 256]` [tactile_gym/sb3_helpers/params/edge_follow_params.py:64]().

Similar configurations are used across other environments like `surface_follow_auto` [tactile_gym/sb3_helpers/params/surface_follow_auto_params.py:62-70]() and `object_balance` [tactile_gym/sb3_helpers/params/object_balance_params.py:66-74]().

---

# Page: Evaluation, Callbacks, and Plotting

# Evaluation, Callbacks, and Plotting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tactile_gym/rl_envs/base_tactile_env.py](tactile_gym/rl_envs/base_tactile_env.py)
- [tactile_gym/rl_envs/nonprehensile_manipulation/base_object_env.py](tactile_gym/rl_envs/nonprehensile_manipulation/base_object_env.py)
- [tactile_gym/sb3_helpers/eval_agent_utils.py](tactile_gym/sb3_helpers/eval_agent_utils.py)
- [tactile_gym/sb3_helpers/train_agent.py](tactile_gym/sb3_helpers/train_agent.py)

</details>



This page details the mechanisms for evaluating trained Reinforcement Learning (RL) agents, the custom callback system used during training for real-time visualization, and the utilities for plotting performance metrics. These components bridge the gap between the Stable-Baselines3 (SB3) training loop and the specialized tactile data generated by the environment.

## Evaluation Utilities

The evaluation pipeline is designed to assess agent performance both during and after training, often generating visual evidence in the form of MP4 recordings.

### Final Evaluation and Video Recording
The function `final_evaluation` serves as the primary entry point for post-training assessment. It loads the `rl_params` and `algo_params` from the saved model directory to reconstruct the environment and the model [tactile_gym/sb3_helpers/eval_agent_utils.py:80-115]().

Key functions in `eval_agent_utils.py` include:
*   **`eval_and_save_vid`**: Orchestrates the evaluation loop. It uses OpenCV's `VideoWriter` with the `mp4v` codec to record the environment's `rgb_array` output [tactile_gym/sb3_helpers/eval_agent_utils.py:13-27]().
*   **OpenCV Integration**: If `save_vid` is enabled, the environment is rendered at each step. The resulting image is converted from BGR to RGB (required for correct color representation in the video) and written to the output file [tactile_gym/sb3_helpers/eval_agent_utils.py:50-64]().
*   **Deterministic Prediction**: Evaluation typically uses `model.predict(obs, deterministic=True)` to ensure consistent agent behavior [tactile_gym/sb3_helpers/eval_agent_utils.py:43]().

### Evaluation Workflow
The following diagram illustrates the data flow from a saved model to an evaluation video.

**Evaluation Data Flow**
```mermaid
graph TD
    "Saved_Model_Dir"["Saved Model Directory"] -- "load_json_obj" --> "Params"["rl_params & algo_params"]
    "Params" -- "make_eval_env" --> "EvalEnv"["Evaluation Environment"]
    "Saved_Model_Dir" -- "PPO/SAC.load" --> "Model"["Trained SB3 Model"]
    "Model" -- "predict(obs)" --> "Actions"["Agent Actions"]
    "Actions" -- "env.step" --> "EvalEnv"
    "EvalEnv" -- "env.render(rgb_array)" --> "OpenCV_Writer"["cv2.VideoWriter (MP4)"]
    "OpenCV_Writer" --> "Video_File"["evaluated_policy.mp4"]
```
Sources: [tactile_gym/sb3_helpers/eval_agent_utils.py:80-137]()

## Custom Callbacks

Tactile-Gym 2.0 extends the SB3 callback system to provide task-specific monitoring and automated plotting.

### Plotting Callbacks
Two main classes in `custom_callbacks.py` (referenced in training scripts) handle the visualization of training progress:

*   **`SimplePlottingCallback`**: Monitors basic reward and episode length metrics.
*   **`FullPlottingCallback`**: Integrated into the training loop via `train_agent.py` [tactile_gym/sb3_helpers/train_agent.py:117](). It is typically wrapped in an `EveryNTimesteps` object to trigger plotting at the same frequency as evaluations [tactile_gym/sb3_helpers/train_agent.py:118]().
*   **`ProgressBarManager`**: A custom wrapper for the `tqdm` progress bar, ensuring clean console output during long training runs [tactile_gym/sb3_helpers/train_agent.py:133]().

### EvalCallback Integration
The standard SB3 `EvalCallback` is configured to save the "best model" based on mean reward. It is initialized with a separate `eval_env` to ensure evaluation is performed on a clean environment instance without the noise or augmentations present in training [tactile_gym/sb3_helpers/train_agent.py:106-115]().

Sources: [tactile_gym/sb3_helpers/train_agent.py:106-137](), [tactile_gym/sb3_helpers/eval_agent_utils.py:1-77]()

## Plotting Utilities

The `rl_plot_utils.py` module provides the logic for generating performance graphs from the monitor files saved during training.

### Key Plotting Functions
*   **`plot_train_results`**: Reads the `monitor.csv` files produced by the SB3 `Monitor` wrapper. It smooths the reward curves and plots them against total timesteps.
*   **`plot_error_band`**: A utility for visualizing variance across multiple training seeds. It calculates the mean and standard deviation (or min/max) and renders a shaded region around the primary performance line.

### Data Association Diagram
This diagram maps the high-level plotting concepts to the specific code entities that manage the data.

**Plotting Entity Mapping**
```mermaid
graph LR
    subgraph "Data Sources"
        "CSV"["monitor.csv"]
        "JSON"["rl_params.json"]
    end

    subgraph "Code Entities"
        "FullPlottingCallback"["FullPlottingCallback (custom_callbacks.py)"]
        "PlotTrain"["plot_train_results (rl_plot_utils.py)"]
        "ErrorBand"["plot_error_band (rl_plot_utils.py)"]
    end

    subgraph "Outputs"
        "PNG"["training_plot.png"]
        "MP4"["evaluated_policy.mp4"]
    end

    "CSV" --> "FullPlottingCallback"
    "FullPlottingCallback" --> "PlotTrain"
    "PlotTrain" --> "ErrorBand"
    "ErrorBand" --> "PNG"
    "JSON" --> "PlotTrain"
```
Sources: [tactile_gym/sb3_helpers/train_agent.py:117-118](), [tactile_gym/sb3_helpers/eval_agent_utils.py:92-103]()

## Summary of Integration in `train_agent.py`

The training script `train_agent.py` orchestrates these components through the `model.learn` call:

1.  **Initialization**: `make_eval_env` creates the evaluation environment [tactile_gym/sb3_helpers/train_agent.py:98]().
2.  **Callback Setup**: `EvalCallback` and `FullPlottingCallback` are instantiated [tactile_gym/sb3_helpers/train_agent.py:106-117]().
3.  **Execution**: The callbacks are passed as a list to `model.learn(callback=[...])` [tactile_gym/sb3_helpers/train_agent.py:136]().
4.  **Finalization**: Once training completes, `final_evaluation` is called to generate a 10-episode summary and a video of the final policy [tactile_gym/sb3_helpers/train_agent.py:145-155]().

Sources: [tactile_gym/sb3_helpers/train_agent.py:95-156]()

---

# Page: Utilities and Developer Tools

# Utilities and Developer Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tactile_gym/utils/pybullet_draw_utils.py](tactile_gym/utils/pybullet_draw_utils.py)

</details>



The `tactile_gym` codebase includes a suite of utility modules designed to simplify interaction with the PyBullet physics engine and manage the filesystem during training and evaluation. These tools provide essential support for visual debugging of robot kinematics and the serialization of experiment configurations.

The utility system is primarily divided into two functional areas:
1.  **PyBullet Visualization Tools**: Functions that leverage the PyBullet GUI to draw debug lines, coordinate frames, and vectors, allowing developers to verify transformations in 3D space.
2.  **General File and Data Helpers**: Standardized methods for directory management and JSON serialization, ensuring consistent logging and model storage across different RL tasks.

### System Architecture Overview

The following diagram illustrates how these utility modules interface with the core environment and robot layers to facilitate development and debugging.

**Utility Integration Map**
```mermaid
graph TD
    subgraph "Core Systems"
        [BaseRobotArm]
        [BaseTactileEnv]
        [train_agent.py]
    end

    subgraph "Utilities Module"
        [pybullet_draw_utils.py]
        [general_utils.py]
    end

    [BaseRobotArm] -->|draw_EE / draw_TCP| [pybullet_draw_utils.py]
    [BaseTactileEnv] -->|visualize_contact| [pybullet_draw_utils.py]
    [train_agent.py] -->|check_dir / save_json_obj| [general_utils.py]
    
    style [pybullet_draw_utils.py] stroke-dasharray: 5 5
    style [general_utils.py] stroke-dasharray: 5 5
```
**Sources:** [tactile_gym/utils/pybullet_draw_utils.py:1-25](), [tactile_gym/utils/general_utils.py:1-110]()

---

### PyBullet Draw Utilities

The `pybullet_draw_utils.py` module provides a wrapper around the `p.addUserDebugLine` API [tactile_gym/utils/pybullet_draw_utils.py:15-15](). These tools are critical for verifying the alignment of the End Effector (EE), Tool Center Point (TCP), and the Workframe during task execution.

Key functionalities include:
*   **Vector Visualization**: `plot_vector` renders directional data (such as contact normals or force vectors) as colored lines in the simulation GUI [tactile_gym/utils/pybullet_draw_utils.py:5-16]().
*   **Coordinate Frame Rendering**: Functions like `draw_EE` and `draw_TCP` (documented in detail in the child page) allow developers to see the orientation of robot links in real-time.
*   **Line Drawing**: `plot_line` facilitates the drawing of trajectories or bounding boxes for spatial reference [tactile_gym/utils/pybullet_draw_utils.py:18-25]().

For a detailed API reference and usage examples within the `BaseRobotArm` class, see **[PyBullet Draw Utilities](#6.1)**.

**Sources:** [tactile_gym/utils/pybullet_draw_utils.py:5-25]()

---

### General Utilities

The `general_utils.py` module contains boilerplate logic for filesystem operations and data handling. It is used extensively by the training pipeline to manage the `saved_models/` directory and ensure that experiment hyperparameters are reproducible.

Key components include:
*   **Directory Management**: `check_dir()` ensures that target paths for saving models or logs exist before writing, preventing runtime crashes during long training sessions [tactile_gym/utils/general_utils.py:11-19]().
*   **JSON Serialization**: `save_json_obj()` and `load_json_obj()` provide a standard interface for storing Python dictionaries (like `env_params` or `algo_params`) as human-readable files [tactile_gym/utils/general_utils.py:22-38]().
*   **Type Conversion**: `str2bool()` is a helper for parsing command-line arguments, converting string inputs from the terminal into Python boolean types [tactile_gym/utils/general_utils.py:101-110]().

For more information on how these utilities support the training workflow and parameter management, see **[General Utilities](#6.2)**.

**Sources:** [tactile_gym/utils/general_utils.py:11-110]()

---

### Code Entity Relationship

The following diagram bridges the natural language concepts of "Debugging" and "Data Management" to the specific code entities found in the `utils` directory.

**Utility Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        A["Visual Debugging"]
        B["Parameter Logging"]
        C["CLI Argument Parsing"]
    end

    subgraph "Code Entity Space"
        A --- D["plot_vector()"]
        A --- E["plot_line()"]
        B --- F["save_json_obj()"]
        B --- G["check_dir()"]
        C --- H["str2bool()"]
    end

    D["plot_vector()"] -.-> |"defined in"| I["pybullet_draw_utils.py"]
    E["plot_line()"] -.-> |"defined in"| I["pybullet_draw_utils.py"]
    F["save_json_obj()"] -.-> |"defined in"| J["general_utils.py"]
    G["check_dir()"] -.-> |"defined in"| J["general_utils.py"]
    H["str2bool()"] -.-> |"defined in"| J["general_utils.py"]
```
**Sources:** [tactile_gym/utils/pybullet_draw_utils.py:5-25](), [tactile_gym/utils/general_utils.py:11-110]()

---

# Page: PyBullet Draw Utilities

# PyBullet Draw Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tactile_gym/robots/arms/base_robot_arm.py](tactile_gym/robots/arms/base_robot_arm.py)
- [tactile_gym/utils/pybullet_draw_utils.py](tactile_gym/utils/pybullet_draw_utils.py)

</details>



The `pybullet_draw_utils.py` module provides a set of helper functions for visualizing coordinate frames, vectors, and geometric boundaries within the PyBullet GUI. These utilities are primarily used by the `BaseRobotArm` and its subclasses to provide visual verification of the robot's Tool Center Point (TCP), End Effector (EE) pose, and defined workframes during simulation.

## Core Visualization Functions

The utility functions wrap PyBullet's `addUserDebugLine` and `addUserDebugText` methods to create persistent or transient visual markers.

### Coordinate Frame Visualization
The primary use case is drawing 3D coordinate axes (RGB for XYZ) to represent different kinematic links or reference frames.

*   **`draw_EE(pb, robot_id, ee_link_id)`**: Draws the coordinate frame of the End Effector link. It retrieves the link state using `pb.getLinkState` and renders three orthogonal lines representing the local orientation [tactile_gym/utils/pybullet_draw_utils.py:44-67]().
*   **`draw_TCP(pb, robot_id, tcp_link_id)`**: Similar to `draw_EE`, but specifically targets the Tool Center Point link. This is critical for verifying that the sensor tip is correctly aligned with the task geometry [tactile_gym/utils/pybullet_draw_utils.py:69-92]().
*   **`draw_workframe(pb, pos, orn)`**: Draws a coordinate frame at a static location in the world, representing the `workframe` defined in the robot configuration [tactile_gym/utils/pybullet_draw_utils.py:94-114]().

### Vector and Line Utilities
*   **`plot_vector(start_point, vector)`**: Renders a red line from a start point along a given vector. The line has a default lifetime of 0.1 seconds, making it suitable for visualizing instantaneous forces or velocities [tactile_gym/utils/pybullet_draw_utils.py:5-15]().
*   **`plot_line(pos1, pos2, line_life_time=0.1)`**: Draws a simple green line between two arbitrary points in the simulation space [tactile_gym/utils/pybullet_draw_utils.py:18-25]().

### Bounding Box Visualization
*   **`draw_TCP_box(pb, robot_arm)`**: Visualizes the operational workspace limits (`TCP_lims`) of the robot. It draws a wireframe box using 12 debug lines to represent the valid XYZ range in which the TCP is allowed to move [tactile_gym/utils/pybullet_draw_utils.py:116-161]().

## Integration with Robot Arm

The `BaseRobotArm` class utilizes these utilities to assist developers in debugging kinematic transforms and workspace constraints.

### Data Flow: Transformation to Visualization
The following diagram illustrates how robot state data flows from the simulation through the transformation logic in `BaseRobotArm` to the visualization utilities.

**Coordinate Visualization Pipeline**
```mermaid
graph TD
    subgraph "PyBullet Simulation"
        A["pb.getLinkState()"]
    end

    subgraph "BaseRobotArm (base_robot_arm.py)"
        B["get_current_TCP_pos_vel_worldframe()"]
        C["worldframe_to_workframe()"]
    end

    subgraph "pybullet_draw_utils.py"
        D["draw_TCP()"]
        E["draw_workframe()"]
        F["draw_TCP_box()"]
    end

    A --> B
    B --> C
    B -.-> D
    C -.-> E
    F -.->|"Uses self.TCP_lims"| B
```
**Sources:** [tactile_gym/robots/arms/base_robot_arm.py:136-151](), [tactile_gym/robots/arms/base_robot_arm.py:61-73](), [tactile_gym/utils/pybullet_draw_utils.py:69-114]()

## Summary of Key Functions

| Function | Input | Purpose |
| :--- | :--- | :--- |
| `draw_EE` | `robot_id`, `ee_link_id` | Visualizes the orientation of the robot's physical end effector link. |
| `draw_TCP` | `robot_id`, `tcp_link_id` | Visualizes the virtual Tool Center Point (usually the sensor tip). |
| `draw_workframe` | `pos`, `orn` | Visualizes the origin of the task-specific coordinate system. |
| `draw_TCP_box` | `BaseRobotArm` object | Draws the XYZ boundary defined in `self.TCP_lims`. |
| `plot_vector` | `start_point`, `vector` | Draws a transient red vector for debugging directions. |

**Sources:** [tactile_gym/utils/pybullet_draw_utils.py:5-161]()

## Implementation Details

The drawing functions use a standard color convention for axes:
*   **Red**: X-axis (Forward)
*   **Green**: Y-axis (Left)
*   **Blue**: Z-axis (Up)

In `draw_EE` and `draw_TCP`, the orientation is calculated by multiplying the link's rotation matrix by unit vectors. For example, the X-axis end point is calculated as:
`endpoint_x = pos + rot_matrix.dot([length, 0, 0])` [tactile_gym/utils/pybullet_draw_utils.py:55-57]().

The `draw_TCP_box` function iterates through the corners of the `TCP_lims` (min/max for X, Y, and Z) and connects them to form a cube. This is essential for environments like `ObjectPushEnv` or `EdgeFollowEnv` where the robot must stay within a specific volume [tactile_gym/utils/pybullet_draw_utils.py:125-154]().

**Entity Mapping: Code to Simulation Space**
```mermaid
graph LR
    subgraph "Code Entities (pybullet_draw_utils.py)"
        F1["draw_TCP()"]
        F2["draw_workframe()"]
        F3["draw_TCP_box()"]
    end

    subgraph "Visual Representation (GUI)"
        V1["RGB Axes at Sensor Tip"]
        V2["RGB Axes at Table/Task Center"]
        V3["Wireframe Workspace Cube"]
    end

    F1 --- V1
    F2 --- V2
    F3 --- V3
```
**Sources:** [tactile_gym/utils/pybullet_draw_utils.py:69-161]()

---

# Page: General Utilities

# General Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tactile_gym/rl_envs/base_tactile_env.py](tactile_gym/rl_envs/base_tactile_env.py)
- [tactile_gym/rl_envs/nonprehensile_manipulation/base_object_env.py](tactile_gym/rl_envs/nonprehensile_manipulation/base_object_env.py)
- [tactile_gym/sb3_helpers/eval_agent_utils.py](tactile_gym/sb3_helpers/eval_agent_utils.py)
- [tactile_gym/sb3_helpers/train_agent.py](tactile_gym/sb3_helpers/train_agent.py)

</details>



The `general_utils.py` module provides a set of standardized helper functions used across the `tactile_gym` repository for filesystem management, data serialization, and configuration parsing. These utilities primarily support the training and evaluation pipeline by managing the `saved_models/` directory structure and ensuring that experiment hyperparameters are consistently saved and reloaded.

## Core Functions

The following functions form the backbone of the utility suite:

| Function | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `check_dir()` | Directory Management | Checks if a directory exists; if not, creates it. |
| `save_json_obj()` | Data Persistence | Saves a dictionary/object to a `.json` file. |
| `load_json_obj()` | Data Retrieval | Loads a `.json` file back into a Python dictionary. |
| `convert_json()` | Data Preparation | Sanitizes objects (e.g., converting NumPy arrays to lists) for JSON compatibility. |
| `str2bool()` | Argument Parsing | Converts string inputs (e.g., from `argparse`) into boolean values. |

### Implementation and Data Flow

The utilities are heavily utilized by `train_agent.py` to organize experiment outputs. When a training session starts, `check_dir()` is used to initialize the path within `saved_models/` [tactile_gym/sb3_helpers/train_agent.py:86](). Subsequently, `rl_params` and `algo_params` are sanitized via `convert_json()` and written to disk using `save_json_obj()` [tactile_gym/sb3_helpers/train_agent.py:90-91]().

**Data Flow: Saving Training Parameters**
The diagram below illustrates how utilities bridge the gap between runtime configuration and persistent storage.

"Data Flow: Parameter Serialization"
```mermaid
graph LR
    subgraph "Natural Language Space"
        Params["Training Parameters"]
        Disk["Local Storage"]
    end

    subgraph "Code Entity Space"
        RL_P["rl_params (dict)"]
        AL_P["algo_params (dict)"]
        CJ["convert_json()"]
        SJ["save_json_obj()"]
        CD["check_dir()"]
        File["rl_params.json"]
    end

    RL_P --> CJ
    AL_P --> CJ
    CJ --> SJ
    CD --> SJ
    SJ --> File
    File -.-> Disk
    Params -.-> RL_P
```
Sources: [tactile_gym/sb3_helpers/train_agent.py:70-94](), [tactile_gym/sb3_helpers/train_agent.py:17-22]()

## Directory Management

The `saved_models/` directory is organized hierarchically to prevent overwriting experiments and to allow for easy retrieval during evaluation or retraining.

*   **Structure:** `saved_models / [env_name] / [timestamp] / [algo_name] / [seed_obs_mode]` [tactile_gym/sb3_helpers/train_agent.py:81-84]().
*   **Retraining:** When using the `--if_retrain` workflow, `retrain_agent()` creates a distinct path under `saved_models/retrain_models/` to maintain a clear lineage of model fine-tuning [tactile_gym/sb3_helpers/train_agent.py:167-170]().

**Logic: Model Directory Creation**
```mermaid
graph TD
    node_start["Start Training"] --> node_check["check_dir(save_dir)"]
    node_check --> node_mkdir["os.makedirs(save_dir, exist_ok=True)"]
    node_mkdir --> node_save_rl["save_json_obj(rl_params)"]
    node_save_rl --> node_save_algo["save_json_obj(algo_params)"]
    
    subgraph "general_utils.py Entities"
        node_check
        node_save_rl
        node_save_algo
    end
```
Sources: [tactile_gym/sb3_helpers/train_agent.py:86-91](), [tactile_gym/sb3_helpers/train_agent.py:171-175]()

## Integration in Evaluation

During evaluation, `load_json_obj()` is critical for reconstructing the environment with the exact parameters used during training. The `final_evaluation()` function in `eval_agent_utils.py` uses this utility to retrieve `rl_params` and `algo_params` from the model's directory [tactile_gym/sb3_helpers/eval_agent_utils.py:92-93](). This ensures that the `observation_mode`, `arm_type`, and `control_mode` match the neural network's expected input/output shapes.

### Example: Loading for Evaluation
1.  The user provides a `saved_model_dir`.
2.  `load_json_obj()` reads `rl_params.json` [tactile_gym/sb3_helpers/eval_agent_utils.py:92]().
3.  The parameters are passed to `make_eval_env()` to instantiate the correct Gym environment [tactile_gym/sb3_helpers/eval_agent_utils.py:98-103]().
4.  The Stable-Baselines3 model is loaded using the algorithm type specified in the loaded parameters [tactile_gym/sb3_helpers/eval_agent_utils.py:110-115]().

Sources: [tactile_gym/sb3_helpers/eval_agent_utils.py:80-115](), [tactile_gym/sb3_helpers/eval_agent_utils.py:10-10]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/readme_images/tactile_gym_hierarchy.png](docs/readme_images/tactile_gym_hierarchy.png)
- [docs/readme_videos/sim_ur5_digit_surf.gif](docs/readme_videos/sim_ur5_digit_surf.gif)
- [docs/readme_videos/sim_ur5_digitac_balance.gif](docs/readme_videos/sim_ur5_digitac_balance.gif)
- [tactile_gym/rl_envs/base_tactile_env.py](tactile_gym/rl_envs/base_tactile_env.py)
- [tactile_gym/rl_envs/exploration/edge_follow/edge_follow_env.py](tactile_gym/rl_envs/exploration/edge_follow/edge_follow_env.py)
- [tactile_gym/rl_envs/exploration/edge_follow/rest_poses.py](tactile_gym/rl_envs/exploration/edge_follow/rest_poses.py)
- [tactile_gym/rl_envs/exploration/surface_follow/base_surface_env.py](tactile_gym/rl_envs/exploration/surface_follow/base_surface_env.py)
- [tactile_gym/rl_envs/nonprehensile_manipulation/object_push/object_push_env.py](tactile_gym/rl_envs/nonprehensile_manipulation/object_push/object_push_env.py)
- [tactile_gym/robots/arms/base_robot_arm.py](tactile_gym/robots/arms/base_robot_arm.py)
- [tactile_gym/robots/arms/mg400/mg400.py](tactile_gym/robots/arms/mg400/mg400.py)
- [tactile_gym/robots/arms/robot.py](tactile_gym/robots/arms/robot.py)
- [tactile_gym/sb3_helpers/custom/custom_torch_layers.py](tactile_gym/sb3_helpers/custom/custom_torch_layers.py)
- [tactile_gym/sb3_helpers/params/edge_follow_params.py](tactile_gym/sb3_helpers/params/edge_follow_params.py)
- [tactile_gym/sb3_helpers/params/object_push_params.py](tactile_gym/sb3_helpers/params/object_push_params.py)
- [tactile_gym/sb3_helpers/train_agent.py](tactile_gym/sb3_helpers/train_agent.py)
- [tactile_gym/sensors/tactile_sensor.py](tactile_gym/sensors/tactile_sensor.py)

</details>



This glossary provides definitions for codebase-specific terms, abbreviations, and domain concepts used within the `tactile_gym` repository. It serves as a technical reference for onboarding engineers to understand the implementation and data flow of the RL benchmark suite.

## Core Domain Concepts

### 1. Frames of Reference
The codebase uses multiple coordinate frames to manage the kinematics between the robot, the sensor, and the environment.

*   **Worldframe**: The global PyBullet coordinate system. Most raw simulation data is retrieved in this frame [tactile_gym/robots/arms/robot.py:201-203]().
*   **Workframe**: A task-specific coordinate system, usually centered on the primary stimulus (e.g., the edge or the object). Actions are typically defined relative to this frame to simplify the learning task [tactile_gym/rl_envs/exploration/surface_follow/base_surface_env.py:112-114]().
*   **TCP (Tool Center Point)**: The operational tip of the tactile sensor. In `tactile_gym`, this is defined as a specific link in the URDF chain (`tcp_link`) [tactile_gym/robots/arms/mg400/mg400.py:56]().
*   **EE (End Effector)**: The mounting flange of the robot arm where the sensor adapter is attached (`ee_link`) [tactile_gym/robots/arms/mg400/mg400.py:55]().

### 2. Observation Modes
Determines the data structure returned by the environment's `step()` and `reset()` methods.

| Mode | Description | Code Entity |
| :--- | :--- | :--- |
| **Oracle** | Low-dimensional state vector (e.g., relative poses, velocities). | `get_oracle_obs()` |
| **Tactile** | Simulated tactile images generated from the sensor's internal camera. | `get_tactile_obs()` |
| **Visual** | RGB images from an external "front-view" camera. | `get_visual_obs()` |
| **Visuotactile** | Combined dictionary containing both visual and tactile image data. | `observation_space` |

Sources: [tactile_gym/rl_envs/base_tactile_env.py:89-114](), [tactile_gym/sb3_helpers/params/edge_follow_params.py:36-40]()

## System Entities and Mapping

The following diagram bridges the natural language concepts to the specific classes and files implementing them.

**System to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Robot Arm"]
        B["Tactile Sensor"]
        C["RL Task"]
        D["Neural Network"]
    end

    subgraph "Code Entity Space"
        A1["BaseRobotArm"]
        A2["MG400 / UR5"]
        B1["TactileSensor"]
        C1["BaseTactileEnv"]
        C2["EdgeFollowEnv"]
        D1["CustomCombinedExtractor"]
    end

    A --- A1
    A1 --- A2
    B --- B1
    C --- C1
    C1 --- C2
    D --- D1

    style A1 fill:none,stroke-dasharray: 5 5
    style B1 fill:none,stroke-dasharray: 5 5
    style C1 fill:none,stroke-dasharray: 5 5
```
Sources: [tactile_gym/robots/arms/base_robot_arm.py:1-10](), [tactile_gym/sensors/tactile_sensor.py:9-23](), [tactile_gym/rl_envs/base_tactile_env.py:12-36](), [tactile_gym/sb3_helpers/custom/custom_torch_layers.py:1-20]()

## Technical Abbreviations

*   **IK (Inverse Kinematics)**: The process of calculating required joint angles to reach a desired TCP pose in the worldframe. Implemented via `self._pb.calculateInverseKinematics` [tactile_gym/robots/arms/mg400/mg400.py:157-165]().
*   **RAD (Reinforcement Learning with Augmented Data)**: A training technique applying random transformations (like `RandomAffine`) to image observations to improve generalization [tactile_gym/sb3_helpers/train_agent.py:34-37]().
*   **SB3 (Stable Baselines3)**: The underlying RL library used for training algorithms like PPO and SAC [tactile_gym/sb3_helpers/train_agent.py:7-11]().
*   **TCP Position Control**: Control mode where the agent specifies a target pose change ($\Delta x, \Delta y, \Delta z, \Delta roll, \Delta pitch, \Delta yaw$). The system uses a `blocking_move` to reach the target [tactile_gym/robots/arms/robot.py:164-166]().
*   **TCP Velocity Control**: Control mode where the agent specifies desired Cartesian velocities. These are mapped to joint velocities using the Jacobian matrix [tactile_gym/robots/arms/mg400/mg400.py:77-114]().

## Implementation Data Flow

The following diagram illustrates the flow of an action from the RL Policy through the environment layers to the physics engine.

**Action and Observation Data Flow**
```mermaid
sequenceDiagram
    participant P as RL Policy (SB3)
    participant E as Task Env (e.g., EdgeFollowEnv)
    participant R as Robot Wrapper
    participant A as Arm Implementation (e.g., MG400)
    participant S as TactileSensor

    P->>E: step(action)
    E->>E: scale_actions(action)
    E->>R: apply_action(scaled_actions)
    R->>A: tcp_velocity_control(vels)
    A->>A: calculateJacobian()
    A->>A: setJointMotorControlArray()
    Note over A: PyBullet Physics Update
    E->>S: get_tactile_obs()
    S->>S: get_imgs() (Camera Rendering)
    S-->>E: Tactile Image (uint8)
    E-->>P: Observation Dict
```
Sources: [tactile_gym/rl_envs/base_tactile_env.py:166-185](), [tactile_gym/robots/arms/robot.py:156-187](), [tactile_gym/robots/arms/mg400/mg400.py:77-129](), [tactile_gym/sensors/tactile_sensor.py:150-180]()

## Key File References

| Term | File Pointer | Description |
| :--- | :--- | :--- |
| **Robot URDF Loading** | [tactile_gym/robots/arms/robot.py:95-112]() | Handles composition of robot and sensor URDFs. |
| **Action Scaling** | [tactile_gym/rl_envs/base_tactile_env.py:141-164]() | Rescales policy output [-0.25, 0.25] to physical units. |
| **Jacobian Mapping** | [tactile_gym/robots/arms/mg400/mg400.py:98-114]() | Maps Cartesian velocities to joint velocities. |
| **Feature Extraction** | [tactile_gym/sb3_helpers/custom/custom_torch_layers.py:1-20]() | CNN/MLP branch fusion for multi-modal observations. |
| **Reference Images** | [tactile_gym/sensors/tactile_sensor.py:63-81]() | Loads `nodef_gray.npy` for tactile simulation. |
| **Simplex Noise** | [tactile_gym/rl_envs/exploration/surface_follow/base_surface_env.py:4-5]() | Used for procedural generation of terrains. |

Sources: [tactile_gym/robots/arms/robot.py](), [tactile_gym/rl_envs/base_tactile_env.py](), [tactile_gym/robots/arms/mg400/mg400.py](), [tactile_gym/sensors/tactile_sensor.py](), [tactile_gym/sb3_helpers/custom/custom_torch_layers.py]()