<!-- source: DeepWiki mcp.deepwiki.com · repo Skylark0924/Rofunc · page 3 Simulation · fetched 2026-11-13 -->

# Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/simulator/example_LLM_robotics.py](examples/simulator/example_LLM_robotics.py)
- [examples/simulator/example_humanoid_track_traj.py](examples/simulator/example_humanoid_track_traj.py)
- [examples/simulator/example_robot_play.py](examples/simulator/example_robot_play.py)
- [examples/simulator/example_walker_track_traj.py](examples/simulator/example_walker_track_traj.py)
- [rofunc/config/simulator/Bruce.yaml](rofunc/config/simulator/Bruce.yaml)
- [rofunc/config/simulator/CURI.yaml](rofunc/config/simulator/CURI.yaml)
- [rofunc/config/simulator/CURI_LLM.yaml](rofunc/config/simulator/CURI_LLM.yaml)
- [rofunc/config/simulator/Humanoid.yaml](rofunc/config/simulator/Humanoid.yaml)
- [rofunc/config/simulator/QbSoftHand.yaml](rofunc/config/simulator/QbSoftHand.yaml)
- [rofunc/config/simulator/UnitreeH1.yaml](rofunc/config/simulator/UnitreeH1.yaml)
- [rofunc/config/simulator/Walker.yaml](rofunc/config/simulator/Walker.yaml)
- [rofunc/config/simulator/ZJUHumanoid.yaml](rofunc/config/simulator/ZJUHumanoid.yaml)
- [rofunc/simulator/__init__.py](rofunc/simulator/__init__.py)
- [rofunc/simulator/base_sim.py](rofunc/simulator/base_sim.py)
- [rofunc/simulator/curi_sim.py](rofunc/simulator/curi_sim.py)
- [rofunc/simulator/gluon_sim.py](rofunc/simulator/gluon_sim.py)
- [rofunc/simulator/humanoid_sim.py](rofunc/simulator/humanoid_sim.py)
- [rofunc/simulator/multirobot_sim.py](rofunc/simulator/multirobot_sim.py)
- [rofunc/simulator/qbsofthand_sim.py](rofunc/simulator/qbsofthand_sim.py)
- [rofunc/simulator/walker_sim.py](rofunc/simulator/walker_sim.py)
- [rofunc/utils/datalab/poselib/robot_utils/CURI/generate_curi_tpose.py](rofunc/utils/datalab/poselib/robot_utils/CURI/generate_curi_tpose.py)
- [rofunc/utils/datalab/poselib/robot_utils/CURI/optitrack_fbx_to_curi_npy.py](rofunc/utils/datalab/poselib/robot_utils/CURI/optitrack_fbx_to_curi_npy.py)

</details>



The Simulation system in Rofunc provides a framework for creating and running physics-based robot simulations using the Isaac Gym backend. It enables users to create simulated environments where robots can be controlled, trajectories can be executed, and various physical interactions can be simulated. The system serves as a foundation for robot learning algorithms, allowing them to interact with realistic physics simulations for training and evaluation.

## Architecture Overview

The Simulation system is built around a hierarchical architecture with base simulation classes that are extended by robot-specific implementations:

```mermaid
graph TD
    subgraph "Core Components"
        BaseSim["PlaygroundSim"]
        RobotSim["RobotSim"]
        Config["Configuration (YAML)"]
    end

    subgraph "Robot Implementations"
        CURISim["CURISim"]
        HumanoidSim["HumanoidSim"]
        WalkerSim["WalkerSim"]
        QbSoftHandSim["QbSoftHandSim"]
        GluonSim["GluonSim"]
        FrankaSim["FrankaSim"]
        MultiRobotSim["MultiRobotSim"]
    end

    subgraph "Simulation Features"
        TrajExec["Trajectory Execution"]
        Interference["Interference Simulation"]
        Retargeting["Motion Retargeting"]
        CollisionDetection["Collision Detection"]
        Visualization["Visualization"]
    end

    BaseSim --> RobotSim
    RobotSim --> CURISim
    RobotSim --> HumanoidSim
    RobotSim --> WalkerSim
    RobotSim --> QbSoftHandSim
    RobotSim --> GluonSim
    RobotSim --> FrankaSim
    
    Config --> BaseSim
    
    CURISim --> TrajExec
    CURISim --> Interference
    CURISim --> Visualization
    
    HumanoidSim --> TrajExec
    HumanoidSim --> Retargeting
    
    IsaacGym["Isaac Gym API"] --> BaseSim
```

Sources: [rofunc/simulator/base_sim.py:29-139](), [rofunc/simulator/base_sim.py:140-690](), [rofunc/simulator/__init__.py:1-12]()

