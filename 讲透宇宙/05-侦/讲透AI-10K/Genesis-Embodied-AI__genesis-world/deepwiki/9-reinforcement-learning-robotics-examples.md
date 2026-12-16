<!-- source: DeepWiki mcp.deepwiki.com · repo Genesis-Embodied-AI/genesis-world · page 9 Reinforcement Learning & Robotics Examples · fetched 2026-11-19 -->

# Reinforcement Learning & Robotics Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/locomotion/go2_env.py](examples/locomotion/go2_env.py)
- [examples/locomotion/go2_eval.py](examples/locomotion/go2_eval.py)
- [examples/locomotion/go2_train.py](examples/locomotion/go2_train.py)
- [examples/rigid/accelerometer_duck.py](examples/rigid/accelerometer_duck.py)
- [examples/rigid/accelerometer_franka.py](examples/rigid/accelerometer_franka.py)
- [examples/rigid/control_franka.py](examples/rigid/control_franka.py)
- [examples/rigid/control_mesh.py](examples/rigid/control_mesh.py)
- [examples/rigid/merge_entities.py](examples/rigid/merge_entities.py)
- [examples/rigid/set_phys_attr.py](examples/rigid/set_phys_attr.py)
- [examples/speed_benchmark/anymal_c.py](examples/speed_benchmark/anymal_c.py)
- [examples/tutorials/control_your_robot.py](examples/tutorials/control_your_robot.py)
- [examples/tutorials/position_control_comparison.py](examples/tutorials/position_control_comparison.py)
- [tests/test_examples.py](tests/test_examples.py)

</details>



Genesis is designed as a high-performance simulation platform for robotics and reinforcement learning (RL). By leveraging a massively parallelized architecture, it enables the training of complex behaviors—such as legged locomotion, vision-based manipulation, and agile drone flight—directly on the GPU.

This page provides an overview of how Genesis integrates with RL frameworks and specialized robotics controllers. For detailed implementations, refer to the child pages linked in each section.

## Integration Overview

Genesis provides a high-level `gs.Scene` API that allows users to initialize thousands of environments simultaneously using the `n_envs` parameter in `scene.build()` [examples/locomotion/go2_env.py:74-74](). This parallelization is critical for sample-efficient RL training, allowing the simulation to scale across GPU resources.

### Typical RL Workflow
1. **Environment Definition**: Subclassing or wrapping Genesis in a class (e.g., `Go2Env`, `HoverEnv`, `GraspEnv`) that manages a `gs.Scene` [examples/loc0motion/go2_env.py:35-56]().
2. **Scene Construction**: Adding entities like `gs.morphs.URDF`, `gs.morphs.Drone`, or `gs.morphs.Plane` [examples/locomotion/go2_env.py:59-72]().
3. **Observation & Reward Shaping**: Defining tensors for states (position, velocity, sensor data) and calculating rewards based on task objectives [examples/locomotion/go2_env.py:103-145]().
4. **Policy Training**: Interfacing with libraries like `rsl-rl` to run On-Policy algorithms such as PPO [examples/locomotion/go2_train.py:12-12]().

### RL Architecture Diagram

The following diagram illustrates the relationship between the Genesis simulation environment and the RL training loop.

"RL Training Pipeline"
```mermaid
graph LR
    subgraph "Training_Loop_rsl_rl"
        "OnPolicyRunner"["OnPolicyRunner"]
        "PPO_Algorithm"["PPO Algorithm"]
    end

    subgraph "Genesis_Environment"
        "gs_Scene"["gs.Scene (n_envs=B)"]
        "RigidEntity"["RigidEntity (Robot)"]
        "Reward_Funcs"["_reward_functions"]
        "Obs_Buffers"["Observation Buffers"]
    end

    "OnPolicyRunner" -- "actions" --> "gs_Scene"
    "gs_Scene" -- "step()" --> "RigidEntity"
    "RigidEntity" -- "get_pos/get_vel" --> "Obs_Buffers"
    "Obs_Buffers" -- "observations" --> "OnPolicyRunner"
    "RigidEntity" -- "state" --> "Reward_Funcs"
    "Reward_Funcs" -- "rewards" --> "OnPolicyRunner"
    "OnPolicyRunner" -- "optimize" --> "PPO_Algorithm"
```
Sources: [examples/locomotion/go2_train.py:164-173](), [examples/locomotion/go2_env.py:15-165]()

