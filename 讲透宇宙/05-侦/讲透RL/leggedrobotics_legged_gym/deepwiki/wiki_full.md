# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/base/legged_robot.py](legged_gym/envs/base/legged_robot.py)
- [legged_gym/envs/base/legged_robot_config.py](legged_gym/envs/base/legged_robot_config.py)
- [legged_gym/utils/terrain.py](legged_gym/utils/terrain.py)

</details>



## Purpose and Scope

The `legged_gym` repository provides a reinforcement learning framework for training legged robot locomotion policies in physics simulation. It is built on the NVIDIA Isaac Gym simulator and offers a highly parallel training environment that can simulate thousands of robot instances simultaneously. This framework focuses on training quadrupedal and bipedal robots to navigate various terrains while maintaining balance and following velocity commands.

This page provides a high-level overview of the entire system architecture. For detailed information about specific components like the reward system or terrain generation, please refer to their dedicated pages ([Core Environment System](#2), [Terrain Generation](#3), [Configuration System](#4)).

Sources: [legged_gym/envs/base/legged_robot.py:51-77](legged_gym/envs/base/legged_robot.py:51-77)

## System Architecture

```mermaid
flowchart TD
    subgraph "Isaac Gym Simulation"
        Physics["Physics Simulation"]
        Assets["Robot Assets/URDF"]
        TerrainGen["Terrain Generation"]
    end

    subgraph "Core Classes"
        LeggedRobot["LeggedRobot Class"] --> BaseTask["BaseTask"]
        LeggedRobotCfg["LeggedRobotCfg"] --> BaseConfig["BaseConfig"]
        LeggedRobotCfgPPO["LeggedRobotCfgPPO"] --> BaseConfig
    end

    subgraph "Robot Implementations"
        A1["A1Robot"]
        AnymalB["AnymalB Robot"]
        AnymalC["AnymalC Robot"]
        Cassie["Cassie Robot"]
    end

    subgraph "Training"
        PPO["PPO Algorithm"]
        Runner["OnPolicyRunner"]
    end
    
    A1 & AnymalB & AnymalC & Cassie --> LeggedRobot
    LeggedRobot --> TerrainGen
    LeggedRobot --> Physics
    LeggedRobot --> Assets
    LeggedRobotCfg --> LeggedRobot
    LeggedRobotCfgPPO --> PPO
    PPO --> Runner
    Runner --> LeggedRobot
```

Sources: [legged_gym/envs/base/legged_robot.py:51-77](legged_gym/envs/base/legged_robot.py:51-77), [legged_gym/envs/base/legged_robot_config.py:33-201](legged_gym/envs/base/legged_robot_config.py:33-201), [legged_gym/envs/base/legged_robot_config.py:202-244](legged_gym/envs/base/legged_robot_config.py:202-244)

## Core Components

The framework consists of several key components that work together to enable efficient training of legged robot policies:

### 1. LeggedRobot Base Class

The `LeggedRobot` class serves as the core environment implementation. It inherits from `BaseTask` and handles:
- Environment creation and simulation
- State observation and action processing
- Reward computation
- Terrain interaction
- Domain randomization

Sources: [legged_gym/envs/base/legged_robot.py:51-77](legged_gym/envs/base/legged_robot.py:51-77)

### 2. Terrain System

The `Terrain` class generates procedural terrains for training robots, including:
- Various terrain types (slopes, stairs, obstacles, stepping stones, gaps)
- Heightfield and trimesh representations
- Curriculum learning for progressive difficulty
- Randomized terrain generation

Sources: [legged_gym/utils/terrain.py:38-165](legged_gym/utils/terrain.py:38-165)

### 3. Configuration System

A hierarchical configuration system for setting up simulation and training parameters:
- `LeggedRobotCfg`: Configures the simulation environment, robot properties, and reward functions
- `LeggedRobotCfgPPO`: Configures the PPO training algorithm parameters

Sources: [legged_gym/envs/base/legged_robot_config.py:33-201](legged_gym/envs/base/legged_robot_config.py:33-201), [legged_gym/envs/base/legged_robot_config.py:202-244](legged_gym/envs/base/legged_robot_config.py:202-244)

### 4. Robot Implementations

Robot-specific implementations that extend `LeggedRobot`:
- A1 Quadruped (Unitree)
- Anymal B and C (ANYbotics)
- Cassie Bipedal Robot (Agility Robotics)

## Environment and Learning Architecture

```mermaid
classDiagram
    BaseTask <|-- LeggedRobot
    LeggedRobot <|-- A1Robot
    LeggedRobot <|-- AnymalBRobot
    LeggedRobot <|-- AnymalCRobot
    LeggedRobot <|-- CassieRobot
    
    BaseConfig <|-- LeggedRobotCfg
    BaseConfig <|-- LeggedRobotCfgPPO
    
    class LeggedRobot {
        +cfg: LeggedRobotCfg
        +terrain: Terrain
        +step(actions)
        +reset_idx(env_ids)
        +compute_reward()
        +compute_observations()
        +check_termination()
        +create_sim()
        +_compute_torques(actions)
    }
    
    class LeggedRobotCfg {
        +env
        +terrain
        +commands
        +control
        +asset
        +rewards
        +normalization
        +domain_rand
    }
    
    class LeggedRobotCfgPPO {
        +policy
        +algorithm
        +runner
    }
```

Sources: [legged_gym/envs/base/legged_robot.py:51-137](legged_gym/envs/base/legged_robot.py:51-137), [legged_gym/envs/base/legged_robot_config.py:33-201](legged_gym/envs/base/legged_robot_config.py:33-201), [legged_gym/envs/base/legged_robot_config.py:202-244](legged_gym/envs/base/legged_robot_config.py:202-244)

## Simulation and Training Loop

The framework implements a standard reinforcement learning loop with some additions specific to legged locomotion:

```mermaid
sequenceDiagram
    participant Runner as OnPolicyRunner
    participant Env as LeggedRobot
    participant Physics as IsaacGym
    
    Runner->>Env: step(actions)
    loop For each decimation step
        Env->>Env: _compute_torques(actions)
        Env->>Physics: set_dof_actuation_force_tensor
        Env->>Physics: simulate()
    end
    
    Env->>Env: post_physics_step()
    Note over Env: Update base velocity, orientation
    Env->>Env: check_termination()
    Env->>Env: compute_reward()
    Env->>Env: reset_idx(terminated_envs)
    Env->>Env: compute_observations()
    Env-->>Runner: return observations, rewards, resets, extras
    
    Runner->>Runner: Process experience
    Runner->>Runner: Update policy with PPO
```

Sources: [legged_gym/envs/base/legged_robot.py:79-103](legged_gym/envs/base/legged_robot.py:79-103), [legged_gym/envs/base/legged_robot.py:105-137](legged_gym/envs/base/legged_robot.py:105-137)

## Observation and Action System

### Observations

The observation vector consists of:
- Base linear velocity (in base frame)
- Base angular velocity (in base frame)
- Projected gravity vector (in base frame)
- Command velocities
- Joint positions (relative to default pose)
- Joint velocities
- Previous actions
- Terrain height measurements (optional)

### Actions

The robot can be controlled via:
- Position control (P)
- Velocity control (V)
- Torque control (T)

Actions are processed through the `_compute_torques` method which converts them to joint torques for application in the physics simulation.

Sources: [legged_gym/envs/base/legged_robot.py:209-226](legged_gym/envs/base/legged_robot.py:209-226), [legged_gym/envs/base/legged_robot.py:353-375](legged_gym/envs/base/legged_robot.py:353-375)

## Reward System

The framework includes a modular reward system with components that can be enabled or disabled through configuration:

| Reward Component | Purpose |
|-----------------|---------|
| Tracking Linear Velocity | Rewards following commanded x-y velocity |
| Tracking Angular Velocity | Rewards following commanded yaw velocity |
| Linear Velocity Z | Penalizes vertical movement |
| Angular Velocity XY | Penalizes roll and pitch movement |
| Base Height | Rewards maintaining a specific base height |
| Orientation | Penalizes non-flat orientation |
| Torques | Penalizes high joint torques |
| Joint Velocity | Penalizes high joint velocities |
| Collisions | Penalizes body collisions with terrain |
| Joint Limits | Penalizes proximity to joint limits |
| Feet Air Time | Rewards steps with appropriate timing |

The reward system is flexible and allows for the customization of each component's weight to shape the learning process for different robots and tasks.

Sources: [legged_gym/envs/base/legged_robot.py:190-207](legged_gym/envs/base/legged_robot.py:190-207), [legged_gym/envs/base/legged_robot.py:544-567](legged_gym/envs/base/legged_robot.py:544-567), [legged_gym/envs/base/legged_robot.py:816-906](legged_gym/envs/base/legged_robot.py:816-906)

## Terrain Generation System

```mermaid
flowchart TD
    TerrainCfg["Terrain Configuration"] --> Terrain["Terrain Object"]
    Terrain --> TerrainMode{"Generation Mode"}
    TerrainMode -- "Curriculum" --> CurriculumGen["Curriculum-based"]
    TerrainMode -- "Selected" --> SelectedGen["Specific Terrain Type"]
    TerrainMode -- "Random" --> RandomGen["Randomized"]
    
    CurriculumGen & SelectedGen & RandomGen --> TerrainType{"Terrain Types"}
    TerrainType -- "Slope" --> SlopeTerrain["Sloped Terrain"]
    TerrainType -- "Stairs" --> StairsTerrain["Stairs Terrain"]
    TerrainType -- "Obstacles" --> ObstaclesTerrain["Obstacles Terrain"]
    TerrainType -- "Stepping Stones" --> StonesTerrain["Stepping Stones"]
    TerrainType -- "Gap" --> GapTerrain["Gap Terrain"]
    TerrainType -- "Pit" --> PitTerrain["Pit Terrain"]
    
    SlopeTerrain & StairsTerrain & ObstaclesTerrain & StonesTerrain & GapTerrain & PitTerrain --> HeightField["Height Field"]
    
    HeightField --> TrimeshConverter["Convert to Trimesh (optional)"]
```

Sources: [legged_gym/utils/terrain.py:38-165](legged_gym/utils/terrain.py:38-165), [legged_gym/utils/terrain.py:166-188](legged_gym/utils/terrain.py:166-188)

## Domain Randomization

The framework includes several domain randomization techniques to improve policy robustness:

- Randomization of friction coefficients
- Random pushes applied to the robot
- Optional randomization of base mass
- Observation noise

Sources: [legged_gym/envs/base/legged_robot.py:254-277](legged_gym/envs/base/legged_robot.py:254-277), [legged_gym/envs/base/legged_robot.py:414-419](legged_gym/envs/base/legged_robot.py:414-419), [legged_gym/envs/base/legged_robot.py:455-478](legged_gym/envs/base/legged_robot.py:455-478)

## Curriculum Learning

The framework supports curriculum learning for both:

1. **Terrain Difficulty**: Progressively increases terrain complexity as the robot improves
2. **Command Ranges**: Gradually increases the range of velocity commands as performance improves

Sources: [legged_gym/envs/base/legged_robot.py:421-453](legged_gym/envs/base/legged_robot.py:421-453)

---

# Page: Core Environment System

# Core Environment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/base/legged_robot.py](legged_gym/envs/base/legged_robot.py)

</details>



The Core Environment System provides the foundation for all robot simulations in the legged_gym framework. This document details the `LeggedRobot` class, which serves as the base class for all robot implementations and handles physics simulation, robot control, rewards, and observations. For specific robot implementations, refer to [Robot Implementations](#5), and for terrain generation details, see [Terrain Generation](#3).

## Overview

The `LeggedRobot` class inherits from `BaseTask` and implements the simulation environment for training legged robots in Isaac Gym. It handles the entire lifecycle of the simulation environment including:

1. Environment creation and setup
2. Physics simulation steps
3. Robot control
4. Observation generation
5. Reward computation
6. Episode termination and reset

```mermaid
classDiagram
    BaseTask <|-- LeggedRobot
    LeggedRobot <|-- A1Robot
    LeggedRobot <|-- AnymalBRobot
    LeggedRobot <|-- AnymalCRobot
    LeggedRobot <|-- CassieRobot
    
    class BaseTask {
        +sim
        +gym
        +viewer
        +create_sim()
    }
    
    class LeggedRobot {
        +cfg: LeggedRobotCfg
        +terrain: Terrain
        +step(actions)
        +post_physics_step()
        +compute_reward()
        +reset_idx(env_ids)
        +compute_observations()
        +_compute_torques(actions)
    }
    
    class A1Robot {
        +specific A1 methods
    }
    
    class AnymalBRobot {
        +specific Anymal B methods
    }
    
    class AnymalCRobot {
        +specific Anymal C methods
    }
    
    class CassieRobot {
        +specific Cassie methods
    }
```

Sources: [legged_gym/envs/base/legged_robot.py:51-52]()

## Environment Initialization

The `LeggedRobot` class is initialized with configuration parameters that define the simulation properties, robot model, terrain, and reward functions.

```mermaid
flowchart TD
    subgraph "Environment Initialization"
        A["__init__"] --> B["_parse_cfg"]
        B --> C["BaseTask.__init__"]
        C --> D["create_sim"]
        D --> E["_create_ground_plane/_create_heightfield/_create_trimesh"]
        D --> F["_create_envs"]
        F --> G["_init_buffers"]
        G --> H["_prepare_reward_function"]
    end
    
    subgraph "Environment Setup Components"
        F --> F1["Load Robot Asset"]
        F --> F2["Process DOF Properties"]
        F --> F3["Process Rigid Shape Properties"]
        F --> F4["Create Actors in Environments"]
        F --> F5["Store Body Indices"]
    end
```

Sources: [legged_gym/envs/base/legged_robot.py:52-77](), [legged_gym/envs/base/legged_robot.py:228-245](), [legged_gym/envs/base/legged_robot.py:614-700]()

The initialization process includes:

1. Parsing the configuration
2. Creating the simulation (including terrain)
3. Creating multiple environments with robot instances 
4. Initializing buffers for simulation states
5. Preparing reward functions

The environment can handle multiple parallel simulations, which accelerates training by allowing the policy to gather experience from many robots simultaneously.

## Simulation Loop

The core of the environment system is the simulation loop, which is executed through the `step()` method. This method takes actions from the policy, applies them to the robots, simulates physics, and returns observations, rewards, and termination signals.

```mermaid
sequenceDiagram
    participant Agent as "Agent/Policy"
    participant LR as "LeggedRobot"
    participant Isaac as "Isaac Gym Physics"
    
    Agent->>LR: step(actions)
    LR->>LR: Clip actions
    loop For each decimation step
        LR->>LR: _compute_torques(actions)
        LR->>Isaac: set_dof_actuation_force_tensor
        LR->>Isaac: simulate()
    end
    LR->>LR: post_physics_step()
    LR->>LR: check_termination()
    LR->>LR: compute_reward()
    LR->>LR: reset_idx(terminated_envs)
    LR->>LR: compute_observations()
    LR->>Agent: return obs, privileged_obs, reward, reset, extras
```

Sources: [legged_gym/envs/base/legged_robot.py:79-103](), [legged_gym/envs/base/legged_robot.py:105-137]()

Key steps in the simulation loop:

1. **Action Processing**: Actions from the policy are clipped and scaled.
2. **Torque Computation**: Actions are converted into joint torques based on the control type.
3. **Physics Simulation**: The physics engine simulates several timesteps.
4. **Post-Physics Processing**: Updates internal state, computes rewards, and handles terminations.
5. **Observation Computation**: Generates observations for the policy.

## Control System

The environment supports multiple control modes for converting policy actions into joint torques:

```mermaid
flowchart LR
    subgraph "Control System"
        Actions["Policy Actions"] --> Scale["Scale Actions"]
        Scale --> ControlType{"Control Type"}
        ControlType -- "P" --> PControl["Position Control"]
        ControlType -- "V" --> VControl["Velocity Control"]
        ControlType -- "T" --> TControl["Torque Control"]
        
        PControl --> PD["PD Controller"]
        VControl --> PD
        TControl --> DirectTorque["Direct Torque"]
        
        PD --> Torques["Joint Torques"]
        DirectTorque --> Torques
        
        Torques --> Clip["Clip to Torque Limits"]
    end
```

Sources: [legged_gym/envs/base/legged_robot.py:353-375]()

The control modes include:
- **Position (P)**: PD controller tracking a position target
- **Velocity (V)**: PD controller tracking a velocity target
- **Torque (T)**: Direct torque control

## Observation System

The `compute_observations()` method creates observations that the policy uses to determine its actions.

The standard observation vector includes:

| Component | Description | Scale |
|-----------|-------------|-------|
| Base Linear Velocity | Robot base linear velocity in base frame | `lin_vel` scale |
| Base Angular Velocity | Robot base angular velocity in base frame | `ang_vel` scale |
| Projected Gravity | Gravity vector projected in base frame | 1.0 |
| Commands | Desired velocities (x, y, yaw) | `commands_scale` |
| Joint Positions | Current joint positions relative to default | `dof_pos` scale |
| Joint Velocities | Current joint velocities | `dof_vel` scale |
| Previous Actions | Actions from last step | 1.0 |
| Height Measurements | Terrain height samples (if enabled) | `height_measurements` scale |

Sources: [legged_gym/envs/base/legged_robot.py:209-226]()

## Reward System

The reward system is modular and customizable through the configuration. Each reward component can be weighted differently to shape the policy's behavior.

```mermaid
flowchart TD
    subgraph "Reward System"
        ComputeReward["compute_reward()"] --> R1["_reward_tracking_lin_vel"]
        ComputeReward --> R2["_reward_tracking_ang_vel"]
        ComputeReward --> R3["_reward_lin_vel_z"]
        ComputeReward --> R4["_reward_ang_vel_xy"]
        ComputeReward --> R5["_reward_orientation"]
        ComputeReward --> R6["_reward_torques"]
        ComputeReward --> R7["_reward_dof_vel"]
        ComputeReward --> R8["_reward_dof_acc"]
        ComputeReward --> R9["_reward_action_rate"]
        ComputeReward --> R10["_reward_collision"]
        ComputeReward --> R11["_reward_feet_air_time"]
        
        R1 --> WeightedSum["Weighted Sum"]
        R2 --> WeightedSum
        R3 --> WeightedSum
        R4 --> WeightedSum
        R5 --> WeightedSum
        R6 --> WeightedSum
        R7 --> WeightedSum
        R8 --> WeightedSum
        R9 --> WeightedSum
        R10 --> WeightedSum
        R11 --> WeightedSum
        
        WeightedSum --> ClipPositive["Clip to Positive (optional)"]
        ClipPositive --> AddTerminal["Add Terminal Reward"]
    end
```

Sources: [legged_gym/envs/base/legged_robot.py:190-207](), [legged_gym/envs/base/legged_robot.py:816-906]()

Major reward components include:

1. **Command Tracking**: Rewards for following velocity commands
2. **Energy Efficiency**: Penalties for high torques, joint velocities, and accelerations
3. **Stability**: Penalties for non-flat orientation and excessive vertical movement
4. **Smoothness**: Penalties for jerky motions and sudden action changes
5. **Natural Gait**: Rewards for appropriate feet air time and penalties for stumbling

## Reset and Termination

The environment handles episode termination and resets terminated environments.

```mermaid
flowchart TD
    subgraph "Termination and Reset"
        CheckTermination["check_termination()"] --> Criteria{{"Termination Criteria"}}
        Criteria -- "Contact on Termination Bodies" --> ResetFlag["Set Reset Flag"]
        Criteria -- "Episode Timeout" --> TimeoutFlag["Set Timeout Flag"]
        
        ResetFlag --> ResetIdx["reset_idx(env_ids)"]
        TimeoutFlag --> ResetIdx
        
        ResetIdx --> ResetRobot["Reset Robot State"]
        ResetRobot --> ResetDofs["_reset_dofs()"]
        ResetRobot --> ResetRoot["_reset_root_states()"]
        ResetRobot --> ResampleCmds["_resample_commands()"]
        
        ResetIdx --> ResetBuffers["Reset Buffers"]
        ResetIdx --> LogEpisode["Log Episode Info"]
    end
```

Sources: [legged_gym/envs/base/legged_robot.py:138-144](), [legged_gym/envs/base/legged_robot.py:145-188]()

Termination occurs when:
- A prohibited body part contacts the ground
- Maximum episode length is reached

During reset, the environment:
1. Resets robot joint positions and velocities
2. Resets robot base position and orientation
3. Samples new command targets
4. Updates curriculum if enabled
5. Resets internal buffers and logs episode statistics

## Domain Randomization

The environment supports domain randomization to improve policy robustness:

| Randomization | Description | Method |
|---------------|-------------|--------|
| Friction | Randomizes ground friction | `_process_rigid_shape_props()` |
| Base Mass | Adds random mass to the robot base | `_process_rigid_body_props()` |
| External Pushes | Applies random forces to the robot | `_push_robots()` |
| Initial State | Randomizes initial joint positions | `_reset_dofs()` |
| Observation Noise | Adds noise to observations | Via noise scaling vector |

Sources: [legged_gym/envs/base/legged_robot.py:254-277](), [legged_gym/envs/base/legged_robot.py:307-318](), [legged_gym/envs/base/legged_robot.py:414-419](), [legged_gym/envs/base/legged_robot.py:377-391](), [legged_gym/envs/base/legged_robot.py:455-478]()

## Command System

The environment uses a command system to specify desired velocities for the robot:

```mermaid
flowchart LR
    subgraph "Command System"
        ResampleCmds["_resample_commands()"] --> Sample["Sample from Command Ranges"]
        Sample --> Lin_X["Linear Velocity X"]
        Sample --> Lin_Y["Linear Velocity Y"]
        Sample --> Ang_Z["Angular Velocity Yaw"]
        
        Curriculum["update_command_curriculum()"] --> TrackingReward["Check Tracking Reward"]
        TrackingReward -- "Good Performance" --> ExpandRange["Expand Command Range"]
        
        PostPhysStep["_post_physics_step_callback()"] --> ResampleCheck{"Time to Resample?"}
        ResampleCheck -- "Yes" --> ResampleCmds
    end
```

Sources: [legged_gym/envs/base/legged_robot.py:337-352](), [legged_gym/envs/base/legged_robot.py:443-453](), [legged_gym/envs/base/legged_robot.py:320-336]()

Key aspects:
1. Commands represent target velocities (x, y, yaw)
2. Commands are periodically resampled during episodes
3. The command range can expand through curriculum learning based on performance

## Terrain Integration

The Core Environment System integrates with the Terrain Generation system for diverse training scenarios:

```mermaid
flowchart TD
    subgraph "Terrain Integration"
        CreateSim["create_sim()"] --> TerrainCheck{"Terrain Type"}
        TerrainCheck -- "plane" --> CreatePlane["_create_ground_plane()"]
        TerrainCheck -- "heightfield" --> CreateHF["_create_heightfield()"]
        TerrainCheck -- "trimesh" --> CreateTri["_create_trimesh()"]
        
        CreateHF & CreateTri --> TerrainObj["terrain object"]
        
        TerrainObj --> EnvOrigins["_get_env_origins()"]
        EnvOrigins --> PlaceRobots["Place robots at terrain origins"]
        
        ResetIdx["reset_idx()"] --> CurriculumCheck{"Curriculum Enabled?"}
        CurriculumCheck -- "Yes" --> UpdateCurriculum["_update_terrain_curriculum()"]
        UpdateCurriculum --> ProgressCheck{"Robot Progress"}
        ProgressCheck -- "Good progress" --> HarderTerrain["Move to harder terrain"]
        ProgressCheck -- "Poor progress" --> EasierTerrain["Move to easier terrain"]
    end
```

Sources: [legged_gym/envs/base/legged_robot.py:228-245](), [legged_gym/envs/base/legged_robot.py:569-612](), [legged_gym/envs/base/legged_robot.py:701-726](), [legged_gym/envs/base/legged_robot.py:421-442]()

Key aspects:
1. Supports multiple terrain types (plane, heightfield, trimesh)
2. Places robots at appropriate starting positions on the terrain
3. Implements curriculum learning by progressing to more difficult terrains based on performance

## Configuration System Integration

The Core Environment System is highly configurable through the `LeggedRobotCfg` class. Important configuration categories include:

| Category | Description | Example Parameters |
|----------|-------------|-------------------|
| `env` | Basic environment settings | Episode length, spacing |
| `terrain` | Terrain configuration | Mesh type, friction, curriculum |
| `commands` | Command generation | Velocity ranges, resampling time |
| `init_state` | Initial robot state | Default joint angles, base position |
| `control` | Robot control parameters | Control type, action scale, PD gains |
| `asset` | Robot asset settings | URDF path, physics properties |
| `rewards` | Reward function settings | Component scales, targets |
| `normalization` | Input/output normalization | Observation scales, action clipping |
| `domain_rand` | Randomization settings | Friction range, push forces |

Sources: [legged_gym/envs/base/legged_robot.py:65-70](), [legged_gym/envs/base/legged_robot.py:728-739]()

## Complete Environment Lifecycle

The following diagram illustrates the complete lifecycle of the environment:

```mermaid
stateDiagram-v2
    [*] --> Initialization
    Initialization --> Ready
    
    Ready --> StepLoop: step(actions)
    StepLoop --> PhysicsStep: For each decimation step
    PhysicsStep --> PhysicsStep: Loop until decimation complete
    PhysicsStep --> PostPhysics: post_physics_step()
    
    PostPhysics --> CheckTermination: check_termination()
    CheckTermination --> ComputeReward: compute_reward()
    ComputeReward --> CheckReset: Check reset_buf
    
    CheckReset --> Reset: If reset needed
    Reset --> ComputeObservations: compute_observations()
    CheckReset --> ComputeObservations: If no reset needed
    
    ComputeObservations --> Ready: Return results
    
    Ready --> [*]: Close simulation
```

Sources: [legged_gym/envs/base/legged_robot.py:79-103](), [legged_gym/envs/base/legged_robot.py:105-137]()

## Summary

The Core Environment System provides:

1. A flexible foundation for simulating and training various legged robots
2. Realistic physics simulation through Isaac Gym
3. Customizable observation and reward functions
4. Support for curriculum learning and domain randomization
5. Efficient parallel simulation for accelerated training

The system is designed to be extended for specific robot implementations, as evidenced by the derived classes for A1, Anymal, and Cassie robots.

---

# Page: Observation and Action Space

# Observation and Action Space

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/base/legged_robot.py](legged_gym/envs/base/legged_robot.py)
- [legged_gym/envs/base/legged_robot_config.py](legged_gym/envs/base/legged_robot_config.py)

</details>



This page documents the observation and action spaces used by the Legged Gym environment system. It provides details on how observations are structured, what they represent, and how actions are processed to control the robots in simulation. For information about how rewards are calculated based on these observations and actions, see [Reward System](#2.2).

## Observation Space

The observation space represents the robot's state information provided to the policy during training and inference. It's a vector combining proprioceptive feedback, command signals, and optional exteroceptive sensing.

### Observation Vector Structure

The observation vector is composed of the following components:

```mermaid
flowchart LR
    subgraph "Observation Vector"
        direction LR
        A["Base Linear Velocity [0:2]"] --> B["Base Angular Velocity [3:5]"]
        B --> C["Projected Gravity [6:8]"]
        C --> D["Command Signals [9:11]"]
        D --> E["Joint Position Errors [12:23]"]
        E --> F["Joint Velocities [24:35]"]
        F --> G["Previous Actions [36:47]"]
        G --> H["Height Measurements [48:234] (optional)"]
    end
```

Sources: [legged_gym/envs/base/legged_robot.py:212-226](legged_gym/envs/base/legged_robot.py:212-226), [legged_gym/envs/base/legged_robot.py:465-478](legged_gym/envs/base/legged_robot.py:465-478)

### Observation Components in Detail

| Component | Indices | Description | Scaling |
|-----------|---------|-------------|---------|
| Base Linear Velocity | 0:2 | Robot's base linear velocity in local frame (x,y,z) | 2.0 |
| Base Angular Velocity | 3:5 | Robot's base angular velocity in local frame (roll,pitch,yaw) | 0.25 |
| Projected Gravity | 6:8 | Gravity vector projected onto the robot's local frame | 1.0 |
| Command Signals | 9:11 | Target velocities (x,y,yaw) for the robot to achieve | Various |
| Joint Position Errors | 12:23 | Difference between current and default joint positions | 1.0 |
| Joint Velocities | 24:35 | Current joint velocities | 0.05 |
| Previous Actions | 36:47 | Actions from the previous time step | 1.0 |
| Height Measurements | 48:234 | (Optional) Terrain height measurements around the robot | 5.0 |

Sources: [legged_gym/envs/base/legged_robot.py:212-226](legged_gym/envs/base/legged_robot.py:212-226), [legged_gym/envs/base/legged_robot_config.py:156-164](legged_gym/envs/base/legged_robot_config.py:156-164)

### Observation Normalization

Observations are scaled using factors defined in the configuration to normalize their ranges and improve learning stability:

```mermaid
flowchart LR
    subgraph "Observation Processing"
        direction TB
        A["Raw Observation"] --> B["Apply Scaling"]
        B --> C["Add Noise (optional)"]
        C --> D["Clip Values"]
        D --> E["Final Observation"]
    end
```

The observations are clipped to ±100 by default to prevent extreme values from destabilizing training.

Sources: [legged_gym/envs/base/legged_robot.py:99-102](legged_gym/envs/base/legged_robot.py:99-102), [legged_gym/envs/base/legged_robot_config.py:156-164](legged_gym/envs/base/legged_robot_config.py:156-164)

### Height Measurements

When terrain height sensing is enabled, the environment samples heights at pre-defined points around the robot. These height measurements provide valuable terrain information that helps the robot navigate complex terrains.

```mermaid
flowchart TD
    subgraph "Height Measurement Grid"
        direction TB
        R["Robot Base"] --> G["Grid of Height Points"]
        G --> M["Measured Heights"]
        M --> O["Observation Vector"]
    end
```

The measurement points are defined in a grid pattern specified in the configuration:
- X points: [-0.8, -0.7, -0.6, ..., 0.6, 0.7, 0.8]
- Y points: [-0.5, -0.4, -0.3, ..., 0.3, 0.4, 0.5]

This creates a grid of 17×11=187 measurement points around the robot.

Sources: [legged_gym/envs/base/legged_robot.py:222-223](legged_gym/envs/base/legged_robot.py:222-223), [legged_gym/envs/base/legged_robot_config.py:53-55](legged_gym/envs/base/legged_robot_config.py:53-55)

## Action Space

The action space defines the control commands sent to the robot. In the Legged Gym, actions are typically a vector representing target values for each of the robot's degrees of freedom.

### Action Dimensions

The default action dimension is 12, corresponding to the 12 actuated joints in a quadruped robot (3 joints per leg × 4 legs). This can vary depending on the specific robot implementation.

### Action Processing Pipeline

```mermaid
flowchart LR
    subgraph "Action Processing Pipeline"
        direction LR
        A["Policy Action"] --> B["Clip Actions"]
        B --> C["Scale Actions"]
        C --> D{"Control Type"}
        D -->|"P (Position)"| E["Position Control"]
        D -->|"V (Velocity)"| F["Velocity Control"]
        D -->|"T (Torque)"| G["Direct Torque"]
        E --> H["Compute PD Control"]
        F --> H
        G --> I["Clip to Torque Limits"]
        H --> I
        I --> J["Apply to Simulation"]
    end
```

Sources: [legged_gym/envs/base/legged_robot.py:79-103](legged_gym/envs/base/legged_robot.py:79-103), [legged_gym/envs/base/legged_robot.py:353-375](legged_gym/envs/base/legged_robot.py:353-375)

### Control Types

The Legged Gym supports three control modes that interpret actions differently:

| Control Type | Description | Implementation |
|--------------|-------------|----------------|
| P (Position) | Actions represent target joint positions | Uses PD control to compute torques based on position error |
| V (Velocity) | Actions represent target joint velocities | Uses PD control to compute torques based on velocity error |
| T (Torque) | Actions directly represent joint torques | Applies scaled actions directly as torques |

The default control type is Position ("P"), as specified in the configuration. The actual torques applied to the robot are computed using:

For Position control (P):
- `torques = p_gains*(actions_scaled + default_dof_pos - dof_pos) - d_gains*dof_vel`

For Velocity control (V):
- `torques = p_gains*(actions_scaled - dof_vel) - d_gains*(dof_vel - last_dof_vel)/dt`

For Torque control (T):
- `torques = actions_scaled`

Sources: [legged_gym/envs/base/legged_robot.py:353-375](legged_gym/envs/base/legged_robot.py:353-375), [legged_gym/envs/base/legged_robot_config.py:89-97](legged_gym/envs/base/legged_robot_config.py:89-97)

### Action Normalization

Actions are normalized and processed as follows:

1. Policy outputs raw actions in the range [-1, 1]
2. Actions are clipped to ±100 (configurable)
3. Actions are scaled by `action_scale` (default: 0.5)
4. Processed according to the selected control type
5. Final torques are clipped to torque limits

This normalization process ensures stable and consistent control behavior across different robot morphologies and scenarios.

Sources: [legged_gym/envs/base/legged_robot.py:86](legged_gym/envs/base/legged_robot.py:86), [legged_gym/envs/base/legged_robot.py:365](legged_gym/envs/base/legged_robot.py:365), [legged_gym/envs/base/legged_robot_config.py:95](legged_gym/envs/base/legged_robot_config.py:95)

## Relationship to Reinforcement Learning Components

```mermaid
flowchart TB
    subgraph "RL Training Loop"
        direction TB
        obs["Observation Vector"] --> policy["Policy Network"]
        policy --> actions["Action Vector"]
        actions --> env["LeggedRobot Environment"]
        env --> rewards["Reward Calculation"]
        env --> next_obs["Next Observation"]
        next_obs --> obs
    end
```

The observation and action spaces define the interface between the policy network and the simulated environment:

1. The environment provides observations to the policy network
2. The policy outputs actions based on these observations
3. Actions are processed and applied to the robot in simulation
4. The simulation advances and generates new observations
5. Rewards are calculated based on observations, actions, and desired behavior

Sources: [legged_gym/envs/base/legged_robot.py:79-103](legged_gym/envs/base/legged_robot.py:79-103)

## Configuration Options

The observation and action spaces can be configured through the `LeggedRobotCfg` class. Key configuration options include:

| Configuration | Description | Default Value |
|---------------|-------------|---------------|
| env.num_observations | Dimension of the observation vector | 235 |
| env.num_actions | Dimension of the action vector | 12 |
| normalization.obs_scales | Scaling factors for observation components | Various |
| normalization.clip_observations | Clipping value for observations | 100.0 |
| normalization.clip_actions | Clipping value for actions | 100.0 |
| control.control_type | Type of control ("P", "V", or "T") | "P" |
| control.action_scale | Scaling factor for actions | 0.5 |
| noise.add_noise | Whether to add noise to observations | True |
| noise.noise_scales | Scaling factors for noise components | Various |

These configuration options allow users to customize the observation and action spaces to match the requirements of specific robot platforms and tasks.

Sources: [legged_gym/envs/base/legged_robot_config.py:34-41](legged_gym/envs/base/legged_robot_config.py:34-41), [legged_gym/envs/base/legged_robot_config.py:156-175](legged_gym/envs/base/legged_robot_config.py:156-175)

---

# Page: Reward System

# Reward System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/base/legged_robot.py](legged_gym/envs/base/legged_robot.py)
- [legged_gym/envs/base/legged_robot_config.py](legged_gym/envs/base/legged_robot_config.py)

</details>



The reward system is a critical component of the legged robot learning framework in `legged_gym`. It defines the objective function that guides the reinforcement learning agents toward desirable behaviors. This page documents the reward function architecture, available reward components, and how these components are configured and computed during training.

For information about the observation and action spaces that interact with the reward system, see [Observation and Action Space](#2.1).

## Reward Computation Pipeline

The reward system follows a modular design pattern where individual reward components are combined to create a comprehensive reward signal.

### Reward Function Initialization and Computation Flow

```mermaid
flowchart TD
    subgraph "Configuration Phase"
        Config["Reward Configuration\n(LeggedRobotCfg.rewards)"]
        PrepRewards["_prepare_reward_function()"]
    end
    
    subgraph "Execution Phase"
        ComputeReward["compute_reward()"]
        RewardFunctions["Reward Component Functions\n(_reward_*)"]
        TotalReward["Total Reward (rew_buf)"]
        EpisodeSums["Episode Reward Sums"]
    end
    
    Config -->|"Defines scales"| PrepRewards
    PrepRewards -->|"Creates list of functions\nwith non-zero scales"| RewardFunctions
    ComputeReward -->|"Calls each function"| RewardFunctions
    RewardFunctions -->|"Return individual\nreward terms"| ComputeReward
    ComputeReward -->|"Sum weighted terms"| TotalReward
    ComputeReward -->|"Accumulate history"| EpisodeSums
```

Sources: [legged_gym/envs/base/legged_robot.py:544-567](), [legged_gym/envs/base/legged_robot.py:190-207]()

During environment initialization, the `_prepare_reward_function()` method sets up the reward system:

1. It filters out reward components with zero scale values
2. Multiplies non-zero scales by the simulation timestep (`dt`)
3. Creates lists of reward function references and their names
4. Initializes empty tensors to track cumulative rewards for each reward type

During each simulation step, the `compute_reward()` method:

1. Resets the reward buffer to zero
2. Calls each reward function and scales its output by the configured weight
3. Adds the weighted reward to the total reward buffer
4. Accumulates each reward component in episode summaries for logging
5. Optionally clips rewards to be non-negative if `only_positive_rewards` is enabled
6. Adds termination rewards after clipping (if applicable)

## Reward Components

The framework provides a diverse set of reward components that can be combined to shape robot behavior. Each component is implemented as a method prefixed with `_reward_` in the `LeggedRobot` class.

```mermaid
classDiagram
    class RewardComponents {
        +_prepare_reward_function()
        +compute_reward()
    }
    
    class LocomotionRewards {
        +_reward_tracking_lin_vel()
        +_reward_tracking_ang_vel()
        +_reward_feet_air_time()
        +_reward_stand_still()
    }
    
    class RegularizationRewards {
        +_reward_torques()
        +_reward_dof_vel()
        +_reward_dof_acc()
        +_reward_action_rate()
    }
    
    class StabilityRewards {
        +_reward_lin_vel_z()
        +_reward_ang_vel_xy()
        +_reward_orientation()
        +_reward_base_height()
    }
    
    class SafetyRewards {
        +_reward_collision()
        +_reward_termination()
        +_reward_dof_pos_limits()
        +_reward_dof_vel_limits()
        +_reward_torque_limits()
        +_reward_feet_contact_forces()
        +_reward_stumble()
    }
    
    RewardComponents --> LocomotionRewards
    RewardComponents --> RegularizationRewards
    RewardComponents --> StabilityRewards
    RewardComponents --> SafetyRewards
```

Sources: [legged_gym/envs/base/legged_robot.py:815-907]()

### Locomotion Rewards

These rewards encourage desired movement behaviors:

| Reward Function | Purpose | Implementation |
|-----------------|---------|----------------|
| `_reward_tracking_lin_vel()` | Rewards accurate tracking of commanded linear velocity in x-y plane | Exponential of negative squared error between commanded and actual velocity |
| `_reward_tracking_ang_vel()` | Rewards accurate tracking of commanded yaw angular velocity | Exponential of negative squared error between commanded and actual angular velocity |
| `_reward_feet_air_time()` | Encourages taking long steps | Rewards feet that have been in the air for a significant time (>0.5s) when they make first contact |
| `_reward_stand_still()` | Penalizes motion when commanded velocity is near zero | Penalizes deviation from default joint positions when no movement is commanded |

Sources: [legged_gym/envs/base/legged_robot.py:872-880](), [legged_gym/envs/base/legged_robot.py:882-903]()

### Regularization Rewards

These rewards promote energy efficiency and smooth control:

| Reward Function | Purpose | Implementation |
|-----------------|---------|----------------|
| `_reward_torques()` | Penalizes excessive torque (energy usage) | Negative sum of squared torques across all joints |
| `_reward_dof_vel()` | Penalizes high joint velocities | Negative sum of squared joint velocities |
| `_reward_dof_acc()` | Penalizes rapid joint accelerations | Negative sum of squared joint accelerations |
| `_reward_action_rate()` | Penalizes rapid changes in policy actions | Negative sum of squared differences between consecutive actions |

Sources: [legged_gym/envs/base/legged_robot.py:833-847]()

### Stability Rewards

These rewards encourage stable body posture:

| Reward Function | Purpose | Implementation |
|-----------------|---------|----------------|
| `_reward_lin_vel_z()` | Penalizes vertical bounce | Negative squared vertical linear velocity |
| `_reward_ang_vel_xy()` | Penalizes roll and pitch angular velocity | Negative sum of squared roll and pitch angular velocities |
| `_reward_orientation()` | Penalizes non-flat body orientation | Negative sum of squared x-y components of gravity vector in body frame |
| `_reward_base_height()` | Penalizes incorrect body height | Negative squared difference between actual and target base height |

Sources: [legged_gym/envs/base/legged_robot.py:816-831]()

### Safety Rewards

These rewards discourage unsafe behaviors:

| Reward Function | Purpose | Implementation |
|-----------------|---------|----------------|
| `_reward_collision()` | Penalizes undesired body collisions | Negative count of contact forces above threshold on penalized body parts |
| `_reward_termination()` | Provides terminal reward/penalty | Negative value when episode terminates due to safety violation (not timeout) |
| `_reward_dof_pos_limits()` | Penalizes near-limit joint positions | Negative sum of penetrations beyond soft joint position limits |
| `_reward_dof_vel_limits()` | Penalizes near-limit joint velocities | Negative sum of joint velocities exceeding soft velocity limits |
| `_reward_torque_limits()` | Penalizes near-limit torques | Negative sum of torques exceeding soft torque limits |
| `_reward_feet_contact_forces()` | Penalizes excessive ground contact forces | Negative sum of contact forces exceeding maximum threshold |
| `_reward_stumble()` | Penalizes feet hitting vertical surfaces | Negative flag when horizontal forces exceed vertical forces by large ratio |

Sources: [legged_gym/envs/base/legged_robot.py:849-870](), [legged_gym/envs/base/legged_robot.py:894-907]()

## Reward Configuration

The reward system is highly configurable through the environment configuration file. The default configuration is defined in `LeggedRobotCfg` class.

```mermaid
flowchart TD
    subgraph "LeggedRobotCfg.rewards"
        RewardsCfg["rewards (configuration class)"]
        Scales["scales (subclass)"]
        Parameters["reward_parameters"]
    end
    
    RewardsCfg --> Scales
    RewardsCfg --> Parameters
    
    Scales --> LocomotionScales["Locomotion weights:\ntracking_lin_vel\ntracking_ang_vel\nfeet_air_time\nstand_still"]
    Scales --> RegularizationScales["Regularization weights:\ntorques\ndof_vel\ndof_acc\naction_rate"]
    Scales --> StabilityScales["Stability weights:\nlin_vel_z\nang_vel_xy\norientation\nbase_height"]
    Scales --> SafetyScales["Safety weights:\ncollision\ntermination\nfeet_stumble"]
    
    Parameters --> TrackingSigma["tracking_sigma (0.25)"]
    Parameters --> OnlyPositiveRewards["only_positive_rewards (True)"]
    Parameters --> SoftLimits["soft_dof_pos_limit (1.0)\nsoft_dof_vel_limit (1.0)\nsoft_torque_limit (1.0)"]
    Parameters --> OtherParams["base_height_target (1.0)\nmax_contact_force (100.0)"]
```

Sources: [legged_gym/envs/base/legged_robot_config.py:130-154]()

### Default Reward Scales

The default reward scales in the configuration define the relative importance of each reward component:

```
termination = -0.0
tracking_lin_vel = 1.0
tracking_ang_vel = 0.5
lin_vel_z = -2.0
ang_vel_xy = -0.05
orientation = -0.0
torques = -0.00001
dof_vel = -0.0
dof_acc = -2.5e-7
base_height = -0.0
feet_air_time = 1.0
collision = -1.0
feet_stumble = -0.0
action_rate = -0.01
stand_still = -0.0
```

Positive values represent rewards (desirable behaviors), while negative values represent penalties (undesirable behaviors). Setting a scale to zero effectively disables that reward component.

Sources: [legged_gym/envs/base/legged_robot_config.py:131-147]()

### Additional Reward Parameters

Several parameters control the behavior of specific reward functions:

| Parameter | Default Value | Purpose |
|-----------|--------------|---------|
| `only_positive_rewards` | True | If enabled, total negative rewards are clipped to zero to prevent early termination issues |
| `tracking_sigma` | 0.25 | Controls the sensitivity of tracking rewards; lower values create sharper penalties for deviations |
| `soft_dof_pos_limit` | 1.0 | Percentage of URDF limits where position penalties begin |
| `soft_dof_vel_limit` | 1.0 | Percentage of velocity limits where velocity penalties begin |
| `soft_torque_limit` | 1.0 | Percentage of torque limits where torque penalties begin |
| `base_height_target` | 1.0 | Target height for the robot's base |
| `max_contact_force` | 100.0 | Threshold above which contact forces are penalized |

Sources: [legged_gym/envs/base/legged_robot_config.py:148-154]()

## Runtime Reward Processing

During training, reward information is tracked and can be accessed in various ways:

1. The `rew_buf` tensor contains the total reward for each environment in the current step
2. The `episode_sums` dictionary accumulates reward components over an episode
3. At episode end, mean rewards are logged in the `extras["episode"]` dictionary with keys prefixed by "rew_"
4. These episodic reward statistics can be used for monitoring training progress and debugging

Sources: [legged_gym/envs/base/legged_robot.py:175-180]()

## Extending the Reward System

To create custom reward components:

1. Implement a new method in your environment class named `_reward_my_new_reward()`
2. Add the reward scale to your environment configuration: `cfg.rewards.scales.my_new_reward = 1.0`
3. The reward system will automatically include your component if its scale is non-zero

The modular reward system makes it straightforward to test different reward combinations by adjusting the scales without changing code.

---

# Page: Terrain Generation

# Terrain Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/utils/terrain.py](legged_gym/utils/terrain.py)

</details>



The terrain generation system in `legged_gym` provides a powerful procedural terrain creation capability that enables training of legged robots across diverse environments. This system is critical for developing robust locomotion policies that can handle a variety of surface conditions.

This document details the terrain generation system architecture, available terrain types, generation modes, and configuration options. For information about the reward system that interacts with the terrain, see [Reward System](#2.2).

## System Overview

The terrain generation system creates diverse terrains for robot training by generating height fields that represent the ground surface. These height fields can be converted to triangle meshes for rendering and collision detection.

```mermaid
flowchart TD
    subgraph "Terrain Generation System"
        config["Terrain Configuration"]
        terrain["Terrain Class"]
        heightfield["Height Field"]
        trimesh["Triangle Mesh"]
        origins["Environment Origins"]
        
        config -->|"Initialize"| terrain
        terrain -->|"Generate based on mode"| mode{"Generation Mode"}
        
        mode -->|"Curriculum"| curriculum["Curriculum Generation"]
        mode -->|"Selected"| selected["Selected Terrain"]
        mode -->|"Random"| random["Randomized Terrain"]
        
        curriculum & selected & random -->|"create"| subterrain["Sub-Terrains"]
        subterrain -->|"Add to map"| heightfield
        heightfield -->|"If mesh_type=trimesh"| trimesh
        heightfield -->|"Calculate"| origins
    end
```

Sources: [legged_gym/utils/terrain.py:38-74](), [legged_gym/utils/terrain.py:147-164]()

## Terrain Class

The `Terrain` class is the core component that handles terrain generation. It takes a configuration object from `LeggedRobotCfg.terrain` and creates terrains according to specified parameters.

```mermaid
classDiagram
    class Terrain {
        +cfg: LeggedRobotCfg.terrain
        +num_robots: int
        +type: str
        +env_length: float
        +env_width: float
        +height_field_raw: ndarray
        +env_origins: ndarray
        +__init__(cfg, num_robots)
        +randomized_terrain()
        +curiculum()
        +selected_terrain()
        +make_terrain(choice, difficulty)
        +add_terrain_to_map(terrain, row, col)
    }
```

Sources: [legged_gym/utils/terrain.py:38-39]()

### Initialization Process

When a `Terrain` object is created, it:

1. Stores configuration parameters
2. Sets up dimensions for the environment
3. Creates a height field array of zeros
4. Generates the terrain using one of three methods based on configuration
5. Optionally converts the height field to a triangle mesh

Sources: [legged_gym/utils/terrain.py:38-74]()

## Terrain Generation Modes

The system supports three modes for generating terrains:

### 1. Randomized Terrain

In this mode, each sub-terrain is randomly chosen with a random difficulty level. This provides varied training environments to improve policy robustness.

```python
# Each sub-terrain gets a random terrain type and difficulty
choice = np.random.uniform(0, 1)
difficulty = np.random.choice([0.5, 0.75, 0.9])
terrain = self.make_terrain(choice, difficulty)
```

Sources: [legged_gym/utils/terrain.py:75-83]()

### 2. Curriculum Learning

The curriculum mode creates terrains with progressively increasing difficulty across rows and different types across columns. This allows for structured learning progression.

```mermaid
flowchart LR
    subgraph "Curriculum Terrain Layout"
        direction TB
        
        subgraph "Increasing Difficulty →"
            direction LR
            A["Row 0\nEasy"] --> B["Row 1\nMedium"] --> C["Row 2\nHard"]
        end
        
        subgraph "Different Terrain Types →"
            direction LR
            D["Col 0\nSlopes"] --> E["Col 1\nStairs"] --> F["Col 2\nObstacles"]
        end
    end
```

Sources: [legged_gym/utils/terrain.py:85-92]()

### 3. Selected Terrain

This mode creates a specific terrain type with custom parameters across all sub-terrains. Useful for testing and evaluation with controlled conditions.

Sources: [legged_gym/utils/terrain.py:94-107]()

## Terrain Types

The system can generate various terrain types, each with configurable parameters:

```mermaid
flowchart TD
    subgraph "Available Terrain Types"
        slopes["Slopes"]
        rough["Rough Terrain"]
        stairs["Stairs"]
        obstacles["Discrete Obstacles"]
        stones["Stepping Stones"]
        gaps["Gaps"]
        pits["Pits"]
    end
    
    choice{"Terrain Choice\nParameter"} -->|"< proportions[0]/2"| slopes_down["Downward Slopes"]
    choice -->|"< proportions[0]"| slopes_up["Upward Slopes"]
    choice -->|"< proportions[1]"| rough
    choice -->|"< proportions[2]"| stairs_down["Downward Stairs"] 
    choice -->|"< proportions[3]"| stairs_up["Upward Stairs"]
    choice -->|"< proportions[4]"| obstacles
    choice -->|"< proportions[5]"| stones
    choice -->|"< proportions[6]"| gaps
    choice -->|"≥ proportions[6]"| pits
```

The terrain types are generated with the following features:

1. **Slopes**: Inclined or declined surfaces with configurable slope angle
2. **Rough Terrain**: Sloped terrain with added random height variations
3. **Stairs**: Stepped surfaces with configurable step height and width
4. **Discrete Obstacles**: Rectangular obstacles of varying sizes
5. **Stepping Stones**: Platforms separated by gaps
6. **Gaps**: Terrain with a central gap that must be jumped over
7. **Pits**: Terrain with a central depression that must be avoided

The difficulty parameter affects terrain features like slope steepness, step height, and obstacle size.

Sources: [legged_gym/utils/terrain.py:109-145](), [legged_gym/utils/terrain.py:166-188]()

## Height Field and Environment Mapping

The terrain is represented as a height field: a 2D array where each value represents the height at that position. The system:

1. Creates a height field of zeros
2. Generates sub-terrains for each environment
3. Maps each sub-terrain to a section of the height field
4. Calculates environment origins for robot placement

```mermaid
flowchart LR
    subgraph "Height Field to Environment Mapping"
        direction TB
        subgraph "Height Field"
            direction TB
            hf[" "]
            style hf width:300px,height:200px
        end
        
        subgraph "Environment Grid"
            direction TB
            e00["Env (0,0)"] --- e01["Env (0,1)"]
            e10["Env (1,0)"] --- e11["Env (1,1)"]
            e00 --- e10
            e01 --- e11
        end
        
        origins["Environment Origins\n[x, y, z]"]
    end
    
    hf -->|"Calculate\norigin points"| origins
    origins -->|"Place robots"| e00
    origins -->|"Place robots"| e01
    origins -->|"Place robots"| e10
    origins -->|"Place robots"| e11
```

When adding a terrain to the map:
1. The system determines the start/end coordinates in the height field
2. It copies the sub-terrain's height field into that region
3. It calculates the environment origin (x, y, z) based on the terrain height

Sources: [legged_gym/utils/terrain.py:147-164]()

## Configuration Parameters

The terrain generation system is configured through the `terrain` section in the `LeggedRobotCfg`. Here are the key configuration parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `mesh_type` | Type of terrain mesh ("plane", "none", or "trimesh") | "trimesh" |
| `terrain_length` | Length of each terrain environment in meters | 8.0 |
| `terrain_width` | Width of each terrain environment in meters | 8.0 |
| `num_rows` | Number of terrain environments in the row direction | 10 |
| `num_cols` | Number of terrain environments in the column direction | 20 |
| `curriculum` | Whether to use curriculum learning for terrain | True |
| `selected` | Whether to use a specifically selected terrain | False |
| `terrain_proportions` | Proportions of different terrain types | [0.1, 0.1, 0.35, 0.25, 0.2] |
| `horizontal_scale` | Horizontal distance between height field points | 0.1 |
| `vertical_scale` | Scaling factor for height field values | 0.005 |
| `border_size` | Size of the border around the terrain | 0.0 |
| `slope_treshold` | Threshold for converting height field to trimesh | 0.75 |

Sources: [legged_gym/utils/terrain.py:38-61]()

## Utility Functions

The system includes two specialized utility functions for creating more complex terrains:

1. **`gap_terrain()`**: Creates a terrain with a gap in the middle that robots must jump over
2. **`pit_terrain()`**: Creates a terrain with a pit (depression) in the middle that robots must avoid

These functions modify the height field directly to create their respective features.

Sources: [legged_gym/utils/terrain.py:166-188]()

## Integration with Training Environment

The terrain system is integrated with the `LeggedRobot` environment class, where:

1. The environment creates a `Terrain` instance during initialization
2. Robots are placed at appropriate environment origins
3. The terrain affects robot locomotion and reward calculation
4. Curriculum learning can progressively increase terrain difficulty

For details on how terrain interacts with rewards, see the [Reward System](#2.2) page.

## Example Usage

To configure a terrain for curriculum learning:

```python
# Example configuration
cfg.terrain = LeggedRobotCfg.terrain
cfg.terrain.curriculum = True
cfg.terrain.mesh_type = "trimesh"
cfg.terrain.num_rows = 10
cfg.terrain.num_cols = 20
cfg.terrain.terrain_proportions = [0.1, 0.1, 0.35, 0.25, 0.2]
```

To use a specific terrain type:

```python
# Example configuration for specific terrain
cfg.terrain.curriculum = False
cfg.terrain.selected = True
cfg.terrain.terrain_kwargs = {
    'type': 'terrain_utils.pyramid_stairs_terrain',
    'terrain_kwargs': {
        'step_width': 0.31,
        'step_height': 0.2
    }
}
```

---

# Page: Terrain Types

# Terrain Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/base/legged_robot_config.py](legged_gym/envs/base/legged_robot_config.py)
- [legged_gym/utils/terrain.py](legged_gym/utils/terrain.py)

</details>



This document provides detailed information about the different terrain types available in the legged_gym framework and how to configure them. Terrain types are a crucial component for training robust locomotion policies, as they introduce environmental challenges that robots must learn to overcome. For information about the curriculum learning system that leverages these terrains, see [Curriculum Learning](#3.2).

## Overview

The Legged Gym terrain system generates procedural terrains with various characteristics to create challenging environments for legged robots. These terrains are represented as heightfields and/or triangle meshes that are incorporated into the simulation environment.

```mermaid
flowchart TD
    subgraph "Terrain Generation System"
        TerrainCfg["TerrainConfig"] --> Terrain["Terrain Class"]
        Terrain --> GenerationMode{"Generation Mode"}
        
        GenerationMode --> |"cfg.curriculum=True"| Curriculum["Curriculum Mode"]
        GenerationMode --> |"cfg.selected=True"| Selected["Selected Mode"]
        GenerationMode --> |"default"| Random["Randomized Mode"]
        
        Curriculum & Selected & Random --> MakeTerrain["make_terrain()"]
        
        MakeTerrain --> TerrainType{"Terrain Type"}
        
        TerrainType --> Slopes["Slopes"]
        TerrainType --> RoughSlopes["Rough Slopes"]
        TerrainType --> Stairs["Stairs"]
        TerrainType --> Obstacles["Discrete Obstacles"]
        TerrainType --> SteppingStones["Stepping Stones"]
        TerrainType --> Gaps["Gaps"]
        TerrainType --> Pits["Pits"]
        
        Terrain --> HeightField["Height Field"]
        HeightField --> |"if mesh_type='trimesh'"| TriMesh["Triangle Mesh"]
    end
```

Sources: [legged_gym/utils/terrain.py:38-165](). [legged_gym/envs/base/legged_robot_config.py:43-66]()

## Terrain Types

The framework provides several types of terrains to train robots on different locomotion challenges. Each terrain type is designed to exercise specific skills such as climbing, balancing, or gap crossing.

### 1. Slopes

Sloped terrains feature a pyramid-like structure with inclined surfaces. The incline angle is controlled by the `slope` parameter, which can be positive (uphill) or negative (downhill).

```mermaid
graph LR
    subgraph "Slope Terrain"
        direction LR
        A["Flat"] --- B["Slope Up/Down"] --- C["Flat Platform"] --- D["Slope Down/Up"] --- E["Flat"]
    end
```

Sources: [legged_gym/utils/terrain.py:122-125]()

### 2. Rough Slopes

Rough slopes combine the pyramid sloped terrain with a layer of random noise, creating an uneven surface that requires more careful foot placement.

```mermaid
graph LR
    subgraph "Rough Slope Terrain"
        direction LR
        A["Flat"] --- B["Rough Slope Up/Down"] --- C["Rough Platform"] --- D["Rough Slope Down/Up"] --- E["Flat"]
    end
```

Sources: [legged_gym/utils/terrain.py:126-128]()

### 3. Stairs

Stair terrains feature a sequence of steps arranged in a pyramid-like pattern. The step height can be positive (stairs up) or negative (stairs down).

```mermaid
graph LR
    subgraph "Stairs Terrain"
        direction LR
        A["Flat"] --- B["Stairs Up/Down"] --- C["Flat Platform"] --- D["Stairs Down/Up"] --- E["Flat"]
    end
```

Sources: [legged_gym/utils/terrain.py:129-132]()

### 4. Discrete Obstacles

This terrain contains randomly placed rectangular obstacles of varying sizes. The height of these obstacles scales with the difficulty parameter.

```mermaid
graph TD
    subgraph "Discrete Obstacles Terrain"
        A["Flat with Obstacles"]
        
        subgraph "Obstacles"
            O1["Rectangle<br>Obstacle"]
            O2["Rectangle<br>Obstacle"]
            O3["Rectangle<br>Obstacle"]
        end
    end
```

Sources: [legged_gym/utils/terrain.py:133-137]()

### 5. Stepping Stones

Stepping stones terrain consists of elevated platforms separated by gaps. The robot must carefully place its feet on the available stones to avoid falling.

```mermaid
graph TD
    subgraph "Stepping Stones Terrain"
        direction LR
        A["Ground Level (Low)"]
        
        subgraph "Stones (Elevated)"
            S1["Stone"]
            S2["Stone"]
            S3["Stone"]
            S4["Stone"]
        end
    end
```

Sources: [legged_gym/utils/terrain.py:138-139]()

### 6. Gaps

Gap terrains feature a central platform surrounded by a depression or gap. The robot must learn to jump or stride across these gaps.

```mermaid
graph LR
    subgraph "Gap Terrain"
        direction LR
        A["Platform"] --- B["Gap"] --- C["Inner Platform"] --- D["Gap"] --- E["Platform"]
    end
```

Sources: [legged_gym/utils/terrain.py:140-141](), [legged_gym/utils/terrain.py:166-178]()

### 7. Pits

Pit terrains contain a central depression that the robot must navigate around or jump over.

```mermaid
graph LR
    subgraph "Pit Terrain"
        direction LR
        A["Platform"] --- B["Pit (Depression)"] --- C["Platform"]
    end
```

Sources: [legged_gym/utils/terrain.py:142-143](), [legged_gym/utils/terrain.py:180-187]()

## Terrain Generation Modes

The terrain system supports three modes of terrain generation, each serving different purposes during training.

```mermaid
flowchart LR
    subgraph "Terrain Generation Modes"
        direction TB
        A["randomized_terrain()"] --> |"Random terrain types<br>with random difficulty"| D["Environment Map"]
        B["curriculum()"] --> |"Organized by<br>increasing difficulty"| D
        C["selected_terrain()"] --> |"Single specified<br>terrain type"| D
    end
```

### 1. Randomized Terrain

In randomized mode, terrain types are chosen randomly based on the proportions specified in the configuration. The difficulty level is also randomly selected.

This mode is useful for general training when you want the robot to encounter a variety of terrain types without a specific progression.

```python
# Randomized terrain configuration
cfg = LeggedRobotCfg.terrain
cfg.curriculum = False
cfg.selected = False
cfg.terrain_proportions = [0.1, 0.1, 0.35, 0.25, 0.2]  # Distribution of terrain types
```

Sources: [legged_gym/utils/terrain.py:75-83]()

### 2. Curriculum Learning

In curriculum mode, terrains are organized in a grid where:
- Rows (y-axis) represent increasing difficulty levels
- Columns (x-axis) represent different terrain types

This structured arrangement allows the robot to progressively learn more challenging terrains as training advances.

```python
# Curriculum terrain configuration
cfg = LeggedRobotCfg.terrain
cfg.curriculum = True
cfg.selected = False
cfg.num_rows = 10  # Number of difficulty levels
cfg.num_cols = 20  # Number of terrain variations
```

Sources: [legged_gym/utils/terrain.py:85-92]()

### 3. Selected Terrain

In selected mode, a single terrain type is specified explicitly through the configuration. This is useful for testing or specialized training on a specific terrain challenge.

```python
# Selected terrain configuration
cfg = LeggedRobotCfg.terrain
cfg.curriculum = False
cfg.selected = True
cfg.terrain_kwargs = {
    'type': 'terrain_utils.pyramid_stairs_terrain',
    'terrain_kwargs': {
        'step_width': 0.31,
        'step_height': 0.1
    }
}
```

Sources: [legged_gym/utils/terrain.py:94-107]()

## Terrain Configuration

The terrain system is highly configurable through the `terrain` class within `LeggedRobotCfg`. Below is a table of the key configuration parameters:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `mesh_type` | Type of mesh representation ("heightfield", "trimesh", "plane", "none") | "trimesh" |
| `horizontal_scale` | Horizontal resolution of the heightfield in meters | 0.1 |
| `vertical_scale` | Vertical resolution of the heightfield in meters | 0.005 |
| `border_size` | Size of the border around the terrain in meters | 25 |
| `curriculum` | Enable curriculum learning | True |
| `selected` | Use a specific terrain type | False |
| `terrain_length` | Length of each terrain in meters | 8.0 |
| `terrain_width` | Width of each terrain in meters | 8.0 |
| `num_rows` | Number of terrain rows (difficulty levels) | 10 |
| `num_cols` | Number of terrain columns (types) | 20 |
| `terrain_proportions` | Distribution of different terrain types | [0.1, 0.1, 0.35, 0.25, 0.2] |
| `slope_threshold` | Threshold for converting steep slopes to vertical surfaces | 0.75 |

Sources: [legged_gym/envs/base/legged_robot_config.py:43-66]()

## Implementation Details

### Terrain Representation

Terrains are represented internally as heightfields - 2D grids where each cell contains a height value. These can be optionally converted to triangle meshes for more efficient collision handling.

```mermaid
classDiagram
    class Terrain {
        +cfg: LeggedRobotCfg.terrain
        +num_robots: int
        +height_field_raw: numpy.array
        +env_origins: numpy.array
        +__init__(cfg, num_robots)
        +randomized_terrain()
        +curriculum()
        +selected_terrain()
        +make_terrain(choice, difficulty)
        +add_terrain_to_map(terrain, row, col)
    }
    
    class SubTerrain {
        +name: string
        +width: int
        +length: int
        +horizontal_scale: float
        +vertical_scale: float
        +height_field_raw: numpy.array
    }
    
    Terrain --> SubTerrain : creates
```

The `Terrain` class manages the overall terrain map, while individual terrain features are generated as `SubTerrain` objects and added to the map.

Sources: [legged_gym/utils/terrain.py:38-165]()

### Terrain Generation Process

1. A `Terrain` object is initialized with configuration parameters.
2. Based on the configuration, one of three generation methods is called:
   - `randomized_terrain()`
   - `curriculum()`
   - `selected_terrain()`
3. For each sub-terrain, `make_terrain()` creates a `SubTerrain` object with the appropriate terrain type.
4. The sub-terrain is added to the global height field map using `add_terrain_to_map()`.
5. If the mesh type is "trimesh", the heightfield is converted to a triangle mesh.
6. Environment origins are calculated for each sub-terrain to place robots correctly.

Sources: [legged_gym/utils/terrain.py:38-165]()

## Usage Example

Here's a simple example of how to configure and create a terrain with multiple types:

```python
# Import necessary modules
from legged_gym.envs.base.legged_robot_config import LeggedRobotCfg

# Configure terrain
terrain_cfg = LeggedRobotCfg.terrain
terrain_cfg.mesh_type = "trimesh"
terrain_cfg.curriculum = True
terrain_cfg.num_rows = 5
terrain_cfg.num_cols = 5
terrain_cfg.terrain_proportions = [0.2, 0.2, 0.2, 0.2, 0.1, 0.1, 0.0]  # Adjust proportions

# Create terrain
from legged_gym.utils.terrain import Terrain
terrain = Terrain(terrain_cfg, num_robots=1)
```

This configuration creates a curriculum terrain with 5 difficulty levels and 5 terrain variations, with the specified distribution of terrain types.

Sources: [legged_gym/utils/terrain.py:38-49](), [legged_gym/envs/base/legged_robot_config.py:43-66]()

---

# Page: Curriculum Learning

# Curriculum Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/base/legged_robot.py](legged_gym/envs/base/legged_robot.py)
- [legged_gym/envs/base/legged_robot_config.py](legged_gym/envs/base/legged_robot_config.py)
- [legged_gym/utils/terrain.py](legged_gym/utils/terrain.py)

</details>



## Purpose and Scope

This page documents the curriculum learning capabilities in the Legged Gym framework. Curriculum learning is a training approach that progressively increases task difficulty as the agent improves, allowing for more efficient learning of complex behaviors. The Legged Gym implements two types of curriculum learning:

1. **Terrain Curriculum**: Progressively introduces more challenging terrain types as robots demonstrate proficiency
2. **Command Curriculum**: Gradually increases the range of velocity commands as robots learn to track them accurately

For information about terrain types and generation, see [Terrain Types](#3.1).

## Terrain Curriculum Learning

Terrain curriculum learning in Legged Gym creates a progression of increasingly difficult terrains. As robots demonstrate competence on simpler terrains, they are automatically moved to more challenging ones.

```mermaid
flowchart TD
    subgraph "Terrain Grid Structure"
        direction TB
        Easy["Easiest Terrains (Row 0)"] --> Medium["Medium Terrains (Middle Rows)"] --> Hard["Hardest Terrains (Max Row)"]
        
        Type1["Terrain Type 1\n(Column 0)"] --- Type2["Terrain Type 2\n(Middle Columns)"] --- TypeN["Terrain Type N\n(Max Column)"]
    end
    
    subgraph "Curriculum Progression"
        Reset["Environment Reset"] --> Eval["Evaluate Performance"]
        Eval --> PerformanceCheck{"Performance Check"}
        PerformanceCheck -->|"Walked Far Enough\n(distance > terrain_length/2)"| LevelUp["Increase Terrain Level"]
        PerformanceCheck -->|"Insufficient Progress\n(distance < expected)"| LevelDown["Decrease Terrain Level"]
        PerformanceCheck -->|"Reached Max Level"| RandomLevel["Assign Random Level"]
        
        LevelUp --> NextEpisode["Next Episode"]
        LevelDown --> NextEpisode
        RandomLevel --> NextEpisode
        NextEpisode --> Reset
    end
```

### Terrain Grid Organization

The terrain curriculum organizes terrains in a grid where:
- **Rows (i)**: Represent difficulty levels (higher row = higher difficulty)
- **Columns (j)**: Represent different terrain types (slopes, stairs, obstacles, etc.)

Each robot is assigned a terrain level and type. The terrain level determines which row of the grid the robot trains on, while the terrain type determines the column.

### Progression Algorithm

The terrain curriculum progression is implemented in the `_update_terrain_curriculum()` method and works as follows:

1. When a robot's environment resets, its performance is evaluated
2. Progression rules:
   - If the robot walked far enough (distance > terrain_length/2), it progresses to a harder terrain level
   - If the robot made insufficient progress (distance < command_magnitude * max_episode_length * 0.5), it regresses to an easier terrain
   - If the robot reaches the maximum level, it's assigned a random level

This "game-inspired" curriculum allows robots to naturally progress through difficulty levels based on demonstrated capabilities.

Sources: [legged_gym/envs/base/legged_robot.py:421-442](), [legged_gym/utils/terrain.py:85-92]()

## Command Curriculum Learning

Command curriculum learning gradually increases the range of velocity commands as the robot demonstrates ability to track them accurately.

```mermaid
flowchart LR
    subgraph "Command Curriculum Flow"
        Init["Initial Narrow\nCommand Range"] --> Evaluate["Evaluate Command\nTracking Performance"]
        Evaluate --> PerformanceCheck{"Performance > 80%\nof maximum reward?"}
        PerformanceCheck -->|"Yes"| ExpandRange["Expand Command Range\n(±0.5 m/s)"]
        PerformanceCheck -->|"No"| MaintainRange["Maintain Current\nCommand Range"]
        ExpandRange --> ClipRange["Clip to Max Curriculum Bounds"]
        MaintainRange --> NextEpisode["Next Training Batch"]
        ClipRange --> NextEpisode
        NextEpisode --> Evaluate
    end
```

### Command Range Expansion

The command curriculum starts with a narrow range of linear velocity commands. As the robot demonstrates proficiency (tracking reward > 80% of maximum), the system gradually expands this range up to the configured maximum.

The expansion logic increases both the minimum and maximum velocity in the x-direction:
- Minimum velocity is decreased by 0.5 m/s (limited by -max_curriculum)
- Maximum velocity is increased by 0.5 m/s (limited by max_curriculum)

This gradual expansion allows robots to master simpler velocity commands before attempting more challenging ones.

Sources: [legged_gym/envs/base/legged_robot.py:443-453]()

## Configuration

Both the terrain and command curricula are configurable through the `LeggedRobotCfg` class.

### Terrain Curriculum Configuration

```python
class terrain:
    curriculum = True                # Enable/disable terrain curriculum
    max_init_terrain_level = 5       # Starting curriculum level
    num_rows = 10                    # Number of terrain difficulty levels
    num_cols = 20                    # Number of terrain types
```

### Command Curriculum Configuration

```python
class commands:
    curriculum = False               # Enable/disable command curriculum
    max_curriculum = 1.0             # Maximum command range (m/s)
```

### Example Terrain Curriculum Configuration Table

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `curriculum` | Enable/disable terrain curriculum | `True` |
| `max_init_terrain_level` | Initial maximum terrain level | `5` |
| `num_rows` | Number of terrain difficulty levels | `10` |
| `num_cols` | Number of terrain types | `20` |
| `terrain_proportions` | Distribution of terrain types | `[0.1, 0.1, 0.35, 0.25, 0.2]` |

Sources: [legged_gym/envs/base/legged_robot_config.py:43-66](), [legged_gym/envs/base/legged_robot_config.py:68-78]()

## Implementation Details

### Terrain Curriculum Implementation

The terrain curriculum is implemented across two key classes:

```mermaid
classDiagram
    class Terrain {
        +cfg: LeggedRobotCfg.terrain
        +env_origins: array
        +terrain_levels: tensor
        +terrain_types: tensor
        +curiculum()
        +make_terrain(choice, difficulty)
        +add_terrain_to_map(terrain, row, col)
    }
    
    class LeggedRobot {
        +terrain: Terrain
        +terrain_levels: tensor
        +env_origins: tensor
        +_update_terrain_curriculum(env_ids)
        +reset_idx(env_ids)
    }
    
    Terrain <-- LeggedRobot : uses
```

1. **Terrain Generation**:
   - The `Terrain` class creates a grid of terrains with varying types and difficulties
   - When `curriculum=True`, the `curiculum()` method generates terrains with difficulty proportional to row index

2. **Curriculum Progression**:
   - The `LeggedRobot._update_terrain_curriculum()` method handles progression logic
   - Called during `reset_idx()` when environments need to be reset
   - Updates `terrain_levels` based on robot performance

### Command Curriculum Implementation

The command curriculum is implemented in the `LeggedRobot` class:

1. **Command Sampling**:
   - Commands are sampled from the current range during `_resample_commands()`
   
2. **Curriculum Progression**:
   - `update_command_curriculum()` evaluates tracking performance and adjusts command ranges
   - Called periodically during environment resets

Sources: [legged_gym/envs/base/legged_robot.py:158-162](), [legged_gym/utils/terrain.py:85-92](), [legged_gym/envs/base/legged_robot.py:421-442](), [legged_gym/envs/base/legged_robot.py:443-453]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/base/legged_robot_config.py](legged_gym/envs/base/legged_robot_config.py)

</details>



The Configuration System in legged_gym provides a hierarchical framework for configuring both the simulation environments and the reinforcement learning algorithms used to train legged robots. This page explains the structure, components, and usage of the configuration system. For detailed information about environment-specific configuration parameters, see [Environment Configuration](#4.1), and for training-specific parameters, see [PPO Training Configuration](#4.2).

## Overview

The configuration system enables users to define and manage simulation parameters, robot properties, reward functions, terrain characteristics, and training hyperparameters through a well-structured class hierarchy. This system allows for easy inheritance and specialization of configurations for different robot types.

```mermaid
classDiagram
    BaseConfig <|-- LeggedRobotCfg
    BaseConfig <|-- LeggedRobotCfgPPO
    LeggedRobotCfg <|-- RobotSpecificCfg
    LeggedRobotCfgPPO <|-- RobotSpecificCfgPPO
    
    class BaseConfig {
        +Base configuration functionality
    }
    
    class LeggedRobotCfg {
        +env
        +terrain
        +commands
        +init_state
        +control
        +asset
        +domain_rand
        +rewards
        +normalization
        +noise
        +viewer
        +sim
    }
    
    class LeggedRobotCfgPPO {
        +seed
        +runner_class_name
        +policy
        +algorithm
        +runner
    }
    
    class RobotSpecificCfg {
        +Robot-specific environment parameters
    }
    
    class RobotSpecificCfgPPO {
        +Robot-specific training parameters
    }
```

Sources: [legged_gym/envs/base/legged_robot_config.py:31-33](), [legged_gym/envs/base/legged_robot_config.py:202-203]()

## Configuration Class Hierarchy

The configuration system is built on a two-level class hierarchy:

1. **BaseConfig**: The root class that provides base configuration functionality
2. **LeggedRobotCfg**: Extends BaseConfig to define environment and simulation parameters
3. **LeggedRobotCfgPPO**: Extends BaseConfig to define PPO training parameters
4. **Robot-specific configurations**: Extend LeggedRobotCfg and LeggedRobotCfgPPO for specific robot types (e.g., A1, Anymal, Cassie)

## Environment Configuration (LeggedRobotCfg)

The `LeggedRobotCfg` class defines the parameters for simulating legged robots in the Isaac Gym environment. It is organized into logical nested classes that group related parameters.

```mermaid
flowchart TD
    LRC["LeggedRobotCfg"]
    LRC --> ENV["env (Simulation environment)"]
    LRC --> TERRAIN["terrain (Terrain generation)"]
    LRC --> COMMANDS["commands (Robot motion commands)"]
    LRC --> INIT["init_state (Initial robot pose)"]
    LRC --> CONTROL["control (Robot control parameters)"]
    LRC --> ASSET["asset (Robot model properties)"]
    LRC --> DRAND["domain_rand (Domain randomization)"]
    LRC --> REWARDS["rewards (Reward functions)"]
    LRC --> NORM["normalization (Observation normalization)"]
    LRC --> NOISE["noise (Observation noise)"]
    LRC --> VIEWER["viewer (Camera settings)"]
    LRC --> SIM["sim (Physics simulation)"]
```

Sources: [legged_gym/envs/base/legged_robot_config.py:33-201]()

### Key Configuration Categories

| Category | Purpose | Key Parameters |
|----------|---------|----------------|
| env | Basic environment settings | num_envs, observations, actions, episode_length |
| terrain | Terrain generation parameters | mesh_type, curriculum, friction, measurement points |
| commands | Robot velocity commands | curriculum, resampling_time, velocity ranges |
| init_state | Robot initial pose | position, rotation, velocities, default joint angles |
| control | Robot control parameters | control_type, stiffness, damping, action_scale |
| asset | Robot model configuration | file path, physical properties, collision settings |
| domain_rand | Domain randomization | friction, mass, external forces |
| rewards | Reward function components | scales for different reward terms, limits |
| normalization | Observation normalization | scaling factors for different observation types |
| noise | Observation noise | noise levels for different observation types |
| viewer | Visualization settings | camera position, reference environment |
| sim | Simulation parameters | time step, gravity, physics engine settings |

Sources: [legged_gym/envs/base/legged_robot_config.py:34-200]()

## Training Configuration (LeggedRobotCfgPPO)

The `LeggedRobotCfgPPO` class defines parameters for training using the Proximal Policy Optimization (PPO) algorithm. It contains three main nested classes:

```mermaid
flowchart TD
    LRCPPO["LeggedRobotCfgPPO"]
    LRCPPO --> POLICY["policy (Neural network architecture)"]
    LRCPPO --> ALGORITHM["algorithm (PPO algorithm parameters)"]
    LRCPPO --> RUNNER["runner (Training loop parameters)"]
```

Sources: [legged_gym/envs/base/legged_robot_config.py:202-244]()

### Policy Configuration

The `policy` subclass defines the architecture of the policy and value functions:

```python
class policy:
    init_noise_std = 1.0
    actor_hidden_dims = [512, 256, 128]
    critic_hidden_dims = [512, 256, 128]
    activation = 'elu'  # can be elu, relu, selu, crelu, lrelu, tanh, sigmoid
```

Sources: [legged_gym/envs/base/legged_robot_config.py:205-213]()

### Algorithm Configuration

The `algorithm` subclass defines the PPO algorithm parameters:

```python
class algorithm:
    value_loss_coef = 1.0
    use_clipped_value_loss = True
    clip_param = 0.2
    entropy_coef = 0.01
    num_learning_epochs = 5
    num_mini_batches = 4
    learning_rate = 1.e-3
    schedule = 'adaptive'  # could be adaptive, fixed
    gamma = 0.99
    lam = 0.95
    desired_kl = 0.01
    max_grad_norm = 1.
```

Sources: [legged_gym/envs/base/legged_robot_config.py:215-229]()

### Runner Configuration

The `runner` subclass defines parameters for the training loop and checkpointing:

```python
class runner:
    policy_class_name = 'ActorCritic'
    algorithm_class_name = 'PPO'
    num_steps_per_env = 24  # per iteration
    max_iterations = 1500  # number of policy updates
    save_interval = 50  # check for potential saves every this many iterations
    experiment_name = 'test'
    run_name = ''
    resume = False
    load_run = -1  # -1 = last run
    checkpoint = -1  # -1 = last saved model
    resume_path = None  # updated from load_run and chkpt
```

Sources: [legged_gym/envs/base/legged_robot_config.py:230-244]()

## Configuration Usage in the System

The configuration classes are used throughout the system to define the behavior of environments and training processes. Here's how they integrate into the overall system:

```mermaid
sequenceDiagram
    participant User
    participant RobotCfg as "Robot-Specific Config"
    participant LeggedRobot as "LeggedRobot Environment"
    participant Runner as "OnPolicyRunner"
    participant PPO as "PPO Algorithm"

    User->>RobotCfg: Create or modify config
    RobotCfg->>LeggedRobot: Configure environment
    RobotCfg->>Runner: Configure training
    Runner->>PPO: Configure algorithm
    
    LeggedRobot->>LeggedRobot: Use config parameters during simulation
    Runner->>Runner: Use config for training loop
    PPO->>PPO: Use config for learning updates
```

Sources: [legged_gym/envs/base/legged_robot_config.py:33](), [legged_gym/envs/base/legged_robot_config.py:202]()

## Robot-Specific Configuration Inheritance

Robot-specific configurations inherit from the base configurations and override or extend parameters as needed. This inheritance pattern allows for code reuse while accommodating robot-specific requirements.

```mermaid
classDiagram
    LeggedRobotCfg <|-- A1RoughCfg
    LeggedRobotCfg <|-- AnymalBRoughCfg
    LeggedRobotCfg <|-- AnymalCRoughCfg
    LeggedRobotCfg <|-- CassieRoughCfg
    
    LeggedRobotCfgPPO <|-- A1RoughCfgPPO
    LeggedRobotCfgPPO <|-- AnymalBRoughCfgPPO
    LeggedRobotCfgPPO <|-- AnymalCRoughCfgPPO
    LeggedRobotCfgPPO <|-- CassieRoughCfgPPO
    
    class LeggedRobotCfg {
        +Base environment configuration
    }
    
    class LeggedRobotCfgPPO {
        +Base training configuration
    }
    
    class A1RoughCfg {
        +A1-specific environment parameters
    }
    
    class A1RoughCfgPPO {
        +A1-specific training parameters
    }
```

Sources: [legged_gym/envs/base/legged_robot_config.py:33](), [legged_gym/envs/base/legged_robot_config.py:202]()

## Example: Modifying Configuration Parameters

To customize a robot's behavior or training process, users can create a subclass of the appropriate configuration class and override specific parameters. For example, to change the control type for a robot:

```python
class CustomRobotCfg(LeggedRobotCfg):
    class control(LeggedRobotCfg.control):
        control_type = 'T'  # Use torque control instead of position control
        action_scale = 0.75  # Increase action scale
```

Similarly, to customize the training parameters:

```python
class CustomRobotCfgPPO(LeggedRobotCfgPPO):
    class policy(LeggedRobotCfgPPO.policy):
        actor_hidden_dims = [1024, 512, 256]  # Larger network
    
    class algorithm(LeggedRobotCfgPPO.algorithm):
        learning_rate = 5e-4  # Custom learning rate
        clip_param = 0.3  # Custom clipping parameter
```

Sources: [legged_gym/envs/base/legged_robot_config.py:89-97](), [legged_gym/envs/base/legged_robot_config.py:205-229]()

---

# Page: Environment Configuration

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/base/legged_robot_config.py](legged_gym/envs/base/legged_robot_config.py)

</details>



## Purpose and Scope

This document details the environment configuration system in the legged_gym framework, focusing specifically on the `LeggedRobotCfg` class and its parameters. This configuration system defines all aspects of the simulation environment, including physics properties, terrain settings, robot initialization, control parameters, and reward functions. For training configuration parameters, see [PPO Training Configuration](#4.2).

## Configuration System Overview

The legged_gym framework uses a hierarchical, class-based configuration system that allows for inheritance and specialization for different robot models. The configuration is organized into logical categories, making it easy to adjust specific aspects of the simulation without modifying code.

```mermaid
classDiagram
    BaseConfig <|-- LeggedRobotCfg
    LeggedRobotCfg <|-- A1RoughCfg
    LeggedRobotCfg <|-- AnymalBRoughCfg
    LeggedRobotCfg <|-- AnymalCRoughCfg
    LeggedRobotCfg <|-- CassieRoughCfg
    
    class BaseConfig {
        +Base configuration class
    }
    
    class LeggedRobotCfg {
        +env
        +terrain
        +commands
        +init_state
        +control
        +asset
        +domain_rand
        +rewards
        +normalization
        +noise
        +viewer
        +sim
    }
    
    class A1RoughCfg {
        +Robot-specific overrides
    }
    
    class AnymalBRoughCfg {
        +Robot-specific overrides
    }
    
    class AnymalCRoughCfg {
        +Robot-specific overrides
    }
    
    class CassieRoughCfg {
        +Robot-specific overrides
    }
```

Sources: [legged_gym/envs/base/legged_robot_config.py:31-33]()

## Configuration Categories

The environment configuration is divided into the following categories, each implemented as a nested class within `LeggedRobotCfg`:

```mermaid
flowchart TD
    LeggedRobotCfg["LeggedRobotCfg"] --> env["env"]
    LeggedRobotCfg --> terrain["terrain"]
    LeggedRobotCfg --> commands["commands"]
    LeggedRobotCfg --> init_state["init_state"]
    LeggedRobotCfg --> control["control"]
    LeggedRobotCfg --> asset["asset"]
    LeggedRobotCfg --> domain_rand["domain_rand"]
    LeggedRobotCfg --> rewards["rewards"]
    LeggedRobotCfg --> normalization["normalization"]
    LeggedRobotCfg --> noise["noise"]
    LeggedRobotCfg --> viewer["viewer"]
    LeggedRobotCfg --> sim["sim"]
    
    rewards --> scales["scales"]
    normalization --> obs_scales["obs_scales"]
    noise --> noise_scales["noise_scales"]
    sim --> physx["physx"]
    commands --> ranges["ranges"]
```

Sources: [legged_gym/envs/base/legged_robot_config.py:33-200]()

Let's examine each of these configuration categories in detail.

### Environment Settings (`env`)

The `env` class configures basic environment parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `num_envs` | int | Number of parallel environments (4096 by default) |
| `num_observations` | int | Dimension of the observation space (235 by default) |
| `num_privileged_obs` | int | Optional privileged observations for asymmetric training |
| `num_actions` | int | Dimension of the action space (12 by default) |
| `env_spacing` | float | Spacing between environments in meters (3.0 by default) |
| `send_timeouts` | bool | Whether to send timeout information to the algorithm |
| `episode_length_s` | float | Episode length in seconds (20 by default) |

Sources: [legged_gym/envs/base/legged_robot_config.py:34-41]()

### Terrain Configuration (`terrain`)

The `terrain` class configures the procedural terrain generation system:

| Parameter | Type | Description |
|-----------|------|-------------|
| `mesh_type` | str | Terrain representation: 'none', 'plane', 'heightfield', or 'trimesh' |
| `horizontal_scale` | float | Horizontal scale of terrain features in meters |
| `vertical_scale` | float | Vertical scale of terrain features in meters |
| `border_size` | float | Size of the flat border around the terrain in meters |
| `curriculum` | bool | Whether to use terrain curriculum learning |
| `static_friction` | float | Static friction coefficient |
| `dynamic_friction` | float | Dynamic friction coefficient |
| `restitution` | float | Restitution (bounciness) coefficient |
| `measure_heights` | bool | Whether to include terrain height measurements in observations |
| `measured_points_x` | list | X coordinates of measured height points relative to robot |
| `measured_points_y` | list | Y coordinates of measured height points relative to robot |
| `terrain_length` | float | Length of the terrain in meters |
| `terrain_width` | float | Width of the terrain in meters |
| `num_rows` | int | Number of terrain difficulty levels |
| `num_cols` | int | Number of terrain types |
| `terrain_proportions` | list | Proportion of each terrain type |

Sources: [legged_gym/envs/base/legged_robot_config.py:43-66]()

### Command Settings (`commands`)

The `commands` class configures the velocity commands given to the robot:

| Parameter | Type | Description |
|-----------|------|-------------|
| `curriculum` | bool | Whether to use command curriculum learning |
| `max_curriculum` | float | Maximum curriculum difficulty |
| `num_commands` | int | Number of command dimensions (typically 4) |
| `resampling_time` | float | Time before commands are changed in seconds |
| `heading_command` | bool | Whether to compute angular velocity from heading error |
| `ranges.lin_vel_x` | list | Range of linear x velocity commands [min, max] |
| `ranges.lin_vel_y` | list | Range of linear y velocity commands [min, max] |
| `ranges.ang_vel_yaw` | list | Range of angular yaw velocity commands [min, max] |
| `ranges.heading` | list | Range of heading commands [min, max] |

Sources: [legged_gym/envs/base/legged_robot_config.py:68-78]()

### Initial State (`init_state`)

The `init_state` class configures the initial pose and velocities of the robot:

| Parameter | Type | Description |
|-----------|------|-------------|
| `pos` | list | Initial position [x, y, z] in meters |
| `rot` | list | Initial rotation as quaternion [x, y, z, w] |
| `lin_vel` | list | Initial linear velocity [x, y, z] in m/s |
| `ang_vel` | list | Initial angular velocity [x, y, z] in rad/s |
| `default_joint_angles` | dict | Default joint angles when action is zero |

Sources: [legged_gym/envs/base/legged_robot_config.py:80-87]()

### Control Settings (`control`)

The `control` class configures how actions are translated to joint commands:

| Parameter | Type | Description |
|-----------|------|-------------|
| `control_type` | str | P: position, V: velocity, T: torques |
| `stiffness` | dict | Joint stiffness coefficients (P gain) |
| `damping` | dict | Joint damping coefficients (D gain) |
| `action_scale` | float | Scale factor for actions |
| `decimation` | int | Number of control updates per policy step |

Sources: [legged_gym/envs/base/legged_robot_config.py:89-97]()

### Asset Settings (`asset`)

The `asset` class configures the robot model and its physical properties:

| Parameter | Type | Description |
|-----------|------|-------------|
| `file` | str | Path to the robot URDF/MJCF file |
| `name` | str | Actor name in the simulation |
| `foot_name` | str | Name of the feet bodies for contact detection |
| `penalize_contacts_on` | list | Bodies for which contacts are penalized |
| `terminate_after_contacts_on` | list | Bodies that trigger episode termination on contact |
| `disable_gravity` | bool | Whether to disable gravity |
| `collapse_fixed_joints` | bool | Whether to merge bodies connected by fixed joints |
| `fix_base_link` | bool | Whether to fix the robot base in place |
| `default_dof_drive_mode` | int | Default DOF drive mode (0: none, 1: position, 2: velocity, 3: effort) |
| `self_collisions` | int | Self-collision flag (0: enable, 1: disable) |
| `density`, `linear_damping`, etc. | float | Physical properties of the robot |

Sources: [legged_gym/envs/base/legged_robot_config.py:99-119]()

### Domain Randomization (`domain_rand`)

The `domain_rand` class configures randomization for sim-to-real transfer:

| Parameter | Type | Description |
|-----------|------|-------------|
| `randomize_friction` | bool | Whether to randomize friction coefficients |
| `friction_range` | list | Range of friction coefficients [min, max] |
| `randomize_base_mass` | bool | Whether to randomize the robot's base mass |
| `added_mass_range` | list | Range of added mass [min, max] |
| `push_robots` | bool | Whether to apply random pushes to the robot |
| `push_interval_s` | float | Interval between pushes in seconds |
| `max_push_vel_xy` | float | Maximum push velocity in XY plane |

Sources: [legged_gym/envs/base/legged_robot_config.py:121-128]()

### Reward Settings (`rewards`)

The `rewards` class configures the reward function and its components:

| Parameter | Type | Description |
|-----------|------|-------------|
| `scales.termination` | float | Reward scale for episode termination |
| `scales.tracking_lin_vel` | float | Reward scale for tracking linear velocity |
| `scales.tracking_ang_vel` | float | Reward scale for tracking angular velocity |
| (additional scale factors) | float | Various penalty and reward scales |
| `only_positive_rewards` | bool | Whether to clip negative total rewards to zero |
| `tracking_sigma` | float | Sigma for Gaussian tracking reward |
| `soft_dof_pos_limit` | float | Percentage of URDF limits for position limit penalties |
| `soft_dof_vel_limit` | float | Percentage for velocity limit penalties |
| `soft_torque_limit` | float | Percentage for torque limit penalties |
| `base_height_target` | float | Target base height for reward |
| `max_contact_force` | float | Maximum contact force before penalty |

Sources: [legged_gym/envs/base/legged_robot_config.py:130-154]()

### Normalization Settings (`normalization`)

The `normalization` class configures observation and action normalization:

| Parameter | Type | Description |
|-----------|------|-------------|
| `obs_scales.lin_vel` | float | Scale factor for linear velocity observations |
| `obs_scales.ang_vel` | float | Scale factor for angular velocity observations |
| (additional scale factors) | float | Scale factors for other observation components |
| `clip_observations` | float | Clipping value for observations |
| `clip_actions` | float | Clipping value for actions |

Sources: [legged_gym/envs/base/legged_robot_config.py:156-164]()

### Noise Settings (`noise`)

The `noise` class configures observation noise for robust policy learning:

| Parameter | Type | Description |
|-----------|------|-------------|
| `add_noise` | bool | Whether to add noise to observations |
| `noise_level` | float | Global noise scaling factor |
| `noise_scales.dof_pos` | float | Noise scale for joint positions |
| (additional noise scales) | float | Noise scales for other observation components |

Sources: [legged_gym/envs/base/legged_robot_config.py:166-175]()

### Viewer Settings (`viewer`)

The `viewer` class configures the simulation visualizer:

| Parameter | Type | Description |
|-----------|------|-------------|
| `ref_env` | int | Reference environment to display |
| `pos` | list | Camera position [x, y, z] |
| `lookat` | list | Camera look-at point [x, y, z] |

Sources: [legged_gym/envs/base/legged_robot_config.py:178-181]()

### Simulation Settings (`sim`)

The `sim` class configures the physics simulation parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `dt` | float | Simulation timestep in seconds |
| `substeps` | int | Number of physics substeps per control step |
| `gravity` | list | Gravity vector [x, y, z] |
| `up_axis` | int | Up axis (0: Y, 1: Z) |
| (PhysX parameters) | various | Parameters for the PhysX physics engine |

Sources: [legged_gym/envs/base/legged_robot_config.py:183-200]()

## Configuration Flow in the System

The following diagram shows how the environment configuration is used within the legged_gym system:

```mermaid
flowchart TD
    LeggedRobotCfg["LeggedRobotCfg"] --> AnymalCRoughCfg["AnymalCRoughCfg (Robot-specific config)"]
    AnymalCRoughCfg --> LeggedRobot["LeggedRobot.__init__(cfg)"]
    
    LeggedRobot --> A["Configure environments"]
    LeggedRobot --> B["Setup terrain"]
    LeggedRobot --> C["Load robot assets"]
    LeggedRobot --> D["Initialize rewards"]
    LeggedRobot --> E["Set control parameters"]
    
    A --> A1["Set num_envs"]
    A --> A2["Set observation/action spaces"]
    
    B --> B1["Create terrain"]
    B --> B2["Configure curriculum"]
    
    C --> C1["Load URDF/MJCF"]
    C --> C2["Configure DOF properties"]
    C --> C3["Set initial state"]
    
    D --> D1["Setup reward scales"]
    D --> D2["Define reward components"]
    
    E --> E1["Set control type"]
    E --> E2["Configure PD gains"]
    E --> E3["Set action scaling"]
```

Sources: [legged_gym/envs/base/legged_robot_config.py:33-200]()

## Customizing Configurations

To customize the environment configuration for a specific robot or task, users can create a new configuration class that inherits from `LeggedRobotCfg` and overrides specific parameters. This allows for reusing common settings while adjusting robot-specific parameters.

Example inheritance hierarchy:

```mermaid
flowchart TD
    BaseConfig["BaseConfig"] --> LeggedRobotCfg["LeggedRobotCfg"]
    LeggedRobotCfg --> A1RoughCfg["A1RoughCfg"]
    A1RoughCfg --> YourCustomA1Cfg["YourCustomA1Cfg"]
    
    YourCustomA1Cfg --> |"Override command ranges"| CommandSettings["commands.ranges"]
    YourCustomA1Cfg --> |"Adjust reward scales"| RewardSettings["rewards.scales"]
    YourCustomA1Cfg --> |"Modify terrain"| TerrainSettings["terrain"]
```

Sources: [legged_gym/envs/base/legged_robot_config.py:31-33]()

## Relationship to Environment Class

The configuration parameters directly influence the behavior of the `LeggedRobot` environment class:

```mermaid
classDiagram
    LeggedRobotCfg --> LeggedRobot: configures
    
    class LeggedRobotCfg {
        +env: Environment settings
        +terrain: Terrain settings
        +commands: Command settings
        +init_state: Initial robot state
        +control: Control parameters
        +asset: Robot asset settings
        +domain_rand: Domain randomization
        +rewards: Reward configuration
        +normalization: Observation scaling
        +noise: Noise parameters
        +viewer: Visualization settings
        +sim: Simulation parameters
    }
    
    class LeggedRobot {
        +cfg: LeggedRobotCfg
        +reset()
        +step(actions)
        +compute_reward()
        +compute_observations()
    }
    
    LeggedRobotCfg --|> env: Configures observation/action spaces
    LeggedRobotCfg --|> terrain: Defines terrain generation
    LeggedRobotCfg --|> control: Determines action processing
    LeggedRobotCfg --|> rewards: Structures reward function
    LeggedRobotCfg --|> sim: Sets physics parameters
```

Sources: [legged_gym/envs/base/legged_robot_config.py:33-200]()

## Conclusion

The environment configuration system in legged_gym provides a comprehensive and flexible way to define all aspects of the simulation environment. By organizing parameters into logical categories and supporting inheritance, it allows for clear, modular configuration of different robots and tasks without modifying the core code. The `LeggedRobotCfg` class serves as the foundation for all robot-specific configurations, defining everything from basic environment parameters to detailed reward functions and physics settings.

---

# Page: PPO Training Configuration

# PPO Training Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/base/legged_robot_config.py](legged_gym/envs/base/legged_robot_config.py)

</details>



This document explains the Proximal Policy Optimization (PPO) training configuration system used in the legged_gym framework. It covers the parameters and options for configuring the PPO algorithm, policy networks, and training procedure. For information about environment configuration, see [Environment Configuration](#4.1).

## Overview

The PPO training configuration is defined in the `LeggedRobotCfgPPO` class, which inherits from `BaseConfig`. This class organizes training parameters into logical groups: policy network configuration, algorithm settings, and runner (training loop) parameters.

```mermaid
classDiagram
    BaseConfig <|-- LeggedRobotCfgPPO
    
    class LeggedRobotCfgPPO{
        +seed: int
        +runner_class_name: str
        +policy: class
        +algorithm: class
        +runner: class
    }
    
    class "policy" {
        +init_noise_std: float
        +actor_hidden_dims: list
        +critic_hidden_dims: list
        +activation: str
    }
    
    class "algorithm" {
        +value_loss_coef: float
        +clip_param: float
        +entropy_coef: float
        +learning_rate: float
        +num_learning_epochs: int
        +num_mini_batches: int
        +schedule: str
        +gamma: float
        +lam: float
        +desired_kl: float
    }
    
    class "runner" {
        +policy_class_name: str
        +algorithm_class_name: str
        +num_steps_per_env: int
        +max_iterations: int
        +save_interval: int
        +experiment_name: str
        +run_name: str
        +resume: bool
    }
    
    LeggedRobotCfgPPO -- "policy"
    LeggedRobotCfgPPO -- "algorithm"
    LeggedRobotCfgPPO -- "runner"
```

Sources: [legged_gym/envs/base/legged_robot_config.py:202-244]()

## Policy Configuration

The policy configuration defines the neural network architecture and initialization parameters for the policy and value function networks.

### Policy Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `init_noise_std` | 1.0 | Initial standard deviation for action exploration noise |
| `actor_hidden_dims` | [512, 256, 128] | Hidden layer dimensions for the actor (policy) network |
| `critic_hidden_dims` | [512, 256, 128] | Hidden layer dimensions for the critic (value) network |
| `activation` | 'elu' | Activation function for neural networks |

The policy configuration also includes commented-out parameters for recurrent neural networks, which can be uncommented and configured if using the `ActorCriticRecurrent` policy class.

```mermaid
flowchart TD
    subgraph "Neural Network Architecture"
        Input["Input (Observations)"] --> Actor["Actor Network"]
        Input --> Critic["Critic Network"]
        
        Actor --> ActionDist["Action Distribution\n(with init_noise_std)"]
        Critic --> ValueEst["Value Estimate"]
        
        subgraph "Actor Network"
            A1["Hidden Layer 1 (512)"] --> A2["Hidden Layer 2 (256)"]
            A2 --> A3["Hidden Layer 3 (128)"]
            A3 --> AOut["Output Layer (Actions)"]
        end
        
        subgraph "Critic Network"
            C1["Hidden Layer 1 (512)"] --> C2["Hidden Layer 2 (256)"]
            C2 --> C3["Hidden Layer 3 (128)"]
            C3 --> COut["Output Layer (Value)"]
        end
    end

    ActFn["Activation Function\n(elu, relu, tanh, etc.)"] -.-> Actor
    ActFn -.-> Critic
```

Sources: [legged_gym/envs/base/legged_robot_config.py:205-213]()

## Algorithm Configuration

The algorithm configuration defines the PPO-specific parameters and hyperparameters for optimization.

### Algorithm Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `value_loss_coef` | 1.0 | Coefficient for value function loss |
| `use_clipped_value_loss` | True | Whether to use clipped value loss |
| `clip_param` | 0.2 | PPO clipping parameter for policy loss |
| `entropy_coef` | 0.01 | Coefficient for entropy bonus |
| `num_learning_epochs` | 5 | Number of epochs to process each batch |
| `num_mini_batches` | 4 | Number of mini-batches per epoch |
| `learning_rate` | 1.0e-3 | Learning rate for optimizer |
| `schedule` | 'adaptive' | Learning rate schedule ('adaptive' or 'fixed') |
| `gamma` | 0.99 | Discount factor for returns |
| `lam` | 0.95 | GAE (Generalized Advantage Estimation) lambda parameter |
| `desired_kl` | 0.01 | Target KL divergence for adaptive learning rate |
| `max_grad_norm` | 1.0 | Maximum norm for gradient clipping |

The PPO algorithm uses these parameters to train the policy in a stable manner. The `clip_param` is particularly important as it defines the clipping range in the PPO objective function, which helps prevent too large policy updates.

```mermaid
flowchart TD
    subgraph "PPO Training Loop"
        CollectExperience["Collect Experience\n(num_steps_per_env)"] --> ComputeAdvantages["Compute Advantages\n(gamma, lam)"]
        ComputeAdvantages --> UpdatePolicy["Update Policy\n(num_learning_epochs)"]
        UpdatePolicy --> AdjustLR["Adjust Learning Rate\n(if schedule='adaptive')"]
        AdjustLR --> CollectExperience
    end
    
    subgraph "Policy Update"
        MB["Create Mini-Batches\n(num_mini_batches)"] --> ObjFn["Compute Loss Functions"]
        ObjFn --> Optim["Optimize Networks\n(learning_rate, max_grad_norm)"]
        
        subgraph "Loss Components"
            PolicyLoss["Policy Loss\n(clip_param)"]
            ValueLoss["Value Loss\n(value_loss_coef)"]
            EntropyLoss["Entropy Loss\n(entropy_coef)"]
        end
        
        ObjFn --> PolicyLoss & ValueLoss & EntropyLoss
    end
    
    Monitor["Monitor KL Divergence\n(desired_kl)"] -.-> AdjustLR
```

Sources: [legged_gym/envs/base/legged_robot_config.py:215-228]()

## Runner Configuration

The runner configuration defines parameters related to the training loop, policy and algorithm classes, and experiment tracking.

### Runner Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `policy_class_name` | 'ActorCritic' | Name of the policy class to use |
| `algorithm_class_name` | 'PPO' | Name of the algorithm class to use |
| `num_steps_per_env` | 24 | Number of steps to collect per environment before an update |
| `max_iterations` | 1500 | Maximum number of policy updates (iterations) |
| `save_interval` | 50 | Save checkpoint every N iterations |
| `experiment_name` | 'test' | Name of the experiment for logging |
| `run_name` | '' | Name of the specific run for logging |
| `resume` | False | Whether to resume training from a checkpoint |
| `load_run` | -1 | Which run to load (-1 means latest) |
| `checkpoint` | -1 | Which checkpoint to load (-1 means latest) |

The runner handles the overall training process, including data collection, policy updates, and model saving/loading. It implements the PPO algorithm and interacts with the environment.

```mermaid
flowchart TB
    subgraph "Training Process Flow"
        Initialize["Initialize\nEnvironments & Networks"] --> 
        RunIteration["Run Training Iteration"]
        RunIteration --> UpdatePPO["Update Policy\nvia PPO"]
        UpdatePPO --> Logging["Log Metrics &\nSave Checkpoint"]
        Logging --> CheckTermination{"Reached\nmax_iterations?"}
        CheckTermination -->|"No"| RunIteration
        CheckTermination -->|"Yes"| End["End Training"]
    end
    
    subgraph "Iteration Details"
        CollectData["Collect Experiences\n(num_steps_per_env)"] -->
        ProcessData["Process Data\n(compute returns, advantages)"] -->
        Train["Train for num_learning_epochs\nusing num_mini_batches"]
    end
    
    RunIteration --- CollectData
    UpdatePPO --- Train
    
    SaveCheckpoint["Save Checkpoint\n(every save_interval)"] -.-> Logging
    
    LoadCheckpoint["Load Checkpoint\n(if resume=True)"] -.-> Initialize
```

Sources: [legged_gym/envs/base/legged_robot_config.py:230-244]()

## Configuration Inheritance and Robot-Specific PPO Settings

The PPO configuration follows a hierarchical pattern similar to the environment configuration. Robot-specific PPO configurations inherit from the base `LeggedRobotCfgPPO` class and can override specific parameters to optimize for each robot type.

```mermaid
classDiagram
    BaseConfig <|-- LeggedRobotCfgPPO
    LeggedRobotCfgPPO <|-- A1RoughCfgPPO
    LeggedRobotCfgPPO <|-- AnymalBRoughCfgPPO
    LeggedRobotCfgPPO <|-- AnymalCRoughCfgPPO
    LeggedRobotCfgPPO <|-- CassieRoughCfgPPO
    
    class BaseConfig {
        +base configuration methods
    }
    
    class LeggedRobotCfgPPO {
        +seed
        +policy
        +algorithm
        +runner
    }
    
    class A1RoughCfgPPO {
        +robot-specific overrides
    }
    
    class AnymalBRoughCfgPPO {
        +robot-specific overrides
    }
    
    class AnymalCRoughCfgPPO {
        +robot-specific overrides
    }
    
    class CassieRoughCfgPPO {
        +robot-specific overrides
    }
```

Sources: [legged_gym/envs/base/legged_robot_config.py:202-244]()

## Common Configuration Patterns

### Adjusting Network Size

For simpler tasks or to reduce computational requirements, you can decrease the size of neural networks:

```python
cfg.policy.actor_hidden_dims = [256, 128, 64]
cfg.policy.critic_hidden_dims = [256, 128, 64]
```

### Tuning Exploration vs. Exploitation

To increase exploration in early training:
```python
cfg.policy.init_noise_std = 1.5  # Increase initial noise
cfg.algorithm.entropy_coef = 0.03  # Increase entropy bonus
```

To fine-tune a pre-trained policy:
```python
cfg.policy.init_noise_std = 0.5  # Reduce noise
cfg.algorithm.entropy_coef = 0.005  # Reduce entropy bonus
```

### Stability vs. Sample Efficiency

For more stable learning (at cost of sample efficiency):
```python
cfg.algorithm.num_learning_epochs = 3  # Fewer epochs
cfg.algorithm.clip_param = 0.1  # Smaller clipping parameter
cfg.algorithm.learning_rate = 5e-4  # Lower learning rate
```

For faster learning (potentially less stable):
```python
cfg.algorithm.num_learning_epochs = 8  # More epochs
cfg.algorithm.clip_param = 0.3  # Larger clipping parameter
cfg.algorithm.num_mini_batches = 8  # More mini-batches
```

## Conclusion

The PPO training configuration in legged_gym provides a flexible system for tuning reinforcement learning hyperparameters. By adjusting the policy network architecture, PPO algorithm parameters, and runner settings, you can optimize the training process for different robots and tasks.

For more details on how these parameters are used in the actual training loop, refer to the runner implementation which utilizes these configuration values to set up and execute the training process.

Sources: [legged_gym/envs/base/legged_robot_config.py:202-244]()

---

# Page: Robot Implementations

# Robot Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/a1/a1_config.py](legged_gym/envs/a1/a1_config.py)
- [legged_gym/envs/anymal_b/anymal_b_config.py](legged_gym/envs/anymal_b/anymal_b_config.py)
- [legged_gym/envs/anymal_c/mixed_terrains/anymal_c_rough_config.py](legged_gym/envs/anymal_c/mixed_terrains/anymal_c_rough_config.py)
- [legged_gym/envs/cassie/cassie_config.py](legged_gym/envs/cassie/cassie_config.py)

</details>



This document provides an overview of the different robot models implemented in the Legged Gym framework. It covers the core robot implementations, their configurations, and key characteristics. For information about the base environment system these robots build upon, see [Core Environment System](#2). For details about the configuration system, see [Configuration System](#4).

## Robot Implementation Overview

The Legged Gym framework implements several legged robot platforms, each derived from the base `LeggedRobot` class. These implementations provide robot-specific configurations, joint structures, and control parameters while leveraging the common framework for simulation, training, and terrain generation.

```mermaid
classDiagram
    LeggedRobot <|-- A1Robot
    LeggedRobot <|-- AnymalBRobot
    LeggedRobot <|-- AnymalCRobot
    LeggedRobot <|-- CassieRobot
    
    LeggedRobotCfg <|-- A1RoughCfg
    LeggedRobotCfg <|-- AnymalBRoughCfg
    LeggedRobotCfg <|-- AnymalCRoughCfg
    LeggedRobotCfg <|-- CassieRoughCfg
    
    LeggedRobotCfgPPO <|-- A1RoughCfgPPO
    LeggedRobotCfgPPO <|-- AnymalBRoughCfgPPO
    LeggedRobotCfgPPO <|-- AnymalCRoughCfgPPO
    LeggedRobotCfgPPO <|-- CassieRoughCfgPPO
    
    A1Robot --o A1RoughCfg : "uses"
    AnymalBRobot --o AnymalBRoughCfg : "uses"
    AnymalCRobot --o AnymalCRoughCfg : "uses"
    CassieRobot --o CassieRoughCfg : "uses"
```

Sources: 
- [legged_gym/envs/a1/a1_config.py:33-77]()
- [legged_gym/envs/anymal_b/anymal_b_config.py:33-45]()
- [legged_gym/envs/anymal_c/mixed_terrains/anymal_c_rough_config.py:33-89]()
- [legged_gym/envs/cassie/cassie_config.py:33-101]()

## Common Configuration Structure

Each robot implementation follows a common configuration pattern with robot-specific parameters. The configurations define initial states, control parameters, asset information, and reward functions.

```mermaid
flowchart TD
    subgraph "Robot Configuration Structure"
        Config["RobotConfig"]
        
        Config --> InitState["init_state
        - Initial pose
        - Default joint angles"]
        
        Config --> Control["control
        - Control type
        - Stiffness/damping
        - Action scale
        - Decimation"]
        
        Config --> Asset["asset
        - URDF file path
        - Robot/foot names
        - Collision settings"]
        
        Config --> Rewards["rewards
        - Reward weights
        - Termination conditions
        - Penalty parameters"]
    end
```

Sources:
- [legged_gym/envs/a1/a1_config.py:33-77]()
- [legged_gym/envs/anymal_c/mixed_terrains/anymal_c_rough_config.py:33-89]()
- [legged_gym/envs/cassie/cassie_config.py:33-101]()

## Implemented Robots

### 1. A1 Quadruped

The A1 is a quadruped robot manufactured by Unitree Robotics. It's a medium-sized quadruped with 12 degrees of freedom (3 per leg).

#### A1 Configuration

```mermaid
graph TD
    subgraph "A1 Robot Configuration"
        A1["A1RoughCfg"]
        A1Init["init_state
        - pos: [0.0, 0.0, 0.42]
        - Default joint angles for 12 joints"]
        A1Control["control
        - control_type: 'P'
        - stiffness: 20.0
        - damping: 0.5
        - action_scale: 0.25"]
        A1Asset["asset
        - file: a1.urdf
        - foot_name: 'foot'
        - penalize_contacts_on: ['thigh', 'calf']"]
        A1Rewards["rewards
        - base_height_target: 0.25
        - soft_dof_pos_limit: 0.9"]
        
        A1 --> A1Init
        A1 --> A1Control
        A1 --> A1Asset
        A1 --> A1Rewards
    end
```

**Key Characteristics:**
- Uses position control (`control_type: 'P'`)
- Initial height of 0.42m
- 12 actuated joints (hip, thigh, and calf for each leg)
- Default leg configuration forms a standard quadruped stance

Sources:
- [legged_gym/envs/a1/a1_config.py:33-77]()

### 2. Anymal B Quadruped

The Anymal B is a robust quadruped robot developed by ANYbotics. It inherits most of its configuration from the Anymal C robot, with modifications for its specific model.

#### Anymal B Configuration

```mermaid
graph TD
    subgraph "Anymal B Robot Configuration"
        AnymalB["AnymalBRoughCfg"]
        AnymalBAsset["asset
        - file: anymal_b.urdf
        - name: 'anymal_b'
        - foot_name: 'FOOT'"]
        
        AnymalB --> AnymalBAsset
        AnymalB -.-> AnymalCConfig["Inherits other settings from AnymalCRoughCfg"]
    end
```

**Key Characteristics:**
- Inherits most configuration settings from Anymal C
- Uses a different URDF file specific to the Anymal B model
- Maintains the same foot naming convention as Anymal C

Sources:
- [legged_gym/envs/anymal_b/anymal_b_config.py:33-45]()

### 3. Anymal C Quadruped

The Anymal C is the newer generation of the Anymal quadruped series by ANYbotics. It features 12 degrees of freedom and a more advanced actuation system.

#### Anymal C Configuration

```mermaid
graph TD
    subgraph "Anymal C Robot Configuration"
        AnymalC["AnymalCRoughCfg"]
        AnymalCInit["init_state
        - pos: [0.0, 0.0, 0.6]
        - Default joint angles for HAA, HFE, KFE joints"]
        AnymalCControl["control
        - stiffness: {'HAA': 80, 'HFE': 80, 'KFE': 80}
        - damping: {'HAA': 2, 'HFE': 2, 'KFE': 2}
        - action_scale: 0.5
        - uses actuator network"]
        AnymalCAsset["asset
        - file: anymal_c.urdf
        - foot_name: 'FOOT'
        - penalize_contacts_on: ['SHANK', 'THIGH']"]
        AnymalCDomainRand["domain_rand
        - randomize_base_mass: true
        - added_mass_range: [-5, 5]"]
        
        AnymalC --> AnymalCInit
        AnymalC --> AnymalCControl
        AnymalC --> AnymalCAsset
        AnymalC --> AnymalCDomainRand
    end
```

**Key Characteristics:**
- Initial height of 0.6m
- Uses an actuator network for more realistic actuation
- Implements domain randomization for robust learning
- Specific joint naming convention: HAA (Hip Abduction/Adduction), HFE (Hip Flexion/Extension), KFE (Knee Flexion/Extension)
- Higher stiffness values than A1 (80 vs 20)

Sources:
- [legged_gym/envs/anymal_c/mixed_terrains/anymal_c_rough_config.py:33-89]()

### 4. Cassie Bipedal Robot

Cassie is a bipedal robot developed by Agility Robotics. It has a more complex structure compared to the quadrupeds, with multiple joints per leg.

#### Cassie Configuration

```mermaid
graph TD
    subgraph "Cassie Robot Configuration"
        Cassie["CassieRoughCfg"]
        CassieInit["init_state
        - pos: [0.0, 0.0, 1.0]
        - Default joint angles for 12 joints"]
        CassieControl["control
        - stiffness: {'hip_abduction': 100.0, 'hip_rotation': 100.0, ...}
        - damping: {'hip_abduction': 3.0, 'hip_rotation': 3.0, ...}
        - action_scale: 0.5"]
        CassieAsset["asset
        - file: cassie.urdf
        - foot_name: 'toe'
        - terminate_after_contacts_on: ['pelvis']"]
        CassieRewards["rewards
        - soft_dof_pos_limit: 0.95
        - soft_dof_vel_limit: 0.9
        - different reward scales"]
        
        Cassie --> CassieInit
        Cassie --> CassieControl
        Cassie --> CassieAsset
        Cassie --> CassieRewards
    end
```

**Key Characteristics:**
- Initial height of 1.0m (taller than the quadrupeds)
- 12 actions for controlling the bipedal robot
- More complex joint structure: hip_abduction, hip_rotation, hip_flexion, thigh_joint, ankle_joint, toe_joint
- Different stiffness and damping values for different joint types
- Special reward terms for bipedal balance and locomotion

Sources:
- [legged_gym/envs/cassie/cassie_config.py:33-101]()

## Robot Joint Configurations

The following diagram illustrates the different joint naming and structures across the robot implementations:

```mermaid
graph LR
    subgraph "Joint Naming Conventions"
        subgraph "A1"
            A1J["Joint Structure"]
            A1J --> A1FL["FL_hip_joint
            FL_thigh_joint
            FL_calf_joint"]
            A1J --> A1FR["FR_hip_joint
            FR_thigh_joint
            FR_calf_joint"]
            A1J --> A1RL["RL_hip_joint
            RL_thigh_joint
            RL_calf_joint"]
            A1J --> A1RR["RR_hip_joint
            RR_thigh_joint
            RR_calf_joint"]
        end
        
        subgraph "Anymal"
            AnymalJ["Joint Structure"]
            AnymalJ --> AnymalLF["LF_HAA
            LF_HFE
            LF_KFE"]
            AnymalJ --> AnymalRF["RF_HAA
            RF_HFE
            RF_KFE"]
            AnymalJ --> AnymalLH["LH_HAA
            LH_HFE
            LH_KFE"]
            AnymalJ --> AnymalRH["RH_HAA
            RH_HFE
            RH_KFE"]
        end
        
        subgraph "Cassie"
            CassieJ["Joint Structure"]
            CassieJ --> CassieL["hip_abduction_left
            hip_rotation_left
            hip_flexion_left
            thigh_joint_left
            ankle_joint_left
            toe_joint_left"]
            CassieJ --> CassieR["hip_abduction_right
            hip_rotation_right
            hip_flexion_right
            thigh_joint_right
            ankle_joint_right
            toe_joint_right"]
        end
    end
```

Sources:
- [legged_gym/envs/a1/a1_config.py:36-51]()
- [legged_gym/envs/anymal_c/mixed_terrains/anymal_c_rough_config.py:43-58]()
- [legged_gym/envs/cassie/cassie_config.py:46-60]()

## Training Configuration Comparison

Each robot implementation also includes a PPO training configuration that inherits from `LeggedRobotCfgPPO`. These configurations primarily specify experiment names and runner parameters.

| Robot | Class | Experiment Name | Key Parameters |
|-------|-------|----------------|----------------|
| A1 | `A1RoughCfgPPO` | 'rough_a1' | entropy_coef: 0.01 |
| Anymal B | `AnymalBRoughCfgPPO` | 'rough_anymal_b' | Inherits from Anymal C |
| Anymal C | `AnymalCRoughCfgPPO` | 'rough_anymal_c' | Default PPO settings |
| Cassie | `CassieRoughCfgPPO` | 'rough_cassie' | entropy_coef: 0.01 |

Sources:
- [legged_gym/envs/a1/a1_config.py:78-84]()
- [legged_gym/envs/anymal_b/anymal_b_config.py:42-46]()
- [legged_gym/envs/anymal_c/mixed_terrains/anymal_c_rough_config.py:90-94]()
- [legged_gym/envs/cassie/cassie_config.py:102-110]()

## Key Differences Between Robot Implementations

The major differences between robot implementations can be summarized as:

1. **Joint Structure and Naming**:
   - A1: Uses FL/FR/RL/RR prefix with hip/thigh/calf joints
   - Anymal: Uses LF/RF/LH/RH prefix with HAA/HFE/KFE joints
   - Cassie: Uses left/right suffix with more complex joint structure

2. **Control Parameters**:
   - A1: Uses simpler control with uniform stiffness/damping
   - Anymal C: Uses actuator network for realistic actuation
   - Cassie: Has joint-specific stiffness/damping values

3. **Initial State**:
   - A1: Initial height 0.42m
   - Anymal C: Initial height 0.6m
   - Cassie: Initial height 1.0m

4. **Reward Functions**:
   - Quadrupeds: Focus on smooth locomotion and velocity tracking
   - Cassie: Additional terms for bipedal balance

For detailed information about specific robot implementations, see [A1 Quadruped](#5.1), [Anymal Robots](#5.2), and [Cassie Bipedal Robot](#5.3).

---

# Page: A1 Quadruped

# A1 Quadruped

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/a1/a1_config.py](legged_gym/envs/a1/a1_config.py)

</details>



This document provides a detailed overview of the A1 quadruped robot implementation within the legged_gym framework. It covers the configuration, parameters, and specific characteristics of the A1 robot that differentiate it from other robot implementations. For information about other robot implementations such as the Anymal robots, see [Anymal Robots](#5.2).

## Overview

The A1 quadruped is a medium-sized robot manufactured by Unitree Robotics. In the legged_gym framework, it's implemented as an extension of the base `LeggedRobot` class, with specific configurations adapted to the A1's physical characteristics and control requirements.

```mermaid
classDiagram
    BaseTask <|-- LeggedRobot
    LeggedRobot <|-- "A1Robot"
    
    BaseConfig <|-- LeggedRobotCfg
    BaseConfig <|-- LeggedRobotCfgPPO
    
    LeggedRobotCfg <|-- "A1RoughCfg"
    LeggedRobotCfgPPO <|-- "A1RoughCfgPPO"
    
    "A1Robot" -- "A1RoughCfg" : uses
    
    class LeggedRobot {
        +cfg: LeggedRobotCfg
        +step(actions)
        +compute_reward()
        +reset_idx(env_ids)
    }
    
    class "A1Robot" {
        +cfg: A1RoughCfg
        +A1-specific implementations
    }
    
    class "A1RoughCfg" {
        +init_state
        +control
        +asset
        +rewards
    }
    
    class "A1RoughCfgPPO" {
        +algorithm
        +runner
    }
```

Sources: [legged_gym/envs/a1/a1_config.py:31-84]()

## Robot Configuration

The A1 robot configuration is defined in the `A1RoughCfg` class, which extends the base `LeggedRobotCfg` class. This configuration contains all the parameters specific to the A1 robot that are used during environment initialization and simulation.

### Initial State Configuration

The initial state configuration defines the starting position and joint angles for the A1 robot:

| Parameter | Value | Description |
|-----------|-------|-------------|
| pos | [0.0, 0.0, 0.42] | Initial position (x, y, z) in meters |
| default_joint_angles | See below | Default joint angles in radians |

Default joint angles (in radians):

| Joint | Angle |
|-------|-------|
| FL_hip_joint | 0.1 |
| RL_hip_joint | 0.1 |
| FR_hip_joint | -0.1 |
| RR_hip_joint | -0.1 |
| FL_thigh_joint | 0.8 |
| RL_thigh_joint | 1.0 |
| FR_thigh_joint | 0.8 |
| RR_thigh_joint | 1.0 |
| FL_calf_joint | -1.5 |
| RL_calf_joint | -1.5 |
| FR_calf_joint | -1.5 |
| RR_calf_joint | -1.5 |

Sources: [legged_gym/envs/a1/a1_config.py:33-51]()

### Control Parameters

The control configuration specifies how actions from the policy are translated into joint commands:

| Parameter | Value | Description |
|-----------|-------|-------------|
| control_type | 'P' | Position control mode |
| stiffness | {'joint': 20.} | Joint stiffness in N*m/rad |
| damping | {'joint': 0.5} | Joint damping in N*m*s/rad |
| action_scale | 0.25 | Scale factor for actions |
| decimation | 4 | Number of control updates per policy step |

These parameters indicate that the A1 robot uses proportional (P) position control with relatively low damping. The action scale of 0.25 means that the policy outputs are multiplied by this factor before being added to the default joint angles.

Sources: [legged_gym/envs/a1/a1_config.py:53-61]()

### Asset Configuration

The asset configuration defines the robot's URDF file location and specifies which parts of the robot are used for collision detection and termination conditions:

| Parameter | Value | Description |
|-----------|-------|-------------|
| file | '{LEGGED_GYM_ROOT_DIR}/resources/robots/a1/urdf/a1.urdf' | Path to the A1 URDF file |
| name | "a1" | Name identifier for the robot |
| foot_name | "foot" | Name of the foot link for contact detection |
| penalize_contacts_on | ["thigh", "calf"] | Parts that trigger contact penalties |
| terminate_after_contacts_on | ["base"] | Parts that trigger episode termination on contact |
| self_collisions | 1 | Disable self-collisions |

Sources: [legged_gym/envs/a1/a1_config.py:63-69]()

## A1 Robot Structure

The A1 quadruped has a typical quadruped layout with four legs, each having three joints: hip, thigh, and calf. The naming convention follows this pattern with prefixes FL (Front Left), FR (Front Right), RL (Rear Left), and RR (Rear Right).

```mermaid
graph TB
    subgraph "A1 Robot Structure"
        Base["Base"]
        
        FL["FL (Front Left)"]
        FR["FR (Front Right)"]
        RL["RL (Rear Left)"]
        RR["RR (Rear Right)"]
        
        Base --- FL
        Base --- FR
        Base --- RL
        Base --- RR
        
        FL --- FL_hip["FL_hip_joint"]
        FL_hip --- FL_thigh["FL_thigh_joint"]
        FL_thigh --- FL_calf["FL_calf_joint"]
        FL_calf --- FL_foot["FL foot"]
        
        FR --- FR_hip["FR_hip_joint"]
        FR_hip --- FR_thigh["FR_thigh_joint"]
        FR_thigh --- FR_calf["FR_calf_joint"]
        FR_calf --- FR_foot["FR foot"]
        
        RL --- RL_hip["RL_hip_joint"]
        RL_hip --- RL_thigh["RL_thigh_joint"]
        RL_thigh --- RL_calf["RL_calf_joint"]
        RL_calf --- RL_foot["RL foot"]
        
        RR --- RR_hip["RR_hip_joint"]
        RR_hip --- RR_thigh["RR_thigh_joint"]
        RR_thigh --- RR_calf["RR_calf_joint"]
        RR_calf --- RR_foot["RR foot"]
    end
```

Sources: [legged_gym/envs/a1/a1_config.py:36-50](), [legged_gym/envs/a1/a1_config.py:63-69]()

## Reward Configuration

The A1 robot has specific reward parameters that shape the learning process:

| Parameter | Value | Description |
|-----------|-------|-------------|
| soft_dof_pos_limit | 0.9 | Threshold for joint limit penalties |
| base_height_target | 0.25 | Target height for the robot base |
| torques scale | -0.0002 | Penalty scale for joint torques |
| dof_pos_limits scale | -10.0 | Penalty scale for exceeding joint limits |

The reward structure encourages the robot to maintain a certain base height while minimizing torque usage and avoiding joint limits. These parameters are specifically tuned for the A1 robot's characteristics.

Sources: [legged_gym/envs/a1/a1_config.py:71-76]()

## Training Configuration

The A1-specific PPO training configuration (`A1RoughCfgPPO`) extends the base `LeggedRobotCfgPPO` class with specialized parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| entropy_coef | 0.01 | Entropy coefficient for exploration |
| experiment_name | 'rough_a1' | Name of the experiment |

These parameters indicate that the A1 training is configured for rough terrain navigation with a modest amount of exploration encouraged by the entropy coefficient.

Sources: [legged_gym/envs/a1/a1_config.py:78-83]()

## Integration with the Legged Gym Framework

The A1 robot implementation integrates with the overall legged_gym framework as shown in the following diagram:

```mermaid
graph TD
    subgraph "A1 Implementation"
        A1Robot["A1Robot Class"]
        A1Cfg["A1RoughCfg"]
        A1CfgPPO["A1RoughCfgPPO"]
    end
    
    subgraph "Core Framework"
        LR["LeggedRobot Base Class"]
        LRCfg["LeggedRobotCfg"]
        LRCfgPPO["LeggedRobotCfgPPO"]
        Terrain["Terrain Generation"]
        Rewards["Reward System"]
    end
    
    subgraph "Training"
        PPO["PPO Algorithm"]
        Runner["OnPolicyRunner"]
    end
    
    A1Robot --> LR
    A1Cfg --> LRCfg
    A1CfgPPO --> LRCfgPPO
    
    A1Robot -- "uses" --> A1Cfg
    A1Robot -- "interacts with" --> Terrain
    A1Robot -- "computes" --> Rewards
    
    Runner -- "trains" --> A1Robot
    Runner -- "uses" --> PPO
    Runner -- "configured by" --> A1CfgPPO
```

Sources: [legged_gym/envs/a1/a1_config.py:31-84]()

## Usage Example

When creating an A1 robot environment in the legged_gym framework, the configuration classes are instantiated and passed to the environment creation function. The actual robot class (likely named `A1Legged` or similar) extends the base `LeggedRobot` class and uses the configuration to initialize the robot with A1-specific parameters.

While we don't have the exact implementation file in this documentation, the usage pattern follows the framework's overall design where robot-specific behavior is primarily defined through configuration classes, with minimal code needed in the actual robot class implementation.

For information about the core environment system that the A1 implementation builds upon, see [Core Environment System](#2).

---

# Page: Anymal Robots

# Anymal Robots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/anymal_b/anymal_b_config.py](legged_gym/envs/anymal_b/anymal_b_config.py)
- [legged_gym/envs/anymal_c/mixed_terrains/anymal_c_rough_config.py](legged_gym/envs/anymal_c/mixed_terrains/anymal_c_rough_config.py)

</details>



## Purpose and Scope

This page documents the Anymal robot implementations available in the legged_gym framework. It covers both the Anymal B and Anymal C quadruped robot models, their configurations, and implementation details. For information about other robot implementations, see [Robot Implementations](#5) and for specific details about the A1 quadruped or Cassie bipedal robot, see [A1 Quadruped](#5.1) or [Cassie Bipedal Robot](#5.3) respectively.

## Overview

The Anymal robots are a series of quadruped robots developed by ANYbotics. The legged_gym framework includes implementations for two variants of this robot: Anymal B and Anymal C. Both implementations extend the base `LeggedRobot` class and use their own configuration classes.

```mermaid
classDiagram
    LeggedRobot <|-- "AnymalB"
    LeggedRobot <|-- "AnymalC"
    LeggedRobotCfg <|-- "AnymalCRoughCfg"
    AnymalCRoughCfg <|-- "AnymalBRoughCfg"
    LeggedRobotCfgPPO <|-- "AnymalCRoughCfgPPO"
    AnymalCRoughCfgPPO <|-- "AnymalBRoughCfgPPO"
    
    class LeggedRobot {
        +Base robot implementation
    }
    
    class "AnymalB" {
        +Anymal B specific implementation
    }
    
    class "AnymalC" {
        +Anymal C specific implementation
    }
    
    class LeggedRobotCfg {
        +Base configuration
    }
    
    class "AnymalCRoughCfg" {
        +env
        +terrain
        +init_state
        +control
        +asset
        +domain_rand
        +rewards
    }
    
    class "AnymalBRoughCfg" {
        +asset
        +rewards
    }
    
    class LeggedRobotCfgPPO {
        +Base PPO configuration
    }
    
    class "AnymalCRoughCfgPPO" {
        +runner
    }
    
    class "AnymalBRoughCfgPPO" {
        +runner
    }
```

Sources: [legged_gym/envs/anymal_b/anymal_b_config.py](), [legged_gym/envs/anymal_c/mixed_terrains/anymal_c_rough_config.py]()

## Robot Configurations

### Anymal C Configuration

The Anymal C robot uses a configuration that inherits from the base `LeggedRobotCfg` class. Key settings include:

- Environment parameters: 4096 parallel environments with 12 action dimensions
- Terrain: Uses a trimesh terrain type for complex surface representation
- Initial state: Default position at (0.0, 0.0, 0.6) meters with specific joint angles for a stable pose
- Control: Uses PD (Proportional-Derivative) control with specific stiffness and damping values
- Asset: Links to the Anymal C URDF file with collision and termination settings
- Domain randomization: Includes base mass randomization
- Rewards: Configured with a target base height of 0.5 meters

Additionally, the Anymal C implementation uses an actuator network model for more realistic motor behavior.

Sources: [legged_gym/envs/anymal_c/mixed_terrains/anymal_c_rough_config.py:32-89]()

### Anymal B Configuration

The Anymal B robot configuration inherits from the Anymal C configuration, which means it shares most settings with the Anymal C robot. The key differences are:

- Asset file: Points to the Anymal B URDF model instead of Anymal C
- Asset name: Set to "anymal_b"
- Experiment name: Set to "rough_anymal_b" for PPO training

This inheritance pattern indicates that the robots share similar physical properties and control characteristics, with the primary difference being their physical model.

Sources: [legged_gym/envs/anymal_b/anymal_b_config.py:33-46]()

## Joint Configuration

Both Anymal robots share a similar joint configuration with 12 degrees of freedom (3 joints per leg). Each leg has the following joints:

```mermaid
graph TD
    subgraph "Anymal Joint Configuration"
        Base["Base (Body)"]
        
        Base -->|"HAA (Hip Abduction/Adduction)"| LF_HAA["LF_HAA"]
        Base -->|"HAA (Hip Abduction/Adduction)"| LH_HAA["LH_HAA"]
        Base -->|"HAA (Hip Abduction/Adduction)"| RF_HAA["RF_HAA"]
        Base -->|"HAA (Hip Abduction/Adduction)"| RH_HAA["RH_HAA"]
        
        LF_HAA -->|"HFE (Hip Flexion/Extension)"| LF_HFE["LF_HFE"]
        LH_HAA -->|"HFE (Hip Flexion/Extension)"| LH_HFE["LH_HFE"]
        RF_HAA -->|"HFE (Hip Flexion/Extension)"| RF_HFE["RF_HFE"]
        RH_HAA -->|"HFE (Hip Flexion/Extension)"| RH_HFE["RH_HFE"]
        
        LF_HFE -->|"KFE (Knee Flexion/Extension)"| LF_KFE["LF_KFE"]
        LH_HFE -->|"KFE (Knee Flexion/Extension)"| LH_KFE["LH_KFE"]
        RF_HFE -->|"KFE (Knee Flexion/Extension)"| RF_KFE["RF_KFE"]
        RH_HFE -->|"KFE (Knee Flexion/Extension)"| RH_KFE["RH_KFE"]
        
        LF_KFE --> LF_FOOT["LF_FOOT"]
        LH_KFE --> LH_FOOT["LH_FOOT"]
        RF_KFE --> RF_FOOT["RF_FOOT"]
        RH_KFE --> RH_FOOT["RH_FOOT"]
    end
```

The joint naming convention follows this pattern:
- First letters indicate leg position: LF (Left Front), RF (Right Front), LH (Left Hind), RH (Right Hind)
- Last letters indicate joint type: HAA (Hip Abduction/Adduction), HFE (Hip Flexion/Extension), KFE (Knee Flexion/Extension)

Sources: [legged_gym/envs/anymal_c/mixed_terrains/anymal_c_rough_config.py:41-58]()

## Default Joint Angles

The default joint angles (in radians) are set to provide a stable standing position:

| Joint    | Default Angle (rad) |
|----------|---------------------|
| LF_HAA   | 0.0                 |
| LH_HAA   | 0.0                 |
| RF_HAA   | -0.0                |
| RH_HAA   | -0.0                |
| LF_HFE   | 0.4                 |
| LH_HFE   | -0.4                |
| RF_HFE   | 0.4                 |
| RH_HFE   | -0.4                |
| LF_KFE   | -0.8                |
| LH_KFE   | 0.8                 |
| RF_KFE   | -0.8                |
| RH_KFE   | 0.8                 |

These angles position the robot in a natural standing pose with the legs properly positioned under the body.

Sources: [legged_gym/envs/anymal_c/mixed_terrains/anymal_c_rough_config.py:42-58]()

## Control System

The Anymal robots use a PD (Proportional-Derivative) control system with specific stiffness and damping values for each joint type:

```mermaid
flowchart TB
    PolicyAction["Policy Action Output"]
    -->|"Scale by action_scale (0.5)"| ScaledAction["Scaled Action"]
    -->|"Add to default joint angles"| TargetAngle["Target Joint Angle"]
    
    CurrentAngle["Current Joint Angle"] --> PD["PD Controller"]
    CurrentVelocity["Current Joint Velocity"] --> PD
    TargetAngle --> PD
    
    Stiffness["Stiffness Parameters
    HAA: 80 N*m/rad
    HFE: 80 N*m/rad
    KFE: 80 N*m/rad"] --> PD
    
    Damping["Damping Parameters
    HAA: 2 N*m*s/rad
    HFE: 2 N*m*s/rad
    KFE: 2 N*m*s/rad"] --> PD
    
    PD -->|"If use_actuator_network=True"| ActuatorNet["Actuator Network
    (anydrive_v3_lstm.pt)"]
    ActuatorNet --> JointTorque["Joint Torque"]
    
    PD -->|"If use_actuator_network=False"| JointTorque
    
    JointTorque --> Robot["Robot Simulation"]
```

Key control parameters:
- Action scale: 0.5 (target angle = defaultAngle + 0.5 * action)
- Control decimation: 4 (policy updates every 4 simulation steps)
- PD stiffness values: 80 N*m/rad for all joint types
- PD damping values: 2 N*m*s/rad for all joint types
- Actuator network: Enabled by default, using an LSTM model to simulate realistic actuator dynamics

Sources: [legged_gym/envs/anymal_c/mixed_terrains/anymal_c_rough_config.py:60-69]()

## Asset Configuration

The asset configuration specifies the robot model files and collision settings:

### Anymal C
- URDF file: Located at `{LEGGED_GYM_ROOT_DIR}/resources/robots/anymal_c/urdf/anymal_c.urdf`
- Robot name: "anymal_c"
- Foot name: "FOOT"
- Penalized contacts: "SHANK", "THIGH" (contacts with these parts incur penalties)
- Termination contacts: "base" (contacts with the base terminate the episode)
- Self-collisions: Disabled (value = 1)

### Anymal B
- URDF file: Located at `{LEGGED_GYM_ROOT_DIR}/resources/robots/anymal_b/urdf/anymal_b.urdf`
- Robot name: "anymal_b"
- Foot name: "FOOT"
- Other settings inherited from Anymal C

Sources: [legged_gym/envs/anymal_c/mixed_terrains/anymal_c_rough_config.py:71-77](), [legged_gym/envs/anymal_b/anymal_b_config.py:34-37]()

## Domain Randomization

Domain randomization is used to improve policy robustness by varying simulation parameters during training:

For Anymal C (and by inheritance, Anymal B):
- Base mass randomization: Enabled
- Added mass range: -5.0 to 5.0 kg (randomly added to the base)

This randomization helps the policy generalize to different conditions and robot configurations.

Sources: [legged_gym/envs/anymal_c/mixed_terrains/anymal_c_rough_config.py:79-81]()

## Reward System

The reward system guides the learning process toward desired behaviors:

- Base height target: 0.5 meters
- Maximum contact force: 500 N
- Only positive rewards: Enabled (negative rewards are clipped to zero)

The specific reward scales are inherited from the base `LeggedRobotCfg.rewards.scales` class, which includes various components like tracking linear and angular velocity, energy efficiency, and penalties for joint limits and collisions.

Sources: [legged_gym/envs/anymal_c/mixed_terrains/anymal_c_rough_config.py:83-88]()

## Training Configuration

Both Anymal robots have specific PPO training configurations:

### Anymal C
- Experiment name: "rough_anymal_c"

### Anymal B
- Experiment name: "rough_anymal_b"

Both configurations inherit other training parameters from the base `LeggedRobotCfgPPO` class, which sets up the PPO algorithm hyperparameters, policy network architecture, and training procedure.

Sources: [legged_gym/envs/anymal_c/mixed_terrains/anymal_c_rough_config.py:90-94](), [legged_gym/envs/anymal_b/anymal_b_config.py:42-45]()

---

# Page: Cassie Bipedal Robot

# Cassie Bipedal Robot

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/cassie/cassie_config.py](legged_gym/envs/cassie/cassie_config.py)

</details>



## Purpose and Scope

This document describes the Cassie bipedal robot implementation within the legged_gym framework. It covers the configuration, joint structure, control parameters, and reward functions specific to the Cassie robot. For information about the base legged robot system, see [Core Environment System](#2), and for other robot implementations, see [Robot Implementations](#5).

## Overview

Cassie is a dynamic bipedal robot implemented within the legged_gym reinforcement learning framework. Unlike the quadrupedal robots in the framework (see [A1 Quadruped](#5.1) and [Anymal Robots](#5.2)), Cassie presents different locomotion challenges with its bipedal design.

```mermaid
graph TD
    subgraph "Cassie in legged_gym Framework"
        LR["LeggedRobot<br>(Base Class)"]
        CR["CassieRobot<br>(Implementation)"]
        CC["CassieRoughCfg<br>(Environment Config)"]
        CPPO["CassieRoughCfgPPO<br>(Training Config)"]
        
        LR --> CR
        CC --> CR
        CPPO --> |"Used during training"| CR
    end
    
    style LR fill:#f5f5f5,stroke:#333,stroke-width:1px
    style CR fill:#f5f5f5,stroke:#333,stroke-width:1px
    style CC fill:#f5f5f5,stroke:#333,stroke-width:1px
    style CPPO fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources: [legged_gym/envs/cassie/cassie_config.py:33-102]()

## Configuration Structure

Cassie's configuration follows the hierarchical structure of the legged_gym framework, with two main configuration classes:

1. `CassieRoughCfg` - Environment configuration, extending the base `LeggedRobotCfg`
2. `CassieRoughCfgPPO` - PPO training configuration, extending the base `LeggedRobotCfgPPO`

```mermaid
classDiagram
    LeggedRobotCfg <|-- CassieRoughCfg
    LeggedRobotCfgPPO <|-- CassieRoughCfgPPO
    
    class CassieRoughCfg {
        +env
        +terrain
        +init_state
        +control
        +asset
        +rewards
    }
    
    class CassieRoughCfgPPO {
        +runner
        +algorithm
    }
    
    class LeggedRobotCfg {
        +env
        +terrain
        +commands
        +init_state
        +control
        +asset
        +domain_rand
        +rewards
        +normalization
    }
    
    class LeggedRobotCfgPPO {
        +policy
        +algorithm
        +runner
    }
```

Sources: [legged_gym/envs/cassie/cassie_config.py:33-102]()

## Robot Properties

The Cassie robot configuration defines the following key properties:

| Property | Value | Description |
|----------|-------|-------------|
| Observations | 169 | Dimension of the observation space |
| Actions | 12 | Dimension of the action space |
| Asset File | cassie.urdf | URDF file defining the robot structure |
| Foot Name | toe | Name of the foot link used for contact detection |
| Terminate After Contacts | ['pelvis'] | Links that trigger episode termination when in contact |

The environment is configured to run with 4096 parallel environments for efficient training.

Sources: [legged_gym/envs/cassie/cassie_config.py:34-37](), [legged_gym/envs/cassie/cassie_config.py:75-82]()

## Joint Configuration

Cassie has 12 controllable joints, with 6 joints per leg. The default joint angles (neutral pose) are defined as follows:

```mermaid
graph TB
    subgraph "Cassie Joint Structure"
        Pelvis["Pelvis<br>(Root)"]
        
        subgraph "Left Leg"
            HA_L["hip_abduction_left<br>(0.1 rad)"]
            HR_L["hip_rotation_left<br>(0.0 rad)"]
            HF_L["hip_flexion_left<br>(1.0 rad)"]
            TJ_L["thigh_joint_left<br>(-1.8 rad)"]
            AJ_L["ankle_joint_left<br>(1.57 rad)"]
            ToeJ_L["toe_joint_left<br>(-1.57 rad)"]
        end
        
        subgraph "Right Leg"
            HA_R["hip_abduction_right<br>(-0.1 rad)"]
            HR_R["hip_rotation_right<br>(0.0 rad)"]
            HF_R["hip_flexion_right<br>(1.0 rad)"]
            TJ_R["thigh_joint_right<br>(-1.8 rad)"]
            AJ_R["ankle_joint_right<br>(1.57 rad)"]
            ToeJ_R["toe_joint_right<br>(-1.57 rad)"]
        end
        
        Pelvis --> HA_L
        HA_L --> HR_L
        HR_L --> HF_L
        HF_L --> TJ_L
        TJ_L --> AJ_L
        AJ_L --> ToeJ_L
        
        Pelvis --> HA_R
        HA_R --> HR_R
        HR_R --> HF_R
        HF_R --> TJ_R
        TJ_R --> AJ_R
        AJ_R --> ToeJ_R
    end
```

Sources: [legged_gym/envs/cassie/cassie_config.py:44-60]()

## Control System

Cassie uses a PD (Proportional-Derivative) control system with different stiffness and damping values for each joint type:

| Joint | Stiffness (N*m/rad) | Damping (N*m*s/rad) |
|-------|---------------------|---------------------|
| hip_abduction | 100.0 | 3.0 |
| hip_rotation | 100.0 | 3.0 |
| hip_flexion | 200.0 | 6.0 |
| thigh_joint | 200.0 | 6.0 |
| ankle_joint | 200.0 | 6.0 |
| toe_joint | 40.0 | 1.0 |

The control system uses the following parameters:
- Action scale: 0.5 (target angle = actionScale * action + defaultAngle)
- Decimation: 4 (number of control action updates per policy decision)

```mermaid
flowchart LR
    subgraph "Control System"
        Policy["Policy Network"] --> |"Raw Actions"| AS["Action Scaling<br>(scale=0.5)"]
        AS --> |"Target Angles"| PD["PD Controller<br>(joint-specific stiffness/damping)"]
        PD --> |"Joint Torques"| Robot["Cassie Robot<br>in Simulation"]
        Robot --> |"New State"| Obs["Observation<br>(169 dimensions)"]
        Obs --> Policy
    end
```

Sources: [legged_gym/envs/cassie/cassie_config.py:62-74]()

## Reward Function

The reward function for Cassie includes multiple components to encourage desired behaviors:

```mermaid
flowchart TD
    subgraph "Reward Components"
        direction LR
        tracking["Tracking Angular Velocity<br>(scale: 1.0)"]
        airtime["Feet Air Time<br>(scale: 5.0)"]
        nofly["No Fly<br>(scale: 0.25)"]
        
        subgraph "Penalty Components"
            direction LR
            term["Termination<br>(scale: -200.0)"]
            torque["Torques<br>(scale: -5.e-6)"]
            dofacc["DOF Acceleration<br>(scale: -2.e-7)"]
            linvelz["Linear Velocity Z<br>(scale: -0.5)"]
            limits["DOF Position Limits<br>(scale: -1.0)"]
        end
    end
    
    tracking & airtime & nofly --> |"Positive Rewards"| Total["Total Reward"]
    term & torque & dofacc & linvelz & limits --> |"Negative Penalties"| Total
```

Additional reward configuration parameters:
- Soft DOF position limit: 0.95
- Soft DOF velocity limit: 0.9
- Soft torque limit: 0.9
- Maximum contact force: 300.0

Sources: [legged_gym/envs/cassie/cassie_config.py:83-101]()

## Training Configuration

Cassie's PPO training configuration extends the base `LeggedRobotCfgPPO` with the following specific settings:

- Experiment name: 'rough_cassie'
- Entropy coefficient: 0.01

These settings are used by the training runner to configure the PPO algorithm for efficient learning on rough terrains.

Sources: [legged_gym/envs/cassie/cassie_config.py:102-110]()

## Terrain Configuration

Cassie's terrain measurements use a grid of 11×11 points covering a 1m×1m rectangle:

```
measured_points_x = [-0.5, -0.4, -0.3, -0.2, -0.1, 0., 0.1, 0.2, 0.3, 0.4, 0.5]
measured_points_y = [-0.5, -0.4, -0.3, -0.2, -0.1, 0., 0.1, 0.2, 0.3, 0.4, 0.5]
```

This measurement grid allows the robot to perceive the terrain characteristics in its immediate surroundings.

Sources: [legged_gym/envs/cassie/cassie_config.py:40-42]()

## Integration with legged_gym Framework

Cassie integrates into the legged_gym framework as one of the robot implementations. It uses the base legged robot system for core functionality while providing Cassie-specific configurations.

```mermaid
graph TD
    subgraph "legged_gym Framework"
        BaseCfg["BaseConfig"]
        BaseTask["BaseTask"]
        LRCfg["LeggedRobotCfg"]
        LRCfgPPO["LeggedRobotCfgPPO"]
        LR["LeggedRobot"]
        
        BaseCfg --> LRCfg
        BaseCfg --> LRCfgPPO
        BaseTask --> LR
        
        subgraph "Cassie Implementation"
            CCfg["CassieRoughCfg"]
            CCfgPPO["CassieRoughCfgPPO"]
            CR["CassieRobot"]
            
            LRCfg --> CCfg
            LRCfgPPO --> CCfgPPO
            LR --> CR
            CCfg --> CR
            CCfgPPO -.-> |"Used for training"| CR
        end
    end
    
    style BaseCfg fill:#f5f5f5,stroke:#333,stroke-width:1px
    style BaseTask fill:#f5f5f5,stroke:#333,stroke-width:1px
    style LRCfg fill:#f5f5f5,stroke:#333,stroke-width:1px
    style LRCfgPPO fill:#f5f5f5,stroke:#333,stroke-width:1px
    style LR fill:#f5f5f5,stroke:#333,stroke-width:1px
    style CCfg fill:#f5f5f5,stroke:#333,stroke-width:1px
    style CCfgPPO fill:#f5f5f5,stroke:#333,stroke-width:1px
    style CR fill:#f5f5f5,stroke:#333,stroke-width:1px
```

For more information about:
- The base environment system, see [Core Environment System](#2)
- The reward system, see [Reward System](#2.2)
- Terrain generation, see [Terrain Generation](#3)
- Configuration system, see [Configuration System](#4)

Sources: [legged_gym/envs/cassie/cassie_config.py:31-33](), [legged_gym/envs/cassie/cassie_config.py:102-103]()

---

# Page: Simulation Loop

# Simulation Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/base/legged_robot.py](legged_gym/envs/base/legged_robot.py)
- [legged_gym/envs/base/legged_robot_config.py](legged_gym/envs/base/legged_robot_config.py)

</details>



The Simulation Loop in the legged_gym framework represents the core execution cycle that drives the robot simulation during training and inference. This page documents the structure, components, and flow of this loop, which connects the reinforcement learning policy's actions to the physics simulation and resulting observations.

For information about the specific control mechanisms used within the loop, see [Control System](#6.1).

## Overview

The simulation loop is the heart of the legged_gym environment, bridging between the reinforcement learning policy and the physics simulator. At a high level, it:

1. Takes actions from the policy
2. Computes appropriate torques based on the control scheme
3. Steps the physics simulation forward
4. Computes observations, rewards, and termination conditions
5. Returns results to the policy

The entire process operates at multiple timescales to balance control frequency and simulation precision.

Sources: [legged_gym/envs/base/legged_robot.py:79-103]()

## Simulation Loop Flow

```mermaid
sequenceDiagram
    participant "RL Policy" as Policy
    participant "LeggedRobot" as Robot
    participant "Physics Simulator" as Physics

    Policy->>Robot: actions (tensor)
    Note over Robot: Clip actions

    rect rgba(240, 240, 240, 0.5)
        loop For decimation steps
            Robot->>Robot: _compute_torques(actions)
            Robot->>Physics: set_dof_actuation_force_tensor
            Robot->>Physics: simulate()
            Robot->>Physics: fetch_results (if CPU)
            Robot->>Physics: refresh_dof_state_tensor
        end
    end

    Robot->>Robot: post_physics_step()
    Note over Robot: Refresh state tensors
    Note over Robot: Update episode counter
    Note over Robot: Compute derived quantities
    Robot->>Robot: check_termination()
    Robot->>Robot: compute_reward()
    Robot->>Robot: reset_idx() for terminated environments
    Robot->>Robot: compute_observations()

    Robot->>Policy: Return (obs, privileged_obs, rewards, resets, extras)
```

Sources: [legged_gym/envs/base/legged_robot.py:79-103](), [legged_gym/envs/base/legged_robot.py:105-137]()

## Core Components

### Action Processing

The simulation loop begins by receiving actions from the reinforcement learning policy. These actions are first clipped to ensure they remain within the defined range:

```mermaid
flowchart TD
    A["Actions from policy"] --> B["Clip actions to ±clip_actions"]
    B --> C["Scale actions by action_scale"]
    C --> D["Compute torques based on control type"]
```

Sources: [legged_gym/envs/base/legged_robot.py:86-87](), [legged_gym/envs/base/legged_robot.py:365]()

### Decimation Loop

One of the key concepts in the simulation loop is the "decimation" process, which allows the physics to be simulated at a higher frequency than the control updates:

```mermaid
flowchart LR
    subgraph "Policy Step (dt_policy)"
        subgraph "Decimation Loop (repeat cfg.control.decimation times)"
            A["Compute torques"] --> B["Apply torques to simulator"]
            B --> C["Step physics simulation"]
            C --> D["Update DOF state tensors"]
        end
    end
```

The policy operates at a lower frequency (dt_policy), while the physics simulation runs at a higher frequency (dt_sim), with:
- dt_policy = dt_sim * decimation

Sources: [legged_gym/envs/base/legged_robot.py:89-96](), [legged_gym/envs/base/legged_robot_config.py:97]()

### Torque Computation

The `_compute_torques` method translates high-level actions into actual joint torques based on the selected control type:

```mermaid
flowchart TD
    A["actions_scaled = actions * action_scale"] --> B{"Control Type?"}
    B -->|"P (Position)" | C["torques = p_gains * (actions_scaled + default_dof_pos - dof_pos) - d_gains * dof_vel"]
    B -->|"V (Velocity)" | D["torques = p_gains * (actions_scaled - dof_vel) - d_gains * (dof_vel - last_dof_vel)/dt"]
    B -->|"T (Torque)" | E["torques = actions_scaled"]
    C & D & E --> F["Clip torques to torque limits"]
```

Sources: [legged_gym/envs/base/legged_robot.py:353-375](), [legged_gym/envs/base/legged_robot_config.py:90-97]()

### Post-Physics Processing

After the physics simulation steps, the environment performs several post-processing operations:

```mermaid
flowchart TD
    A["Refresh tensor states from simulator"] --> B["Update episode counters"]
    B --> C["Compute derived quantities (base velocities, gravity projection)"]
    C --> D["call _post_physics_step_callback()"]
    D --> E["check_termination()"]
    E --> F["compute_reward()"]
    F --> G["reset_idx() for terminated environments"]
    G --> H["compute_observations()"]
    H --> I["Update last_actions, last_dof_vel, last_root_vel"]
```

Sources: [legged_gym/envs/base/legged_robot.py:105-137]()

## Timescales and Configuration

The simulation loop operates at multiple timescales, controlled by several configuration parameters:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `sim.dt` | Physics simulation timestep | 0.005s |
| `control.decimation` | Number of physics steps per policy step | 4 |
| `dt` (derived) | Policy timestep (sim.dt * decimation) | 0.02s |

The effective control frequency (policy frequency) is therefore:
- Policy frequency = 1 / (sim.dt * decimation) = 50Hz (with defaults)
- Physics simulation frequency = 1 / sim.dt = 200Hz (with defaults)

Sources: [legged_gym/envs/base/legged_robot.py:89-96](), [legged_gym/envs/base/legged_robot_config.py:97](), [legged_gym/envs/base/legged_robot_config.py:184]()

## Control Types

The framework supports three control modes that determine how actions are transformed into joint torques:

### Position Control (P)

In position control mode, actions specify target joint positions. The PD controller computes torques to reach these positions:

```
torques = p_gains * (target_pos - current_pos) - d_gains * current_vel
```

Where:
- target_pos = actions_scaled + default_dof_pos
- p_gains and d_gains are the stiffness and damping parameters

### Velocity Control (V)

In velocity control mode, actions specify target joint velocities. The controller computes torques to reach these velocities:

```
torques = p_gains * (target_vel - current_vel) - d_gains * acceleration
```

Where:
- target_vel = actions_scaled
- acceleration = (current_vel - last_vel)/dt

### Torque Control (T)

In torque control mode, actions directly specify joint torques, which are scaled by action_scale.

Sources: [legged_gym/envs/base/legged_robot.py:353-375](), [legged_gym/envs/base/legged_robot_config.py:90-97]()

## Observation and Reward Computation

After the physics steps, the environment computes:

1. **Termination conditions**: Checks if any environment needs to be reset
2. **Rewards**: Calls each reward function configured with non-zero scale
3. **Observations**: Constructs observation vector including:
   - Base linear velocity
   - Base angular velocity
   - Projected gravity
   - Commands
   - Joint positions
   - Joint velocities
   - Last actions
   - Optionally height measurements

```mermaid
flowchart TD
    A["Physics simulation step"] --> B["check_termination()"]
    B --> C["compute_reward()"]
    C --> D["reset_idx() for terminated environments"]
    D --> E["compute_observations()"]
    E --> F["Return to policy"]
```

Sources: [legged_gym/envs/base/legged_robot.py:138-144](), [legged_gym/envs/base/legged_robot.py:190-207](), [legged_gym/envs/base/legged_robot.py:209-226]()

## Reset Handling

When environments terminate (due to robot falling, time limits, etc.), they are reset within the simulation loop:

```mermaid
flowchart TD
    A["check_termination()"] --> B["Identify terminated environments"]
    B --> C["reset_idx() for terminated environments"]
    
    subgraph "reset_idx()"
        D["Update terrain curriculum (if enabled)"] --> E["Update command curriculum (if enabled)"]
        E --> F["_reset_dofs()"]
        F --> G["_reset_root_states()"]
        G --> H["_resample_commands()"]
        H --> I["Reset buffers (actions, velocities, etc.)"]
        I --> J["Log episode statistics"]
    end
```

Sources: [legged_gym/envs/base/legged_robot.py:145-188]()

## Integration with Training System

The simulation loop is typically called by the training system (PPO runner) which:
1. Collects experiences by repeatedly calling the `step()` method
2. Processes experiences into batches
3. Updates the policy
4. Repeats the process

```mermaid
flowchart TD
    A["OnPolicyRunner"] --> B["Policy produces actions"]
    B --> C["Environment.step(actions)"]
    C --> D["Simulation loop processes actions"]
    D --> E["Return observations, rewards, etc."]
    E --> F["Runner collects experiences"]
    F --> G["Policy update"]
    G --> B
```

Sources: [legged_gym/envs/base/legged_robot.py:79-103](), [legged_gym/envs/base/legged_robot_config.py:202-244]()

## Key Configuration Parameters

The simulation loop behavior can be configured through various parameters:

| Parameter | Description | File Location |
|-----------|-------------|---------------|
| `control.control_type` | Control mode (P, V, or T) | [legged_robot_config.py:90]() |
| `control.stiffness` | PD controller stiffness (p_gain) | [legged_robot_config.py:92]() |
| `control.damping` | PD controller damping (d_gain) | [legged_robot_config.py:93]() |
| `control.action_scale` | Scaling factor for actions | [legged_robot_config.py:95]() |
| `control.decimation` | Physics steps per policy step | [legged_robot_config.py:97]() |
| `sim.dt` | Physics simulation timestep | [legged_robot_config.py:184]() |
| `sim.substeps` | Physics substeps | [legged_robot_config.py:185]() |
| `normalization.clip_actions` | Action clipping range | [legged_robot_config.py:164]() |

Sources: [legged_gym/envs/base/legged_robot_config.py:89-98](), [legged_gym/envs/base/legged_robot_config.py:184-186](), [legged_gym/envs/base/legged_robot_config.py:163-164]()

---

# Page: Control System

# Control System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/a1/a1_config.py](legged_gym/envs/a1/a1_config.py)
- [legged_gym/envs/base/legged_robot.py](legged_gym/envs/base/legged_robot.py)
- [legged_gym/envs/base/legged_robot_config.py](legged_gym/envs/base/legged_robot_config.py)

</details>



The control system in the Legged Gym framework is responsible for converting policy actions into joint torques that are applied to the simulated robots. This page documents the control methodologies implemented in the framework, the control loop, and configuration options.

For information about the overall simulation loop, see [Simulation Loop](#6).

## Control Architecture Overview

The Legged Gym control system uses a hierarchical approach to convert high-level actions from the policy into low-level torque commands that are applied to the robot joints in the Isaac Gym physics simulator.

```mermaid
flowchart TB
    subgraph "Policy Layer"
        policy["Policy Network"] --> actions["Raw Actions"]
        actions --> scaling["Action Scaling/Clipping"]
    end
    
    subgraph "Control Layer"
        scaling --> controlType{"Control Type"}
        controlType -->|"P (Position)"| posCtrl["Position Control"]
        controlType -->|"V (Velocity)"| velCtrl["Velocity Control"]
        controlType -->|"T (Torque)"| torqueCtrl["Direct Torque Control"]
        
        posCtrl --> pdController["PD Controller"]
        velCtrl --> pdController
        pdController --> torques["Computed Torques"]
        torqueCtrl --> torques
        
        stiffness["Joint Stiffness (P Gains)"] --> pdController
        damping["Joint Damping (D Gains)"] --> pdController
        defaultPos["Default Joint Positions"] --> pdController
        currentState["Current Joint States"] --> pdController
    end
    
    subgraph "Physics Layer"
        torques --> torqueClipping["Torque Clipping"]
        torqueClipping --> appliedTorques["Applied Joint Torques"]
        appliedTorques --> physics["Isaac Gym Physics Simulation"]
        physics --> newState["New Robot State"]
    end
    
    newState --> |"Feedback"| currentState
```

Sources: [legged_gym/envs/base/legged_robot.py:353-375](), [legged_gym/envs/base/legged_robot.py:79-103]()

## Control Types

The framework supports three different control types, which can be configured in the robot's configuration class:

### Position Control (P)

In position control mode, the policy outputs target joint positions. These are converted to torques using a PD (Proportional-Derivative) controller:

```
torques = p_gains * (target_positions - current_positions) - d_gains * current_velocities
```

Where `target_positions = scaled_actions + default_dof_pos`.

### Velocity Control (V)

In velocity control mode, the policy outputs target joint velocities. These are converted to torques using a PD controller:

```
torques = p_gains * (target_velocities - current_velocities) - d_gains * velocity_derivative
```

Where `velocity_derivative = (current_velocities - last_velocities) / dt`.

### Torque Control (T)

In torque control mode, the policy outputs are directly interpreted as scaled torques, bypassing the PD controller:

```
torques = scaled_actions
```

Sources: [legged_gym/envs/base/legged_robot.py:353-375]()

## Control Loop

The control loop in Legged Gym operates at a higher frequency than the policy updates. This is managed through the `decimation` parameter, which defines how many control steps are executed for each policy step.

```mermaid
sequenceDiagram
    participant Policy as Policy Network
    participant Control as Control System
    participant Physics as Isaac Gym Physics
    
    Policy->>Control: Output actions (at policy frequency)
    loop For each decimation step
        Control->>Control: Compute torques from actions
        Control->>Physics: Apply torques
        Physics->>Physics: Simulate one step
        Physics->>Control: Update joint states
    end
    Physics->>Policy: Return observations (at policy frequency)
```

The implementation of this loop can be found in the `step` method:

```python
for _ in range(self.cfg.control.decimation):
    self.torques = self._compute_torques(self.actions).view(self.torques.shape)
    self.gym.set_dof_actuation_force_tensor(self.sim, gymtorch.unwrap_tensor(self.torques))
    self.gym.simulate(self.sim)
    self.gym.refresh_dof_state_tensor(self.sim)
```

Sources: [legged_gym/envs/base/legged_robot.py:79-103]()

## PD Controller Parameters

The PD controller used for position and velocity control modes uses two main parameters:

1. **Stiffness (P gains)**: Determines how strongly the controller reacts to position/velocity errors
2. **Damping (D gains)**: Acts as a damping factor to prevent oscillations

These parameters are specified in the robot's configuration file and are applied based on joint names. For example, from the A1 robot configuration:

```python
stiffness = {'joint': 20.}  # [N*m/rad]
damping = {'joint': 0.5}    # [N*m*s/rad]
```

The system also applies an action scaling factor that determines how much the raw policy actions affect the target positions or velocities:

```python
action_scale = 0.25  # target angle = actionScale * action + defaultAngle
```

Sources: [legged_gym/envs/a1/a1_config.py:53-61](), [legged_gym/envs/base/legged_robot.py:524-542]()

## Action Processing

Actions from the policy undergo several processing steps before being applied as torques:

1. **Clipping**: Actions are first clipped to the range specified by `cfg.normalization.clip_actions`
2. **Scaling**: Actions are scaled by `cfg.control.action_scale`
3. **Conversion to torques**: Actions are converted to torques based on the control type
4. **Torque limiting**: Final torques are clipped to respect the joint torque limits

The torque limits are determined from the robot's URDF specification and are stored during environment initialization.

```python
# Torque limiting
return torch.clip(torques, -self.torque_limits, self.torque_limits)
```

Sources: [legged_gym/envs/base/legged_robot.py:353-375](), [legged_gym/envs/base/legged_robot.py:79-103]()

## Control System Configuration

The control system parameters are defined in the robot's configuration class, which inherits from `LeggedRobotCfg`. The main parameters are:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `control_type` | Type of control ('P', 'V', or 'T') | 'P' |
| `stiffness` | Joint stiffness (P gains) | {'joint_a': 10.0, 'joint_b': 15.0} |
| `damping` | Joint damping (D gains) | {'joint_a': 1.0, 'joint_b': 1.5} |
| `action_scale` | Scale factor for policy actions | 0.5 |
| `decimation` | Number of control steps per policy step | 4 |

Below is an example from the A1 robot configuration:

```python
class control(LeggedRobotCfg.control):
    # PD Drive parameters:
    control_type = 'P'
    stiffness = {'joint': 20.}  # [N*m/rad]
    damping = {'joint': 0.5}     # [N*m*s/rad]
    # action scale: target angle = actionScale * action + defaultAngle
    action_scale = 0.25
    # decimation: Number of control action updates @ sim DT per policy DT
    decimation = 4
```

Sources: [legged_gym/envs/base/legged_robot_config.py:89-97](), [legged_gym/envs/a1/a1_config.py:53-61]()

## PD Controller Implementation

The core PD controller implementation is found in the `_compute_torques` method. This method takes the policy actions and converts them to joint torques based on the control type:

```python
def _compute_torques(self, actions):
    actions_scaled = actions * self.cfg.control.action_scale
    control_type = self.cfg.control.control_type
    if control_type=="P":
        torques = self.p_gains*(actions_scaled + self.default_dof_pos - self.dof_pos) - self.d_gains*self.dof_vel
    elif control_type=="V":
        torques = self.p_gains*(actions_scaled - self.dof_vel) - self.d_gains*(self.dof_vel - self.last_dof_vel)/self.sim_params.dt
    elif control_type=="T":
        torques = actions_scaled
    else:
        raise NameError(f"Unknown controller type: {control_type}")
    return torch.clip(torques, -self.torque_limits, self.torque_limits)
```

This implementation handles all three control types and applies the appropriate transformations to compute the joint torques.

Sources: [legged_gym/envs/base/legged_robot.py:353-375]()

## Control System Initialization

The control system is initialized in the `_init_buffers` method of the `LeggedRobot` class. This method sets up the default joint positions and the PD controller gains:

```mermaid
flowchart TB
    init["Environment Initialization"] --> loadConfig["Load Robot Configuration"]
    loadConfig --> initBuffers["Initialize Control Buffers"]
    initBuffers --> loadJointLimits["Load Joint Limits from URDF"]
    loadJointLimits --> setupDefaultPos["Set Default Joint Positions"]
    setupDefaultPos --> setupPDGains["Setup PD Controller Gains"]
    
    setupPDGains --> matchJointNames["Match Joint Names with Config"]
    matchJointNames --> setP["Set P Gains (Stiffness)"]
    matchJointNames --> setD["Set D Gains (Damping)"]
    
    setP --> ready["Control System Ready"]
    setD --> ready
```

The PD gains are assigned to each joint based on the joint names specified in the configuration. If a joint name is not found in the configuration, the gains are set to zero.

Sources: [legged_gym/envs/base/legged_robot.py:524-542]()

## Conclusion

The control system in Legged Gym provides a flexible framework for controlling simulated legged robots. It supports three control modes (position, velocity, and direct torque control) and uses a PD controller to convert high-level policy actions into joint torques.

The control parameters can be easily configured in the robot's configuration class, allowing for different control strategies to be implemented for different robots or tasks.

For further information on how the control system interacts with the rest of the simulation, see [Simulation Loop](#6) and [Domain Randomization](#6.2).

---

# Page: Domain Randomization

# Domain Randomization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/base/legged_robot.py](legged_gym/envs/base/legged_robot.py)
- [legged_gym/envs/base/legged_robot_config.py](legged_gym/envs/base/legged_robot_config.py)

</details>



Domain randomization is a key technique implemented in the Legged Gym framework to improve the robustness and real-world transferability of trained policies. By introducing variability into the simulation environment during training, policies learn to handle a wider range of conditions and become more robust to the reality gap between simulation and physical hardware.

For information about the overall simulation loop, see [Simulation Loop](#6), and for specific details on robot control systems, see [Control System](#6.1).

## Overview

Domain randomization in Legged Gym introduces controlled variability to:
1. Physical properties (friction, mass)
2. External disturbances (pushes)
3. Observation noise

These randomizations help policies become robust to modeling errors, physical variations, and sensor noise that robots will encounter in the real world.

```mermaid
flowchart TD
    subgraph "Domain Randomization System"
        config["domain_rand Config"]
        
        subgraph "Physics Randomization"
            friction["Friction Randomization"]
            mass["Base Mass Randomization"]
        end
        
        subgraph "Runtime Randomization"
            push["Random Pushes"]
            noise["Observation Noise"]
        end
        
        config --> friction
        config --> mass
        config --> push
        config --> noise
    end

    subgraph "Application Points"
        envCreation["Environment Creation"]
        simulation["Simulation Loop"]
        observation["Observation Computation"]
    end
    
    friction --> envCreation
    mass --> envCreation
    push --> simulation
    noise --> observation
```

Sources: [legged_gym/envs/base/legged_robot.py:254-318](). [legged_gym/envs/base/legged_robot_config.py:121-129]().

## Configuration

Domain randomization is configured in the `domain_rand` section of the robot configuration:

```mermaid
classDiagram
    class LeggedRobotCfg {
        +env
        +terrain
        +commands
        +domain_rand
        +rewards
        +normalization
        +noise
    }
    
    class domain_rand {
        +randomize_friction: bool
        +friction_range: [float, float]
        +randomize_base_mass: bool
        +added_mass_range: [float, float]
        +push_robots: bool
        +push_interval_s: float
        +max_push_vel_xy: float
    }
    
    LeggedRobotCfg --> domain_rand
```

The configuration parameters control different aspects of domain randomization:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `randomize_friction` | bool | Toggle friction randomization | `True` |
| `friction_range` | [float, float] | Min and max friction coefficients | `[0.5, 1.25]` |
| `randomize_base_mass` | bool | Toggle base mass randomization | `False` |
| `added_mass_range` | [float, float] | Range of mass to add to base (kg) | `[-1.0, 1.0]` |
| `push_robots` | bool | Toggle random pushes during training | `True` |
| `push_interval_s` | float | Seconds between random pushes | `15` |
| `max_push_vel_xy` | float | Maximum push velocity (m/s) | `1.0` |

Sources: [legged_gym/envs/base/legged_robot_config.py:121-129]().

## Types of Domain Randomization

### 1. Friction Randomization

Friction randomization varies the contact friction between the robot and the terrain, which helps policies become robust to different surface conditions.

Implementation details:
- Applied during environment creation in the `_process_rigid_shape_props` method
- Uses a bucket system to assign friction coefficients to each environment
- Friction coefficients are sampled from a uniform distribution within `friction_range`

```mermaid
flowchart LR
    subgraph "Friction Randomization"
        direction TB
        config["cfg.domain_rand.friction_range"] -->|"Sample from"| buckets["Create 64 friction buckets"]
        buckets -->|"Assign randomly to"| envs["Each environment"]
        envs -->|"Apply to"| shapes["Rigid shape properties"]
    end
```

Sources: [legged_gym/envs/base/legged_robot.py:254-277]().

### 2. Base Mass Randomization

Mass randomization varies the base mass of the robot, which helps policies become robust to modeling errors and variations in payload.

Implementation details:
- Applied during environment creation in the `_process_rigid_body_props` method
- Adds a random value within `added_mass_range` to the base link mass

```mermaid
flowchart LR
    config["cfg.domain_rand.added_mass_range"] -->|"Sample from"| massOffset["Random mass offset"]
    massOffset -->|"Add to"| baseLink["Base link mass"]
```

Sources: [legged_gym/envs/base/legged_robot.py:307-318]().

### 3. Random Pushes

Random pushes periodically apply impulses to the robot, which helps policies learn to recover from external disturbances.

Implementation details:
- Applied during simulation in the `_post_physics_step_callback` method
- Triggered at intervals specified by `push_interval_s`
- Sets random base linear velocities within range [-max_push_vel_xy, max_push_vel_xy]

```mermaid
sequenceDiagram
    participant Callback as "_post_physics_step_callback"
    participant Push as "_push_robots"
    participant Sim as "Physics Simulation"
    
    Note over Callback: Every simulation step
    alt push_robots enabled and interval reached
        Callback->>Push: Call if step % push_interval == 0
        Push->>Sim: Set random base linear velocity
    end
```

Sources: [legged_gym/envs/base/legged_robot.py:320-335](), [legged_gym/envs/base/legged_robot.py:414-419]().

### 4. Observation Noise

Observation noise adds random perturbations to the robot's observations, which helps policies become robust to sensor noise and calibration errors.

Implementation details:
- Applied during observation computation in the `compute_observations` method
- Controlled by the `noise` configuration section
- Scales noise based on observation type (different scales for velocities, positions, etc.)

```mermaid
flowchart TD
    obs["Compute clean observations"]
    noise["Calculate noise scale vector"]
    
    obs -->|"If add_noise enabled"| addNoise["Add scaled uniform noise (-1,1)"]
    noise -->|"Scale by"| addNoise
    
    addNoise -->|"Clip by"| clip["clip_observations parameter"]
    clip --> final["Final observations"]
```

Sources: [legged_gym/envs/base/legged_robot.py:209-226](), [legged_gym/envs/base/legged_robot.py:455-478]().

## Implementation Details

The domain randomization system is integrated at several points in the LeggedRobot class:

```mermaid
flowchart TD
    subgraph "Environment Creation"
        create["create_sim()"]
        create -->|"For each env"| createEnv["_create_envs()"]
        createEnv -->|"Process shape props"| shapeProps["_process_rigid_shape_props()"]
        createEnv -->|"Process body props"| bodyProps["_process_rigid_body_props()"]
    end
    
    subgraph "Simulation Loop"
        step["step(actions)"]
        step --> physics["Physics steps"]
        physics --> postPhysics["post_physics_step()"]
        postPhysics --> postCallback["_post_physics_step_callback()"]
        postCallback -->|"If interval reached"| pushRobots["_push_robots()"]
    end
    
    subgraph "Observation"
        compute["compute_observations()"]
        noise["_get_noise_scale_vec()"]
        compute -->|"If add_noise"| addNoise["Add noise to observations"]
        noise -->|"Provide scales"| addNoise
    end
    
    createEnv --> initialize["_init_buffers()"]
    initialize --> noise
```

Sources: [legged_gym/envs/base/legged_robot.py:51-814]().

## Usage and Best Practices

### Effect on Training

Domain randomization makes training more challenging but produces more robust policies. The effects include:

1. **Slower convergence** - Policies need to learn to handle a variety of conditions
2. **Higher performance variance** - Episode returns will have higher variance due to randomized conditions
3. **Better real-world transfer** - Resulting policies handle the reality gap better

### Configuration Guidelines

When configuring domain randomization:

1. **Balance randomization with learnability** - Too much randomization can make the task impossible to learn
2. **Start conservatively** - Begin with narrow randomization ranges and gradually increase them
3. **Focus on critical parameters** - Prioritize randomizing parameters that have the most impact on real-world performance

Example progression for training:

| Training Phase | Friction Range | Base Mass | Push Interval | Observation Noise |
|----------------|----------------|-----------|---------------|-------------------|
| Initial | `[0.8, 1.2]` | Off | Off | Low |
| Intermediate | `[0.7, 1.3]` | `[-0.5, 0.5]` | `30s` | Medium |
| Final | `[0.5, 1.5]` | `[-1.0, 1.0]` | `15s` | High |

### System Integration

Domain randomization works together with other components of the Legged Gym framework:

```mermaid
flowchart TD
    subgraph "Training System"
        Runner["OnPolicyRunner"]
        Algorithm["PPO Algorithm"]
    end
    
    subgraph "Environment"
        LR["LeggedRobot"]
        DR["Domain Randomization"]
        Terrain["Terrain System"]
        Control["Control System"]
    end
    
    Runner -->|"step()"| LR
    LR --> DR
    LR --> Terrain
    LR --> Control
    LR -->|"Return experiences"| Runner
    Runner -->|"Update policy"| Algorithm
```

Sources: [legged_gym/envs/base/legged_robot.py:254-327](), [legged_gym/envs/base/legged_robot_config.py:121-129]().

## Conclusion

Domain randomization is a crucial technique for developing robust legged robot control policies. By strategically introducing variability during training, the Legged Gym framework helps bridge the reality gap between simulation and physical hardware. The configuration options provided in `LeggedRobotCfg.domain_rand` allow for fine-tuning the balance between policy robustness and learnability.