## Core Simulation Classes

The simulation system is built on two fundamental classes:

### PlaygroundSim

`PlaygroundSim` sets up the basic simulation environment using Isaac Gym:

```mermaid
graph TD
    subgraph "PlaygroundSim Methods"
        init_sim["init_sim()"]
        init_viewer["init_viewer()"]
        init_plane["init_plane()"]
        init_terrain["init_terrain()"]
        init_light["init_light()"]
    end
    
    subgraph "Isaac Gym Components"
        gym["gym (Isaac Gym Instance)"]
        sim["sim (Simulation Instance)"]
        sim_params["sim_params (Physics Properties)"]
        viewer["viewer (Visualization)"]
    end
    
    init_sim --> gym
    init_sim --> sim
    init_sim --> sim_params
    init_viewer --> viewer
    init_terrain --> sim
    init_light --> sim
```

`PlaygroundSim` handles:
- Initializing the Isaac Gym environment
- Configuring simulation parameters (gravity, time step, etc.)
- Setting up the viewer for visualization
- Creating terrain and lighting

Sources: [rofunc/simulator/base_sim.py:29-139]()

### RobotSim

`RobotSim` extends `PlaygroundSim` to provide robot-specific functionality:

```mermaid
graph TD
    subgraph "RobotSim Methods"
        create_env["create_env()"]
        setup_robot_dof_prop["setup_robot_dof_prop()"]
        run_traj_multi_rigid_bodies["run_traj_multi_rigid_bodies()"]
        _setup_attractors["_setup_attractors()"]
        _init_attractor["_init_attractor()"]
        update_robot["update_robot()"]
        add_object["add_object()"]
        add_table["add_table()"]
        show["show()"]
        get_robot_state["get_robot_state()"]
    end
    
    subgraph "Robot Components"
        robot_asset["robot_asset"]
        robot_handles["robot_handles"]
        envs["environments"]
        attractors["attractors"]
        objects["objects"]
    end
    
    create_env --> robot_asset
    create_env --> robot_handles
    create_env --> envs
    setup_robot_dof_prop --> robot_handles
    _init_attractor --> attractors
    _setup_attractors --> _init_attractor
    run_traj_multi_rigid_bodies --> _setup_attractors
    update_robot --> attractors
    add_object --> objects
```

`RobotSim` handles:
- Loading robot assets from URDF/MJCF files
- Creating environments with robot instances
- Setting up robot DOF properties
- Executing trajectories with attractors
- Adding objects for manipulation
- Monitoring and reporting robot states

Sources: [rofunc/simulator/base_sim.py:140-690]()

## Robot-Specific Simulators

The framework provides several specialized robot simulators that extend the base `RobotSim` class:

### CURISim

`CURISim` is designed for the CURI robot with dual arms and mobile base:

```mermaid
graph TD
    subgraph "CURISim Specific Features"
        setup_robot_dof_prop["setup_robot_dof_prop()"]
        add_head_embedded_camera["add_head_embedded_camera()"]
        control_ik["control_ik()"]
        control_osc["control_osc()"]
        run_with_interference["run_traj_multi_rigid_bodies_with_interference()"]
        run_with_text_commands["run_with_text_commands()"]
    end
    
    subgraph "CURI Components"
        left_arm["left_arm_dof_indices"]
        right_arm["right_arm_dof_indices"]
        wheels["summit_wheel_dof_indices"]
        torso["torso_dof_indices"]
        grippers["gripper_dof_indices"]
        softhand["softhand_dof_indices"]
    end
    
    setup_robot_dof_prop --> left_arm
    setup_robot_dof_prop --> right_arm
    setup_robot_dof_prop --> wheels
    setup_robot_dof_prop --> torso
    setup_robot_dof_prop --> grippers
    setup_robot_dof_prop --> softhand
    
    control_ik --> "Inverse Kinematics"
    control_osc --> "Operational Space Control"
    run_with_interference --> "External Force Testing"
    run_with_text_commands --> "Interactive Control"
```

Key features:
- Specialized DOF properties for different robot parts
- Support for both inverse kinematics and operational space control
- Interference simulation for robustness testing
- Head-embedded camera for visual observation
- Text command interface for interactive control

Sources: [rofunc/simulator/curi_sim.py:38-568](), [rofunc/config/simulator/CURI.yaml:1-73]()

### HumanoidSim

`HumanoidSim` provides simulation for humanoid robots:

