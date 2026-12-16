<!-- source: DeepWiki mcp.deepwiki.com · repo ac-93/tactile_gym · page 2 Core Architecture · fetched 2026-12-07 -->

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

