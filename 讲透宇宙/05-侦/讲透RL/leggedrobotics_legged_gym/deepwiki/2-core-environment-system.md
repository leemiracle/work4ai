<!-- source: DeepWiki mcp.deepwiki.com · repo leggedrobotics/legged_gym · page 2 Core Environment System · fetched 2026-11-13 -->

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