```mermaid
graph TD
    subgraph "HumanoidSim Features"
        setup_robot_dof_prop["setup_robot_dof_prop()"]
        _get_humanoid_info["_get_humanoid_info()"]
        set_colors_for_parts["set_colors_for_parts()"]
        run_traj["run_traj()"]
    end
    
    subgraph "Humanoid Components"
        body_parts["body parts (hands, upper_body, lower_body)"]
        rb_dict["rigid body dictionary"]
        tpose["T-pose configuration"]
    end
    
    _get_humanoid_info --> rb_dict
    set_colors_for_parts --> body_parts
    run_traj --> "Motion Execution"
```

Key features:
- Full-body motion control
- Custom visualization with different colors for body parts
- Motion retargeting from human motion capture data
- Support for different humanoid models (HOTU, ZJU)

Sources: [rofunc/simulator/humanoid_sim.py:23-122](), [rofunc/config/simulator/Humanoid.yaml:1-72](), [rofunc/config/simulator/ZJUHumanoid.yaml:1-72]()

### WalkerSim

`WalkerSim` provides simulation for Walker robots:

```mermaid
graph TD
    subgraph "WalkerSim Features"
        update_robot["update_robot()"]
        run_traj["run_traj()"]
        show["show()"]
    end
    
    run_traj --> "Trajectory Execution"
    update_robot --> "Pose Updates"
    show --> "Visualization"
```

Key features:
- Simplified control for walker robots
- Trajectory execution for limbs
- Visual observation capabilities

Sources: [rofunc/simulator/walker_sim.py:21-79](), [rofunc/config/simulator/Walker.yaml:1-64]()

## Configuration System

Simulation environments are configured using YAML files:

```mermaid
graph TD
    subgraph "Configuration System"
        YAMLFiles["YAML Config Files"]
        get_sim_config["get_sim_config()"]
        SimulatorInstance["Simulator Instance"]
    end
    
    subgraph "Configuration Sections"
        PhysicsEngine["physics_engine: 'physx'/'flex'"]
        Environment["env: numEnvs, envSpacing, etc."]
        RobotAsset["asset: assetFile, init_pose, etc."]
        ObjectAsset["object_asset: object definitions"]
        SimParams["sim: dt, gravity, physx settings"]
    end
    
    YAMLFiles --> get_sim_config
    get_sim_config --> SimulatorInstance
    YAMLFiles --> PhysicsEngine
    YAMLFiles --> Environment
    YAMLFiles --> RobotAsset
    YAMLFiles --> ObjectAsset
    YAMLFiles --> SimParams
```

Key configuration files:
- `CURI.yaml` - Configuration for CURI robot simulation
- `Humanoid.yaml` - Configuration for humanoid robot simulation
- `Walker.yaml` - Configuration for walker robot simulation
- `ZJUHumanoid.yaml` - Configuration for ZJU humanoid robot
- `UnitreeH1.yaml` - Configuration for Unitree H1 robot

Each configuration file includes:
- Physics engine selection (PhysX or Flex)
- Device settings (CUDA, graphics)
- Environment parameters (number of environments, spacing)
- Robot asset information (file paths, initial poses)
- Object and table properties
- Simulation parameters (time step, gravity, collision settings)

Sources: [rofunc/config/simulator/CURI.yaml:1-73](), [rofunc/config/simulator/Humanoid.yaml:1-72](), [rofunc/config/simulator/Walker.yaml:1-64](), [rofunc/config/simulator/ZJUHumanoid.yaml:1-72](), [rofunc/config/simulator/UnitreeH1.yaml:1-69]()

## Trajectory Execution

The simulation system provides a robust framework for executing trajectories:

```mermaid
graph TD
    subgraph "Trajectory Execution"
        run_traj_multi_rigid_bodies["run_traj_multi_rigid_bodies()"]
        _setup_attractors["_setup_attractors()"]
        _init_attractor["_init_attractor()"]
        update_robot["update_robot()"]
    end
    
    subgraph "Components"
        traj["trajectory data"]
        attr_rbs["attracted rigid bodies"]
        attr_types["attractor types"]
        attractor_handles["attractor handles"]
        geometry["visualization geometry"]
    end
    
    traj --> run_traj_multi_rigid_bodies
    attr_rbs --> run_traj_multi_rigid_bodies
    attr_types --> run_traj_multi_rigid_bodies
    run_traj_multi_rigid_bodies --> _setup_attractors
    _setup_attractors --> _init_attractor
    _init_attractor --> attractor_handles
    _init_attractor --> geometry
    update_robot --> attractor_handles
```

Key methods:
- `_init_attractor()` - Creates an attractor for a specific rigid body
- `_setup_attractors()` - Sets up attractors for multiple rigid bodies
- `update_robot()` - Updates robot pose based on the trajectory
- `run_traj_multi_rigid_bodies()` - Main method for running trajectories

