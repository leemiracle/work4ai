<!-- source: DeepWiki mcp.deepwiki.com · repo silvery107/rl-mpc-locomotion · page 7 Simulation · fetched 2026-12-07 -->

# Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MPC_Controller/robot_runner/RobotRunnerFSM.py](MPC_Controller/robot_runner/RobotRunnerFSM.py)
- [MPC_Controller/robot_runner/RobotRunnerMin.py](MPC_Controller/robot_runner/RobotRunnerMin.py)
- [MPC_Controller/robot_runner/RobotRunnerPolicy.py](MPC_Controller/robot_runner/RobotRunnerPolicy.py)
- [RL_Environment/sim_utils.py](RL_Environment/sim_utils.py)
- [images/Isaac.png](images/Isaac.png)
- [test/MPC_terrain_show.py](test/MPC_terrain_show.py)
- [test/simulator_test.py](test/simulator_test.py)

</details>



This page documents the simulation environment used in the RL-MPC Locomotion framework. The simulation system provides a physics-based virtual environment for testing and training the quadruped robots. It allows for rapid prototyping, development, and evaluation of control algorithms without requiring physical hardware.

For information about the reinforcement learning environment built on top of this simulation, see [Reinforcement Learning](#5). For details about robot models used in simulation, see [Robot Models](#6).

## Overview

The RL-MPC Locomotion project uses NVIDIA's Isaac Gym as its primary simulation environment. Isaac Gym is a GPU-accelerated physics simulation platform that enables fast parallel simulation, making it particularly suitable for reinforcement learning applications.

```mermaid
flowchart TD
    subgraph "Simulation Layer"
        IsaacGym["Isaac Gym"]
        SimUtils["sim_utils.py utility functions"]
        Viewer["Simulation Viewer"]
        Physics["Physics Engine"]
    end
    
    subgraph "Control Layer"
        RobotRunner["RobotRunner Classes"]
        FSM["Finite State Machine"]
        MPC["MPC Controller"]
        LegController["Leg Controller"]
    end
    
    subgraph "State Layer"
        StateEstimator["State Estimator"]
    end
    
    IsaacGym --> |"Provides physics\nand visualization"| Physics
    IsaacGym --> Viewer
    SimUtils --> |"Configures"| IsaacGym
    
    Physics --> |"Joint states\nBody states"| StateEstimator
    StateEstimator --> |"Robot pose\nvelocity"| MPC
    MPC --> |"Desired foot\npositions/forces"| LegController
    LegController --> |"Joint torques"| Physics
    
    RobotRunner --> |"Manages"| FSM
    FSM --> |"State transitions"| MPC
```

Sources: [RL_Environment/sim_utils.py:15-44](), [test/simulator_test.py:16-24]()

## Simulation Setup

### Physics Configuration

The simulation environment is configured with specific physics parameters to accurately model the quadruped robot dynamics. These parameters control aspects like the simulation timestep, gravity, solver iterations, and contact parameters.

```mermaid
flowchart TD
    subgraph "Simulation Configuration"
        SimParams["SimParams"]
        PhysX["PhysX Parameters"]
    end
    
    SimParams --> |"Sets"| CommonParams["Common Parameters:
    - dt (control timestep)
    - substeps (physics steps)
    - gravity
    - up_axis"]
    
    SimParams --> |"Sets"| PhysX
    
    PhysX --> SolverSettings["Solver Settings:
    - solver_type: TGS
    - num_position_iterations: 6
    - num_velocity_iterations: 1"]
    
    PhysX --> ContactSettings["Contact Settings:
    - contact_offset: 0.02
    - rest_offset: 0.0
    - bounce_threshold_velocity: 0.2
    - max_depenetration_velocity: 100.0"]
    
    PhysX --> GpuSettings["GPU Settings:
    - use_gpu: True"]
```

Sources: [RL_Environment/sim_utils.py:16-43]()

### Environment Creation

The simulation environment setup involves several key steps:

1. Acquiring the Isaac Gym instance
2. Creating a simulation with configured physics parameters
3. Adding ground or terrain
4. Loading robot assets
5. Creating environments with robot instances
6. Setting up a viewer for visualization

The following diagram illustrates the typical environment creation process:

```mermaid
sequenceDiagram
    participant Main as "Main Script"
    participant SimUtils as "RL_Environment/sim_utils.py"
    participant Isaac as "Isaac Gym"
    
    Main->>Isaac: acquire_gym()
    Main->>SimUtils: acquire_sim(gym, dt)
    SimUtils->>Isaac: create_sim(...)
    
    Main->>SimUtils: add_ground(gym, sim)
    SimUtils->>Isaac: add_ground(sim, plane_params)
    
    opt Add terrain
        Main->>SimUtils: add_terrain(gym, sim, terrain_type)
        SimUtils->>Isaac: add_triangle_mesh(...)
    end
    
    Main->>SimUtils: create_envs(gym, sim, robot, num_envs, ...)
    SimUtils->>SimUtils: load_asset(gym, sim, robot, fix_base_link)
    SimUtils->>Isaac: load_urdf(sim, ASSET_ROOT, asset_file, ...)
    
    loop For each environment
        SimUtils->>Isaac: create_env(sim, ...)
        SimUtils->>Isaac: create_actor(env, asset, pose, ...)
    end
    
    Main->>SimUtils: add_viewer(gym, sim, env, cam_pos)
    SimUtils->>Isaac: create_viewer(sim, cam_props)
```

Sources: [RL_Environment/sim_utils.py:16-134](), [test/simulator_test.py:21-36]()

## Robot Models and Assets

The simulation supports various quadruped robot models, including Aliengo, A1, and Go1. These models are loaded from URDF files with specific asset options to ensure accurate physical simulation.

| Robot Model | URDF Path | Description |
|-------------|-----------|-------------|
| Aliengo | `assets/aliengo_description/urdf/aliengo.urdf` | Unitree Aliengo quadruped robot |
| A1 | `assets/a1_description/urdf/a1.urdf` | Unitree A1 quadruped robot |
| Go1 | `assets/go1_description/urdf/go1.urdf` | Unitree Go1 quadruped robot |

The asset loading process configures several important properties for simulation:

```mermaid
flowchart TD
    subgraph "Asset Loading"
        LoadAsset["load_asset()"]
        AssetOptions["gymapi.AssetOptions()"]
    end
    
    LoadAsset --> |"Creates"| AssetOptions
    
    AssetOptions --> Mechanics["Mechanical Options:
    - fix_base_link: false/true
    - angular_damping: 0.0
    - linear_damping: 0.0
    - armature: 0.01"]
    
    AssetOptions --> VisualOptions["Visual Options:
    - use_mesh_materials: true
    - flip_visual_attachments: true"]
    
    LoadAsset --> |"Loads URDF with options"| URDFLoader["gym.load_urdf()"]
    
    URDFLoader --> |"Returns"| Asset["Robot Asset"]
```

Sources: [RL_Environment/sim_utils.py:45-71](), [test/MPC_terrain_show.py:30-36]()

## Terrain Generation

The simulation environment supports various terrain types to test robot locomotion capabilities. Terrain generation functions create heightfields that are converted to triangle meshes for simulation.

```mermaid
flowchart LR
    subgraph "Terrain Options"
        Flat["Flat Ground"]
        Slope["Slope Terrain"]
        Stairs["Stairs Terrain"]
        Pyramid["Pyramid Stairs"]
        Random["Random Terrain"]
    end
    
    subgraph "Generation Process"
        HeightField["Create HeightField"]
        Mesh["Convert to Triangle Mesh"]
        Add["Add to Simulation"]
    end
    
    Flat --> |"add_ground()"| Add
    Slope --> |"add_terrain()"| HeightField
    Stairs --> |"add_terrain()"| HeightField
    Pyramid --> |"add_terrain()"| HeightField
    Random --> |"add_random_uniform_terrain()"| HeightField
    
    HeightField --> |"convert_heightfield_to_trimesh()"| Mesh
    Mesh --> |"gym.add_triangle_mesh()"| Add
```

Sources: [RL_Environment/sim_utils.py:136-240](), [test/MPC_terrain_show.py:22-24]()

## Simulation Loop

The core of the simulation is the simulation loop, which steps the physics engine, handles robot control, and updates the visualization. The typical simulation loop follows this structure:

```mermaid
flowchart TD
    SimLoop["Simulation Loop"]
    
    SimLoop --> StepPhysics["gym.simulate(sim)
gym.fetch_results(sim, True)"]
    
    StepPhysics --> GetRobotState["Get Robot State:
- dof_states
- body_states"]
    
    GetRobotState --> RunController["Run Robot Controller:
controller.run(dof_states, body_states, commands)"]
    
    RunController --> ApplyControl["Apply Control:
gym.apply_actor_dof_efforts(env, actor, torques)"]
    
    ApplyControl --> UpdateGraphics["Update Graphics:
1. gym.step_graphics(sim)
2. gym.draw_viewer(viewer, sim, True)
3. gym.sync_frame_time(sim)"]
    
    UpdateGraphics --> |"Loop"| SimLoop
```

Sources: [test/simulator_test.py:46-83](), [test/MPC_terrain_show.py:96-132]()

## Integration with Control System

The simulation environment integrates with the control system through the RobotRunner classes, which manage the control flow and interface between the simulation and controllers.

```mermaid
flowchart TB
    subgraph "Simulation"
        IsaacGym["Isaac Gym"]
        EnvState["Environment State"]
    end
    
    subgraph "Robot Runner Interface"
        RobotRunnerFSM["RobotRunnerFSM"]
        RobotRunnerMin["RobotRunnerMin"]
        RobotRunnerPolicy["RobotRunnerPolicy"]
    end
    
    subgraph "Control Components"
        FSM["Control FSM"]
        MPC["Convex MPC Locomotion"]
        StateEst["State Estimator"]
        LegCtrl["Leg Controller"]
    end
    
    IsaacGym --> |"DOF States"| EnvState
    IsaacGym --> |"Body States"| EnvState
    
    EnvState --> |"Robot State"| RobotRunnerFSM
    EnvState --> |"Robot State"| RobotRunnerMin
    EnvState --> |"Robot State"| RobotRunnerPolicy
    
    RobotRunnerFSM --> |"Initialize"| FSM
    RobotRunnerFSM --> |"Update"| StateEst
    RobotRunnerFSM --> |"Command"| LegCtrl
    
    RobotRunnerMin --> |"Initialize"| MPC
    RobotRunnerMin --> |"Update"| StateEst
    RobotRunnerMin --> |"Command"| LegCtrl
    
    RobotRunnerPolicy --> |"Uses"| FSM
    RobotRunnerPolicy --> |"Uses policy to\ngenerate weights"| MPC
    
    LegCtrl --> |"Joint Torques"| IsaacGym
```

Sources: [MPC_Controller/robot_runner/RobotRunnerFSM.py:7-71](), [MPC_Controller/robot_runner/RobotRunnerMin.py:9-76](), [MPC_Controller/robot_runner/RobotRunnerPolicy.py:15-97]()

## Testing Framework

The simulation environment provides a framework for testing different robot controllers and behaviors. The testing framework includes:

1. Basic robot testing in a flat environment
2. Testing on varied terrains
3. Testing with different control modes and gaits

The following diagram shows the structure of a typical test script using the simulation:

```mermaid
sequenceDiagram
    participant Test as "Test Script"
    participant Sim as "Simulation Environment"
    participant Runner as "Robot Runner"
    participant UI as "User Interface (optional)"
    
    Test->>Sim: Setup (create environments, terrains)
    Test->>Runner: Initialize controller
    
    opt Setup User Input
        Test->>UI: Initialize gamepad
    end
    
    loop Simulation Loop
        Sim->>Sim: Step physics
        
        opt User Input
            UI->>Test: Get commands
        end
        
        Test->>Sim: Get robot state
        Test->>Runner: Run controller with state and commands
        Runner-->>Test: Return joint torques
        Test->>Sim: Apply torques to robot
        
        Sim->>Sim: Update graphics and viewer
    end
    
    Test->>Sim: Cleanup simulation
    
    opt Cleanup UI
        Test->>UI: Stop gamepad
    end
```

Sources: [test/simulator_test.py:46-86](), [test/MPC_terrain_show.py:96-137]()

## Example: Basic Simulation Setup

Here's a simplified example showing the key steps to set up and run a basic simulation:

1. Acquire the Isaac Gym instance and create a simulation
2. Add a ground plane
3. Create environments with robot models
4. Configure the robot joints
5. Run the simulation loop

This structure can be seen in [test/simulator_test.py:21-83]().

## Example: Multi-Robot Terrain Test

For more complex testing, the framework supports multiple robots on various terrains:

1. Set up different terrain types (slope, stairs)
2. Create multiple environments with different robot models
3. Initialize controllers for each robot
4. Run the simulation with user commands (optional)

This pattern is implemented in [test/MPC_terrain_show.py:20-137]().

## Visualization

The simulation provides visualization capabilities through the Isaac Gym viewer. The viewer allows real-time observation of the robot's behavior and can be configured with different camera positions and properties.

![Isaac Gym Visualization](images/Isaac.png)

Sources: [RL_Environment/sim_utils.py:127-134](), [test/simulator_test.py:36]()

---