---

## Locomotion (Quadruped & Humanoid)

Genesis supports high-frequency articulated body dynamics required for legged locomotion. The `Go2Env` example demonstrates training a Unitree Go2 robot to walk using PD control (`set_dofs_kp`, `set_dofs_kv`) [examples/locomotion/go2_env.py:85-86]().

Key features include:
* **Parallel Execution**: Running thousands of instances of robots like Go2 or ANYmal in parallel [examples/speed_benchmark/anymal_c.py:28-29]().
* **Control Frequency**: Matching real-world robot control loops (e.g., 50Hz) while maintaining high-fidelity physics substeps [examples/locomotion/go2_env.py:24-39]().
* **Reward Shaping**: Penalizing high action rates and base instability while rewarding velocity tracking [examples/locomotion/go2_train.py:119-131]().

For details, see [Locomotion (Quadruped & Humanoid)](#9.1).

Sources: [examples/locomotion/go2_env.py:15-102](), [examples/locomotion/go2_train.py:64-110]()

---

## Manipulation & Grasping

For manipulation tasks, Genesis provides specialized setups integrating robot arms like the Franka Panda with kinematics, planning, and vision sensors. This environment supports both Reinforcement Learning and Behavior Cloning.

Key features include:
* **IK & Motion Planning**: Damped Least Squares IK and motion planning capabilities for end-effector control [examples/rigid/set_phys_attr.py:173-196]().
* **Vision-Based Control**: Batch rendering support for high-throughput visual observations.
* **Behavior Cloning & Policy Training**: Multi-task policy architectures capable of predicting robot actions from sensor inputs.

For details, see [Manipulation & Grasping](#9.2).

Sources: [examples/rigid/set_phys_attr.py:39-42](), [examples/tutorials/control_your_robot.py:24-29]()

---

## Drone Simulation

The `DroneEntity` in Genesis provides a specialized physics model for quadcopters, accounting for individual propeller RPM, thrust, and torque constants (`KF` and `KM`).

Key features include:
* **Hover Training**: Training agents to maintain stability at target coordinates by controlling propeller RPM.
* **Propeller Animation**: Visual geometry updates for propellers based on simulation revolutions.
* **Interactive Control**: Real-time modes allowing manual keyboard control of the drone's thrust and attitude.
* **PID Control**: Controller implementations for stable point-to-point flight without RL.

For details, see [Drone Simulation](#9.3).

Sources: [tests/test_examples.py:14-15]()

---

## System Entity Mapping

This diagram maps high-level robotics concepts to the specific Genesis code entities and files used in the examples, bridging natural language space to code entity space.

"Robotics System to Code Entity Mapping"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        "Legged_Locomotion"["Legged Locomotion"]
        "Robot_Arm_Control"["Robot Arm Control"]
        "Aerial_Robotics"["Aerial Robotics"]
    end

    subgraph "Code_Entity_Space"
        "Go2Env"["Go2Env (go2_env.py)"]
        "GraspEnv"["GraspEnv (grasp_env.py)"]
        "DroneEntity"["DroneEntity (drone_entity.py)"]
        
        "RigidEntity"["RigidEntity (rigid_entity.py)"]
        "CameraSensor"["Camera Sensor (gs.add_sensor)"]
        "PIDController"["PIDController (quadcopter_controller.py)"]
    end

    "Legged_Locomotion" --> "Go2Env"
    "Robot_Arm_Control" --> "GraspEnv"
    "Aerial_Robotics" --> "DroneEntity"
    
    "Go2Env" --> "RigidEntity"
    "GraspEnv" --> "CameraSensor"
    "DroneEntity" --> "RigidEntity"
    "DroneEntity" --> "PIDController"
```
Sources: [examples/locomotion/go2_env.py:15-15](), [tests/test_examples.py:14-15]()

---

