<!-- source: DeepWiki mcp.deepwiki.com · repo silvery107/rl-mpc-locomotion · page 6 Robot Models · fetched 2026-12-07 -->

# Robot Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RL_Environment/cfg/task/A1.yaml](RL_Environment/cfg/task/A1.yaml)
- [RL_Environment/tasks/__init__.py](RL_Environment/tasks/__init__.py)
- [RL_Environment/tasks/a1.py](RL_Environment/tasks/a1.py)
- [RL_Environment/tasks/aliengo.py](RL_Environment/tasks/aliengo.py)
- [RL_Environment/tasks/go1.py](RL_Environment/tasks/go1.py)
- [assets/go1_description/meshes/calf.dae](assets/go1_description/meshes/calf.dae)
- [assets/go1_description/meshes/depthCamera.dae](assets/go1_description/meshes/depthCamera.dae)
- [assets/go1_description/meshes/hip.dae](assets/go1_description/meshes/hip.dae)
- [assets/go1_description/meshes/thigh.dae](assets/go1_description/meshes/thigh.dae)
- [assets/go1_description/meshes/thigh_mirror.dae](assets/go1_description/meshes/thigh_mirror.dae)
- [assets/go1_description/meshes/trunk.dae](assets/go1_description/meshes/trunk.dae)
- [assets/go1_description/meshes/ultraSound.dae](assets/go1_description/meshes/ultraSound.dae)

</details>