Key capabilities:
- Precise control of multiple rigid bodies simultaneously
- Support for different attractor types (position, rotation, or both)
- Visualization of trajectory paths with axes and spheres
- Object manipulation during trajectory execution

Sources: [rofunc/simulator/base_sim.py:318-373](), [rofunc/simulator/base_sim.py:649-672](), [rofunc/simulator/base_sim.py:692-768]()

## Interference Simulation

The system allows testing robot robustness by applying external forces:

```mermaid
graph TD
    subgraph "Interference Simulation"
        run_with_interference["run_traj_multi_rigid_bodies_with_interference()"]
        apply_forces["apply_rigid_body_force_tensors()"]
        apply_efforts["apply_actor_dof_efforts()"]
        monitor_response["get_robot_state()"]
    end
    
    subgraph "Interference Modes"
        actor_dof_efforts["actor_dof_efforts"]
        body_forces["body_forces"]
        body_force_at_pos["body_force_at_pos"]
    end
    
    run_with_interference --> apply_forces
    run_with_interference --> apply_efforts
    run_with_interference --> monitor_response
    
    actor_dof_efforts --> apply_efforts
    body_forces --> apply_forces
```

Key capabilities:
- Applying controlled forces to specific robot bodies
- Applying torques to specific joints
- Different interference modes (DOF efforts, body forces)
- Monitoring and recording robot responses to interferences

Sources: [rofunc/simulator/curi_sim.py:270-364](), [rofunc/simulator/gluon_sim.py:81-168]()

## Motion Capture Integration

The simulation system integrates with motion capture data:

```mermaid
graph TD
    subgraph "Motion Capture Integration"
        motion_from_fbx["motion_from_fbx()"]
        motion_retargeting["motion_retargeting()"]
        _run_sim["_run_sim()"]
    end
    
    subgraph "Motion Components"
        fbx_file["OptiTrack FBX file"]
        skeleton_motion["SkeletonMotion"]
        retarget_config["retargeting configuration"]
        target_motion["retargeted motion"]
        dof_states["robot DOF states"]
    end
    
    fbx_file --> motion_from_fbx
    motion_from_fbx --> skeleton_motion
    skeleton_motion --> motion_retargeting
    retarget_config --> motion_retargeting
    motion_retargeting --> target_motion
    target_motion --> _run_sim
    _run_sim --> dof_states
```

Key features:
- Importing motion capture data from OptiTrack and Xsens
- Converting to SkeletonMotion format
- Retargeting motion to different robot skeletons
- Executing retargeted motion in simulation

Sources: [rofunc/utils/datalab/poselib/robot_utils/CURI/optitrack_fbx_to_curi_npy.py:36-190]()

## Usage Examples

Here's a basic example of how to use the simulation system to execute a trajectory:

```python
import numpy as np
import rofunc as rf

# Load trajectories
traj_l = np.load('path/to/trajectory_left.npy')
traj_r = np.load('path/to/trajectory_right.npy')

# Initialize simulator
args = rf.config.get_sim_config("Walker")
walker_sim = rf.sim.WalkerSim(args)

# Execute trajectory
walker_sim.run_traj(
    traj=[traj_r, traj_l],
    attracted_rigid_bodies=["left_limb_l7", "right_limb_l7"],
    update_freq=0.001
)
```

For more complex interactions, such as LLM-controlled robotics:

```python
import rofunc as rf

# Load configuration for CURI robot
args = rf.config.get_sim_config("CURI_LLM")
curi_sim = rf.sim.CURISim(args)

# Run interactive text command mode
curi_sim.run_with_text_commands()
```

Sources: [examples/simulator/example_walker_track_traj.py:1-28](), [examples/simulator/example_LLM_robotics.py:1-24]()

## Integration with Other Rofunc Systems

The Simulation system integrates with other components in the Rofunc framework:

```mermaid
graph TD
    subgraph "Rofunc Systems"
        Simulation["Simulation"]
        Learning["Learning (RL/IL)"]
        DataCollection["Data Collection"]
        Planning["Planning & Control"]
    end
    
    DataCollection -->|"Motion Capture Data"| Simulation
    Learning -->|"Training Environments"| Simulation
    Simulation -->|"Physics-based Evaluation"| Learning
    Simulation -->|"Trajectory Execution"| Planning
```

Key integrations:
- Reinforcement learning algorithms use simulation for training and evaluation
- Motion capture data is processed and retargeted to simulated robots
- Imitation learning can utilize demonstrations recorded in simulation
- Planning algorithms can test trajectories in physics-based simulation

Sources: [rofunc/simulator/__init__.py:1-12]()

---

