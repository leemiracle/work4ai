<!-- source: DeepWiki mcp.deepwiki.com · repo ac-93/tactile_gym · page 7 Glossary · fetched 2026-12-07 -->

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