This page provides detailed information about the robot models supported by the RL-MPC Locomotion framework. It covers the implementation details, physical characteristics, and simulation setup for each supported quadruped robot model. For information about the control mechanisms used to make these robots move, see [MPC Controller](#3) and [Finite State Machine](#4).

## Supported Robot Models

The RL-MPC Locomotion framework supports multiple quadruped robot models, each implemented as a specific task class that inherits from a common base class. The supported models are:

| Robot Model | Task Class | Description |
|-------------|------------|-------------|
| Aliengo     | `Aliengo`  | Quadruped robot developed by Unitree Robotics |
| Go1         | `Go1`      | Compact quadruped robot developed by Unitree Robotics |
| A1          | `A1Task`   | Lightweight quadruped robot developed by Unitree Robotics |

These models have similar kinematics and control interfaces but differ in physical dimensions, mass properties, and default joint configurations.

Sources: [RL_Environment/tasks/__init__.py:1-12]()

## Robot Models in the System Architecture

```mermaid
graph TD
    subgraph "Robot Models"
        aliengo["`Aliengo Task`"]
        go1["`Go1 Task`"]
        a1["`A1 Task`"]
    end
    
    subgraph "Environment Framework"
        vecTask["`VecTask Base Class`"]
        isaacGym["`Isaac Gym Simulator`"]
    end
    
    subgraph "Control System"
        robotType["`RobotType Enum`"]
        robotRunner["`RobotRunner`"]
        mpc["`MPC Controller`"]
    end
    
    vecTask --> aliengo
    vecTask --> go1
    vecTask --> a1
    
    aliengo --> isaacGym
    go1 --> isaacGym
    a1 --> isaacGym
    
    aliengo -- "Uses" --> robotType
    go1 -- "Uses" --> robotType
    a1 -- "Uses" --> robotType
    
    robotType --> robotRunner
    robotRunner --> mpc
```

The diagram above illustrates how robot models fit into the overall system architecture. Each robot model is implemented as a task class that inherits from the `VecTask` base class. The models interact with the Isaac Gym simulator and connect to the control system through the `RobotType` enum and `RobotRunner` interface.

Sources: [RL_Environment/tasks/aliengo.py:22-24](), [RL_Environment/tasks/go1.py:22-24](), [RL_Environment/tasks/a1.py:22-24]()

## Robot Model Implementation

Each robot model is implemented as a distinct task class that handles:
1. Loading the robot's URDF assets
2. Setting up physical properties
3. Creating environments with the robot instance
4. Managing robot state and control

```mermaid
classDiagram
    class VecTask {
        +create_sim()
        +reset_idx()
        +pre_physics_step()
        +post_physics_step()
        +compute_observations()
        +compute_reward()
    }
    
    class RobotType {
        <<enumeration>>
        ALIENGO
        GO1
        A1
    }
    
    class Aliengo {
        -robotType: RobotType.ALIENGO
        +__init__(cfg, sim_device, graphics_device_id, headless)
        +_create_envs(num_envs, spacing, num_per_row)
        +_create_ground_plane()
    }
    
    class Go1 {
        -robotType: RobotType.GO1
        +__init__(cfg, sim_device, graphics_device_id, headless)
        +_create_envs(num_envs, spacing, num_per_row)
        +_create_ground_plane()
    }
    
    class A1Task {
        -robotType: RobotType.A1
        +__init__(cfg, sim_device, graphics_device_id, headless)
        +_create_envs(num_envs, spacing, num_per_row)
        +_create_ground_plane()
    }
    
    VecTask <|-- Aliengo
    VecTask <|-- Go1
    VecTask <|-- A1Task
    Aliengo -- RobotType
    Go1 -- RobotType
    A1Task -- RobotType
```

The RobotType enumeration in the MPC_Controller/common/Quadruped.py file defines the supported robot types, which are referenced during robot initialization to configure the appropriate controllers.

Sources: [RL_Environment/tasks/aliengo.py:10-22](), [RL_Environment/tasks/go1.py:10-22](), [RL_Environment/tasks/a1.py:10-22]()

## Robot Initialization Process

When a robot model is created, it goes through the following initialization process:

```mermaid
sequenceDiagram
    participant Task as "Robot Task Class"
    participant Gym as "Isaac Gym"
    participant Runner as "RobotRunner"
    
    Task->>Task: __init__(cfg, sim_device, graphics_device_id, headless)
    Task->>Task: create_sim()
    Task->>Task: _create_ground_plane()
    Task->>Task: _create_envs(num_envs, spacing, num_per_row)
    Task->>Gym: load_asset(asset_root, asset_file, asset_options)
    Gym-->>Task: robot_asset
    Task->>Gym: get_asset_dof_properties(robot_asset)
    Gym-->>Task: dof_props
    
    loop For each environment
        Task->>Gym: create_env(env_lower, env_upper, num_per_row)
        Gym-->>Task: env_ptr
        Task->>Gym: create_actor(env_ptr, robot_asset, pose, "robot", i, 1, 0)
        Gym-->>Task: robot_handle
        Task->>Gym: set_actor_dof_properties(env_ptr, robot_handle, dof_props)
        
        alt If bridge_MPC_to_RL is enabled
            Task->>Runner: init(robotType)
        end
    end
    
    Task->>Task: reset_idx(torch.arange(num_envs))
```

This diagram illustrates the initialization process common to all robot models, including asset loading, environment creation, and controller initialization.

Sources: [RL_Environment/tasks/aliengo.py:129-227](), [RL_Environment/tasks/go1.py:129-227](), [RL_Environment/tasks/a1.py:129-227]()

## Aliengo Robot Model

The Aliengo model represents the Aliengo quadruped robot developed by Unitree Robotics. It's a medium-sized quadruped robot with the following characteristics:

- Robot Type: `RobotType.ALIENGO`
- Asset Path: Located in assets directory
- DOF Count: 12 (3 per leg: hip, thigh, and calf joints)
- Default joint angles:
  - Hip joints: 0.0 radians
  - Thigh joints: 0.8 radians
  - Calf joints: -1.6 radians

The Aliengo task class handles the creation of Aliengo robot instances in the simulation environment. It sets up the physical properties of the robot and provides methods for controlling it.

Sources: [RL_Environment/tasks/aliengo.py:13-198]()

## Go1 Robot Model

The Go1 model represents the Go1 quadruped robot developed by Unitree Robotics. It's a compact and lightweight quadruped robot with similar kinematics to the Aliengo but different physical dimensions:

- Robot Type: `RobotType.GO1`
- Asset Path: Located in the assets directory, includes multiple mesh files:
  - Trunk: Main body structure
  - Hip: Hip joint components
  - Thigh: Upper leg components
  - Calf: Lower leg components
  - Additional components: depthCamera, ultraSound
- DOF Count: 12 (3 per leg: hip, thigh, and calf joints)
- Default joint angles: Same as Aliengo

The Go1 task class is similar to the Aliengo task class in terms of functionality but is configured for the specific physical characteristics of the Go1 robot.

Sources: [RL_Environment/tasks/go1.py:13-198](), [assets/go1_description/meshes/trunk.dae](), [assets/go1_description/meshes/thigh.dae](), [assets/go1_description/meshes/calf.dae](), [assets/go1_description/meshes/hip.dae](), [assets/go1_description/meshes/depthCamera.dae](), [assets/go1_description/meshes/ultraSound.dae]()

## A1 Robot Model

The A1 model represents the A1 quadruped robot developed by Unitree Robotics. It's a lightweight quadruped robot similar to the Go1:

- Robot Type: `RobotType.A1`
- Asset Path: Located in the assets directory
- DOF Count: 12 (3 per leg: hip, thigh, and calf joints)
- Default joint angles:
  - Hip joints: 0.0 radians
  - Thigh joints: 0.8 radians
  - Calf joints: -1.6 radians

The A1 task class handles the creation and control of A1 robot instances in the simulation environment.

Sources: [RL_Environment/tasks/a1.py:13-198](), [RL_Environment/cfg/task/A1.yaml:1-112]()

## Common Robot Components

```mermaid
graph TD
    subgraph "Robot Physical Structure"
        trunk["`trunk`"] --> hipFL["`FL_hip_joint`"]
        trunk --> hipFR["`FR_hip_joint`"]
        trunk --> hipRL["`RL_hip_joint`"]
        trunk --> hipRR["`RR_hip_joint`"]
        
        hipFL --> thighFL["`FL_thigh_joint`"]
        hipFR --> thighFR["`FR_thigh_joint`"]
        hipRL --> thighRL["`RL_thigh_joint`"]
        hipRR --> thighRR["`RR_thigh_joint`"]
        
        thighFL --> calfFL["`FL_calf_joint`"]
        thighFR --> calfFR["`FR_calf_joint`"]
        thighRL --> calfRL["`RL_calf_joint`"]
        thighRR --> calfRR["`RR_calf_joint`"]
        
        calfFL --> footFL["`FL_foot`"]
        calfFR --> footFR["`FR_foot`"]
        calfRL --> footRL["`RL_foot`"]
        calfRR --> footRR["`RR_foot`"]
    end
```

All robot models share a similar structure with the following main components:
- Trunk: Main body structure that houses electronics and serves as the mounting point for legs
- Hip joints: Connect the legs to the trunk, providing rotation around the z-axis
- Thigh joints: Connect the thigh to the hip, providing rotation around the y-axis
- Calf joints: Connect the calf to the thigh, providing rotation around the y-axis
- Feet: Contact points with the ground

The naming convention follows the pattern of {Side}_{Joint}, where:
- FL = Front Left
- FR = Front Right
- RL = Rear Left
- RR = Rear Right

Sources: [RL_Environment/cfg/task/A1.yaml:34-51]()

## Robot-Environment Interaction

The robot models interact with the environment through the following mechanisms:

1. **State Acquisition**: The task classes acquire state tensors from the simulator, including:
   - Actor root state (position, orientation, linear and angular velocities)
   - DOF state (joint positions and velocities)
   - Contact forces

2. **Control**: The task classes apply control signals to the robots through:
   - Direct torque control
   - Model Predictive Control (when bridge_MPC_to_RL is enabled)

3. **Observation and Reward Computation**: The task classes compute:
   - Observations for RL training
   - Rewards based on velocity tracking, energy efficiency, and stability

Sources: [RL_Environment/tasks/aliengo.py:227-350](), [RL_Environment/tasks/go1.py:227-350](), [RL_Environment/tasks/a1.py:227-350]()

## Extending with New Robot Models

To add a new robot model to the framework, you would need to:

1. Create a new task class that inherits from `VecTask`
2. Add the robot type to the `RobotType` enumeration
3. Implement the necessary methods for environment creation and control
4. Register the new task class in the `__init__.py` file

The implementation would follow the pattern established by the existing robot model classes, adapting the physical parameters and configurations to match the new robot's characteristics.

Sources: [RL_Environment/tasks/__init__.py:6-12]()

---

